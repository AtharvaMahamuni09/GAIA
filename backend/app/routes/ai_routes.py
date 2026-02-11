from fastapi import APIRouter

router = APIRouter(prefix="/api/ai", tags=["AI"])

@router.get("/health")
def ai_health():
    return {"status": "AI services running"}
