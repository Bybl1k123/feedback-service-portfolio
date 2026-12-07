import logging
from typing import Optional

from redis import Redis

from app.config import settings
from app.schemas import FeedbackRequest
from app.celery_app.tasks import send_feedback_email

logger = logging.getLogger(__name__)

_redis: Optional[Redis] = None


def get_redis() -> Redis:
    global _redis
    if _redis is None:
        _redis = Redis.from_url(settings.CELERY_BROKER_URL, decode_responses=True)
    return _redis


class FeedbackService:
    def __init__(self, redis_client: Optional[Redis] = None):
        self.redis = redis_client or get_redis()

    def _dedup_key(self, email: str) -> str:
        return f"feedback:dedup:{email.lower()}"

    def submit_feedback(self, payload: FeedbackRequest) -> dict:
        email = payload.email.lower()
        dedup_key = self._dedup_key(email)

        is_new = self.redis.set(
            dedup_key,
            "1",
            nx=True,
            ex=settings.DEDUP_TTL_SECONDS,
        )

        if not is_new:
            logger.info("Duplicate feedback from %s within TTL window", email)
            return {
                "status": "accepted",
                "message": "Заявка уже была отправлена недавно. Повторная отправка не требуется.",
                "task_id": None,
                "deduplicated": True,
            }

        task = send_feedback_email.delay(
            client_name=payload.client_name,
            phone=payload.phone or "—",
            email=str(payload.email),
        )

        logger.info("Feedback task queued: task_id=%s email=%s", task.id, email)
        return {
            "status": "accepted",
            "message": "Заявка принята и будет обработана.",
            "task_id": task.id,
            "deduplicated": False,
        }