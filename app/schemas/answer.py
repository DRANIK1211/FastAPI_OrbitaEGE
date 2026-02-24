from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class AnswerCreate(BaseModel):
    user_id: int
    task_id: int
    answer: str


class AnswerOut(BaseModel):
    id: int
    user_id: int
    task_id: int
    user_answer: str
    is_correct: bool
    explanation: Optional[str]
    timestamp: datetime

    class Config:
        from_attributes = True
