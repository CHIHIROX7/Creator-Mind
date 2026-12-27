# CreatorMind

CreatorMind 是一个面向知识型内容创作者的创作工作台。它把用户自己的素材、AI 写作和证据核查放进同一条流程：从灵感和资料出发，生成草稿，检查重要表述，再由用户编辑、保存和导出。

## 项目能力

- **创作工作台**：提供写作、素材和对话入口，并显示当前账号的素材数量。
- **文章创作**：选择主题、体裁、读者、目标字数和素材范围，调用 Research → Writer → Verification 工作流生成文章。
- **检索与核查**：支持关键词和语义检索，展示证据摘录、来源、页码或原文位置。无来源时明确标记为 `not_verified`。
- **文章辅助**：生成标题、摘要和发布文案；对选中文段进行润色、缩写或扩写；根据文章生成知识卡片和自测题。
- **素材库**：上传 PDF、Markdown、TXT、PNG、JPEG、WebP，查看或下载原文件，查看索引状态，重试或重建索引，也可以删除素材。
- **创作助手**：保存多轮会话，支持一般对话、素材检索、文章生成、事实核查和当前会话草稿修改。可查看或清理长期记忆。
- **我的作品**：保存文章到数据库，重新打开编辑或删除。
- **账号与访问控制**：本机初始化管理员、普通用户注册、账号管理、登录、退出、修改密码；素材、对话、记忆和作品按账号隔离。

## 总体架构

```text
Vue 3 + TypeScript 前端
  ├─ 创作工作台、创作页、素材库、创作助手、我的作品、账号设置
  ├─ Vue Router + Pinia + Tiptap
  └─ 同源 /api 代理
          │
          ▼
FastAPI 后端 /api/v1
  ├─ Auth：Cookie 会话、CSRF、账号隔离
  ├─ Intent + Workflow：结构化识别并按固定路由编排工具
  ├─ Research：素材检索、证据定位和核查
  ├─ Writer：统一 OpenAI-compatible 模型服务
  ├─ Chat：会话历史、上下文记忆和多功能联动
  └─ Article / Works：文章辅助与作品持久化
      │              │                 │
      ▼              ▼                 ▼
PostgreSQL 16     Redis + Celery       MinIO / S3
+ pgvector        素材异步索引          原始文件
```

创作页提交后台任务，Celery 执行文章生成、素材解析和向量索引。模型通过 OpenAI-compatible Chat Completions 接口调用。语义检索使用配置的 Embedding 服务，向量维度为 768。

### 主要技术栈

| 层次 | 技术 |
|---|---|
| 前端 | Vue 3、TypeScript、Vite、Vue Router、Pinia、Tailwind CSS、Tiptap |
| 后端 | Python 3.12、FastAPI、Pydantic v2、SQLAlchemy 2 Async、Alembic |
| 数据与存储 | PostgreSQL 16、pgvector、Redis、MinIO / S3 |
| 异步任务 | Celery |
| AI | OpenAI-compatible 聊天模型；可接 DeepSeek 等服务；Embedding 使用兼容服务，例如 Qwen Embedding |
| 工程与测试 | Docker Compose、pytest、Ruff、Vitest、TypeScript、Playwright 手工/浏览器验收 |

## 主要目录

```text
backend/
  app/agents/       意图识别、工具契约、Research、Writer 和 Workflow
  app/api/routes/   认证、素材、对话、创作、文章和作品 API
  app/models/       SQLAlchemy 数据模型
  app/retrieval/    文档切片、向量与关键词检索、引用回查
  app/workers/      Celery 素材索引与文章创作任务
  alembic/          数据库迁移
  tests/            后端测试和中文意图评测样例
frontend/
  src/api/          带身份边界的 API 客户端
  src/components/   共享 UI、证据展示、文件预览和文章助手
  src/views/        工作台、创作、素材、对话、作品和设置页面
  src/stores/       认证、界面和临时草稿状态
scripts/
  setup.ps1         Windows 开发环境初始化
  check.ps1         后端与前端检查入口
docs/               RAG、认证和 Workflow 等模块文档
compose.yaml        本地基础设施及可选全栈容器配置
```

## 本地开发（Windows / PowerShell）

准备 Docker Desktop、Python 3.12、Node.js/npm 和 Git。在仓库根目录执行：

```powershell
.\scripts\setup.ps1
```

脚本会创建本地 `.env` 文件、生成后端认证密钥、安装 Python 和前端依赖。随后启动 PostgreSQL、Redis 和 MinIO：

```powershell
docker compose up -d postgres redis minio
```

打开一个 PowerShell 窗口，迁移数据库并初始化管理员。升级前请核对[原账号的管理员迁移规则](docs/accounts-jobs.md)，已有管理员时跳过第二条 Python 命令。

```powershell
Set-Location backend
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m app.cli.auth init-user --username creator
```

初始化命令会在终端中隐藏提示输入密码，不要把密码作为命令行参数传入。

在独立窗口启动 API：

```powershell
Set-Location backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --no-proxy-headers
```

再开一个窗口启动素材索引与文章创作 Worker。

```powershell
Set-Location backend
.\.venv\Scripts\python.exe -m celery -A app.workers.celery_app:celery_app worker --loglevel=info --pool=threads
```

最后启动前端：

```powershell
Set-Location frontend
npm run dev
```

访问：

- 前端：<http://localhost:5173>
- API 文档（开发环境）：<http://localhost:8000/docs>
- API 健康检查：<http://localhost:8000/api/v1/health>
- API 就绪检查：<http://localhost:8000/api/v1/health/ready>
- MinIO Console：<http://localhost:19001>

