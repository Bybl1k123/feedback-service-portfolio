import logging
import smtplib
from email.message import EmailMessage

from app.celery_app.celery import celery_app
from app.config import settings

logger = logging.getLogger(__name__)


@celery_app.task(
    bind=True,
    max_retries=3,
    default_retry_delay=30,
    acks_late=True,
)
def send_feedback_email(self, client_name: str, phone: str, email: str) -> None:
    msg = EmailMessage()
    msg["From"] = str(settings.SMTP_LOGIN)
    msg["To"] = str(settings.MASTER_POST_MAIL)
    msg["Subject"] = f"Новая заявка обратной связи от {client_name}"
    msg.set_content(
        f"Имя клиента: {client_name}\n"
        f"Телефон: {phone}\n"
        f"Почта: {email}\n"
    )

    try:
        with smtplib.SMTP_SSL(
            host=settings.SMTP_HOST,
            port=settings.SMTP_PORT,
            timeout=15,
        ) as smtp:
            smtp.login(
                user=str(settings.SMTP_LOGIN),
                password=settings.SMTP_PASSWORD.get_secret_value(),
            )
            smtp.send_message(msg)
        logger.info("Feedback email sent for client %s", email)
    except Exception as exc:
        logger.exception("SMTP send failed")
        raise self.retry(exc=exc)