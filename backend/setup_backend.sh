#!/bin/bash

echo "🚀 Setting up GAIA Backend from Scratch..."

# Create directory structure
mkdir -p app/models app/routes app/static

# Create database.py
cat > app/database.py << 'DBEOF'
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

SQLALCHEMY_DATABASE_URL = "sqlite:///./gaia.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
DBEOF

# Create teacher_models.py
cat > app/models/teacher_models.py << 'MODELSEOF'
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class Course(Base):
    __tablename__ = "courses"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    code = Column(String(50), unique=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    assignments = relationship("Assignment", back_populates="course")

class Assignment(Base):
    __tablename__ = "assignments"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    assignment_type = Column(String(50), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False)
    due_date = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)
    course = relationship("Course", back_populates="assignments")
MODELSEOF

# Create auth_routes.py
cat > app/routes/auth_routes.py << 'AUTHEOF'
from fastapi import APIRouter, HTTPException, Request, Form
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, EmailStr
from typing import Literal
from uuid import uuid4

router = APIRouter(prefix="/auth", tags=["Auth"])

class LoginRequest(BaseModel):
    email: EmailStr
    user_type: Literal["teacher", "student"]

@router.post("/login")
async def login(request: Request, email: str = Form(...)):
    try:
        user_type = "teacher" if "teacher" in email.lower() else "student"
        
        if user_type == "teacher":
            return RedirectResponse(url="/teacher", status_code=303)
        else:
            return RedirectResponse(url="/student", status_code=303)
    except Exception as e:
        return RedirectResponse(url="/?error=login_failed", status_code=303)

@router.post("/api/login")
def api_login(body: LoginRequest):
    name_guess = body.email.split("@")[0].replace(".", " ").title()
    user = {
        "id": str(uuid4()),
        "email": body.email,
        "role": body.user_type,
        "name": name_guess or "User",
    }
    return {"success": True, "user": user}
AUTHEOF

# Create teacher_routes.py
cat > app/routes/teacher_routes.py << 'TEACHEREOF'
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from pydantic import BaseModel
from typing import List, Optional
from app.database import SessionLocal
from app.models.teacher_models import Course, Assignment

router = APIRouter(prefix="/api", tags=["Teacher"])

class CourseCreate(BaseModel):
    name: str
    code: str
    description: Optional[str] = None

class AssignmentCreate(BaseModel):
    course_id: int
    title: str
    description: Optional[str] = None
    due_date: Optional[str] = None

class QuestionGenerate(BaseModel):
    course_id: int
    topic: str
    question_type: str
    num_questions: int

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/dashboard/stats")
def get_dashboard_stats(db: Session = Depends(get_db)):
    total_courses = db.query(Course).count()
    total_assignments = db.query(Assignment).count()
    return {
        "total_courses": total_courses,
        "total_assignments": total_assignments,
        "total_submissions": 0, "analyzed_submissions": 0,
        "ai_detected": 0, "ai_percentage": 0, "original_submissions": 0
    }

@router.get("/courses")
def get_courses(db: Session = Depends(get_db)):
    courses = db.query(Course).order_by(Course.created_at.desc()).all()
    if not courses:
        demo_courses = [
            Course(name="GenAI", description="Generative AI Concepts", code="GENA1234"),
            Course(name="BigData", description="Big Data Analytics", code="BIGD5678"),
            Course(name="ML", description="Machine Learning Foundations", code="ML9999"),
        ]
        db.add_all(demo_courses)
        db.commit()
        courses = db.query(Course).order_by(Course.created_at.desc()).all()
    return [{"id": c.id, "name": c.name, "description": c.description, "code": c.code, "created_at": c.created_at.strftime("%Y-%m-%d %H:%M:%S") if c.created_at else None} for c in courses]

@router.post("/courses")
def create_course(course_data: CourseCreate, db: Session = Depends(get_db)):
    try:
        existing_course = db.query(Course).filter(Course.code == course_data.code).first()
        if existing_course:
            raise HTTPException(status_code=400, detail="Course code already exists")
        new_course = Course(name=course_data.name, code=course_data.code, description=course_data.description)
        db.add(new_course)
        db.commit()
        db.refresh(new_course)
        return {"id": new_course.id, "name": new_course.name, "code": new_course.code, "description": new_course.description, "created_at": new_course.created_at.strftime("%Y-%m-%d %H:%M:%S") if new_course.created_at else None}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"Error creating course: {str(e)}")

