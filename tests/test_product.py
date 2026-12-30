"""Product replay, bilingual workflow and new ownership regressions."""
from tempfile import TemporaryDirectory
from unittest import TestCase

from evaluate_product import evaluate
from talent import agent, engine
from talent.store import Store


class EvidenceContracts(TestCase):
    def assess(self, job, text, key):
        items = engine.match(engine.jobs()[job-1], {"text": text})
        return next(i for i in items if i["key"] == key)

    def test_source_spans_survive_a_change_of_owner(self):
        for raw in ("我负责人才寻访，同事维护面试日历。", "同事维护面试日历，我负责人才寻访。"):
            actual = self.assess(3, raw, "sourcing")
            self.assertEqual((actual["state"], actual["quote"]), ("direct", "我负责人才寻访"))
        other = self.assess(3, "同事开展人才寻访，我维护面试日历。", "sourcing")
        self.assertNotEqual(other["state"], "direct")

    def test_negative_directive_passive_plan_and_conflict_never_enter_summary(self):
        for raw in (
            "我每天登记商品主图，未跟踪库存预警。",
            "低库存告警由仓库跟踪，我只归档主图。",
            "我计划监控库存告警。",
            "我监控库存告警。其实我未监控库存告警。",
            "The warehouse monitored inventory alerts.",
            "Inventory alerts were monitored by the warehouse.",
            "I didn't monitor inventory alerts.",
        ):
            with self.subTest(raw=raw):
                job = engine.jobs()[1]
                resume = dict(id="Check", text=raw)
                items = agent.evidence(job, resume)
                item = next(i for i in items if i["key"] == "inventory")
                self.assertNotEqual(item["state"], "direct")
                self.assertNotIn("库存跟踪", agent.compose(job, resume, items)["summary"].split("。")[0])

    def test_compound_requirement_needs_verification_in_the_cited_text(self):
        initial = "我排查重复订单。"
        for extra in ("", "修正后由同事验证订单数，我未参与复查。", "修正后我未复查订单数。"):
            self.assertEqual(self.assess(1, initial + extra, "order_check")["state"], "partial")
        complete = initial + "修正后我复查了订单数"
        item = self.assess(1, complete, "order_check")
        self.assertEqual((item["state"], item["quote"]), ("direct", complete))
        plain = {"required": ["order_check"], "preferred": [], "text": "排查订单异常"}
        self.assertEqual(engine.match(plain, dict(text=initial))[0]["state"], "direct")

    def test_shared_verb_keeps_frequency_with_the_right_tool(self):
        for text, expected in [("我独立维护 Excel 日报和 SQL 周报。", "direct"),
                               ("我独立维护 Excel 周报和 SQL 日报。", "partial")]:
            self.assertEqual(self.assess(1, text, "sql_weekly")["state"], expected)

    def test_bilingual_warehouse_example_on_store_and_manager_brief(self):
        with TemporaryDirectory() as folder:
            store = Store(folder)
            for lang, source, word in [
                ("zh", "我更新上架商品的规格和主图，配置并上线折扣活动，用 Excel 核对两店消耗。低库存告警由仓库跟踪，我只归档主图。", "仓库"),
                ("en", "I updated product listings, launched a promotional campaign and reconciled store spend in Excel. The warehouse monitored inventory alerts. I only filed product images.", "warehouse")
            ]:
                code, = store.add({"title": "Example", "text": source}, "resumes")["added"]
                query = dict(job="J02", candidate=code, lang=lang)
                items = next(r for r in store.view(query)["matches"] if r["candidate"] == code)["items"]
                self.assertEqual([i["state"] for i in items], ["direct", "direct", "partial", "direct"])
                self.assertIn(word, items[2]["quote"])
                draft = store.generate(dict(query, rev=0))
                self.assertNotIn("[E3]", draft["summary"].split("。")[0].split(".")[0])
                self.assertIn(word, draft["text"])

    def test_product_replay_preserves_historical_results_and_false_reasons(self):
        record = evaluate(details=True)
        old, current = (record[k] for k in ("original_rules", "current_rules"))
        self.assertEqual(record["qwen_recorded"]["match"]["rewrite"], 19)
        self.assertEqual((old["match"]["correct"], old["match"]["exact"]), (14, 13))
        m07 = next(r for r in old["history"] if r["id"] == "M07")
        self.assertTrue(m07["correct"])
        self.assertEqual((m07["extra"], m07["missed"]), (["inventory"], ["promotion"]))
        self.assertEqual([current[k]["exact"] for k in ("screen", "match", "reason")], [24, 20, 12])
        self.assertEqual((old["reason"]["exact"], current["reason"]["items"]), (10, 46))
        self.assertFalse(current["variant"]["extra"])
        self.assertGreaterEqual(current["variant"]["exact"], 21)
