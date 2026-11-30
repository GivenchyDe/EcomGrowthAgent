"""
LLM 服务模块
支持 OpenAI 兼容协议（DeepSeek / Qwen / 火山引擎方舟等）
提供商品洞察、爆款选题策划、流式多平台文案创作、合规质检评估与视觉要点提取
"""
import json
import os
import re
from typing import List, Tuple, Optional, Callable, Any, Dict
from dataclasses import dataclass, field
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage, AIMessageChunk
from pydantic import BaseModel, Field

load_dotenv()


def _get_pii_callback():
    """获取 PII 脱敏回调（延迟导入避免循环依赖）"""
    try:
        from app.core.callbacks import pii_callback
        return pii_callback
    except ImportError:
        return None


def _extract_json_block(content: str) -> str:
    """从模型输出中提取 JSON 对象字符串"""
    text = content.strip()
    if "```" in text:
        text = re.sub(r"^.*?```(?:json)?\s*", "", text, flags=re.DOTALL)
        text = re.sub(r"\s*```.*$", "", text, flags=re.DOTALL)
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1:
        return text[start : end + 1]
    return text


# ============== Pydantic 结构化模型 ==============

class ProductBriefModel(BaseModel):
    """商品洞察结构化输出"""
    usp_list: List[str] = Field(default_factory=list, description="核心差异化卖点列表（3-4条）")
    persona: str = Field(default="", description="核心目标购买人群画像")
    pain_points: List[str] = Field(default_factory=list, description="目标人群核心痛点（3-4条）")
    hook_angles: List[str] = Field(default_factory=list, description="推荐种草切入角度（3条）")
    summary: str = Field(default="", description="一句话商品定位总结")


class TopicItem(BaseModel):
    """单个结构化选题项"""
    title: str = Field(..., description="爆款选题标题（18字以内）")
    angle: str = Field(default="痛点种草", description="切入类型，如：痛点共鸣/深度测评/场景种草/对比避坑")
    score: int = Field(default=88, ge=1, le=100, description="预期吸睛度评分(1-100)")
    reason: str = Field(default="", description="推荐理由（25字以内）")


class TopicsResponse(BaseModel):
    """选题响应结构"""
    topics: List[TopicItem] = Field(default_factory=list, description="生成的5个选题列表")


class ComplianceJudgeModel(BaseModel):
    """合规与质量质检结构化输出"""
    semantic_risk_level: str = Field(default="low", description="语义违规风险等级：low / medium / high")
    selling_point_coverage: int = Field(default=85, ge=0, le=100, description="商品卖点覆盖度(0-100)")
    quality_score: int = Field(default=88, ge=0, le=100, description="综合营销质量分(0-100)")
    llm_issues: List[str] = Field(default_factory=list, description="发现的语义合规或内容质量问题")
    suggestions: List[str] = Field(default_factory=list, description="具体可执行的修改建议")


@dataclass
class LLMUsageInfo:
    """LLM 调用的 token 使用信息"""
    input_tokens: int = 0
    output_tokens: int = 0
    total_tokens: int = 0
    model: str = ""


@dataclass
class StreamResult:
    """流式输出结果"""
    content: str = ""
    usage: LLMUsageInfo = field(default_factory=LLMUsageInfo)


