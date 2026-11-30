# SelfMediaAgent

基于 **LangGraph 1.0+**、**FastAPI** 与 **Vue 3** 构建的自媒体（小红书）AI 内容运营助手。支持从选题策划、爆款长文撰写、人工介入审稿（Human-in-the-loop）到配图要点提炼与 AI 自动生图的全流程自动化工作流，并通过 PostgreSQL 持久化会话状态。

## 核心功能

- **AI 爆款选题生成**：根据主题方向自动生成 5 个小红书风格候选选题。
- **Human-in-the-loop 人工介入**：在“选题确认”和“文章审稿”两个关键节点自动中断等待人工决策，支持审核驳回并结合修改意见重写。
- **AI 文章流式撰写**：根据选定选题与修订意见生成结构清晰、口语化的 Markdown 长文。
- **自动视觉要点提取与生图**：自动提炼 3 个配图描述，并调用火山引擎方舟 Doubao-Seedream 并行生成小红书风格配图。
- **状态持久化与历史记录**：基于 PostgreSQL + `langgraph-checkpoint-postgres` 持久化工作流状态，支持多会话切换与管理。
- **用户认证与可观测性**：内置 JWT 注册/登录鉴权、结构化日志（含 PII 敏感信息脱敏）及可选的 LangSmith 链路追踪。

## 工作流架构

```mermaid
flowchart TD
    START([START]) --> plan_topics["plan_topics<br/>(AI 生成 5 个候选选题)"]
    plan_topics --> human_select["INTERRUPT: human_select_topic<br/>(人工选择选题)"]
    human_select --> write_draft["write_draft<br/>(AI 撰写/修订文章草稿)"]
    write_draft --> human_review["INTERRUPT: human_review<br/>(人工审稿：通过 / 驳回)"]
    human_review -- "驳回 (携带修改意见)" --> write_draft
    human_review -- "通过" --> extract_visuals["extract_visuals<br/>(提取 3 个视觉配图要点)"]
    extract_visuals --> generate_images["generate_images<br/>(Doubao-Seedream 并行生成配图)"]
    generate_images --> END([END])
```

## 技术栈

- **后端**：Python 3.10+、FastAPI、Uvicorn、LangGraph 1.0+、LangChain、SQLAlchemy (AsyncIO)、Pydantic v2、Structlog
- **前端**：Vue 3、Vite、Axios
- **数据库**：PostgreSQL 16（`asyncpg` + `psycopg3` / `AsyncPostgresSaver`）
- **模型服务**：火山引擎方舟（文本生成 `Doubao-Seed` + 图像生成 `Doubao-Seedream`）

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

> 后端启动时会自动创建 `users` 表和 LangGraph Checkpointer 所需的全部表结构，无需手动建表（初始化参考脚本见 `scripts/init_db.sql`）。

### 2. 配置环境变量

复制 `.env.example` 为 `.env` 并填写你的 API Key：

```bash
# Windows (PowerShell)
Copy-Item .env.example .env

# Linux / macOS
cp .env.example .env
```

重点配置项说明：

| 环境变量 | 必填 | 说明 |
| :--- | :---: | :--- |
| `DATABASE_URL` | 是 | SQLAlchemy 异步连接串，默认对应上述 Docker PostgreSQL |
| `POSTGRES_URI` | 是 | LangGraph Checkpointer 连接串，需与 `DATABASE_URL` 指向同一数据库 |
| `LLM_API_KEY` | 是 | 火山引擎方舟 API Key（需在方舟控制台开通对应模型） |
| `LLM_MODEL` | 是 | 文章写作标准模型，默认 `doubao-seed-2-1-turbo-260628` |
| `LLM_MODEL_FAST` | 是 | 选题与要点提取快速模型，默认 `doubao-seed-2-0-mini-260428` |
| `IMAGE_API_KEY` | 是 | 图片生成 API Key（可直接复用火山引擎方舟 Key） |
| `IMAGE_BASE_URL` | 是 | 默认 `https://ark.cn-beijing.volces.com/api/v3` |
| `IMAGE_MODEL` | 是 | 文生图模型，默认 `doubao-seedream-5-0-flash-260915` |
| `LANGCHAIN_TRACING_V2` | 否 | 是否启用 LangSmith 追踪（`true` / `false`） |
| `JWT_SECRET_KEY` | 否 | JWT 签名密钥，生产环境建议自定义为随机强密钥 |

