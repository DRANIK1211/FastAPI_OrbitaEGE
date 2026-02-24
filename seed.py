# seed.py
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from app.models.task import Task
from app.database import Base


async def seed():
    # Создаём движок (такой же как в приложении)
    engine = create_async_engine("sqlite+aiosqlite:///./exam_prep.db", echo=True)

    # Создаём сессию
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session() as session:
        async with session.begin():
            # Создаём задания
            tasks = [
                Task(
                    subject="Математика",
                    topic="Производная",
                    text="Найдите производную функции f(x) = x^2 + 3x - 5",
                    level=2,
                    correct_answer="2x + 3",
                    explanation="Производная суммы равна сумме производных. Производная x^2 = 2x, производная 3x = 3, производная -5 = 0."
                ),
                Task(
                    subject="Русский язык",
                    topic="Ударения",
                    text="В каком слове верно выделена буква, обозначающая ударный гласный звук? А) звОнит Б) катАлог В) тОрты Г) нАчал",
                    level=1,
                    correct_answer="В",
                    explanation="Правильно: тОрты. В остальных случаях ударение падает на другие слоги: звонИт, каталОг, начАл."
                ),
                Task(
                    subject="Информатика",
                    topic="Системы счисления",
                    text="Переведите число 42 из десятичной в двоичную систему счисления.",
                    level=2,
                    correct_answer="101010",
                    explanation="42 / 2 = 21 (0), 21 / 2 = 10 (1), 10 / 2 = 5 (0), 5 / 2 = 2 (1), 2 / 2 = 1 (0), 1 / 2 = 0 (1). Читаем остатки снизу вверх: 101010."
                ),
            ]
            session.add_all(tasks)
            # commit произойдёт автоматически при выходе из session.begin()

    print("✅ Задания успешно добавлены в базу данных!")


if __name__ == "__main__":
    asyncio.run(seed())