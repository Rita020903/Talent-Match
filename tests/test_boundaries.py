"""Targeted ownership probes using fictional résumé passages and the J01 fixture."""

from unittest import TestCase

from talent import agent, engine


class OwnershipChecks(TestCase):
    def expect(self, passage, state):
        job = engine.jobs()[0]
        resume = {"id": "Sample", "text": passage}
        evidence = agent.evidence(job, resume)
        item = evidence[0]
        self.assertEqual(item["key"], "sql_weekly")
        self.assertEqual(item["state"], state)
        self.assertIn(item["quote"], passage)
        result = agent.compose(job, resume, evidence)
        self.assertEqual("可重点介绍" in result["summary"], state == "direct")
        return item["quote"]

    def test_another_person_gets_credit(self):
        self.expect("同事独立维护 SQL 周报，我只做图表美化。", "partial")

    def test_different_tasks_are_separate(self):
        for join in ("，", "。", "；"):
            self.expect(f"独立维护 Excel 周报{join}使用 SQL 查询订单。", "partial")

    def test_a_different_reporting_frequency(self):
        self.expect("我独立维护 Excel 周报和 SQL 日报。", "partial")

    def test_colleague_in_progressive_tense(self):
        self.expect("A colleague was independently maintaining a weekly SQL report.", "partial")

    def test_passive_voice(self):
        self.expect("Weekly SQL reports were maintained independently by a supervisor.", "partial")

    def test_recipient_is_not_the_actor(self):
        self.expect("我独立维护 SQL 周报，向主管汇报进度。", "direct")

    def test_two_verbs_one_task(self):
        self.expect("I owned and maintained weekly SQL reports.", "direct")

    def test_later_ownership_has_its_own_quote(self):
        result = self.expect("同事一直独立维护 SQL 周报。交接后，我独立维护 SQL 周报。", "direct")
        self.assertEqual(result, "交接后，我独立维护 SQL 周报")
