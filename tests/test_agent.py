"""Check both deterministic drafts and the opt-in local model adapter."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from tempfile import TemporaryDirectory
import threading
from unittest import TestCase
from unittest.mock import patch
from talent import agent, engine
from talent.store import Store, Conflict


class SyntheticEndpoint(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        self.server.request_data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        reply = json.dumps(
            {"choices": [{"message": {"content": json.dumps(self.server.plan)}}]}
        ).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(reply)))
        self.end_headers()
        self.wfile.write(reply)


class DraftTests(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.store = Store(tmp.name)
        self.q = dict(job="J01", candidate="C01", rev=0)

    def test_followups_reflect_the_quote_and_the_saved_revision(self):
        for lang in ("zh", "en"):
            rows = self.store.view(dict(job="J01", lang=lang))["matches"][:3]
            questions = [p["items"][0]["question"] for p in rows]
            self.assertEqual(len(set(questions)), 3)
            self.assertIn("tool" if lang == "en" else "工具", questions[0])
            self.assertIn("refund" if lang == "en" else "退款", questions[1])
            self.assertIn("SQL", questions[2])
            for row, question in zip(rows, questions):
                guide = self.store.generate(dict(self.q, candidate=row["candidate"],
                                                 mode="interview", lang=lang))
                self.assertIn(question, guide["text"])
        changed = self.store.review(dict(self.q, status="followup", note="需要补充实例",
                                   corrections={"sql_weekly": dict(state="missing", quote="",
                                                                    explanation="没有可用引文")}))
        question = changed["items"][0]["question"]
        self.assertIn("是否有", question)
        self.assertIn(question, self.store.generate(dict(self.q, rev=1, mode="interview"))["text"])

    def test_no_unsupported_ownership_in_either_draft(self):
        for lang, source in (
            ("zh", "同事独立维护 SQL 周报，我只做图表美化。"),
            ("en", "My colleague independently maintained a weekly SQL report, I formatted charts."),
        ):
            [candidate] = self.store.add({"title": "Example", "text": source}, "resumes")["added"]
            for mode in ("brief", "interview"):
                draft = self.store.generate(dict(self.q, candidate=candidate, lang=lang, mode=mode))
                item = next(x for x in draft["sections"] if x["id"] == "E1")
                self.assertEqual(item["state"], "partial")
                self.assertNotIn("可重点介绍", draft["summary"])
                self.assertNotIn("provides evidence of", draft["summary"])
                self.assertIn("同事" if lang == "zh" else "colleague", item["text"])
                self.assertIn("你" if lang == "zh" else "you", item["question"])
                if lang == "en":
                    self.assertNotRegex(draft["text"], r"[\u3400-\u9fff]")

    def test_local_http_plan(self):
        with ThreadingHTTPServer(("127.0.0.1", 0), SyntheticEndpoint) as server:
            server.plan = {
                "order": ["E1", "E3", "E2"],
                "angles": {"E1": "task", "E2": "check", "E3": "ownership"},
            }
            thread = threading.Thread(target=server.serve_forever, args=(0.01,), daemon=True)
            thread.start()
            try:
                self.store.model = (
                    f"http://127.0.0.1:{server.server_port}/v1/chat/completions",
                    "test-model",
                )
                self.assertEqual(self.store.generate(self.q)["source"], "本机规则")
                self.assertFalse(hasattr(server, "request_data"))
                result = self.store.generate(dict(self.q, use_model=True))
                self.assertIn("本机模型编排", result["source"])
                self.assertEqual([i["id"] for i in result["sections"]], server.plan["order"])
                self.assertEqual(server.request_data["model"], "test-model")
                self.assertNotIn("C01", server.request_data["messages"][1]["content"])
                server.plan["order"] = ["E1", "E1", "虚构证据"]
                fallback = self.store.generate(dict(self.q, use_model=True))
                self.assertIn("切回", fallback["source"])
                self.assertNotIn("虚构证据", fallback["text"])
            finally:
                server.shutdown()
                thread.join(2)

    def test_local_only(self):
        for address in (
            "https://127.0.0.1:8000/model",
            "http://example.invalid:9000/",
            "http://localhost:9000",
        ):
            with self.assertRaises(ValueError):
                agent.local_plan(address, "test", "brief", [])

    def test_draft_and_review_race(self):
        self.store.model = ("local", "example")

        def change(*args):
            self.store.review(dict(self.q, status="followup", note="需补充说明"))
            raise ValueError("stale")

        with patch.object(agent, "local_plan", side_effect=change):
            with self.assertRaises(Conflict):
                self.store.generate(dict(self.q, use_model=True))

    def test_all_pairs_both_formats(self):
        for j in engine.jobs():
            for r in engine.resumes():
                items = agent.evidence(j, r)
                for m in agent.MODES:
                    d = agent.compose(j, r, items, m)
                    self.assertEqual({x["id"] for x in items}, {x["id"] for x in d["sections"]})
                    for x in items:
                        if x["quote"]:
                            self.assertIn(x["quote"], d["text"])
                        if x["state"] != "direct":
                            self.assertNotIn(
                                x["name"] + " [" + x["id"] + "]",
                                d["summary"].split("包括")[-1].split("。")[0]
                                if "包括" in d["summary"]
                                else "",
                            )
