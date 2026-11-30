# SelfMediaAgent 升级规划：电商商品种草与合规营销 Multi-Agent

## 1. 升级背景与定位

当前 `SelfMediaAgent` 已跑通基础的“主题 → 选题 → 写稿 → 人工审稿 → 配图”单链路工作流。为了将其升级为面向 **电商 Agent 岗位** 的高含金量业务拓展项目，本次升级将围绕 **“售前商品拉新与种草转化”** 场景重构为 **多智能体协作（Multi-Agent）+ 合规自反思（Reflection）+ 多平台营销分发** 系统。

与 `DingDangAgent`（售后智能客服 · 降本提效）组合后，形成完整的 **“售前内容拉新增长 + 售后智能履约提效”** 电商 Agent 全链路项目矩阵。

---

## 2. 升级后的 Multi-Agent 编排架构

基于 **LangGraph 1.0+ `StateGraph` + Subgraphs + `Command` 动态路由 + `interrupt()`**，构建 6 大协作节点与 **自动合规反思闭环（Reflection Loop）**：

```mermaid
flowchart TD
    START([START]) --> insight["1. Product Insight Agent<br/>(商品卖点 / 目标人群 / 评论痛点洞察)"]
    insight --> planner["2. Campaign Planner Subgraph<br/>(生成 5 个带评分与切入角的爆款选题)"]
    planner --> h_select["INTERRUPT 1: human_select_topic<br/>(人工确认选题 + 选择目标分发平台)"]
    h_select --> writer["3. Multi-Channel Copywriter Agent<br/>(流式生成小红书种草 / 抖音口播 / 详情页卖点)"]
    writer --> critic["4. Compliance & Quality Critic Agent<br/>(规则引擎违禁词检测 + LLM 语义合规 & 质量评分)"]
    critic -- "存在高风险违规 或 质量分<80<br/>且 auto_revision < 2 (Reflection 自动打回)" --> writer
    critic -- "合规通过 / 达到最大自动修订次数" --> h_review["INTERRUPT 2: human_review<br/>(人工终审：查看正文 + 合规报告)"]
    h_review -- "人工驳回 (携带修改意见)" --> writer
    h_review -- "人工通过" --> visuals["5. Visual Director Agent<br/>(提取封面/卖点/场景 3 组视觉提示词)"]
    visuals --> images["6. Image Generator Agent<br/>(Doubao-Seedream 5.0 并行出图)"]
    images --> END([END])
```

### 各 Agent 职责与技术亮点

| Agent / 节点 | 核心职责 | 面试可讲的技术亮点 |
| :--- | :--- | :--- |
| **1. Product Insight Agent** (`product_insight`) | 解析结构化商品信息（品名、类目、价格带、核心卖点、买家/竞品评论痛点），输出结构化 `ProductBrief`（USP、目标人群、痛点列表、差异化种草角） | 结构化输出（Pydantic Structured Output）+ 商品领域特征抽取；同时向下兼容仅输入主题词的快捷模式 |
| **2. Campaign Planner Subgraph** (`topic_selection`) | 基于 `ProductBrief` 规划 5 个结构化候选选题（标题、切入类型：痛点/测评/场景、吸睛度评分与理由），随后通过 `interrupt` 等待人工定题 | LangGraph 子图封装 + 结构化评分排序 |
| **3. Copywriter Agent** (`write_draft`) | 按所选平台（小红书笔记 / 抖音 60s 口播脚本 / 商品详情页卖点）流式撰写营销内容，支持接收来自 **Critic 自动反思意见** 或 **人工驳回意见** 的定向修订 | SSE 逐 Token 流式输出 + 多渠道 Prompt 策略路由 + 双来源修订上下文融合 |
| **4. Compliance & Quality Critic Agent** (`compliance_critic`) | **双层质检**：① 确定性规则引擎检测《广告法》极限词、医疗夸大词、小红书引流违禁词；② LLM-as-a-Judge 评估语义违规风险、卖点覆盖度、痛点命中率与综合分（0–100） | **Reflection 反思闭环**（违规自动打回 `write_draft` 重写，最多 2 轮防死循环）+ 规则引擎与大模型协同，兼顾确定性与语义理解 |
| **5. Visual Director & Image Agent** (`extract_visuals` + `generate_images`) | 针对商品卖点提炼“封面图 + 核心卖点图 + 生活场景图”三类视觉描述，并行调用火山引擎方舟 `Doubao-Seedream 5.0` 生成 3:4 竖版配图 | 多模态任务编排 + `asyncio.gather` 并行生图与降级重试机制 |

