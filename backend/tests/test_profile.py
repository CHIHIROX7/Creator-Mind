import base64
from io import BytesIO
from uuid import uuid4

import pytest
from PIL import Image
from test_auth_resources import client_for, seed_user
from test_auth_resources import resource_database as resource_database

from app.core.errors import ApiError
from app.models import CreationJob, Source, User
from app.services import profile


def test_avatar_normalizes_image_and_rejects_invalid_content():
    image = BytesIO()
    Image.new("RGB", (500, 300), "green").save(image, "PNG")
    result = profile.avatar_data(image.getvalue())
    assert result.startswith("data:image/jpeg;base64,")
    with Image.open(BytesIO(base64.b64decode(result.split(",")[1]))) as normalized:
        assert normalized.size == (256, 256)
    with pytest.raises(ApiError):
        profile.avatar_data(b"<svg>invalid</svg>")
    with pytest.raises(ApiError):
        profile.avatar_data(b"x" * (2 * 1024 * 1024 + 1))


@pytest.fixture
async def password_checks(monkeypatch):
    async def noop(*args):
        pass

    async def verify(encoded, password):
        return password == "correct-test-password"

    monkeypatch.setattr(profile, "verify_password", verify)
    monkeypatch.setattr(profile.auth_rate_limit, "check_password_attempt", noop)
    monkeypatch.setattr(profile.auth_rate_limit, "record_failure", noop)
    monkeypatch.setattr(profile.auth_rate_limit, "record_success", noop)


async def test_profile_and_avatar_persist_and_are_private(resource_database):
    _, token = await seed_user(resource_database, "profile_owner")
    image = BytesIO()
    Image.new("RGB", (100, 100), "green").save(image, "PNG")
    async with client_for(token) as client:
        result = await client.patch("/api/v1/auth/profile", json={"display_name": "青禾"})
        assert result.status_code == 200
        assert result.json()["display_name"] == "青禾"
        result = await client.post(
            "/api/v1/auth/avatar", files={"file": ("avatar.png", image.getvalue(), "image/png")}
        )
        assert result.status_code == 200
        assert result.json()["avatar_data"].startswith("data:image/jpeg;base64,")
        assert (await client.get("/api/v1/auth/me")).json()["user"]["display_name"] == "青禾"
        assert (await client.delete("/api/v1/auth/avatar")).json()["avatar_data"] is None
        assert (
            await client.patch(
                "/api/v1/auth/profile",
                json={"display_name": "blocked"},
                headers={"X-CSRF-Token": "invalid"},
            )
        ).status_code == 403


async def test_close_account_checks_password_and_removes_only_owner(
    resource_database, password_checks
):
    owner, token = await seed_user(resource_database, "close_owner")
    other, other_token = await seed_user(resource_database, "close_other")
    async with resource_database() as db, db.begin():
        jobs = [
            CreationJob(user_id=u.id, request_id=uuid4(), payload={"topic": "草稿"})
            for u in (owner, other)
        ]
        db.add_all(jobs)
    async with client_for(token) as client:
        body = {"current_password": "wrong", "confirmation": "注销账号"}
        assert (await client.post("/api/v1/auth/close-account", json=body)).status_code == 400
        body["current_password"] = "correct-test-password"
        assert (
            await client.post("/api/v1/works", json={"title": "private", "content": "private"})
        ).status_code == 201
        assert (
            await client.post(
                "/api/v1/auth/close-account", json=body, headers={"X-CSRF-Token": "invalid"}
            )
        ).status_code == 403
        async with resource_database() as db:
            file = Source(
                user_id=owner.id,
                title="test file",
                filename="test.txt",
                content_type="text/plain",
                kind="fact",
                status="pending",
                version=1,
                size_bytes=4,
                object_key="test-not-stored",
                sha256="0" * 64,
            )
            db.add(file)
            await db.commit()
            file_id = file.id
        blocked = await client.post("/api/v1/auth/close-account", json=body)
        assert blocked.status_code == 409 and blocked.json()["code"] == "ACCOUNT_HAS_FILES"
        async with resource_database() as db:
            file = await db.get(Source, file_id)
            file.status = "deleted"
            await db.commit()
        assert (await client.post("/api/v1/auth/close-account", json=body)).status_code == 204
        assert (await client.get("/api/v1/auth/me")).status_code == 401
    async with resource_database() as db:
        assert await db.get(User, owner.id) is None
        assert await db.get(User, other.id) is not None
        assert await db.get(CreationJob, jobs[0].id) is None
        assert await db.get(CreationJob, jobs[1].id) is not None
    async with client_for(other_token) as client:
        assert (await client.get("/api/v1/works")).json() == []
        result = await client.post("/api/v1/auth/close-account", json=body)
        assert result.status_code == 409 and result.json()["code"] == "LAST_ACCOUNT"
