from __future__ import annotations

from app.repositories.dashboard_repository import DashboardRepository
from app.repositories.request_repository import RequestRepository
from app.schemas.dashboard import DashboardSummary


class DashboardService:
    def __init__(self, dashboard_repository: DashboardRepository, request_repository: RequestRepository) -> None:
        self.dashboard_repository = dashboard_repository
        self.request_repository = request_repository

    def get_summary(self) -> DashboardSummary:
        counts = self.dashboard_repository.get_counts()
        return DashboardSummary(
            **counts,
            top_domains=self.dashboard_repository.get_top_domains(),
            recent_requests=self.request_repository.list_requests(limit=6),
        )
