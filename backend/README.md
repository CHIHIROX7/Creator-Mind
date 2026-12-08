# CreatorMind API

CreatorMind 的 FastAPI 后端。开发与启动方式见仓库根目录 `README.md`。

## 素材库与 RAG 联调

启动 PostgreSQL 和 MinIO，安装新的后端依赖并执行 `alembic upgrade head`。按根目录 README 初始化本机账号后登录。素材接口按当前用户查询和写入，上传需要 CSRF 令牌。开发模式下第一次上传会在需要时创建配置的素材桶。

如果本地无法拉取项目的 MinIO 镜像，可以先用 `docker compose up -d postgres redis` 启动数据库和 Redis，再在 `backend/.env` 中配置可访问的 S3 兼容服务。连接配置为 `CREATORMIND_S3_ENDPOINT_URL`、`CREATORMIND_S3_ACCESS_KEY`、`CREATORMIND_S3_SECRET_KEY` 和 `CREATORMIND_S3_BUCKET`。

| 接口 | 用途 |
| --- | --- |
| `POST /api/v1/sources` | 用 `multipart/form-data` 上传 `file`，可选 `source_url`，成功返回 201。 |
| `GET /api/v1/sources` | 按导入时间倒序分页，支持 `limit` 和 `offset`。 |
| `GET /api/v1/sources/count` | 返回素材总数 `{"total": N}`，供首页统计使用。 |
| `GET /api/v1/sources/{asset_id}` | 查询素材元数据。上传响应里的 `id` 就是 `asset_id`。 |
| `GET /api/v1/sources/{asset_id}/file` | 下载自己上传的原文件。通过登录会话校验归属，保留原文件名。 |
| `POST /api/v1/sources/{asset_id}/index` | 将自己的素材重新加入索引队列，重复请求待处理素材会保留原任务。 |
| `POST /api/v1/sources/search` | 接收 `{"query":"检索问题","limit":5}`（问题最多 400 字符），返回当前用户素材的匹配片段、来源、页码、偏移与相似度。 |

支持 PDF、Markdown 和 TXT，单文件上限为 20 MiB。可在 `/docs` 或前端「作品与素材库」验证上传。在素材列表和检索结果里都可以下载原文件。

### 自动索引与检索

上传成功时，数据库同时保存素材和待索引状态。安装新增的后端依赖并运行 `alembic upgrade head` 后，在 `backend/.env` 中设置 `CREATORMIND_EMBEDDING_MODEL` 和 `CREATORMIND_EMBEDDING_BASE_URL`，并按提供方要求设置 `CREATORMIND_EMBEDDING_API_KEY`。索引片段和搜索文本会发送到该地址的 `/embeddings` 接口，模型必须输出 768 维向量。模型留空时保留待处理记录，启用后再处理。如果使用 Docker 全容器模式，Embedding 地址要能从 Worker 容器访问。

使用 `docker compose --profile full up --build` 会启动 Worker 和 Beat。Windows 本地运行后端时，可以在两个后端终端分别运行以下命令。两者应使用同一份后端环境配置。

```powershell
python -m celery -A app.workers.celery_app:celery_app worker --pool=solo --loglevel=info
```

```powershell
New-Item -ItemType Directory -Force .data | Out-Null
python -m celery -A app.workers.celery_app:celery_app beat --schedule=.data/celerybeat-schedule --loglevel=info
```

后台每 5 秒尝试领取一个到期任务，通过行锁避免多个 Worker 重复处理。Worker 用素材归属读回原文件，复用 RAG #5 的文本解析与切片，并在一次数据库事务中写入 pgvector 和更新状态。临时存储或模型错误会退避重试，解析失败会显示原因，可在素材库中重新排队。索引支持 UTF-8 文本和文字型 PDF，每份素材最多处理 50 万文字和 600 个切片。更换 Embedding 模型后，可以用重排接口更新旧素材向量。

在「作品与素材库」输入问题可查看原文片段、页码、章节和来源链接。检索只返回当前用户用当前模型索引的素材。切片不超过 320 字符，生成向量时会附上简短的标题和上下文，便于使用输入窗口较短的模型。

可信后台代码可调用 `await read_source_file(db, asset_id, user_id=user_id)` 读取原文件，用户 ID 来自服务端认证会话或已保存的素材归属。

### MinIO 集成测试

显式配置 `CREATORMIND_TEST_DATABASE_URL`、`CREATORMIND_TEST_S3_ENDPOINT_URL`、`CREATORMIND_TEST_S3_ACCESS_KEY` 和 `CREATORMIND_TEST_S3_SECRET_KEY` 后，在 `backend` 目录运行：

```powershell
python -m pytest tests/test_auth_resources.py -k materials
```

测试会用独立的 PostgreSQL schema 和随机命名的 MinIO bucket，验证登录后上传、计数、原文件读回和账号隔离，并清理测试数据。请使用有创建和删除测试 bucket 权限的开发凭据。

### 从认证合入前的素材库草稿升级

旧素材库草稿与认证迁移曾使用相同的编号 `20261122_0003`。如果数据库在该编号且有 `sources` 表但没有 `users` 表，先备份数据库和对象存储，将旧素材表移到独立备份 schema，再用 `alembic stamp 20261120_0002` 恢复迁移起点并执行 `alembic upgrade head`。初始化账号后，按明确的归属复制要保留的旧素材记录，保留原 ID 和对象键，并填入对应的 `user_id`。已有对话时，认证迁移会要求先处理对话归属。已应用团队认证迁移的数据库直接运行 `alembic upgrade head`。
