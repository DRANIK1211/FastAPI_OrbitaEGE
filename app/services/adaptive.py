from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.user import User
from app.models.answer import Answer


async def update_user_level(db: AsyncSession, user_id: int, last_correct: bool):
    # Получаем последние 5 ответов пользователя
    result = await db.execute(
        select(Answer)
        .where(Answer.user_id == user_id)
        .order_by(Answer.timestamp.desc())
        .limit(5)
    )
    recent_answers = result.scalars().all()

    if len(recent_answers) < 3:
        return

    correct_count = sum(1 for a in recent_answers if a.is_correct)
    ratio = correct_count / len(recent_answers)

    user = await db.get(User, user_id)
    if not user:
        return

    if ratio > 0.8 and user.current_level < 3:
        user.current_level += 1
    elif ratio < 0.4 and user.current_level > 1:
        user.current_level -= 1

    await db.commit()
