from typing import Annotated

from fastapi import APIRouter, Depends, File, Request, Response, UploadFile
from starlette.concurrency import run_in_threadpool

from app.api.deps import CurrentIdentity, DbSession
from app.core.config import settings
from app.core.csrf import (
    check_origin,
    clear_auth_cookies,
    issue_csrf,
    require_csrf,
    set_auth_cookie,
)
from app.core.errors import ApiError
from app.models.audit import AuditEvent
from app.schemas.auth import (
    CloseAccountIn,
    CsrfOut,
    IdentityOut,
    LoginIn,
    LoginOut,
    PasswordIn,
    ProfileIn,
    SessionOut,
    UserOut,
)
from app.services import auth as service
from app.services import profile

router = APIRouter(prefix="/auth", tags=["auth"])


def identity_out(identity: service.Identity) -> IdentityOut:
    return IdentityOut(
        user=UserOut.model_validate(identity.user),
        session=SessionOut(expires_at=identity.session.expires_at),
    )


def login_out(response: Response, identity: service.Identity, token: str) -> LoginOut:
    set_auth_cookie(response, settings.session_cookie_name, token)
    csrf_token, csrf_expires_at = issue_csrf(response, token)
    return LoginOut(
        **identity_out(identity).model_dump(),
        csrf_token=csrf_token,
        csrf_expires_at=csrf_expires_at,
    )


@router.get("/csrf", response_model=CsrfOut)
async def csrf(request: Request, response: Response) -> CsrfOut:
    check_origin(request, allow_referer=True)
    token, expires_at = issue_csrf(response, request.cookies.get(settings.session_cookie_name))
    return CsrfOut(csrf_token=token, expires_at=expires_at)


@router.post("/login", response_model=LoginOut, dependencies=[Depends(require_csrf)])
async def login(payload: LoginIn, request: Request, response: Response, db: DbSession) -> LoginOut:
    try:
        identity, token = await service.login(
            db,
            payload.username,
            payload.password.get_secret_value(),
            request.cookies.get(settings.session_cookie_name),
            request.client.host if request.client else "unknown",
        )
    except ApiError as exc:
        if exc.code == "INVALID_CREDENTIALS":
            db.add(
                AuditEvent(
                    category="login",
                    action="login",
                    actor=payload.username,
                    target="",
                    result="failed",
                )
            )
            await db.commit()
        raise
    db.add(
        AuditEvent(
            category="login",
            action="login",
            actor=identity.user.username,
            target="",
            result="success",
        )
    )
    await db.commit()
    return login_out(response, identity, token)


@router.get("/me", response_model=IdentityOut)
async def me(identity: CurrentIdentity, response: Response) -> IdentityOut:
    response.headers["Cache-Control"] = "no-store"
    return identity_out(identity)


@router.post("/logout", status_code=204, dependencies=[Depends(require_csrf)])
async def logout(request: Request, db: DbSession) -> Response:
    await service.logout(db, request.cookies.get(settings.session_cookie_name))
    response = Response(status_code=204)
    clear_auth_cookies(response)
    return response


@router.post("/password", response_model=LoginOut, dependencies=[Depends(require_csrf)])
async def password(
    payload: PasswordIn, request: Request, response: Response, db: DbSession
) -> LoginOut:
    identity, token = await service.change_password(
        db,
        request.cookies.get(settings.session_cookie_name),
        payload.current_password.get_secret_value(),
        payload.new_password.get_secret_value(),
    )
    return login_out(response, identity, token)


@router.patch("/profile", response_model=UserOut, dependencies=[Depends(require_csrf)])
async def update_profile(payload: ProfileIn, request: Request, db: DbSession, response: Response):
    identity = await service.authenticate(
        db, request.cookies.get(settings.session_cookie_name), exclusive=True
    )
    identity.user.display_name = payload.display_name or None
    await db.commit()
    response.headers["Cache-Control"] = "no-store"
    return UserOut.model_validate(identity.user)


@router.post("/avatar", response_model=UserOut, dependencies=[Depends(require_csrf)])
async def upload_avatar(
    request: Request, db: DbSession, response: Response, file: Annotated[UploadFile, File()]
):
    identity = await service.authenticate(
        db, request.cookies.get(settings.session_cookie_name), exclusive=True
    )
    data = await file.read(2 * 1024 * 1024 + 1)
    await file.close()
    identity.user.avatar_data = await run_in_threadpool(profile.avatar_data, data)
    await db.commit()
    response.headers["Cache-Control"] = "no-store"
    return UserOut.model_validate(identity.user)


@router.delete("/avatar", response_model=UserOut, dependencies=[Depends(require_csrf)])
async def remove_avatar(request: Request, db: DbSession, response: Response):
    identity = await service.authenticate(
        db, request.cookies.get(settings.session_cookie_name), exclusive=True
    )
    identity.user.avatar_data = None
    await db.commit()
    response.headers["Cache-Control"] = "no-store"
    return UserOut.model_validate(identity.user)


@router.post("/close-account", status_code=204, dependencies=[Depends(require_csrf)])
async def close_account(payload: CloseAccountIn, request: Request, db: DbSession):
    await profile.close_account(
        db,
        request.cookies.get(settings.session_cookie_name),
        payload.current_password.get_secret_value(),
    )
    response = Response(status_code=204)
    clear_auth_cookies(response)
    return response
