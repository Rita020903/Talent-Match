"""Replay the original product and today's matcher against authored evidence keys.

Run without network access, Git or model weights. --details includes per-item
evidence and the actual default manager briefs. Only synthetic text is used.
"""
import argparse
import json
from pathlib import Path

import evaluate_model as study
import study_engine_v1 as legacy
from talent import agent, engine
from talent.store import pair

# On the original whole-role questions one clause changes in each pair.
# These are additional criterion-level reference annotations, not Qwen labels.
GAPS = {
    "M02": "order_check", "M03": "sql_weekly", "M06": "promotion",
    "M07": "inventory", "M10": "recruiting_data", "M11": "sourcing",
    "M14": "dashboard", "M15": "metric_design", "M18": "experiment", "M19": "sql",
}

# Which *complete JD requirements* can be asserted in a manager brief?
# Each positive also requires the actual cited span to contain these anchors.
# A negative can still be quoted as a question. Optional items are included.
BRIEFS = {
    "G01": {},  # detection alone does not cover verification
    "G02": {"sql_weekly": ("独立维护", "SQL 周报"), "order_check": ("排查重复", "验证修正"),
            "english_report": ("英文汇报",)},
    "G03": {},
    "G04": {"sql_weekly": ("交接完成后", "独立维护 SQL 周报"), "english_report": ("英文汇报",)},
    "G05": {},  # planning replenishment does not establish alert monitoring
    "G06": {"interview_ops": ("安排面试",)},
    "G07": {"requirements": ("撰写需求文档",), "metric_design": ("定义", "指标口径"),
            "dashboard": ("上线经营看板",), "sql": ("SQL 查询",), "user_research": ("开展用户访谈",)},
    "G08": {},
    "G09": {"sql": ("SQL 提取",), "funnel": ("拆解", "转化漏斗"), "experiment": ("设计 A/B", "复盘"),
            "python": ("Python", "清洗"), "insight": ("归因分析", "排除")},
    "G10": {}, "G11": {}, "G12": {},
}

# Additional paired probes. These are developer-written regressions, not a
# private test set. A pair contains one direct example and one requiring review.
PROBES = [
    ("J02", "inventory", "我负责跟踪库存预警，仓库安排调货。", "我负责调货，未跟踪库存预警。"),
    ("J02", "inventory", "我监控缺货预警并记录时间。", "仓库监控缺货预警，我登记商品编号。"),
    ("J02", "inventory", "I monitored inventory alerts.", "Inventory alerts were monitored by the warehouse."),
    ("J02", "promotion", "我执行新品促销活动。", "我计划执行新品促销活动。"),
    ("J01", "order_check", "排查重复订单并验证修正结果。", "排查重复订单，复查修正结果由同事负责。"),
    ("J01", "sql_weekly", "客服看日报，我独立更新 SQL 周报。", "我独立更新 SQL 日报和 Excel 周报。"),
    ("J03", "sourcing", "我开展人才寻访，同事安排会议。", "同事开展人才寻访，我负责会议。"),
    ("J04", "dashboard", "我上线销售看板。", "我读过销售看板，未参与上线。"),
    ("J04", "metric_design", "我确定回访率的分子、分母及周期。", "我复用旧版指标口径。"),
    ("J05", "experiment", "我设计并复盘注册页 A/B 实验。", "我设计注册页 A/B 实验，结果由团队复盘。"),
    ("J02", "inventory", "缺货时由我值守库存预警并通知采购。", "我核对库存数量。"),
    ("J03", "interview_ops", "我为面试官发出日历邀请，并重新排定冲突场次。", "我汇总面试场次。"),
]


def baseline_items(job, resume):
    # Reconstruct the untouched, no-review path used by agent.evidence
    # and store.pair. The same production formatter renders both arms.
    items = legacy.match(job, resume)
    for i, item in enumerate(items, 1):
        item["id"] = f"E{i}"
        item["question"] = legacy.follow_up(item)
    return items


