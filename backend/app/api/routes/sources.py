import asyncio
import hashlib
import logging
from io import BytesIO
from pathlib import PurePosixPath
from typing import Annotated
from urllib.parse import quote
from uuid import UUID, uuid4

from botocore.exceptions import BotoCoreError, ClientError
from fastapi import APIRouter, File, Form, HTTPException, Query, Response, UploadFile, status
from pydantic import BaseModel, ConfigDict, Field, HttpUrl
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from starlette.concurrency import run_in_threadpool

from app.agents.research import VerificationResult, verify_draft
from app.api.deps import CsrfProtected, CurrentIdentity, DbSession
from app.core.config import settings
from app.models.source import Source, SourceChunk
from app.retrieval.image import prepare_image
from app.retrieval.parser import content_type_for
from app.retrieval.service import delete_source, resolve_citation, search_sources
from app.schemas.source import (
    CitationResponse,
    SearchRequest,
    SearchResponse,
    SourceCount,
    SourceKind,
    SourceOut,
)
from app.services.source_storage import (
    discard_source_object,
    get_owned_source,
    put_source_object,
    read_source_object,
)
from app.workers.tasks import index_source_task

logger = logging.getLogger(__name__)
MAX_SOURCE_BYTES = settings.source_max_bytes
router = APIRouter(prefix="/sources", tags=["sources"])


def enqueue_index(source: Source) -> None:
    try:
        index_source_task.delay(str(source.id))
    except Exception as exc:
        raise HTTPException(status_code=503, detail="索引队列暂不可用，请稍后重试") from exc


@router.post(
    "",
    response_model=SourceOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[CsrfProtected],
)
async def upload_source(
    db: DbSession,
    identity: CurrentIdentity,
    file: Annotated[UploadFile, File()],
    kind: Annotated[SourceKind, Form()] = "fact",
    title: Annotated[str | None, Form(max_length=255)] = None,
    source_url: Annotated[HttpUrl | None, Form()] = None,
) -> Source:
    original_name = (file.filename or "").replace("\\", "/")
    filename = PurePosixPath(original_name).name.strip()
    if not filename or len(filename) > 255 or any(ord(char) < 32 for char in filename):
        raise HTTPException(status_code=422, detail="文件名无效")

    try:
        content_type = content_type_for(filename)
    except ValueError as exc:
        raise HTTPException(
            status_code=415, detail="支持 PDF、Markdown、TXT、PNG、JPEG 和 WebP 文件"
        ) from exc

    data = await file.read(MAX_SOURCE_BYTES + 1)
    await file.close()
    if not data:
        raise HTTPException(status_code=422, detail="文件不能为空")
    if len(data) > MAX_SOURCE_BYTES:
        raise HTTPException(status_code=413, detail="文件大小不能超过 20 MiB")

    suffix = PurePosixPath(filename).suffix.lower()
    if suffix == ".pdf" and not data.startswith(b"%PDF-"):
        raise HTTPException(status_code=415, detail="文件不是有效的 PDF")
    if content_type.startswith("image/"):
        if not settings.vision_model:
            raise HTTPException(status_code=503, detail="图片索引需要配置视觉模型")
        try:
            await run_in_threadpool(prepare_image, data, content_type)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    clean_title = (title or filename).strip()
    if not clean_title or any(ord(char) < 32 for char in clean_title):
        raise HTTPException(status_code=422, detail="标题无效")

    asset_id = uuid4()
    source = Source(
        id=asset_id,
        user_id=identity.user.id,
        title=clean_title,
        filename=filename,
        content_type=content_type,
        kind=kind,
        status="pending",
        version=1,
        size_bytes=len(data),
        source_url=str(source_url) if source_url is not None else None,
        object_key=f"sources/{asset_id}{suffix}",
        sha256=hashlib.sha256(data).hexdigest(),
    )
    object_key = source.object_key
    db.add(source)
    try:
        await db.flush()
    except SQLAlchemyError:
        logger.exception("Could not stage source metadata %s", asset_id)
        raise HTTPException(status_code=503, detail="素材数据库暂不可用") from None

    try:
        await run_in_threadpool(put_source_object, source, BytesIO(data))
    except (BotoCoreError, ClientError, OSError):
        logger.exception("Could not store source object %s", asset_id)
        await run_in_threadpool(discard_source_object, object_key)
        raise HTTPException(status_code=503, detail="文件存储暂不可用，素材上传失败") from None

    try:
        await db.commit()
    except IntegrityError:
        await run_in_threadpool(discard_source_object, object_key)
        logger.exception("Source metadata was rejected for %s", asset_id)
        raise HTTPException(status_code=503, detail="素材记录保存失败") from None
    except SQLAlchemyError:
        # A lost commit acknowledgment may still mean the row was committed.
        logger.exception("Could not confirm metadata commit for source %s", asset_id)
        raise HTTPException(
            status_code=503, detail="素材记录保存结果未确认，请先刷新列表"
        ) from None

    try:
        enqueue_index(source)
    except HTTPException:
        source.status = "failed"
        source.error = "索引队列暂不可用"
        await db.commit()
        raise
    return source


