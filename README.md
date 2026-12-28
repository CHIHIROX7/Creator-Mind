# CreatorMind

CreatorMind 是一个面向知识型内容创作者的创作工作台。它把用户自己的素材、AI 写作和证据核查放进同一条流程：从灵感和资料出发，生成草稿，检查重要表述，再由用户编辑、保存和导出。

## 项目能力

- **创作工作台**：集中提供写作、作品、知识图解、互动导读、素材和对话入口，展示最近加入的资料。
- **文章创作**：选择主题、体裁、读者、目标字数和素材范围，提交 Celery 后台任务，按 Research → Writer → Verification 工作流生成文章；支持查看进度、历史任务、取消排队、失败重试和导入正文。
- **检索与核查**：支持关键词和语义检索，展示证据摘录、来源、页码或原文位置。无来源时明确标记为 `not_verified`。
- **富文本排版**：直接命名文章；设置字体、字号、文字颜色、高亮、下划线与段落格式，保存后继续编辑并保留样式，可导出 HTML 或纯文字。
- **文章辅助**：生成标题、摘要和发布文案；对选中文段进行润色、缩写或扩写；根据文章生成知识卡片和自测题。
- **素材库**：上传 PDF、Markdown、TXT、PNG、JPEG、WebP，查看或下载原文件，查看索引状态，重试或重建索引，也可以删除素材。
- **创作对话**：保存多轮会话，支持一般对话、素材检索、文章生成、事实核查和当前会话草稿修改；可设置角色偏好、上传附件、将结果带入编辑器，并查看或清理长期记忆。
- **知识图解**：从作品或事实素材自动提炼流程图、时间线或内容脉络；在 SVG 画布编辑标题、节点、文字和连线，调整背景与字体，并导出 SVG / PNG。
- **互动知识导读**：围绕已保存作品生成可翻页的问题与回答卡，支持本地、联网或混合检索，展示参考资料及可选对照结果。
- **创作项目与作品**：按主题新建项目，将文章、知识图解和互动导读保存到同一项目；支持项目改名、作品归类与重新打开编辑。原有文章保留在“未归入项目”。
- **作品与素材广场**：用户可发布自己的作品或已完成索引的素材，直接展示内容并附来源；可按作者开放的权限下载或添加到个人库，也可点赞、评论、收藏和私信交流。
- **账号与访问控制**：本机初始化管理员、普通用户注册、账号管理、登录、退出、修改密码、修改显示名称、上传头像和注销账号；素材、对话、记忆和作品按账号隔离。

### 页面与使用流程

| 页面 | 路径 | 主要操作 |
|---|---|---|
| 创作工作台 | `/` | 选择创作入口、查看最近资料 |
| 素材库 | `/library` | 上传、预览、下载和管理索引；将素材带入对话或图解 |
| 文章创作 | `/creation` | 提交后台创作任务、查看进度与历史、导入正文、富文本编辑、保存与导出 |
| 我的作品 | `/works` | 管理创作项目、归类作品，继续编辑文章、图解或导读 |
| 项目详情 | `/projects/:projectId` | 查看项目封面、作品统计与缩略预览，继续最近编辑或在项目内新建文章 |
| 知识图解 | `/diagrams` | 生成、编辑、排序和导出流程图或时间线 |
| 互动知识导读 | `/guide` | 选择作品与素材范围，生成阅读问题卡并回查依据 |
| 创作对话 | `/conversations` | 多轮讨论、上传附件、使用角色偏好和意图驱动工具 |
| 作品与素材广场 | `/community` | 发布作品或素材、浏览分享、互动、私信及添加到个人库 |
| 用户注册 | `/register` | 自主注册普通用户账号，完成后登录 |
| 账号管理 | `/accounts` | 管理账号、分页筛选，查看登录记录及管理员操作日志 |
| 账号设置 | `/settings` | 管理个人资料、头像、密码和账号注销 |

建议从“上传素材 → 等待索引就绪 → 生成文章 → 编辑与核查 → 保存作品”开始，再将作品制作成知识图解或互动导读。没有素材时也可直接写作，但生成内容不具备素材引用依据。

