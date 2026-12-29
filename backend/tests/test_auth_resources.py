import os
from collections.abc import AsyncIterator
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import httpx
import pytest
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool
from sqlalchemy.schema import CreateSchema, DropSchema

from app.api.routes import sources
from app.core.config import settings
from app.core.csrf import create_csrf
from app.core.security import generate_token, token_digest
from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models import AuthSession, Conversation, Message, User
from app.services import source_storage

ORIGIN = "http://localhost:5173"


@pytest.fixture
async def resource_database():
    url = os.environ.get("CREATORMIND_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Resource authorization requires explicit CREATORMIND_TEST_DATABASE_URL")
    if not url.startswith("postgresql+asyncpg://"):
        pytest.fail("Resource authorization tests require PostgreSQL/asyncpg")
    schema = "auth_resources_" + uuid4().hex
    engine = create_async_engine(
        url,
        poolclass=NullPool,
        hide_parameters=True,
        connect_args={"server_settings": {"search_path": f"{schema},public"}},
    )
    sessions = async_sessionmaker(engine, expire_on_commit=False)
    created = False
    try:
        async with engine.begin() as conn:
            await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
            await conn.execute(CreateSchema(schema))
            created = True
            await conn.run_sync(
                lambda connection: Base.metadata.create_all(connection, checkfirst=False)
            )

        async def isolated_db() -> AsyncIterator:
            async with sessions() as db:
                yield db

        previous = app.dependency_overrides.get(get_db)
        app.dependency_overrides[get_db] = isolated_db
        try:
            yield sessions
        finally:
            if previous is None:
                app.dependency_overrides.pop(get_db, None)
            else:
                app.dependency_overrides[get_db] = previous
    finally:
        if created:
            async with engine.begin() as conn:
                await conn.execute(DropSchema(schema, cascade=True))
        await engine.dispose()


async def seed_user(sessions, username: str):
    token = generate_token()
    async with sessions() as db, db.begin():
        user = User(username=username, password_hash="not-used-by-resource-tests")
        db.add(user)
        await db.flush()
        db.add(
            AuthSession(
                user_id=user.id,
                token_hash=token_digest(token),
                auth_version=1,
                expires_at=datetime.now(UTC) + timedelta(hours=1),
            )
        )
    return user, token


def client_for(token: str) -> httpx.AsyncClient:
    csrf, _ = create_csrf(token)
    return httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://localhost",
        cookies={settings.session_cookie_name: token, settings.csrf_cookie_name: csrf},
        headers={"Origin": ORIGIN, "X-CSRF-Token": csrf},
    )


@pytest.fixture(params=["memory", "s3"])
def material_storage(request, monkeypatch):
    monkeypatch.setattr(sources, "enqueue_index", lambda source: None)
    if request.param == "memory":
        objects = {}

        def put_object(source, file):
            objects[source.object_key] = file.read()

        monkeypatch.setattr(sources, "put_source_object", put_object)
        monkeypatch.setattr(source_storage, "_read_object", objects.__getitem__)
        yield
        return

    endpoint = os.environ.get("CREATORMIND_TEST_S3_ENDPOINT_URL")
    if not endpoint:
        pytest.skip("Set CREATORMIND_TEST_S3_ENDPOINT_URL to run the MinIO integration test")
    access_key = os.environ.get("CREATORMIND_TEST_S3_ACCESS_KEY")
    secret_key = os.environ.get("CREATORMIND_TEST_S3_SECRET_KEY")
    if not access_key or not secret_key:
        pytest.fail("The MinIO integration test requires explicit test access and secret keys")

    bucket = "creatormind-test-" + uuid4().hex
    monkeypatch.setattr(settings, "environment", "development")
    monkeypatch.setattr(settings, "s3_endpoint_url", endpoint)
    monkeypatch.setattr(settings, "s3_access_key", access_key)
    monkeypatch.setattr(settings, "s3_secret_key", secret_key)
    monkeypatch.setattr(settings, "s3_bucket", bucket)

    source_storage._s3.cache_clear()
    client = source_storage._s3()
    try:
        yield
    finally:
        try:
            objects = client.list_objects_v2(Bucket=bucket).get("Contents", [])
        except client.exceptions.NoSuchBucket:
            pass
        else:
            for item in objects:
                client.delete_object(Bucket=bucket, Key=item["Key"])
            client.delete_bucket(Bucket=bucket)
        finally:
            client.close()
            source_storage._s3.cache_clear()


