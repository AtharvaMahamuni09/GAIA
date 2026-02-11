from fastapi import APIRouter, Depends, HTTPException, Form
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Teacher, Student
from app.auth import create_access_token, hash_password, get_current_user
from pydantic import BaseModel

router = APIRouter()

class UserLogin(BaseModel):
    email: str
    password: str
    role: str

class UserRegister(BaseModel):
    name: str
    email: str
    password: str
    role: str

@router.post("/auth/login")
async def login(
    email: str = Form(...),
    password: str = Form(...),
    role: str = Form(...),
    db: Session = Depends(get_db)
):
    """Login endpoint"""
    print(f"🔐 Login attempt - Email: {email}, Role: {role}")
    
    if role == "teacher":
        user = db.query(Teacher).filter(Teacher.email == email).first()
    else:
        user = db.query(Student).filter(Student.email == email).first()
    
    if not user:
        print("❌ User not found")
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    hashed_password = hash_password(password)
    if user.password_hash != hashed_password:
        print("❌ Password incorrect")
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token_data = {
        "id": user.id,
        "email": user.email,
        "name": user.name,
        "role": role
    }
    access_token = create_access_token(token_data)
    
    print(f"✅ Login successful for: {user.name}")
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": token_data
    }

@router.post("/api/auth/login")
async def json_login(user_data: UserLogin, db: Session = Depends(get_db)):
    """JSON login endpoint"""
    if user_data.role == "teacher":
        user = db.query(Teacher).filter(Teacher.email == user_data.email).first()
    else:
        user = db.query(Student).filter(Student.email == user_data.email).first()
    
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    hashed_password = hash_password(user_data.password)
    if user.password_hash != hashed_password:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token_data = {
        "id": user.id,
        "email": user.email,
        "name": user.name,
        "role": user_data.role
    }
    access_token = create_access_token(token_data)
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": token_data
    }

@router.get("/auth/login")
async def get_login():
    return {"message": "Use POST to login"}

@router.post("/api/auth/register")
async def register(user_data: UserRegister, db: Session = Depends(get_db)):
    """User registration"""
    if user_data.role == "teacher":
        existing_user = db.query(Teacher).filter(Teacher.email == user_data.email).first()
    else:
        existing_user = db.query(Student).filter(Student.email == user_data.email).first()
    
    if existing_user:
        raise HTTPException(status_code=400, detail="User already exists")
    
    hashed_password = hash_password(user_data.password)
    
    if user_data.role == "teacher":
        new_user = Teacher(
            name=user_data.name,
            email=user_data.email,
            password_hash=hashed_password
        )
    else:
        new_user = Student(
            name=user_data.name,
            email=user_data.email,
            password_hash=hashed_password
        )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return {
        "message": "User registered successfully",
        "user_id": new_user.id,
        "email": new_user.email,
        "role": user_data.role
    }

@router.get("/api/auth/me")
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    return current_user
