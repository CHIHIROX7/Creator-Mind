import json
from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.agents.research import VerificationResult
from app.schemas.diagram import Diagram
from app.schemas.source import EvidenceItem
from app.schemas.web_search import WebCheck, WebEvidence


class ProjectPayload(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    title: str = Field(min_length=1, max_length=100)


class ProjectOut(ProjectPayload):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    created_at: datetime


class SavedGuideCard(BaseModel):
    retrieved_count: int | None = Field(default=None, ge=0)
    web_evidence: list[WebEvidence] = Field(default_factory=list, max_length=5)
    web_checks: list[WebCheck] = Field(default_factory=list, max_length=6)
    web_warning: str | None = None
    research_scope: Literal["library", "article_only", "web", "mixed"] = "library"
    status: Literal["completed", "failed"]
    failed_step: Literal["research", "writer", "verification"] | None = None
    question: str = Field(max_length=1000)
    paragraph_index: int = Field(ge=0)
    paragraph_text: str
    short_answer: str | None = None
    explanation: str | None = None
    evidence: list[EvidenceItem] = Field(max_length=100)
    verification: VerificationResult | None = None
    error_message: str | None = None


class SavedGuide(BaseModel):
    work_id: UUID
    cards: list[SavedGuideCard] = Field(min_length=1, max_length=5)
    needs_review: list[bool] = Field(min_length=1, max_length=5)

    @model_validator(mode="after")
    def matching_flags(self):
        if len(self.cards) != len(self.needs_review):
            raise ValueError("每张导读卡必须有核查标记")
        return self


class WorkPayload(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    title: str = Field(min_length=1, max_length=255)
    content: str = Field(min_length=1, max_length=100_000)
    project_id: UUID | None = None
    kind: Literal["article", "diagram", "guide"] = "article"
    data: dict | None = None

    @model_validator(mode="after")
    def validate_snapshot(self):
        if self.kind == "article":
            if self.data is not None:
                doc = self.data.get("doc")
                if (
                    set(self.data) != {"doc"}
                    or not isinstance(doc, dict)
                    or doc.get("type") != "doc"
                    or not isinstance(doc.get("content"), list)
                ):
                    raise ValueError("文章排版需提供有效的富文本文档")
                if len(json.dumps(self.data, ensure_ascii=False)) > 500_000:
                    raise ValueError("文章排版数据过大")
        else:
            if self.data is None:
                raise ValueError("缺少可编辑作品数据")
            schema = Diagram if self.kind == "diagram" else SavedGuide
            snapshot = schema.model_validate(self.data)
            if len(snapshot.model_dump_json()) > 500_000:
                raise ValueError("作品数据过大")
            if self.kind == "diagram" and not 1 <= len(snapshot.nodes) <= 10:
                raise ValueError("图解需包含 1–10 个节点")
            self.data = snapshot.model_dump(mode="json")
        return self


class WorkOut(WorkPayload):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    created_at: datetime
    updated_at: datetime
