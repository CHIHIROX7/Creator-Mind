from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Query, Request
from pydantic import BaseModel, ConfigDict, SecretStr, field_validator
from sqlalchemy import func, select, update
from sqlalchemy.dialects.postgresql import insert

from app.api.deps import CsrfProtected, CurrentIdentity, DbSession
from app.core.errors import ApiError
from app.core.security import hash_password, normalize_username, validate_password
from app.models import AuditEvent, AuthSession, User
from app.services.auth_rate_limit import check_login

router = APIRouter(tags=["accounts"])


class Password(BaseModel):
    model_config = ConfigDict(extra="forbid")
    password: SecretStr

    @field_validator("password")
    @classmethod
    def valid(cls, value: SecretStr) -> SecretStr:
        validate_password(value.get_secret_value())
        return value


class Registration(Password):
    username: str
    normalize = field_validator("username")(normalize_username)


class Activation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    is_active: bool


class Account(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    username: str
    role: str
    is_active: bool
    created_at: datetime


def admin(identity: CurrentIdentity) -> None:
    if identity.user.role != "admin":
        raise ApiError(403, "ADMIN_REQUIRED", "仅管理员可操作")


async def create(db: DbSession, body: Registration, actor: str | None = None) -> Account:
    encoded = await hash_password(body.password.get_secret_value())
    user = await db.scalar(
        insert(User)
        .values(username=body.username, password_hash=encoded, role="user")
        .on_conflict_do_nothing(index_elements=[User.username])
        .returning(User)
    )
    if user is None:
        raise ApiError(409, "USERNAME_TAKEN", "用户名已被使用")
    result = Account.model_validate(user)
    if actor is not None:
        db.add(
            AuditEvent(
                category="admin",
                action="create",
                actor=actor,
                target=user.username,
                result="success",
            )
        )
    await db.commit()
    return result


@router.post("/auth/register", dependencies=[CsrfProtected], status_code=201)
async def register(body: Registration, request: Request, db: DbSession) -> Account:
    await check_login(request.client.host if request.client else "unknown", body.username)
    return await create(db, body)


@router.get("/admin/users")
async def accounts(identity: CurrentIdentity, db: DbSession) -> list[Account]:
    admin(identity)
    return [
        Account.model_validate(u)
        for u in await db.scalars(select(User).order_by(User.created_at.desc()))
    ]


@router.post("/admin/users", dependencies=[CsrfProtected], status_code=201)
async def add(body: Registration, identity: CurrentIdentity, db: DbSession) -> Account:
    admin(identity)
    return await create(db, body, identity.user.username)


@router.patch("/admin/users/{uid}", dependencies=[CsrfProtected])
async def change(
    uid: UUID, body: Activation | Password, identity: CurrentIdentity, db: DbSession
) -> Account:
    admin(identity)
    user = await db.scalar(
        select(User).where(User.id == uid, User.role == "user").with_for_update()
    )
    if not user:
        raise ApiError(404, "USER_MISSING", "普通用户不存在")
    if isinstance(body, Password):
        user.password_hash = await hash_password(body.password.get_secret_value())
    else:
        user.is_active = body.is_active
    if isinstance(body, Password) or not user.is_active:
        user.auth_version += 1
        await db.execute(
            update(AuthSession)
            .where(AuthSession.user_id == uid, AuthSession.revoked_at.is_(None))
            .values(revoked_at=func.now())
        )
    action = (
        "reset_password"
        if isinstance(body, Password)
        else ("enable" if user.is_active else "disable")
    )
    db.add(
        AuditEvent(
            category="admin",
            action=action,
            actor=identity.user.username,
            target=user.username,
            result="success",
        )
    )
    result = Account.model_validate(user)
    await db.commit()
    return result


@router.get("/admin/users-page")
async def account_page(
    identity: CurrentIdentity,
    db: DbSession,
    page: int = Query(1, ge=1),
    q: str = Query("", max_length=32),
    status: str = Query("all", pattern="^(all|active|inactive)$"),
    role: str = Query("all", pattern="^(all|admin|user)$"),
):
    admin(identity)
    filters = []
    if q.strip():
        filters.append(User.username.contains(q.strip().lower(), autoescape=True))
    if status != "all":
        filters.append(User.is_active == (status == "active"))
    if role != "all":
        filters.append(User.role == role)
    total = await db.scalar(select(func.count()).select_from(User).where(*filters))
    rows = await db.scalars(
        select(User)
        .where(*filters)
        .order_by(User.created_at.desc(), User.id)
        .offset((page - 1) * 10)
        .limit(10)
    )
    counts = (
        await db.execute(
            select(
                func.count(),
                func.count().filter(User.is_active),
                func.count().filter(User.role == "admin"),
            ).select_from(User)
        )
    ).one()
    return {
        "items": [Account.model_validate(u) for u in rows],
        "total": total,
        "page": page,
        "page_size": 10,
        "counts": {"all": counts[0], "active": counts[1], "admin": counts[2]},
    }


@router.get("/admin/audit-events")
async def audit_events(
    identity: CurrentIdentity,
    db: DbSession,
    category: str = Query("login", pattern="^(login|admin)$"),
    page: int = Query(1, ge=1),
):
    admin(identity)
    predicate = AuditEvent.category == category
    total = await db.scalar(select(func.count()).select_from(AuditEvent).where(predicate))
    rows = await db.scalars(
        select(AuditEvent)
        .where(predicate)
        .order_by(AuditEvent.created_at.desc(), AuditEvent.id)
        .offset((page - 1) * 10)
        .limit(10)
    )
    return {
        "items": [
            {
                "id": r.id,
                "action": r.action,
                "actor": r.actor,
                "target": r.target,
                "result": r.result,
                "created_at": r.created_at,
            }
            for r in rows
        ],
        "total": total,
        "page": page,
        "page_size": 10,
    }
