from datetime import UTC, datetime, timedelta
from uuid import UUID

from anyio import from_thread
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.routes.workflow import CreationRequest, run_creation
from app.core.config import settings
from app.models import CreationJob as Job
from app.models import User


async def expire_jobs(db: AsyncSession, user_id: UUID) -> None:
    cutoff = datetime.now(UTC) - timedelta(seconds=settings.creation_timeout + 60)
    await db.execute(
        update(Job)
        .where(
            Job.user_id == user_id, Job.status.in_(["queued", "running"]), Job.updated_at < cutoff
        )
        .values(status="failed", error_message="排队或执行超时，请重试。")
    )


async def execute_job(db: AsyncSession, job_id: UUID, attempt: int) -> None:
    # Only one delivery can claim this attempt. Late deliveries cannot replace a retry.
    key = (Job.id == job_id, Job.attempt == attempt)
    job = await db.scalar(
        update(Job)
        .where(*key, Job.status == "queued")
        .values(status="running", current_step="research")
        .returning(Job)
    )
    if job is None:
        return
    owner = job.user_id
    payload = job.payload
    await db.commit()
    running = update(Job).where(*key, Job.status == "running")

    async def report(step: str) -> None:
        active = await db.scalar(select(User.is_active).where(User.id == owner))
        if not active or not (await db.execute(running.values(current_step=step))).rowcount:
            raise RuntimeError("任务已失效")
        await db.commit()

    try:
        result = await run_creation(
            CreationRequest.model_validate(payload),
            owner,
            db,
            lambda step: from_thread.run(report, step),
        )
        values = dict(
            status=result.status,
            current_step=result.current_step,
            result=result.model_dump(mode="json"),
            error_message=result.error_message,
        )
    except Exception:
        values = dict(status="failed", error_message="创作服务暂不可用，请稍后重试。")
    # Workflow maps retrieval errors to failed results, even after SQL errors.
    # End any aborted read transaction before persisting the terminal status.
    await db.rollback()
    await db.execute(running.values(**values))
    await db.commit()
