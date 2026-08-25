"""
GAIA - Generative AI for Automated Assessment in Education
FastAPI application entrypoint.

Run from the `backend/` directory:
    uvicorn app.main:app --reload --port 8000
"""

import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Load backend/.env so OPENAI_API_KEY (if present) reaches the AI service.
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))

from app.database import create_tables
from app.routes import auth_routes, teacher_routes, student_routes, ai_routes

app = FastAPI(
    title="GAIA API",
    description="Generative AI for Automated Assessment in Education",
    version="1.0.0",
)

# Streamlit runs on a different port (8501), so CORS is required.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8501",
        "http://127.0.0.1:8501",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    """Ensure all ORM tables exist before serving requests."""
    create_tables()
    from app.services.ai_service import ai_status
    status = ai_status()
    print("GAIA API started - docs available at http://127.0.0.1:8000/docs")
    print(f"AI mode: {status['active_mode']} - {status['note']}")


# auth_routes already declares full paths (/api/auth/...) on its endpoints.
# teacher/student/ai routers declare their own prefixes internally.
app.include_router(auth_routes.router, tags=["auth"])
app.include_router(teacher_routes.router)
app.include_router(student_routes.router)
app.include_router(ai_routes.router)


@app.get("/")
def root():
    return {
        "name": "GAIA API",
        "status": "running",
        "docs": "/docs",
    }


@app.get("/api/health")
def health():
    return {"status": "healthy"}
