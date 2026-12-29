from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Header, Query
from sqlalchemy import select, update
from sqlalchemy.dialects.postgresql import insert
from starlette.concurrency import run_in_threadpool

from app.api.deps import CsrfProtected, CurrentIdentity, DbSession
from app.api.routes.workflow import CreationRequest
from app.core.errors import ApiError
from app.models import CreationJob as Job
from app.services.creation_jobs import expire_jobs
from app.workers.tasks import create_article

router = APIRouter(prefix="/workflow/jobs", tags=["creation jobs"])


def output(job: Job) -> dict:
    return {
        **(job.result or {}),
        "id": job.id,
        "has_draft": bool((job.result or {}).get("draft")),
        "topic": job.payload["topic"],
        "created_at": job.created_at,
        "attempt": job.attempt,
        "status": job.status,
        "current_step": job.current_step,
        "error_message": job.error_message,
    }


async def owned(db: DbSession, uid: UUID, job_id: UUID, lock: bool = False) -> Job:
    stmt = select(Job).where(Job.id == job_id, Job.user_id == uid)
    job = await db.scalar(stmt.with_for_update() if lock else stmt)
    if job is None:
        raise ApiError(404, "JOB_NOT_FOUND", "任务不存在")
    return job


async def enqueue(db: DbSession, job: Job) -> dict:
    await db.commit()
    try:
        await run_in_threadpool(
            create_article.apply_async, args=[str(job.id), job.attempt], retry=False
        )
    except Exception:
        await db.execute(
            update(Job)
            .where(Job.id == job.id, Job.status == "queued", Job.attempt == job.attempt)
            .values(status="failed", error_message="任务队列暂不可用，请重试。")
        )
        await db.commit()
    await db.refresh(job)
    return output(job)


@router.post("", status_code=202, dependencies=[CsrfProtected])
async def submit(
    body: CreationRequest,
    identity: CurrentIdentity,
    db: DbSession,
    idempotency_key: Annotated[UUID, Header()],
) -> dict:
    uid = identity.user.id
    payload = body.model_dump(mode="json")
    job = await db.scalar(
        insert(Job)
        .values(user_id=uid, request_id=idempotency_key, payload=payload)
        .on_conflict_do_nothing(constraint="uq_job_request")
        .returning(Job)
    )
    if job:
        return await enqueue(db, job)
    previous = await db.scalar(
        select(Job).where(Job.user_id == uid, Job.request_id == idempotency_key)
    )
    if previous.payload != payload:
        raise ApiError(409, "REQUEST_CONFLICT", "请求编号已用于其他创作内容")
    return output(previous)


@router.get("")
async def history(
    identity: CurrentIdentity,
    db: DbSession,
    offset: int = 0,
    limit: Annotated[int, Query(ge=1, le=21)] = 20,
    q: Annotated[str, Query(max_length=100)] = "",
    status: Literal["all", "active", "completed", "failed", "cancelled"] = "all",
) -> list[dict]:
    uid = identity.user.id
    await expire_jobs(db, uid)
    # Poll only summary fields. Drafts and evidence can be much larger than the list.
    topic = Job.payload["topic"].astext
    query = select(
        Job.id,
        topic.label("topic"),
        Job.created_at,
        Job.attempt,
        Job.status,
        Job.current_step,
        Job.error_message,
        Job.result["draft"].astext.is_not(None).label("has_draft"),
    ).where(Job.user_id == uid)
    if q.strip():
        query = query.where(topic.icontains(q.strip(), autoescape=True))
    if status == "active":
        query = query.where(Job.status.in_(["queued", "running"]))
    elif status != "all":
        query = query.where(Job.status == status)
    rows = await db.execute(
        query.order_by(Job.created_at.desc(), Job.id).offset(max(0, offset)).limit(limit)
    )
    result = [dict(row) for row in rows.mappings()]
    await db.commit()
    return result


@router.get("/{job_id}")
async def detail(job_id: UUID, identity: CurrentIdentity, db: DbSession) -> dict:
    uid = identity.user.id
    await expire_jobs(db, uid)
    result = output(await owned(db, uid, job_id))
    await db.commit()
    return result


@router.post("/{job_id}/retry", dependencies=[CsrfProtected], status_code=202)
async def retry(job_id: UUID, attempt: int, identity: CurrentIdentity, db: DbSession) -> dict:
    job = await owned(db, identity.user.id, job_id, lock=True)
    if job.status != "failed" or job.attempt != attempt:
        raise ApiError(409, "JOB_CHANGED", "任务状态已更新，请刷新")
    job.attempt += 1
    job.status = job.current_step = "queued"
    job.result = job.error_message = None
    return await enqueue(db, job)


@router.delete("/{job_id}", dependencies=[CsrfProtected], status_code=204)
async def delete_job(job_id: UUID, attempt: int, identity: CurrentIdentity, db: DbSession) -> None:
    job = await owned(db, identity.user.id, job_id, lock=True)
    if job.attempt != attempt:
        raise ApiError(409, "JOB_CHANGED", "任务状态已更新，请刷新")
    if job.status not in ("completed", "failed", "cancelled"):
        raise ApiError(409, "JOB_ACTIVE", "请先取消排队任务，执行中的任务需等待结束后删除")
    await db.delete(job)
    await db.commit()


@router.post("/{job_id}/cancel", dependencies=[CsrfProtected])
async def cancel(job_id: UUID, attempt: int, identity: CurrentIdentity, db: DbSession) -> dict:
    # The worker can claim only queued rows. Whichever side locks first wins.
    job = await owned(db, identity.user.id, job_id, lock=True)
    if job.attempt != attempt or job.status not in ("queued", "cancelled"):
        raise ApiError(409, "JOB_CHANGED", "任务已开始或状态已更新，请刷新")
    job.status = job.current_step = "cancelled"
    result = output(job)
    await db.commit()
    return result
