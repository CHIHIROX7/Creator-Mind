from functools import partial
from uuid import uuid4

import pytest
from anyio import to_thread

from app.agents.intent import Intent, IntentResult, IntentSlots
from app.agents.research import research_tools, verify_draft
from app.agents.workflow import execute_workflow
from app.schemas.source import EvidenceItem, SearchResponse

FACT = "青禾图书馆于2024年开放。"


def evidence(**extra):
    return (
        dict(
            evidence_id="E1",
            source_id=str(uuid4()),
            chunk_id=str(uuid4()),
            source_version=1,
            source_kind="fact",
            title="场馆年报",
            excerpt=FACT,
            page_number=3,
            section=None,
            start_offset=0,
            end_offset=len(FACT),
            similarity=1.0,
            method="keyword",
        )
        | extra
    )


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (FACT, "verified"),
        ("青禾图书馆于2024年开放[E1]。", "verified"),
        ("青禾图书馆于2025年开放。", "partial"),
        ("青禾图书馆于2024年未开放。", "partial"),
        ("全市共有六所小学。", "not_verified"),
    ],
)
def test_verify_claim(text, expected):
    result = verify_draft(text, [evidence()])
    assert result.status == expected
    assert result.verification_notes[0].evidence_ids == (
        [] if expected == "not_verified" else ["E1"]
    )


def test_evidence_quality():
    assert verify_draft(FACT, []).status == "not_verified"
    assert verify_draft(FACT, [evidence(source_kind="style")]).status == "not_verified"
    assert verify_draft(FACT, [evidence(origin="image_analysis")]).status == "partial"
    assert verify_draft("什么时候开放？", [evidence()]).status == "not_verified"
    with pytest.raises(ValueError, match="唯一"):
        verify_draft(FACT, [evidence(), evidence()])


async def test_workflow_reuses_evidence_and_intersects_scope(monkeypatch):
    owner, selected, outside = uuid4(), uuid4(), uuid4()
    item = EvidenceItem.model_validate(evidence(source_id=selected))

    async def search(db, user_id, request):
        assert user_id == owner
        assert request.source_ids == [selected]
        assert request.query == "青禾图书馆"
        return SearchResponse(evidence=[item])

    monkeypatch.setattr("app.agents.research.search_sources", search)
    intent = IntentResult(
        intent=Intent.CREATE_CONTENT,
        confidence=1,
        slots=IntentSlots(topic="青禾图书馆", source_ids=[str(selected), str(outside)]),
    )

    def writer(args, context):
        assert args["sources"] == [item.model_dump(mode="json")]
        return {"draft": "# 年报\n" + FACT + FACT + "全市共有六所小学。"}

    tools = {**research_tools(None, owner, source_ids=[selected]), "write_draft": writer}
    state = await to_thread.run_sync(
        partial(execute_workflow, "写篇文章", tools=tools, classifier=lambda *_: intent)
    )
    assert state["status"] == "completed"
    assert state["result"]["verification"]["status"] == "partial"
    assert [n["status"] for n in state["verification_notes"]] == ["verified", "not_verified"]


def test_priority_and_citation_after_punctuation():
    text = "引言。" * 2 + FACT + "[E1]还有其他活动。"
    result = verify_draft(text, [evidence()])
    assert [n.claim for n in result.verification_notes] == [FACT[:-1], "引言", "还有其他活动"]
    assert result.verification_notes[0].status == "verified"


async def test_disjoint_selection_cannot_fall_back_to_all():
    tools = research_tools(None, uuid4(), source_ids=[uuid4()])
    result = await to_thread.run_sync(
        tools["search_materials"],
        {"source_ids": [str(uuid4())], "query": "图书馆", "limit": 5},
        {},
    )
    assert result == {"status": "no_results", "sources": []}


@pytest.mark.parametrize("suffix", ["[2]。", "。 [2]", " [E7]。", "。[2]"])
def test_writer_number_uses_source_order(suffix):
    sources = [evidence(excerpt="其他内容。"), evidence(evidence_id="E7")]
    result = verify_draft(FACT[:-1] + suffix, sources)
    assert result.status == "verified"
    assert result.verification_notes[0].evidence_ids == ["E7"]


def test_writer_mismatched_citations_are_not_verified_by_other_sources():
    sources = [evidence(), evidence(evidence_id="E2", excerpt="其他内容。")]
    result = verify_draft(FACT + "[2]" + FACT + "[9]" + FACT + "[1][2]", sources)
    assert [n.status for n in result.verification_notes] == [
        "not_verified",
        "not_verified",
        "partial",
    ]
    assert [n.evidence_ids for n in result.verification_notes] == [["E2"], [], ["E1", "E2"]]
