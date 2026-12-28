"""Normalize private profile images and close accounts after file removal."""

import base64
import warnings
from io import BytesIO

from PIL import Image, ImageOps, UnidentifiedImageError
from sqlalchemy import delete, func, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import ApiError
from app.core.security import verify_password
from app.models import AgentMemory, Conversation, Project, Source, SourceChunk, User, Work
from app.services import auth, auth_rate_limit


def avatar_data(data: bytes) -> str:
    if not data or len(data) > 2 * 1024 * 1024:
        raise ApiError(422, "AVATAR_SIZE", "头像需为不超过 2 MiB 的图片。")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(BytesIO(data)) as image:
                if (
                    image.format not in {"PNG", "JPEG", "WEBP"}
                    or image.width * image.height > 16000000
                ):
                    raise ValueError("unsupported image")
                image = ImageOps.exif_transpose(image)
                image = ImageOps.fit(image.convert("RGB"), (256, 256))
                output = BytesIO()
                image.save(output, format="JPEG", quality=85)
        return "data:image/jpeg;base64," + base64.b64encode(output.getvalue()).decode("ascii")
    except (
        UnidentifiedImageError,
        OSError,
        ValueError,
        Image.DecompressionBombWarning,
        Image.DecompressionBombError,
    ):
        raise ApiError(
            422, "AVATAR_INVALID", "请选择有效的 PNG、JPEG 或 WebP 图片，像素不超过 1600 万。"
        ) from None


async def close_account(db: AsyncSession, token: str | None, password: str) -> None:
    identity = await auth.authenticate(db, token, exclusive=True)
    user = identity.user
    await auth_rate_limit.check_password_attempt(user.username)
    if not await verify_password(user.password_hash, password):
        await auth_rate_limit.record_failure(user.username)
        raise ApiError(400, "INVALID_CURRENT_PASSWORD", "当前密码错误")
    await auth_rate_limit.record_success(user.username)
    # Serialize closure of different accounts so two final users cannot both close.
    await db.execute(text("SELECT pg_advisory_xact_lock(781637460)"))
    active_count = await db.scalar(select(func.count()).select_from(User).where(User.is_active))
    if active_count <= 1:
        raise ApiError(409, "LAST_ACCOUNT", "当前是唯一可用账号，请先由维护人员创建其他账号。")
    remaining = await db.scalar(
        select(func.count())
        .select_from(Source)
        .where(Source.user_id == user.id, Source.status != "deleted")
    )
    if remaining:
        raise ApiError(
            409, "ACCOUNT_HAS_FILES", "请先在素材库删除全部文件（含处理中和失败文件），再注销账号。"
        )
    await db.execute(delete(AgentMemory).where(AgentMemory.user_id == user.id))
    await db.execute(delete(Conversation).where(Conversation.user_id == user.id))
    await db.execute(delete(Work).where(Work.user_id == user.id))
    await db.execute(delete(Project).where(Project.user_id == user.id))
    await db.execute(delete(SourceChunk).where(SourceChunk.user_id == user.id))
    await db.execute(delete(Source).where(Source.user_id == user.id))
    await db.delete(user)
    await db.commit()
