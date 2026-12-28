from uuid import UUID

from fastapi import APIRouter, Query, Response, status
from sqlalchemy import select

from app.api.deps import CsrfProtected, CurrentIdentity, DbSession
from app.core.errors import ApiError
from app.models import Project, Work
from app.schemas.work import ProjectOut, ProjectPayload, WorkOut, WorkPayload

router = APIRouter(prefix="/works", tags=["works"])


@router.get("/projects", response_model=list[ProjectOut])
async def list_projects(db: DbSession, identity: CurrentIdentity):
    return list(
        (
            await db.scalars(
                select(Project)
                .where(Project.user_id == identity.user.id)
                .order_by(Project.created_at.desc())
            )
        ).all()
    )


@router.post("/projects", response_model=ProjectOut, status_code=201, dependencies=[CsrfProtected])
async def create_project(body: ProjectPayload, db: DbSession, identity: CurrentIdentity):
    project = Project(user_id=identity.user.id, title=body.title)
    db.add(project)
    await db.commit()
    await db.refresh(project)
    return project


async def owned_project(db: DbSession, user_id: UUID, project_id: UUID):
    project = await db.scalar(
        select(Project).where(Project.id == project_id, Project.user_id == user_id)
    )
    if project is None:
        raise ApiError(404, "RESOURCE_NOT_FOUND", "项目不存在")
    return project


@router.patch("/projects/{project_id}", response_model=ProjectOut, dependencies=[CsrfProtected])
async def rename_project(
    project_id: UUID, body: ProjectPayload, db: DbSession, identity: CurrentIdentity
):
    project = await owned_project(db, identity.user.id, project_id)
    project.title = body.title
    await db.commit()
    await db.refresh(project)
    return project


async def validate_project(db: DbSession, user_id: UUID, project_id: UUID | None):
    if project_id is not None:
        await owned_project(db, user_id, project_id)


@router.get("", response_model=list[WorkOut])
async def list_works(
    db: DbSession, identity: CurrentIdentity, offset: int = Query(0, ge=0)
) -> list[Work]:
    return list(
        (
            await db.scalars(
                select(Work)
                .where(Work.user_id == identity.user.id)
                .order_by(Work.updated_at.desc(), Work.id.desc())
                .offset(offset)
                .limit(200)
            )
        ).all()
    )


@router.post(
    "", response_model=WorkOut, status_code=status.HTTP_201_CREATED, dependencies=[CsrfProtected]
)
async def create_work(body: WorkPayload, db: DbSession, identity: CurrentIdentity) -> Work:
    await validate_project(db, identity.user.id, body.project_id)
    work = Work(user_id=identity.user.id, **body.model_dump())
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
    await validate_project(db, identity.user.id, body.project_id)
    for field, value in body.model_dump().items():
        setattr(work, field, value)
    await db.commit()
    await db.refresh(work)
    return work


@router.delete("/{work_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[CsrfProtected])
async def delete_work(work_id: UUID, db: DbSession, identity: CurrentIdentity) -> Response:
    work = await owned_work(db, identity.user.id, work_id)
    await db.delete(work)
    await db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
