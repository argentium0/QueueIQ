from fastapi import APIRouter, HTTPException, Depends, status
from ..models import CounterResponse, CounterStatusUpdate
from ..services import call_next_ticket, update_counter_status, complete_ticket, skip_ticket, get_operator_counters
from ..security import require_role
from ..database import get_db_connection

router = APIRouter(tags=["counters"])

@router.get("/counters", response_model=list[CounterResponse])
def list_counters():
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, service_id, operator_id, status FROM counters ORDER BY id ASC;")
        return [dict(row) for row in cursor.fetchall()]

@router.get("/counters/workspace")
def operator_counters(current_user: dict = Depends(require_role(["operator", "admin"]))):
    return get_operator_counters()

@router.patch("/counters/{counter_id}")
def update_counter(
    counter_id: int, 
    payload: CounterStatusUpdate,
    current_user: dict = Depends(require_role(["operator", "admin"]))
):
    try:
        operator_id = current_user["user_id"] if payload.status == "OPEN" else None
        res = update_counter_status(counter_id, payload.status, operator_id)
        return res
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update counter status")

@router.post("/counters/{counter_id}/next")
def next_ticket(
    counter_id: int,
    current_user: dict = Depends(require_role(["operator", "admin"]))
):
    try:
        res = call_next_ticket(counter_id, current_user["user_id"])
        if not res:
            return {"message": "No waiting tickets available for this service", "ticket": None}
        return {"message": "Ticket called successfully", "ticket": res}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to call next ticket")

@router.post("/tickets/{ticket_id}/complete")
def complete(
    ticket_id: int,
    current_user: dict = Depends(require_role(["operator", "admin"]))
):
    try:
        res = complete_ticket(ticket_id)
        return res
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to complete ticket")

@router.post("/tickets/{ticket_id}/skip")
def skip(
    ticket_id: int,
    current_user: dict = Depends(require_role(["operator", "admin"]))
):
    try:
        res = skip_ticket(ticket_id)
        return res
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to skip ticket")
