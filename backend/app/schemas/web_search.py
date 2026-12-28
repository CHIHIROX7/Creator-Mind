from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, HttpUrl


class WebEvidence(BaseModel):
    evidence_id: str
    title: str
    url: HttpUrl
    excerpt: str
    retrieved_at: datetime
    cited: bool = False
    content_type: str = "search_snippet"


class WebCheck(BaseModel):
    claim: str = Field(min_length=1, max_length=500)
    scope: Literal["article", "answer"]
    verdict: Literal["supported", "contradicted", "insufficient"]
    reason: str = Field(max_length=1000)
    evidence_id: str | None = None
    quote: str = Field(default="", max_length=1800)
    correction: str = Field(default="", max_length=500)


class WebChecks(BaseModel):
    checks: list[WebCheck] = Field(max_length=6)
