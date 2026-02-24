from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional


class FeedbackCreate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    message: str


class FeedbackOut(BaseModel):
    id: int
    name: Optional[str]
    email: Optional[EmailStr]
    message: str
    created_at: datetime

    class Config:
        from_attributes = True
