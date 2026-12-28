from fastapi import APIRouter, Response
from starlette.concurrency import run_in_threadpool

from app.api.deps import CsrfProtected, CurrentIdentity, DbSession
from app.core.errors import ApiError
from app.schemas.diagram import Diagram, DiagramRequest
from app.services.diagram import generate, read_input
from app.services.llm import ModelError

router = APIRouter(prefix="/diagrams", tags=["diagrams"])


@router.post("/generate", response_model=Diagram, dependencies=[CsrfProtected])
async def create_diagram(
    body: DiagramRequest, db: DbSession, identity: CurrentIdentity, response: Response
):
    response.headers["Cache-Control"] = "no-store"
    source = await read_input(db, identity.user.id, body)
    try:
        return await run_in_threadpool(generate, body, *source)
    except ModelError as exc:
        raise ApiError(502, "DIAGRAM_GENERATION_FAILED", str(exc)) from None
