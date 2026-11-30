"""
LangGraph 工作流定义模块
组装电商商品种草与合规营销 Multi-Agent 工作流：
START -> product_insight -> topic_selection -> write_draft -> compliance_critic
  --(Reflection 打回)--> write_draft
  --(合规通过)--> human_review
    --(approved)--> extract_visuals -> generate_images -> END
    --(rejected)--> write_draft
"""
from typing import Literal
from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt, Command

from app.graph.state import AgentState
from app.graph.nodes import (
    product_insight_node,
    write_draft_node,
    compliance_critic_node,
    extract_visuals_node,
    generate_images_node,
)
from app.graph.utils import get_checkpointer
from app.graph.subgraphs.topic_selection import get_compiled_topic_selection_subgraph


async def human_review_node(state: AgentState) -> Command[Literal["extract_visuals", "write_draft"]]:
    """人工终审节点（展示正文 + 合规质检报告）"""
    article_content = state.get("article_content", "")
    compliance_report = state.get("compliance_report") or {}

    user_input = interrupt({
        "message": "请审核以下文章内容与合规报告",
        "article_preview": article_content[:500] + "..." if len(article_content) > 500 else article_content,
        "compliance_report": compliance_report,
        "action_required": "review",
        "options": ["approve", "reject"],
    })

    if isinstance(user_input, dict):
        action = user_input.get("action", "reject")
        feedback = user_input.get("feedback", "")
    else:
        action = "reject"
        feedback = ""

    if action == "approve":
        return Command(
            update={
                "review_status": "approved",
                "review_feedback": "",
                "critic_feedback": "",
                "status": "review_approved",
            },
            goto="extract_visuals",
        )

    return Command(
        update={
            "review_status": "rejected",
            "review_feedback": feedback,
            "critic_feedback": "",
            "auto_revision_count": 0,
            "status": "review_rejected",
        },
        goto="write_draft",
    )


def build_workflow_graph() -> StateGraph:
    """构建电商商品种草与合规营销 Multi-Agent 状态图"""
    workflow = StateGraph(AgentState)
    topic_selection_subgraph = get_compiled_topic_selection_subgraph()

    workflow.add_node("product_insight", product_insight_node)
    workflow.add_node("topic_selection", topic_selection_subgraph)
    workflow.add_node("write_draft", write_draft_node)
    workflow.add_node("compliance_critic", compliance_critic_node)
    workflow.add_node("human_review", human_review_node)
    workflow.add_node("extract_visuals", extract_visuals_node)
    workflow.add_node("generate_images", generate_images_node)

    workflow.add_edge(START, "product_insight")
    workflow.add_edge("product_insight", "topic_selection")
    workflow.add_edge("topic_selection", "write_draft")
    workflow.add_edge("write_draft", "compliance_critic")
    # compliance_critic 通过 Command 动态路由至 write_draft (Reflection) 或 human_review
    # human_review 通过 Command 动态路由至 extract_visuals 或 write_draft
    workflow.add_edge("extract_visuals", "generate_images")
    workflow.add_edge("generate_images", END)

    return workflow


async def get_compiled_graph():
    checkpointer = await get_checkpointer()
    workflow = build_workflow_graph()
    return workflow.compile(checkpointer=checkpointer)


_compiled_graph = None


async def get_graph():
    global _compiled_graph
    if _compiled_graph is None:
        _compiled_graph = await get_compiled_graph()
    return _compiled_graph


async def reset_graph():
    global _compiled_graph
    _compiled_graph = None