---

## 3. 多厂商异构模型路由策略（文本与视觉解耦）

为兼顾中文电商营销语感、结构化输出稳定性、合规推理精度与视觉生成质量，项目采用 **文本与图像完全解耦的多厂商异构模型路由**：

| 任务类型 | 对应 Agent 节点 | 推荐模型提供方 | 推荐 Model ID | 选型理由 |
| :--- | :--- | :--- | :--- | :--- |
| **文本主模型（写稿 / 合规质检）** | `write_draft`、`compliance_critic` | 阿里云百炼 Qwen（或 DeepSeek） | `qwen-plus` / `deepseek-chat` | 中文电商种草语感自然、逻辑推理扎实，适合长文创作与广告法语义审校 |
| **文本快速模型（洞察 / 选题 / 视觉提炼）** | `product_insight`、`topic_selection`、`extract_visuals` | 阿里云百炼 Qwen（或 DeepSeek） | `qwen-turbo` / `deepseek-chat` | 结构化 JSON 输出稳定、低延迟、低成本 |
| **多模态生图模型（配图生成）** | `generate_images` | 火山引擎方舟（ModelArk） | `doubao-seedream-5-0-flash-260915` | 3:4 竖版小红书氛围感画质优异，支持并行出图 |

### `.env` 异构配置示例

```env
# ===== 文本模型（任选其一：通义千问 Qwen 或 DeepSeek）=====
# 方案 A：阿里云百炼 Qwen（推荐）
LLM_API_KEY=your_dashscope_api_key
LLM_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
LLM_MODEL=qwen-plus
LLM_MODEL_FAST=qwen-turbo

# 方案 B：DeepSeek 官方 API
# LLM_API_KEY=your_deepseek_api_key
# LLM_BASE_URL=https://api.deepseek.com/v1
# LLM_MODEL=deepseek-chat
# LLM_MODEL_FAST=deepseek-chat

# ===== 图像生成模型（独立走火山引擎方舟）=====
IMAGE_API_KEY=your_ark_api_key
IMAGE_BASE_URL=https://ark.cn-beijing.volces.com/api/v3
IMAGE_MODEL=doubao-seedream-5-0-flash-260915
IMAGE_SIZE=2K
```

---

## 4. 核心数据结构扩展（`AgentState`）

在 `app/graph/state.py` 中以向后兼容（`total=False`）的方式新增电商营销与合规字段，老的历史会话记录仍可正常读取：

- **商品输入与洞察**：
  - `product_info`: `{ name, category, price_range, selling_points, target_audience, buyer_pain_points }`
  - `product_brief`: `{ usp_list, persona, pain_points, hook_angles }`
  - `target_platforms`: `List[Literal["xiaohongshu", "douyin", "detail_page"]]`（默认 `["xiaohongshu"]`）
- **结构化选题**：
  - `topic_candidates`: `List[{ title, angle, score, reason }]`（同时保留 `generated_topics: List[str]` 兼容旧前端/旧数据）
- **多平台成品与合规报告**：
  - `channel_contents`: `Dict[str, str]`（按平台存储生成文案，如 `xiaohongshu` / `douyin` / `detail_page`）
  - `compliance_report`: `{ passed, score, risk_level, rule_hits, llm_issues, suggestions, selling_point_coverage }`
  - `auto_revision_count`: `int`（Critic 自动反思重写次数，上限 2 次）

