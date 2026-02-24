from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models.feedback import Feedback
from app.schemas.feedback import FeedbackCreate
from app.utils.notify import send_telegram_notification

router = APIRouter(prefix="/feedback", tags=["feedback"])


@router.post("/", status_code=201)
async def create_feedback(
        feedback_in: FeedbackCreate,
        background_tasks: BackgroundTasks,
        db: AsyncSession = Depends(get_db)
):
    feedback = Feedback(**feedback_in.dict())
    db.add(feedback)
    await db.commit()

    # Отправляем уведомление в фоне
    if feedback_in.name or feedback_in.email:
        msg = f"Новый отзыв от {feedback_in.name or 'Аноним'} ({feedback_in.email or 'без email'}): {feedback_in.message}"
    else:
        msg = f"Новый анонимный отзыв: {feedback_in.message}"
    background_tasks.add_task(send_telegram_notification, msg)

    return {"message": "Feedback received"}
