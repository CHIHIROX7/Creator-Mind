# C 模块 Workflow 与创作页面接入

创作页面通过 `POST /api/v1/workflow/create` 运行 Research、Writer 和 Verification，复用 A、B 模块的工具实现。

## 请求

需要登录，并使用现有 API 客户端携带会话 Cookie 和 CSRF 令牌。

```json
{
  "topic": "青禾图书馆",
  "format": "科普文章",
  "audience": "普通读者",
  "length": 800,
  "use_sources": true,
  "source_ids": null,
  "mode": "keyword"
}
```

- `topic` 为 2–1000 字符，`length` 为 1–5000。
- `use_sources` 默认 `false`。启用后，`source_ids=null` 检索当前用户的全部已就绪事实素材，空数组表示不选素材，也可以提供至多 100 个 UUID。
- `mode` 支持 `keyword` 和 `semantic`，默认关键词检索。语义检索需要可用的 Embedding 服务。
- 当前创作页提供全部素材或单个素材选择，素材列表按页加载。

创作表单已经明确了创作意图和结构化槽位。API 将它们构造成 `create_content`，通过现有 `execute_workflow()` 执行固定创作路径。自由文本分类器继续供其他调用方使用。

## 执行与响应

API 从认证上下文绑定用户身份和素材范围，在 AnyIO 工作线程执行同步 Workflow。Research 回到原事件循环访问数据库，来源列表按原顺序交给 Writer 和 Verification，保留片段 ID、原文和位置。

```text
Research → Writer → Verification → 可编辑正文、证据与核查条目
```

响应包含 `status`、`current_step`、`draft`、`sources`、`verification` 和 `error_message`。

- 正常执行返回 `status=completed`。
- 检索无结果时继续生成无引用草稿，核查返回 `not_verified`。
- 工具异常返回 `status=failed`，并指明失败步骤。若正文已经生成，响应保留草稿和来源，并标记未完成核查。
- 已执行的流程业务失败仍返回 HTTP 200，调用方应检查 `status`。未登录、CSRF 无效和输入校验错误沿用现有 HTTP 错误响应。
- 响应设置 `Cache-Control: no-store`。

页面将生成草稿以纯文本直接写入 Tiptap，并提供复制和 TXT 下载。核查结果对应生成时的草稿快照，编辑后的正文需要重新核查。鉴权状态变化或页面卸载会取消请求，并清除页面私有结果。

## 测试与演示

后端 `tests/test_creation_workflow.py` 覆盖真实 Workflow、Research/Writer/Verification 的组合、步骤顺序、空证据、各步骤异常、输入校验、认证、CSRF 和素材隔离。PostgreSQL 集成测试使用隔离 schema，模型响应使用测试替身。

前端 `src/views/Workflow.spec.ts` 验证范围和检索模式传参、证据及核查展示、直接编辑与复制下载、失败恢复、重复提交和鉴权过期。原 Writer 页面测试已随调用入口更新。

在项目目录使用独立测试实例配置 `CREATORMIND_TEST_DATABASE_URL`、`CREATORMIND_TEST_REDIS_URL` 及 `CREATORMIND_TEST_S3_*`，然后执行 `scripts/check.ps1`。

实际演示前，在本地后端配置好 `CREATORMIND_LLM_*`。需要语义索引时配置 `CREATORMIND_EMBEDDING_*`，数据库向量维度维持 768，并启动基础设施、API、Worker 和前端。

1. 登录并上传测试资料，等待索引就绪。
2. 进入文章创作，输入相关主题并选择参考素材。
3. 选择素材与检索模式，点击“生成文章”。
4. 检查草稿、引用证据、核查状态和原文位置，再编辑、复制或下载文章。
5. 选择“不使用素材，直接写作”再次运行，确认显示“当前资料无法核实”。

Verification 采用 A 模块的基础文本匹配规则，最多检查 10 条表述，结果需要人工复核。真实模型生成的完整演示需要本地模型配置可用。

