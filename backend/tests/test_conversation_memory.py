
from datetime import UTC, datetime
from decimal import Decimal
from types import SimpleNamespace
from uuid import UUID, uuid4

import httpx
import pytest

from app.api.deps import current_identity
from app.api.routes import conversations as conversation_routes
from app.core.csrf import require_csrf
from app.db.session import get_db
from app.main import app
from app.models.conversation import Message
from app.models.conversation_memory import AgentMemory, ConversationSummary
from app.services import conversation_memory as memory_service


def test_extracts_preference_constraint_and_fact() -> None:
    candidates = memory_service.extract_memory_candidates(
        "请记住：我更喜欢先给结论。不要使用夸张标题。我的目标读者是大学生。"
    )

    assert candidates == [
        ("preference", "我更喜欢先给结论"),
        ("constraint", "不要使用夸张标题"),
        ("fact", "我的目标读者是大学生"),
    ]


def test_ignores_regular_conversation() -> None:
    assert (
        memory_service.extract_memory_candidates(
            "帮我写一篇关于量子计算的科普文章"
        )
        == []
    )


def make_memory(
    user_id: UUID,
    conversation_id: UUID,
    message_id: UUID | None = None,
) -> AgentMemory:
    now = datetime.now(UTC)

    return AgentMemory(
        id=uuid4(),
        user_id=user_id,
        conversation_id=conversation_id,
        source_message_id=message_id,
        memory_type="preference",
        content="先给结论，再展开原因。",
        keywords=["结论", "原因"],
        importance=Decimal("0.8"),
        status="active",
        access_count=0,
        last_accessed_at=None,
        created_at=now,
        updated_at=now,
        deleted_at=None,
    )


def test_renders_short_and_long_term_context() -> None:
    now = datetime.now(UTC)
    user_id = uuid4()
    conversation_id = uuid4()

    summary = ConversationSummary(
        id=uuid4(),
        conversation_id=conversation_id,
        summary="讨论量子计算科普文章，读者为大学生。",
        covered_message_id=None,
        message_count=10,
        created_at=now,
        updated_at=now,
    )

    message = Message(
        id=uuid4(),
        conversation_id=conversation_id,
        role="user",
        content="先讲清楚量子比特是什么。",
        created_at=now,
    )

    memory = make_memory(user_id, conversation_id, message.id)

    context = memory_service.render_memory_context(
        summary,
        [message],
        [memory],
    )

    assert "## 对话摘要" in context
    assert "## 短期记忆（最近对话）" in context
    assert "用户: 先讲清楚量子比特是什么。" in context
    assert "## 长期记忆" in context
    assert "[偏好] 先给结论，再展开原因。" in context


class FakeScalarsResult:
    def __init__(self, items):
        self.items = items

    def all(self):
        return self.items


@pytest.mark.asyncio
async def test_long_term_memory_query_is_user_scoped():
    user_id = uuid4()
    conversation_id = uuid4()
    memory = make_memory(user_id, conversation_id)

    class FakeDB:
        statement = None

        async def scalars(self, statement):
            self.statement = statement
            return FakeScalarsResult([memory])

    db = FakeDB()

    result = await memory_service.load_long_term_memories(
        db,
        user_id,
        limit=8,
    )

    assert result == [memory]

    where_clause = str(db.statement.whereclause)

    assert "agent_memories.user_id" in where_clause
    assert "agent_memories.status" in where_clause
    assert "agent_memories.conversation_id" not in where_clause


@pytest.mark.asyncio
async def test_long_term_memory_shared_across_conversations(monkeypatch):
    user_id = uuid4()
    conversation_a = uuid4()
    conversation_b = uuid4()
    memory = make_memory(user_id, conversation_a)

    calls = []

    class FakeDB:
        async def scalar(self, statement):
            return None

    async def fake_short_term(db, conversation_id, limit=12):
        return []

    async def fake_long_term(db, received_user_id, query=None, limit=8):
        calls.append((received_user_id, limit))
        return [memory]

    monkeypatch.setattr(
        memory_service,
        "load_short_term_messages",
        fake_short_term,
    )
    monkeypatch.setattr(
        memory_service,
        "load_long_term_memories",
        fake_long_term,
    )

    db = FakeDB()

    bundle_a = await memory_service.build_memory_bundle(
        db,
        user_id,
        conversation_a,
    )

    bundle_b = await memory_service.build_memory_bundle(
        db,
        user_id,
        conversation_b,
    )

    assert bundle_a.long_term_memories == [memory]
    assert bundle_b.long_term_memories == [memory]
    assert len(calls) == 2
    assert all(call[0] == user_id for call in calls)


