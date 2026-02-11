"""
Defines the User Pydantic model for authenticated users
"""
from pydantic import BaseModel
from typing import Optional


class User(BaseModel):
    id: str
    email: str
    name: Optional[str] = None
    role: Optional[str] = "student"  # can be 'student' or 'teacher'

    class Config:
        orm_mode = True
