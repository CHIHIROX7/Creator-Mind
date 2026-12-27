# 意图识别与 Workflow

本文说明已经实现的意图识别、工具契约、Workflow 及 C 模块的 API 和创作页面接入。当前创作流程复用 A 模块的 Research、Verification 和 B 模块的 Writer，顺序执行后返回草稿、完整证据和核查结果。

## 当前实现

| 文件 | 已实现内容 |
|---|---|
| `intent.py` | 调用 OpenAI-compatible Chat Completions；校验模型返回的意图、置信度和槽位；识别低置信度、缺少主题等需要澄清的请求 |
| `tools.py` | 定义五种工具的 Pydantic 输入/输出 Schema；只允许调用注册表中的工具，并在调用前后校验数据 |
| `state.py` | 定义意图、槽位、流程步骤、检索来源、草稿、核查结果和错误状态 |
| `workflow.py` | 按已识别的意图确定性路由；处理澄清、工具缺失、工具契约错误及执行失败 |
| `research.py` | A 模块提供的检索、基础核查及同步 Workflow 工具适配器 |
| `writer.py` | B 模块提供的文章生成与引用编号检查 |
| `../api/routes/workflow.py` | C 模块创作 API，校验请求、绑定认证用户与素材范围、组织工具并映射流程响应 |
| `frontend/src/views/CreationView.vue` | 创作按钮、素材选择、正文编辑、核查展示、复制和下载文章 |

创作请求由 FastAPI 调用同步 Workflow。Celery 负责素材索引，创作流程当前在请求内完成。现已接入认证对话 API：一般对话、资料检索、文章生成、事实核查及当前会话草稿修改复用既有 Workflow 和工具。助手回复、证据、核查结果和请求幂等标识写入消息记录。

## C 模块创作入口

`POST /api/v1/workflow/create` 要求登录和 CSRF 令牌。请求沿用 Writer 的写作字段，并增加素材范围和检索方式。

```json
{
  "topic": "青禾图书馆",
  "format": "科普文章",
  "audience": "小学生",
  "length": 200,
  "use_sources": true,
  "source_ids": null,
  "mode": "semantic"
}
```

`mode` 默认为 `keyword`，也支持 `semantic`。启用检索后，`source_ids=null` 表示本人全部已就绪事实素材，空数组表示不选素材。所有素材读取均按认证用户限定范围。

创作表单已经明确意图和槽位，API 将它们构造成 `create_content`，复用 `execute_workflow()` 固定创作路径。自由文本分类器继续提供六类意图识别。当前创作页面使用该结构化入口。

响应包含 `status`、`current_step`、`draft`、`sources`、`verification` 和 `error_message`。正常执行为 `completed`，业务失败为 `failed`，两者均返回 HTTP 200；认证和输入校验沿用 HTTP 错误状态。无来源时返回 `not_verified`，核查步骤失败时保留已生成草稿并标记待人工复核。

页面复用 `ResearchResults` 展示来源、证据定位及核查状态，生成后直接将纯文本草稿写入 Tiptap，支持编辑、复制和 TXT 下载。核查结果对应生成时的草稿快照。接口详细字段和验收步骤见 [Workflow 接入说明](Workflow接入说明.md)。

## 意图识别

调用 `classify_intent(user_input, context=None)`，返回 `IntentResult`：

| 意图 | 用途 | 必要槽位 |
|---|---|---|
| `create_content` | 创建内容 | `topic` |
| `retrieve_material` | 搜索素材 | 可选 `query`；缺省时使用原始输入 |
| `revise_draft` | 修改已有草稿 | `draft_id`、`instruction` |
| `fact_check` | 核查文本/主张 | `text` |
| `chat` | 一般对话或创作咨询 | 无 |
| `clarify` | 意图不明或置信度过低 | `clarification_question` |

可抽取槽位还有 `format`、`audience`、`length` 和 `source_ids`。未明确提供的槽位不应由模型猜测。置信度阈值在 `intent.py` 中设为 `0.65`，这是尚未用真实请求校准的临时值。

模型配置来自 `app.core.config.settings`：

- `CREATORMIND_LLM_BASE_URL`：OpenAI-compatible API base URL；代码会追加 `/chat/completions`。
- `CREATORMIND_LLM_MODEL`：模型名。
- `CREATORMIND_LLM_API_KEY`：API Key；支持不需要 Key 的本地服务。

模型需要返回符合 `IntentResult` 的 JSON。请求失败或输出不符合 Schema 时，分类器抛出 `IntentClassificationError`；`execute_workflow()` 会把它转换为 `failed` 状态。

## Workflow 路由

```text
create_content     → search_materials → write_draft → verify_draft
retrieve_material  → search_materials
revise_draft       → revise_draft → search_materials → verify_draft
fact_check         → search_materials → verify_draft
chat               → respond_chat
clarify            → 返回澄清问题，不调用工具
```

模型只产出受 Schema 约束的意图与槽位；工具选择由 Python 路由固定决定，不接受模型生成的函数名或代码。检索无来源时，创作/核查流程会返回 `not_verified` 说明，不会调用核查工具并声称已完成核查。

`execute_workflow()` 返回 `CreationState`，主要状态如下：

| `status` | 含义 |
|---|---|
| `completed` | 路由已执行完；需结合 `result.verification.status` 判断内容是否核查通过 |
| `needs_clarification` | 必要信息不足或分类器无法确定意图 |
| `unsupported` | 对应工具尚未注册 |
| `failed` | 模型、工具执行或工具契约发生错误 |