素材库提供“共享素材 / 我的素材与上传”两个空间。共享书架现有 105 张带可追溯专题来源的知识卡，覆盖 13 个学科分类，支持分类、搜索和分页。每张卡展示完整介绍与来源链接；创作、检索、对话、导读和图解按问题检索共享卡及可读取的专题页文字，返回来源链接供回查。卡片文字与外部资源分别标注许可；免费访问不代表允许任意转载。加入个人素材库会创建账号私有副本；用户上传不会自动公开。目录随项目版本维护，无需新增数据库迁移。详细说明见 [共享素材库说明](docs/共享素材库说明.md)。

作品与素材广场供登录用户浏览和发布。发布作品会保存当时的内容快照；发布素材要求索引已完成，并在广场卡片展示素材文字与来源链接。作者可开放或关闭下载/加入个人库；关闭时其他用户仍可浏览和互动，但不能复制或下载。广场支持按作品/素材、我的发布和收藏筛选，点赞、评论及私信采用独立记录；私信以聊天会话形式呈现。该功能需要数据库迁移 `20270102_0013`。

互动导读支持“本地素材库 / 联网搜索（DDGS） / 本地 + 联网”。DDGS 无需搜索 API Key，联网会向外部搜索引擎发送问题或自定义检索词，返回的标题、URL、摘要和检索时间以 W 编号交给现有模型；不会自动上传整篇文章。网页摘要不等于网页全文或独立事实证明。联网导读额外调用模型逐条对照文章/回答与搜索摘要，区分资料支持、明确矛盾和证据不足，并展示证据原句、链接与更正建议；程序校验原句确实出现在输入和对应来源，无法回查的模型引用降为证据不足。该结果属于模型辅助对照，不是独立事实保证。联网结果支持查看原网页、随导读保存和下载，失败时会明确提示并保留文章解释。依赖随后端安装（`pip install -e ".[dev]"`），更新依赖后重启后端；DDGS 稳定性受网络和上游限流影响。无引用卡片以“根据文章解释”展示，并区分未检索到片段、检索结果未被引用和未使用素材等原因；文章段落不作为独立事实证明。卡片中的“补充资料与重新检索”支持修改关键词、按当前素材范围和检索方式重新生成并核查单张卡，也可添加资料后刷新素材列表。重新检索会替换该卡回答与解释；已有编辑时会先确认。参考资料以来源链接、简短大意和可展开的检索片段展示，未被回答引用的联网结果也会保留。简短大意从检索片段截取，不额外调用模型概括。有相关资料但不能直接核实时，卡片显示“相关资料供参考”；逐条对照详情默认折叠，明确的资料矛盾仍会提示。概览统计附参考资料的卡片，避免将未逐字匹配等同于内容错误。核查标准保持独立，检索相关性不代表事实已证实。

图解生成复用现有模型，支持自动判断流程、时间线或内容脉络，并输出“节点短标题 + 一句说明 + 证据编号”。新格式允许忠于原文的概括，不因转述而替换成整段摘录；清除 Markdown 和回答模板前缀、合并重复节点，并检查引用编号及数字/单位是否出现在引用资料中。程序检查不等于语义事实核查，非逐字匹配的概括保留待复核状态，画布不展示核查提示。旧图解仍兼容；重新生成才会应用新的提炼规则。

