from fastapi import APIRouter, HTTPException, status
from ..models import TicketCreate, TicketCreationResponse, TicketStatusResponse
from ..services import join_queue, get_ticket_by_ref, cancel_ticket_by_ref

router = APIRouter(prefix="/tickets", tags=["tickets"])

@router.post("", response_model=TicketCreationResponse, status_code=status.HTTP_201_CREATED)
def create_ticket(payload: TicketCreate):
    try:
        ticket = join_queue(payload.service_id)
        return ticket
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create ticket")

@router.get("/{ref}", response_model=TicketStatusResponse)
def get_ticket(ref: str):
    ticket = get_ticket_by_ref(ref)
    if not ticket:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found")
    return ticket

@router.post("/{ref}/cancel")
def cancel_ticket(ref: str):
    try:
        result = cancel_ticket_by_ref(ref)
        return result
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to cancel ticket")