停止基础设施但保留本地数据：

```powershell
docker compose stop
```

### 可选：Docker Compose 全栈启动

先运行 `scripts/setup.ps1`，配置 `backend/.env` 中的模型及认证参数，再执行：

```powershell
docker compose --profile full up --build
```

全栈 profile 会启动基础设施、API、Celery Worker 和前端开发服务。容器内服务地址由 Compose 覆盖配置。使用本机模型服务时，需要确保容器可以访问宿主机模型端口。

## 模型配置

后端读取 `backend/.env` 或环境变量。初始模板在 `backend/.env.example`，前端代理配置见 `frontend/.env.example`。至少检查以下设置：

| 变量 | 用途 |
|---|---|
| `CREATORMIND_LLM_BASE_URL` | 聊天模型 OpenAI-compatible API 根地址 |
| `CREATORMIND_LLM_MODEL` | 聊天模型名称 |
| `CREATORMIND_LLM_API_KEY` | 模型服务密钥；本地无密钥服务可留空 |
| `CREATORMIND_EMBEDDING_BASE_URL` | Embedding API 根地址 |
| `CREATORMIND_EMBEDDING_MODEL` | Embedding 模型名称 |
| `CREATORMIND_EMBEDDING_DIMENSIONS` | 向量维度，当前数据库配置为 `768` |
| `CREATORMIND_VISION_BASE_URL` / `CREATORMIND_VISION_MODEL` | 图片索引需要的视觉模型服务 |

DeepSeek 配置示例：

```dotenv
CREATORMIND_LLM_BASE_URL=https://api.deepseek.com
CREATORMIND_LLM_MODEL=deepseek-flash
CREATORMIND_LLM_API_KEY=在本机填写自己的密钥
```

语义检索需要可用的 Embedding 服务。修改 Embedding 模型或维度前，先确认模型实际输出维度与数据库一致，并为既有素材重新建立索引。图片索引需要视觉模型；未配置时仍可使用文本素材。

`backend/.env`、根目录 `.env` 和密钥不要提交到 Git。部署环境请使用独立凭据和 HTTPS，并设置严格匹配的 CORS 与可信来源。

## API 与工作流

API 前缀为 `/api/v1`。主要入口如下：

| 路由 | 功能 |
|---|---|
| `/auth/*` | 登录、退出、当前身份、修改密码和 CSRF |
| `/sources` | 上传、分页列表、计数、全文下载、检索、核查、索引重试/重建和删除 |
| `/workflow/create` | 保留同步创作接口 |
| `/workflow/jobs` | 异步创作、任务列表、详情与失败重试 |
| `/auth/register`、`/admin/users` | 注册与管理员账号操作 |
| `/article/assist` | 标题/摘要/发布文案、选段改写和学习卡片/测验 |
| `/conversations` | 会话和消息历史、会话记忆管理 |
| `/conversations/{id}/chat` | 真实聊天及意图驱动的工具流程 |
| `/works` | 保存、读取、更新和删除作品 |

更多字段和响应结构见 FastAPI 文档，以及 [Workflow 接入说明](docs/Workflow接入说明.md)。模块实现细节见 [意图识别与 Workflow](<docs/意图识别与 WorkflowREADME.md>)。

意图层识别 `create_content`、`retrieve_material`、`revise_draft`、`fact_check`、`chat` 和 `clarify`。Workflow 的工具调用由代码固定路由，Pydantic 校验工具输入和输出；模型不能自行指定可执行函数。聊天接口使用 `request_id` 支持幂等重试。

## 测试与检查

首次安装开发依赖后，在仓库根目录运行：

```powershell
.\scripts\check.ps1
```

脚本依次运行后端 Ruff 和 pytest、前端 TypeScript 检查、Vitest 及生产构建。部分 PostgreSQL、Redis 或 MinIO 集成测试需要按测试配置提供独立的测试服务凭据；不要让测试指向日常开发数据。

单独运行：

```powershell
Set-Location backend
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m pytest

Set-Location ..\frontend
npm run typecheck
npm test
npm run build
```

中文意图评测集位于 `backend/tests/data/intent_eval.jsonl`。配置好模型服务后，可在 `backend` 目录运行：

```powershell
.\.venv\Scripts\python.exe -m app.agents.evaluation
```

评测会调用配置的聊天模型并报告分类、澄清与槽位指标；置信度阈值 `0.65` 目前仍是初始值，尚需用更多真实请求校准。

## 当前边界

- 内容生成与核查依赖模型配置；事实核查基于当前素材和基础匹配规则，不能替代人工审核。
- 创作页需要运行 Celery Worker。用户可离开页面，稍后从“我的创作任务”导入正文。
- 聊天与作品按账号持久化。创作页未保存的临时正文不等同于已保存作品；请点击“保存到作品”或下载。
- 注册仅创建普通用户，管理员由本机初始化。详见[账号管理及异步创作验收步骤](docs/accounts-jobs.md)。
- 图片索引依赖额外视觉模型；文本素材不依赖视觉模型。

## 相关文档

- [Workflow API 接入与验收](docs/Workflow接入说明.md)
- [C 模块浏览器验收记录](docs/C模块浏览器验收.md)
- [RAG 模块实施说明](docs/RAG模块实施说明.md)
- [用户认证设计](docs/user-auth-design.md)
- [系统架构设计](docs/architecture.md)
