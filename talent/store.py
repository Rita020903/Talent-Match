"""Immutable job and resume snapshots. Corrections are scoped to a single pair."""

from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
import csv
import io
import json
import sqlite3
import unicodedata

from . import agent, engine, english


class Conflict(ValueError):
    pass


class Missing(LookupError):
    pass


def encode(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":"))


def clean(text, label, limit=8000, optional=False):
    if (
        not isinstance(text, str)
        or len(text) > limit
        or any(unicodedata.category(c) in ("Cc", "Cs", "Cf") and c not in "\r\n\t" for c in text)
    ):
        raise ValueError(f"{label}需要 {limit} 字以内的有效文本。")
    text = text.strip().replace("\r\n", "\n").replace("\r", "\n")
    if not text and not optional:
        raise ValueError(f"请填写{label}。")
    return text


def document(data):
    if not isinstance(data, dict):
        raise ValueError("请提交一份文档。")
    title = clean(data.get("title"), "标题", 64)
    if "\n" in title or "\t" in title:
        raise ValueError("标题须为单行文本。")
    return dict(title=title, text=clean(data.get("text"), "正文", 12000))


def job_doc(data):
    doc = document(data)
    a, b = data.get("required"), data.get("preferred", [])
    if not isinstance(a, list) or not a or not isinstance(b, list):
        raise ValueError("至少选择一项核心要求。")
    keys = a + b
    if any(not isinstance(k, str) or k not in engine.SKILLS for k in keys) or len(set(keys)) != len(
        keys
    ):
        raise ValueError("岗位要求不能重复，请从能力库中选择。")
    if len(keys) > 10:
        raise ValueError("每份 JD 最多选 10 项能力。")
    return dict(**doc, required=a, preferred=b)


def safe(cell):
    if isinstance(cell, str) and unicodedata.normalize("NFKC", cell).lstrip().startswith(
        ("=", "+", "-", "@")
    ):
        return "'" + cell
    return cell


def csv_text(rows):
    stream = io.StringIO(newline="")
    writer = csv.writer(stream)
    writer.writerows([safe(v) for v in row] for row in rows)
    return stream.getvalue()


def parse_batch(text):
    if not isinstance(text, str) or len(text) > 1000000:
        raise ValueError("CSV 最多 100 万字符。")
    reader = csv.reader(io.StringIO(text.removeprefix("\ufeff"), newline=""), strict=True)
    try:
        if next(reader, None) != ["title", "text"]:
            raise ValueError("表头须为 title,text。")
        result = []
        for row in reader:
            if not row:
                continue
            if len(row) != 2:
                raise ValueError("每行需要标题和履历正文两列。")
            result.append(document(dict(title=row[0], text=row[1])))
            if len(result) > 100:
                raise ValueError("单次最多导入 100 份履历。")
        if not result:
            raise ValueError("没有履历正文。")
        return result
    except (csv.Error, ValueError) as exc:
        raise ValueError(f"CSV 第 {reader.line_num} 行有误。{exc}") from None


def find(items, key):
    value = next((x for x in items if x["id"] == key), None)
    if value is None:
        raise Missing("未找到指定的岗位或履历。")
    return value


def pair(job, resume, history, en=False):
    current = history[-1] if history else None
    items = agent.evidence(job, resume, current)
    if en:
        english.localize_items(items)
    for item in items:
        item["question"] = engine.follow_up(item, en)
    return {
        "candidate": resume["id"],
        "job": job["id"],
        "title": resume["title"],
        "items": items,
        "status": current["status"] if current else "pending",
        "rev": len(history),
        "note": current["note"] if current else "",
        "history": history,
    }


def revision(payload, job, resume, history):
    if type(payload.get("rev")) is not int or payload["rev"] != len(history):
        raise Conflict("已有新复核，请刷新后核对最新记录。")
    status = payload.get("status")
    if not isinstance(status, str) or status not in agent.STATUS:
        raise ValueError("请选择复核状态。")
    note = clean(payload.get("note", ""), "复核说明", 800)
    edits = payload.get("corrections", {})
    if not isinstance(edits, dict):
        raise ValueError("证据修订须按能力提交。")
    known = {i["key"]: i for i in agent.evidence(job, resume)}
    changes = {}
    for key, v in edits.items():
        if key not in known or not isinstance(v, dict):
            raise ValueError("只能修订当前岗位的要求。")
        state = v.get("state")
        if not isinstance(state, str) or state not in agent.STATES:
            raise ValueError("证据状态无效。")
        explanation = clean(v.get("explanation"), "修订依据", 400)
        quote = clean(v.get("quote", ""), "履历原文", 800, optional=state == "missing")
        allowed = [resume["text"]]
        if resume.get("demo") and resume["id"] in english.RESUMES:
            allowed += [english.RESUMES[resume["id"]][1], find(engine.resumes(), resume["id"])["text"]]
        if not any(quote in source for source in allowed):
            raise ValueError("引用须逐字来自这份履历。")
        if state == "missing" and quote:
            raise ValueError("未提及时请清空原文引用。")
        changes[key] = dict(state=state, quote=quote, explanation=explanation)
    return dict(
        status=status,
        note=note,
        corrections=changes,
        rev=len(history) + 1,
        at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
    )


