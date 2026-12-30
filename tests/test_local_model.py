"""Offline regression checks for the fictional Qwen study. No inference dependency."""
from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from demo.build import build
from evaluate_model import REPORT, SYSTEM, REVERSE, add_controls, check, classify, extract, run
from study_cases import fixtures


class TalentStudy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads(REPORT.read_text(encoding="utf-8"))

    def test_replay(self):
        summary = check(self.report)
        self.assertEqual(set(summary), {"screen", "match", "reason"})
        for name, n in (("screen", 24), ("match", 20)):
            s = summary[name]
            self.assertEqual(s["total"], n)
            self.assertEqual(s["supported"], n//2)
            self.assertEqual(s["passed"]+sum(len(s[k]) for k in ("missed", "overclaim", "invalid")), n)
        self.assertEqual(summary["reason"]["reviewed"], 12)
        self.assertLessEqual(summary["reason"]["passed"], summary["reason"]["exact"])

    def test_balanced_pairs(self):
        rows = {r["id"]: r for r in fixtures()}
        self.assertEqual(len(rows), 56)
        for r in rows.values():
            if r["group"] == "reason":
                self.assertIsNone(r["expected"])
                self.assertIsNone(r["pair"])
                continue
            other = rows[r["pair"]]
            self.assertEqual(other["pair"], r["id"])
            self.assertEqual(other["criteria"], r["criteria"])
            self.assertEqual(other["role"], r["role"])
            self.assertNotEqual(other["resume"], r["resume"])
            self.assertEqual({other["expected"], r["expected"]}, {"SUPPORTED", "VERIFY"})
        for job in ("J01", "J02", "J03", "J04", "J05"):
            matching = [r for r in rows.values() if r["job"] == job and r["group"] == "match"]
            self.assertEqual(len(matching), 4)
            self.assertEqual(sum(r["expected"] == "SUPPORTED" for r in matching), 2)

    def test_raw_generation_is_not_reviewed(self):
        chats = []
        def stub(chat, limit):
            chats.append(chat)
            return "VERIFY", 1
        rows = run(stub)
        self.assertEqual(len(chats), 56)
        for row, messages in zip(rows, chats):
            self.assertEqual(messages, [
                {"role": "system", "content": SYSTEM[row["group"]]},
                {"role": "user", "content": "岗位：{}\n要求：{}\n简历：{}\n{}".format(
                    row["role"], row["criteria"], row["resume"], row["question"])}])
            if row["group"] == "reason":
                self.assertIsNone(row["passed"])
                self.assertEqual(row["status"], "unreviewed")

    def test_misses_are_separate_from_overclaims_and_format_failures(self):
        self.assertEqual(classify("VERIFY", "SUPPORTED")["status"], "missed")
        self.assertEqual(classify("SUPPORTED", "VERIFY")["status"], "overclaim")
        self.assertEqual(classify("SUPPORTED or VERIFY", "SUPPORTED")["status"], "invalid")
        self.assertEqual(classify(" verify\n", "VERIFY")["status"], "correct")
        self.assertEqual(extract("引文：“协助同事”\n理由：未写明独立维护"), "协助同事")
        self.assertIsNone(extract("理由：协助同事"))

    def test_no_silent_annotation_reuse(self):
        draft = deepcopy(self.report)
        draft["cases"][-1]["output"] += "!"
        with self.assertRaises(ValueError):
            check(draft)
        draft = deepcopy(self.report)
        draft["cases"][1]["expected"] = "SUPPORTED"
        with self.assertRaises(ValueError):
            check(draft)

    def test_retest_uses_fresh_chats_and_the_same_work_history(self):
        sent = []
        def capture(chat, limit):
            sent.append(chat)
            return "VERIFY", 0
        rows = fixtures()
        add_controls(rows, capture)
        self.assertEqual(len(sent), 44)
        for r, chat in zip(rows[:44], sent):
            self.assertEqual(len(chat), 2)
            self.assertEqual(chat[0]["content"], REVERSE[r["group"]])
            self.assertEqual(chat[1]["content"], "岗位：{}\n要求：{}\n简历：{}\n{}".format(
                r["role"], r["criteria"], r["resume"], r["question"]))
            self.assertEqual(len(r["engine"]["items"]), 1 if r["group"] == "screen" else
                             2 if r["job"] == "J01" else 3)
        self.assertTrue(all("reverse" not in r for r in rows[44:]))

    def test_saved_control_results(self):
        summary = check(self.report)
        s, m = summary["screen"], summary["match"]
        self.assertEqual((s["passed"], m["passed"]), (12, 10))
        self.assertEqual(s["reverse"]["missed"], ["S08", "S16"])
        self.assertEqual(m["reverse"]["overclaim"], ["M07"])
        self.assertEqual((s["reverse"]["passed"], m["reverse"]["passed"]), (21, 19))
        self.assertEqual((s["engine"]["passed"], m["engine"]["passed"]), (19, 14))
        self.assertEqual(summary["reason"], dict(total=12, exact=0, reviewed=12, supported=2, followup=8, passed=0))
        changed = deepcopy(self.report)
        changed["cases"][0]["reverse"]["output"] = "bad label"
        with self.assertRaises(ValueError):
            check(changed)

    def test_standalone_replay(self):
        with TemporaryDirectory() as temp:
            build(Path(temp))
            for name in ("study.html", "study.js", "study.css", REPORT.name):
                self.assertEqual((Path(temp)/"docs"/name).read_bytes(), (REPORT.parent/name).read_bytes())
