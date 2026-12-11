
from celery import Celery
from celery.schedules import crontab

from app.core.config import settings

celery_app = Celery(
    "ai_job_agent",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["app.tasks.discovery_tasks"],
)

celery_app.conf.update(
    timezone="Asia/Kolkata",
    enable_utc=True,
    task_track_started=True,
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    beat_schedule={
        "morning-job-discovery": {
            "task": "app.tasks.discovery_tasks.run_scheduled_discovery",
            "schedule": crontab(hour=9, minute=0),
        },
        "evening-job-discovery": {
            "task": "app.tasks.discovery_tasks.run_scheduled_discovery",
            "schedule": crontab(hour=18, minute=0),
        },
    },
)
