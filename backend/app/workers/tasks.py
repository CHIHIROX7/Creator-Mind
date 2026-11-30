import asyncio

from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.config import settings
from app.services.source_index import index_next_source
from app.workers.celery_app import celery_app


@celery_app.task(name="system.ping")
def ping() -> dict[str, str]:
    """Small smoke-test task for validating the worker and broker."""
    return {"status": "ok"}


async def _index_pending_material() -> None:
    # Each Celery invocation has a new event loop.
    engine = create_async_engine(settings.database_url, poolclass=NullPool, hide_parameters=True)
    sessions = async_sessionmaker(engine, expire_on_commit=False)
    try:
        async with sessions() as db:
            await index_next_source(db)
    finally:
        await engine.dispose()


@celery_app.task(name="sources.index_pending", ignore_result=True, time_limit=300)
def index_pending_material() -> None:
    """Claim and process at most one persisted indexing request."""
    if settings.embedding_model:
        asyncio.run(_index_pending_material())
