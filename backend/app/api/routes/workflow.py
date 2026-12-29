from collections.abc import Callable
from functools import partial
from typing import Literal
from uuid import UUID

from anyio import to_thread
from fastapi import APIRouter, Response
from pydantic import BaseModel, Field

from app.agents.intent import Intent, IntentResult, IntentSlots
from app.agents.research import research_tools
from app.agents.tools import VerifyDraftOutput
from app.agents.workflow import execute_workflow
from app.agents.writer import write_draft
from app.api.deps import CsrfProtected, CurrentIdentity, DbSession
from app.api.routes.writer import DraftRequest
from app.schemas.source import EvidenceItem

router = APIRouter(prefix="/workflow", tags=["workflow"])


class CreationRequest(DraftRequest):
    source_ids: list[UUID] | None = Field(default=None, max_length=100)
    mode: Literal["keyword", "semantic"] = "keyword"
    shared_categories: list[str] | None = Field(default=None, max_length=13)
    include_shared: bool = True
    shared_material_ids: list[str] | None = Field(default=None, max_length=105)


class CreationResponse(BaseModel):
    status: Literal["completed", "failed"]
    current_step: str
    draft: str | None = None
    sources: list[EvidenceItem] = Field(default_factory=list)
    verification: VerifyDraftOutput | None = None
    error_message: str | None = None


@router.post("/create", response_model=CreationResponse, dependencies=[CsrfProtected])
async def create_content(
    body: CreationRequest, identity: CurrentIdentity, db: DbSession, response: Response
) -> CreationResponse:
    response.headers["Cache-Control"] = "no-store"
    return await run_creation(body, identity.user.id, db)


async def run_creation(
    body: CreationRequest,
    user_id: UUID,
    db: DbSession,
    progress: Callable[[str], None] | None = None,
) -> CreationResponse:
    # The structured creation form already specifies its intent and validated slots.
    intent = IntentResult(
        intent=Intent.CREATE_CONTENT,
        confidence=1,
        slots=IntentSlots(
            topic=body.topic, format=body.format, audience=body.audience, length=body.length
        ),
    )
    tools = {
        **research_tools(
            db,
            user_id,
            source_ids=body.source_ids if body.use_sources else [],
            mode=body.mode,
            shared_categories=body.shared_categories,
            include_shared=body.include_shared,
            shared_material_ids=body.shared_material_ids,
        ),
        "write_draft": write_draft,
    }
    state = await to_thread.run_sync(
        partial(
            execute_workflow,
            body.topic,
            tools=tools,
            execution_context={"user_id": str(user_id)},
            classifier=lambda *_: intent,
            progress=progress,
        )
    )
    result = state.get("result", {})
    draft = state.get("draft")
    verification = result.get("verification")
    if draft and verification is None:
        verification = {
            "status": "not_verified",
            "verification_notes": [
                {"status": "not_verified", "message": "流程尚未完成核查，请人工复核。"}
            ],
        }
    completed = state["status"] == "completed"
    step = state["current_step"]
    messages = {
        "research": "资料检索失败，请检查素材和检索服务后重试。",
        "writer": "文章生成失败，请检查模型配置或稍后重试。",
        "verification": "草稿已生成，但核查失败，请人工复核或重试。",
    }
    error_message = None
    if not completed:
        error_message = (
            state["error_message"]
            if state.get("error_code") == "model_error"
            else messages.get(step, "创作流程执行失败，请重试。")
        )
    return CreationResponse(
        status="completed" if completed else "failed",
        current_step=step,
        draft=draft,
        sources=state.get("retrieved_sources", []),
        verification=verification,
        error_message=error_message,
    )
