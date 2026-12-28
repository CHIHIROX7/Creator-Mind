import json
from types import SimpleNamespace
from uuid import uuid4

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.agents import guide as guide_agent
from app.agents.tools import SearchMaterialsOutput
from app.api.deps import current_identity, get_db, require_csrf
from app.api.routes import guides
from app.services.llm import ModelError

OWNER = uuid4()
WORK_ID = uuid4()
SOURCE_ID = uuid4()
CHUNK_ID = uuid4()


def _evidence() -> dict:
    return {
        "evidence_id": "E1",
        "source_id": SOURCE_ID,
        "chunk_id": CHUNK_ID,
        "source_version": 1,
        "source_kind": "fact",
        "title": "场馆年报",
        "excerpt": "青禾图书馆于2024年开放。",
        "page_number": 3,
        "section": None,
        "context_before": "",
        "context_after": "",
        "origin": "document",
        "extraction_model": None,
        "start_offset": 0,
        "end_offset": 30,
        "similarity": 0.9,
        "method": "keyword",
    }


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch):
    app = FastAPI()
    app.include_router(guides.router)
    app.dependency_overrides[current_identity] = lambda: SimpleNamespace(
        user=SimpleNamespace(id=OWNER)
    )
    app.dependency_overrides[get_db] = lambda: None
    app.dependency_overrides[require_csrf] = lambda: None

    async def owned_work(_db, user_id, work_id):
        assert user_id == OWNER
        assert work_id == WORK_ID
        return SimpleNamespace(
            id=WORK_ID,
            title="青禾图书馆",
            content="第一段介绍图书馆。\n\n第二段介绍开放时间。",
        )

    async def validate_source_scope(*_args):
        return None

    monkeypatch.setattr(guides, "owned_work", owned_work)
    monkeypatch.setattr(guides, "validate_source_scope", validate_source_scope)
    with TestClient(app) as browser:
        yield browser


