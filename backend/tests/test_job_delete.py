from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest

from app.api.routes import jobs
from app.core.errors import ApiError


@pytest.mark.parametrize('status', ['completed', 'failed', 'cancelled'])
async def test_delete_terminal_job_checks_owner_and_attempt(monkeypatch, status):
    job_id, uid = uuid4(), uuid4()
    job = SimpleNamespace(status=status, attempt=2)
    owned = AsyncMock(return_value=job)
    monkeypatch.setattr(jobs, 'owned', owned)
    db = AsyncMock()
    await jobs.delete_job(job_id, 2, SimpleNamespace(user=SimpleNamespace(id=uid)), db)
    owned.assert_awaited_once_with(db, uid, job_id, lock=True)
    db.delete.assert_awaited_once_with(job)
    db.commit.assert_awaited_once()


@pytest.mark.parametrize('status,attempt,code', [('queued', 2, 'JOB_ACTIVE'), ('running', 2, 'JOB_ACTIVE'), ('failed', 1, 'JOB_CHANGED')])
async def test_delete_rejects_active_or_stale_job(monkeypatch, status, attempt, code):
    monkeypatch.setattr(jobs, 'owned', AsyncMock(return_value=SimpleNamespace(status=status, attempt=2)))
    db = AsyncMock()
    with pytest.raises(ApiError) as exc:
        await jobs.delete_job(uuid4(), attempt, SimpleNamespace(user=SimpleNamespace(id=uuid4())), db)
    assert exc.value.status == 409 and exc.value.code == code
    db.delete.assert_not_awaited()
