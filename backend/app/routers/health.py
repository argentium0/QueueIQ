from fastapi import APIRouter, Response, status
from ..database import get_db_connection
from ..metrics import generate_latest, CONTENT_TYPE_LATEST

router = APIRouter(tags=["health"])

@router.get("/health")
def liveness():
    return {"status": "ok", "app": "QueueIQ"}

@router.get("/ready")
def readiness(response: Response):
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT 1;")
            cursor.fetchone()
        return {"status": "ready", "database": "connected"}
    except Exception as e:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {"status": "not_ready", "error": str(e)}

@router.get("/metrics")
def metrics():
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)