@pytest.mark.usefixtures("material_storage")
async def test_materials_are_private_to_the_uploading_user(resource_database) -> None:
    sessions = resource_database
    alice, alice_token = await seed_user(sessions, "alice")
    bob, bob_token = await seed_user(sessions, "bob")
    payload = b"Private material"
    async with client_for(alice_token) as a, client_for(bob_token) as b:
        path = "/api/v1/sources"
        files = {"file": ("notes.txt", payload, "text/plain")}
        rejected = await a.post(path, files=files, headers={"X-CSRF-Token": "invalid"})
        assert rejected.json()["code"] == "CSRF_INVALID"

        created = await a.post(path, files=files)
        assert created.status_code == 201
        assert created.headers["cache-control"] == "no-store"
        asset = created.json()
        assert (await a.get(path)).json() == [asset]
        assert (await a.get(f"{path}/count")).json() == {"total": 1}
        assert (await b.get(path)).json() == []
        assert (await b.get(f"{path}/count")).json() == {"total": 0}
        assert (await b.get(f"{path}/{asset['id']}")).status_code == 404

        async with sessions() as db:
            asset_id = UUID(asset["id"])
            result = await source_storage.read_source_file(db, asset_id, user_id=alice.id)
            assert result is not None
            assert result[1] == payload
            assert await source_storage.read_source_file(db, asset_id, user_id=bob.id) is None


async def test_all_resource_operations_enforce_owner(resource_database) -> None:
    sessions = resource_database
    alice, alice_token = await seed_user(sessions, "alice")
    _, bob_token = await seed_user(sessions, "bob")
    async with client_for(alice_token) as a, client_for(bob_token) as b:
        created = await a.post("/api/v1/conversations", json={"title": "Alice private"})
        assert created.status_code == 201
        conversation_id = created.json()["id"]
        path = f"/api/v1/conversations/{conversation_id}"
        saved = await a.post(path + "/messages", json={"content": "Private message"})
        assert saved.status_code == 201
        assert saved.json()["role"] == "user"
        assert (await a.get(path)).status_code == 200
        assert (await b.get("/api/v1/conversations")).json() == []
        for response in (
            await b.get(path),
            await b.patch(path, json={"title": "stolen"}),
            await b.delete(path),
            await b.get(path + "/messages"),
            await b.post(path + "/messages", json={"content": "intrusion"}),
        ):
            assert response.status_code == 404
            assert response.json()["code"] == "RESOURCE_NOT_FOUND"
        assert (await a.get(path + "/messages")).json()[0]["content"] == "Private message"
        assert (await a.patch(path, json={"title": "renamed"})).status_code == 200
        async with sessions() as db:
            stored = await db.get(Conversation, UUID(conversation_id))
            assert stored.user_id == alice.id
        assert (await a.delete(path)).status_code == 204
        async with sessions() as db:
            assert await db.get(Conversation, UUID(conversation_id)) is None
            assert (
                await db.scalar(
                    select(Message).where(Message.conversation_id == UUID(conversation_id))
                )
                is None
            )


async def test_public_writes_reject_spoofed_owner_and_message_roles(resource_database) -> None:
    sessions = resource_database
    _, token = await seed_user(sessions, "alice")
    bob, _ = await seed_user(sessions, "bob")
    async with client_for(token) as client:
        response = await client.post(
            "/api/v1/conversations", json={"title": "bad", "user_id": str(bob.id)}
        )
        assert response.status_code == 422
        conversation = (await client.post("/api/v1/conversations", json={})).json()
        path = f"/api/v1/conversations/{conversation['id']}"
        assert (
            await client.patch(path, json={"title": "bad", "user_id": str(bob.id)})
        ).status_code == 422
        for role in ("system", "assistant"):
            response = await client.post(path + "/messages", json={"role": role, "content": "fake"})
            assert response.status_code == 422
        assert (await client.get(path + "/messages")).json() == []