@router.get("", response_model=list[SourceOut])
async def list_sources(
    db: DbSession,
    identity: CurrentIdentity,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[Source]:
    result = await db.scalars(
        select(Source)
        .where(Source.user_id == identity.user.id, Source.status != "deleted")
        .order_by(Source.created_at.desc(), Source.id.desc())
        .offset(offset)
        .limit(limit)
    )
    return list(result.all())


@router.get("/count", response_model=SourceCount)
async def count_sources(db: DbSession, identity: CurrentIdentity) -> SourceCount:
    total = await db.scalar(
        select(func.count())
        .select_from(Source)
        .where(Source.user_id == identity.user.id, Source.status != "deleted")
    )
    return SourceCount(total=total or 0)


class VerifySourcesRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    text: str = Field(min_length=1, max_length=30000)
    chunk_ids: list[UUID] = Field(min_length=1, max_length=20)
    source_ids: list[UUID] | None = Field(default=None, min_length=1, max_length=20)


@router.post("/verify", dependencies=[CsrfProtected])
async def verify_sources(
    body: VerifySourcesRequest, db: DbSession, identity: CurrentIdentity, response: Response
) -> VerificationResult:
    response.headers["Cache-Control"] = "no-store"
    if len(set(body.chunk_ids)) != len(body.chunk_ids):
        raise HTTPException(422, "引用片段不能重复")
    if body.source_ids is not None and len(body.source_ids) != len(body.chunk_ids):
        raise HTTPException(422, "素材编号与引用片段数量不一致")
    rows = await db.execute(
        select(SourceChunk.id, SourceChunk.content, SourceChunk.origin)
        .join(Source, Source.id == SourceChunk.source_id)
        .where(
            Source.user_id == identity.user.id,
            SourceChunk.user_id == identity.user.id,
            Source.kind == "fact",
            Source.status == "ready",
            SourceChunk.source_version == Source.version,
            SourceChunk.id.in_(body.chunk_ids),
        )
    )
    chunks = {row.id: row for row in rows}
    resolved = {}
    for index, key in enumerate(body.chunk_ids):
        if key in chunks:
            resolved[key] = (chunks[key].content, chunks[key].origin)
        elif body.source_ids is not None:
            citation = await resolve_citation(db, identity.user.id, body.source_ids[index], key)
            if citation is not None and citation.status == "valid" and citation.excerpt:
                resolved[key] = (citation.excerpt, citation.origin or "document")
    if len(resolved) != len(body.chunk_ids):
        raise HTTPException(409, "部分证据已不可用，请重新检索后核对引用编号")
    # Preserve Writer numbering even when PostgreSQL returns rows in another order.
    sources = [
        dict(
            evidence_id=f"E{i}",
            source_kind="fact",
            excerpt=resolved[key][0],
            origin=resolved[key][1],
        )
        for i, key in enumerate(body.chunk_ids, 1)
    ]
    return await run_in_threadpool(verify_draft, body.text, sources)


@router.post("/search", response_model=SearchResponse)
async def search(
    request: SearchRequest, db: DbSession, identity: CurrentIdentity
) -> SearchResponse:
    try:
        return await search_sources(db, identity.user.id, request)
    except Exception as exc:
        logger.exception("Source search failed")
        raise HTTPException(status_code=503, detail="检索服务暂不可用") from exc


@router.get("/{source_id}", response_model=SourceOut)
async def get_source(source_id: UUID, db: DbSession, identity: CurrentIdentity) -> Source:
    source = await get_owned_source(db, source_id, user_id=identity.user.id)
    if source is None:
        raise HTTPException(status_code=404, detail="素材不存在")
    return source


@router.get("/{source_id}/download")
async def download_source(source_id: UUID, db: DbSession, identity: CurrentIdentity) -> Response:
    source = await get_owned_source(db, source_id, user_id=identity.user.id)
    if source is None or source.status in ("deleting", "deleted"):
        raise HTTPException(status_code=404, detail="素材不存在")
    try:
        data = await asyncio.to_thread(read_source_object, source.object_key)
    except Exception as exc:
        logger.exception("Could not read source object %s", source.id)
        raise HTTPException(status_code=503, detail="文件存储暂不可用") from exc
    return Response(
        content=data,
        media_type=source.content_type,
        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(source.filename)}"},
    )


