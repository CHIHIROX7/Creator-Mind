import asyncio
from datetime import UTC, datetime, timedelta
from uuid import UUID

import pytest
from sqlalchemy import func, select
from test_auth_resources import client_for, seed_user
from test_auth_resources import resource_database as resource_database

from app.api.routes import sources
from app.core.config import settings
from app.models.source import Source, SourceChunk
from app.retrieval.embedding import EmbeddingClient, EmbeddingError
from app.retrieval.parser import TextPage
from app.services import source_index, source_storage
from app.services.source_index import _embedding_text, _extract_chunks, index_next_source

ENDPOINT = "/api/v1/sources"


def test_long_material_uses_short_embedding_inputs() -> None:
    text = f"# {'章节' * 80}\n" + "山地社区收到暴雨预警后按指引疏散。\n" * 80
    filename = f"{'社区预案' * 40}.md"
    chunks = _extract_chunks(text.encode(), filename)

    assert len(chunks) > 1
    assert all(len(chunk.content) <= 320 for chunk in chunks)
    assert all(len(_embedding_text(filename, chunk)) <= 484 for chunk in chunks)


@pytest.fixture
def index_dependencies(monkeypatch):
    objects: dict[str, bytes] = {}

    def put(source, file):
        objects[source.object_key] = file.read()

    monkeypatch.setattr(sources, "put_source_object", put)
    monkeypatch.setattr(source_storage, "_read_object", objects.__getitem__)
    monkeypatch.setattr(settings, "embedding_model", "fixture-embedding")


def fixed_vectors(texts: list[str]) -> list[list[float]]:
    return [[1.0] + [0.0] * 767 for _ in texts]


@pytest.mark.usefixtures("index_dependencies")
async def test_indexed_material_can_be_searched_only_by_its_owner(
    resource_database, monkeypatch
) -> None:
    embedding_started = asyncio.Event()
    resume_embedding = asyncio.Event()

    async def embed(_client, texts: list[str]) -> list[list[float]]:
        embedding_started.set()
        await resume_embedding.wait()
        return fixed_vectors(texts)

    monkeypatch.setattr(EmbeddingClient, "embed", embed)
    sessions = resource_database
    _, alice_token = await seed_user(sessions, "alice")
    _, bob_token = await seed_user(sessions, "bob")
    text = "The oriole document contains a private project milestone."
    async with client_for(alice_token) as alice, client_for(bob_token) as bob:
        upload = await alice.post(ENDPOINT, files={"file": ("oriole.txt", text, "text/plain")})
        assert upload.status_code == 201
        asset = upload.json()
        asset_id = UUID(asset["id"])
        assert asset["index_status"] == "pending"

        async with sessions() as worker, sessions() as other_worker:
            indexing = asyncio.create_task(index_next_source(worker))
            try:
                await asyncio.wait_for(embedding_started.wait(), timeout=5)
                assert not await asyncio.wait_for(index_next_source(other_worker), timeout=5)
            finally:
                resume_embedding.set()
                assert await indexing
        async with sessions() as db:
            assert not await index_next_source(db)
            count = await db.scalar(
                select(func.count())
                .select_from(SourceChunk)
                .where(SourceChunk.source_id == asset_id)
            )
            assert count == 1

        detail = await alice.get(f"{ENDPOINT}/{asset_id}")
        assert detail.json()["index_status"] == "ready"
        search = {"query": "Which milestone is in the document?"}
        match = await alice.post(f"{ENDPOINT}/search", json=search)
        assert match.status_code == 200
        (evidence,) = match.json()["evidence"]
        assert evidence["source_id"] == str(asset_id)
        assert evidence["filename"] == "oriole.txt"
        assert evidence["excerpt"] == text
        assert evidence["score"] == pytest.approx(1.0)

        unauthorized = await bob.post(f"{ENDPOINT}/search", json=search)
        assert unauthorized.status_code == 200
        assert unauthorized.json()["evidence"] == []


