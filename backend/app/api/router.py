from fastapi import APIRouter

from app.api.routes import auth, conversations, health, sources, writer

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(conversations.router)
api_router.include_router(sources.router)
api_router.include_router(writer.router)
