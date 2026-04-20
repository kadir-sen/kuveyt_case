from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.recommendation import GapAnalysisRead, GapAnalysisRunCreate, RecommendationRunRead
from app.services.platform_service import PlatformService

router = APIRouter()


def get_platform_service(db: Session = Depends(get_db)) -> PlatformService:
    from app.core.config import get_settings

    return PlatformService(db, get_settings())


@router.get("/{request_id}", response_model=GapAnalysisRead)
def get_gap_analysis(request_id: int, service: PlatformService = Depends(get_platform_service)) -> GapAnalysisRead:
    gap_analysis = service.get_latest_gap_analysis(request_id)
    if gap_analysis is None:
        raise HTTPException(status_code=404, detail="Bosluk analizi bulunamadi")
    return gap_analysis


@router.post("/run", response_model=RecommendationRunRead)
def run_gap_analysis(
    payload: GapAnalysisRunCreate,
    service: PlatformService = Depends(get_platform_service),
) -> RecommendationRunRead:
    run = service.run_gap_analysis(payload)
    if run is None:
        raise HTTPException(status_code=404, detail="Talep veya birincil oneri bulunamadi")
    return run