class LLMService:
    """电商营销 Multi-Agent 统一 LLM 服务类"""

    INSIGHT_SYSTEM_PROMPT = """你是资深电商增长策略师与消费者洞察专家。
根据用户提供的商品档案或主题方向，提炼可直接用于种草转化的结构化洞察：
1. usp_list：3-4条具体、有感知的核心卖点（避免空泛形容词）；
2. persona：精准目标人群画像（年龄/身份/典型消费场景）；
3. pain_points：3-4条买家最在意的真实痛点或竞品槽点；
4. hook_angles：3个高转化种草切入角度；
5. summary：一句话总结该商品的种草核心定位。"""

    TOPIC_SYSTEM_PROMPT = """你是资深电商内容营销与爆款标题专家，精通多平台种草与转化密码。

根据商品洞察或主题方向，生成5个高点击率的种草选题，每个选题包含 title、angle、score(75-98)、reason。

【爆款标题公式】
1. 数字+痛点："3个细节让我果断入手..." "5分钟解决..."
2. 对比测评："买了3款终于找到..." "别再瞎买了！实测..."
3. 情绪共鸣："救命！终于找到..." "打工人真的会谢"
4. 场景代入："租房党必看" "敏肌姐妹闭眼抄作业"

【合规红线】
禁止使用《广告法》极限词（全网第一、唯一、顶级、100%有效、根治等）与站外引流词。"""

    ARTICLE_SYSTEM_PROMPT = """你是头部电商种草文案创作者，擅长撰写高转化、真实感强且严格合规的小红书爆款笔记。

写作要求：
- 开头抓人：用真实痛点场景/反常识体验引入
- 卖点自然植入：结合商品核心 USP 讲“为什么好用”，避免生硬说明书感
- 结构清晰：善用小标题、emoji 与分段，便于手机阅读
- 字数控制在 700-1100 字
- 结尾互动：用自然提问引导评论区互动，绝不出现“加微/vx/私信领链接”等站外引流词
- 严守《广告法》：禁用“第一、唯一、顶级、全网最低、100%有效、根治”等极限/医疗夸大词

直接输出 Markdown 格式正文，不要输出多余解释。"""

    CRITIC_SYSTEM_PROMPT = """你是严谨的电商营销合规审查官兼内容质量评审（LLM-as-a-Judge）。
请结合商品洞察与规则引擎已命中的违规项，对营销文案做深度审查并给出结构化评分：
1. semantic_risk_level：检查是否存在隐性虚假宣传、医疗功效暗示、拉踩竞品或导流风险（low/medium/high）；
2. selling_point_coverage：评估文案对商品核心卖点与买家痛点的覆盖程度（0-100）；
3. quality_score：综合吸引力、可读性、真实感与合规性的总分（0-100）。若有严重合规问题总分必须低于 75；
4. llm_issues：列出具体问题（无问题则为空数组）；
5. suggestions：给出可直接用于重写的具体修改建议（最多 3 条）。"""

    VISUAL_SYSTEM_PROMPT = """你是资深电商视觉总监，请为 AI 图片生成工具提取 3 个高转化营销配图描述：
1. 第一张：高吸睛封面图（突出主体质感与使用氛围）
2. 第二张：核心卖点特写图（呈现材质/细节/功能优势）
3. 第三张：真实生活场景图（体现目标人群的使用情境）

格式要求：
- 纯视觉画面描述（含主体、场景、光线、色彩、构图），每行一个，不编号
- 风格：电商种草流行的高质感、精致氛围感、3:4 竖版
- 禁止：文字内容、水印、敏感内容"""

    CHANNEL_PROMPTS = {
        "xiaohongshu": (
            "你是头部小红书种草创作者。请把下面的营销内容改写为 700-1000 字的小红书爆款种草笔记，"
            "要求口语化、有真实体验感、分段清晰带 emoji、结尾自然互动提问。严守广告法，禁用极限词与站外引流词。"
        ),
        "douyin": (
            "你是抖音电商带货编导。请把下面的种草内容改写为一份 60 秒抖音口播带货脚本，"
            "包含【0-3s 黄金开头钩子】【3-20s 痛点共鸣】【20-45s 卖点演示+画面提示】【45-60s 信任背书与转化引导】。"
            "严格遵守广告法，禁用极限词与医疗夸大词。"
        ),
        "detail_page": (
            "你是资深电商详情页策划师。请把下面的种草内容提炼为结构化的【电商商品详情页卖点文案】，"
            "包含：1) 首屏主标题+副标题；2) 3个核心卖点模块（模块标题+卖点阐释+视觉建议）；3) 常见顾虑 Q&A（2条）。"
            "严格遵守广告法，禁用极限词。"
        ),
    }

    PRIMARY_CHANNEL_SYSTEM_PROMPTS = {
        "xiaohongshu": ARTICLE_SYSTEM_PROMPT,
        "douyin": (
            "你是抖音电商资深带货编导，擅长撰写高完播、高转化的 60 秒口播带货脚本。\n"
            "脚本要求：\n"
            "- 包含【0-3s 黄金开头钩子】【3-20s 痛点共鸣】【20-45s 核心卖点演示+画面提示】【45-60s 信任背书与转化引导】\n"
            "- 语言有节奏感、适合真人出镜或配音口播，自然融入商品核心卖点\n"
            "- 严守《广告法》：禁用“第一、唯一、顶级、全网最低、100%有效、根治”等极限/医疗夸大词及站外引流词\n"
            "直接输出 Markdown 格式脚本，不要输出多余解释。"
        ),
        "detail_page": (
            "你是资深电商详情页策划师，擅长撰写高转化率的商品详情页卖点文案。\n"
            "文案结构：\n"
            "- 1) 首屏主标题 + 核心副标题 + 3个卖点标签\n"
            "- 2) 痛点场景共鸣区\n"
            "- 3) 3-4个核心卖点模块（每模块含：模块标题 + 卖点深度阐释 + 视觉配图建议）\n"
            "- 4) 买家常见顾虑 Q&A（2-3条）\n"
            "- 严守《广告法》：禁用极限词、医疗夸大词与虚假促销承诺\n"
            "直接输出 Markdown 格式详情页文案，不要输出多余解释。"
        ),
    }

    def __init__(self, enable_pii_anonymize: bool = True):
        self.api_key = os.getenv("LLM_API_KEY", "")
        self.base_url = os.getenv("LLM_BASE_URL", "https://api.deepseek.com/v1")

        self.model = os.getenv("LLM_MODEL", "deepseek-chat")
        self.model_fast = os.getenv("LLM_MODEL_FAST", "deepseek-chat")
        self.temperature = float(os.getenv("LLM_TEMPERATURE", "0.7"))
        self.temperature_fast = float(os.getenv("LLM_TEMPERATURE_FAST", "0.7"))
        self.temperature_extract = float(os.getenv("LLM_TEMPERATURE_EXTRACT", "0.3"))

        self.enable_pii_anonymize = enable_pii_anonymize
        self._llm = None
        self._llm_fast = None
        self._llm_extract = None

        print(f"[LLM] 模型配置: 标准={self.model}, 快速={self.model_fast}")

    def _get_callbacks(self) -> List:
        if self.enable_pii_anonymize:
            pii_callback = _get_pii_callback()
            if pii_callback:
                return [pii_callback]
        return []

    def _create_llm(self, model: str, temperature: float) -> ChatOpenAI:
        callbacks = self._get_callbacks()
        return ChatOpenAI(
            model=model,
            temperature=temperature,
            api_key=self.api_key,
            base_url=self.base_url,
            callbacks=callbacks if callbacks else None,
        )

    @property
    def llm(self) -> ChatOpenAI:
        if self._llm is None:
            self._llm = self._create_llm(self.model, self.temperature)
        return self._llm

    @property
    def llm_fast(self) -> ChatOpenAI:
        if self._llm_fast is None:
            self._llm_fast = self._create_llm(self.model_fast, self.temperature_fast)
        return self._llm_fast

    @property
    def llm_extract(self) -> ChatOpenAI:
        if self._llm_extract is None:
            self._llm_extract = self._create_llm(self.model_fast, self.temperature_extract)
        return self._llm_extract

    def _extract_usage_info(self, response, model: str = "") -> LLMUsageInfo:
        usage = LLMUsageInfo(model=model or self.model)
        if hasattr(response, "response_metadata") and response.response_metadata:
            token_usage = response.response_metadata.get("token_usage", {})
            usage.input_tokens = token_usage.get("prompt_tokens", 0)
            usage.output_tokens = token_usage.get("completion_tokens", 0)
            usage.total_tokens = token_usage.get("total_tokens", 0)
        if hasattr(response, "usage_metadata") and response.usage_metadata:
            usage.input_tokens = response.usage_metadata.get("input_tokens", usage.input_tokens)
            usage.output_tokens = response.usage_metadata.get("output_tokens", usage.output_tokens)
            usage.total_tokens = response.usage_metadata.get("total_tokens", usage.total_tokens)
        return usage

    def _update_usage_from_chunk(self, chunk: AIMessageChunk, usage: LLMUsageInfo) -> None:
        if hasattr(chunk, "usage_metadata") and chunk.usage_metadata:
            usage.input_tokens = chunk.usage_metadata.get("input_tokens", usage.input_tokens)
            usage.output_tokens = chunk.usage_metadata.get("output_tokens", usage.output_tokens)
            usage.total_tokens = chunk.usage_metadata.get("total_tokens", usage.total_tokens)
        if hasattr(chunk, "response_metadata") and chunk.response_metadata:
            token_usage = chunk.response_metadata.get("token_usage", {})
            if token_usage:
                usage.input_tokens = token_usage.get("prompt_tokens", usage.input_tokens)
                usage.output_tokens = token_usage.get("completion_tokens", usage.output_tokens)
                usage.total_tokens = token_usage.get("total_tokens", usage.total_tokens)

    def _format_product_context(self, product_brief: Optional[Dict[str, Any]]) -> str:
        if not product_brief:
            return ""
        lines = []
        if product_brief.get("summary"):
            lines.append(f"商品定位：{product_brief['summary']}")
        if product_brief.get("persona"):
            lines.append(f"目标人群：{product_brief['persona']}")
        if product_brief.get("usp_list"):
            lines.append("核心卖点：" + "；".join(product_brief["usp_list"]))
        if product_brief.get("pain_points"):
            lines.append("买家痛点：" + "；".join(product_brief["pain_points"]))
        if product_brief.get("hook_angles"):
            lines.append("种草切入角：" + "；".join(product_brief["hook_angles"]))
        return "\n".join(lines)

    # ============== 1. 商品洞察 ==============

    async def analyze_product_insight(
        self,
        topic_direction: str,
        product_info: Optional[Dict[str, Any]] = None,
    ) -> Tuple[ProductBriefModel, LLMUsageInfo]:
        info = product_info or {}
        if info.get("name") or info.get("selling_points"):
            user_prompt = (
                f"商品名称：{info.get('name') or topic_direction}\n"
                f"商品类目：{info.get('category', '未指定')}\n"
                f"价格带：{info.get('price_range', '未指定')}\n"
                f"核心卖点：{info.get('selling_points', '未指定')}\n"
                f"目标人群：{info.get('target_audience', '未指定')}\n"
                f"买家/竞品评论痛点：{info.get('buyer_pain_points', '无')}"
            )
        else:
            user_prompt = f"主题/品类方向：{topic_direction or '电商好物种草'}"

        json_schema_hint = (
            '\n\n请严格以 JSON 格式输出：'
            '{"usp_list":["卖点1","卖点2","卖点3"],"persona":"目标人群","pain_points":["痛点1","痛点2","痛点3"],'
            '"hook_angles":["角度1","角度2","角度3"],"summary":"一句话定位"}'
        )
        messages = [
            SystemMessage(content=self.INSIGHT_SYSTEM_PROMPT + json_schema_hint),
            HumanMessage(content=user_prompt),
        ]
        response = await self.llm_extract.ainvoke(messages)
        usage = self._extract_usage_info(response, self.model_fast)
        try:
            data = json.loads(_extract_json_block(response.content))
            return ProductBriefModel(**data), usage
        except Exception as e:
            print(f"[LLM] 商品洞察 JSON 解析失败，使用降级结构: {e}")
            return ProductBriefModel(
                usp_list=[info.get("selling_points")] if info.get("selling_points") else [topic_direction],
                persona=info.get("target_audience", "线上高频网购消费人群"),
                pain_points=[info.get("buyer_pain_points")] if info.get("buyer_pain_points") else ["选品容易踩雷"],
                hook_angles=["真实场景体验", "痛点对比测评", "性价比种草"],
                summary=f"围绕「{info.get('name') or topic_direction}」的高转化种草方案",
            ), usage

    # ============== 2. 爆款选题策划 ==============

    async def plan_topics(
        self,
        topic_direction: str,
        product_brief: Optional[Dict[str, Any]] = None,
    ) -> Tuple[TopicsResponse, LLMUsageInfo]:
        context_str = self._format_product_context(product_brief)
        user_content = f"主题方向：{topic_direction or '电商好物分享'}"
        if context_str:
            user_content += f"\n\n【商品洞察】\n{context_str}"

        json_schema_hint = (
            '\n\n请严格以 JSON 格式输出5个选题：'
            '{"topics":[{"title":"标题1","angle":"痛点共鸣","score":92,"reason":"推荐理由"},...]}'
        )
        messages = [
            SystemMessage(content=self.TOPIC_SYSTEM_PROMPT + json_schema_hint),
            HumanMessage(content=user_content),
        ]
        response = await self.llm_fast.ainvoke(messages)
        usage = self._extract_usage_info(response, self.model_fast)
        try:
            data = json.loads(_extract_json_block(response.content))
            return TopicsResponse(**data), usage
        except Exception as e:
            print(f"[LLM] 选题 JSON 解析失败: {e}")
            return TopicsResponse(topics=[]), usage

    # ============== 3. 流式文章写作 & 多渠道适配 ==============

    async def stream_write_draft_with_usage(
        self,
        topic: str,
        feedback: str = "",
        revision_count: int = 0,
        product_brief: Optional[Dict[str, Any]] = None,
        critic_feedback: str = "",
        primary_platform: str = "xiaohongshu",
        on_chunk: Optional[Callable[[str], Any]] = None,
    ) -> StreamResult:
        system_prompt = self.PRIMARY_CHANNEL_SYSTEM_PROMPTS.get(
            primary_platform, self.ARTICLE_SYSTEM_PROMPT
        )
        user_prompt = self._build_article_prompt(
            topic=topic,
            feedback=feedback,
            revision_count=revision_count,
            product_brief=product_brief,
            critic_feedback=critic_feedback,
        )

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt),
        ]

        full_content = ""
        usage = LLMUsageInfo(model=self.model)

        async for chunk in self.llm.astream(messages, config={"tags": ["primary_draft"]}):
            if isinstance(chunk, AIMessageChunk):
                if chunk.content:
                    full_content += chunk.content
                    if on_chunk:
                        on_chunk(chunk.content)
                self._update_usage_from_chunk(chunk, usage)

        if usage.total_tokens == 0:
            usage.input_tokens = len(system_prompt + user_prompt) // 2
            usage.output_tokens = len(full_content) // 2
            usage.total_tokens = usage.input_tokens + usage.output_tokens

        return StreamResult(content=full_content, usage=usage)

    async def adapt_channel_content(
        self,
        base_article: str,
        platform: str,
        product_brief: Optional[Dict[str, Any]] = None,
    ) -> Tuple[str, LLMUsageInfo]:
        system_prompt = self.CHANNEL_PROMPTS.get(platform)
        if not system_prompt:
            return base_article, LLMUsageInfo(model=self.model_fast)

        context_str = self._format_product_context(product_brief)
        user_content = f"【原始种草正文】\n{base_article}"
        if context_str:
            user_content = f"【商品洞察】\n{context_str}\n\n" + user_content

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_content),
        ]
        response = await self.llm_fast.ainvoke(messages)
        usage = self._extract_usage_info(response, self.model_fast)
        return response.content.strip(), usage

    # ============== 4. 合规与质量质检 (LLM-as-a-Judge) ==============

    async def evaluate_compliance_and_quality(
        self,
        article_content: str,
        product_brief: Optional[Dict[str, Any]] = None,
        rule_hits: Optional[List[Dict[str, Any]]] = None,
    ) -> Tuple[ComplianceJudgeModel, LLMUsageInfo]:
        context_str = self._format_product_context(product_brief)
        hits_str = json.dumps(rule_hits or [], ensure_ascii=False)
        user_prompt = (
            f"【待审营销文案】\n{article_content[:2500]}\n\n"
            f"【规则引擎已命中违禁词】\n{hits_str}\n\n"
            f"【商品洞察参考】\n{context_str or '无'}"
        )
        json_schema_hint = (
            '\n\n请严格以 JSON 格式输出：'
            '{"semantic_risk_level":"low","selling_point_coverage":90,"quality_score":88,'
            '"llm_issues":[],"suggestions":[]}'
        )
        messages = [
            SystemMessage(content=self.CRITIC_SYSTEM_PROMPT + json_schema_hint),
            HumanMessage(content=user_prompt),
        ]
        response = await self.llm_extract.ainvoke(messages)
        usage = self._extract_usage_info(response, self.model_fast)
        try:
            data = json.loads(_extract_json_block(response.content))
            return ComplianceJudgeModel(**data), usage
        except Exception as e:
            print(f"[LLM] 合规质检 JSON 解析失败: {e}")
            return ComplianceJudgeModel(
                semantic_risk_level="high" if rule_hits else "low",
                selling_point_coverage=85,
                quality_score=70 if rule_hits else 86,
                llm_issues=[],
                suggestions=["请核对并优化敏感词表达"] if rule_hits else [],
            ), usage

    # ============== 5. 视觉要点提取 ==============

    async def extract_visual_points(self, article_content: str) -> Tuple[List[str], LLMUsageInfo]:
        truncated = article_content[:1500] if len(article_content) > 1500 else article_content
        messages = [
            SystemMessage(content=self.VISUAL_SYSTEM_PROMPT),
            HumanMessage(content=f"文章内容：\n{truncated}"),
        ]
        response = await self.llm_extract.ainvoke(messages)
        usage = self._extract_usage_info(response, self.model_fast)

        points = []
        for line in response.content.strip().split("\n"):
            line = line.strip()
            if line and not line.startswith("-"):
                cleaned = re.sub(r"^\d+[\.\)]\s*", "", line)
                if cleaned:
                    points.append(cleaned)
        return points[:3], usage

    def _build_article_prompt(
        self,
        topic: str,
        feedback: str,
        revision_count: int,
        product_brief: Optional[Dict[str, Any]] = None,
        critic_feedback: str = "",
    ) -> str:
        sections = [f"选题：{topic}"]
        context_str = self._format_product_context(product_brief)
        if context_str:
            sections.append(f"【商品核心洞察（请自然融入正文）】\n{context_str}")
        if critic_feedback:
            sections.append(f"【合规质检自动打回意见（必须逐条修正）】\n{critic_feedback}")
        if feedback and revision_count > 0:
            sections.append(f"【人工第 {revision_count} 次审稿修改意见】\n{feedback}")
        return "\n\n".join(sections)


llm_service = LLMService()
