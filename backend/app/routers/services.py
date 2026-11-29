from fastapi import APIRouter, HTTPException, Depends, status
from ..models import ServiceResponse, ServiceCreate
from ..database import get_db_connection
from ..security import require_role

router = APIRouter(prefix="/services", tags=["services"])

@router.get("", response_model=list[ServiceResponse])
def list_services():
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, active FROM services WHERE active = 1 ORDER BY id ASC;")
        return [dict(row) for row in cursor.fetchall()]

@router.get("/all", response_model=list[ServiceResponse])
def list_all_services(current_user: dict = Depends(require_role(["admin"]))):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, active FROM services ORDER BY id ASC;")
        return [dict(row) for row in cursor.fetchall()]

@router.post("", response_model=ServiceResponse, status_code=status.HTTP_201_CREATED)
def create_service(payload: ServiceCreate, current_user: dict = Depends(require_role(["admin"]))):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO services (name, active) VALUES (?, ?);", (payload.name, 1 if payload.active else 0))
            new_id = cursor.lastrowid
            return {"id": new_id, "name": payload.name, "active": payload.active}
        except Exception:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Service with this name already exists")
