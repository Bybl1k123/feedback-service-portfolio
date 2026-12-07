# Feedback Service

Сервис обратной связи на FastAPI, Celery и Redis с дедупликацией и асинхронной отправкой писем.

# Запуск

1. `cp .env.example .env` - заполните `MASTER_POST_MAIL`, `SMTP_LOGIN`, `SMTP_PASSWORD` (пароль приложения Яндекс).
2. `docker compose up --build`
3. Документация доступна по адресу: http://localhost:8000/docs

# Тесты

```bash
docker compose run --rm api pytest

### 15. Тесты

**`tests/conftest.py`**
```python
import pytest
from unittest.mock import MagicMock, patch
from fastapi.testclient import TestClient

from app.main import app
from app.services.feedback_service import FeedbackService


@pytest.fixture
def mock_redis():
    r = MagicMock()
    r.set.return_value = True
    return r


@pytest.fixture
def service(mock_redis):
    return FeedbackService(redis_client=mock_redis)


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture(autouse=True)
def patch_redis(mock_redis):
    with patch("app.services.feedback_service.get_redis", return_value=mock_redis):
        yield mock_redis