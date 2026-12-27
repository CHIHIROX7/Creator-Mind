"""API contracts for conversation and message management."""

from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ConversationCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(default="新对话", min_length=1, max_length=200)


class ConversationUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(min_length=1, max_length=200)


class ConversationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    created_at: datetime
    updated_at: datetime


class MessageCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    role: Literal["user"] = "user"
    content: str = Field(min_length=1, max_length=20000)


class MessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    conversation_id: UUID
    role: str
    content: str
    created_at: datetime
    request_id: UUID | None = None
    workflow_result: dict[str, Any] | None = None


class ChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    request_id: UUID
    content: str = Field(min_length=1, max_length=12000)
    mode: Literal["auto", "chat", "create_content", "retrieve_material", "fact_check"] = "auto"
    use_sources: bool = False
    source_ids: list[UUID] | None = Field(default=None, max_length=100)
    search_mode: Literal["semantic", "keyword"] = "keyword"


class ChatReply(BaseModel):
    user_message: MessageOut
    assistant_message: MessageOut | None = None
    status: Literal["completed", "needs_clarification", "failed"]
    error_message: str | None = None
