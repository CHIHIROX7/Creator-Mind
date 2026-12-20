"""Durable indexing and owner-scoped vector search for stored materials."""

import asyncio
import logging
from datetime import UTC, datetime, timedelta
from uuid import UUID

from botocore.exceptions import BotoCoreError, ClientError
from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.source import Source, SourceChunk
from app.retrieval.embedding import EmbeddingClient, EmbeddingError
from app.retrieval.parser import TextChunk, parse_source, split_pages
from app.schemas.source import SourceEvidence, SourceSearch, SourceSearchResults
from app.services.source_storage import read_source_file

logger = logging.getLogger(__name__)
MAX_TEXT_CHARS = 500_000
MAX_CHUNKS = 600
CHUNK_MAX_CHARS = 320
CHUNK_OVERLAP = 48
MAX_ATTEMPTS = 3
MIN_SIMILARITY = 0.35


def _extract_chunks(data: bytes, filename: str) -> list[TextChunk]:
    pages = parse_source(data, filename)
    if any("\x00" in page.text for page in pages):
        raise ValueError("提取文字包含无效字符")
    if sum(len(page.text) for page in pages) > MAX_TEXT_CHARS:
        raise ValueError("提取文字超过 50 万字符")
    chunks = split_pages(pages, max_chars=CHUNK_MAX_CHARS, overlap=CHUNK_OVERLAP)
    if not chunks:
        raise ValueError("未生成可检索的文本片段")
    if len(chunks) > MAX_CHUNKS:
        raise ValueError("切片数量超过 600")
    return chunks


def _embedding_text(filename: str, chunk: TextChunk) -> str:
    fields = [
        filename[:64],
        (chunk.section or "")[:32],
        chunk.context_before[-32:],
        chunk.content,
        chunk.context_after[:32],
    ]
    return "\n".join(field for field in fields if field)


async def index_next_source(db: AsyncSession) -> bool:
    """Process one due item. A crashed worker releases its lock and leaves it pending."""
    if not settings.embedding_model:
        return False
    async with db.begin():
        source = await db.scalar(
            select(Source)
            .where(Source.index_status == "pending", Source.next_index_at <= func.now())
            .order_by(Source.next_index_at, Source.id)
            .limit(1)
            .with_for_update(skip_locked=True)
        )
        if source is None:
            return False

        source.index_attempts += 1
        try:
            async with asyncio.timeout(240):
                material = await read_source_file(db, source.id, user_id=source.user_id)
                if material is None or len(material[1]) != source.size_bytes:
                    raise ValueError("原文件缺失或长度与素材记录不一致")
                chunks = await asyncio.to_thread(_extract_chunks, material[1], source.filename)
                vectors = await EmbeddingClient().embed(
                    [_embedding_text(source.filename, chunk) for chunk in chunks]
                )
        except ValueError as exc:
            source.index_status = "failed"
            source.index_error = str(exc)[:200] or "原文件无法解析"
            return True
        except (BotoCoreError, ClientError, EmbeddingError, TimeoutError) as exc:
            logger.warning("Source index attempt failed for %s: %s", source.id, type(exc).__name__)
            if source.index_attempts >= MAX_ATTEMPTS:
                source.index_status = "failed"
                source.index_error = "存储或 Embedding 服务暂时不可用，请重试"
            else:
                source.next_index_at = datetime.now(UTC) + timedelta(
                    seconds=15 * source.index_attempts
                )
            return True

        await db.execute(delete(SourceChunk).where(SourceChunk.source_id == source.id))
        db.add_all(
            [
                SourceChunk(
                    source_id=source.id,
                    ordinal=ordinal,
                    content=chunk.content,
                    page_number=chunk.page_number,
                    section=chunk.section,
                    context_before=chunk.context_before,
                    context_after=chunk.context_after,
                    start_offset=chunk.start_offset,
                    end_offset=chunk.end_offset,
                    embedding_model=settings.embedding_model,
                    embedding=vector,
                )
                for ordinal, (chunk, vector) in enumerate(zip(chunks, vectors, strict=True))
            ]
        )
        source.index_status = "ready"
        source.index_error = None
        return True


async def search_sources(
    db: AsyncSession, user_id: UUID, request: SourceSearch
) -> SourceSearchResults:
    scope = (
        Source.user_id == user_id,
        Source.index_status == "ready",
        SourceChunk.embedding_model == settings.embedding_model,
    )
    owned_chunks = select(SourceChunk.id).join(Source).where(*scope).limit(1)
    if await db.scalar(owned_chunks) is None:
        return SourceSearchResults(evidence=[])

    vector = (await EmbeddingClient().embed([request.query]))[0]
    distance = SourceChunk.embedding.cosine_distance(vector)
    statement = (
        select(SourceChunk, Source.filename, Source.source_url, distance.label("distance"))
        .join(Source)
        .where(*scope, distance <= 1 - MIN_SIMILARITY)
        .order_by(distance, SourceChunk.id)
        .limit(request.limit)
    )
    rows = (await db.execute(statement)).all()
    return SourceSearchResults(
        evidence=[
            SourceEvidence(
                source_id=chunk.source_id,
                chunk_id=chunk.id,
                filename=filename,
                source_url=source_url,
                excerpt=chunk.content,
                page_number=chunk.page_number,
                section=chunk.section,
                start_offset=chunk.start_offset,
                end_offset=chunk.end_offset,
                score=round(max(-1, min(1, 1 - float(cosine_distance))), 4),
            )
            for chunk, filename, source_url, cosine_distance in rows
        ]
    )
