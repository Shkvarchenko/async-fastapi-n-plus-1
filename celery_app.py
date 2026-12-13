import os
from celery import Celery

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = os.getenv("REDIS_PORT", "6379")

BROKER_URL = f"redis://{REDIS_HOST}:{REDIS_PORT}/1"
BACKEND_URL = f"redis://{REDIS_HOST}:{REDIS_PORT}/2"

celery_app = Celery(
    "fastapi_worker",
    broker=BROKER_URL,
    backend=BACKEND_URL,
    include=["tasks"]
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Europe/Moscow",
    enable_utc=True,
)