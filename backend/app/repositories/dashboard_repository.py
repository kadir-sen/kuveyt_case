from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.models import GapAnalysisResult, IntakeRequest, Solution


class DashboardRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_counts(self) -> dict[str, int]:
        total_solutions = self.db.scalar(select(func.count()).select_from(Solution)) or 0
        active_solutions = self.db.scalar(select(func.count()).select_from(Solution).where(Solution.status == "active")) or 0
        pilot_solutions = self.db.scalar(select(func.count()).select_from(Solution).where(Solution.status == "pilot")) or 0
        total_requests = self.db.scalar(select(func.count()).select_from(IntakeRequest)) or 0
        accepted_requests = self.db.scalar(select(func.count()).select_from(IntakeRequest).where(IntakeRequest.status == "accepted")) or 0
        pending_gap_reviews = self.db.scalar(select(func.count()).select_from(IntakeRequest).where(IntakeRequest.status == "gap_analysis")) or 0
        new_development_candidates = (
            self.db.scalar(
                select(func.count()).select_from(GapAnalysisResult).where(GapAnalysisResult.new_development_candidate.is_(True))
            )
            or 0
        )
        return {
            "total_solutions": total_solutions,
            "active_solutions": active_solutions,
            "pilot_solutions": pilot_solutions,
            "total_requests": total_requests,
            "accepted_requests": accepted_requests,
            "pending_gap_reviews": pending_gap_reviews,
            "new_development_candidates": new_development_candidates,
        }

    def get_top_domains(self) -> list[dict[str, str | int]]:
        rows = self.db.execute(
            select(Solution.usage_domain, func.count())
            .group_by(Solution.usage_domain)
            .order_by(func.count().desc(), Solution.usage_domain.asc())
            .limit(5)
        ).all()
        return [{"domain": domain, "count": count} for domain, count in rows]