## 本次验证记录

- 后端全量 196 项测试通过，包含 PostgreSQL、Redis、MinIO 集成测试。
- 前端全量 90 项测试通过，TypeScript 检查与生产构建通过。
- 后端 Ruff 检查通过。
- 运行中 API 的就绪检查返回 200，OpenAPI 已包含新流程入口，匿名调用被以 401 拒绝。
- 自动化测试中的模型输出使用测试替身。真实 API 联调另行使用 `deepseek-flash` 和本地 Ollama 的 `qwen3-embedding:0.6b`，向量为 768 维。
- 本地 Embedding 模型安装在 `D:\OllamaModels`，`backend/.env` 中的 Embedding 地址配置为 `http://127.0.0.1:11434/v1`。
- 无来源真实创作完成，生成 219 字，核查为 `not_verified`。
- 使用虚构的“青禾图书馆”演示 TXT 完成真实上传、Celery 索引、语义检索及 Workflow API 联调。素材索引为 `ready`，检索命中 1 条，生成 125 字并带 `[1]` 引用，流程为 `completed`，核查为 `not_verified`。核查状态按实际证据匹配结果展示。
- Edge 浏览器自动化验收已完成，覆盖真实生成、证据展示、直接编辑、无素材、模拟错误和窄屏布局。步骤和已知图标 404 见 [C 模块浏览器验收记录](C模块浏览器验收.md)。

## 素材预览与文章工具

素材库点击文件名打开全文弹窗。`SourcePreview.vue` 通过现有 `GET /api/v1/sources/{id}/download` 读取文件，支持 UTF-8 TXT、原始 Markdown、PDF 和 PNG/JPEG/WebP。弹窗提供原文件下载。PDF 的内嵌阅读依赖浏览器支持。Markdown 按文本显示，关闭弹窗、切换账号或退出会清理内容和临时文件 URL。

前端通用请求客户端增加 `responseType=blob`，沿用 Cookie、认证失效和过期响应保护。文件读取失败可重试，非 UTF-8 文字可下载原文件阅读。

文章正文下方的 `ArticleAssistant.vue` 调用 `POST /api/v1/article/assist`。接口需要登录及 CSRF，正文上限 30000 字符，复用 B 模块的统一模型服务。请求和对应结果如下。

| action | 请求字段 | 结果字段 |
|---|---|---|
| `publish` | `text` 为当前正文 | `titles`、`summary`、`social_post` |
| `revise` | `text`、`selection`，以及 `mode=polish\|shorten\|expand` | `revised` |
| `study` | `text` 为当前正文 | `cards` 中的 `title`/`content`，`questions` 中的问题、四个选项、`answer_index` 和解析 |

结果经 Pydantic 校验并带有对应 `action`。格式错误或模型调用失败返回 502。生成的标题可直接使用，摘要和发布文案可复制；改写先展示原文与建议，确认后仅替换当时选中的范围；自测题选择后展示答案与解析。

正文修改会清除旧的文章工具结果。模型请求期间正文发生变化时，返回结果会被丢弃。改写内容和其他衍生结果均需人工复核。

## 对话 Workflow

`POST /api/v1/conversations/{conversation_id}/chat` 接受 `request_id`、`content`、`mode`、`use_sources`、`source_ids` 和 `search_mode`。模式支持自动识别、普通交流、资料检索、生成文章和事实核查。助手消息中的 `workflow_result` 保存意图、草稿、证据与核查结果。相同 `request_id` 重发可取回已完成响应，失败请求可用原 ID 重试。资料范围绑定当前用户。草稿可从对话导入 Tiptap，最近一份当前会话草稿可继续修改。

## 作品保存

文章创作页使用 `POST /api/v1/works` 新建作品、`PUT /api/v1/works/{id}` 保存修改，作品列表页支持重新编辑和删除。作品记录以用户 ID 隔离。
