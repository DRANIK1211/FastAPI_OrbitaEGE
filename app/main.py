# app/main.py
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.database import engine
from app.models import user, task, answer, feedback
from app.api import tasks, answers, feedback as feedback_router, users
from app.utils.exceptions import http_exception_handler, unhandled_exception_handler
from fastapi.exceptions import HTTPException

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Действия при запуске и остановке приложения.
    """
    # При запуске: создаём таблицы и включаем поддержку внешних ключей для SQLite
    logger.info("Запуск приложения, инициализация базы данных...")
    async with engine.begin() as conn:
        # Включаем внешние ключи для SQLite (нужно выполнять при каждом соединении)
        await conn.execute(text("PRAGMA foreign_keys=ON"))
        # Создаём таблицы (если ещё не созданы)
        await conn.run_sync(user.Base.metadata.create_all)
        await conn.run_sync(task.Base.metadata.create_all)
        await conn.run_sync(answer.Base.metadata.create_all)
        await conn.run_sync(feedback.Base.metadata.create_all)
    logger.info("База данных готова.")
    yield
    # При остановке: закрываем соединения (движок закроется автоматически)
    logger.info("Остановка приложения.")

# Создаём экземпляр FastAPI
app = FastAPI(
    title="API для подготовки к ЕГЭ",
    description="Серверная часть мобильного приложения с AI-ассистентом GigaChat",
    version="1.0.0",
    lifespan=lifespan,
)

# Настройка CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # В продакшене заменить на конкретные домены
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключаем роутеры
app.include_router(tasks.router, prefix="/api")
app.include_router(answers.router, prefix="/api")
app.include_router(feedback_router.router, prefix="/api")
app.include_router(users.router, prefix="/api")

# Регистрируем обработчики исключений
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(Exception, unhandled_exception_handler)

# Корневой эндпоинт для проверки работоспособности
@app.get("/")
async def root():
    return {"message": "Сервер работает", "status": "ok"}

# Эндпоинт для проверки состояния
@app.get("/health")
async def health():
    return {"status": "healthy"}