def tasks(rows):
    for row in rows:
        key, job_id = row["id"], row["job"]
        job = next(j for j in legacy.jobs() if j["id"] == job_id)
        if row["group"] == "screen":
            skill = study.FOCUS[(int(key[1:])-1)//2]
            labels = {skill: row["expected"] == "SUPPORTED"}
        elif row["group"] == "match":
            labels = {skill: skill != GAPS.get(key) for skill in job["required"]}
        else:
            labels = {skill: skill in BRIEFS[key] for skill in job["required"] + job["preferred"]}
        if key not in BRIEFS and all(labels.values()) != (row["expected"] == "SUPPORTED"):
            raise ValueError("Criterion labels differ from the original key")
        yield row["group"], key, job_id, row["resume"], labels
    for index, (job, skill, positive, negative) in enumerate(PROBES, 1):
        for suffix, text, gold in (("a", positive, True), ("b", negative, False)):
            yield "variant", f"V{index:02d}{suffix}", job, text, {skill: gold}


def assess(task, old):
    group, key, role, text, gold = task
    jobs = legacy.jobs() if old else engine.jobs()
    job = next(j for j in jobs if j["id"] == role)
    resume = dict(id=key, title="Synthetic example", text=text)
    items = baseline_items(job, resume) if old else pair(job, resume, [])["items"]
    draft = agent.compose(job, resume, items)
    by_key = {i["key"]: i for i in items}
    sections = {s["id"]: s for s in draft["sections"]}
    missed, extra, bad_quote, reasons = [], [], [], {}
    for skill, wanted in gold.items():
        item = by_key[skill]
        label, quote = item["id"], item["quote"]
        section = sections[label]
        direct = item["state"] == "direct"
        if direct and not wanted:
            extra.append(skill)
        if wanted and not direct:
            missed.append(skill)
        if direct:
            anchors = BRIEFS.get(key, {}).get(skill, ())
            if not (quote and quote in text and f"「{quote}」" in section["text"]
                    and all(a in quote for a in anchors)):
                bad_quote.append(skill)
        if section["state"] != item["state"] or not section["question"].strip():
            raise ValueError("Missing follow-up or altered evidence")
        claim = f"{item['name']} [{label}]"
        if direct != (claim in draft["summary"].split("。")[0]):
            raise ValueError("Claim and summary disagree")
        reasons[skill] = dict(expected=wanted, state=item["state"], quote=quote, reason=section["text"])
    return dict(id=key, group=group, correct=all(gold.values()) == all(
        by_key[k]["state"] == "direct" for k in gold), exact=not (missed or extra or bad_quote),
        extra=extra, missed=missed, bad_quote=bad_quote, reasons=reasons, summary=draft["summary"])


def totals(results):
    out = {}
    for group in ("screen", "match", "reason", "variant"):
        subset = [r for r in results if r["group"] == group]
        claims = [i for r in subset for i in r["reasons"].values()]
        out[group] = dict(n=len(subset), exact=sum(r["exact"] for r in subset),
                          items=len(claims), positives=sum(c["expected"] for c in claims),
                          asserted=sum(c["state"] == "direct" for c in claims),
                          **{k: [r["id"] + "/" + s for r in subset for s in r[k]]
                             for k in ("extra", "missed", "bad_quote")})
        if group != "reason":
            out[group]["correct"] = sum(r["correct"] for r in subset)
    return out


def evaluate(details=False):
    record = json.loads(study.REPORT.read_text(encoding="utf-8"))
    history = study.check(record)
    cases = list(tasks(record["cases"]))
    result = {"qwen_recorded": {group: dict(primary=history[group]["passed"],
                                            rewrite=history[group]["reverse"]["passed"])
                                 for group in ("screen", "match")}}
    result["qwen_recorded"]["draft_review"] = history["reason"]
    for name, old in (("original_rules", True), ("current_rules", False)):
        judged = [assess(case, old) for case in cases]
        result[name] = totals(judged)
        if old:
            for probe, saved in zip(judged, record["cases"]):
                if "engine" in saved and any(probe["reasons"][i["key"]]["state"] != i["state"]
                                             for i in saved["engine"]["items"]):
                    raise ValueError("Historical product does not match the archived controls")
        if details:
            result[name]["history"] = judged
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--details", action="store_true")
    print(json.dumps(evaluate(parser.parse_args().details), ensure_ascii=False, indent=2))
