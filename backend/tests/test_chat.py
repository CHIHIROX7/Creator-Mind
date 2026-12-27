import asyncio
import json
from uuid import UUID, uuid4

import pytest
from sqlalchemy import func, select
from test_auth_resources import client_for, seed_user
from test_auth_resources import resource_database as resource_database

from app.agents import research, writer
from app.agents.intent import Intent, IntentResult, IntentSlots
from app.models import Message
from app.schemas.source import SearchResponse
from app.services import chat
from app.services.llm import ModelError


def request(content="你好", **kwargs):
    return {"request_id": str(uuid4()), "content": content, "mode": "chat", **kwargs}


async def conversation(client):
    result = await client.post("/api/v1/conversations", json={"title": "新对话"})
    assert result.status_code == 201
    return "/api/v1/conversations/" + result.json()["id"]


async def test_real_chat_pipeline_context_and_idempotency(resource_database, monkeypatch):
    _, token = await seed_user(resource_database, "chat_owner")
    prompts = []

    def generate(system, prompt):
        prompts.append(json.loads(prompt))
        return "这是对你问题的回复。"

    monkeypatch.setattr(chat, "generate_text", generate)
    async with client_for(token) as client:
        path = await conversation(client)
        body = request("称呼我为青禾")
        first = await client.post(path + "/chat", json=body)
        assert first.status_code == 200
        assert first.headers["cache-control"] == "no-store"
        assert first.json()["assistant_message"]["content"] == "这是对你问题的回复。"
        duplicate = await client.post(path + "/chat", json=body)
        assert duplicate.json() == first.json()
        assert len(prompts) == 1
        conflict = await client.post(path + "/chat", json={**body, "content": "不同内容"})
        assert conflict.status_code == 409
        await client.post(path + "/chat", json=request("我刚才让你怎么称呼我？"))
        assert "称呼我为青禾" in prompts[-1]["历史与记忆"]
        assert len((await client.get(path + "/messages")).json()) == 4


async def test_failed_turn_can_retry_without_duplicate_messages(resource_database, monkeypatch):
    _, token = await seed_user(resource_database, "chat_retry")

    def fail(*_):
        raise ModelError("模型服务暂时不可用。")

    monkeypatch.setattr(chat, "generate_text", fail)
    async with client_for(token) as client:
        path = await conversation(client)
        body = request()
        failed = (await client.post(path + "/chat", json=body)).json()
        assert failed["status"] == "failed"
        assert failed["assistant_message"] is None
        monkeypatch.setattr(chat, "generate_text", lambda *_: "已恢复")
        reply = (await client.post(path + "/chat", json=body)).json()
        assert reply["status"] == "completed"
        assert reply["user_message"]["id"] == failed["user_message"]["id"]
        history = (await client.get(path + "/messages")).json()
        assert len(history) == 2
        assert history[0]["workflow_result"]["status"] == "completed"


async def test_chat_requires_owner_and_csrf(resource_database, monkeypatch):
    _, token = await seed_user(resource_database, "chat_alice")
    _, other = await seed_user(resource_database, "chat_bob")
    monkeypatch.setattr(chat, "generate_text", lambda *_: pytest.fail("must not call model"))
    async with client_for(token) as a, client_for(other) as b:
        path = await conversation(a)
        assert (await b.post(path + "/chat", json=request())).status_code == 404
        assert (
            await a.post(path + "/chat", json=request(), headers={"X-CSRF-Token": "invalid"})
        ).status_code == 403
        assert (await a.post(path + "/chat", json=request(content=" "))).status_code == 422
        assert (await a.post(path + "/chat", json=request(role="assistant"))).status_code == 422


async def test_overlapping_turns_are_rejected(resource_database, monkeypatch):
    _, token = await seed_user(resource_database, "chat_concurrency")
    started, release = asyncio.Event(), asyncio.Event()
    original = chat.run_chat

    async def paused(*args):
        started.set()
        await release.wait()
        return await original(*args)

    monkeypatch.setattr(chat, "run_chat", paused)
    monkeypatch.setattr(chat, "generate_text", lambda *_: "完成")
    async with client_for(token) as client:
        path = await conversation(client)
        pending = asyncio.create_task(client.post(path + "/chat", json=request()))
        try:
            await asyncio.wait_for(started.wait(), 5)
            rejected = await client.post(path + "/chat", json=request("第二条"))
            assert rejected.status_code == 409
            assert rejected.json()["code"] == "CHAT_BUSY"
        finally:
            release.set()
            await pending


@pytest.mark.parametrize("mode", ["retrieve_material", "fact_check", "create_content", "chat"])
async def test_chat_material_scope_and_workflow_results(resource_database, monkeypatch, mode):
    owner, token = await seed_user(resource_database, "chat_material")
    chosen = uuid4()
    seen = []

    async def search(db, user_id, body):
        assert user_id == owner.id
        seen.append(body)
        return SearchResponse(evidence=[])

    monkeypatch.setattr(research, "search_sources", search)
    monkeypatch.setattr(chat, "generate_text", lambda *_: "资料不足，无法据此确认。")
    monkeypatch.setattr(writer, "generate_text", lambda *_: "无资料草稿")
    monkeypatch.setattr(
        chat,
        "classify_intent_candidate",
        lambda *_: IntentResult(
            intent=Intent.CREATE_CONTENT,
            confidence=0.9,
            slots=IntentSlots(topic="图书馆"),
        ),
    )
    async with client_for(token) as client:
        path = await conversation(client)
        result = (
            await client.post(
                path + "/chat",
                json=request(
                    "青禾图书馆",
                    mode=mode,
                    use_sources=True,
                    source_ids=[str(chosen)],
                ),
            )
        ).json()
        assert result["status"] == "completed", result
        assert seen[0].source_ids == [chosen]
        state = result["assistant_message"]["workflow_result"]
        assert state["intent"] == mode
        assert "memory_context" not in state
        if mode in {"create_content", "fact_check"}:
            assert state["result"]["verification"]["status"] == "not_verified"
        history = (await client.get(path + "/messages")).json()
        assert history[-1]["workflow_result"] == state


async def test_auto_revision_uses_only_current_conversation_draft(resource_database, monkeypatch):
    _, token = await seed_user(resource_database, "chat_revision")
    monkeypatch.setattr(
        chat,
        "classify_intent_candidate",
        lambda *_: IntentResult(
            intent=Intent.REVISE_DRAFT,
            confidence=0.9,
            slots=IntentSlots(draft_id=str(uuid4()), instruction="缩短"),
        ),
    )
    prompts = []

    def generate(system, prompt):
        prompts.append(json.loads(prompt))
        return "修改后草稿"

    monkeypatch.setattr(chat, "generate_text", generate)
    async with client_for(token) as client:
        path = await conversation(client)
        cid = UUID(path.rsplit("/", 1)[-1])
        async with resource_database() as db, db.begin():
            db.add(
                Message(
                    conversation_id=cid,
                    role="assistant",
                    content="可信原稿",
                    workflow_result={"draft": "可信原稿", "retrieved_sources": []},
                )
            )
        result = (await client.post(path + "/chat", json=request("缩短上一稿", mode="auto"))).json()
        assert result["status"] == "completed", result
        assert result["assistant_message"]["content"] == "修改后草稿"
        assert prompts[0]["原稿"] == "可信原稿"
        other_path = await conversation(client)
        other = (
            await client.post(other_path + "/chat", json=request("缩短上一稿", mode="auto"))
        ).json()
        assert other["status"] == "needs_clarification"
        assert len(prompts) == 1
        async with resource_database() as db:
            assert await db.scalar(select(func.count()).select_from(Message)) == 5
