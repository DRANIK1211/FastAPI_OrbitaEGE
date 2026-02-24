from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models.task import Task
from app.models.answer import Answer
from app.models.user import User
from app.schemas.answer import AnswerCreate, AnswerOut
from app.services.gigachat import GigachatService
from app.services.adaptive import update_user_level
from app.api import deps  # создадим позже

router = APIRouter(prefix="/answers", tags=["answers"])


@router.post("/", response_model=AnswerOut)
async def check_answer(
        answer_in: AnswerCreate,
        background_tasks: BackgroundTasks,
        db: AsyncSession = Depends(get_db),
        giga: GigachatService = Depends(deps.get_gigachat_service)
):
    # Получаем задание
    task = await db.get(Task, answer_in.task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    # Проверяем правильность (простое сравнение)
    is_correct = (
            answer_in.answer.strip().lower() == task.correct_answer.strip().lower()
    ) if task.correct_answer else False
    # Получаем пояснение от GigaChat
    explanation = await giga.explain(task_text=task.text,user_answer=answer_in.answer,is_correct=is_correct)
    # Сохраняем ответ
    answer = Answer(
        user_id=answer_in.user_id,
        task_id=answer_in.task_id,
        user_answer=answer_in.answer,
        is_correct=is_correct,
        explanation=explanation
    )
    db.add(answer)
    await db.commit()
    await db.refresh(answer)
    # Обновляем уровень пользователя в фоне
    background_tasks.add_task(update_user_level, db, answer_in.user_id, is_correct)
    return answer