知识图解的节点支持鼠标或触屏拖动：按住手柄移动，落点提示会显示插入位置，松开后同步更新预览与 PNG 导出顺序。也可使用上下移动按钮，或聚焦手柄后按上下方向键。节点证据随原节点保留；修改文字或时间后需重新核对。预览支持缩放和横竖版切换，缩放不改变导出图片分辨率。预览采用可编辑 SVG，图形、文字与连线分层选择：拖动图形移动节点，拖动文字调整文字偏移，单击标题，或双击正文与连线，在画布原位修改文字，Enter 完成、Esc 取消。工作区采用画布与右侧属性栏布局，支持撤销/重做和方向键微调（Shift 加速）。选中图形后可拖动右侧手柄调整宽度；选中连线可拖动改变走向，切换实虚线和箭头。支持 SVG 矢量下载及同源 PNG 导出，画布不显示待核对字样，核查状态保留在编辑面板中。排版和文字偏移随作品保存。右侧属性支持纯色/方格/点阵背景、全局字体、标题字号和颜色、节点填充与边框、节点独立字体/加粗/斜体及连线颜色和粗细；顶部说明、步骤标签、证据编号展示与脚注均可双击原位编辑，展示修改不改变底层证据和来源。字体使用设备已安装字体，SVG 不内嵌字体文件。

文章、图解和导读的“保存到作品”入口均可选择已有项目或新建项目，也可暂不归类。图解存在未保存内容时，站内跳转和主动退出登录会提示“保存并离开 / 不保存并离开 / 继续编辑”；保存失败会保留编辑并阻止离开。刷新或关闭浏览器使用浏览器原生提醒；本地草稿可用于恢复，正式归档仍需保存到作品。图解和导读保存的是可重新编辑的结构化快照，并保留生成时的证据与核查标记，不会覆盖原文章。

文章、图解和导读支持本地自动草稿：停止编辑约 0.9 秒后写入当前浏览器，刷新或重新打开同一编辑入口后可选择恢复或丢弃。文章草稿包含富文本与光标位置，图解包含节点和最近编辑节点，导读包含问题卡及尚未完成的解释编辑。草稿和最近位置按账号区分，保存状态会显示自动保存、正式归档或保存失败。正式保存后清理对应本地草稿；本地草稿不跨设备同步，清理浏览器数据后无法恢复。

项目封面沿用绿色与纸张纹理，按项目生成封面样式。作品卡片按类型展示正文、流程节点或阅读问题缩略预览；项目详情显示三类作品数量和最近编辑入口。从项目内新建文章时默认归入该项目。当前版本复用现有作品与项目接口，无需新增数据库迁移。

### 账号管理与后台创作任务

本地演示管理员：用户名 `admin`，密码 `creator123@`。该账号密码仅对应当前演示环境，并非应用自动创建的默认账号；公开仓库中的密码任何人都能看到，请勿用于公开部署或其他环境，使用后应立即修改。

注册、管理员重置和修改密码要求包含英文字母、数字及特殊字符，最多 128 个字符；页面实时提示密码强度，不限制最短长度。已有账号密码在修改前仍可使用。

普通用户通过 `/register` 注册；管理员通过 `/accounts` 创建、启用或停用普通账号，并重置密码。账号目录支持用户名搜索、状态与角色筛选及服务端分页；安全记录展示登录成功与凭据错误，管理员操作日志记录成功创建、启停账号和重置密码。记录从启用后开始保存，不包含密码、会话令牌或 IP 地址，目前没有自动清理策略。停用账号或重置密码会撤销该账号现有登录会话。账号角色由服务端校验，个人素材、作品、会话和任务按认证账号隔离。

在 `/creation` 提交创作后，可离开页面，稍后展开“我的创作任务”查看进度与结果。排队任务可取消，失败任务可使用原参数重试；完成后点击“导入正文”，将正文、来源和核查结果带入编辑器，再手动保存到作品。已有正文时导入前会确认，任务本身不会自动创建作品。任务提交使用 `Idempotency-Key` 请求头防止同一请求重复入队，重试和取消使用当前 `attempt` 检查任务版本。

从旧版本升级时，先备份数据库，在 `backend` 执行 `python -m alembic upgrade head`，应用新增迁移 `20261231_0011` 和 `20270101_0012`，再重启 API 与 Celery Worker。迁移仅在旧账号总数为 1 时将该账号设为管理员，部署前需确认其归属；多个旧账号均保留为普通用户，无管理员时使用本机 `init-user` 命令创建管理员。

