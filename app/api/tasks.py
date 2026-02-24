from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import random
from app.database import get_db
from app.models import Answer
from app.models.user import User
from app.models.task import Task
from app.schemas.task import TaskOut

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get("/next", response_model=TaskOut)
async def get_next_task(
        user_id: int = Query(..., description="ID пользователя"),
        subject: str = Query(None, description="Фильтр по предмету (опционально)"),
        db: AsyncSession = Depends(get_db)
):
    """
    Возвращает следующее задание для пользователя с учётом его текущего уровня.
    Можно указать предмет для фильтрации.
    """
    user = await db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    # Получаем ID уже решённых заданий
    solved_result = await db.execute(
        select(Answer.task_id).where(Answer.user_id == user_id)
    )
    solved_ids = {row[0] for row in solved_result.all()}
    # Базовый фильтр: не решённые задания
    base_filter = Task.id.notin_(solved_ids) if solved_ids else True
    # Если указан предмет, добавляем условие
    if subject:
        base_filter = (base_filter) & (Task.subject == subject)
    # Сначала ищем задания текущего уровня
    query = select(Task).where((Task.level == user.current_level) & base_filter)
    result = await db.execute(query)
    tasks = result.scalars().all()
    # Если заданий текущего уровня нет, берём любые другие подходящие (без учёта уровня)
    if not tasks:
        query = select(Task).where(base_filter)
        result = await db.execute(query)
        tasks = result.scalars().all()
    if not tasks:
        raise HTTPException(status_code=404, detail="Нет доступных заданий")
    return random.choice(tasks)


@router.get("/", response_model=list[TaskOut])
async def get_tasks(
        subject: str = Query(None, description="Фильтр по предмету"),
        level: int = Query(None, ge=1, le=3, description="Фильтр по уровню сложности"),
        db: AsyncSession = Depends(get_db)
):
    query = select(Task)
    if subject:
        query = query.where(Task.subject == subject)
    if level:
        query = query.where(Task.level == level)
    result = await db.execute(query)
    tasks = result.scalars().all()
    return tasks


@router.get("/{task_id}", response_model=TaskOut)
async def get_task(task_id: int, db: AsyncSession = Depends(get_db)):
    task = await db.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


