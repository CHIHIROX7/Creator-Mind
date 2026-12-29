# 账号管理与异步创作

## 升级前核对

升级前备份数据库。迁移 20261231_0011 假设原系统唯一账号由本机初始化，只有一个旧账号时将其设为 admin。请先确认该账号属于维护人员。存在多个旧账号时全保留为 user，无管理员时在 backend 运行以下命令创建独立管理员。不要将密码写进命令。

```powershell
python -m alembic upgrade head
python -m app.cli.auth init-user --username creator_admin
```

已有管理员时跳过初始化。回退迁移会删除角色与任务表，包括尚未导入的结果。API 和 Worker 均需重启，均读取 backend/.env 中相同的数据库、Redis 和模型配置。Compose 使用 full profile。CREATORMIND_CREATION_CONCURRENCY 默认 2，控制共享 Worker 的并发数。CREATORMIND_CREATION_TIMEOUT 默认 600 秒，控制创作任务时间限制。需要强制中止超时计算时使用 Linux prefork。Windows threads 模式下超时后线程可能仍在执行，查询时按最后进展时间加超时和 60 秒宽限标记失败，旧执行结果不能覆盖重试。

## 与现有模块对接

路径前缀为 /api/v1。复用 Cookie 会话、CSRF、账号密码校验、登录限速、Celery 和 CreationRequest。所有写请求沿用 X-CSRF-Token。用户归属取自认证会话。登录与 me 的 user 增加 role。普通用户访问管理接口返回 403，其他账号的任务统一返回 404。

| 路由 | 约定 |
| --- | --- |
| POST /auth/register | username、password。3–32 位用户名，密码最多 128 字符，须含英文字母、数字和特殊字符。重复返回 409，传入角色返回 422 |
| GET、POST /admin/users | 列表含角色、状态、创建时间。创建参数同注册 |
| PATCH /admin/users/{id} | 仅普通账号，提交 is_active 或 password。停用、重置会撤销会话 |
| POST /workflow/jobs | 传入原 /workflow/create 表单和 Idempotency-Key 请求头（UUID）。返回 202 和 id。相同用户和键复用任务，参数不同返回 409 |
| GET /workflow/jobs?offset=0 | 本人任务，按时间倒序返回摘要。含 id、topic、status、current_step、attempt、has_draft、error_message |
| GET /workflow/jobs/{id} | 额外返回已有 draft、sources、verification。核查失败时可能仍有草稿 |
| POST /workflow/jobs/{id}/cancel?attempt=1 | 仅本人可取消当前排队任务。重复取消返回 cancelled，已开始或版本不符返回 409。Worker 收到已取消的消息会跳过执行 |
| POST /workflow/jobs/{id}/retry?attempt=1 | 只允许当前失败版本重试，复用任务 ID 并递增 attempt。过期操作返回 409 |

创作页使用 queued → running → completed 或 failed，显示 research、writer、verification。只传递任务 ID 和尝试次数给队列。旧同步接口保留给其他调用方。后台任务不自动创建作品。任务面板展开时轮询当前页，用户主动导入正文后保存。任务不会覆盖编辑中的作品。

## 搜索与分页

任务列表支持组合查询。例如 `GET /api/v1/workflow/jobs?q=图书馆&status=active&offset=0&limit=21`。服务端先限定当前账号，再按主题和状态筛选。q 最长 100 个字符，百分号和下划线按原字符匹配。status 可取 all、active（排队和处理中）、completed、failed、cancelled。limit 默认为 20，范围 1–21。页面每次多取一条判断是否有下一页，切换条件回到首页。读取详情或导入时才返回正文和证据。

## 独立演示

1. 准备管理员，在两个独立浏览器会话从 /register 分别注册并登录甲、乙。重复用户名应提示冲突。普通用户直接打开 /accounts 会返回工作台。
2. 管理员打开 /accounts，创建普通账号，停用甲。甲下一次请求应要求登录。重新启用后旧 Cookie 仍无效。重置密码后用新密码登录。
3. 甲、乙在 /creation 各提交不同主题，离开再返回，展开“我的创作任务”。检查列表和正文归属，导入后手动保存。乙不能通过甲的任务 ID 获取结果。
4. 在独立测试环境停止 Worker 后提交，确认排队。启动 Worker 后观察步骤。使用无效测试模型配置触发失败，恢复配置并重启 Worker 后点击重试。相同任务 ID 的次数递增，作品库不产生重复记录。
5. 在 backend 配置独立 CREATORMIND_TEST_DATABASE_URL 后运行 python -m pytest tests/test_auth_resources.py -k "lifecycle or queue_failure"。在 frontend 运行 npm test 与 npm run build。

## 管理员记录与账号分页

管理员账号页提供按用户名、账号状态和角色筛选的服务端分页，每页 10 条。管理员可查看登录记录（登录成功及凭据错误）和管理员操作日志（创建、启用、停用普通账号及重置密码成功），日志从迁移后开始记录，不回填历史。记录保存账号名、操作、结果和时间，不包含密码、会话令牌或 IP 地址。无效请求、权限拒绝、限流与其他失败不计入管理员操作日志。旧 `/admin/users` 接口仍保留；分页与日志接口分别为 `/admin/users-page` 和 `/admin/audit-events`，仅管理员可访问。日志目前没有自动清理策略。

升级前备份数据库，执行 `python -m alembic upgrade head` 以应用 `20270101_0012`，然后重启 API。
