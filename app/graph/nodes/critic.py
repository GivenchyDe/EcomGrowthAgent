"""
合规与质量质检节点 (Compliance & Quality Critic Agent)
结合确定性《广告法》规则引擎 + LLM-as-a-Judge 语义评分，实现 Reflection 自动反思重写闭环。
"""
from typing import Literal, Dict, Any, List
from langgraph.types import Command

from app.graph.state import AgentState
from app.services import get_llm_service
from app.services.compliance_service import compliance_engine
from app.graph.metrics import MetricsContext, LLMUsage, merge_metrics

MAX_AUTO_REVISIONS = 2
MIN_PASS_SCORE = 80


def should_trigger_reflection(
    rule_passed: bool,
    risk_level: str,
    quality_score: int,
    auto_revision_count: int,
) -> bool:
    """
    纯函数：判断是否触发 Reflection 自动打回重写（便于离线单元测试）
    """
    if auto_revision_count >= MAX_AUTO_REVISIONS:
        return False
    if not rule_passed or risk_level == "high":
        return True
    if quality_score < MIN_PASS_SCORE:
        return True
    return False


def build_critic_feedback(rule_hits: List[Dict[str, Any]], llm_issues: List[str], suggestions: List[str]) -> str:
    """将规则命中项与 LLM 建议组装为清晰的重写指令"""
    parts: List[str] = []
    if rule_hits:
        hit_desc = "；".join(
            f"删除或替换违规词「{h['word']}」（{h['category_label']}，建议：{h['suggestion']}）"
            for h in rule_hits
        )
        parts.append(f"【合规违规项必须修正】{hit_desc}")
    if llm_issues:
        parts.append("【语义与内容问题】" + "；".join(llm_issues))
    if suggestions:
        parts.append("【优化建议】" + "；".join(suggestions))
    return "\n".join(parts)


async def compliance_critic_node(
    state: AgentState,
) -> Command[Literal["write_draft", "human_review"]]:
    """
    合规与质量质检 Agent（带 Reflection 闭环）
    """
    article_content = state.get("article_content", "")
    product_brief = state.get("product_brief") or {}
    auto_revision_count = state.get("auto_revision_count", 0)
    existing_metrics = state.get("node_metrics", [])

    with MetricsContext("compliance_critic") as tracker:
        # 1. 确定性规则引擎检测
        rule_result = compliance_engine.check_rules(article_content)
        rule_hits_dicts = [h.to_dict() for h in rule_result.hits]

        # 2. LLM-as-a-Judge 语义合规与质量打分
        llm_issues: List[str] = []
        suggestions: List[str] = []
        quality_score = 88 if rule_result.passed else 65
        selling_point_coverage = 85
        semantic_risk = rule_result.risk_level

        try:
            llm_service = get_llm_service()
            judge_res, usage_info = await llm_service.evaluate_compliance_and_quality(
                article_content=article_content,
                product_brief=product_brief,
                rule_hits=rule_hits_dicts,
            )
            tracker.set_llm_usage(LLMUsage(
                input_tokens=usage_info.input_tokens,
                output_tokens=usage_info.output_tokens,
                total_tokens=usage_info.total_tokens,
                model=usage_info.model,
            ))
            quality_score = judge_res.quality_score
            selling_point_coverage = judge_res.selling_point_coverage
            llm_issues = judge_res.llm_issues
            suggestions = judge_res.suggestions
            # 取规则引擎和 LLM 两者中更严格的风险等级
            rank = {"low": 0, "medium": 1, "high": 2}
            if rank.get(judge_res.semantic_risk_level, 0) > rank.get(semantic_risk, 0):
                semantic_risk = judge_res.semantic_risk_level
        except Exception as e:
            print(f"[Critic] LLM 质检降级为规则引擎模式: {e}")

        # 规则命中高风险时强制压低分数，避免 LLM 误放行
        if not rule_result.passed:
            quality_score = min(quality_score, 70)

        need_retry = should_trigger_reflection(
            rule_passed=rule_result.passed,
            risk_level=semantic_risk,
            quality_score=quality_score,
            auto_revision_count=auto_revision_count,
        )

        compliance_report = {
            "passed": (rule_result.passed and semantic_risk != "high" and quality_score >= MIN_PASS_SCORE),
            "score": quality_score,
            "risk_level": semantic_risk,
            "selling_point_coverage": selling_point_coverage,
            "rule_hits": rule_hits_dicts,
            "llm_issues": llm_issues,
            "suggestions": suggestions,
            "auto_revision_count": auto_revision_count,
        }

    updated_metrics = merge_metrics(existing_metrics, tracker.to_dict())

    if need_retry:
        feedback_text = build_critic_feedback(rule_hits_dicts, llm_issues, suggestions)
        return Command(
            update={
                "compliance_report": compliance_report,
                "critic_feedback": feedback_text,
                "auto_revision_count": auto_revision_count + 1,
                "status": "compliance_revising",
                "node_metrics": updated_metrics,
            },
            goto="write_draft",
        )

    return Command(
        update={
            "compliance_report": compliance_report,
            "critic_feedback": "",
            "status": "compliance_checked",
            "node_metrics": updated_metrics,
        },
        goto="human_review",
    )
