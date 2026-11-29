from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

# Authentication
class LoginRequest(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    username: str
    role: str
    user_id: int

# Service
class ServiceBase(BaseModel):
    name: str
    active: bool = True

class ServiceCreate(ServiceBase):
    pass

class ServiceResponse(ServiceBase):
    id: int

# Counter
class CounterResponse(BaseModel):
    id: int
    name: str
    service_id: int
    operator_id: Optional[int] = None
    status: str

class CounterStatusUpdate(BaseModel):
    status: str = Field(..., pattern="^(OPEN|CLOSED)$")

# Ticket
class TicketCreate(BaseModel):
    service_id: int

class TicketCreationResponse(BaseModel):
    ticket_id: int
    token_number: str
    status: str
    joined_at: str
    private_reference: str
    position: int
    estimated_wait_minutes: Optional[int] = None

class TicketStatusResponse(BaseModel):
    ticket_id: int
    token_number: str
    service_id: int
    service_name: str
    status: str
    joined_at: str
    called_at: Optional[str] = None
    completed_at: Optional[str] = None
    counter_id: Optional[int] = None
    counter_name: Optional[str] = None
    position: int
    estimated_wait_minutes: Optional[int] = None

# Public Display
class DisplayCalledItem(BaseModel):
    token_number: str
    counter_name: str
    service_name: str
    called_at: str

class PublicDisplayResponse(BaseModel):
    active_calls: List[DisplayCalledItem]
    waiting_summary: Dict[str, int]
    timestamp: str

# Analytics & Adaptive Capacity
class AnalyticsResponse(BaseModel):
    total_tickets: int
    completed_tickets: int
    cancelled_tickets: int
    skipped_tickets: int
    waiting_tickets: int
    active_counters: int
    average_wait_minutes: float
    average_service_duration_minutes: float
    cancellation_rate_percent: float
    skip_rate_percent: float
    estimated_clearance_minutes: Optional[int] = None
    recommend_additional_counter: bool
    congestion_threshold_minutes: int
    peak_hours: Dict[str, int]
    recent_service_duration_minutes: float
