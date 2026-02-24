from sqlalchemy import Column, Integer, String, Text
from app.database import Base

class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    subject = Column(String(50), nullable=False)
    topic = Column(String(100))
    text = Column(Text, nullable=False)
    level = Column(Integer, default=2)
    correct_answer = Column(String(500))
    explanation = Column(Text)