async def test_research_only_returns_selected_owned_evidence(resource_database):
    from app.agents.research import research, verify_draft
    from app.models.source import Source, SourceChunk
    from app.schemas.source import SearchRequest

    owner, token = await seed_user(resource_database, "researcher")
    other, other_token = await seed_user(resource_database, "another")
    fact = "青禾图书馆于2024年开放。"
    async with resource_database() as db:
        ids = []
        for user in (owner, owner, other):
            source = Source(
                user_id=user.id,
                title="年报",
                filename="report.txt",
                content_type="text/plain",
                size_bytes=len(fact.encode()),
                object_key=str(uuid4()),
                status="ready",
            )
            db.add(source)
            await db.flush()
            ids.append(source.id)
            db.add(
                SourceChunk(
                    source_id=source.id,
                    user_id=user.id,
                    ordinal=0,
                    content=fact,
                    page_number=3,
                    start_offset=0,
                    end_offset=len(fact),
                    source_version=1,
                    embedding_model="fixture",
                    embedding=[0.1] * 768,
                )
            )
        await db.flush()
        request = SearchRequest(
            query="青禾图书馆", mode="keyword", source_ids=[ids[0], ids[2]], include_shared=False
        )
        result = await research(db, owner.id, request)
        assert [row["source_id"] for row in result.sources] == [str(ids[0])]
        assert result.sources[0]["page_number"] == 3
        assert verify_draft(fact, result.sources).status == "verified"
        for scope in ([], [ids[2]]):
            request.source_ids = scope
            assert (await research(db, owner.id, request)).status == "no_results"
        await db.commit()

    path = "/api/v1/sources/verify"
    chunk = result.sources[0]["chunk_id"]
    body = {"text": fact + "[1]", "chunk_ids": [chunk]}
    async with client_for(token) as client:
        response = await client.post(path, json=body)
        assert response.status_code == 200
        assert response.json()["status"] == "verified"
        for extra in ({"excerpt": fact}, {"chunk_ids": [chunk, chunk]}, {"text": " "}):
            assert (await client.post(path, json=body | extra)).status_code == 422
        stale = body | {"chunk_ids": [str(uuid4()), chunk]}
        assert (await client.post(path, json=stale)).status_code == 409
    async with client_for(other_token) as client:
        assert (await client.post(path, json=body)).status_code == 409


async def test_account_lifecycle(resource_database, monkeypatch):
    from unittest.mock import AsyncMock

    from app.api.routes import accounts
    from app.services import auth_rate_limit

    monkeypatch.setattr(accounts, "check_login", AsyncMock())
    monkeypatch.setattr(auth_rate_limit, "check_login", AsyncMock())
    monkeypatch.setattr(auth_rate_limit, "record_success", AsyncMock())
    admin, token = await seed_user(resource_database, "owner")
    async with resource_database() as db, db.begin():
        (await db.get(User, admin.id)).role = "admin"
    data = {"username": "NewUser", "password": "test-only-valid-password1!"}
    path = "/api/v1/admin/users"
    register = "/api/v1/auth/register"
    async with client_for(token) as root:
        assert (await root.post(register, json=data | {"role": "admin"})).status_code == 422
        created = await root.post(register, json=data)
        assert created.status_code == 201
        assert created.json()["role"] == "user"
        assert (await root.post(register, json=data)).status_code == 409
        url = path + "/" + created.json()["id"]
        assert (await root.post(path, json=data | {"username": "another"})).status_code == 201
        assert len((await root.get(path)).json()) == 3
        async with client_for(generate_token()) as user:
            login = await user.post("/api/v1/auth/login", json=data)
            assert login.status_code == 200
            assert (await user.get(path)).status_code == 403
            assert (await root.patch(url, json={"is_active": False})).status_code == 200
            assert (await user.get("/api/v1/auth/me")).status_code == 401
            assert (await root.patch(url, json={"is_active": True})).status_code == 200
            assert (await user.get("/api/v1/auth/me")).status_code == 401
            assert (
                await root.patch(url, json={"password": "another-long-password1!"})
            ).status_code == 200


