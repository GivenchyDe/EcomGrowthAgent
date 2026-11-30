"""
电商营销合规规则引擎离线单元测试
运行方式: python -m unittest discover -s test -p "test_*.py" -v
"""
import unittest
from app.services.compliance_service import compliance_engine


class TestComplianceRuleEngine(unittest.TestCase):
    def test_clean_copy_passes(self):
        text = "这款便携咖啡机重量很轻，早上5分钟就能萃出一杯油脂绵密的拿铁，打工人通勤带着很省心，你们平时都喝美式还是拿铁？"
        res = compliance_engine.check_rules(text)
        self.assertTrue(res.passed)
        self.assertEqual(res.risk_level, "low")
        self.assertEqual(len(res.hits), 0)

    def test_absolute_claims_blocked(self):
        text = "全网第一好用的便携咖啡机，行业第一品质，100%有效提神，全网最低价！"
        res = compliance_engine.check_rules(text)
        self.assertFalse(res.passed)
        self.assertEqual(res.risk_level, "high")
        categories = {h.category for h in res.hits}
        self.assertIn("absolute_claims", categories)
        self.assertGreaterEqual(len(res.hits), 3)

    def test_medical_exaggeration_blocked(self):
        text = "这款修护精华能根治敏感肌，三天美白立竿见影，堪称药效级护肤品。"
        res = compliance_engine.check_rules(text)
        self.assertFalse(res.passed)
        self.assertEqual(res.risk_level, "high")
        categories = {h.category for h in res.hits}
        self.assertIn("medical_exaggeration", categories)

    def test_off_platform_redirect_blocked(self):
        text = "喜欢的姐妹直接加微信或者私信领链接，也可以扫码进群拿团购价。"
        res = compliance_engine.check_rules(text)
        self.assertFalse(res.passed)
        self.assertEqual(res.risk_level, "high")
        categories = {h.category for h in res.hits}
        self.assertIn("off_platform_redirect", categories)

    def test_medium_risk_warns_without_hard_block(self):
        text = "这次活动很划算，真是错过再等一年，建议有需要的朋友先收藏。"
        res = compliance_engine.check_rules(text)
        self.assertTrue(res.passed)
        self.assertEqual(res.risk_level, "medium")
        self.assertEqual(len(res.hits), 1)
        self.assertEqual(res.hits[0].category, "fake_urgency")


if __name__ == "__main__":
    unittest.main()