Worker 并发数默认 2，创作任务超时默认 600 秒，分别通过 `CREATORMIND_CREATION_CONCURRENCY` 和 `CREATORMIND_CREATION_TIMEOUT` 配置。Windows threads 模式不能保证强制终止超时线程；需要进程级超时中止时使用 Linux prefork。具体接口、部署和联调步骤见 [账号管理与异步创作](docs/accounts-jobs.md)。本地已使用真实 DeepSeek 验证异步创作，并检查任务结果导入编辑器。

### 文章命名与字体排版

在文章编辑区顶部的“文章名称”中直接命名，也可在保存弹窗中调整作品名称。选中文字后可设置字体、字号、文字颜色、高亮和下划线；未选择文字时，设置会用于后续输入。字体取决于设备安装情况，缺少时使用备用字体。

| 操作 | 保留的内容 |
|---|---|
| 自动草稿与恢复 | 当前浏览器内的正文排版、名称和编辑位置 |
| 保存到作品 / 保存修改 | 数据库中的纯正文及富文本排版快照，重新打开可继续编辑 |
| 导出 HTML | 带字体、字号、颜色等排版的文章 |
| 复制正文 / 下载 TXT | 纯文字正文，不含字体样式 |

文章排版通过已有 `works.data.doc` 字段保存，既有纯文字文章仍可打开；本次排版更新不增加数据库迁移。空白提示在编辑区获得焦点或输入正文后隐藏，不覆盖正文或列表标记。

## 总体架构

