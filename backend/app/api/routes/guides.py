import logging
import re
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import select
from starlette.concurrency import run_in_threadpool

from app.agents.guide import plan_guide_questions, write_guide_answer
from app.agents.research import VerificationResult, research, verify_draft
from app.api.deps import CsrfProtected, CurrentIdentity, DbSession
from app.core.errors import ApiError
from app.models.source import Source
from app.models.work import Work
from app.schemas.source import EvidenceItem, SearchRequest
from app.schemas.web_search import WebCheck, WebEvidence
from app.services.llm import ModelError
from app.services.web_search import check_web_claims, search_web

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/guides", tags=["guides"])


class GuideRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    work_id: UUID
    source_ids: list[UUID] | None = Field(default=None, max_length=100)
    audience: str = Field(default="普通读者", min_length=1, max_length=100)
    card_count: int = Field(default=3, ge=3, le=5)
    retrieval_scope: Literal["library", "web", "mixed"] = "library"
    mode: Literal["keyword", "semantic"] = "keyword"
    shared_categories: list[str] | None = Field(default=None, max_length=13)
    shared_material_ids: list[str] | None = Field(default=None, max_length=105)
    include_shared: bool = True

    @field_validator("audience")
    @classmethod
    def audience_is_not_blank(cls, value: str) -> str:
        if not value:
            raise ValueError("目标读者不能为空")
        return value

    @field_validator("source_ids")
    @classmethod
    def source_ids_are_unique(cls, value: list[UUID] | None) -> list[UUID] | None:
        if value is not None and len(value) != len(set(value)):
            raise ValueError("参考素材不能重复")
        return value


class GuideCard(BaseModel):
    retrieved_count: int | None = Field(default=None, ge=0)
    web_evidence: list[WebEvidence] = Field(default_factory=list)
    web_checks: list[WebCheck] = Field(default_factory=list)
    web_warning: str | None = None
    research_scope: Literal["library", "article_only", "web", "mixed"] = "library"
    status: Literal["completed", "failed"]
    failed_step: Literal["research", "writer", "verification"] | None = None
    question: str
    paragraph_index: int
    paragraph_text: str
    short_answer: str | None = None
    explanation: str | None = None
    evidence: list[EvidenceItem] = Field(default_factory=list)
    verification: VerificationResult | None = None
    error_message: str | None = None


class GuideResponse(BaseModel):
    status: Literal["completed", "partial", "failed"]
    work_id: UUID
    work_title: str
    cards: list[GuideCard]


class GuideCardRetryRequest(BaseModel):
    search_query: str = Field(default="", max_length=1000)
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    work_id: UUID
    source_ids: list[UUID] | None = Field(default=None, max_length=100)
    audience: str = Field(default="普通读者", min_length=1, max_length=100)
    retrieval_scope: Literal["library", "web", "mixed"] = "library"
    mode: Literal["keyword", "semantic"] = "keyword"
    shared_categories: list[str] | None = Field(default=None, max_length=13)
    shared_material_ids: list[str] | None = Field(default=None, max_length=105)
    include_shared: bool = True
    question: str = Field(min_length=4, max_length=300)
    paragraph_index: int = Field(ge=0)

    @field_validator("audience")
    @classmethod
    def audience_is_not_blank(cls, value: str) -> str:
        if not value:
            raise ValueError("目标读者不能为空")
        return value

    @field_validator("source_ids")
    @classmethod
    def source_ids_are_unique(cls, value: list[UUID] | None) -> list[UUID] | None:
        if value is not None and len(value) != len(set(value)):
            raise ValueError("参考素材不能重复")
        return value


def article_paragraphs(text: str) -> list[str]:
    paragraphs = [item.strip() for item in re.split(r"\n\s*\n", text) if item.strip()]
    if len(paragraphs) == 1:
        lines = [item.strip() for item in text.splitlines() if item.strip()]
        if len(lines) > 1:
            paragraphs = lines
    return paragraphs


async def owned_work(db: DbSession, user_id: UUID, work_id: UUID) -> Work:
    work = await db.scalar(select(Work).where(Work.id == work_id, Work.user_id == user_id))
    if work is None:
        raise ApiError(404, "RESOURCE_NOT_FOUND", "作品不存在")
    return work