def test_question_planner_validates_structure_and_paragraph_indices(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    payload = {"cards": [
        {"question": "图书馆何时开放？", "paragraph_index": 0},
        {"question": "文章提到哪些服务？", "paragraph_index": 1},
        {"question": "读者可以如何参与？", "paragraph_index": 0},
    ]}

    def generate(system, prompt):
        assert "JSON Schema" in system
        assert json.loads(prompt)["导读卡数量"] == 3
        return json.dumps(payload, ensure_ascii=False)

    monkeypatch.setattr(guide_agent, "generate_text", generate)
    plan = guide_agent.plan_guide_questions(
        "青禾图书馆", ["第一段", "第二段"], "普通读者", 3
    )
    assert plan.cards[1].paragraph_index == 1

    payload["cards"][0]["paragraph_index"] = 2
    with pytest.raises(ModelError, match="定位无效"):
        guide_agent.plan_guide_questions("青禾图书馆", ["第一段", "第二段"], "普通读者", 3)


def test_writer_rejects_evidence_ids_outside_retrieved_results(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        guide_agent,
        "generate_text",
        lambda *_: json.dumps({
            "short_answer": "回答",
            "explanation": "解释",
            "evidence_ids": ["E9"],
        }),
    )
    with pytest.raises(ModelError, match="引用无效"):
        guide_agent.write_guide_answer("问题是什么？", "文章段落", "普通读者", [_evidence()])


def test_generate_guide_runs_question_research_writer_and_verification(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls = []
    plan = guide_agent.GuidePlan(cards=[
        guide_agent.GuideQuestion(question="图书馆何时开放？", paragraph_index=0),
        guide_agent.GuideQuestion(question="文章介绍什么服务？", paragraph_index=1),
        guide_agent.GuideQuestion(question="读者可以如何参与？", paragraph_index=0),
    ])
    monkeypatch.setattr(guides, "plan_guide_questions", lambda *_: (calls.append("plan"), plan)[1])

    async def research(_db, user_id, request):
        assert user_id == OWNER
        assert request.source_ids == [SOURCE_ID]
        assert request.mode == "keyword"
        calls.append("research")
        return SearchMaterialsOutput(status="ok", sources=[_evidence()])

    def write(question, paragraph, audience, evidence):
        assert question and paragraph and audience == "普通读者"
        assert evidence[0]["evidence_id"] == "E1"
        calls.append("writer")
        return guide_agent.GuideAnswer(
            short_answer="2024年开放。",
            explanation="年报记载图书馆于2024年开放。",
            evidence_ids=["E1"],
        )

    def verify(text, evidence):
        assert "2024年开放" in text
        assert evidence[0]["evidence_id"] == "E1"
        calls.append("verification")
        return guides.VerificationResult(status="verified", verification_notes=[])

    monkeypatch.setattr(guides, "research", research)
    monkeypatch.setattr(guides, "write_guide_answer", write)
    monkeypatch.setattr(guides, "verify_draft", verify)
    response = client.post("/guides/generate", json={
        "work_id": str(WORK_ID),
        "source_ids": [str(SOURCE_ID)],
        "audience": "普通读者",
        "card_count": 3,
        "mode": "keyword",
    })

    assert response.status_code == 200
    result = response.json()
    assert response.headers["cache-control"] == "no-store"
    assert result["status"] == "completed"
    assert len(result["cards"]) == 3
    assert result["cards"][0]["evidence"][0]["page_number"] == 3
    assert result["cards"][0]["verification"]["status"] == "verified"
    assert calls == ["plan"] + ["research", "writer", "verification"] * 3


def test_one_card_research_failure_does_not_discard_other_cards(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    plan = guide_agent.GuidePlan(cards=[
        guide_agent.GuideQuestion(question="问题一是什么？", paragraph_index=0),
        guide_agent.GuideQuestion(question="问题二是什么？", paragraph_index=1),
        guide_agent.GuideQuestion(question="问题三是什么？", paragraph_index=0),
    ])
    monkeypatch.setattr(guides, "plan_guide_questions", lambda *_: plan)
    count = 0

    async def research(*_args):
        nonlocal count
        count += 1
        if count == 1:
            raise RuntimeError("private provider details")
        return SearchMaterialsOutput(status="no_results", sources=[])

    monkeypatch.setattr(guides, "research", research)
    monkeypatch.setattr(
        guides,
        "write_guide_answer",
        lambda *_: guide_agent.GuideAnswer(
            short_answer="资料不足。", explanation="当前没有可用资料。", evidence_ids=[]
        ),
    )
    monkeypatch.setattr(
        guides,
        "verify_draft",
        lambda *_: guides.VerificationResult(status="not_verified", verification_notes=[]),
    )
    response = client.post("/guides/generate", json={"work_id": str(WORK_ID)})

    assert response.status_code == 200
    result = response.json()
    assert result["status"] == "partial"
    assert result["cards"][0]["status"] == "failed"
    assert result["cards"][0]["failed_step"] == "research"
    assert "private" not in str(result)
    assert result["cards"][1]["verification"]["status"] == "not_verified"


@pytest.mark.parametrize("payload", [
    {"work_id": str(WORK_ID), "card_count": 2},
    {"work_id": str(WORK_ID), "source_ids": [str(SOURCE_ID), str(SOURCE_ID)]},
    {"work_id": str(WORK_ID), "unexpected": True},
    {"work_id": str(WORK_ID), "audience": "   "},
])
def test_invalid_guide_requests_are_rejected(client: TestClient, payload: dict) -> None:
    assert client.post("/guides/generate", json=payload).status_code == 422


def test_retry_rebuilds_only_the_requested_paragraph_card(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls = []

    async def research(_db, _user_id, request):
        calls.append(request.query)
        return SearchMaterialsOutput(status="no_results", sources=[])

    monkeypatch.setattr(guides, "research", research)
    monkeypatch.setattr(
        guides,
        "write_guide_answer",
        lambda *_: guide_agent.GuideAnswer(
            short_answer="资料不足。", explanation="当前资料不能核实。", evidence_ids=[]
        ),
    )
    monkeypatch.setattr(
        guides,
        "verify_draft",
        lambda *_: guides.VerificationResult(status="not_verified", verification_notes=[]),
    )
    response = client.post("/guides/retry-card", json={
        "work_id": str(WORK_ID),
        "question": "开放时间是什么？",
        "paragraph_index": 1,
    })

    assert response.status_code == 200
    result = response.json()
    assert result["paragraph_text"] == "第二段介绍开放时间。"
    assert calls == ["开放时间是什么？"]
