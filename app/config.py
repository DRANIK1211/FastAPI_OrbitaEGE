# app/config.py
from pydantic_settings import BaseSettings
import uuid
from typing import Optional


class Settings(BaseSettings):
    # База данных (SQLite)
    DATABASE_URL: str = "sqlite+aiosqlite:///./exam_prep.db"

    # GigaChat
    GIGACHAT_CREDENTIALS: str = "OGY2MmJhYjgtMzRmYS00NTQ4LWEwNDQtMzBhYTE3NGU5NjVhOjhlNjAxYzUwLTM1YjYtNDZkNy1hNzNiLTU2ODc1MDQ5MzFiMw=="
    GIGACHAT_RQUID: str = "82880fed-82d7-4d9a-81c3-04c5a53e3b50"
    GIGACHAT_AUTH_URL: str = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"
    GIGACHAT_API_URL: str = "https://gigachat.devices.sberbank.ru/api/v1/chat/completions"

    # Telegram для уведомлений (опционально)
    TELEGRAM_BOT_TOKEN: Optional[str] = None
    TELEGRAM_CHAT_ID: Optional[str] = None

    # Прочее
    SECRET_KEY: str = "default-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    class Config:
        env_file = ".env"

settings = Settings()