### 3. 安装并启动后端

```bash
# 创建并激活虚拟环境
python -m venv .venv

# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1

# Linux / macOS
source .venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 启动后端服务（推荐，已内置 Windows SelectorEventLoop 兼容）
python -m app.main
```

启动成功后可访问：
- 健康检查：`http://localhost:8000/health`
- Swagger API 文档：`http://localhost:8000/docs`

> **Windows 提示**：`psycopg` 异步模式要求 `SelectorEventLoop`，直接运行 `python -m app.main` 已内置兼容；如手动使用 `uvicorn` 启动，请加上 `--loop app.main:win_loop_factory`。

### 4. 安装并启动前端

新开一个终端窗口：

```bash
cd frontend
npm install
npm run dev
```

启动后访问终端输出的地址（默认 `http://localhost:3000`，端口被占用时 Vite 会自动顺延至 `3001`）。首次使用请在登录页点击 **“立即注册”** 创建本地账号。

## 核心 API 接口

| 模块 | 方法与路径 | 说明 |
| :--- | :--- | :--- |
| **认证** | `POST /api/v1/auth/register` | 用户注册（用户名 ≥ 3 字符，密码 ≥ 6 字符） |
| **认证** | `POST /api/v1/auth/login` | 用户登录，返回 JWT Token |
| **认证** | `GET /api/v1/auth/me` | 获取当前登录用户信息 |
| **工作流** | `POST /api/v1/workflow/start` | 启动新工作流并生成候选选题 |
| **工作流** | `GET /api/v1/workflow/state/{thread_id}` | 查询指定工作流当前状态 |
| **工作流** | `POST /api/v1/workflow/resume/{thread_id}` | 恢复工作流（`select_topic` / `approve` / `reject`） |
| **图片** | `POST /api/v1/image/generate` | 单张配图生成测试接口 |

## 项目结构

```text
SelfMediaAgent/
├── app/
│   ├── api/v1/
│   │   ├── auth.py              # 注册与登录鉴权接口
│   │   ├── workflow.py          # 工作流核心接口
│   │   └── image.py             # 图片生成测试接口
│   ├── core/
│   │   ├── config.py            # 环境变量配置管理
│   │   ├── db.py                # SQLAlchemy 异步数据库连接
│   │   ├── security.py          # JWT 与密码哈希
│   │   ├── logger.py            # 结构化日志系统
│   │   ├── middleware.py        # 请求日志中间件
│   │   ├── callbacks.py         # LangChain 回调
│   │   └── pii_anonymizer.py    # 敏感信息脱敏
│   ├── dependencies/
│   │   └── auth.py              # 鉴权依赖注入
│   ├── graph/
│   │   ├── nodes/               # LangGraph 节点（planner / writer / visualizer / human）
│   │   ├── subgraphs/           # 子图定义
│   │   ├── state.py             # 图状态定义
│   │   ├── workflow.py          # 工作流编排
│   │   ├── metrics.py           # 节点耗时与 Token 统计
│   │   └── utils.py             # PostgreSQL Checkpointer 管理
│   ├── models/
│   │   └── user.py              # User ORM 模型
│   ├── services/
│   │   ├── llm_service.py       # 火山引擎方舟文本模型服务
│   │   └── image_service.py     # 火山引擎方舟生图服务
│   └── main.py                  # FastAPI 应用入口
├── frontend/                    # Vue 3 + Vite 前端应用
├── scripts/
│   └── init_db.sql              # 数据库初始化参考脚本
├── static/images/generated/     # 运行时生成的配图存放目录（Git 已忽略）
├── test/
│   └── test_db_connection.py    # 数据库连接测试脚本
├── .env.example                 # 环境变量配置模板
├── requirements.txt             # Python 依赖列表
└── README.md
```

## License

MIT
