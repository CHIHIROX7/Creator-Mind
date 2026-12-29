from datetime import UTC, datetime
from io import BytesIO
from uuid import UUID
from urllib.parse import quote

from fastapi import APIRouter, HTTPException, Query, Response, status
from sqlalchemy import and_, func, or_, select
from sqlalchemy.dialects.postgresql import insert
from starlette.concurrency import run_in_threadpool
from starlette.datastructures import UploadFile

from app.api.deps import CsrfProtected, CurrentIdentity, DbSession
from app.api.routes.sources import upload_source
from app.models import Source, SourceChunk, User, Work
from app.models.community import CommunityComment, CommunityFavorite, CommunityLike, CommunityPost, DirectMessage
from app.schemas.community import CommunityCommentIn, CommunityEdit, CommunityPublish, DirectMessageIn
from app.services.source_storage import read_source_object

router = APIRouter(prefix="/community", tags=["community"])


async def get_post(db: DbSession, post_id: UUID) -> CommunityPost:
    post = await db.get(CommunityPost, post_id)
    author = await db.get(User, post.author_id) if post else None
    if post is None or author is None or not author.is_active:
        raise HTTPException(404, "广场内容不存在")
    return post


def post_payload(post: CommunityPost, user: User, like_count: int, comment_count: int, liked: bool, favorited: bool, source: Source | None = None) -> dict:
    return {
        "id": post.id,
        "kind": post.kind,
        "work_kind": post.work_kind,
        "title": post.title,
        "description": post.description,
        "content": post.content,
        "data": post.data,
        "author_id": user.id,
        "author_name": user.display_name or user.username,
        "allow_download": post.allow_download,
        "source_filename": source.filename if source else None,
        "source_content_type": source.content_type if source else None,
        "source_url": source.source_url if source else None,
        "like_count": like_count,
        "comment_count": comment_count,
        "liked": liked,
        "favorited": favorited,
        "created_at": post.created_at,
        "updated_at": post.updated_at,
    }


@router.get("/posts")
async def list_posts(
    db: DbSession,
    identity: CurrentIdentity,
    offset: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=50),
    kind: str | None = Query(None, pattern="^(work|material)$"),
    saved: bool = False,
    mine: bool = False,
):
    query = select(CommunityPost, User).join(User, User.id == CommunityPost.author_id).where(User.is_active.is_(True))
    if kind:
        query = query.where(CommunityPost.kind == kind)
    if mine:
        query = query.where(CommunityPost.author_id == identity.user.id)
    if saved:
        query = query.where(select(CommunityFavorite.id).where(
            CommunityFavorite.post_id == CommunityPost.id,
            CommunityFavorite.user_id == identity.user.id,
        ).correlate(CommunityPost).exists())
    like_count = select(func.count(CommunityLike.id)).where(CommunityLike.post_id == CommunityPost.id).scalar_subquery()
    comment_count = select(func.count(CommunityComment.id)).where(CommunityComment.post_id == CommunityPost.id).scalar_subquery()
    liked = select(CommunityLike.id).where(
        CommunityLike.post_id == CommunityPost.id, CommunityLike.user_id == identity.user.id
    ).exists()
    favorited = select(CommunityFavorite.id).where(
        CommunityFavorite.post_id == CommunityPost.id, CommunityFavorite.user_id == identity.user.id
    ).exists()
    total = await db.scalar(select(func.count()).select_from(query.subquery())) or 0
    rows = (await db.execute(
        query.add_columns(like_count, comment_count, liked, favorited)
        .order_by(CommunityPost.created_at.desc(), CommunityPost.id.desc())
        .offset(offset).limit(limit)
    )).all()
    source_ids = [post.source_id for post, *_ in rows if post.source_id is not None]
    sources = {}
    if source_ids:
        sources = {item.id: item for item in (await db.scalars(select(Source).where(Source.id.in_(source_ids)))).all()}
    return {
        "items": [post_payload(post, user, likes, comments, bool(is_liked), bool(is_saved), sources.get(post.source_id))
                  for post, user, likes, comments, is_liked, is_saved in rows],
        "total": total,
        "offset": offset,
        "limit": limit,
    }


@router.post("/posts", status_code=status.HTTP_201_CREATED, dependencies=[CsrfProtected])
async def publish_post(body: CommunityPublish, db: DbSession, identity: CurrentIdentity):
    if body.kind == "work":
        work = await db.scalar(select(Work).where(Work.id == body.work_id, Work.user_id == identity.user.id))
        if work is None:
            raise HTTPException(404, "作品不存在或不属于当前账号")
        post = CommunityPost(
            author_id=identity.user.id, kind="work", work_id=work.id, work_kind=work.kind,
            title=body.title or work.title, content=work.content, data=work.data, description=body.description,
            allow_download=body.allow_download,
        )
    else:
        source = await db.scalar(select(Source).where(Source.id == body.source_id, Source.user_id == identity.user.id))
        if source is None or source.status in {"deleting", "deleted"}:
            raise HTTPException(404, "素材不存在或不属于当前账号")
        if source.status != "ready":
            raise HTTPException(409, "素材索引完成后才能发布")
        chunks = (await db.scalars(
            select(SourceChunk.content).where(SourceChunk.source_id == source.id).order_by(SourceChunk.ordinal)
        )).all()
        post = CommunityPost(
            author_id=identity.user.id, kind="material", source_id=source.id,
            title=body.title or source.title, content="\n\n".join(chunks)[:20000], description=body.description,
            allow_download=body.allow_download,
        )
    db.add(post)
    await db.commit()
    await db.refresh(post)
    return {"id": post.id, "title": post.title}


