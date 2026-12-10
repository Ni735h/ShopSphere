
import os

from celery import Celery

BROKER_URL = os.getenv(
    "CELERY_BROKER_URL",
    "redis://localhost:6379/1"
)

RESULT_BACKEND = os.getenv(
    "CELERY_RESULT_BACKEND",
    "redis://localhost:6379/2"
)

celery_app = Celery(
    "shopsphere",
    broker=BROKER_URL,
    backend=RESULT_BACKEND,
    include=["app.tasks.order_tasks"]
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Kolkata",
    enable_utc=True,
    task_track_started=True
)
