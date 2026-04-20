from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.recommendation import RecommendationRunCreate, RecommendationRunRead, RecommendationRunResponse
from app.services.platform_service import PlatformService

router = APIRouter()


def get_platform_service(db: Session = Depends(get_db)) -> PlatformService:
    from app.core.config import get_settings

    return PlatformService(db, get_settings())


@router.post("/run", response_model=RecommendationRunResponse, status_code=201)
def run_recommendation(
    payload: RecommendationRunCreate,
    service: PlatformService = Depends(get_platform_service),
) -> RecommendationRunResponse:
    run = service.run_recommendation(
        request_id=payload.request_id,
        run_type=payload.run_type,
        top_k=payload.top_k,
        missing_capability_text=payload.missing_capability_text,
    )
    if run is None:
        raise HTTPException(status_code=404, detail="Talep bulunamadi")
    detail = service.get_request_detail(payload.request_id)
    if detail is None:
        raise HTTPException(status_code=404, detail="Talep bulunamadi")
    return RecommendationRunResponse(request=detail.request, run=run)


@router.get("/{run_id}", response_model=RecommendationRunRead)
def get_recommendation_run(run_id: int, service: PlatformService = Depends(get_platform_service)) -> RecommendationRunRead:
    run = service.get_recommendation_run(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Oneri calistirmasi bulunamadi")
    return run
