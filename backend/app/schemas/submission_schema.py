"""
Defines the Submission Pydantic model for API responses
"""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class Submission(BaseModel):
    id: str
    assignment_id: str
    assignment_title: Optional[str] = None
    course_name: Optional[str] = None
    assignment_type: Optional[str] = None
    content: Optional[str] = None
    word_count: Optional[int] = None
    ai_score: Optional[float] = None
    ai_feedback: Optional[str] = None
    confidence_score: Optional[float] = None
    submitted_at: Optional[datetime] = None
    ai_tool_detected: Optional[str] = None
    ai_confidence: Optional[float] = None
    originality_score: Optional[float] = None

    class Config:
        orm_mode = True
