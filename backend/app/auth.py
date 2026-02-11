from fastapi import Depends, HTTPException, status, Header
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Teacher, Student
import hashlib
import base64
import json
from datetime import datetime, timedelta

def create_access_token(user_data: dict):
    """Create a simple base64 encoded token for development"""
    token_data = {
        "id": user_data["id"],
        "email": user_data["email"],
        "name": user_data["name"],
        "role": user_data["role"],
        "exp": (datetime.utcnow() + timedelta(days=7)).isoformat()
    }
    token_json = json.dumps(token_data)
    token_bytes = token_json.encode('utf-8')
    return base64.b64encode(token_bytes).decode('utf-8')

def verify_token(token: str):
    """Verify simple base64 encoded token"""
    try:
        token_bytes = base64.b64decode(token)
        token_data = json.loads(token_bytes.decode('utf-8'))
        
        exp_time = datetime.fromisoformat(token_data["exp"])
        if datetime.utcnow() > exp_time:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has expired"
            )
        
        return token_data
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )

async def get_current_user(
    authorization: str = Header(None),
    db: Session = Depends(get_db)
):
    """Get current user from Authorization header"""
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authorization header required"
        )
    
    try:
        if authorization.startswith("Bearer "):
            token = authorization[7:]
        else:
            token = authorization
        
        payload = verify_token(token)
        user_id = payload.get("id")
        user_role = payload.get("role")
        
        if user_role == "teacher":
            user = db.query(Teacher).filter(Teacher.id == user_id).first()
        elif user_role == "student":
            user = db.query(Student).filter(Student.id == user_id).first()
        else:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid user role"
            )
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found"
            )
        
        return {
            "id": user.id,
            "email": user.email,
            "name": user.name,
            "role": user_role
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication failed"
        )

def get_current_teacher(current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "teacher":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Teacher access required"
        )
    return current_user

def get_current_student(current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "student":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Student access required"
        )
    return current_user

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

create_simple_token = create_access_token
verify_simple_token = verify_token
