from unittest.mock import patch, MagicMock
from tests.conftest import *

def test_send_email_success():
    with patch("app.celery_app.tasks.smtplib.SMTP_SSL") as mock_smtp:
        smtp_instance = MagicMock()
        mock_smtp.return_value.__enter__.return_value = smtp_instance

        from app.celery_app.tasks import send_feedback_email
        send_feedback_email.run("Иван", "+7999", "ivan@example.com")

    smtp_instance.login.assert_called_once()
    smtp_instance.send_message.assert_called_once()