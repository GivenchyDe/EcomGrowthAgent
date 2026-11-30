# EcomGrowthAgent

> 面向电商业务增长场景的 **商品种草与合规营销 Multi-Agent 工作台** —— 基于 **LangGraph 1.0+**、**FastAPI**、**PostgreSQL** 与 **Vue 3** 构建。

打通 **商品卖点与痛点洞察 → 结构化爆款策划 → 多平台种草文案流式创作 →《广告法》规则引擎 + LLM 自反思（Reflection）合规质检 → 人工终审（Human-in-the-loop）→ 3:4 营销配图并行生成** 全链路自动化闭环。

## 核心亮点

- **多智能体协作编排（Multi-Agent）**：基于 LangGraph `StateGraph` + Subgraphs + `Command` 动态路由，解耦商品洞察、选题策划、多渠道撰稿、合规质检与视觉生图五大角色。
- **合规自反思闭环（Compliance Reflection Loop）**：结合**确定性《广告法》规则引擎**（覆盖极限词、医疗夸大词、虚假促销词、站外引流词）与 **LLM-as-a-Judge 质量打分**；一旦触发高风险违规或评分不达标，自动打回重稿（内置最大 2 次熔断防死循环），合规通过后再交人工终审。
- **多平台自由分发**：支持自由勾选组合 **小红书种草笔记**、**抖音 60s 口播脚本** 与 **商品详情页卖点**，按首个勾选渠道流式生成主文案，其余渠道并行适配。
- **多厂商异构模型路由**：文本推理/创作（DeepSeek / Qwen，OpenAI 兼容协议）与多模态生图（火山引擎方舟 Doubao-Seedream 5.0）完全解耦，兼顾成本与效果。
- **状态持久化与可观测性**：PostgreSQL Checkpointer 持久化多轮会话状态与断点续跑，内置节点级耗时/Token 指标面板、Graph 流式日志终端与可选 LangSmith 追踪。
- **离线单元测试**：内置合规规则拦截与 Reflection 路由熔断离线单元测试集，零 Token 消耗毫秒级回归验证。

## Multi-Agent 工作流架构

```mermaid
flowchart TD
    START([START]) --> insight["1. Product Insight Agent<br/>(商品卖点 / 人群画像 / 买家痛点洞察)"]
    insight --> planner["2. Campaign Planner Subgraph<br/>(生成 5 个带切入角与吸睛分的爆款选题)"]
    planner --> h_select["INTERRUPT 1: human_select_topic<br/>(人工定题 + 自由选择多平台分发渠道)"]
    h_select --> writer["3. Multi-Channel Copywriter Agent<br/>(流式生成主渠道文案 + 并行适配其他渠道)"]
    writer --> critic["4. Compliance & Quality Critic Agent<br/>(规则引擎违禁词检测 + LLM 语义合规与质量评分)"]
    critic -- "高风险违规 或 质量分<80<br/>且 auto_revision < 2 (Reflection 自动打回)" --> writer
    critic -- "合规通过 / 触发最大修订熔断" --> h_review["INTERRUPT 2: human_review<br/>(人工终审：查看多渠道正文 + 合规质检报告)"]
    h_review -- "人工驳回 (携带修改意见)" --> writer
    h_review -- "人工通过" --> visuals["5. Visual Director Agent<br/>(提取封面 / 卖点 / 场景 3 组视觉描述)"]
    visuals --> images["6. Image Generator Agent<br/>(Doubao-Seedream 5.0 并行生成 3:4 配图)"]
    images --> END([END])
```

## 技术栈

- **后端**：Python 3.10+、FastAPI、Uvicorn、LangGraph 1.0+、LangChain、SQLAlchemy (AsyncIO)、Pydantic v2、Structlog
- **前端**：Vue 3、Vite、Axios（暖白 + 珊瑚红现代工作台设计，内置商品示例预设、合规质检卡、Lightbox 大图预览与一键下载）
- **数据库**：PostgreSQL 16（`asyncpg` + `psycopg3` / `AsyncPostgresSaver`）
- **异构模型路由**：
  - 文本大模型：**DeepSeek**（`deepseek-chat`）或 **通义千问 Qwen**（`qwen-plus` / `qwen-turbo`）
  - 图像生成模型：**火山引擎方舟 Doubao-Seedream 5.0**（`doubao-seedream-5-0-flash-260915`）

## 快速开始

### 1. 启动 PostgreSQL 数据库（推荐 Docker）

```bash
docker run -d --name xhs-postgres \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=123456 \
  -e POSTGRES_DB=langgraph_db \
  -p 5432:5432 \
  postgres:16
```

> 后端启动时会自动创建 `users` 表及 LangGraph Checkpointer 所需表结构，无需手动建表（参考脚本见 `scripts/init_db.sql`）。

### 2. 配置环境变量

复制 `.env.example` 为 `.env` 并填写你的 API Key：

```bash
# Windows (PowerShell)
Copy-Item .env.example .env

# Linux / macOS
cp .env.example .env
```