class Store:
    def __init__(self, folder, empty=False, model=None):
        folder = Path(folder)
        folder.mkdir(exist_ok=True, parents=True)
        self.path = folder / "talent.sqlite3"
        self.model = model
        with self.connect(True) as db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS corpus (singleton INTEGER PRIMARY KEY CHECK(singleton=1), docs TEXT NOT NULL)"
            )
            db.execute(
                "CREATE TABLE IF NOT EXISTS reviews (job TEXT, candidate TEXT, rev INTEGER, payload TEXT NOT NULL, PRIMARY KEY(job,candidate,rev))"
            )
            if db.execute("SELECT 1 FROM corpus").fetchone() is None:
                docs = {
                    "jobs": [] if empty else engine.jobs(),
                    "resumes": [] if empty else engine.resumes(),
                }
                for collection in docs.values():
                    for item in collection:
                        item["demo"] = True
                db.execute("INSERT INTO corpus VALUES(1,?)", (encode(docs),))

    @contextmanager
    def connect(self, write=False):
        db = sqlite3.connect(self.path, timeout=12)
        try:
            with db:
                db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
                yield db
        finally:
            db.close()

    @staticmethod
    def docs(db, en=False):
        docs = json.loads(db.execute("SELECT docs FROM corpus").fetchone()[0])
        if en:
            english.localize(docs)
        return docs

    def add(self, data, kind):
        jobs = kind == "jobs"
        if jobs:
            batch = [job_doc(data)]
        elif "csv" in data:
            batch = parse_batch(data["csv"])
        else:
            batch = [document(data)]
        added = []
        duplicate = []
        with self.connect(True) as db:
            docs = self.docs(db)
            docs_list = docs[kind]
            # Both language editions describe the same immutable demo records.
            samples = [dict(r) for r in docs_list if r["demo"]]
            english.localize({"jobs": samples if jobs else [], "resumes": [] if jobs else samples})
            for doc in batch:
                old = next(
                    (
                        r
                        for r in docs_list + samples
                        if all(r[k] == v for k, v in doc.items() if jobs or k != "title")
                    ),
                    None,
                )
                if old:
                    duplicate.append(old["id"])
                    continue
                if len(docs_list) >= (40 if jobs else 300):
                    raise ValueError("演示库最多保留 40 个岗位、300 份履历。请另建数据目录。")
                prefix = "J" if jobs else "C"
                key = f"{prefix}{len(docs_list) + 1:02d}"
                if any(r["id"] == key for r in docs_list):
                    raise Conflict("编号冲突，请重新载入。")
                docs_list.append(dict(**doc, id=key, demo=False))
                added.append(key)
            db.execute("UPDATE corpus SET docs=? WHERE singleton=1", (encode(docs),))
        return dict(added=added, duplicate=duplicate)

    def get_pair(self, db, params):
        docs = self.docs(db, params.get("lang") == "en")
        job = find(docs["jobs"], params.get("job"))
        resume = find(docs["resumes"], params.get("candidate"))
        history = [
            json.loads(r[0])
            for r in db.execute(
                "SELECT payload FROM reviews WHERE job=? AND candidate=? ORDER BY rev",
                (job["id"], resume["id"]),
            )
        ]
        return job, resume, history

    def review(self, data):
        with self.connect(True) as db:
            job, resume, history = self.get_pair(db, data)
            entry = revision(data, job, resume, history)
            db.execute(
                "INSERT INTO reviews VALUES (?,?,?,?)",
                (job["id"], resume["id"], entry["rev"], encode(entry)),
            )
            return pair(job, resume, [*history, entry], data.get("lang") == "en")

    def generate(self, data):
        with self.connect() as db:
            job, resume, history = self.get_pair(db, data)
        if type(data.get("rev")) is not int or data["rev"] != len(history):
            raise Conflict("复核已更新，请重新加载后生成。")
        if type(data.get("use_model", False)) is not bool:
            raise ValueError("请选择生成方式。")
        if data.get("use_model") and not self.model:
            raise ValueError("尚未配置本机模型。")
        en = data.get("lang") == "en"
        p = pair(job, resume, history, en)
        answer = agent.compose(
            job,
            resume,
            p["items"],
            data.get("mode", "brief"),
            self.model if data.get("use_model") else None,
            en=en,
        )
        with self.connect() as db:
            if len(self.get_pair(db, data)[2]) != p["rev"]:
                raise Conflict("生成期间复核已更新，请重新加载。")
        return dict(**answer, job=job["id"], candidate=resume["id"], rev=p["rev"])

    def view(self, q):
        en = q.get("lang") == "en"
        with self.connect() as db:
            docs = self.docs(db, en)
            jobs, resumes = docs["jobs"], docs["resumes"]
            job = find(jobs, q.get("job") or jobs[0]["id"]) if jobs else None
            candidate = find(resumes, q.get("candidate") or resumes[0]["id"]) if resumes else None
            history = {}
            if job:
                for j, c, v in db.execute(
                    "SELECT job,candidate,payload FROM reviews WHERE job=? OR candidate=? ORDER BY rev",
                    (job["id"], candidate["id"] if candidate else ""),
                ):
                    history.setdefault((j, c), []).append(json.loads(v))

        def fetch(j, c):
            return pair(j, c, history.get((j["id"], c["id"]), []), en)

        matches = [fetch(job, r) for r in resumes] if job else []
        other = [fetch(j, candidate) for j in jobs] if candidate else []
        # Keep quoted text accessible after a reviewer switches languages.
        for r in resumes:
            if r.get("demo") and r["id"] in english.RESUMES:
                other_text = (find(engine.resumes(), r["id"])["text"] if en
                              else english.RESUMES[r["id"]][1])
                if any(edit["quote"] not in r["text"] for (j, c), records in history.items()
                       if c == r["id"] for rev in records for edit in rev["corrections"].values()):
                    r["alternate"] = other_text
        labels = english if en else agent
        return dict(
            **docs,
            matches=matches,
            other=other,
            job=job["id"] if job else "",
            candidate=candidate["id"] if candidate else "",
            skills={k: dict(engine.SKILLS[k], name=name, question=question)
                    for k, (name, question) in english.SKILLS.items()} if en else engine.SKILLS,
            states=labels.STATES,
            statuses=labels.STATUS,
            model=bool(self.model),
            modes=labels.MODES,
        )

    def export(self, q):
        kind = q.get("kind")
        en = q.get("lang") == "en"
        if kind == "template" and en:
            return csv_text([
                ["title", "text"],
                ["Store analytics", "Independently maintained a weekly SQL report. Investigated duplicate orders."],
                ["Campaign planning", "Ran a promotional campaign and reviewed conversion rates."],
            ])
        if kind == "template":
            return csv_text(
                [
                    ["title", "text"],
                    ["库存分析示例", "独立维护 SQL 周报。对订单按编号去重，排查重复记录。"],
                    ["活动策划示例", "负责制定促销活动方案，回顾活动转化率。"],
                ]
            )
        if kind != "evidence":
            raise ValueError("导出类型无效。")
        result = self.view(q)
        selected = set(q.get("ids", "").split(",")) if q.get("ids") else set()
        if selected - {r["candidate"] for r in result["matches"]}:
            raise ValueError("所选履历不存在。")
        rows = [
            [
                "岗位编号",
                "岗位",
                "履历编号",
                "能力",
                "类别",
                "初始状态",
                "当前状态",
                "原文证据",
                "判断依据",
                "面试追问",
                "复核状态",
                "复核备注",
                "修订号",
            ]
        ]
        if en:
            rows[0] = ["Job ID", "Job", "Resume ID", "Skill", "Priority", "Initial status",
                       "Current status", "Source quote", "Rationale", "Interview question",
                       "Review status", "Review note", "Revision"]
        for row in result["matches"]:
            if selected and row["candidate"] not in selected:
                continue
            job = find(result["jobs"], row["job"])
            for item in row["items"]:
                rows.append(
                    [
                        job["id"],
                        job["title"],
                        row["candidate"],
                        item["name"],
                        (("Core" if item["required"] else "Preferred") if en
                         else ("核心" if item["required"] else "加分")),
                        result["states"][item["auto"]],
                        result["states"][item["state"]],
                        item["quote"],
                        item["explanation"],
                        item["question"],
                        result["statuses"][row["status"]],
                        row["note"],
                        row["rev"],
                    ]
                )
        return csv_text(rows)
