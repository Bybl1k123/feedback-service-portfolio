from unittest.mock import patch, MagicMock
from tests.conftest import *

def test_submit_feedback_success(client):
    with patch("app.services.feedback_service.send_feedback_email") as mock_task:
        mock_task.delay.return_value = MagicMock(id="task-123")
        resp = client.post("/api/v1/feedback", json={
            "client_name": "Иван",
            "phone": "+79991234567",
            "email": "ivan@example.com",
        })
    assert resp.status_code == 200
    data = resp.json()
    assert data["deduplicated"] is False
    assert data["task_id"] == "task-123"


def test_submit_feedback_without_phone(client):
    with patch("app.services.feedback_service.send_feedback_email") as mock_task:
        mock_task.delay.return_value = MagicMock(id="task-456")
        resp = client.post("/api/v1/feedback", json={
            "client_name": "Пётр",
            "email": "petr@example.com",
        })
    assert resp.status_code == 200


def test_deduplication_returns_no_new_task(client, patch_redis):
    patch_redis.set.return_value = None

    with patch("app.services.feedback_service.send_feedback_email") as mock_task:
        resp = client.post("/api/v1/feedback", json={
            "client_name": "Иван",
            "email": "ivan@example.com",
        })

    assert resp.status_code == 200
    assert resp.json()["deduplicated"] is True
    assert resp.json()["task_id"] is None
    mock_task.delay.assert_not_called()


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}