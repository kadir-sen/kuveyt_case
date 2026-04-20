from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.recommendation import RequestDetailResponse
from app.schemas.request import RequestCreate, RequestExample, RequestRead
from app.services.platform_service import PlatformService

router = APIRouter()


def get_platform_service(db: Session = Depends(get_db)) -> PlatformService:
    from app.core.config import get_settings

    return PlatformService(db, get_settings())


@router.get("/examples", response_model=list[RequestExample])
def list_request_examples(service: PlatformService = Depends(get_platform_service)) -> list[RequestExample]:
    return service.list_request_examples()


@router.post("", response_model=RequestRead, status_code=201)
def create_request(payload: RequestCreate, service: PlatformService = Depends(get_platform_service)) -> RequestRead:
    return service.create_request(payload)


@router.get("/{request_id}", response_model=RequestDetailResponse)
def get_request(request_id: int, service: PlatformService = Depends(get_platform_service)) -> RequestDetailResponse:
    detail = service.get_request_detail(request_id)
    if detail is None:
        raise HTTPException(status_code=404, detail="Talep bulunamadi")
    return detail
