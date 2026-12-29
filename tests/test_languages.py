import tempfile
import unittest

from talent import engine
from talent.store import Store


class LanguageTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.store = Store(folder.name)

    def test_demo_evidence_agrees_and_quotes_are_exact(self):
        for job in engine.jobs():
            en = self.store.view({"lang": "en", "job": job["id"]})
            zh = self.store.view({"job": job["id"]})
            for a, b, resume in zip(en["matches"], zh["matches"], en["resumes"]):
                with self.subTest(job=job["id"], candidate=resume["id"]):
                    self.assertEqual([x["state"] for x in a["items"]], [x["state"] for x in b["items"]])
                    for item in a["items"]:
                        self.assertIn(item["quote"], resume["text"])
                        self.assertNotRegex(item["explanation"], r"[\u3400-\u9fff]")
            self.assertNotRegex(self.store.export({"kind": "evidence", "lang": "en", "job": job["id"]}),
                                r"[\u3400-\u9fff]")

    def test_review_keeps_original_quotes_and_notes_across_languages(self):
        demo = self.store.view({"lang": "en"})
        self.assertEqual(self.store.add(demo["resumes"][0], "resumes")["duplicate"], ["C01"])
        item = demo["matches"][0]["items"][0]
        pair = {"job": "J01", "candidate": "C01", "lang": "en"}
        for mode in ("interview", "brief"):
            draft = self.store.generate(dict(pair, rev=0, mode=mode))
            self.assertIn(item["quote"], draft["text"])
            self.assertNotRegex(draft["text"], r"[\u3400-\u9fff]")
        correction = {"quote": item["quote"], "state": "partial", "explanation": "核实 SQL"}
        self.store.review(dict(pair, rev=0, corrections={item["key"]: correction},
                               status="reviewed", note="Preserve this note."))
        zh = self.store.view({})
        self.assertIn(item["quote"], zh["resumes"][0]["alternate"])
        self.assertEqual(zh["matches"][0]["note"], "Preserve this note.")
        self.assertEqual(zh["matches"][0]["items"][0]["explanation"], "核实 SQL")
        self.assertIn("核实 SQL", self.store.generate(dict(pair, rev=1))["text"])

    def test_custom_data_never_uses_the_demo_translation(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        store = Store(folder.name, empty=True)
        source = {"title": "岗位管理", "text": "独立维护 SQL 周报。"}
        store.add(source, "resumes")
        self.assertEqual(store.view({"lang": "en"})["resumes"][0]["text"], source["text"])
