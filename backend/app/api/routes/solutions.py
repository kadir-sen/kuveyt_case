from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.solution import SolutionCreate, SolutionRead, SolutionUpdate
from app.services.platform_service import PlatformService

router = APIRouter()


def get_platform_service(db: Session = Depends(get_db)) -> PlatformService:
    from app.core.config import get_settings

    return PlatformService(db, get_settings())


@router.get("", response_model=list[SolutionRead])
def list_solutions(
    search: str | None = Query(default=None),
    service: PlatformService = Depends(get_platform_service),
) -> list[SolutionRead]:
    return service.list_solutions(search=search)


@router.get("/{solution_id}", response_model=SolutionRead)
def get_solution(solution_id: int, service: PlatformService = Depends(get_platform_service)) -> SolutionRead:
    solution = service.get_solution(solution_id)
    if solution is None:
        raise HTTPException(status_code=404, detail="Cozum bulunamadi")
    return solution


@router.post("", response_model=SolutionRead, status_code=201)
def create_solution(payload: SolutionCreate, service: PlatformService = Depends(get_platform_service)) -> SolutionRead:
    return service.create_solution(payload)


@router.put("/{solution_id}", response_model=SolutionRead)
def update_solution(
    solution_id: int,
    payload: SolutionUpdate,
    service: PlatformService = Depends(get_platform_service),
) -> SolutionRead:
    solution = service.update_solution(solution_id, payload)
    if solution is None:
        raise HTTPException(status_code=404, detail="Cozum bulunamadi")
    return solution


@router.post("/reindex")
def reindex_solutions(service: PlatformService = Depends(get_platform_service)) -> dict[str, str | int]:
    return service.reindex_solutions()
