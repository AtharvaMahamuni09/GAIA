from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Student, Course, Assignment, Submission, Enrollment, Teacher
from app.auth import get_current_user, get_current_student
from app.services import ai_service
from pydantic import BaseModel
from typing import List

router = APIRouter(prefix="/api/student", tags=["student"])

class SubmissionCreate(BaseModel):
    assignment_id: int
    content: str

@router.get("/courses")
async def get_student_courses(
    current_user: dict = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """Get courses for current student"""
    try:
        enrollments = db.query(Enrollment).filter(Enrollment.student_id == current_user["id"]).all()
        courses = []
        
        for enrollment in enrollments:
            course = db.query(Course).filter(Course.id == enrollment.course_id).first()
            if course:
                teacher = db.query(Teacher).filter(Teacher.id == course.teacher_id).first()
                courses.append({
                    "id": course.id,
                    "name": course.name,
                    "code": course.code,
                    "description": course.description,
                    "teacher_name": teacher.name if teacher else "Unknown",
                    "enrolled_at": enrollment.enrolled_at.isoformat() if enrollment.enrolled_at else None
                })
        
        return courses
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching courses: {str(e)}")

@router.get("/assignments")
async def get_student_assignments(
    current_user: dict = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """Get assignments for student's courses"""
    try:
        enrollments = db.query(Enrollment).filter(Enrollment.student_id == current_user["id"]).all()
        course_ids = [enrollment.course_id for enrollment in enrollments]
        
        assignments = db.query(Assignment).filter(Assignment.course_id.in_(course_ids)).all()
        
        result = []
        for assignment in assignments:
            course = db.query(Course).filter(Course.id == assignment.course_id).first()
            submission = db.query(Submission).filter(
                Submission.assignment_id == assignment.id,
                Submission.student_id == current_user["id"]
            ).first()
            
            result.append({
                "id": assignment.id,
                "title": assignment.title,
                "description": assignment.description,
                "course_name": course.name if course else "Unknown",
                "assignment_type": assignment.assignment_type,
                "due_date": assignment.due_date.isoformat() if assignment.due_date else None,
                "submitted": submission is not None,
                "submission_id": submission.id if submission else None,
                "score": submission.ai_score if submission else None
            })
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching assignments: {str(e)}")

@router.get("/submissions")
async def get_student_submissions(
    current_user: dict = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """Get submissions for current student"""
    try:
        submissions = db.query(Submission).filter(Submission.student_id == current_user["id"]).all()
        
        result = []
        for submission in submissions:
            assignment = db.query(Assignment).filter(Assignment.id == submission.assignment_id).first()
            course = db.query(Course).filter(Course.id == assignment.course_id).first() if assignment else None
            
            result.append({
                "id": submission.id,
                "assignment_title": assignment.title if assignment else "Unknown",
                "course_name": course.name if course else "Unknown",
                "submitted_at": submission.submitted_at.isoformat() if submission.submitted_at else None,
                "ai_score": submission.ai_score,
                "ai_feedback": submission.ai_feedback,
                "ai_tool_detected": submission.ai_tool_detected,
                "content": submission.content
            })
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching submissions: {str(e)}")

@router.post("/submissions")
async def create_submission(
    submission_data: SubmissionCreate,
    current_user: dict = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """Submit an assignment"""
    try:
        assignment = db.query(Assignment).filter(Assignment.id == submission_data.assignment_id).first()
        if not assignment:
            raise HTTPException(status_code=404, detail="Assignment not found")
        
        enrollment = db.query(Enrollment).filter(
            Enrollment.student_id == current_user["id"],
            Enrollment.course_id == assignment.course_id
        ).first()
        
        if not enrollment:
            raise HTTPException(status_code=403, detail="Not enrolled in this course")
        
        existing_submission = db.query(Submission).filter(
            Submission.assignment_id == submission_data.assignment_id,
            Submission.student_id == current_user["id"]
        ).first()
        
        if existing_submission:
            raise HTTPException(status_code=400, detail="Already submitted this assignment")
        
        # Run AI grading and detection at submission time.
        grading = ai_service.grade_submission(
            submission_data.content, assignment.description or "", 100
        )
        detection = ai_service.detect_ai_content(submission_data.content)

        new_submission = Submission(
            assignment_id=submission_data.assignment_id,
            student_id=current_user["id"],
            content=submission_data.content,
            ai_score=grading["score"],
            ai_feedback=grading["feedback"],
            ai_confidence=detection["probability"],
            ai_tool_detected=(
                "likely AI-generated" if detection["probability"] >= 60 else None
            ),
        )

        db.add(new_submission)
        db.commit()
        db.refresh(new_submission)

        return {
            "message": "Assignment submitted successfully",
            "submission_id": new_submission.id,
            "score": grading["score"],
            "feedback": grading["feedback"],
            "grading_method": grading["method"],
            "ai_detection": {
                "probability": detection["probability"],
                "confidence": detection["confidence"],
            },
        }
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error submitting assignment: {str(e)}")
