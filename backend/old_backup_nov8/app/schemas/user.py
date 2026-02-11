# backend/app/schemas/user.py
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import uuid

# Schema for user registration
class UserCreate(BaseModel):
    full_name: str
    email: str
    password: str
    role: str
    institution: str

# Schema for user response (what we send back to frontend)
class UserResponse(BaseModel):
    id: uuid.UUID
    email: str
    full_name: str
    role: str
    institution: str
    is_verified: bool
    created_at: datetime

    class Config:
        from_attributes = True

# Schema for login
class UserLogin(BaseModel):
    email: str
    password: str

# Schema for token response
class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse
