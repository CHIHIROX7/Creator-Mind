# Writer 写作演示

按根目录 README 启动数据库、Redis 和本机账号。后端从 backend 目录启动。
在 backend/.env 保留原有认证设置，填写以下变量。最后一项只在本机填写，不要提交。

```dotenv
CREATORMIND_LLM_PROVIDER=openai-compatible
CREATORMIND_LLM_BASE_URL=https://api.deepseek.com
CREATORMIND_LLM_MODEL=deepseek-flash
CREATORMIND_LLM_API_KEY=
```

重启后端。意图识别也使用这组配置。[DeepSeek 接口说明](https://api-docs.deepseek.com/zh-cn/)

登录后打开「多 Agent 创作」，输入主题“光合作用”，选择体裁、读者和字数，点击「生成草稿」。
预览后点击「采用并替换正文」。可在编辑器里撤销。草稿和来源没有持久化，刷新前请自行保存。

勾选检索时，将标题作为完整关键词，在本账号已索引的事实素材中匹配标题或正文。
最多发送 5 段摘录给模型，每段最多 2500 字符。无匹配时按主题写作。
[1] 对应返回的 sources 中 number 为 1 的记录，使用 source_id 和 chunk_id 回查。
程序检查引用编号，内容真实性仍需人工核实。

## 后端

POST /api/v1/writer/draft 使用已有会话及 CSRF 令牌。示例请求如下。

```json
{"topic":"光合作用","format":"科普文章","audience":"中学生","length":500,"use_sources":true}
```

接口返回 draft 和 sources。页面直接调用 Writer，不运行意图识别或事实核查。
工作流调用者可将 app.agents.writer.write_draft 注册为 write_draft 执行器，
按原有工具契约只返回 draft，参考资料由工作流原样传递。

离线测试在 backend 运行 python -m pytest tests/test_writer.py，在 frontend 运行 npm test。