@pytest.mark.asyncio
async def test_clear_conversation_memory_preserves_long_term_memories():
    user_id = uuid4()
    conversation_id = uuid4()
    now = datetime.now(UTC)

    summary = ConversationSummary(
        id=uuid4(),
        conversation_id=conversation_id,
        summary="测试摘要",
        covered_message_id=None,
        message_count=10,
        created_at=now,
        updated_at=now,
    )

    class FakeDB:
        deleted = None
        committed = False

        async def scalar(self, statement):
            return summary

        async def delete(self, obj):
            self.deleted = obj

        async def commit(self):
            self.committed = True

    db = FakeDB()

    await memory_service.clear_conversation_memory(
        db,
        user_id,
        conversation_id,
    )

    assert db.deleted is summary
    assert db.committed is True


@pytest.fixture
def client():
    user_id = uuid4()

    async def override_db():
        yield object()

    async def allow_csrf():
        return None

    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[current_identity] = lambda: SimpleNamespace(
        user=SimpleNamespace(id=user_id)
    )
    app.dependency_overrides[require_csrf] = allow_csrf

    transport = httpx.ASGITransport(app=app)
    client = httpx.AsyncClient(
        transport=transport,
        base_url="http://testserver",
    )

    yield client, user_id

    app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_conversation_memory_endpoint(client, monkeypatch):
    http_client, user_id = client
    conversation_id = uuid4()
    now = datetime.now(UTC)

    message = Message(
        id=uuid4(),
        conversation_id=conversation_id,
        role="user",
        content="请记住：我偏好先给结论。",
        created_at=now,
    )

    memory = make_memory(user_id, conversation_id, message.id)
    memory.content = "我偏好先给结论。"

    async def fake_require(*args, **kwargs):
        return object()

    async def fake_bundle(*args, **kwargs):
        return memory_service.MemoryBundle(
            None,
            [message],
            [memory],
            "记忆上下文",
        )

    monkeypatch.setattr(
        conversation_routes,
        "require_conversation",
        fake_require,
    )
    monkeypatch.setattr(
        memory_service,
        "build_memory_bundle",
        fake_bundle,
    )

    response = await http_client.get(
        f"/api/v1/conversations/{conversation_id}/memory"
    )

    assert response.status_code == 200

    body = response.json()

    assert body["conversation_id"] == str(conversation_id)
    assert body["short_term_messages"][0]["content"] == (
        "请记住：我偏好先给结论。"
    )
    assert body["long_term_memories"][0]["memory_type"] == "preference"
    assert body["context"] == "记忆上下文"


@pytest.mark.asyncio
async def test_delete_user_long_term_memory(client, monkeypatch):
    http_client, user_id = client
    memory_id = uuid4()
    calls = []

    async def fake_delete(db, received_user_id, received_memory_id):
        calls.append((received_user_id, received_memory_id))

    monkeypatch.setattr(
        memory_service,
        "delete_long_term_memory",
        fake_delete,
    )

    response = await http_client.delete(
        f"/api/v1/conversations/memory/long-term/{memory_id}"
    )

    assert response.status_code == 204
    assert calls == [(user_id, memory_id)]


@pytest.mark.asyncio
async def test_clear_user_long_term_memories(client, monkeypatch):
    http_client, user_id = client
    calls = []

    async def fake_clear(db, received_user_id):
        calls.append(received_user_id)
        return 3

    monkeypatch.setattr(
        memory_service,
        "clear_user_long_term_memories",
        fake_clear,
    )

    response = await http_client.delete(
        "/api/v1/conversations/memory/long-term"
    )

    assert response.status_code == 204
    assert calls == [user_id]


@pytest.mark.asyncio
async def test_legacy_delete_endpoint_still_works(client, monkeypatch):
    http_client, user_id = client
    conversation_id = uuid4()
    memory_id = uuid4()
    calls = []

    async def fake_require(db, received_conversation_id, received_user_id):
        calls.append(("require", received_user_id, received_conversation_id))
        return object()

    async def fake_delete(db, received_user_id, received_memory_id):
        calls.append(("delete", received_user_id, received_memory_id))

    monkeypatch.setattr(
        conversation_routes,
        "require_conversation",
        fake_require,
    )
    monkeypatch.setattr(
        memory_service,
        "delete_long_term_memory",
        fake_delete,
    )

    response = await http_client.delete(
        f"/api/v1/conversations/{conversation_id}"
        f"/memory/long-term/{memory_id}"
    )

    assert response.status_code == 204
    assert calls == [
        ("require", user_id, conversation_id),
        ("delete", user_id, memory_id),
    ]


@pytest.mark.asyncio
async def test_clear_conversation_memory_endpoint(client, monkeypatch):
    http_client, user_id = client
    conversation_id = uuid4()
    calls = []

    async def fake_require(db, received_conversation_id, received_user_id):
        return object()

    async def fake_clear(db, received_user_id, received_conversation_id):
        calls.append((received_user_id, received_conversation_id))
        return 0

    monkeypatch.setattr(
        conversation_routes,
        "require_conversation",
        fake_require,
    )
    monkeypatch.setattr(
        memory_service,
        "clear_conversation_memory",
        fake_clear,
    )

    response = await http_client.delete(
        f"/api/v1/conversations/{conversation_id}/memory"
    )

    assert response.status_code == 204
    assert calls == [(user_id, conversation_id)]