async def validate_source_scope(
    db: DbSession, user_id: UUID, source_ids: list[UUID] | None
) -> None:
    if not source_ids:
        return
    rows = await db.scalars(
        select(Source).where(Source.id.in_(source_ids), Source.user_id == user_id)
    )
    sources = list(rows.all())
    if len(sources) != len(source_ids):
        raise ApiError(404, "RESOURCE_NOT_FOUND", "部分参考素材不存在")
    if any(source.kind != "fact" for source in sources):
        raise ApiError(422, "VALIDATION_ERROR", "互动导读只支持事实类素材")
    if any(source.status != "ready" for source in sources):
        raise ApiError(409, "SOURCE_NOT_READY", "部分参考素材尚未完成索引")


def failed_card(
    question: str,
    paragraph_index: int,
    paragraph_text: str,
    failed_step: Literal["research", "writer", "verification"],
    message: str,
) -> GuideCard:
    return GuideCard(
        status="failed",
        failed_step=failed_step,
        question=question,
        paragraph_index=paragraph_index,
        paragraph_text=paragraph_text,
        error_message=message,
    )


async def build_card(
    db: DbSession,
    user_id: UUID,
    *,
    question: str,
    paragraph_index: int,
    paragraph_text: str,
    audience: str,
    mode: Literal["keyword", "semantic"],
    source_ids: list[UUID] | None,
    work_id: UUID,
    search_query: str = "",
    retrieval_scope: Literal["library", "web", "mixed"] = "library",
    shared_categories: list[str] | None = None,
    shared_material_ids: list[str] | None = None,
    include_shared: bool = True,
) -> GuideCard:
    try:
        evidence = []
        if retrieval_scope != "web":
            found = await research(
                db,
                user_id,
                SearchRequest(
                    query=search_query.strip() or question,
                    context=paragraph_text[:1000],
                    mode=mode,
                    source_ids=source_ids,
                    include_shared=include_shared,
                    shared_material_ids=shared_material_ids,
                    shared_categories=shared_categories,
                    limit=5,
                ),
            )
            evidence = [EvidenceItem.model_validate(source) for source in found.sources]
    except Exception:
        logger.exception("Guide research failed (work_id=%s)", work_id)
        return failed_card(
            question,
            paragraph_index,
            paragraph_text,
            "research",
            "资料检索暂不可用；其他导读卡仍会保留。",
        )

    web_evidence = []
    web_warning = None
    if retrieval_scope in {"web", "mixed"}:
        try:
            web_evidence = await run_in_threadpool(search_web, search_query.strip() or question)
            if not web_evidence:
                web_warning = "联网搜索未返回可用片段，可调整关键词后重试。"
        except Exception:
            logger.warning("Guide web search unavailable (work_id=%s)", work_id)
            web_warning = "联网搜索暂不可用，已保留文章解释和可用本地资料。"
    # Reserve model context for both sources when mixed retrieval is selected.
    local_context = evidence[:3] if web_evidence else evidence[:5]
    web_context = web_evidence[:2] if local_context else web_evidence[:5]
    model_evidence = [source.model_dump(mode="json") for source in local_context + web_context]
    try:
        answer = await run_in_threadpool(
            write_guide_answer,
            question,
            paragraph_text,
            audience,
            model_evidence,
        )
    except Exception:
        logger.exception("Guide writing failed (work_id=%s)", work_id)
        return GuideCard(
            status="failed",
            failed_step="writer",
            question=question,
            paragraph_index=paragraph_index,
            paragraph_text=paragraph_text,
            evidence=evidence,
            web_evidence=web_evidence,
            web_warning=web_warning,
            error_message="解释生成暂不可用；请重试这张卡。",
        )

    used_evidence = [source for source in evidence if source.evidence_id in answer.evidence_ids]
    try:
        verification = await run_in_threadpool(
            verify_draft,
            f"{answer.short_answer}\n{answer.explanation}",
            [source.model_dump(mode="json") for source in used_evidence],
        )
    except Exception:
        logger.exception("Guide verification failed (work_id=%s)", work_id)
        return GuideCard(
            status="failed",
            failed_step="verification",
            question=question,
            paragraph_index=paragraph_index,
            paragraph_text=paragraph_text,
            short_answer=answer.short_answer,
            explanation=answer.explanation,
            evidence=used_evidence,
            web_evidence=web_evidence,
            web_warning=web_warning,
            error_message="核查暂不可用；请重试这张卡。",
        )
    for item in web_evidence:
        item.cited = item.evidence_id in answer.evidence_ids
    web_checks = []
    if web_evidence:
        try:
            web_checks = await run_in_threadpool(
                check_web_claims,
                paragraph_text,
                f"{answer.short_answer}\n{answer.explanation}",
                web_evidence,
            )
            if not web_checks:
                web_warning = "未提取到可核查事实，可调整问题或补充更具体的资料。"
        except Exception:
            logger.warning("Web evidence check unavailable (work_id=%s)", work_id)
            web_warning = "联网核查暂不可用；回答与搜索资料已保留，可重新检索并核查。"
    if not used_evidence:
        verification = VerificationResult(status="not_verified", verification_notes=[])
    return GuideCard(
        retrieved_count=len(evidence) + len(web_evidence),
        web_evidence=web_evidence,
        web_checks=web_checks,
        web_warning=web_warning,
        research_scope=retrieval_scope
        if retrieval_scope != "library"
        else ("article_only" if source_ids == [] and not include_shared else "library"),
        status="completed",
        question=question,
        paragraph_index=paragraph_index,
        paragraph_text=paragraph_text,
        short_answer=answer.short_answer,
        explanation=answer.explanation,
        evidence=used_evidence,
        verification=verification,
    )