@pytest.mark.usefixtures("index_dependencies")
async def test_unparseable_material_fails_and_only_owner_can_request_reindex(
    resource_database, monkeypatch
) -> None:
    async def embed(_client, _texts):
        pytest.fail("Unparseable input must never be sent to the embedding service")

    monkeypatch.setattr(EmbeddingClient, "embed", embed)
    sessions = resource_database
    _, alice_token = await seed_user(sessions, "alice")
    _, bob_token = await seed_user(sessions, "bob")
    async with client_for(alice_token) as alice, client_for(bob_token) as bob:
        upload = await alice.post(ENDPOINT, files={"file": ("blank.md", b"   \n", "text/markdown")})
        assert upload.status_code == 201
        asset_id = upload.json()["id"]
        async with sessions() as db:
            assert await index_next_source(db)
        material_path = f"{ENDPOINT}/{asset_id}"
        failed = (await alice.get(material_path)).json()
        assert failed["index_status"] == "failed"
        assert failed["index_error"]
        denied = await bob.post(f"{material_path}/index")
        assert denied.status_code == 404
        assert (await alice.get(material_path)).json()["index_status"] == "failed"

        requeued = await alice.post(f"{material_path}/index")
        assert requeued.is_success
        assert requeued.json()["index_status"] == "pending"


@pytest.mark.usefixtures("index_dependencies")
async def test_invalid_extracted_text_does_not_block_following_material(
    resource_database, monkeypatch
) -> None:
    def parse(_data, filename):
        if filename == "invalid-output.txt":
            return [TextPage("Invalid output" + chr(0))]
        return [TextPage("A valid source.")]

    embedded: list[str] = []

    async def embed(_client, texts: list[str]) -> list[list[float]]:
        embedded.extend(texts)
        return fixed_vectors(texts)

    monkeypatch.setattr(source_index, "parse_source", parse)
    monkeypatch.setattr(EmbeddingClient, "embed", embed)
    sessions = resource_database
    _, token = await seed_user(sessions, "alice")
    async with client_for(token) as client:
        first = await client.post(
            ENDPOINT, files={"file": ("invalid-output.txt", b"First source.", "text/plain")}
        )
        second = await client.post(
            ENDPOINT, files={"file": ("following.txt", b"Second source.", "text/plain")}
        )
        assert first.status_code == second.status_code == 201

        async with sessions() as db:
            assert await index_next_source(db)
            failed = (await client.get(f"{ENDPOINT}/{first.json()['id']}")).json()
            assert failed["index_status"] == "failed"
            assert failed["index_error"] == "提取文字包含无效字符"
            assert not embedded

            assert await index_next_source(db)
            ready = (await client.get(f"{ENDPOINT}/{second.json()['id']}")).json()
            assert ready["index_status"] == "ready"
            assert len(embedded) == 1
            assert not await index_next_source(db)


@pytest.mark.usefixtures("index_dependencies")
async def test_transient_embedding_error_retries_without_reupload(
    resource_database, monkeypatch
) -> None:
    calls = 0

    async def embed(_client, texts: list[str]) -> list[list[float]]:
        nonlocal calls
        calls += 1
        if calls == 1:
            raise EmbeddingError("embedding endpoint unavailable")
        return fixed_vectors(texts)

    monkeypatch.setattr(EmbeddingClient, "embed", embed)
    sessions = resource_database
    _, token = await seed_user(sessions, "alice")
    async with client_for(token) as client:
        upload = await client.post(
            ENDPOINT, files={"file": ("retry.txt", b"A reusable source.", "text/plain")}
        )
        assert upload.status_code == 201
        asset_id = UUID(upload.json()["id"])

        async with sessions() as db:
            assert await index_next_source(db)
        async with sessions() as db:
            assert not await index_next_source(db)
            source = await db.get(Source, asset_id)
            assert source.index_status == "pending"
            assert source.index_attempts == 1
            assert source.next_index_at > datetime.now(UTC)
            source.next_index_at = datetime.now(UTC) - timedelta(seconds=1)
            await db.commit()
        async with sessions() as db:
            assert await index_next_source(db)
        detail = await client.get(f"{ENDPOINT}/{asset_id}")
        assert detail.json()["index_status"] == "ready"
        assert calls == 2
