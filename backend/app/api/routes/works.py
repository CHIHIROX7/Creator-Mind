from uuid import UUID

from fastapi import APIRouter, Response, status
from sqlalchemy import select

from app.api.deps import CsrfProtected, CurrentIdentity, DbSession
from app.core.errors import ApiError
from app.models import Work
from app.schemas.work import WorkOut, WorkPayload

router = APIRouter(prefix="/works", tags=["works"])


@router.get("", response_model=list[WorkOut])
async def list_works(db: DbSession, identity: CurrentIdentity) -> list[Work]:
    return list(
        (
            await db.scalars(
                select(Work)
                .where(Work.user_id == identity.user.id)
                .order_by(Work.updated_at.desc(), Work.id.desc())
                .limit(200)
            )
        ).all()
    )


@router.post(
    "", response_model=WorkOut, status_code=status.HTTP_201_CREATED, dependencies=[CsrfProtected]
)
async def create_work(body: WorkPayload, db: DbSession, identity: CurrentIdentity) -> Work:
    work = Work(user_id=identity.user.id, title=body.title, content=body.content)
    db.add(work)
    await db.commit()
    await db.refresh(work)
    return work


@router.get("/{work_id}", response_model=WorkOut)
async def get_work(work_id: UUID, db: DbSession, identity: CurrentIdentity) -> Work:
    return await owned_work(db, identity.user.id, work_id)


async def owned_work(db: DbSession, user_id: UUID, work_id: UUID) -> Work:
    work = await db.scalar(select(Work).where(Work.id == work_id, Work.user_id == user_id))
    if work is None:
        raise ApiError(404, "RESOURCE_NOT_FOUND", "作品不存在")
    return work


@router.put("/{work_id}", response_model=WorkOut, dependencies=[CsrfProtected])
async def update_work(
    work_id: UUID, body: WorkPayload, db: DbSession, identity: CurrentIdentity
) -> Work:
    work = await owned_work(db, identity.user.id, work_id)
    work.title, work.content = body.title, body.content
    await db.commit()
    await db.refresh(work)
    return work


@router.delete("/{work_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[CsrfProtected])
async def delete_work(work_id: UUID, db: DbSession, identity: CurrentIdentity) -> Response:
    work = await owned_work(db, identity.user.id, work_id)
    await db.delete(work)
    await db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