async def test_job_lifecycle(resource_database, monkeypatch):
    import asyncio
    from unittest.mock import Mock

    from app.api.routes import jobs, workflow
    from app.services.creation_jobs import execute_job

    _, token = await seed_user(resource_database, "author")
    _, other = await seed_user(resource_database, "visitor")
    send = Mock()
    monkeypatch.setattr(jobs.create_article, "apply_async", send)
    path = "/api/v1/workflow/jobs"
    headers = {"Idempotency-Key": str(uuid4())}
    data = {"topic": "青禾图书馆"}
    async with client_for(token) as client, client_for(other) as stranger:
        a, b = await asyncio.gather(
            *(client.post(path, json=data, headers=headers) for _ in range(2))
        )
        assert a.status_code == b.status_code == 202
        assert a.json()["id"] == b.json()["id"]
        send.assert_called_once()
        job_id = a.json()["id"]
        url = path + "/" + job_id
        assert (await stranger.get(url)).status_code == 404
        assert (await stranger.get(path)).json() == []
        assert (await stranger.post(url + "/retry?attempt=1")).status_code == 404
        assert (await stranger.post(path, json=data, headers=headers)).json()["id"] != job_id
        assert (
            await client.post(path, json={"topic": "不同主题"}, headers=headers)
        ).status_code == 409
        writer = Mock(side_effect=RuntimeError("secret"))
        monkeypatch.setattr(workflow, "write_draft", writer)
        async with resource_database() as db:
            await execute_job(db, UUID(job_id), 1)
        failed = (await client.get(url)).json()
        assert failed["status"] == "failed" and "secret" not in failed["error_message"]
        assert (await client.post(url + "/retry?attempt=1")).status_code == 202
        assert (await client.post(url + "/retry?attempt=1")).status_code == 409
        writer.side_effect = None
        writer.return_value = {"draft": "青禾图书馆已开放。"}
        for attempt in (1, 2, 2):
            async with resource_database() as db:
                await execute_job(db, UUID(job_id), attempt)
        result = (await client.get(url)).json()
        assert result["status"] == "completed" and result["draft"] == "青禾图书馆已开放。"
        assert writer.call_count == 2
        assert len((await client.get(path)).json()) == 1


async def test_queue_failure_and_stale_attempt(resource_database, monkeypatch):
    from unittest.mock import Mock

    from app.api.routes import jobs
    from app.models import CreationJob

    _, token = await seed_user(resource_database, "queuecheck")
    send = Mock(side_effect=ConnectionError("private details"))
    monkeypatch.setattr(jobs.create_article, "apply_async", send)
    path = "/api/v1/workflow/jobs"
    async with client_for(token) as client:
        result = await client.post(
            path, json={"topic": "网络中断"}, headers={"Idempotency-Key": str(uuid4())}
        )
        assert result.json()["status"] == "failed"
        assert "private details" not in result.text
        url = path + "/" + result.json()["id"]
        send.side_effect = None
        assert (await client.post(url + "/retry?attempt=1")).json()["status"] == "queued"
        async with resource_database() as db, db.begin():
            job = await db.get(CreationJob, UUID(result.json()["id"]))
            job.updated_at = datetime.now(UTC) - timedelta(hours=2)
        expired = (await client.get(url)).json()
        assert expired["status"] == "failed" and "超时" in expired["error_message"]
        assert expired["attempt"] == 2


async def test_cancel_only_owned_queued_attempt(resource_database, monkeypatch):
    from unittest.mock import AsyncMock, Mock

    from app.api.routes import jobs
    from app.services import creation_jobs

    _, token = await seed_user(resource_database, "author")
    _, other = await seed_user(resource_database, "visitor")
    monkeypatch.setattr(jobs.create_article, "apply_async", Mock())
    generate = AsyncMock()
    monkeypatch.setattr(creation_jobs, "run_creation", generate)
    path = "/api/v1/workflow/jobs"
    async with client_for(token) as client, client_for(other) as stranger:
        result = await client.post(
            path, json={"topic": "撤销测试"}, headers={"Idempotency-Key": str(uuid4())}
        )
        job_id = result.json()["id"]
        url = f"{path}/{job_id}/cancel?attempt="
        assert (await stranger.post(url + "1")).status_code == 404
        assert (await client.post(url + "2")).status_code == 409
        for _ in range(2):
            assert (await client.post(url + "1")).json()["status"] == "cancelled"
        async with resource_database() as db:
            await creation_jobs.execute_job(db, UUID(job_id), 1)
        generate.assert_not_awaited()
        assert (await client.get(path)).json()[0]["status"] == "cancelled"


