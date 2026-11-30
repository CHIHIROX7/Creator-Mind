import logging
from pathlib import PurePosixPath
from typing import Annotated
from urllib.parse import quote
from uuid import UUID, uuid4

from botocore.exceptions import BotoCoreError, ClientError
from fastapi import APIRouter, File, Form, HTTPException, Query, UploadFile, status
from fastapi.responses import Response
from pydantic import HttpUrl
from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from starlette.concurrency import run_in_threadpool

from app.api.deps import CsrfProtected, CurrentIdentity, DbSession
from app.core.config import settings
from app.models.source import Source
from app.retrieval.embedding import EmbeddingError
from app.schemas.source import SourceCount, SourceOut, SourceSearch, SourceSearchResults
from app.services.source_index import search_sources
from app.services.source_storage import (
    discard_source_object,
    get_owned_source,
    put_source_object,
    read_source_file,
)

logger = logging.getLogger(__name__)
MAX_SOURCE_BYTES = 20 * 1024 * 1024
CONTENT_TYPES = {
    ".pdf": "application/pdf",
    ".md": "text/markdown",
    ".txt": "text/plain",
}


router = APIRouter(prefix="/sources", tags=["sources"])


@router.post(
    "", response_model=SourceOut, status_code=status.HTTP_201_CREATED, dependencies=[CsrfProtected]
)
async def upload_source(
    db: DbSession,
    identity: CurrentIdentity,
    file: Annotated[UploadFile, File()],
    source_url: Annotated[HttpUrl | None, Form()] = None,
) -> Source:
    original_name = (file.filename or "").replace("\\", "/")
    filename = PurePosixPath(original_name).name.strip()
    if not filename or len(filename) > 255 or any(ord(char) < 32 for char in filename):
        raise HTTPException(status_code=422, detail="文件名无效")

    suffix = PurePosixPath(filename).suffix.lower()
    content_type = CONTENT_TYPES.get(suffix)
    if content_type is None:
        raise HTTPException(status_code=415, detail="支持 PDF、Markdown 和 TXT 文件")
    if not file.size:
        raise HTTPException(status_code=422, detail="文件不能为空")
    if file.size > MAX_SOURCE_BYTES:
        raise HTTPException(status_code=413, detail="文件大小不能超过 20 MiB")
    if suffix == ".pdf":
        if await file.read(5) != b"%PDF-":
            raise HTTPException(status_code=415, detail="文件不是有效的 PDF")
        await file.seek(0)

    asset_id = uuid4()
    source = Source(
        id=asset_id,
        user_id=identity.user.id,
        filename=filename,
        content_type=content_type,
        size_bytes=file.size,
        source_url=str(source_url) if source_url is not None else None,
        object_key=f"sources/{asset_id}{suffix}",
        index_status="pending",
    )
    object_key = source.object_key
    db.add(source)
    try:
        await db.flush()
    except SQLAlchemyError:
        logger.exception("Could not stage source metadata %s", asset_id)
        raise HTTPException(status_code=503, detail="素材数据库暂不可用") from None

    try:
        await run_in_threadpool(put_source_object, source, file.file)
    except (BotoCoreError, ClientError):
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
        .where(Source.user_id == identity.user.id)
        .order_by(Source.created_at.desc(), Source.id.desc())
        .offset(offset)
        .limit(limit)
    )
    return list(result.all())


@router.get("/count", response_model=SourceCount)
async def count_sources(db: DbSession, identity: CurrentIdentity) -> SourceCount:
    total = await db.scalar(
        select(func.count()).select_from(Source).where(Source.user_id == identity.user.id)
    )
    return SourceCount(total=total or 0)


@router.post("/search", response_model=SourceSearchResults, dependencies=[CsrfProtected])
async def search_materials(
    payload: SourceSearch, db: DbSession, identity: CurrentIdentity
) -> SourceSearchResults:
    if not settings.embedding_model:
        raise HTTPException(status_code=503, detail="尚未配置素材 Embedding 模型")
    try:
        return await search_sources(db, identity.user.id, payload)
    except EmbeddingError:
        raise HTTPException(status_code=503, detail="Embedding 服务暂时不可用") from None


@router.get("/{asset_id}", response_model=SourceOut)
async def get_source(asset_id: UUID, db: DbSession, identity: CurrentIdentity) -> Source:
    source = await get_owned_source(db, asset_id, user_id=identity.user.id)
    if source is None:
        raise HTTPException(status_code=404, detail="素材不存在")
    return source


@router.get("/{asset_id}/file", response_class=Response)
async def download_source(asset_id: UUID, db: DbSession, identity: CurrentIdentity) -> Response:
    try:
        material = await read_source_file(db, asset_id, user_id=identity.user.id)
    except (BotoCoreError, ClientError):
        logger.exception("Could not read source object %s", asset_id)
        raise HTTPException(status_code=503, detail="原文件暂时无法下载") from None
    if material is None:
        raise HTTPException(status_code=404, detail="素材不存在")

    source, content = material
    encoded_filename = quote(source.filename, safe="")
    return Response(
        content,
        media_type="application/octet-stream",
        headers={
            "Content-Disposition": f"attachment; filename*=UTF-8''{encoded_filename}",
            "X-Content-Type-Options": "nosniff",
        },
    )


@router.post("/{asset_id}/index", response_model=SourceOut, dependencies=[CsrfProtected])
async def queue_source_index(asset_id: UUID, db: DbSession, identity: CurrentIdentity) -> Source:
    source = await db.scalar(
        update(Source)
        .where(
            Source.id == asset_id,
            Source.user_id == identity.user.id,
            Source.index_status != "pending",
        )
        .values(
            index_status="pending", index_error=None, index_attempts=0, next_index_at=func.now()
        )
        .returning(Source)
    )
    if source is None:
        return await get_source(asset_id, db, identity)
    await db.commit()
    return source
