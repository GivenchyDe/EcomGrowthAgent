"""
LangGraph 状态定义模块
定义电商商品种草与合规营销 Multi-Agent 工作流中流转的状态结构

LangGraph 1.0+ 推荐使用 TypedDict 定义状态
"""
from typing import TypedDict, List, Literal, Dict, Any


class NodeMetric(TypedDict, total=False):
    """单个节点的执行指标"""
    node_name: str
    duration_ms: float
    input_tokens: int
    output_tokens: int
    total_tokens: int
    start_time: str
    end_time: str
    model: str


class ProductInfo(TypedDict, total=False):
    """用户输入的商品档案信息"""
    name: str
    category: str
    price_range: str
    selling_points: str
    target_audience: str
    buyer_pain_points: str


class ProductBrief(TypedDict, total=False):
    """Product Insight Agent 输出的结构化商品洞察"""
    usp_list: List[str]
    persona: str
    pain_points: List[str]
    hook_angles: List[str]
    summary: str


class TopicCandidate(TypedDict, total=False):
    """带切入角与评分的结构化候选选题"""
    title: str
    angle: str
    score: int
    reason: str


class ComplianceReport(TypedDict, total=False):
    """Compliance & Quality Critic Agent 输出的质检报告"""
    passed: bool
    score: int
    risk_level: Literal["low", "medium", "high"]
    selling_point_coverage: int
    rule_hits: List[Dict[str, Any]]
    llm_issues: List[str]
    suggestions: List[str]
    auto_revision_count: int


class AgentState(TypedDict, total=False):
    """
    电商商品种草与合规营销 Multi-Agent 状态定义
    total=False 保证向下兼容历史会话数据
    """
    # 商品输入与洞察阶段
    topic_direction: str
    product_info: ProductInfo
    product_brief: ProductBrief
    target_platforms: List[str]

    # 选题策划阶段
    generated_topics: List[str]
    topic_candidates: List[TopicCandidate]
    selected_topic: str

    # 多平台写作与合规反思阶段
    article_content: str
    channel_contents: Dict[str, str]
    compliance_report: ComplianceReport
    critic_feedback: str
    auto_revision_count: int

    # 人工审核阶段
    review_feedback: str
    review_status: Literal["pending", "approved", "rejected"]
    revision_count: int

    # 视觉与配图阶段
    visual_points: List[str]
    image_urls: List[str]

    # 工作流元数据与指标
    status: str
    error: str
    node_metrics: List[NodeMetric]


INITIAL_STATE: AgentState = {
    "topic_direction": "",
    "product_info": {},
    "product_brief": {},
    "target_platforms": ["xiaohongshu"],
    "generated_topics": [],
    "topic_candidates": [],
    "selected_topic": "",
    "article_content": "",
    "channel_contents": {},
    "compliance_report": {},
    "critic_feedback": "",
    "auto_revision_count": 0,
    "review_feedback": "",
    "review_status": "pending",
    "revision_count": 0,
    "visual_points": [],
    "image_urls": [],
    "status": "initialized",
    "error": "",
    "node_metrics": [],
}