async def test_admin_audit_and_paginated_accounts(resource_database, monkeypatch):
    from unittest.mock import AsyncMock

    from app.services import auth_rate_limit

    monkeypatch.setattr(auth_rate_limit, "check_login", AsyncMock())
    monkeypatch.setattr(auth_rate_limit, "record_success", AsyncMock())
    monkeypatch.setattr(auth_rate_limit, "record_failure", AsyncMock())
    admin_user, admin_token = await seed_user(resource_database, "audit_admin")
    _, ordinary_token = await seed_user(resource_database, "audit_reader")
    async with resource_database() as db, db.begin():
        (await db.get(User, admin_user.id)).role = "admin"
    async with client_for(admin_token) as root, client_for(ordinary_token) as user:
        assert (await user.get("/api/v1/admin/audit-events")).status_code == 403
        assert (await user.get("/api/v1/admin/users-page")).status_code == 403
        for i in range(11):
            response = await root.post(
                "/api/v1/admin/users", json={"username": f"member{i:02d}", "password": "Test123!"}
            )
            assert response.status_code == 201
        first = (await root.get("/api/v1/admin/users-page?q=member&page=1")).json()
        second = (await root.get("/api/v1/admin/users-page?q=member&page=2")).json()
        assert first["total"] == 11 and len(first["items"]) == 10 and len(second["items"]) == 1
        assert not {r["id"] for r in first["items"]} & {r["id"] for r in second["items"]}
        target = first["items"][0]
        assert (
            await root.patch("/api/v1/admin/users/" + target["id"], json={"is_active": False})
        ).status_code == 200
        events = (await root.get("/api/v1/admin/audit-events?category=admin")).json()
        assert events["total"] == 12
        assert any(
            e["action"] == "disable" and e["target"] == target["username"] for e in events["items"]
        )
        assert "Test123!" not in str(events)
        async with client_for(generate_token()) as visitor:
            assert (
                await visitor.post(
                    "/api/v1/auth/login", json={"username": target["username"], "password": "wrong"}
                )
            ).status_code == 401
        logins = (await root.get("/api/v1/admin/audit-events?category=login")).json()
        assert any(
            e["result"] == "failed" and e["actor"] == target["username"] for e in logins["items"]
        )
        assert "wrong" not in str(logins)


async def test_history_filters_owner_topic_status_and_window(resource_database):
    from app.models import CreationJob

    owner, token = await seed_user(resource_database, "reader")
    other, _ = await seed_user(resource_database, "other")
    async with resource_database() as db, db.begin():
        for uid, topic, status in (
            (owner.id, "50%增长", "queued"),
            (owner.id, "50%增长", "running"),
            (owner.id, "500增长", "queued"),
            (owner.id, "50%增长", "completed"),
            (other.id, "50%增长", "queued"),
        ):
            db.add(
                CreationJob(
                    user_id=uid,
                    request_id=uuid4(),
                    payload={"topic": topic},
                    status=status,
                    result={"draft": "正文"} if status == "completed" else None,
                )
            )
    async with client_for(token) as client:
        path = "/api/v1/workflow/jobs"
        params = {"status": "active", "q": "50%"}
        rows = (await client.get(path, params=params)).json()
        assert len(rows) == 2
        assert {r["status"] for r in rows} == {"queued", "running"}
        params.update(limit=1, offset=1)
        assert (await client.get(path, params=params)).json() == rows[1:]
        done = (await client.get(path + "?status=completed")).json()
        assert len(done) == 1 and done[0]["has_draft"] and "draft" not in done[0]
        assert (await client.get(path + "?status=invalid")).status_code == 422
