# ============================================================
# 📘 GAIA Teacher Schemas
# Handles all Pydantic models for Courses & Assignments
# ============================================================

from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


# ✅ COURSE SCHEMA
class CourseCreate(BaseModel):
    id: str                       # UUIDs stored as string
    name: str
    code: str
    description: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True    # replaces orm_mode in Pydantic v2


# ✅ ASSIGNMENT SCHEMA
class AssignmentCreate(BaseModel):
    id: str
    title: str
    description: Optional[str] = None
    assignment_type: Optional[str] = None
    due_date: Optional[datetime] = None
    course_id: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True