from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Teacher, Student
from app.auth import create_simple_token, hash_password
from pydantic import BaseModel

router = APIRouter()

class UserLogin(BaseModel):
    email: str
    password: str
    role: str

# Frontend login endpoint at /auth/login
@router.post("/auth/login")
async def frontend_login(user_data: UserLogin, db: Session = Depends(get_db)):
    """Frontend login endpoint"""
    if user_data.role == "teacher":
        user = db.query(Teacher).filter(Teacher.email == user_data.email).first()
    else:
        user = db.query(Student).filter(Student.email == user_data.email).first()
    
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    hashed_password = hash_password(user_data.password)
    if user.password_hash != hashed_password:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Create access token
    token_data = {
        "id": user.id,
        "email": user.email,
        "name": user.name,
        "role": user_data.role
    }
    access_token = create_simple_token(token_data)
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": token_data
    }

# Handle GET requests
@router.get("/auth/login")
async def get_login():
    return {"message": "Use POST to login"}
