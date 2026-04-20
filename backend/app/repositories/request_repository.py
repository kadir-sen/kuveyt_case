from __future__ import annotations

from sqlalchemy import delete, desc, select
from sqlalchemy.orm import Session, selectinload

from app.db.models import FeedbackEvent, GapAnalysisResult, IntakeRequest, Recommendation


class RequestRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create_request(self, payload: dict) -> IntakeRequest:
        request = IntakeRequest(**payload)
        self.db.add(request)
        self.db.flush()
        return request

    def list_requests(self, limit: int = 20) -> list[IntakeRequest]:
        query = (
            select(IntakeRequest)
            .order_by(desc(IntakeRequest.created_at))
            .limit(limit)
        )
        return list(self.db.scalars(query))

    def get_request(self, request_id: int) -> IntakeRequest | None:
        query = (
            select(IntakeRequest)
            .options(
                selectinload(IntakeRequest.recommendations).selectinload(Recommendation.solution),
                selectinload(IntakeRequest.gap_analyses),
                selectinload(IntakeRequest.feedback_events),
            )
            .where(IntakeRequest.id == request_id)
        )
        return self.db.scalar(query)

    def add_recommendations(self, recommendations: list[Recommendation]) -> None:
        self.db.add_all(recommendations)
        self.db.flush()

    def clear_recommendations_for_stage(self, request_id: int, stage: str) -> None:
        self.db.execute(delete(Recommendation).where(Recommendation.request_id == request_id, Recommendation.stage == stage))

    def add_feedback(self, feedback: FeedbackEvent) -> FeedbackEvent:
        self.db.add(feedback)
        self.db.flush()
        return feedback

    def replace_gap_analysis(self, request_id: int, gap_analysis: GapAnalysisResult) -> GapAnalysisResult:
        self.db.execute(delete(GapAnalysisResult).where(GapAnalysisResult.request_id == request_id))
        self.db.add(gap_analysis)
        self.db.flush()
        return gap_analysis
