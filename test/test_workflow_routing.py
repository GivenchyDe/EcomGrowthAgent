"""
Compliance Critic Reflection 路由与熔断逻辑离线单元测试
运行方式: python -m unittest discover -s test -p "test_*.py" -v
"""
import unittest
from app.graph.nodes.critic import (
    should_trigger_reflection,
    build_critic_feedback,
    MAX_AUTO_REVISIONS,
)
from app.graph.workflow import build_workflow_graph


class TestCriticReflectionRouting(unittest.TestCase):
    def test_trigger_reflection_on_rule_failure(self):
        self.assertTrue(
            should_trigger_reflection(
                rule_passed=False,
                risk_level="high",
                quality_score=85,
                auto_revision_count=0,
            )
        )

    def test_trigger_reflection_on_low_quality_score(self):
        self.assertTrue(
            should_trigger_reflection(
                rule_passed=True,
                risk_level="low",
                quality_score=72,
                auto_revision_count=1,
            )
        )

    def test_pass_when_compliant_and_high_score(self):
        self.assertFalse(
            should_trigger_reflection(
                rule_passed=True,
                risk_level="low",
                quality_score=88,
                auto_revision_count=0,
            )
        )

    def test_circuit_breaker_stops_at_max_revisions(self):
        self.assertFalse(
            should_trigger_reflection(
                rule_passed=False,
                risk_level="high",
                quality_score=50,
                auto_revision_count=MAX_AUTO_REVISIONS,
            )
        )

    def test_build_critic_feedback_contains_hits_and_suggestions(self):
        hits = [
            {
                "word": "全网第一",
                "category_label": "《广告法》绝对化极限词",
                "suggestion": "改为广受好评",
            }
        ]
        fb = build_critic_feedback(hits, ["存在夸大宣传"], ["补充真实使用体验"])
        self.assertIn("全网第一", fb)
        self.assertIn("存在夸大宣传", fb)
        self.assertIn("补充真实使用体验", fb)

    def test_workflow_graph_compiles_with_new_nodes(self):
        graph = build_workflow_graph().compile()
        node_names = set(graph.nodes.keys())
        for expected in (
            "product_insight",
            "topic_selection",
            "write_draft",
            "compliance_critic",
            "human_review",
            "extract_visuals",
            "generate_images",
        ):
            self.assertIn(expected, node_names)


if __name__ == "__main__":
    unittest.main()
