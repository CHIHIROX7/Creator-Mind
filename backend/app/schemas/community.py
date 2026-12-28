from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator


class CommunityPublish(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    kind: Literal["work", "material"]
    work_id: UUID | None = None
    source_id: UUID | None = None
    title: str | None = Field(default=None, min_length=1, max_length=255)
    description: str = Field(default="", max_length=2000)
    allow_download: bool = False

    @model_validator(mode="after")
    def one_asset(self):
        if self.kind == "work" and (self.work_id is None or self.source_id is not None):
            raise ValueError("发布作品时需选择一个作品")
        if self.kind == "material" and (self.source_id is None or self.work_id is not None):
            raise ValueError("发布素材时需选择一个素材")
        return self


class CommunityEdit(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    title: str = Field(min_length=1, max_length=255)
    title: str = Field(min_length=1, max_length=255)
    description: str = Field(max_length=2000)
    allow_download: bool


class CommunityCommentIn(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    content: str = Field(min_length=1, max_length=2000)


class DirectMessageIn(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    content: str = Field(min_length=1, max_length=4000)