@router.post("/assignments")
def create_assignment(assignment_data: AssignmentCreate, db: Session = Depends(get_db)):
    try:
        course = db.query(Course).filter(Course.id == assignment_data.course_id).first()
        if not course:
            raise HTTPException(status_code=404, detail="Course not found")
        new_assignment = Assignment(course_id=assignment_data.course_id, title=assignment_data.title, description=assignment_data.description, assignment_type="manual", due_date=assignment_data.due_date)
        db.add(new_assignment)
        db.commit()
        db.refresh(new_assignment)
        return {"success": True, "message": "Assignment created successfully", "assignment_id": new_assignment.id}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"Error creating assignment: {str(e)}")

@router.get("/assignments")
def get_assignments(course_id: int = None, db: Session = Depends(get_db)):
    query = db.query(Assignment)
    if course_id:
        query = query.filter(Assignment.course_id == course_id)
    assignments = query.order_by(Assignment.created_at.desc()).all()
    return [{"id": a.id, "title": a.title, "description": a.description, "assignment_type": a.assignment_type, "due_date": a.due_date, "course_name": a.course.name if a.course else "Unknown", "course_id": a.course_id, "created_at": a.created_at.strftime("%Y-%m-%d %H:%M:%S") if a.created_at else None} for a in assignments]

@router.post("/generate-questions")
def generate_questions(question_data: QuestionGenerate, db: Session = Depends(get_db)):
    try:
        course = db.query(Course).filter(Course.id == question_data.course_id).first()
        if not course:
            raise HTTPException(status_code=404, detail="Course not found")
        questions = [f"Question {i+1}: Explain '{question_data.topic}' as it relates to {course.name}." for i in range(question_data.num_questions)]
        return {"success": True, "questions": questions, "course_name": course.name, "topic": question_data.topic}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error generating questions: {str(e)}")

@router.get("/submissions")
def get_submissions(db: Session = Depends(get_db)):
    courses = db.query(Course).all()
    if not courses:
        return {"submissions": []}
    mock_submissions = [{"id": i + 1, "student_name": f"Student {i + 1}", "assignment_title": f"Assignment for {course.name}", "course_name": course.name, "submitted_at": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"), "status": "Submitted", "ai_detection_score": f"{10 + i * 5}%"} for i, course in enumerate(courses[:3])]
    return {"submissions": mock_submissions}
TEACHEREOF

# Create student_routes.py
cat > app/routes/student_routes.py << 'STUDENTEOF'
from fastapi import APIRouter

router = APIRouter(prefix="/api/student", tags=["Student"])

@router.get("/dashboard")
def student_dashboard():
    return {"message": "Student dashboard data"}

@router.get("/assignments")
def get_student_assignments():
    return {"assignments": []}
STUDENTEOF

# Create ai_routes.py
cat > app/routes/ai_routes.py << 'AIEOF'
from fastapi import APIRouter

router = APIRouter(prefix="/api/ai", tags=["AI"])

@router.get("/health")
def ai_health():
    return {"status": "AI services running"}
AIEOF

# Create main.py
cat > app/main.py << 'MAINEOF'
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

# Import routers directly
from app.routes.teacher_routes import router as teacher_routes
from app.routes.student_routes import router as student_routes
from app.routes.auth_routes import router as auth_routes
from app.routes.ai_routes import router as ai_routes

from app.database import engine
from app.models.teacher_models import Base

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="GAIA - Generative AI Automated Assessment Platform",
    description="FastAPI backend for AI grading, course management, and student analytics.",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")

@app.get("/", include_in_schema=False)
def root_redirect():
    return FileResponse("app/static/login.html")

@app.get("/login", include_in_schema=False)
def serve_login():
    return FileResponse("app/static/login.html")

@app.get("/teacher", include_in_schema=False)
def serve_teacher():
    return FileResponse("app/static/teacher.html")

@app.get("/student", include_in_schema=False)
def serve_student():
    return FileResponse("app/static/student.html")

# Include routers
app.include_router(teacher_routes)
app.include_router(student_routes)
app.include_router(auth_routes)
app.include_router(ai_routes)

@app.get("/health")
def health():
    return {"status": "ok", "message": "GAIA backend running 🚀"}

@app.on_event("startup")
async def startup_event():
    print("🚀 GAIA Backend Server Started Successfully!")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
MAINEOF

# Create empty __init__.py files
touch app/__init__.py
touch app/models/__init__.py
touch app/routes/__init__.py

# Copy your existing HTML files to static directory (if they exist)
cp login.html app/static/ 2>/dev/null || echo "Login.html not found, will create later"
cp teacher.html app/static/ 2>/dev/null || echo "Teacher.html not found, will create later"
cp student.html app/static/ 2>/dev/null || echo "Student.html not found, will create later"

echo "✅ Backend setup complete!"
echo "🚀 Starting server..."
uvicorn app.main:app --reload
