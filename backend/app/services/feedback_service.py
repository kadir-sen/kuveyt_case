from __future__ import annotations

from app.db.models import FeedbackEvent, GapAnalysisResult, IntakeRequest, Recommendation, Solution
from app.repositories.request_repository import RequestRepository


class FeedbackService:
    def __init__(self, request_repository: RequestRepository) -> None:
        self.request_repository = request_repository

    def accept_recommendation(
        self,
        request: IntakeRequest,
        recommendation: Recommendation,
        solution: Solution,
        feedback_notes: str,
    ) -> FeedbackEvent:
        request.status = "accepted"
        request.selected_solution_id = solution.id
        request.resolution_path = recommendation.recommendation_decision
        solution.historical_requests_served = [
            *solution.historical_requests_served,
            request.request_title,
        ]
        solution.active_use_cases = [
            *solution.active_use_cases,
            request.request_description[:140],
        ][:8]
        feedback = FeedbackEvent(
            request_id=request.id,
            recommendation_id=recommendation.id,
            feedback_type="accepted",
            feedback_notes=feedback_notes,
        )
        return self.request_repository.add_feedback(feedback)

    def reject_recommendation(
        self,
        request: IntakeRequest,
        recommendation: Recommendation,
        rejection_reason: str,
        feedback_notes: str,
        gap_analysis: GapAnalysisResult,
    ) -> FeedbackEvent:
        request.status = "gap_analysis"
        request.selected_solution_id = None
        request.resolution_path = gap_analysis.recommended_path
        feedback = FeedbackEvent(
            request_id=request.id,
            recommendation_id=recommendation.id,
            feedback_type="rejected",
            rejection_reason=rejection_reason,
            feedback_notes=feedback_notes,
        )
        self.request_repository.add_feedback(feedback)
        self.request_repository.replace_gap_analysis(request.id, gap_analysis)
        return feedback