核心配置说明：

| 环境变量 | 必填 | 说明 |
| :--- | :---: | :--- |
| `DATABASE_URL` / `POSTGRES_URI` | 是 | PostgreSQL 异步连接串（默认对应上述 Docker 容器） |
| `LLM_API_KEY` | 是 | 文本大模型 Key（支持 DeepSeek / 阿里云百炼 Qwen 等 OpenAI 兼容接口） |
| `LLM_BASE_URL` | 是 | DeepSeek：`https://api.deepseek.com/v1`；Qwen：`https://dashscope.aliyuncs.com/compatible-mode/v1` |
| `LLM_MODEL` / `LLM_MODEL_FAST` | 是 | 文本标准模型与快速模型（如 `deepseek-chat` 或 `qwen-plus` / `qwen-turbo`） |
| `IMAGE_API_KEY` | 是 | 火山引擎方舟 API Key（需开通 Seedream 文生图模型） |
| `IMAGE_BASE_URL` / `IMAGE_MODEL` | 是 | 默认 `https://ark.cn-beijing.volces.com/api/v3` 与 `doubao-seedream-5-0-flash-260915` |
| `LANGCHAIN_TRACING_V2` | 否 | 是否启用 LangSmith 链路追踪（`true` / `false`） |

### 3. 启动后端服务

```bash
python -m venv .venv

# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1
# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt

# 推荐启动方式（已内置 Windows SelectorEventLoop 兼容）
python -m app.main
```

启动后访问：`http://localhost:8000/docs`（Swagger 文档）或 `http://localhost:8000/health`。

### 4. 启动前端工作台

```bash
cd frontend
npm install
npm run dev
```

访问终端输出地址（默认 `http://localhost:3000`，端口被占用时自动顺延至 `3001`）。首次使用请在登录页点击 **“注册”** 创建本地账号。

### 5. 运行离线单元测试

```bash
python -m unittest discover -s test -p "test_*.py" -v
```

覆盖 4 大类《广告法》与平台违禁词拦截、Critic Reflection 自动打回、最大重试熔断与工作流图编译校验。

## 项目结构

```text
EcomGrowthAgent/
├── app/
│   ├── api/v1/
│   │   ├── auth.py                  # JWT 注册与登录鉴权
│   │   ├── workflow.py              # Multi-Agent 工作流与 SSE 流式接口
│   │   └── image.py                 # 单图生成测试接口
│   ├── core/                        # 配置、数据库、安全鉴权、结构化日志与 PII 脱敏
│   ├── graph/
│   │   ├── nodes/
│   │   │   ├── insight.py           # Product Insight Agent（商品痛点洞察）
│   │   │   ├── planner.py           # Campaign Planner（结构化爆款选题）
│   │   │   ├── writer.py            # Multi-Channel Copywriter（多平台流式创作）
│   │   │   ├── critic.py            # Compliance & Quality Critic（合规自反思闭环）
│   │   │   └── visualizer.py        # Visual Director & Image Generator
│   │   ├── subgraphs/
│   │   │   └── topic_selection.py   # 选题策划子图
│   │   ├── state.py                 # AgentState 与商品/合规数据结构定义
│   │   ├── workflow.py              # LangGraph 主图编排
│   │   ├── metrics.py               # 节点耗时与 Token 指标采集
│   │   └── utils.py                 # PostgreSQL Checkpointer 管理
│   ├── services/
│   │   ├── compliance_service.py    # 确定性电商营销合规规则引擎
│   │   ├── llm_service.py           # 文本大模型统一服务（DeepSeek / Qwen）
│   │   └── image_service.py         # 火山引擎方舟 Seedream 生图服务
│   └── main.py                      # FastAPI 应用入口（含 Windows 事件循环兼容）
├── frontend/
│   └── src/
│       ├── components/
│       │   ├── AuthPage.vue         # 现代分屏登录/注册页
│       │   ├── SidebarNav.vue       # 历史创作侧边栏与用户栏
│       │   ├── WorkflowStepper.vue  # 5 步工作流进度条
│       │   ├── ComplianceCard.vue   # 合规与质量质检报告卡
│       │   ├── ImageLightbox.vue    # 配图大图预览与下载弹窗
│       │   └── DevConsolePanel.vue  # 节点指标与流式日志终端面板
│       ├── App.vue                  # 主工作台
│       ├── api.js                   # REST + SSE 客户端封装
│       └── style.css                # 统一 Design Tokens 样式体系
├── test/
│   ├── test_compliance.py           # 合规规则引擎离线单测
│   ├── test_workflow_routing.py     # Reflection 路由与熔断离线单测
│   └── test_db_connection.py        # PostgreSQL 连通性测试脚本
├── md/                              # 架构与界面改版设计文档
├── scripts/init_db.sql              # 数据库初始化参考脚本
├── .env.example                     # 环境变量模板
├── requirements.txt                 # Python 依赖列表
└── README.md
```

## License

MIT
