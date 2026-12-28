from fastapi import APIRouter

from app.api.routes import (
    article,
    auth,
    chat,
    conversations,
    diagrams,
    guides,
    health,
    shared_materials,
    sources,
    workflow,
    works,
    writer,
)

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(conversations.router)
api_router.include_router(sources.router)
api_router.include_router(writer.router)
api_router.include_router(workflow.router)
api_router.include_router(article.router)
api_router.include_router(chat.router)
api_router.include_router(works.router)
api_router.include_router(guides.router)

api_router.include_router(diagrams.router)

api_router.include_router(shared_materials.router)
