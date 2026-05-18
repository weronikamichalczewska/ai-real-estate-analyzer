"""Celery application configuration."""
from celery import Celery
from celery.schedules import crontab

from app.config import settings

celery_app = Celery(
    "real_estate",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=[
        "app.tasks.scraping_tasks",
        "app.tasks.ai_tasks",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Europe/Warsaw",
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    beat_schedule={
        "scrape-all-sources": {
            "task": "app.tasks.scraping_tasks.scrape_all_sources",
            "schedule": crontab(minute=0, hour="*/1"),  # Every hour
        },
        "run-ai-analysis": {
            "task": "app.tasks.ai_tasks.analyze_all_properties",
            "schedule": crontab(minute=30, hour="*/2"),  # Every 2 hours
        },
    },
)
