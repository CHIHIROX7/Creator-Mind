from types import SimpleNamespace
from uuid import uuid4

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from test_auth_resources import client_for, seed_user
from test_auth_resources import resource_database as resource_database

from app.agents import research, writer
from app.api.deps import current_identity, get_db, require_csrf
from app.api.routes import workflow
from app.models.source import Source, SourceChunk
from app.schemas.source import EvidenceItem, SearchResponse
from app.services.llm import ModelError

FACT = "青禾图书馆于2024年开放。"
OWNER = uuid4()
SOURCE = uuid4()
CHUNK = uuid4()


def evidence():
    return EvidenceItem(
        evidence_id="E1", source_id=SOURCE, chunk_id=CHUNK, source_version=1,
        source_kind="fact", title="场馆年报", excerpt=FACT, page_number=3,
        section=None, start_offset=0, end_offset=len(FACT), similarity=1, method="keyword",
    )


@pytest.fixture
def client():
    app = FastAPI()
    app.include_router(workflow.router)
    app.dependency_overrides[current_identity] = lambda: SimpleNamespace(
        user=SimpleNamespace(id=OWNER)
    )
    app.dependency_overrides[get_db] = lambda: None
    app.dependency_overrides[require_csrf] = lambda: None
    with TestClient(app) as client:
        yield client


def test_creation_api_runs_research_writer_verification_in_order(client, monkeypatch):
    calls = []

    async def search(db, user_id, request):
        calls.append("research")
        assert user_id == OWNER
        assert request.source_ids == [SOURCE]
        assert request.mode == "keyword"
        return SearchResponse(evidence=[evidence()])

    def generate(system, prompt):
        calls.append("writer")
        assert FACT in prompt and "小学生" in prompt and "200" in prompt
        return FACT + "[1]"

    original = research.verify_draft

    def verify(text, sources):
        calls.append("verification")
        assert sources == [evidence().model_dump(mode="json")]
        return original(text, sources)

    monkeypatch.setattr(research, "search_sources", search)
    monkeypatch.setattr(writer, "generate_text", generate)
    monkeypatch.setattr(research, "verify_draft", verify)
    response = client.post("/workflow/create", json={
        "topic": "青禾图书馆", "audience": "小学生", "length": 200,
        "use_sources": True, "source_ids": [str(SOURCE)],
    })
    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store"
    result = response.json()
    assert calls == ["research", "writer", "verification"]
    assert result["status"] == "completed"
    assert result["verification"]["status"] == "verified"
    assert result["sources"][0]["page_number"] == 3


@pytest.mark.parametrize("use_sources", [False, True])
def test_empty_sources_are_explicitly_unverified(client, monkeypatch, use_sources):
    async def search(*args):
        return SearchResponse(evidence=[])

    monkeypatch.setattr(research, "search_sources", search)
    monkeypatch.setattr(writer, "generate_text", lambda *_: "这是一篇无引用草稿。")
    response = client.post("/workflow/create", json={
        "topic": "彩虹形成", "use_sources": use_sources,
    })
    result = response.json()
    assert result["status"] == "completed"
    assert result["sources"] == []
    assert result["verification"]["status"] == "not_verified"


@pytest.mark.parametrize("step", ["research", "writer", "verification"])
def test_failure_reports_step_and_preserves_generated_draft(client, monkeypatch, step):
    async def search(*args):
        if step == "research":
            raise RuntimeError("private provider data")
        return SearchResponse(evidence=[evidence()])

    def generate(*args):
        if step == "writer":
            raise ModelError("模型账户余额不足。")
        return FACT + "[1]"

    def verify(*args):
        raise RuntimeError("private provider data")

    monkeypatch.setattr(research, "search_sources", search)
    monkeypatch.setattr(writer, "generate_text", generate)
    monkeypatch.setattr(research, "verify_draft", verify)
    result = client.post("/workflow/create", json={
        "topic": "青禾图书馆", "use_sources": True,
    }).json()
    assert result["status"] == "failed"
    assert result["current_step"] == step
    assert "private" not in str(result)
    assert result["error_message"]
    if step == "verification":
        assert result["draft"] == FACT + "[1]"
        assert result["verification"]["status"] == "not_verified"
    else:
        assert result["draft"] is None


@pytest.mark.parametrize("fields", [
    {"topic": " "}, {"topic": "彩虹", "length": 5001},
    {"topic": "彩虹", "source_ids": ["bad-id"]},
    {"topic": "彩虹", "user_id": str(OWNER)},
])
def test_invalid_creation_fields_are_rejected(client, fields):
    assert client.post("/workflow/create", json=fields).status_code == 422


@pytest.mark.parametrize("message", [
    "草稿引用缺失或编号无效，请重新生成。",
    "模型账户余额不足。",
    "模型请求超时，请重试。",
])
def test_model_errors_keep_display_safe_reason(client, monkeypatch, message):
    def generate(*args):
        raise ModelError(message)

    monkeypatch.setattr(writer, "generate_text", generate)
    result = client.post("/workflow/create", json={"topic": "青禾图书馆"}).json()
    assert result["status"] == "failed"
    assert result["current_step"] == "writer"
    assert result["error_message"] == message


async def test_authenticated_creation_enforces_source_scope_and_csrf(
    resource_database, monkeypatch,
):
    sessions = resource_database
    _, token = await seed_user(sessions, "workflow-alice")
    bob, bob_token = await seed_user(sessions, "workflow-bob")
    async with sessions() as db, db.begin():
        source = Source(
            user_id=bob.id, title="青禾图书馆", filename="private.txt",
            content_type="text/plain", kind="fact", status="ready", version=1,
            size_bytes=30, object_key=uuid4().hex, sha256="a" * 64,
        )
        db.add(source)
        await db.flush()
        db.add(SourceChunk(
            source_id=source.id, user_id=bob.id, ordinal=0, content=FACT,
            start_offset=0, end_offset=len(FACT), source_version=1,
            embedding_model="test", embedding=[1.0] * 768,
        ))
        source_id = str(source.id)
    monkeypatch.setattr(writer, "generate_text", lambda *_: "无资料草稿。")
    async with client_for(token) as browser:
        payload = {
            "topic": "青禾图书馆", "use_sources": True, "source_ids": [source_id],
            "include_shared": False,
        }
        rejected = await browser.post(
            "/api/v1/workflow/create", json=payload, headers={"X-CSRF-Token": "invalid"}
        )
        assert rejected.status_code == 403
        result = await browser.post("/api/v1/workflow/create", json=payload)
        assert result.status_code == 200
        assert result.json()["sources"] == []
        assert result.json()["verification"]["status"] == "not_verified"
    monkeypatch.setattr(writer, "generate_text", lambda *_: FACT + "[1]")
    async with client_for(bob_token) as browser:
        result = await browser.post("/api/v1/workflow/create", json=payload)
        assert result.status_code == 200
        data = result.json()
        assert data["status"] == "completed"
        assert data["draft"] == FACT + "[1]"
        assert data["sources"][0]["source_id"] == source_id
        assert data["verification"]["status"] == "verified"


def test_creation_requires_login():
    from app.main import app

    with TestClient(app) as client:
        response = client.post("/api/v1/workflow/create", json={"topic": "青禾图书馆"})
        assert response.status_code in (401, 403)
