"""
Rebuild the GAIA database from the SQLAlchemy models and load demo data.

The database that shipped with the repo predated models.py and was missing
columns (courses.teacher_id, assignments.teacher_id), which broke the teacher
endpoints. This script recreates every table from models.py so the schema and
the ORM always agree.

Run from the `backend/` directory:
    python seed_data.py
"""

from datetime import datetime, timedelta

from app.auth import hash_password
from app.database import SessionLocal, engine
from app.models import (
    Assignment,
    Base,
    Course,
    Enrollment,
    Student,
    Submission,
    Teacher,
)

DEMO_PASSWORD = "demo123"


def reset_schema():
    """Drop and recreate every table defined in models.py."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    print("Schema rebuilt from models.py")


def seed():
    db = SessionLocal()
    try:
        pw = hash_password(DEMO_PASSWORD)

        teacher = Teacher(name="Dr. Smith", email="teacher@gaia.edu", password_hash=pw)
        db.add(teacher)
        db.flush()

        students = [
            Student(name="Gagan Chowdary", email="student@gaia.edu", password_hash=pw),
            Student(name="Akshra Reddy", email="akreddy@gaia.edu", password_hash=pw),
            Student(name="Rakesh", email="rakesh@gaia.edu", password_hash=pw),
        ]
        db.add_all(students)
        db.flush()

        courses = [
            Course(
                name="Introduction to Computer Science",
                code="CS101",
                description="Fundamentals of programming and computer science.",
                teacher_id=teacher.id,
            ),
            Course(
                name="Artificial Intelligence",
                code="CS401",
                description="Introduction to AI concepts and techniques.",
                teacher_id=teacher.id,
            ),
        ]
        db.add_all(courses)
        db.flush()

        # Every student is enrolled in every course so dashboards are populated.
        for student in students:
            for course in courses:
                db.add(Enrollment(student_id=student.id, course_id=course.id))

        assignments = [
            Assignment(
                title="Programming Basics",
                description="Explain variables, loops and conditionals in your own words.",
                course_id=courses[0].id,
                teacher_id=teacher.id,
                assignment_type="text",
                due_date=datetime.utcnow() + timedelta(days=14),
            ),
            Assignment(
                title="AI Ethics Essay",
                description="Write an essay on the ethical implications of generative AI in education.",
                course_id=courses[1].id,
                teacher_id=teacher.id,
                assignment_type="text",
                due_date=datetime.utcnow() + timedelta(days=21),
            ),
        ]
        db.add_all(assignments)
        db.flush()

        # One example submission so the teacher dashboard is not empty.
        db.add(
            Submission(
                assignment_id=assignments[0].id,
                student_id=students[0].id,
                content=(
                    "A variable stores a value that can change while the program runs. "
                    "A loop repeats a block of code, and a conditional chooses between "
                    "branches based on whether an expression is true."
                ),
            )
        )

        db.commit()

        print(f"Seeded {1} teacher, {len(students)} students, {len(courses)} courses, "
              f"{len(assignments)} assignments, "
              f"{len(students) * len(courses)} enrollments, 1 submission")
        print()
        print("Demo login credentials")
        print(f"  Teacher: teacher@gaia.edu / {DEMO_PASSWORD}")
        print(f"  Student: student@gaia.edu / {DEMO_PASSWORD}")

    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    reset_schema()
    seed()
