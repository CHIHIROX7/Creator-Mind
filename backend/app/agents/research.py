"""Research and verification tools for the creation workflow."""

import re
from collections.abc import Mapping
from typing import Any, Literal
from uuid import UUID

from anyio import from_thread
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.tools import SearchMaterialsOutput, ToolRegistry
from app.retrieval.service import search_sources
from app.schemas.source import SearchRequest


class VerificationEvidence(BaseModel):
    evidence_id: str
    source_kind: Literal["fact", "style"]
    excerpt: str
    origin: Literal["document", "image_analysis"] = "document"


Status = Literal["verified", "partial", "not_verified"]


class VerificationNote(BaseModel):
    claim: str
    status: Status
    message: str
    evidence_ids: list[str]


class VerificationResult(BaseModel):
    status: Status
    verification_notes: list[VerificationNote]


async def research(
    db: AsyncSession, user_id: UUID, request: SearchRequest
) -> SearchMaterialsOutput:
    """Keep RAG citations intact and restrict research to factual material."""
    if request.kind != "fact":
        raise ValueError("事实检索仅支持事实类素材")
    result = await search_sources(db, user_id, request)
    return SearchMaterialsOutput(
        status="ok" if result.evidence else "no_results",
        sources=[item.model_dump(mode="json") for item in result.evidence],
    )


def _sentences(text: str) -> list[str]:
    # Keep decimal points, units and negation. Exclude questions and Markdown headings.
    parts = re.split(r"(?<=[。！？!?；;])|(?<=\.)\s+|[\r\n]+", text)
    sentences = []
    for part in parts:
        part = part.strip()
        if part.startswith("#") or part.endswith(("?", "？")):
            continue
        part = re.sub(r"^(?:[-*+] |\d+[、.]\s+)", "", part)
        part = part.rstrip("。.;；").strip()
        if part:
            sentences.append(part)
    return sentences


def _bigrams(text: str) -> set[str]:
    return {text[i : i + 2] for i in range(len(text) - 1)}


def _check(
    claim: str, passages: list[tuple[str, VerificationEvidence, set[str]]]
) -> VerificationNote:
    grams = _bigrams(claim)
    closest = None
    best = 0.0
    for sentence, item, tokens in passages:
        if sentence == claim and item.origin == "document":
            return VerificationNote(
                claim=claim,
                status="verified",
                evidence_ids=[item.evidence_id],
                message="资料片段中有相同表述，请结合原文上下文判断。",
            )
        common = len(grams & tokens)
        score = 2 * common / max(1, len(grams) + len(tokens))
        if sentence == claim or (common >= 3 and score >= 0.5 and score > best):
            closest = item
            best = score
    if closest:
        return VerificationNote(
            claim=claim,
            status="partial",
            evidence_ids=[closest.evidence_id],
            message=(
                "证据来自图片自动解析，请对照原图核实。"
                if closest.origin == "image_analysis"
                else "仅找到相似表述，请核对数字、否定词及适用范围。"
            ),
        )
    return VerificationNote(
        claim=claim,
        status="not_verified",
        evidence_ids=[],
        message="当前资料不足以核实这条表述，建议补充来源。",
    )


_CITATION = re.compile(r"\[(E?[0-9]+)\]")


def _claims(text: str) -> list[tuple[str, tuple[str, ...]]]:
    # Writer may place the citation on either side of the sentence terminator.
    text = re.sub(r"([。.!！?？；;])((?:[ \t]*\[E?[0-9]+\])+)", r"\2\1", text)
    claims = {}
    for sentence in _sentences(text):
        refs = tuple(dict.fromkeys(_CITATION.findall(sentence)))
        claim = _CITATION.sub("", sentence).strip()
        if claim:
            claims[claim, refs] = None
    return list(claims)


def verify_draft(text: str, sources: list[dict[str, Any]]) -> VerificationResult:
    """Check up to ten distinct statements, prioritizing dates, quantities and facts."""
    evidence = [VerificationEvidence.model_validate(source) for source in sources]
    if len({item.evidence_id for item in evidence}) != len(evidence):
        raise ValueError("同一批资料中的证据编号必须唯一")
    passages = [
        (sentence, item, _bigrams(sentence))
        for item in evidence
        if item.source_kind == "fact"
        for sentence in _sentences(item.excerpt)
    ]
    # PR #8 numbers evidence by its original position, independently of evidence_id.
    lookup = {str(i): item.evidence_id for i, item in enumerate(evidence, 1)}
    lookup.update(
        {
            item.evidence_id: item.evidence_id
            for item in evidence
            if item.evidence_id.startswith("E")
        }
    )
    priority = re.compile(r"\d|百分之|成立|发布|位于|达到|增长|下降|显示|是|为|共有")
    selected = sorted(_claims(text), key=lambda pair: (not pair[1], not priority.search(pair[0])))
    notes = []
    for claim, refs in selected[:10]:
        if not refs:
            notes.append(_check(claim, passages))
            continue
        ids = list(dict.fromkeys(lookup[ref] for ref in refs if ref in lookup))
        checks = [_check(claim, [p for p in passages if p[1].evidence_id == eid]) for eid in ids]
        if any(ref not in lookup for ref in refs):
            note = VerificationNote(
                claim=claim,
                status="not_verified",
                evidence_ids=ids,
                message="引用编号不在本次检索结果中，请核对来源。",
            )
        elif all(check.status == "verified" for check in checks):
            note = checks[0]
        elif len(checks) == 1 and checks[0].status == "partial":
            note = checks[0]
        else:
            note = VerificationNote(
                claim=claim,
                status="partial" if any(c.evidence_ids for c in checks) else "not_verified",
                evidence_ids=ids,
                message="所引资料未充分支持这条表述，请核对引用和原文。",
            )
        note.evidence_ids = ids
        notes.append(note)
    statuses = {note.status for note in notes}
    status: Status = "not_verified"
    if statuses == {"verified"}:
        status = "verified"
    elif statuses & {"verified", "partial"}:
        status = "partial"
    return VerificationResult(status=status, verification_notes=notes)


def research_tools(
    db: AsyncSession,
    user_id: UUID,
    *,
    source_ids: list[UUID] | None = None,
    mode: Literal["semantic", "keyword"] = "semantic",
    shared_categories: list[str] | None = None,
    include_shared: bool = True,
    shared_material_ids: list[str] | None = None,
) -> ToolRegistry:
    """Bind trusted user/scope. Run the sync workflow via anyio.to_thread.run_sync."""

    def search(args: dict[str, Any], _: Mapping[str, Any]) -> dict[str, Any]:
        requested = [UUID(value) for value in args["source_ids"]]
        scope = source_ids
        if requested:
            scope = [sid for sid in requested if source_ids is None or sid in source_ids]
            if not scope:
                return {"status": "no_results", "sources": []}
        request = SearchRequest(
            query=args["query"].strip()[:1000],
            mode=mode,
            source_ids=scope,
            include_shared=include_shared,
            shared_material_ids=shared_material_ids,
            shared_categories=shared_categories,
            limit=args["limit"],
        )
        return from_thread.run(research, db, user_id, request).model_dump(mode="json")

    def verify(args: dict[str, Any], _: Mapping[str, Any]) -> dict[str, Any]:
        return verify_draft(args["text"], args["sources"]).model_dump(mode="json")

    return {"search_materials": search, "verify_draft": verify}
