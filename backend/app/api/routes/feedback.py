from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.recommendation import FeedbackResponse
from app.schemas.request import FeedbackAcceptCreate, FeedbackRejectCreate
from app.services.platform_service import PlatformService

router = APIRouter()


def get_platform_service(db: Session = Depends(get_db)) -> PlatformService:
    from app.core.config import get_settings

    return PlatformService(db, get_settings())


@router.post("/accept", response_model=FeedbackResponse)
def accept_feedback(
    payload: FeedbackAcceptCreate,
    service: PlatformService = Depends(get_platform_service),
) -> FeedbackResponse:
    try:
        request, run = service.accept_recommendation(payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if request is None:
        raise HTTPException(status_code=404, detail="Oneri veya talep bulunamadi")
    return FeedbackResponse(request=request, run=run, message="Talep kabul edilen cozumle eslestirildi ve envanter zenginlestirildi.")


@router.post("/reject", response_model=FeedbackResponse)
def reject_feedback(
    payload: FeedbackRejectCreate,
    service: PlatformService = Depends(get_platform_service),
) -> FeedbackResponse:
    try:
        request, run = service.reject_recommendation(payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if request is None or run is None:
        raise HTTPException(status_code=404, detail="Oneri veya talep bulunamadi")
    return FeedbackResponse(
        request=request,
        run=run,
        message="Eksik yetkinlik kaydedildi ve ikinci tur oneri calistirmasi tamamlandi.",
    )