```text
Vue 3 + TypeScript 前端
  ├─ 工作台、文章创作、素材库、创作对话、作品、图解、导读、设置
  ├─ Vue Router + Pinia + Tiptap
  └─ 同源 /api 代理
          │
          ▼
FastAPI 后端 /api/v1
  ├─ Auth：Cookie 会话、CSRF、账号隔离
  ├─ Intent + Workflow：结构化识别并按固定路由编排工具
  ├─ Research / Verification：素材检索、证据定位和核查
  ├─ Writer：统一 OpenAI-compatible 模型服务
  ├─ Chat：会话历史、上下文记忆和多功能联动
  ├─ Article / Works / Projects：文章辅助、作品持久化与创作项目归档
  ├─ Diagrams / Guides：结构化图解与互动导读
  └─ Community：广场发布、互动、个人库添加与私信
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
  app/api/routes/   认证、素材、对话、创作、作品与项目、图解和导读 API
  app/models/       SQLAlchemy 数据模型
  app/retrieval/    文档切片、向量与关键词检索、引用回查
  app/workers/      Celery 素材索引与文章创作任务
  alembic/          数据库迁移
  tests/            后端测试和中文意图评测样例
frontend/
  src/api/          带身份边界的 API 客户端
  src/components/   共享 UI、证据展示、文件预览、文章助手与图解编辑器
  src/composables/  本地自动草稿、恢复及未保存内容的离开提醒
  src/views/        工作台、创作、素材、对话、作品、图解、导读与设置页面
  src/utils/        图解绘制与导出、字体样式、最近编辑位置等工具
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

### 已有环境更新

拉取更新后，先升级数据库，再启动或重启后端：

```powershell
Set-Location backend
.\.venv\Scripts\python.exe -m alembic upgrade head
```

创作项目与结构化作品保存需要迁移 `20261230_0010`。迁移会保留已有文章，其类型为 `article`，默认不归入项目；已有账号不需要重复初始化。若尚未应用迁移，项目列表和作品保存接口将无法正常使用。作品广场需要继续应用迁移 `20270102_0013`，以创建广场发布、评论、点赞、收藏和私信表；执行 `alembic upgrade head` 会按依赖顺序应用未执行的迁移。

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
| `/auth/*` | 登录、退出、当前身份、个人资料、头像、修改密码、注销和 CSRF |
| `/sources` | 上传、分页列表、计数、全文下载、检索、核查、索引重试/重建和删除 |
| `/workflow/create` | 保留同步创作接口 |
| `/workflow/jobs` | 异步创作、任务列表、详情与失败重试 |
| `/auth/register`、`/admin/users` | 注册与管理员账号操作 |
| `/admin/users-page`、`/admin/audit-events` | 管理员账号分页、筛选与登录/操作记录 |
| `/article/assist` | 标题/摘要/发布文案、选段改写和学习卡片/测验 |
| `/conversations` | 会话和消息历史、会话记忆管理 |
| `/conversations/{id}/chat` | 真实聊天及意图驱动的工具流程 |
| `/works` | 保存、分页读取、更新和删除文章、图解及导读作品；通过 `offset` 翻页，每页最多 200 项 |
| `/works/projects` | 列出或创建当前账号的创作项目 |
| `/works/projects/{id}` | 修改项目名称 |
| `/diagrams/generate` | 从作品或事实素材生成流程图、时间线及证据快照 |
| `/guides/*` | 生成互动导读和重试问题卡 |
| `/community/*` | 广场内容发布与分页、评论、点赞、收藏、下载/加入个人库及私信 |

更多字段和响应结构见 FastAPI 文档，以及 [Workflow 接入说明](docs/Workflow接入说明.md)。模块实现细节见 [意图识别与 Workflow](<docs/意图识别与 WorkflowREADME.md>)。

意图层识别 `create_content`、`retrieve_material`、`revise_draft`、`fact_check`、`chat` 和 `clarify`。Workflow 的工具调用由代码固定路由，Pydantic 校验工具输入和输出；模型不能自行指定可执行函数。聊天接口使用 `request_id` 支持幂等重试。

## 测试与检查

首次安装开发依赖后，在仓库根目录运行：

```powershell
.\scripts\check.ps1
```

脚本依次运行后端 Ruff 和 pytest、前端 TypeScript 检查、Vitest 及生产构建。部分 PostgreSQL、Redis 或 MinIO 集成测试需要按测试配置提供独立的测试服务凭据；不要让测试指向日常开发数据。

集成测试使用的配置如下；未提供对应变量时，部分用例会跳过：

| 测试配置 | 用途 |
|---|---|
| `CREATORMIND_TEST_DATABASE_URL` | 独立 PostgreSQL 测试库，使用 `postgresql+asyncpg://` 地址 |
| `CREATORMIND_TEST_REDIS_URL` | Redis 会话与限流集成测试 |
| `CREATORMIND_TEST_S3_ENDPOINT_URL` | MinIO / S3 测试端点 |
| `CREATORMIND_TEST_S3_ACCESS_KEY` / `CREATORMIND_TEST_S3_SECRET_KEY` | 测试对象存储凭据 |

最近一轮共享素材和作品广场改动的前端 Vitest **148 项**通过，TypeScript 检查和生产构建通过；共享素材后端定向测试 **1 项通过、2 项因未设置独立测试数据库而跳过**。本轮未运行完整后端集成套件，也未做完整浏览器端到端验收。较早的项目详情、草稿恢复与字体排版验收记录为后端 249 项、前端 131 项测试通过，并覆盖了对应浏览器交互；这些历史数量不代表当前所有功能在其他环境均已验收。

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
- 图解与导读须点击“保存到作品”后才会持久化；重新打开后可继续修改，不会写回生成时的原文章或素材。图解的 `supported` 表示与原文匹配，不代表客观事实已被证实。
- 公开注册仅创建普通用户。详见[账号管理及异步创作验收步骤](docs/accounts-jobs.md)。
- 注销账号需验证当前密码并输入确认文字；须先删除账号下的素材，唯一可用账号不能注销。
- 图片索引依赖额外视觉模型；文本素材不依赖视觉模型。

## 相关文档

- [Workflow API 接入与验收](docs/Workflow接入说明.md)
- [C 模块浏览器验收记录](docs/C模块浏览器验收.md)
- [RAG 模块实施说明](docs/RAG模块实施说明.md)
- [知识图解：接口、交互与验收](docs/知识图解模块说明.md)
- [创作项目与作品保存](docs/创作项目与作品保存.md)
- [用户认证设计](docs/user-auth-design.md)
- [系统架构设计](docs/architecture.md)
