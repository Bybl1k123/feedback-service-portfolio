import os
import pytest
from unittest.mock import MagicMock, patch
from fastapi.testclient import TestClient

os.environ["MASTER_POST_MAIL"] = "test@example.com"
os.environ["SMTP_LOGIN"] = "test@example.com"
os.environ["SMTP_PASSWORD"] = "testpassword"

from app.main import app
from app.services.feedback_service import FeedbackService

@pytest.fixture(scope="session")
def mock_redis():
    r = MagicMock()
    r.set.return_value = True
    return r

@pytest.fixture(scope="session")
def service(mock_redis):
    return FeedbackService(redis_client=mock_redis)

@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        yield c

@pytest.fixture(autouse=True)
def patch_redis(mock_redis):
    with patch("app.services.feedback_service.get_redis", return_value=mock_redis):
        yield mock_redis