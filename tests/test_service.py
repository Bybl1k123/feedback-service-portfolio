from unittest.mock import patch, MagicMock
from app.schemas import FeedbackRequest
from tests.conftest import *

def test_dedup_key_normalizes_email(service):
    assert service._dedup_key("IVAN@Example.COM") == "feedback:dedup:ivan@example.com"


def test_submit_calls_celery_with_correct_args(service, mock_redis):
    mock_redis.set.return_value = True
    payload = FeedbackRequest(client_name="Иван", phone="+7999", email="ivan@example.com")

    with patch("app.services.feedback_service.send_feedback_email") as mock_task:
        mock_task.delay.return_value = MagicMock(id="t1")
        result = service.submit_feedback(payload)

    mock_task.delay.assert_called_once_with(
        client_name="Иван", phone="+7999", email="ivan@example.com"
    )
    assert result["deduplicated"] is False


def test_submit_uses_dash_for_empty_phone(service, mock_redis):
    mock_redis.set.return_value = True
    payload = FeedbackRequest(client_name="Иван", email="ivan@example.com")

    with patch("app.services.feedback_service.send_feedback_email") as mock_task:
        mock_task.delay.return_value = MagicMock(id="t2")
        service.submit_feedback(payload)

    assert mock_task.delay.call_args.kwargs["phone"] == "—"


def test_dedup_blocks_task(service, mock_redis):
    mock_redis.set.return_value = None
    payload = FeedbackRequest(client_name="Иван", email="ivan@example.com")

    with patch("app.services.feedback_service.send_feedback_email") as mock_task:
        result = service.submit_feedback(payload)

    mock_task.delay.assert_not_called()
    assert result["deduplicated"] is True
    assert result["task_id"] is None