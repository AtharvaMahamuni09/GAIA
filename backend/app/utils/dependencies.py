# ============================================================
# app/utils/dependencies.py
# Centralized dependency functions for DB connection & user
# ============================================================

from typing import Generator
from app.database import SessionLocal
from app.schemas.user_schema import User


# ============================================================
# Database Dependency (SQLAlchemy Session)
# ============================================================
def get_db() -> Generator:
    """
    Dependency: Provides a SQLAlchemy session for each request.
    Automatically closes it after use.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ============================================================
# Authentication Dependency (Dummy User)
# ============================================================
def get_current_user() -> User:
    """
    Temporary stub that returns a dummy user for local testing.
    Replace with actual JWT/session-based auth later.
    """
    dummy_user = User(
        id="1",
        email="teacher@example.com",
        name="Professor GAIA",
        role="teacher"
    )
    return dummy_user
