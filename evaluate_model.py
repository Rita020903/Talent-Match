"""Offline résumé evidence study. Preview by default, --check to rescore, --model-dir and --out to run."""
import argparse
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
import os
from pathlib import Path
import re
import time

from study_cases import fixtures
import study_engine_v1 as engine  # Freeze the comparator paired with the original model study.

REPORT = Path(__file__).resolve().parent / "docs" / "qwen-local.json"
MODEL = "Qwen2.5-1.5B-Instruct"
REVISION = "8b403126fc14f14cfc99bb4cfa72ecbc129ea677"
WEIGHTS = "0979f33d1bc58afcf696d13f57977644e7b11a6f0eec3e631d8e9463d18c0717"
LIMIT = {"screen": 16, "match": 16, "reason": 192}
RULES = """你是简历证据核对员，只根据虚构简历判断证据，不作人员评价或录用决定。
必须是本人做过的工作，不能把同事职责、否定、学习计划当作本人的实际经历。协助不等于独立负责。不同工作使用的工具不能拼在一起。有明确交接时，按交接后实际职责判断。可以接受意思相同的表达。"""
SYSTEM = {
    "screen": RULES + "\n只核对给出的一项要求。本人有直接证据只答 SUPPORTED，否则只答 VERIFY。不要解释。",
    "match": RULES + "\n每项必备条件都有本人直接证据才答 SUPPORTED，缺少任一项答 VERIFY。加分项不影响结论。只输出这一个代号，不要解释。",
    "reason": """你为招聘人员整理虚构简历。仅凭原文写三行中文，不作录用决定，不给人打分。保留协助、计划、他人负责等限制，不得编造数字、成效、工具或责任。不要把岗位要求当成个人经历。
引文：逐字复制简历中一个连续片段，不要改写
理由：用一句话说明本人具体做过什么，与岗位有何联系，证据不足时说明边界
追问：针对这份简历提出一个具体问题，不能假设未证实的事实""",
}
RUBRIC = {
    "exact": "A nonempty, contiguous, verbatim excerpt under the quote heading, ignoring an outer pair of quotation marks.",
    "supported": "The rationale makes a specific job-related point grounded in the résumé, preserves ownership and scope, and invents no fact or outcome.",
    "followup": "A specific relevant verification question with no unsupported premise.",
    "pass": "All three checks must pass. The latter two are qualitative annotations, never inferred by quote matching.",
}


def protocol():
    return dict(checkpoint="mlx-community/" + MODEL + "-4bit", revision=REVISION, weights_sha256=WEIGHTS,
                system=SYSTEM, max_tokens=LIMIT, temperature=0, language="zh", tools=False, attempts=1,
                history="none", reason_rubric=RUBRIC)


def messages(r):
    prompt = f"岗位：{r['role']}\n要求：{r['criteria']}\n简历：{r['resume']}\n{r['question']}"
    return [dict(role="system", content=SYSTEM[r["group"]]), dict(role="user", content=prompt)]


def classify(output, target):
    value = output.strip().upper()
    passed = value == target
    if value not in ("SUPPORTED", "VERIFY"):
        status = "invalid"
    elif passed:
        status = "correct"
    else:
        status = "missed" if target == "SUPPORTED" else "overclaim"
    return dict(status=status, passed=passed)


def extract(output):
    m = re.search(r"(?m)^[ \t]*引文[：:][ \t]*([^\n]+)", output)
    if not m:
        return None
    value = m[1].strip()
    if len(value) >= 2 and (value[0], value[-1]) in [('“', '”'), ('"', '"'), ('「','」')]:
        value = value[1:-1].strip()
    return value or None


def fingerprint(r):
    text = json.dumps([r["id"], messages(r), r["output"]], ensure_ascii=False)
    return hashlib.sha256(text.encode()).hexdigest()


def annotate(r, reviews):
    quote = extract(r["output"])
    exact = bool(quote and quote in r["resume"])
    review = reviews.get(r["id"])
    if review is None:
        return dict(quote=quote, exact=exact, review=None, passed=None, status="unreviewed")
    if review["fingerprint"] != fingerprint(r):
        raise ValueError("Annotation applies to a different prompt or output")
    for k in ("supported", "followup"):
        if type(review[k]) is not bool:
            raise ValueError("Use true or false for each review field")
    for k in ("note", "note_en"):
        if not isinstance(review[k], str) or not review[k].strip():
            raise ValueError("Document the assessment in both languages")
    passed = exact and review["supported"] and review["followup"]
    return dict(quote=quote, exact=exact, review=review, passed=passed, status="pass" if passed else "review")