@router.get("/{source_id}/citations/{chunk_id}", response_model=CitationResponse)
async def get_citation(
    source_id: UUID, chunk_id: UUID, db: DbSession, identity: CurrentIdentity
) -> CitationResponse:
    citation = await resolve_citation(db, identity.user.id, source_id, chunk_id)
    if citation is None:
        raise HTTPException(status_code=404, detail="素材不存在")
    return citation


@router.post(
    "/{source_id}/retry",
    response_model=SourceOut,
    status_code=status.HTTP_202_ACCEPTED,
    dependencies=[CsrfProtected],
)
async def retry_source(source_id: UUID, db: DbSession, identity: CurrentIdentity) -> Source:
    source = await db.scalar(
        select(Source)
        .where(Source.id == source_id, Source.user_id == identity.user.id)
        .with_for_update()
    )
    if source is None:
        raise HTTPException(status_code=404, detail="素材不存在")
    if source.status != "failed":
        raise HTTPException(status_code=409, detail="只有索引失败的素材可以重试")
    return await queue_existing_source(db, source)


@router.post(
    "/{source_id}/reindex",
    response_model=SourceOut,
    status_code=status.HTTP_202_ACCEPTED,
    dependencies=[CsrfProtected],
)
async def reindex_source(source_id: UUID, db: DbSession, identity: CurrentIdentity) -> Source:
    source = await db.scalar(
        select(Source)
        .where(Source.id == source_id, Source.user_id == identity.user.id)
        .with_for_update()
    )
    if source is None:
        raise HTTPException(status_code=404, detail="素材不存在")
    if source.status not in ("ready", "failed"):
        raise HTTPException(status_code=409, detail="当前状态不能重建索引")
    return await queue_existing_source(db, source)


async def queue_existing_source(db: DbSession, source: Source) -> Source:
    source.status = "pending"
    source.error = None
    await db.commit()
    try:
        enqueue_index(source)
    except HTTPException:
        source.status = "failed"
        source.error = "索引队列暂不可用"
        await db.commit()
        raise
    await db.refresh(source)
    return source


@router.delete("/{source_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[CsrfProtected])
async def remove_source(source_id: UUID, db: DbSession, identity: CurrentIdentity) -> None:
    try:
        removed = await delete_source(db, identity.user.id, source_id)
    except Exception as exc:
        logger.exception("Could not delete source %s", source_id)
        raise HTTPException(status_code=503, detail="删除未完成，请重试") from exc
    if not removed:
        raise HTTPException(status_code=404, detail="素材不存在")