## 工具接入契约

API/任务调用方建立工具实现，并传入 `tools` 注册表。每个执行器的签名为：

```python
def executor(arguments: dict, execution_context: Mapping[str, Any]) -> dict:
    ...
```

`arguments` 会先经对应 Pydantic 输入 Schema 校验，再传给执行器；返回的 `dict` 也会按输出 Schema 校验。`execution_context` 是调用方提供的可信上下文，可包含 `user_id`、`conversation_id`、`task_id`。工具需使用可信 `user_id` 校验素材或草稿权限，不要从用户输入或模型槽位中取身份信息。

| 工具 | 输入字段 | 必须返回 |
|---|---|---|
| `search_materials` | `query`、`source_ids`（默认空数组）、`limit`（默认 5） | `status` 为 `ok` 或 `no_results`，以及 `sources`；`ok` 必须有来源，`no_results` 必须为空 |
| `write_draft` | `topic`、`format`、`audience`、`length`、`sources` | 非空 `draft` |
| `verify_draft` | `text`、`sources` | `status` 为 `verified`、`partial` 或 `not_verified`，以及 `verification_notes` |
| `revise_draft` | `draft_id`、`instruction` | 非空 `draft` |
| `respond_chat` | `message` | 非空 `message` |

## 调用示例

异步 API 中可按以下方式注册已实现的 A、B 工具，保留 Research 的完整来源列表和顺序。

```python
from functools import partial

from anyio import to_thread

from app.agents.research import research_tools
from app.agents.workflow import execute_workflow
from app.agents.writer import write_draft

# db、user_id 和 selected_ids 由认证后的异步调用方提供。
tools = {
    **research_tools(db, user_id, source_ids=selected_ids, mode="keyword"),
    "write_draft": write_draft,
}
state = await to_thread.run_sync(partial(
    execute_workflow,
    "写一篇青禾图书馆的介绍",
    tools=tools,
    execution_context={"user_id": str(user_id)},
))
```

当前 `execute_workflow()` 为同步函数。接入时由 API/任务模块负责调用它，并将返回的 `CreationState` 映射到自己的响应或任务状态接口。对话模块可将有限历史作为 `context` 传给分类器；会话历史的读取和保存由对话模块负责。

## 意图评测与阈值扫描

`backend/tests/data/intent_eval.jsonl` 包含 30 条手工标注的中文样例，每种意图各 5 条。它用于初步比较分类路由、澄清率和槽位抽取表现，不代表已经校准完成的通用基准。

在 `backend` 目录配置好 `CREATORMIND_LLM_BASE_URL`、`CREATORMIND_LLM_MODEL` 和可选的 `CREATORMIND_LLM_API_KEY` 后运行：

```powershell
python -m app.agents.evaluation
```

命令对每条样例调用一次模型，再在本地扫描 `0.00` 到 `1.00` 的置信度阈值，并输出准确率、Macro-F1、澄清率和已标注槽位精确匹配率。可用 `--thresholds 0.50,0.60,0.65,0.70` 指定候选阈值。阈值建议依据 Macro-F1 选择，平分时优先靠近当前值 `0.65`；脚本只给建议，不自动修改生产配置。每次评测会发起 30 次模型请求，阈值扫描不会重复调用模型。

## 已验证的模型与测试

本地联调使用 DeepSeek `deepseek-flash` 生成文章，Ollama `qwen3-embedding:0.6b` 提供 768 维向量。模型地址和密钥由本地 `backend/.env` 配置，服务配置示例见[根目录 README](../README.md)。

- 后端 196 项测试通过，含新 Workflow API 的顺序执行、异常、CSRF 和素材隔离测试。
- 前端 90 项测试通过，含素材范围传参、证据展示、草稿导入、失败恢复和鉴权过期测试。
- Ruff、TypeScript 检查和前端生产构建通过。
- 真实 API 联调已完成演示素材上传、异步索引、语义检索和带引用草稿生成。
- Edge 浏览器已通过创作链路自动化验收，含真实模型生成、证据展示、直接编辑与复制下载和错误恢复，见 [浏览器验收记录](C模块浏览器验收.md)。六类意图的真实模型阈值评测留待后续完成。

Verification 当前使用基础文本匹配规则，最多检查 10 条重点表述。`completed` 表示流程执行完毕，内容核查结果以 `verification.status` 为准，发布前需人工审核。

## 对话页面联动

导航“创作助手”连接真实模型和现有 Workflow。用户可选择自动识别、普通交流、资料检索、生成文章或事实核查，也可限定素材范围。回复支持复制；证据可展开并预览原文件；文章草稿可导入创作编辑器；素材库可开启指定素材对话。接口为 `POST /api/v1/conversations/{id}/chat`，支持请求幂等重试并按用户隔离。

自动测试：后端 205 项、前端 94 项通过，Ruff 与生产构建通过。真实浏览器验证普通对话、多轮上下文、素材检索/全文预览、资料到写作和编辑器导入。草稿修改的意图分类仍偶发失败，用户可重试，稳定性需继续改进。


## 前端功能入口补全

“我的作品”通过 `/api/v1/works` 提供当前用户的文章列表、保存、更新和删除；文章正文写入 PostgreSQL，按用户 ID 隔离。文章创作页从作品重新打开后保存为更新。素材库提供全文查看/下载、删除，以及失败重试和重新建立索引。创作助手的“管理记忆”可查看会话摘要和长期记忆，删除单条记忆、清空长期记忆或清除当前会话摘要。
