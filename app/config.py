from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr, EmailStr


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_PORT: int = 8000
    APP_HOST: str = "0.0.0.0"

    CELERY_BROKER_URL: str = "redis://redis:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://redis:6379/0"

    DEDUP_TTL_SECONDS: int = 300

    MASTER_POST_MAIL: EmailStr
    SMTP_LOGIN: EmailStr
    SMTP_PASSWORD: SecretStr
    SMTP_HOST: str = "smtp.yandex.ru"
    SMTP_PORT: int = 465


settings = Settings()