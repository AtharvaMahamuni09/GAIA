"""AI endpoints: content detection, grading, and question generation."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.auth import get_current_teacher, get_current_user
from app.database import get_db
from app.models import Assignment, Course, Submission
from app.services import ai_service

router = APIRouter(prefix="/api/ai", tags=["AI"])


class DetectRequest(BaseModel):
    content: str


class GradeRequest(BaseModel):
    content: str
    assignment_description: Optional[str] = ""
    max_points: int = 100


class QuestionRequest(BaseModel):
    topic: str
    difficulty: str = "medium"
    count: int = 5
    assignment_id: Optional[int] = None


@router.get("/health")
def ai_health():
    """Report which AI backend is active."""
    return {"status": "AI services running", **ai_service.ai_status()}


@router.post("/detect")
def detect(payload: DetectRequest, current_user: dict = Depends(get_current_user)):
    """Estimate the likelihood that a piece of text was AI-generated."""
    if not payload.content.strip():
        raise HTTPException(status_code=400, detail="Content is required")
    return ai_service.detect_ai_content(payload.content)


@router.post("/grade")
def grade(payload: GradeRequest, current_user: dict = Depends(get_current_teacher)):
    """Grade arbitrary text against an assignment description."""
    if not payload.content.strip():
        raise HTTPException(status_code=400, detail="Content is required")
    return ai_service.grade_submission(
        payload.content, payload.assignment_description, payload.max_points
    )


@router.post("/generate-questions")
def generate_questions(
    payload: QuestionRequest,
    current_user: dict = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    """
    Generate multiple-choice questions on a topic.

    If `assignment_id` is supplied, the questions are also saved to that
    assignment's `quiz_data` field.
    """
    if not payload.topic.strip():
        raise HTTPException(status_code=400, detail="Topic is required")

    result = ai_service.generate_questions(
        payload.topic, payload.difficulty, payload.count
    )

    if payload.assignment_id is not None:
        assignment = (
            db.query(Assignment)
            .filter(Assignment.id == payload.assignment_id)
            .first()
        )
        if not assignment:
            raise HTTPException(status_code=404, detail="Assignment not found")
        if assignment.teacher_id != current_user["id"]:
            raise HTTPException(
                status_code=403, detail="You do not own this assignment"
            )

        assignment.quiz_data = result["questions"]
        assignment.assignment_type = "quiz"
        db.commit()
        result["saved_to_assignment"] = payload.assignment_id

    return result


@router.post("/submissions/{submission_id}/grade")
def grade_submission_by_id(
    submission_id: int,
    current_user: dict = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    """Re-run grading and AI detection for an existing submission."""
    submission = db.query(Submission).filter(Submission.id == submission_id).first()
    if not submission:
        raise HTTPException(status_code=404, detail="Submission not found")

    assignment = (
        db.query(Assignment).filter(Assignment.id == submission.assignment_id).first()
    )
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")

    course = db.query(Course).filter(Course.id == assignment.course_id).first()
    if not course or course.teacher_id != current_user["id"]:
        raise HTTPException(
            status_code=403, detail="This submission is not in one of your courses"
        )

    grading = ai_service.grade_submission(
        submission.content or "", assignment.description or "", 100
    )
    detection = ai_service.detect_ai_content(submission.content or "")

    submission.ai_score = grading["score"]
    submission.ai_feedback = grading["feedback"]
    submission.ai_confidence = detection["probability"]
    submission.ai_tool_detected = (
        "likely AI-generated" if detection["probability"] >= 60 else None
    )
    db.commit()

    return {
        "submission_id": submission.id,
        "grading": grading,
        "detection": detection,
    }
