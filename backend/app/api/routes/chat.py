import logging
from datetime import UTC, datetime
from uuid import UUID

from fastapi import APIRouter, Response
from fastapi.encoders import jsonable_encoder
from sqlalchemy import func, select

from app.api.deps import CsrfProtected, CurrentIdentity, DbSession
from app.api.routes.conversations import require_conversation
from app.core.errors import ApiError
from app.models import Conversation, Message
from app.schemas.conversation import ChatReply, ChatRequest, MessageOut
from app.services import chat, conversation_memory

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/conversations", tags=["conversations"])


@router.post("/{conversation_id}/chat", response_model=ChatReply, dependencies=[CsrfProtected])
async def send_chat(
    conversation_id: UUID,
    body: ChatRequest,
    db: DbSession,
    identity: CurrentIdentity,
    response: Response,
) -> ChatReply:
    response.headers["Cache-Control"] = "no-store"
    conversation = await require_conversation(db, conversation_id, identity.user.id)
    locked = await db.scalar(select(func.pg_try_advisory_xact_lock(conversation_id.int % (2**63))))
    if not locked:
        raise ApiError(409, "CHAT_BUSY", "当前对话正在回复，请稍候再试。")
    # Keep deletion and renaming from racing with this turn's persistence.
    await db.scalar(
        select(Conversation).where(Conversation.id == conversation_id).with_for_update()
    )
    existing = list(
        (
            await db.scalars(
                select(Message).where(
                    Message.conversation_id == conversation_id,
                    Message.request_id == body.request_id,
                )
            )
        ).all()
    )
    user = next((m for m in existing if m.role == "user"), None)
    assistant = next((m for m in existing if m.role == "assistant"), None)
    request_data = body.model_dump(mode="json")
    previous_request = (user.workflow_result or {}).get("request") if user else None
    if previous_request:
        previous_request = ChatRequest.model_validate(previous_request).model_dump(mode="json")
    if user and previous_request != request_data:
        raise ApiError(409, "CHAT_REQUEST_MISMATCH", "这次请求的内容已变化，请重新发送。")
    if assistant and (assistant.workflow_result or {}).get("status") in {
        "completed",
        "needs_clarification",
    }:
        return ChatReply(
            user_message=user,
            assistant_message=assistant,
            status=assistant.workflow_result["status"],
        )

    bundle = await conversation_memory.build_memory_bundle(
        db,
        identity.user.id,
        conversation_id,
        query=body.content[:500],
    )
    new_user_message = user is None
    if user is None:
        user = Message(
            conversation_id=conversation_id,
            role="user",
            content=body.content,
            request_id=body.request_id,
        )
        db.add(user)
        await db.flush()
    state = await chat.run_chat(
        db,
        identity.user.id,
        conversation_id,
        body,
        bundle.context,
        bundle.short_term_messages,
    )
    failed = state["status"] not in {"completed", "needs_clarification"}
    error = None
    if failed:
        error = (
            state.get("error_message")
            if state.get("error_code") == "model_error"
            else ("本次回复未完成，请稍后重试。")
        )
    user.workflow_result = {
        "request": request_data,
        "status": "failed" if failed else "completed",
        "error_message": error,
        "failed_step": state.get("current_step") if failed else None,
        "error_code": state.get("error_code") if failed else None,
    }
    if failed:
        logger.warning(
            "Chat workflow failed (conversation_id=%s, step=%s, code=%s)",
            conversation_id,
            state.get("current_step"),
            state.get("error_code"),
        )
    if not failed or state.get("draft"):
        if assistant is None:
            assistant = Message(
                conversation_id=conversation_id,
                role="assistant",
                request_id=body.request_id,
                content="",
                created_at=datetime.now(UTC),
            )
            db.add(assistant)
        assistant.content = chat.reply_text(state)
        assistant.workflow_result = jsonable_encoder(state)
    conversation.updated_at = datetime.now(UTC)
    if conversation.title == "新对话":
        conversation.title = body.content[:40]
    await db.commit()
    await db.refresh(user)
    if assistant:
        await db.refresh(assistant)
    reply = ChatReply(
        user_message=MessageOut.model_validate(user),
        assistant_message=MessageOut.model_validate(assistant) if assistant else None,
        status="failed" if failed else state["status"],
        error_message=error,
    )
    if new_user_message:
        try:
            await conversation_memory.remember_user_message(
                db,
                identity.user.id,
                conversation_id,
                user,
            )
        except Exception:
            await db.rollback()
            logger.warning("Chat memory update failed (conversation_id=%s)", conversation_id)
    return reply
