from pydantic import BaseModel
from typing import Optional


class TaskOut(BaseModel):
    id: int
    subject: str
    topic: Optional[str] = None
    text: str
    level: int

    class Config:
        from_attributes = True


class TaskWithAnswer(TaskOut):
    correct_answer: str
    explanation: Optional[str]