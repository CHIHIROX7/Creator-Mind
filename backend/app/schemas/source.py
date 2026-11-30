from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StringConstraints


class SourceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    filename: str
    content_type: str
    size_bytes: int
    source_url: str | None
    created_at: datetime
    index_status: Literal["pending", "ready", "failed"]
    index_error: str | None


class SourceCount(BaseModel):
    total: int


class SourceSearch(BaseModel):
    query: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)]
    limit: int = Field(default=5, ge=1, le=20)


class SourceEvidence(BaseModel):
    source_id: UUID
    chunk_id: UUID
    filename: str
    source_url: str | None
    excerpt: str
    page_number: int | None
    section: str | None
    start_offset: int
    end_offset: int
    score: float


class SourceSearchResults(BaseModel):
    evidence: list[SourceEvidence]
