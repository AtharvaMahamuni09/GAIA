from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Teacher, Course, Assignment, Student, Submission, Enrollment
from app.auth import get_current_user, get_current_teacher
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime, timedelta

router = APIRouter(prefix="/api/teacher", tags=["teacher"])

class CourseCreate(BaseModel):
    name: str
    code: str
    description: Optional[str] = None

class AssignmentCreate(BaseModel):
    title: str
    description: str
    course_id: int
    due_date: Optional[str] = None
    assignment_type: str = "text"

@router.get("/dashboard/stats")
async def get_dashboard_stats(
    current_user: dict = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """Get teacher dashboard statistics"""
    try:
        print(f"📊 Fetching stats for teacher: {current_user['name']}")
        
        courses = db.query(Course).filter(Course.teacher_id == current_user["id"]).all()
        course_ids = [course.id for course in courses]
        
        assignments = db.query(Assignment).filter(Assignment.course_id.in_(course_ids)).all()
        assignment_ids = [assignment.id for assignment in assignments]
        
        submissions = db.query(Submission).filter(Submission.assignment_id.in_(assignment_ids)).all()
        
        total_courses = len(courses)
        total_assignments = len(assignments)
        total_submissions = len(submissions)
        graded_submissions = len([s for s in submissions if s.ai_score is not None])
        
        week_ago = datetime.utcnow() - timedelta(days=7)
        recent_submissions = len([s for s in submissions if s.submitted_at and s.submitted_at >= week_ago])
        
        stats = {
            "total_courses": total_courses,
            "total_assignments": total_assignments,
            "total_submissions": total_submissions,
            "graded_submissions": graded_submissions,
            "recent_submissions": recent_submissions,
            "pending_grading": total_submissions - graded_submissions
        }
        
        print(f"📈 Stats: {stats}")
        return stats
        
    except Exception as e:
        print(f"❌ Error fetching stats: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error fetching stats: {str(e)}")

@router.get("/courses")
async def get_teacher_courses(
    current_user: dict = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """Get all courses for current teacher"""
    try:
        courses = db.query(Course).filter(Course.teacher_id == current_user["id"]).all()
        return [
            {
                "id": course.id,
                "name": course.name,
                "code": course.code,
                "description": course.description,
                "teacher_id": course.teacher_id,
                "created_at": course.created_at.isoformat() if course.created_at else None,
                "student_count": db.query(Enrollment).filter(Enrollment.course_id == course.id).count()
            }
            for course in courses
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching courses: {str(e)}")

@router.post("/courses")
async def create_course(
    course_data: CourseCreate,
    current_user: dict = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """Create a new course"""
    try:
        existing_course = db.query(Course).filter(Course.code == course_data.code).first()
        if existing_course:
            raise HTTPException(status_code=400, detail="Course code already exists")
        
        new_course = Course(
            name=course_data.name,
            code=course_data.code,
            description=course_data.description,
            teacher_id=current_user["id"]
        )
        
        db.add(new_course)
        db.commit()
        db.refresh(new_course)
        
        return {
            "message": "Course created successfully",
            "course": {
                "id": new_course.id,
                "name": new_course.name,
                "code": new_course.code,
                "description": new_course.description
            }
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error creating course: {str(e)}")

@router.get("/submissions")
async def get_teacher_submissions(
    current_user: dict = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """Get all submissions for teacher's courses"""
    try:
        courses = db.query(Course).filter(Course.teacher_id == current_user["id"]).all()
        course_ids = [course.id for course in courses]
        
        assignments = db.query(Assignment).filter(Assignment.course_id.in_(course_ids)).all()
        assignment_ids = [assignment.id for assignment in assignments]
        
        submissions = db.query(Submission).filter(Submission.assignment_id.in_(assignment_ids)).all()
        
        result = []
        for submission in submissions:
            assignment = db.query(Assignment).filter(Assignment.id == submission.assignment_id).first()
            student = db.query(Student).filter(Student.id == submission.student_id).first()
            course = db.query(Course).filter(Course.id == assignment.course_id).first() if assignment else None
            
            result.append({
                "id": submission.id,
                "assignment_title": assignment.title if assignment else "Unknown",
                "student_name": student.name if student else "Unknown",
                "student_email": student.email if student else "Unknown",
                "course_name": course.name if course else "Unknown",
                "submitted_at": submission.submitted_at.isoformat() if submission.submitted_at else None,
                "ai_score": submission.ai_score,
                "ai_feedback": submission.ai_feedback,
                "ai_tool_detected": submission.ai_tool_detected,
                "content_preview": (submission.content[:100] + "...") if submission.content else "No content"
            })
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching submissions: {str(e)}")
