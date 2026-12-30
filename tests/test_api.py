"""Use a temporary SQLite database and a real ephemeral loopback HTTP server."""

import csv
import json
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPConnection
from io import StringIO
from tempfile import TemporaryDirectory
from threading import Barrier, Thread
from unittest import TestCase
from urllib.parse import urlencode

from talent.server import Server


class ApiTests(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name
        self.start()
        self.pair = {"job": "J01", "candidate": "C01", "rev": 0}
        self.review = dict(
            self.pair,
            status="followup",
            note="请补充去重后的核对过程。",
            corrections={
                "order_check": {
                    "state": "partial",
                    "quote": "排查重复记录",
                    "explanation": "仍需复查修正结果。",
                }
            },
        )

    def start(self, empty=False):
        server = Server(0, self.folder, empty=empty)
        self.addCleanup(server.server_close)
        self.address = server.server_address
        thread = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True)
        thread.start()
        self.addCleanup(thread.join, 2)
        self.addCleanup(server.shutdown)

    def request(self, method, path, status=200, body=None, headers=None):
        conn = HTTPConnection(*self.address, timeout=5)
        try:
            conn.request(method, path, body=body, headers=headers or {})
            response = conn.getresponse()
            raw = response.read()
            self.assertEqual(int(response.headers["Content-Length"]), len(raw))
            self.assertEqual(response.headers["Cache-Control"], "no-store")
            if status is not None:
                self.assertEqual(response.status, status, (path, raw[:200]))
            if response.headers.get_content_type() == "application/json":
                obj = json.loads(raw)
                if response.status >= 400:
                    self.assertTrue(obj["error"])
                return (response.status, obj) if status is None else obj
            return response.headers, raw
        finally:
            conn.close()

    def get(self, resource="view", status=200, **params):
        return self.request(
            "GET", "/api/" + resource + ("?" + urlencode(params) if params else ""), status
        )

    def post(self, resource, payload, status=200):
        return self.request(
            "POST",
            "/api/" + resource,
            status,
            json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            {"Content-Type": "application/json", "X-Talent": "1"},
        )

    def download(self, kind, **params):
        headers, raw = self.get("export", kind=kind, **params)
        self.assertEqual(headers.get_content_type(), "text/csv")
        self.assertIn("talent-" + kind + ".csv", headers["Content-Disposition"])
        self.assertTrue(raw.startswith(b"\xef\xbb\xbf"))
        return raw.decode("utf-8-sig")

    def test_empty_workspace_accepts_documents_in_either_order(self):
        for first in ("job", "resume"):
            with self.subTest(first=first):
                folder = TemporaryDirectory()
                self.addCleanup(folder.cleanup)
                self.folder = folder.name
                self.start(empty=True)
                empty = self.get()
                self.assertFalse(
                    empty["jobs"] or empty["resumes"] or empty["matches"] or empty["other"]
                )
                docs = {
                    "job": {
                        "title": "测试岗位",
                        "text": "使用 SQL 查询订单数据。",
                        "required": ["sql"],
                    },
                    "resume": {"title": "测试履历", "text": "使用 SQL 查询本月订单数据。"},
                }
                self.post(first, docs.pop(first))
                self.assertFalse(self.get()["matches"])
                kind, doc = docs.popitem()
                self.post(kind, doc)
                loaded = self.get()
                self.assertEqual((loaded["job"], loaded["candidate"]), ("J01", "C01"))
                self.assertEqual(len(loaded["matches"]), 1)
                self.assertEqual(loaded["matches"], loaded["other"])
                brief = self.post("generate", self.pair)
                self.assertEqual(brief["sections"][0]["state"], "direct")

    def test_jd_extraction_confirmation_and_repeat_import(self):
        text = "需要使用 SQL 取数并上线经营看板。熟悉 Excel 优先。"
        suggested = self.post("extract", {"text": text})["keys"]
        self.assertEqual(suggested, ["sql", "dashboard", "spreadsheet"])
        # Suggestions are editable. Only the approved requirements should be matched.
        job = {
            "title": "门店数据支持",
            "text": text,
            "required": ["dashboard"],
            "preferred": ["sql"],
        }
        (key,) = self.post("job", job)["added"]
        self.assertEqual(self.post("job", job), {"added": [], "duplicate": [key]})
        view = self.get(job=key, candidate="C08")
        self.assertEqual(view["job"], key)
        items = next(p for p in view["matches"] if p["candidate"] == "C08")["items"]
        self.assertEqual(
            [(i["key"], i["required"]) for i in items], [("dashboard", True), ("sql", False)]
        )
        self.assertTrue(all(i["state"] == "direct" for i in items))
        self.assertEqual(len(view["jobs"]), 6)
        self.assertFalse(view["jobs"][-1]["demo"])

    def test_resume_csv_single_paste_and_duplicates(self):
        template = self.download("template")
        self.assertEqual(next(csv.reader(StringIO(template))), ["title", "text"])
        imported = self.post("resume", {"csv": "\ufeff" + template})
        self.assertEqual(len(imported["added"]), 2)
        self.assertEqual(self.post("resume", {"csv": template})["duplicate"], imported["added"])
        text = "每周跟踪库存预警。\n负责执行促销活动，核对活动预算。"
        first = self.post("resume", {"title": "测试履历", "text": text})["added"][0]
        again = self.post("resume", {"title": "另一标签", "text": text.replace("\n", "\r\n")})
        self.assertEqual(again, {"added": [], "duplicate": [first]})
        view = self.get(job="J02", candidate=first)
        self.assertEqual(view["resumes"][-1]["text"], text)
        self.assertFalse(view["resumes"][-1]["demo"])
        items = view["matches"][-1]["items"]
        self.assertEqual(next(i for i in items if i["key"] == "inventory")["state"], "direct")

    def test_invalid_csv_is_atomic(self):
        before = self.get()["resumes"]
        for csv_text in [
            "title,text\n样例,有一条有效履历\n缺少一列",
            "text,title\n列顺序,有误",
            "title,text\n样例,\n",
            "title,text\n",
            "title,text\n" + "样例,超过行数\n" * 101,
            'title,text\n样例,"引号未结束',
        ]:
            with self.subTest(prefix=csv_text[:35]):
                self.post("resume", {"csv": csv_text}, 400)
        self.assertEqual(self.get()["resumes"], before)

    def test_each_job_has_its_own_workflow(self):
        self.post("review", self.review)
        view = self.get(job="J04", candidate="C01")
        self.assertEqual(len(view["other"]), 5)
        by_job = {p["job"]: p for p in view["other"]}
        self.assertEqual(by_job["J01"]["rev"], 1)
        self.assertEqual(by_job["J04"]["rev"], 0)
        self.assertEqual(by_job["J04"]["status"], "pending")
        self.assertFalse(by_job["J04"]["history"])
        self.assertNotIn("order_check", [i["key"] for i in by_job["J04"]["items"]])
        self.assertEqual(view["matches"][0], by_job["J04"])
        for p in self.get()["matches"][1:]:
            self.assertFalse(p["history"])

    def test_brief_and_questions_use_current_evidence(self):
        brief = self.post("generate", self.pair)
        self.assertEqual(brief["mode"], "brief")
        self.assertIn("排查重复记录", brief["text"])
        self.assertEqual([i["id"] for i in brief["sections"]], ["E1", "E2", "E3"])
        interview = self.post("generate", dict(self.pair, mode="interview"))
        self.assertEqual(interview["sections"][0]["id"], "E1")
        for item in interview["sections"]:
            self.assertIn(item["question"], interview["text"])
            self.assertIn("[" + item["id"] + "]", interview["text"])
        forged = dict(self.pair, items=[{"quote": "凭空增加的经历", "state": "direct"}])
        self.assertNotIn("凭空增加的经历", self.post("generate", forged)["text"])

    def test_revisions_refresh_output_and_survive_reopen(self):
        saved = self.post("review", self.review)
        self.assertEqual(saved["rev"], 1)
        corrected = saved["items"][1]
        self.assertEqual((corrected["auto"], corrected["state"]), ("partial", "partial"))
        self.assertTrue(corrected["revised"])
        self.assertNotEqual(corrected["original"], corrected["quote"])
        self.post("review", self.review, 409)
        self.post("generate", self.pair, 409)
        changed = self.post("generate", dict(self.pair, rev=1))
        self.assertIn("仍需复查修正结果", changed["text"])
        self.assertEqual(changed["rev"], 1)
        self.start(empty=True)
        self.assertEqual(self.get()["matches"][0], saved)
        current = self.post("review", dict(self.review, rev=1, status="reviewed", corrections={}))
        self.assertEqual([v["rev"] for v in current["history"]], [1, 2])
        self.assertEqual(current["items"][1]["state"], "partial")
        self.assertFalse(current["items"][1]["revised"])
        self.assertNotIn("仍需复查修正结果", self.post("generate", dict(self.pair, rev=2))["text"])

    def test_review_can_still_downgrade_a_direct_finding(self):
        # C01 now starts uncertain. Use C02 to test the direct-to-verify path.
        pair = dict(self.pair, candidate="C02")
        correction = dict(state="partial", quote="核对订单明细", explanation="需再次确认复查细节")
        saved = self.post("review", dict(pair, status="followup", note="就原文追加核实",
                                         corrections={"order_check": correction}))
        item = saved["items"][1]
        self.assertEqual((item["auto"], item["state"]), ("direct", "partial"))
        draft = self.post("generate", dict(pair, rev=1))
        self.assertIn("需再次确认复查细节", draft["text"])
        self.assertNotIn("排查订单异常", draft["summary"].split("。")[0])

    def test_racing_review_writes_have_one_winner(self):
        barrier = Barrier(2)

        def submit(suffix):
            barrier.wait(timeout=5)
            return self.post("review", dict(self.review, note="模拟修订 " + suffix), status=None)

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(submit, ["甲", "乙"]))
        self.assertEqual(sorted(status for status, _ in results), [200, 409])
        saved = next(v for status, v in results if status == 200)
        self.assertEqual(self.get()["matches"][0]["note"], saved["note"])
        self.assertEqual(len(saved["history"]), 1)

    def test_evidence_export_uses_selected_rows_and_escapes_formulas(self):
        self.post("review", dict(self.review, note="=1+1"))
        data = self.download("evidence", job="J01", ids="C01,C02")
        rows = list(csv.DictReader(StringIO(data)))
        self.assertEqual(len(rows), 6)
        self.assertEqual({r["履历编号"] for r in rows}, {"C01", "C02"})
        item = next(r for r in rows if r["履历编号"] == "C01" and r["能力"] == "排查订单异常")
        self.assertEqual(item["修订号"], "1")
        self.assertEqual(item["初始状态"], "待核实")
        self.assertEqual(item["当前状态"], "待核实")
        self.assertEqual(item["原文证据"], "排查重复记录")
        self.assertEqual(item["复核备注"], "'=1+1")
        self.get("export", 400, kind="evidence", ids="C01,C99")
        self.get("export", 400, kind="unknown")

    def test_reject_unrelated_quotes_or_invalid_review_states(self):
        original = self.review["corrections"]["order_check"]
        for patch in (
            {"status": "hire"},
            {"note": " "},
            {"corrections": {"dashboard": original}},
            {"corrections": {"order_check": dict(original, quote="不在此份简历中")}},
            {"corrections": {"order_check": dict(original, state="missing")}},
            {"corrections": {"order_check": dict(original, state="direct", quote="")}},
            {"corrections": {"order_check": dict(original, explanation="")}},
            {"corrections": {"order_check": dict(original, state="invented")}},
        ):
            self.post("review", {**self.review, **patch}, 400)
        self.assertEqual(self.get()["matches"][0]["rev"], 0)
        self.post("review", dict(self.review, rev=False), 409)
        self.post("review", dict(self.review, candidate="C99"), 404)

    def test_invalid_payloads_and_unknown_documents(self):
        self.post("extract", {"text": "  "}, 400)
        self.post("resume", {"title": "样例", "text": "非打印字符\x00"}, 400)
        self.post("resume", {"title": "样例", "text": "文" * 12001}, 400)
        for required, preferred in (
            ([], []),
            (["sql"], ["sql"]),
            (["unknown"], []),
            (["sql"], [False]),
        ):
            self.post(
                "job", dict(title="测试", text="查询", required=required, preferred=preferred), 400
            )
        self.post("generate", dict(self.pair, mode="decision"), 400)
        self.post("generate", dict(self.pair, use_model=True), 400)
        self.post("generate", dict(self.pair, use_model="false"), 400)
        self.get(status=404, job="J99")
        self.get(status=404, candidate="C99")
        self.get("unknown", 404)
        self.post("unknown", {}, 404)

    def test_local_http_boundaries(self):
        headers = {"Content-Type": "application/json", "X-Talent": "1"}
        self.request("POST", "/api/review", 403, b"{}", {"Content-Type": "application/json"})
        self.request(
            "POST", "/api/review", 403, b"{}", dict(headers, Origin="https://example.invalid")
        )
        self.request("GET", "/api/view", 403, headers={"Host": "example.invalid"})
        self.request("GET", "/api/view?job=J01&job=J02", 400)
        for body in (
            b'{"rev":0,"rev":1}',
            b"[]",
            b'{"rev":NaN}',
            b'{"rev":1e999}',
            b'{"rev":"\\ud800"}',
        ):
            self.request("POST", "/api/review", 400, body, headers)
        self.request("GET", "/talent.sqlite3", 404)
