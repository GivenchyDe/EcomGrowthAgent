"""
多平台种草内容创作节点 (Multi-Channel Copywriter Agent)
负责流式撰写小红书主推种草文案，并按需同步适配抖音口播脚本与商品详情页卖点。
"""
import asyncio
from typing import Dict, Any, List
from app.graph.state import AgentState
from app.services import get_llm_service
from app.graph.metrics import MetricsContext, LLMUsage, merge_metrics


async def write_draft_node(state: AgentState) -> Dict[str, Any]:
    selected_topic = state.get("selected_topic", "")
    review_feedback = state.get("review_feedback", "")
    critic_feedback = state.get("critic_feedback", "")
    revision_count = state.get("revision_count", 0)
    product_brief = state.get("product_brief") or {}
    target_platforms: List[str] = state.get("target_platforms") or ["xiaohongshu"]
    existing_metrics = state.get("node_metrics", [])

    if not selected_topic:
        return {
            "article_content": "",
            "status": "error",
            "error": "未选择选题，无法生成文章",
        }

    with MetricsContext("write_draft") as tracker:
        try:
            # 仅人工驳回时累加人工修订次数
            if review_feedback and not critic_feedback:
                revision_count += 1

            llm_service = get_llm_service()
            valid_platforms = [p for p in target_platforms if p in ("xiaohongshu", "douyin", "detail_page")]
            if not valid_platforms:
                valid_platforms = ["xiaohongshu"]

            primary_platform = valid_platforms[0]
            extra_platforms = valid_platforms[1:]

            stream_result = await llm_service.stream_write_draft_with_usage(
                topic=selected_topic,
                feedback=review_feedback,
                revision_count=revision_count,
                product_brief=product_brief,
                critic_feedback=critic_feedback,
                primary_platform=primary_platform,
            )

            article_content = stream_result.content
            total_in = stream_result.usage.input_tokens
            total_out = stream_result.usage.output_tokens
            total_tok = stream_result.usage.total_tokens

            channel_contents: Dict[str, str] = {primary_platform: article_content}

            # 其余勾选的分发渠道并行适配
            if extra_platforms and article_content:
                tasks = [
                    llm_service.adapt_channel_content(article_content, p, product_brief)
                    for p in extra_platforms
                ]
                adapted_results = await asyncio.gather(*tasks, return_exceptions=True)
                for platform, res in zip(extra_platforms, adapted_results):
                    if isinstance(res, Exception):
                        print(f"[Writer] 渠道 {platform} 适配失败: {res}")
                        continue
                    adapted_text, adapt_usage = res
                    channel_contents[platform] = adapted_text
                    total_in += adapt_usage.input_tokens
                    total_out += adapt_usage.output_tokens
                    total_tok += adapt_usage.total_tokens

            tracker.set_llm_usage(LLMUsage(
                input_tokens=total_in,
                output_tokens=total_out,
                total_tokens=total_tok,
                model=stream_result.usage.model,
            ))

            result = {
                "article_content": article_content,
                "channel_contents": channel_contents,
                "revision_count": revision_count,
                "critic_feedback": "",
                "review_status": "pending",
                "status": "draft_generated",
                "error": "",
            }
        except Exception as e:
            result = {
                "article_content": "",
                "status": "error",
                "error": f"生成文章失败: {str(e)}",
            }

    result["node_metrics"] = merge_metrics(existing_metrics, tracker.to_dict())
    return result
