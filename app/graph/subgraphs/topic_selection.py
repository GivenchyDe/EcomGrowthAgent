"""
选题策划子图模块 (Topic Selection Subgraph)
包含：
1. plan_topics: 基于商品洞察生成 5 个结构化爆款选题
2. human_select_topic: 使用 interrupt() 暂停等待人工选题与分发渠道选择
"""
from typing import Literal
from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt, Command

from app.graph.state import AgentState
from app.graph.nodes import plan_topics_node


async def human_select_topic_node(state: AgentState) -> Command[Literal["__end__"]]:
    generated_topics = state.get("generated_topics", [])
    topic_candidates = state.get("topic_candidates", [])

    user_input = interrupt({
        "message": "请从以下选题中选择一个并确认分发渠道",
        "options": generated_topics,
        "topic_candidates": topic_candidates,
        "action_required": "select_topic",
    })

    if isinstance(user_input, dict):
        selected_topic = user_input.get("selected_topic", "")
        target_platforms = user_input.get("target_platforms") or state.get("target_platforms") or ["xiaohongshu"]
    else:
        selected_topic = ""
        target_platforms = state.get("target_platforms") or ["xiaohongshu"]

    return Command(
        update={
            "selected_topic": selected_topic,
            "target_platforms": target_platforms,
            "auto_revision_count": 0,
            "status": "topic_selected",
        },
        goto=END,
    )


def build_topic_selection_subgraph() -> StateGraph:
    subgraph = StateGraph(AgentState)
    subgraph.add_node("plan_topics", plan_topics_node)
    subgraph.add_node("human_select_topic", human_select_topic_node)
    subgraph.add_edge(START, "plan_topics")
    subgraph.add_edge("plan_topics", "human_select_topic")
    return subgraph


def get_compiled_topic_selection_subgraph():
    subgraph = build_topic_selection_subgraph()
    return subgraph.compile()
