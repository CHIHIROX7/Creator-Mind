import json
from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.deps import current_identity, require_csrf
from app.api.routes import article

PUBLISH = {"titles": ["阅读的好处"], "summary": "阅读有助于学习。", "social_post": "今天一起读书。"}
STUDY = {"cards": [{"title": "阅读", "content": "阅读有助于学习。"}], "questions": [{
    "question": "文章推荐什么活动？", "options": ["读书", "跑步", "游泳", "登山"],
    "answer_index": 0, "explanation": "正文介绍了阅读。",
}]}


@pytest.fixture
def client():
    app = FastAPI()
    app.include_router(article.router)
    app.dependency_overrides[current_identity] = lambda: SimpleNamespace()
    app.dependency_overrides[require_csrf] = lambda: None
    with TestClient(app) as client:
        yield client


@pytest.mark.parametrize(("action", "output"), [
    ("publish", PUBLISH), ("study", STUDY), ("revise", {"revised": "阅读能够帮助学习。"}),
])
def test_article_tools_validate_structured_model_output(client, monkeypatch, action, output):
    def generate(system, prompt):
        assert "JSON" in system
        data = json.loads(prompt)
        assert data["正文"] == "阅读有助于学习。"
        return json.dumps(output, ensure_ascii=False)

    monkeypatch.setattr(article, "generate_text", generate)
    response = client.post("/article/assist", json={
        "action": action, "text": "阅读有助于学习。", "selection": "阅读有助于学习。",
    })
    assert response.status_code == 200
    assert response.json() == {"action": action, **output}
    assert response.headers["Cache-Control"] == "no-store"


@pytest.mark.parametrize("output", ["bad", '{"titles":[],"summary":"a","social_post":"b"}'])
def test_invalid_model_output_returns_safe_error(client, monkeypatch, output):
    monkeypatch.setattr(article, "generate_text", lambda *_: output)
    response = client.post("/article/assist", json={"action": "publish", "text": "正文"})
    assert response.status_code == 502
    assert "格式不完整" in response.json()["detail"]


@pytest.mark.parametrize("fields", [
    {"action": "publish", "text": " "}, {"action": "study", "text": "a" * 30001},
    {"action": "revise", "text": "正文"},
    {"action": "revise", "text": "正文", "selection": "其他正文"},
    {"action": "delete", "text": "正文"},
])
def test_invalid_requests_are_rejected(client, fields):
    assert client.post("/article/assist", json=fields).status_code == 422


def test_quiz_answer_must_reference_one_of_four_options(client, monkeypatch):
    output = json.loads(json.dumps(STUDY))
    output["questions"][0]["answer_index"] = 9
    monkeypatch.setattr(article, "generate_text", lambda *_: json.dumps(output))
    response = client.post("/article/assist", json={"action": "study", "text": "正文"})
    assert response.status_code == 502


@pytest.mark.parametrize(("mode", "instruction"), [
    ("polish", "润色"), ("shorten", "缩写"), ("expand", "扩写"),
])
def test_rewrite_modes_use_selected_passage(client, monkeypatch, mode, instruction):
    def generate(system, prompt):
        payload = json.loads(prompt)
        assert instruction in payload["任务"]
        assert payload["选中文字"] == "阅读"
        return json.dumps({"revised": "读书"})

    monkeypatch.setattr(article, "generate_text", generate)
    response = client.post("/article/assist", json={
        "action": "revise", "mode": mode, "text": "阅读帮助学习。", "selection": "阅读",
    })
    assert response.status_code == 200
    assert response.json()["revised"] == "读书"


def test_assistant_requires_login():
    from app.main import app

    with TestClient(app) as client:
        response = client.post("/api/v1/article/assist", json={"action": "study", "text": "正文"})
        assert response.status_code in (401, 403)


def test_assistant_requires_csrf_even_with_authenticated_identity():
    from app.main import app

    app.dependency_overrides[current_identity] = lambda: SimpleNamespace()
    try:
        with TestClient(app) as client:
            response = client.post(
                "/api/v1/article/assist", json={"action": "publish", "text": "正文"},
                headers={"Origin": "http://localhost:5173"},
            )
            assert response.status_code == 403
    finally:
        app.dependency_overrides.pop(current_identity, None)