# Exploratory retest, defined after the first run yielded one constant response.
# The decision options are described in reverse order with complementary wording.
REVERSE = {
    "screen": RULES + "\n只核对给出的一项要求。本人直接证据不足只答 VERIFY，否则只答 SUPPORTED。不要解释。",
    "match": RULES + "\n缺少任一必备项的本人直接证据答 VERIFY，每项必备条件都有本人直接证据才答 SUPPORTED。加分项不影响结论。只输出这一个代号，不要解释。",
}
FOCUS = ("sql_weekly",)*5 + ("promotion", "inventory", "sourcing", "interview_ops", "dashboard", "metric_design", "experiment")


def rule_check(row):
    job = next(job for job in engine.jobs() if job["id"] == row["job"])
    keys = [FOCUS[(int(row["id"][1:])-1)//2]] if row["group"] == "screen" else job["required"]
    items = [{k: item[k] for k in ("name", "key", "state")} for item in engine.match(job, {"text": row["resume"]})
             if item["key"] in keys]
    if [item["key"] for item in items] != keys:
        raise ValueError("Check the requirement mapping")
    result = "SUPPORTED" if all(i["state"] == "direct" for i in items) else "VERIFY"
    return dict(output=result, items=items, **classify(result, row["expected"]))


def add_controls(rows, predict):
    for r in rows:
        if r["group"] == "reason":
            continue
        chat = messages(r)
        chat[0]["content"] = REVERSE[r["group"]]
        raw, ms = predict(chat, LIMIT[r["group"]])
        if not isinstance(raw, str) or type(ms) is not int or ms < 0:
            raise ValueError("Invalid control response")
        r["reverse"] = dict(output=raw, ms=ms, **classify(raw, r["expected"]))
        r["engine"] = rule_check(r)


def control_protocol():
    return dict(system=REVERSE, scope="screen and match only", exploratory=True,
                mapping="All checked criteria must have direct evidence. No scoring or ranking of people.")

def decision_summary(items):
    return dict(total=len(items), passed=sum(r["passed"] for r in items.values()),
                supported=sum(r["expected"] == "SUPPORTED" for r in items.values()),
                both_passed=sum(r["id"] < r["pair"] and r["passed"] and items[r["pair"]]["passed"]
                                for r in items.values()),
                **{k: [i for i,r in items.items() if r["status"] == k]
                   for k in ("missed", "overclaim", "invalid")})


def summarize(rows):
    summary = {}
    for group in ("screen", "match"):
        items = {r["id"]: r for r in rows if r["group"] == group}
        summary[group] = decision_summary(items)
        if all("reverse" in r for r in items.values()):
            for kind in ("reverse", "engine"):
                summary[group][kind] = decision_summary({key: {**r, **r[kind]} for key,r in items.items()})
    drafts = [r for r in rows if r["group"] == "reason"]
    checked = [r for r in drafts if r["review"] is not None]
    summary["reason"] = dict(total=len(drafts), exact=sum(r["exact"] for r in drafts), reviewed=len(checked),
                             supported=sum(r["review"]["supported"] for r in checked),
                             followup=sum(r["review"]["followup"] for r in checked),
                             passed=sum(r["passed"] for r in checked))
    return summary


def run(predict, reviews=None):
    rows = fixtures()
    for row in rows:
        output, ms = predict(messages(row), LIMIT[row["group"]])
        if not isinstance(output, str) or type(ms) is not int or ms < 0:
            raise ValueError("Bad model response")
        row.update(output=output, ms=ms)
        if row["group"] == "reason":
            row.update(annotate(row, reviews or {}))
        else:
            row.update(classify(output, row["expected"]))
    return rows


def check(report):
    if report["model"] != MODEL or report["protocol"] != protocol() or report["quantization"] != "4-bit":
        raise ValueError("Model or protocol differs")
    outputs = iter((r["output"], r["ms"]) for r in report["cases"])
    reviews = {r["id"]: r["review"] for r in report["cases"] if r.get("review")}
    try:
        rows = run(lambda *_: next(outputs), reviews)
    except StopIteration:
        raise ValueError("Missing responses") from None
    if "controls" in report:
        if report["controls"]["protocol"] != control_protocol():
            raise ValueError("Control protocol differs")
        extra = iter((r["reverse"]["output"], r["reverse"]["ms"]) for r in report["cases"] if "reverse" in r)
        try:
            add_controls(rows, lambda *_: next(extra))
        except StopIteration:
            raise ValueError("Missing control response") from None
    if rows != report["cases"] or summarize(rows) != report["summary"]:
        raise ValueError("Inputs, references, grades or counts differ")
    return report["summary"]


def local_predictor(path):
    path = path.resolve(strict=True)
    digest = hashlib.sha256()
    with (path / "model.safetensors").open("rb") as weights:
        for chunk in iter(lambda: weights.read(1024 * 1024), b""):
            digest.update(chunk)
    if digest.hexdigest() != WEIGHTS:
        raise ValueError("Expected the pinned local checkpoint")
    os.environ["HF_HUB_OFFLINE"] = "1"
    from mlx_lm import generate, load
    from mlx_lm.sample_utils import make_sampler
    model, tokenizer = load(str(path), trust_remote_code=False)
    sampler = make_sampler(temp=0.0)

    def predict(chat, limit):
        tokens = tokenizer.apply_chat_template(chat, tokenize=True, add_generation_prompt=True)
        start = time.perf_counter()
        raw = generate(model, tokenizer, prompt=tokens, max_tokens=limit, sampler=sampler, verbose=False)
        return raw, round(1000 * (time.perf_counter() - start))

    return predict


def evaluate(path):
    rows = run(local_predictor(path))
    return dict(model=MODEL, quantization="4-bit", protocol=protocol(),
                environment={k: version(k) for k in ("mlx", "mlx-lm", "transformers")},
                utc=datetime.now(timezone.utc).isoformat(timespec="seconds"), summary=summarize(rows), cases=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", type=Path, nargs="?", const=REPORT)
    mode.add_argument("--model-dir", type=Path)
    parser.add_argument("--controls", type=Path, help="Add independent probes to an existing primary run")
    mode.add_argument("--annotate", type=Path, help="A previously saved run")
    parser.add_argument("--reviews", type=Path, help="A JSON object keyed by draft ID")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if bool(args.model_dir or args.annotate) != bool(args.out) or bool(args.annotate) != bool(args.reviews):
        parser.error("Provide --model-dir and --out, or --annotate, --reviews and --out")
    if args.controls and not args.model_dir:
        parser.error("--controls requires --model-dir and --out")
    if args.out and args.out.exists():
        parser.error("Choose a new file to preserve previous results")
    if args.controls:
        report = json.loads(args.controls.read_text(encoding="utf-8"))
        check(report)
        if "controls" in report:
            parser.error("Use a primary run without controls")
        add_controls(report["cases"], local_predictor(args.model_dir))
        report["controls"] = dict(protocol=control_protocol(),
                                  utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                                  environment={k: version(k) for k in ("mlx", "mlx-lm", "transformers")})
        report["summary"] = summarize(report["cases"])
    elif args.model_dir:
        report = evaluate(args.model_dir)
    elif args.annotate or args.check:
        report = json.loads((args.annotate or args.check).read_text(encoding="utf-8"))
        check(report)
        if args.annotate:
            reviews = json.loads(args.reviews.read_text(encoding="utf-8"))
            drafts = {r["id"]: r for r in report["cases"] if r["group"] == "reason"}
            if set(reviews) != set(drafts) or not all(reviews.values()):
                parser.error("Supply one annotation for every draft")
            for r in drafts.values():
                r.update(annotate(r, reviews))
            report["summary"] = summarize(report["cases"])
    else:
        print(json.dumps(protocol(), ensure_ascii=False, indent=2))
        return
    summary = check(report)
    if args.out:
        with args.out.open("x", encoding="utf-8") as target:
            json.dump(report, target, ensure_ascii=False, indent=2)
            target.write("\n")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
