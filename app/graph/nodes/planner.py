"""
选题规划节点 (Campaign Planner)
结合商品洞察输出 5 个结构化爆款选题（含切入角度、吸睛度评分与理由）
"""
from typing import Dict, Any
from app.graph.state import AgentState
from app.services import get_llm_service
from app.graph.metrics import MetricsContext, LLMUsage, merge_metrics


async def plan_topics_node(state: AgentState) -> Dict[str, Any]:
    topic_direction = state.get("topic_direction", "")
    product_brief = state.get("product_brief") or {}
    existing_metrics = state.get("node_metrics", [])

    with MetricsContext("plan_topics") as tracker:
        try:
            llm_service = get_llm_service()
            topics_response, usage_info = await llm_service.plan_topics(
                topic_direction=topic_direction,
                product_brief=product_brief,
            )

            tracker.set_llm_usage(LLMUsage(
                input_tokens=usage_info.input_tokens,
                output_tokens=usage_info.output_tokens,
                total_tokens=usage_info.total_tokens,
                model=usage_info.model,
            ))

            topic_candidates = [topic.model_dump() for topic in topics_response.topics]
            generated_topics = [item["title"] for item in topic_candidates]

            result = {
                "generated_topics": generated_topics,
                "topic_candidates": topic_candidates,
                "status": "topics_generated",
                "error": "",
            }
        except Exception as e:
            result = {
                "generated_topics": [],
                "topic_candidates": [],
                "status": "error",
                "error": f"生成选题失败: {str(e)}",
            }

    result["node_metrics"] = merge_metrics(existing_metrics, tracker.to_dict())
    return result
