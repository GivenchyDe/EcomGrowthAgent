"""
商品与买家痛点洞察节点 (Product Insight Agent)
负责将商品档案或主题方向提炼为结构化 ProductBrief（核心卖点、人群画像、买家痛点、种草切入角）
"""
from typing import Dict, Any
from app.graph.state import AgentState
from app.services import get_llm_service
from app.graph.metrics import MetricsContext, LLMUsage, merge_metrics


async def product_insight_node(state: AgentState) -> Dict[str, Any]:
    """
    商品洞察 Agent 节点
    """
    topic_direction = state.get("topic_direction", "")
    product_info = state.get("product_info") or {}
    existing_metrics = state.get("node_metrics", [])

    with MetricsContext("product_insight") as tracker:
        try:
            llm_service = get_llm_service()
            brief_model, usage_info = await llm_service.analyze_product_insight(
                topic_direction=topic_direction,
                product_info=product_info,
            )

            tracker.set_llm_usage(LLMUsage(
                input_tokens=usage_info.input_tokens,
                output_tokens=usage_info.output_tokens,
                total_tokens=usage_info.total_tokens,
                model=usage_info.model,
            ))

            product_brief = brief_model.model_dump()
            # 如果用户没填 topic_direction 但填了商品名，自动补全主题方向便于历史列表展示
            resolved_direction = topic_direction or product_info.get("name", "") or "电商好物种草"

            result = {
                "topic_direction": resolved_direction,
                "product_brief": product_brief,
                "status": "insight_completed",
                "error": "",
            }
        except Exception as e:
            result = {
                "product_brief": {
                    "usp_list": [],
                    "persona": "",
                    "pain_points": [],
                    "hook_angles": [],
                    "summary": "",
                },
                "status": "insight_fallback",
                "error": f"商品洞察降级: {str(e)[:120]}",
            }

    result["node_metrics"] = merge_metrics(existing_metrics, tracker.to_dict())
    return result
