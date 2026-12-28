from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

Template = Literal["flowchart", "timeline"]
NodeShape = Literal["rounded", "pill", "diamond", "hexagon", "document"]


class DiagramRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    input_type: Literal["work", "source"]
    input_id: UUID
    template: Template
    focus: str = Field(default="", max_length=200)


class Evidence(BaseModel):
    id: str
    excerpt: str
    location: str
    chunk_id: UUID | None = None


class NodeText(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    text: str = Field(min_length=1, max_length=80)
    time: str | None = Field(None, max_length=24)
    evidence_ids: list[str] = Field(default_factory=list, max_length=4)


class Generated(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    title: str = Field(min_length=1, max_length=60)
    nodes: list[NodeText] = Field(min_length=1, max_length=10)


class DiagramNode(NodeText):
    order: int
    status: Literal["supported", "needs_review"]
    shape: NodeShape = "rounded"


class Diagram(BaseModel):
    title: str
    template: Template
    input_type: Literal["work", "source"]
    input_id: UUID
    source_title: str
    scope: str
    nodes: list[DiagramNode]
    evidence: list[Evidence]