@router.post(
    "/generate",
    response_model=GuideResponse,
    dependencies=[CsrfProtected],
)
async def generate_guide(
    body: GuideRequest,
    db: DbSession,
    identity: CurrentIdentity,
    response: Response,
) -> GuideResponse:
    response.headers["Cache-Control"] = "no-store"
    work = await owned_work(db, identity.user.id, body.work_id)
    if len(work.content) > 30_000:
        raise HTTPException(413, "文章超过 3 万字，请缩短后再生成导读。")
    if body.retrieval_scope != "web":
        await validate_source_scope(db, identity.user.id, body.source_ids)
    paragraphs = article_paragraphs(work.content)
    if not paragraphs:
        raise HTTPException(422, "文章正文为空，无法生成导读。")

    try:
        plan = await run_in_threadpool(
            plan_guide_questions,
            work.title,
            paragraphs,
            body.audience,
            body.card_count,
        )
    except ModelError:
        logger.exception("Guide question planning failed (work_id=%s)", work.id)
        raise HTTPException(502, "阅读问题暂时生成失败，请稍后重试。") from None

    cards: list[GuideCard] = []
    for item in plan.cards:
        paragraph = paragraphs[item.paragraph_index]
        cards.append(
            await build_card(
                db,
                identity.user.id,
                question=item.question,
                paragraph_index=item.paragraph_index,
                paragraph_text=paragraph,
                audience=body.audience,
                mode=body.mode,
                source_ids=body.source_ids,
                retrieval_scope=body.retrieval_scope,
                work_id=work.id,
                shared_categories=body.shared_categories,
                shared_material_ids=body.shared_material_ids,
                include_shared=body.include_shared,
            )
        )

    failed_count = sum(card.status == "failed" for card in cards)
    status: Literal["completed", "partial", "failed"] = "completed"
    if failed_count == len(cards):
        status = "failed"
    elif failed_count:
        status = "partial"
    return GuideResponse(status=status, work_id=work.id, work_title=work.title, cards=cards)


@router.post("/retry-card", response_model=GuideCard, dependencies=[CsrfProtected])
async def retry_guide_card(
    body: GuideCardRetryRequest,
    db: DbSession,
    identity: CurrentIdentity,
    response: Response,
) -> GuideCard:
    response.headers["Cache-Control"] = "no-store"
    work = await owned_work(db, identity.user.id, body.work_id)
    if len(work.content) > 30_000:
        raise HTTPException(413, "文章超过 3 万字，请缩短后再生成导读。")
    paragraphs = article_paragraphs(work.content)
    if body.paragraph_index >= len(paragraphs):
        raise HTTPException(422, "文章段落定位已变化，请重新生成导读。")
    if body.retrieval_scope != "web":
        await validate_source_scope(db, identity.user.id, body.source_ids)
    return await build_card(
        db,
        identity.user.id,
        question=body.question,
        paragraph_index=body.paragraph_index,
        paragraph_text=paragraphs[body.paragraph_index],
        audience=body.audience,
        mode=body.mode,
        source_ids=body.source_ids,
        work_id=work.id,
        search_query=body.search_query,
        retrieval_scope=body.retrieval_scope,
        shared_categories=body.shared_categories,
                shared_material_ids=body.shared_material_ids,
                include_shared=body.include_shared,
    )