---

## 5. 合规规则引擎与离线评测体系（简历量化数据来源）

为了避免项目沦为“纯 Prompt 调包”，新增确定性合规引擎与离线测试集：

1. **合规词典与规则引擎**（`app/services/compliance_service.py`）：
   - 覆盖 4 大电商高频违规类目：**《广告法》绝对化极限词**（如“第一”“唯一”“顶级”“国家级”“100%有效”）、**医疗功效夸大词**（如“根治”“药效”“抗癌”“防脱发神效”）、**虚假促销/紧迫感诱导词**、**小红书站外引流违禁词**（如“加微”“vx”“私信领链接”）。
   - 返回精确命中的违规词、所属类目、风险级别（`high` / `medium`）与合规替代表达建议。
2. **自动化单测与评测集**（`test/` 目录）：
   - `test/test_compliance.py`：验证规则引擎对正/负样本的精准拦截率、误报率；
   - `test/test_workflow_routing.py`：离线验证 Critic 触发 Reflection 自动打回与最大重试熔断逻辑（无需消耗真实 Token）。

---

## 6. 前端工作台升级点（延续现有暖白 + 珊瑚红设计）

在现有 `App.vue` 和组件基础上平滑扩展，不破坏刚完成的视觉体系：

1. **步骤 0（商品录入启动台）**：
   - 提供 **“快捷模式（仅输主题）”** 与 **“电商商品模式（品名 + 卖点 + 价格带 + 目标人群 + 买家痛点）”** 切换，并内置 3 个一键填充的电商示例商品（如“便携咖啡机”“敏感肌修护精华”“人体工学护腰椅”），方便演示与面试展示。
2. **步骤 1（商品洞察摘要 + 结构化选题卡）**：
   - 顶部展示 `Product Insight Agent` 提炼的 **商品 USP & 痛点洞察卡片**；
   - 每张选题卡展示 **切入角度徽章（如痛点型/测评型）+ AI 吸睛度评分**；
   - 增加 **目标分发渠道多选**（小红书种草 / 抖音口播脚本 / 详情页卖点）。
3. **步骤 2（审稿台 + 合规质检报告卡）**：
   - 文章上方新增 **合规与质量质检卡片**：显示合规状态徽章（通过 / 已自动修正 N 次）、综合质量分、卖点覆盖度、命中的违禁词与修正建议；
   - 若选择了多渠道，支持通过 Tab 切换查看不同平台文案并一键复制。
4. **执行指标面板**：自动呈现新增节点（`product_insight`、`compliance_critic`）的耗时、Token 与反思重写次数。

---

## 7. 分阶段实施路线

| 阶段 | 目标 | 核心改动范围 |
| :--- | :--- | :--- |
| **Phase 1：后端 Multi-Agent 与合规引擎** | 完成商品洞察 Agent、合规规则引擎 + Critic Reflection 闭环、多渠道文案生成与状态扩展 | `app/services/compliance_service.py`、`app/graph/state.py`、`app/graph/nodes/`、`app/graph/workflow.py`、`app/api/v1/workflow.py` |
| **Phase 2：离线单测与规则评测** | 编写合规拦截单测与 Reflection 路由熔断单测，验证全部测试通过 | `test/test_compliance.py`、`test/test_workflow_routing.py` |
| **Phase 3：前端工作台与展示升级** | 新增商品录入模式（带示例一键填充）、洞察与评分选题卡、合规质检报告卡、多平台文案 Tab | `frontend/src/App.vue`、`frontend/src/api.js`、`frontend/src/style.css` 及对应子组件 |
| **Phase 4：端到端联调与文档更新** | 全链路实测（含故意触发违禁词测试自动打回重写），更新 `README.md` 并推送 GitHub | `README.md` |
