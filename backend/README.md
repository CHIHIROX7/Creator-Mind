# CreatorMind API

CreatorMind 的 FastAPI 后端。开发与启动方式见仓库根目录 `README.md`。

## 素材库与 RAG 联调

启动 PostgreSQL、Redis 和 MinIO，安装新的后端依赖并执行 `alembic upgrade head`。按根目录 README 初始化本机账号后登录。素材接口按当前用户查询和写入，上传、重试、重建索引和删除需要 CSRF 令牌。开发模式下第一次上传会在需要时创建配置的素材桶。

如果本地无法拉取项目的 MinIO 镜像，可以先用 `docker compose up -d postgres redis` 启动数据库和 Redis，再在 `backend/.env` 中配置可访问的 S3 兼容服务。连接配置为 `CREATORMIND_S3_ENDPOINT_URL`、`CREATORMIND_S3_ACCESS_KEY`、`CREATORMIND_S3_SECRET_KEY` 和 `CREATORMIND_S3_BUCKET`。

| 接口 | 用途 |
| --- | --- |
| `POST /api/v1/sources` | 用 `multipart/form-data` 上传 `file`，可选 `source_url`、`title` 和 `kind=fact\|style`；成功返回 201 并排队索引。 |
| `GET /api/v1/sources` | 按导入时间倒序分页，支持 `limit` 和 `offset`，隐藏已删除素材。 |
| `GET /api/v1/sources/count` | 返回未删除素材总数 `{"total": N}`，供首页统计使用。 |
| `GET /api/v1/sources/{source_id}` | 查询素材元数据、索引状态和失败原因。 |
| `PATCH /api/v1/sources/{source_id}` | 使用 CSRF 令牌更新本人的素材来源。提交 `{"source_url":"https://example.org/article"}`，传 `null` 清除链接。 |
| `GET /api/v1/sources/{source_id}/download` | 下载当前用户拥有的原文件。 |
| `POST /api/v1/sources/search` | 语义或关键词检索已就绪素材，返回可回查的证据。 |
| `POST /api/v1/sources/{source_id}/retry` | 重试索引失败的素材。 |
| `POST /api/v1/sources/{source_id}/reindex` | 为已就绪或索引失败的素材重建索引。 |
| `GET /api/v1/sources/{source_id}/citations/{chunk_id}` | 回查证据正文、页码或章节、字符偏移及删除状态。 |
| `DELETE /api/v1/sources/{source_id}` | 清理原文件和向量片段，保留不含正文的删除标记。 |

支持 PDF、Markdown、TXT、PNG、JPEG 和 WebP，单文件上限为 20 MiB。图片上传时先校验格式和像素数；索引任务会调用视觉模型提取可见文字和画面描述。运行索引任务需要同时启动 Celery Worker，并配置 `CREATORMIND_EMBEDDING_*`、`CREATORMIND_VISION_*` 与 Redis。未配置视觉模型时图片上传返回 503，不会写入数据库或对象存储。

上传成功返回 201 后，素材记录和原文件已经保存，`status` 通常为 `pending`，随后由 `sources.index` 任务更新为 `processing`、`ready` 或 `failed`。任务只接收服务端生成的素材 UUID，用户归属从数据库记录读取，不接受客户端传入的 `user_id`。

### MinIO 集成测试

显式配置 `CREATORMIND_TEST_DATABASE_URL`、`CREATORMIND_TEST_S3_ENDPOINT_URL`、`CREATORMIND_TEST_S3_ACCESS_KEY` 和 `CREATORMIND_TEST_S3_SECRET_KEY` 后，在 `backend` 目录运行：

```powershell
python -m pytest tests/test_auth_resources.py -k materials
```

测试会用独立的 PostgreSQL schema 和随机命名的 MinIO bucket，验证登录后上传、计数、原文件读回和账号隔离，并清理测试数据。请使用有创建和删除测试 bucket 权限的开发凭据。

### 从认证合入前的素材库草稿升级

旧素材库草稿与认证迁移曾使用相同的编号 `20261122_0003`。如果数据库在该编号且有 `sources` 表但没有 `users` 表，先备份数据库和对象存储，将旧素材表移到独立备份 schema，再用 `alembic stamp 20261120_0002` 恢复迁移起点并执行 `alembic upgrade head`。初始化账号后，按明确的归属复制要保留的旧素材记录，保留原 ID 和对象键，并填入对应的 `user_id`。已有对话时，认证迁移会要求先处理对话归属。已应用团队认证迁移的数据库直接运行 `alembic upgrade head`。

迁移 `20261226_0006` 会把已存在的素材标记为需要重试索引的 `failed` 状态，因为旧素材尚未生成向量片段；在素材库中重试或调用 `/reindex` 即可排队生成索引。RAG 图片与上下文迁移已合并进该线性迁移，不再使用独立的旧编号 `20261121_0002` / `20261122_0003`。