@router.patch("/posts/{post_id}", dependencies=[CsrfProtected])
async def edit_post(post_id: UUID, body: CommunityEdit, db: DbSession, identity: CurrentIdentity):
    post = await get_post(db, post_id)
    if post.author_id != identity.user.id:
        raise HTTPException(404, "广场内容不存在")
    post.title = body.title
    post.description = body.description
    post.allow_download = body.allow_download
    await db.commit()
    return {"id": post.id, "title": post.title, "description": post.description, "allow_download": post.allow_download}


@router.delete("/posts/{post_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[CsrfProtected])
async def delete_post(post_id: UUID, db: DbSession, identity: CurrentIdentity):
    post = await get_post(db, post_id)
    if post.author_id != identity.user.id:
        raise HTTPException(404, "广场内容不存在")
    await db.delete(post)
    await db.commit()
    return Response(status_code=204)


@router.post("/posts/{post_id}/like", status_code=204, dependencies=[CsrfProtected])
async def like_post(post_id: UUID, db: DbSession, identity: CurrentIdentity):
    await get_post(db, post_id)
    await db.execute(insert(CommunityLike).values(post_id=post_id, user_id=identity.user.id).on_conflict_do_nothing(index_elements=["post_id", "user_id"]))
    await db.commit()
    return Response(status_code=204)


@router.delete("/posts/{post_id}/like", status_code=204, dependencies=[CsrfProtected])
async def unlike_post(post_id: UUID, db: DbSession, identity: CurrentIdentity):
    await get_post(db, post_id)
    like = await db.scalar(select(CommunityLike).where(CommunityLike.post_id == post_id, CommunityLike.user_id == identity.user.id))
    if like:
        await db.delete(like)
        await db.commit()
    return Response(status_code=204)


@router.post("/posts/{post_id}/favorite", status_code=204, dependencies=[CsrfProtected])
async def favorite_post(post_id: UUID, db: DbSession, identity: CurrentIdentity):
    await get_post(db, post_id)
    await db.execute(insert(CommunityFavorite).values(post_id=post_id, user_id=identity.user.id).on_conflict_do_nothing(index_elements=["post_id", "user_id"]))
    await db.commit()
    return Response(status_code=204)


@router.delete("/posts/{post_id}/favorite", status_code=204, dependencies=[CsrfProtected])
async def unfavorite_post(post_id: UUID, db: DbSession, identity: CurrentIdentity):
    await get_post(db, post_id)
    favorite = await db.scalar(select(CommunityFavorite).where(CommunityFavorite.post_id == post_id, CommunityFavorite.user_id == identity.user.id))
    if favorite:
        await db.delete(favorite)
        await db.commit()
    return Response(status_code=204)


@router.get("/posts/{post_id}/comments")
async def list_comments(post_id: UUID, db: DbSession, identity: CurrentIdentity):
    await get_post(db, post_id)
    rows = (await db.execute(
        select(CommunityComment, User).join(User, User.id == CommunityComment.user_id)
        .where(CommunityComment.post_id == post_id)
        .order_by(CommunityComment.created_at.asc()).limit(200)
    )).all()
    return [{"id": comment.id, "user_id": user.id, "author_name": user.display_name or user.username,
             "content": comment.content, "created_at": comment.created_at,
             "can_delete": comment.user_id == identity.user.id}
            for comment, user in rows]


@router.post("/posts/{post_id}/comments", status_code=201, dependencies=[CsrfProtected])
async def add_comment(post_id: UUID, body: CommunityCommentIn, db: DbSession, identity: CurrentIdentity):
    await get_post(db, post_id)
    comment = CommunityComment(post_id=post_id, user_id=identity.user.id, content=body.content)
    db.add(comment)
    await db.commit()
    await db.refresh(comment)
    return {"id": comment.id, "content": comment.content, "created_at": comment.created_at}


@router.delete("/comments/{comment_id}", status_code=204, dependencies=[CsrfProtected])
async def delete_comment(comment_id: UUID, db: DbSession, identity: CurrentIdentity):
    comment = await db.get(CommunityComment, comment_id)
    if comment is None:
        raise HTTPException(404, "评论不存在")
    post = await get_post(db, comment.post_id)
    if comment.user_id != identity.user.id and post.author_id != identity.user.id:
        raise HTTPException(404, "评论不存在")
    await db.delete(comment)
    await db.commit()
    return Response(status_code=204)


@router.post("/posts/{post_id}/add-to-library", dependencies=[CsrfProtected])
async def add_to_library(post_id: UUID, db: DbSession, identity: CurrentIdentity):
    post = await get_post(db, post_id)
    if not post.allow_download:
        raise HTTPException(403, "发布者未开放下载或加入个人库")
    if post.kind == "work":
        work = Work(user_id=identity.user.id, title=post.title, content=post.content,
                    kind=post.work_kind or "article", data=post.data)
        db.add(work)
        await db.commit()
        await db.refresh(work)
        return {"kind": "work", "id": work.id, "title": work.title}
    source = await db.get(Source, post.source_id)
    if source is None:
        raise HTTPException(404, "原素材已删除")
    try:
        data = await run_in_threadpool(read_source_object, source.object_key)
    except Exception as exc:
        raise HTTPException(503, "原素材暂时无法读取") from exc
    uploaded = UploadFile(filename=source.filename, file=BytesIO(data), headers={"content-type": source.content_type})
    new_source = await upload_source(
        db, identity, uploaded, kind=source.kind, title=post.title, source_url=source.source_url
    )
    return {"kind": "material", "id": new_source.id, "title": new_source.title}


@router.get("/posts/{post_id}/download")
async def download_post(post_id: UUID, db: DbSession, identity: CurrentIdentity):
    post = await get_post(db, post_id)
    if not post.allow_download:
        raise HTTPException(403, "发布者未开放下载")
    if post.kind == "material":
        source = await db.get(Source, post.source_id)
        if source is None:
            raise HTTPException(404, "原素材已删除")
        try:
            data = await run_in_threadpool(read_source_object, source.object_key)
        except Exception as exc:
            raise HTTPException(503, "原素材暂时无法读取，请稍后重试") from exc
        filename, media_type = source.filename, source.content_type
    elif post.work_kind == "article":
        data, filename, media_type = post.content.encode("utf-8"), f"{post.title}.md", "text/markdown; charset=utf-8"
    else:
        import json
        data = json.dumps({"title": post.title, "kind": post.work_kind, "content": post.content, "data": post.data}, ensure_ascii=False, indent=2).encode("utf-8")
        filename, media_type = f"{post.title}.json", "application/json; charset=utf-8"
    safe_name = filename.replace("\r", "").replace("\n", "").replace('"', "'")
    return Response(content=data, media_type=media_type, headers={
        "Content-Disposition": f"attachment; filename=download; filename*=UTF-8''{quote(safe_name)}"
    })


@router.get("/messages")
async def list_message_contacts(db: DbSession, identity: CurrentIdentity):
    rows = (await db.scalars(
        select(DirectMessage).where(or_(DirectMessage.sender_id == identity.user.id, DirectMessage.recipient_id == identity.user.id))
        .order_by(DirectMessage.created_at.desc()).limit(500)
    )).all()
    latest = {}
    for message in rows:
        other_id = message.recipient_id if message.sender_id == identity.user.id else message.sender_id
        if other_id not in latest:
            latest[other_id] = message
    users = {user.id: user for user in (await db.scalars(select(User).where(User.id.in_(latest), User.is_active.is_(True)))).all()} if latest else {}
    return [{"user_id": user_id, "username": users[user_id].username,
             "display_name": users[user_id].display_name or users[user_id].username,
             "last_message": message.content, "created_at": message.created_at,
             "unread": sum(1 for item in rows if item.sender_id == user_id and item.recipient_id == identity.user.id and item.read_at is None)}
            for user_id, message in latest.items() if user_id in users]


@router.get("/messages/{user_id}")
async def list_messages(user_id: UUID, db: DbSession, identity: CurrentIdentity):
    recipient = await db.get(User, user_id)
    if user_id == identity.user.id or recipient is None or not recipient.is_active:
        raise HTTPException(404, "用户不存在")
    rows = list((await db.scalars(
        select(DirectMessage).where(or_(
            and_(DirectMessage.sender_id == identity.user.id, DirectMessage.recipient_id == user_id),
            and_(DirectMessage.sender_id == user_id, DirectMessage.recipient_id == identity.user.id),
        )).order_by(DirectMessage.created_at.desc()).limit(200)
    )).all())
    unread = [item for item in rows if item.recipient_id == identity.user.id and item.read_at is None]
    now = datetime.now(UTC)
    for item in unread:
        item.read_at = now
    if unread:
        await db.commit()
    rows.reverse()
    return [{"id": item.id, "sender_id": item.sender_id, "recipient_id": item.recipient_id,
             "content": item.content, "created_at": item.created_at, "read_at": item.read_at}
            for item in rows]


@router.post("/messages/{user_id}", status_code=201, dependencies=[CsrfProtected])
async def send_message(user_id: UUID, body: DirectMessageIn, db: DbSession, identity: CurrentIdentity):
    recipient = await db.get(User, user_id)
    if recipient is None or not recipient.is_active or user_id == identity.user.id:
        raise HTTPException(404, "用户不存在")
    message = DirectMessage(sender_id=identity.user.id, recipient_id=user_id, content=body.content)
    db.add(message)
    await db.commit()
    await db.refresh(message)
    return {"id": message.id, "created_at": message.created_at}
