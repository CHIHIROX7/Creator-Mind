from celery import Celery

from app.core.config import settings

celery_app = Celery(
    "creatormind",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)
celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="Asia/Shanghai",
    enable_utc=True,
    task_track_started=True,
)
if settings.embedding_model:
    celery_app.conf.beat_schedule = {
        "index-pending-materials": {
            "task": "sources.index_pending",
            "schedule": 5.0,
            "options": {"expires": 10},
        },
    }
celery_app.autodiscover_tasks(["app.workers"])
