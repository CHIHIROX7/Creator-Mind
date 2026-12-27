# A 组检索与核查接入说明

## 在异步服务中直接调用

```python
from app.agents.research import research, verify_draft
from app.schemas.source import SearchRequest

# db 为 AsyncSession，user_id 由认证层提供，selected_ids 是 UUID 列表或 None
result = await research(db, user_id, SearchRequest(
    query="青禾图书馆", source_ids=selected_ids, mode="keyword",
))
# 将 result.sources 交给 Writer。用以下示例正文可独立验证核查模块。
draft = "青禾图书馆于2024年开放。青禾图书馆于2025年开放。全市共有六所小学。"
verification = verify_draft(draft, result.sources).model_dump(mode="json")
```

准备一份已完成索引的 fact 素材《场馆年报》，原文为“青禾图书馆于2024年开放。”。仅选择该素材，示例的三条结果依次是 verified、partial、not_verified。前两条关联 E1，第三条没有证据。无命中时返回 no_results 和空 sources。默认语义检索需要配置现有 Embedding 服务，keyword 模式按标题或内容匹配完整查询字符串。

每条来源保留 evidence_id、source_id、chunk_id、source_version、title、excerpt、page_number、section、start_offset、end_offset 和 origin。PR #8 的 Writer 仅使用前 5 条资料，每条截取前 2500 字符。正文中的 [1] 指向传入列表第 1 条，核查也支持 [E1] 形式的证据 ID。带引用的句子仅核对所引片段，请保留原始顺序。编号只在本次检索内有效，请保存完整来源快照，勿混用不同批次或直接信任客户端回传的来源。

## C 组接入同步工作流

```python
from functools import partial
from anyio import to_thread
from app.agents.research import research_tools
from app.agents.workflow import execute_workflow

tools = {**research_tools(db, user_id, source_ids=selected_ids), "write_draft": writer}
state = await to_thread.run_sync(partial(
    execute_workflow, user_input, tools=tools, execution_context={"user_id": str(user_id)}
))
```

PR #8 合入后可用 `from app.agents.writer import write_draft as writer`。请把 Research 的完整 sources 原样传给 Writer 和核查工具。B 的 /writer/draft 接口只返回展示用的精简来源，缺少版本、位置等字段，无法直接用于核查。会话需保持打开，使用 AnyIO 工作线程让检索回到原事件循环。可信范围 None 表示本人全部事实素材，空列表表示不选任何素材。意图识别返回的非空 ID 只能进一步缩小范围。查询按 RAG 上限截取前 1000 字符。

创作成功后，将 state["result"] 作为 result 传入页面。组件从 @/components/ResearchResults.vue 默认导入。

```vue
<ResearchResults :sources="result.sources" :verification="result.verification" />
```

## 核查边界与复现

按标点、换行分句，忽略标题行、问句和重复句，优先核查含数字或事实关键词的表述，最多 10 条。文档片段中出现相同句子才标记支持。相邻字符对重合度较高或只有图片解析证据时提示复核。缺资料无法判断真伪。总体状态仅概括选中条目。此方法无法可靠判断转述、上下文否定、来源之间的矛盾及来源本身的真实性。

- backend 目录运行 `python -m pytest tests/test_research.py`，覆盖模拟 Writer 的创作流程及核查状态。
- 配置独立测试库 CREATORMIND_TEST_DATABASE_URL 后在 backend 运行 `python -m pytest tests/test_auth_resources.py -k research`，使用 PostgreSQL 和 pgvector 验证真实检索与用户隔离。
- frontend 目录运行 `npm test -- ResearchResults`，验证来源跳转、图片标记和空结果。

## 素材库独立演示

登录后进入「作品与素材库」，展开「检索资料与核查正文」。选择已完成索引的事实素材，输入“青禾图书馆”并检索。确认 E1 的原文与上述样例一致后，粘贴示例正文并点击「核查正文」。点击「查看证据」可回到片段。更改正文会清除核查结果，更改检索条件会清除上次的证据和结论。

## 从 Writer 页面复用核查接口

向 POST `/api/v1/sources/verify` 发送已登录且带 CSRF 令牌的请求。使用 PR #8 返回的精简来源时，按原始 number 顺序传入 chunk_id 即可，不需要传回正文以外的素材内容。

```ts
const body = { text: result.draft, chunk_ids: result.sources.map(s => s.chunk_id) }
const verification = await request('/sources/verify',
  { method: 'POST', body: JSON.stringify(body) }, { private: true })
```

正文上限 30000 字符。提供 1 到 20 个不同片段 ID，依次对应 E1 到 E20。无来源时直接显示无法核实。接口只读取当前用户已就绪的事实素材，按原顺序核查。失效、越权或版本不一致时统一返回 409，保留草稿并提示重新检索。请勿跳过缺失项后自动重新编号。
