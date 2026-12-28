from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel, ConfigDict, Field
from starlette.concurrency import run_in_threadpool

from app.agents.tools import invoke_tool
from app.agents.writer import write_draft
from app.api.deps import CsrfProtected, CurrentIdentity, DbSession
from app.retrieval.service import search_sources
from app.schemas.source import SearchRequest
from app.services.llm import ModelError

router = APIRouter(prefix="/writer", tags=["writer"])


class DraftRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    topic: str = Field(min_length=2, max_length=1000)
    format: str | None = Field(None, max_length=100)
    audience: str | None = Field(None, max_length=100)
    length: int = Field(800, ge=1, le=5000)
    use_sources: bool = False


@router.post("/draft", dependencies=[CsrfProtected])
async def create_draft(
    body: DraftRequest, identity: CurrentIdentity, db: DbSession, response: Response
):
    response.headers["Cache-Control"] = "no-store"
    sources = []
    if body.use_sources:
        result = await search_sources(
            db,
            identity.user.id,
            SearchRequest(query=body.topic, mode="keyword", include_shared=True, limit=5),
        )
        sources = [item.model_dump(mode="json") for item in result.evidence]
    args = body.model_dump(exclude={"use_sources"})
    args["sources"] = sources
    try:
        output = await run_in_threadpool(
            invoke_tool, {"write_draft": write_draft}, "write_draft", args
        )
    except ModelError as error:
        raise HTTPException(502, str(error)) from None
    return {
        "draft": output["draft"],
        "sources": [
            {
                "number": i,
                "title": s["title"],
                "chunk_id": s["chunk_id"],
                "source_id": s["source_id"],
                "excerpt": s["excerpt"],
            }
            for i, s in enumerate(sources, 1)
        ],
    }
