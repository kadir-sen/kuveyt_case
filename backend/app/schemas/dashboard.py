from __future__ import annotations

from pydantic import BaseModel

from app.schemas.request import RequestRead


class DashboardSummary(BaseModel):
    total_solutions: int
    total_requests: int
    accepted_matches: int
    rejected_matches: int
    new_development_candidates: int
    vector_index_status: str
    recent_requests: list[RequestRead]
