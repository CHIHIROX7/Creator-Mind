from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.schemas.conversation import ChatRequest
from app.services import chat


class EmptyDatabase:
    async def scalar(self, statement):
        return None


@pytest.mark.anyio
@pytest.mark.parametrize(
    "role,tool",
    [
        ("editor", "respond_chat"),
        ("researcher", "search_materials"),
        ("verifier", "search_materials"),
    ],
)
async def test_selected_role_routes_and_records_actual_tools(monkeypatch, role, tool):
    monkeypatch.setattr(chat, "generate_text", lambda *_: "选题建议")
    monkeypatch.setattr(
        chat,
        "research_tools",
        lambda *a, **k: {"search_materials": lambda *a: {"status": "no_results", "sources": []}},
    )
    body = ChatRequest(request_id=uuid4(), content="讨论图书馆", agent_role=role)
    state = await chat.run_chat(EmptyDatabase(), uuid4(), uuid4(), body, "", [])
    assert state["status"] == "completed"
    assert state["agent_role"] == role
    assert state["activity"][0] == {"tool": tool, "status": "completed"}
    if role == "verifier":
        assert state["result"]["verification"]["status"] == "not_verified"
        assert not any(step["tool"] == "verify_draft" for step in state["activity"])


@pytest.mark.anyio
async def test_editor_preferences_reach_prompt(monkeypatch):
    prompts = []
    monkeypatch.setattr(
        chat, "generate_text", lambda system, prompt: prompts.append(prompt) or "回复"
    )
    monkeypatch.setattr(
        chat,
        "research_tools",
        lambda *a, **k: {"search_materials": lambda *a: {"status": "no_results", "sources": []}},
    )
    body = ChatRequest(
        request_id=uuid4(),
        content="拟选题",
        agent_role="editor",
        agent_preferences={"audience": "中学生", "tone": "concise", "format": "随笔"},
    )
    await chat.run_chat(EmptyDatabase(), uuid4(), uuid4(), body, "", [])
    assert "中学生" in prompts[0] and "简洁直接" in prompts[0]


def test_role_contract_rejects_unknown_roles_and_accepts_old_requests():
    body = ChatRequest(request_id=uuid4(), content="你好")
    assert body.agent_role == "auto"
    with pytest.raises(ValidationError):
        ChatRequest(request_id=uuid4(), content="你好", agent_role="admin")


@pytest.mark.anyio
async def test_writer_preferences_and_trace(monkeypatch):
    from app.agents.intent import Intent, IntentResult, IntentSlots

    monkeypatch.setattr(
        chat,
        "classify_intent_candidate",
        lambda *_: IntentResult(intent=Intent.CHAT, confidence=1, slots=IntentSlots()),
    )
    monkeypatch.setattr(
        chat,
        "research_tools",
        lambda *a, **k: {"search_materials": lambda *a: {"status": "no_results", "sources": []}},
    )
    captured = []

    def write(args, context):
        captured.append((args, context))
        return {"draft": "示例正文"}

    monkeypatch.setattr(chat, "write_draft", write)
    body = ChatRequest(
        request_id=uuid4(),
        content="写图书馆",
        agent_role="writer",
        agent_preferences={"audience": "学生", "format": "随笔", "tone": "formal"},
    )
    state = await chat.run_chat(EmptyDatabase(), uuid4(), uuid4(), body, "", [])
    assert state["status"] == "completed"
    assert captured[0][0]["audience"] == "学生"
    assert captured[0][0]["format"] == "随笔"
    assert "正式严谨" in captured[0][1]["memory_context"]
    assert [item["tool"] for item in state["activity"]] == ["search_materials", "write_draft"]
