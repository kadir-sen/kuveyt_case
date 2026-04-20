from __future__ import annotations

from functools import lru_cache

from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.db.models import Recommendation
from app.repositories.request_repository import RequestRepository
from app.repositories.solution_repository import SolutionRepository
from app.schemas.recommendation import EvaluationResponse, FeedbackResponse, RequestDetailResponse
from app.schemas.request import FeedbackCreate, RequestCreate
from app.services.embedding_service import EmbeddingService
from app.services.explanation_service import ExplanationService
from app.services.feedback_service import FeedbackService
from app.services.gap_analysis_service import GapAnalysisService
from app.services.matching_engine import MatchingEngine


@lru_cache
def get_embedding_service() -> EmbeddingService:
    settings = get_settings()
    return EmbeddingService(settings)


@lru_cache
def get_explanation_service() -> ExplanationService:
    settings = get_settings()
    return ExplanationService(settings)


@lru_cache
def get_matching_engine() -> MatchingEngine:
    return MatchingEngine(get_embedding_service(), get_explanation_service())


class IntakeService:
    def __init__(self, db: Session, settings: Settings) -> None:
        self.db = db
        self.settings = settings
        self.request_repository = RequestRepository(db)
        self.solution_repository = SolutionRepository(db)
        self.explanation_service = get_explanation_service()
        self.matching_engine = get_matching_engine()
        self.gap_analysis_service = GapAnalysisService(self.explanation_service)
        self.feedback_service = FeedbackService(self.request_repository)

    def evaluate_request(self, payload: RequestCreate) -> EvaluationResponse:
        request = self.request_repository.create_request(payload.model_dump())
        solutions = self.solution_repository.list_solutions()
        ranked, engine_summary = self.matching_engine.evaluate_request(request, solutions, stage="primary")
        recommendations = self._persist_ranked_recommendations(request.id, ranked, stage="primary")
        self.db.commit()
        self.db.refresh(request)
        return EvaluationResponse(
            request=request,
            primary_recommendations=recommendations,
            engine_summary={
                **engine_summary,
                "llm_enabled": self.settings.llm_enabled,
                "top_decision_hint": recommendations[0].recommendation_decision if recommendations else "new_development_candidate",
            },
        )

    def list_requests(self) -> list:
        return self.request_repository.list_requests()

    def get_request_detail(self, request_id: int) -> RequestDetailResponse | None:
        request = self.request_repository.get_request(request_id)
        if request is None:
            return None
        primary = [rec for rec in request.recommendations if rec.stage == "primary"]
        secondary = [rec for rec in request.recommendations if rec.stage == "secondary"]
        gap_analysis = request.gap_analyses[0] if request.gap_analyses else None
        return RequestDetailResponse(
            request=request,
            primary_recommendations=sorted(primary, key=lambda rec: rec.rank),
            secondary_recommendations=sorted(secondary, key=lambda rec: rec.rank),
            gap_analysis=gap_analysis,
            feedback_events=sorted(request.feedback_events, key=lambda event: event.created_at, reverse=True),
        )

    def process_feedback(self, request_id: int, payload: FeedbackCreate) -> FeedbackResponse | None:
        request = self.request_repository.get_request(request_id)
        if request is None:
            return None
        if request.feedback_events:
            raise ValueError("Feedback has already been recorded for this request")

        recommendation = next((item for item in request.recommendations if item.id == payload.recommendation_id), None)
        if recommendation is None:
            raise ValueError("Recommendation not found for request")
        solution = recommendation.solution
        if solution is None:
            solution = self.solution_repository.get_solution(recommendation.solution_id)
            if solution is None:
                raise ValueError("Solution not found for recommendation")

        if payload.feedback_type == "accepted":
            feedback = self.feedback_service.accept_recommendation(
                request=request,
                recommendation=recommendation,
                solution=solution,
                feedback_notes=payload.feedback_notes,
            )
            self.db.commit()
            self.db.refresh(request)
            return FeedbackResponse(
                request=request,
                latest_feedback={
                    "feedback_type": feedback.feedback_type,
                    "resolution_path": request.resolution_path,
                    "message": f"{solution.solution_name} has been linked to this request as the selected solution path.",
                },
            )

        if payload.feedback_type != "rejected":
            raise ValueError("feedback_type must be accepted or rejected")

        all_solutions = self.solution_repository.list_solutions()
        missing_capabilities = self.gap_analysis_service._extract_missing_capabilities(recommendation, payload.rejection_reason)
        ranked_secondary, _ = self.matching_engine.evaluate_request(
            request,
            all_solutions,
            stage="secondary",
            exclude_solution_ids={solution.id},
            focus_capabilities=missing_capabilities,
        )
        secondary_recommendations = self._persist_ranked_recommendations(request.id, ranked_secondary, stage="secondary")
        gap_analysis = self.gap_analysis_service.analyze(
            request=request,
            primary_recommendation=recommendation,
            primary_solution=solution,
            secondary_recommendations=secondary_recommendations,
            rejection_reason=payload.rejection_reason,
        )
        feedback = self.feedback_service.reject_recommendation(
            request=request,
            recommendation=recommendation,
            rejection_reason=payload.rejection_reason,
            feedback_notes=payload.feedback_notes,
            gap_analysis=gap_analysis,
        )
        self.db.commit()
        self.db.refresh(request)
        return FeedbackResponse(
            request=request,
            latest_feedback={
                "feedback_type": feedback.feedback_type,
                "resolution_path": request.resolution_path,
                "message": "Gap analysis and second-pass recommendations were created for this request.",
            },
            gap_analysis=gap_analysis,
            secondary_recommendations=secondary_recommendations,
        )

    def _persist_ranked_recommendations(self, request_id: int, ranked: list, stage: str) -> list[Recommendation]:
        self.request_repository.clear_recommendations_for_stage(request_id, stage)
        records: list[Recommendation] = []
        for item in ranked:
            item.recommendation.request_id = request_id
            item.recommendation.solution = item.solution
            records.append(item.recommendation)
        self.request_repository.add_recommendations(records)
        return records
