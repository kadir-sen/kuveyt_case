from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.session import get_db
from app.schemas.dashboard import DashboardSummary
from app.services.platform_service import PlatformService

router = APIRouter()


@router.get("/summary", response_model=DashboardSummary)
def get_dashboard_summary(db: Session = Depends(get_db)) -> DashboardSummary:
    service = PlatformService(db, get_settings())
    return service.get_dashboard_summary()
