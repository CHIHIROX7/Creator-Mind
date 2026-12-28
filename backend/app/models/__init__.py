"""Import ORM models here so Alembic can discover their metadata."""

from app.models.audit import AuditEvent
from app.models.auth_session import AuthSession
from app.models.conversation import Conversation, Message
from app.models.conversation_memory import AgentMemory, ConversationSummary
from app.models.community import CommunityComment, CommunityFavorite, CommunityLike, CommunityPost, DirectMessage
from app.models.job import CreationJob
from app.models.source import Source, SourceChunk
from app.models.user import User
from app.models.work import Project, Work

__all__ = [
    "AgentMemory",
    "AuditEvent",
    "AuthSession",
    "Conversation",
    "CreationJob",
    "ConversationSummary",
    "CommunityComment",
    "CommunityFavorite",
    "CommunityLike",
    "CommunityPost",
    "DirectMessage",
    "Message",
    "Source",
    "SourceChunk",
    "User",
    "Work",
    "Project",
]
