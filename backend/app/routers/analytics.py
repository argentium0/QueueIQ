from fastapi import APIRouter, Depends
from ..models import AnalyticsResponse, PublicDisplayResponse
from ..services import get_analytics_data, get_public_display
from ..security import require_role

router = APIRouter(tags=["analytics"])

@router.get("/analytics", response_model=AnalyticsResponse)
def get_analytics(current_user: dict = Depends(require_role(["admin", "operator"]))):
    return get_analytics_data()

@router.get("/display", response_model=PublicDisplayResponse)
def get_display():
    return get_public_display()
