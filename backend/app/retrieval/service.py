import asyncio
import hashlib
import re
from uuid import NAMESPACE_URL, UUID, uuid4, uuid5

from sqlalchemy import delete, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.source import Source, SourceChunk
from app.retrieval.embedding import EmbeddingClient
from app.retrieval.image import VisionClient, image_index_text
from app.retrieval.parser import TextChunk, TextPage, parse_source, split_pages
from app.schemas.source import CitationResponse, EvidenceItem, SearchRequest, SearchResponse
from app.services.source_storage import delete_source_object, read_source_object
from app.services.shared_materials import rank_shared_materials, shared_materials
from app.services.shared_resource_fetch import fetch_shared_resource


async def index_source(source_id: UUID, db: AsyncSession) -> None:
    source = await db.scalar(select(Source).where(Source.id == source_id).with_for_update())
    if source is None or source.status != "pending":
        return
    source.status = "processing"
    source.error = None
    await db.commit()

    try:
        if not source.object_key:
            raise ValueError("原始文件不存在")
        data = await asyncio.to_thread(read_source_object, source.object_key)
        if len(data) > settings.source_max_bytes:
            raise ValueError("文件超过大小限制")
        digest = hashlib.sha256(data).hexdigest()
        if source.sha256 is not None and digest != source.sha256:
            raise ValueError("原始文件校验失败")
        image_source = source.content_type.startswith("image/")
        if image_source:
            analysis = await VisionClient().analyze(data, source.content_type)
            pages = [TextPage(image_index_text(analysis))]
        else:
            pages = parse_source(data, source.filename)
        if sum(len(page.text) for page in pages) > settings.source_max_chars:
            raise ValueError("提取文字超过处理上限")
        chunks = split_pages(pages)
        if not chunks:
            raise ValueError("未生成可检索的文本片段")
        if len(chunks) > settings.source_max_chunks:
            raise ValueError("切片数量超过处理上限")
        vectors = await EmbeddingClient().embed(
            [embedding_text(source.title, chunk) for chunk in chunks]
        )
        source = await db.scalar(
            select(Source)
            .where(Source.id == source_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        if source is None or source.status != "processing":
            await db.rollback()
            return
        source.sha256 = digest
        await db.execute(delete(SourceChunk).where(SourceChunk.source_id == source_id))
        for ordinal, (chunk, vector) in enumerate(zip(chunks, vectors, strict=True)):
            db.add(
                SourceChunk(
                    id=uuid4(),
                    source_id=source_id,
                    user_id=source.user_id,
                    ordinal=ordinal,
                    content=chunk.content,
                    page_number=chunk.page_number,
                    section=chunk.section,
                    context_before=chunk.context_before,
                    context_after=chunk.context_after,
                    origin="image_analysis" if image_source else "document",
                    extraction_model=settings.vision_model if image_source else None,
                    start_offset=chunk.start_offset,
                    end_offset=chunk.end_offset,
                    source_version=source.version,
                    embedding_model=settings.embedding_model,
                    embedding=vector,
                )
            )
        source.status = "ready"
        await db.commit()
    except Exception as exc:
        await db.rollback()
        source = await db.scalar(
            select(Source).where(Source.id == source_id).execution_options(populate_existing=True)
        )
        if source is not None and source.status == "processing":
            source.status = "failed"
            source.error = str(exc)[:500] if isinstance(exc, ValueError) else type(exc).__name__
            await db.commit()
        raise


def embedding_text(title: str, chunk: TextChunk) -> str:
    """Give the index local context while keeping the cited excerpt unchanged."""
    parts = [f"资料标题：{title}"]
    if chunk.section:
        parts.append(f"章节：{chunk.section}")
    if chunk.page_number:
        parts.append(f"页码：{chunk.page_number}")
    if chunk.context_before:
        parts.append(f"前文：{chunk.context_before[-120:]}")
    parts.append(f"正文：{chunk.content}")
    if chunk.context_after:
        parts.append(f"后文：{chunk.context_after[:120]}")
    return "\n".join(parts)


async def search_sources(
    db: AsyncSession,
    user_id: UUID,
    request: SearchRequest,
    embedding_client: EmbeddingClient | None = None,
) -> SearchResponse:
    source_filters = [
        Source.user_id == user_id,
        Source.kind == request.kind,
        Source.status == "ready",
    ]
    if request.source_ids is not None:
        if not request.source_ids and not request.include_shared:
            return SearchResponse(evidence=[], gap="指定的资料范围为空")
        if request.source_ids:
            source_filters.append(Source.id.in_(request.source_ids))
        else:
            source_filters.append(Source.id.in_([]))
    available = None if request.source_ids == [] else await db.scalar(select(Source.id).where(*source_filters).limit(1))
    rows = []
    if available is not None and request.mode == "keyword":
        escaped = request.query.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        pattern = f"%{escaped}%"
        statement = (
            select(SourceChunk, Source.title, Source.source_url)
            .join(Source, Source.id == SourceChunk.source_id)
            .where(
                *source_filters,
                SourceChunk.user_id == user_id,
                or_(
                    SourceChunk.content.ilike(pattern, escape="\\"),
                    Source.title.ilike(pattern, escape="\\"),
                ),
            )
            .order_by(Source.created_at.desc(), SourceChunk.ordinal)
            .limit(request.limit)
        )
        rows = [(chunk, title, source_url, 0.0) for chunk, title, source_url in (await db.execute(statement)).all()]
    elif available is not None:
        client = embedding_client or EmbeddingClient()
        query_text = request.query
        if request.context:
            query_text = f"任务背景：{request.context}\n当前检索问题：{request.query}"
        query_vector = (await client.embed([query_text]))[0]
        distance = SourceChunk.embedding.cosine_distance(query_vector)
        statement = (
            select(SourceChunk, Source.title, Source.source_url, distance.label("distance"))
            .join(Source, Source.id == SourceChunk.source_id)
            .where(
                *source_filters,
                SourceChunk.user_id == user_id,
                SourceChunk.embedding_model == settings.embedding_model,
            )
            .order_by(distance)
            .limit(max(20, request.limit * 4))
        )
        rows = (await db.execute(statement)).all()
    evidence: list[EvidenceItem] = []
    for chunk, title, source_url, cosine_distance in rows:
        similarity = max(-1.0, min(1.0, 1.0 - float(cosine_distance)))
        if request.mode == "semantic" and similarity < settings.retrieval_min_similarity:
            continue
        if any(_mostly_overlaps(item, chunk) for item in evidence):
            continue
        evidence.append(
            EvidenceItem(
                evidence_id=f"E{len(evidence) + 1}",
                source_id=chunk.source_id,
                chunk_id=chunk.id,
                source_version=chunk.source_version,
                source_kind=request.kind,
                title=title,
                source_url=source_url,
                excerpt=chunk.content,
                page_number=chunk.page_number,
                section=chunk.section,
                context_before=chunk.context_before,
                context_after=chunk.context_after,
                origin=chunk.origin,
                extraction_model=chunk.extraction_model,
                start_offset=chunk.start_offset,
                end_offset=chunk.end_offset,
                similarity=round(similarity, 4),
                method=request.mode,
            )
        )
        if len(evidence) >= request.limit:
            break
    shared_warning = None
    if request.kind == "fact" and request.include_shared:
        shared, shared_warning = await search_shared_evidence(
            request.query,
            request.shared_categories,
            max(1, min(3, request.limit)),
            request.mode,
            request.shared_material_ids,
        )
        known = {(item.source_id, item.chunk_id) for item in evidence}
        shared = [item for item in shared if (item.source_id, item.chunk_id) not in known]
        # Scores from vector distance and catalog keywords are not comparable.
        # Reserve one result from each matching source pool before filling the limit.
        if evidence and shared and request.limit >= 2:
            evidence = [evidence[0], shared[0], *evidence[1:], *shared[1:]][:request.limit]
        else:
            evidence = (evidence + shared)[:request.limit]
    for index, item in enumerate(evidence, 1):
        item.evidence_id = f"E{index}"
    return SearchResponse(
        evidence=evidence,
        gap=(
            shared_warning
            if not evidence and shared_warning
            else None
            if evidence
            else "没有找到足够相关的授权资料，请补充资料或调整检索问题"
        ),
    )


def _shared_source_id(material_id: str) -> UUID:
    return uuid5(NAMESPACE_URL, f"CreatorMind/shared-material/{material_id}")


def _shared_excerpt(item: dict, page_text: str) -> str:
    # Keep both the short catalog guide and real text from its linked resource.
    page_text = re.sub(r"\s+", " ", page_text).strip()
    marker = item["title"].casefold()
    position = page_text.casefold().find(marker)
    if position >= 0:
        start = max(0, position - 350)
        page_text = page_text[start : start + 1400]
    else:
        page_text = page_text[:1400]
    return f"来源网页文字（{item['source_url']}）：\n{page_text}"


async def search_shared_evidence(
    query: str,
    categories: list[str] | None,
    limit: int,
    mode: str,
    material_ids: list[str] | None = None,
) -> tuple[list[EvidenceItem], str | None]:
    ranked = rank_shared_materials(query, categories, 105)
    if material_ids is not None:
        ranked = [(score, item) for score, item in ranked if item["id"] in material_ids]
    selected = ranked[:limit]
    if not selected:
        return [], None

    result = []
    failures = 0
    for score, item in selected:
        page_text = None
        if item["source_verified"]:
            try:
                page_text, _ = await asyncio.to_thread(fetch_shared_resource, item["source_url"])
            except ValueError:
                failures += 1
        source_id = _shared_source_id(item["id"])
        excerpt = _shared_excerpt(item, page_text) if page_text else item["content"]
        chunk_id = uuid5(source_id, hashlib.sha256(excerpt.encode("utf-8")).hexdigest())
        result.append(
            EvidenceItem(
                evidence_id=f"S{len(result) + 1}",
                source_id=source_id,
                chunk_id=chunk_id,
                source_version=1,
                source_kind="fact",
                title=f"{item['title']} · {'来源专题页' if page_text else '本站知识卡'}",
                source_url=item["source_url"],
                excerpt=excerpt,
                page_number=None,
                section="原网页文字" if page_text else "本站知识卡（来源网页本次未读取成功）",
                context_before="",
                context_after="",
                origin="document",
                extraction_model=None,
                start_offset=0,
                end_offset=len(excerpt),
                similarity=round(score, 4),
                method=mode,
            )
        )
    warning = "部分专题页暂时无法读取，已使用本站知识卡文字。" if failures else None
    return result, warning


def _mostly_overlaps(item: EvidenceItem, chunk: SourceChunk) -> bool:
    if item.source_id != chunk.source_id or item.page_number != chunk.page_number:
        return False
    overlap = max(
        0, min(item.end_offset, chunk.end_offset) - max(item.start_offset, chunk.start_offset)
    )
    shorter = min(item.end_offset - item.start_offset, chunk.end_offset - chunk.start_offset)
    return overlap > 0 and overlap * 2 >= shorter


async def resolve_citation(
    db: AsyncSession, user_id: UUID, source_id: UUID, chunk_id: UUID
) -> CitationResponse | None:
    source = await db.scalar(
        select(Source).where(Source.id == source_id, Source.user_id == user_id)
    )
    if source is None:
        shared_item = next(
            (item for item in shared_materials() if _shared_source_id(item["id"]) == source_id),
            None,
        )
        if shared_item is None:
            return None
        page_text = None
        if shared_item["source_verified"]:
            try:
                page_text, _ = await asyncio.to_thread(
                    fetch_shared_resource, shared_item["source_url"]
                )
            except ValueError:
                pass
        excerpt = _shared_excerpt(shared_item, page_text) if page_text else shared_item["content"]
        expected_chunk_id = uuid5(
            source_id, hashlib.sha256(excerpt.encode("utf-8")).hexdigest()
        )
        if expected_chunk_id != chunk_id:
            return CitationResponse(
                source_id=source_id,
                chunk_id=chunk_id,
                status="missing",
                title=shared_item["title"],
                source_url=shared_item["source_url"],
                source_version=1,
            )
        return CitationResponse(
            source_id=source_id,
            chunk_id=chunk_id,
            status="valid",
            title=shared_item["title"],
            source_url=shared_item["source_url"],
            source_version=1,
            excerpt=excerpt,
            section="原网页文字" if page_text else "本站知识卡",
            start_offset=0,
            end_offset=len(excerpt),
            origin="document",
        )
    if source.status == "deleted":
        return CitationResponse(
            source_id=source_id,
            chunk_id=chunk_id,
            status="deleted",
            title=source.title,
            source_url=source.source_url,
            source_version=source.version,
        )
    chunk = await db.scalar(
        select(SourceChunk).where(
            SourceChunk.id == chunk_id,
            SourceChunk.source_id == source_id,
            SourceChunk.user_id == user_id,
        )
    )
    if chunk is None or source.status != "ready":
        return CitationResponse(
            source_id=source_id,
            chunk_id=chunk_id,
            status="missing",
            title=source.title,
            source_url=source.source_url,
            source_version=source.version,
        )
    return CitationResponse(
        source_id=source_id,
        chunk_id=chunk_id,
        status="valid",
        title=source.title,
        source_url=source.source_url,
        source_version=chunk.source_version,
        excerpt=chunk.content,
        page_number=chunk.page_number,
        section=chunk.section,
        context_before=chunk.context_before,
        context_after=chunk.context_after,
        origin=chunk.origin,
        extraction_model=chunk.extraction_model,
        start_offset=chunk.start_offset,
        end_offset=chunk.end_offset,
    )


async def delete_source(db: AsyncSession, user_id: UUID, source_id: UUID) -> bool:
    source = await db.scalar(
        select(Source).where(Source.id == source_id, Source.user_id == user_id).with_for_update()
    )
    if source is None:
        return False
    if source.status == "deleted":
        return True
    source.status = "deleting"
    await db.commit()
    if source.object_key:
        await asyncio.to_thread(delete_source_object, source.object_key)
    await db.execute(delete(SourceChunk).where(SourceChunk.source_id == source_id))
    source.status = "deleted"
    source.error = None
    await db.commit()
    return True
