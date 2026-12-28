from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

Template = Literal["flowchart", "timeline", "outline"]
FontFamily = Literal["Microsoft YaHei", "SimSun", "KaiTi", "SimHei", "Arial", "Georgia"]
NodeShape = Literal["rounded", "pill", "diamond", "hexagon", "document"]


class DiagramRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    input_type: Literal["work", "source"]
    input_id: UUID
    template: Literal["auto", "flowchart", "timeline", "outline"]
    focus: str = Field(default="", max_length=200)
    shared_categories: list[str] | None = Field(default=None, max_length=13)


class Evidence(BaseModel):
    id: str
    excerpt: str
    location: str
    chunk_id: UUID | None = None
    source_url: str | None = None


class NodeText(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    heading: str | None = Field(default=None, min_length=1, max_length=20)
    text: str = Field(min_length=1, max_length=80)
    time: str | None = Field(None, max_length=24)
    evidence_ids: list[str] = Field(default_factory=list, max_length=4)


class Generated(BaseModel):
    structure: Template | None = None
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    title: str = Field(min_length=1, max_length=60)
    nodes: list[NodeText] = Field(min_length=1, max_length=10)


class NodePosition(BaseModel):
    x: float = Field(ge=0, le=4000, allow_inf_nan=False)
    y: float = Field(ge=0, le=4000, allow_inf_nan=False)


class TextOffset(BaseModel):
    x: float = Field(ge=-600, le=600, allow_inf_nan=False)
    y: float = Field(ge=-600, le=600, allow_inf_nan=False)


class DiagramNode(NodeText):
    order: int
    status: Literal["supported", "needs_review"]
    label_override: str | None = Field(default=None, max_length=100)
    note_override: str | None = Field(default=None, max_length=200)
    fill: str = Field(default="#ffffff", pattern=r"^#[0-9a-fA-F]{6}$")
    stroke: str = Field(default="#bfd0b1", pattern=r"^#[0-9a-fA-F]{6}$")
    text_color: str | None = Field(default=None, pattern=r"^#[0-9a-fA-F]{6}$")
    bold: bool = False
    italic: bool = False
    font_family: FontFamily | None = None
    shape: NodeShape = "rounded"
    text_offset: TextOffset | None = None
    height: int | None = Field(default=None, ge=120, le=1800)
    width: int | None = Field(default=None, ge=180, le=600)
    font_size: int = Field(default=20, ge=14, le=32)
    position: NodePosition | None = None


class DiagramConnection(BaseModel):
    color: str = Field(default="#34786b", pattern=r"^#[0-9a-fA-F]{6}$")
    line_width: int = Field(default=2, ge=1, le=8)
    label: str = Field(default="", max_length=100)
    bend: NodePosition | None = None
    dashed: bool = False
    arrow: bool = True


class DiagramAppearance(BaseModel):
    background: str = Field(default="#f9fcf8", pattern=r"^#[0-9a-fA-F]{6}$")
    pattern: Literal["plain", "grid", "dots"] = "plain"
    font_family: FontFamily = "Microsoft YaHei"
    text_color: str = Field(default="#153832", pattern=r"^#[0-9a-fA-F]{6}$")
    accent_color: str = Field(default="#117263", pattern=r"^#[0-9a-fA-F]{6}$")
    title_color: str = Field(default="#153832", pattern=r"^#[0-9a-fA-F]{6}$")
    title_size: int = Field(default=32, ge=20, le=60)
    header_text: str | None = Field(default=None, max_length=200)
    footer_text: str | None = Field(default=None, max_length=1000)


class Diagram(BaseModel):
    appearance: DiagramAppearance = Field(default_factory=DiagramAppearance)
    connections: list[DiagramConnection] = Field(default_factory=list, max_length=9)
    orientation: Literal["horizontal", "vertical"] = "horizontal"
    title: str
    template: Template
    input_type: Literal["work", "source"]
    input_id: UUID
    source_title: str
    scope: str
    nodes: list[DiagramNode]
    evidence: list[Evidence]
