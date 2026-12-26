from types import SimpleNamespace

import httpx
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.agents.intent import Intent, IntentResult, IntentSlots
from app.agents.workflow import execute_workflow
from app.agents.writer import write_draft
from app.api.deps import current_identity, get_db, require_csrf
from app.api.routes import writer
from app.core.config import settings
from app.services.llm import ModelError, generate_text


@pytest.fixture(autouse=True)
def configure(monkeypatch):
    monkeypatch.setattr(settings, "llm_base_url", "https://api.deepseek.com/")
    monkeypatch.setattr(settings, "llm_model", "deepseek-flash")
    monkeypatch.setattr(settings, "llm_api_key", "test-only")


def test_workflow(monkeypatch):
    def post(url, *, headers, json, timeout):
        assert url == "https://api.deepseek.com/chat/completions"
        assert headers["Authorization"] == "Bearer test-only"
        assert json["model"] == "deepseek-flash"
        assert "真实摘录" in json["messages"][1]["content"]
        return httpx.Response(
            200,
            request=httpx.Request("POST", url),
            json={"choices": [{"message": {"content": "文章[1]"}}]},
        )

    monkeypatch.setattr(httpx, "post", post)
    sources = [{"chunk_id": "a", "excerpt": "真实摘录"}]

    def verify(args, context):
        assert args == {"text": "文章[1]", "sources": sources}
        return {"status": "partial", "verification_notes": []}

    state = execute_workflow(
        "写科普",
        classifier=lambda *_: IntentResult(
            intent=Intent.CREATE_CONTENT, confidence=1, slots=IntentSlots(topic="天文")
        ),
        tools={
            "search_materials": lambda *_: {"status": "ok", "sources": sources},
            "write_draft": write_draft,
            "verify_draft": verify,
        },
    )
    assert state["status"] == "completed"


@pytest.mark.parametrize("status", [401, 402, 429, 500, 200])
def test_safe_error(monkeypatch, status):
    def post(url, **kwargs):
        return httpx.Response(status, request=httpx.Request("POST", url), text="private")

    monkeypatch.setattr(httpx, "post", post)
    with pytest.raises(ModelError) as exc:
        generate_text("a", "b")
    assert "private" not in str(exc.value)


def test_missing_key(monkeypatch):
    monkeypatch.setattr(settings, "llm_api_key", "")
    with pytest.raises(ModelError, match="API_KEY"):
        generate_text("a", "b")


def test_invalid_reference(monkeypatch):
    monkeypatch.setattr("app.agents.writer.generate_text", lambda *_: "正文[2]")
    with pytest.raises(ModelError):
        write_draft({"topic": "天文", "sources": []}, {})


def test_route(monkeypatch):
    app = FastAPI()
    app.include_router(writer.router)
    app.dependency_overrides[get_db] = lambda: None
    app.dependency_overrides[current_identity] = lambda: SimpleNamespace(
        user=SimpleNamespace(id="u")
    )
    app.dependency_overrides[require_csrf] = lambda: None
    monkeypatch.setattr("app.agents.writer.generate_text", lambda *_: "正文")
    with TestClient(app) as client:
        result = client.post("/writer/draft", json={"topic": "天文"})
        assert result.json() == {"draft": "正文", "sources": []}
        assert client.post("/writer/draft", json={"topic": "  "}).status_code == 422


def test_timeout(monkeypatch):
    def timeout(*args, **kwargs):
        raise httpx.ReadTimeout("private")

    monkeypatch.setattr(httpx, "post", timeout)
    with pytest.raises(ModelError, match="超时"):
        generate_text("a", "b")


async def test_source_mapping(monkeypatch):
    from fastapi import Response

    async def search(db, user_id, request):
        assert user_id == "u" and request.mode == "keyword"
        item = {"chunk_id": "c", "source_id": "s", "title": "资料", "excerpt": "原文"}
        return SimpleNamespace(evidence=[SimpleNamespace(model_dump=lambda **kw: item)])

    monkeypatch.setattr(writer, "search_sources", search)
    monkeypatch.setattr("app.agents.writer.generate_text", lambda *_: "正文[1]")
    result = await writer.create_draft(
        writer.DraftRequest(topic="天文", use_sources=True),
        SimpleNamespace(user=SimpleNamespace(id="u")),
        None,
        Response(),
    )
    assert result["sources"][0]["chunk_id"] == "c"
    assert result["sources"][0]["number"] == 1


def test_no_source_prompt_omits_citation_example(monkeypatch):
    def generate(system, prompt):
        assert "[1]" not in system
        assert "没有参考资料" in system
        assert "资料" not in prompt
        return "雨滴使阳光分成不同颜色。"

    monkeypatch.setattr("app.agents.writer.generate_text", generate)
    result = write_draft({"topic": "彩虹", "sources": []}, {})
    assert result == {"draft": "雨滴使阳光分成不同颜色。"}
