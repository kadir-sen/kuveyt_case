from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.request import RequestRead
from app.schemas.solution import SolutionRead


class RecommendationRunCreate(BaseModel):
    request_id: int
    run_type: str = Field(default="primary")
    top_k: int = Field(default=5, ge=1, le=10)
    missing_capability_text: str = ""


class RecommendationCandidateRead(BaseModel):
    id: int
    recommendation_run_id: int
    solution_id: int
    rank: int
    semantic_similarity: float
    output_compatibility: float
    data_source_overlap: float
    deployment_fit: float
    sensitivity_fit: float
    department_fit: float
    final_score: float
    decision_hint: str
    explanation: str
    score_breakdown: dict[str, float]
    complementary_to_solution_id: int | None = None
    created_at: datetime
    solution: SolutionRead

    model_config = ConfigDict(from_attributes=True)


class RecommendationRunRead(BaseModel):
    id: int
    request_id: int
    run_type: str
    status: str
    top_k_requested: int
    retrieved_candidate_count: int
    weights_version: str
    semantic_query_text: str
    missing_capability_text: str
    missing_capability_profile_text: str
    retrieval_source: str
    recommended_action: str | None = None
    created_at: datetime
    candidates: list[RecommendationCandidateRead]

    model_config = ConfigDict(from_attributes=True)


class RecommendationRunResponse(BaseModel):
    request: RequestRead
    run: RecommendationRunRead


class FeedbackResponse(BaseModel):
    request: RequestRead
    run: RecommendationRunRead | None = None
    message: str


class RequestDetailResponse(BaseModel):
    request: RequestRead
    primary_run: RecommendationRunRead | None = None
    secondary_run: RecommendationRunRead | None = None
    gap_analysis: "GapAnalysisRead | None" = None
    feedback_events: list["FeedbackEventRead"]
    request_solution_links: list["RequestSolutionLinkRead"]


class FeedbackEventRead(BaseModel):
    id: int
    request_id: int
    recommendation_run_id: int | None = None
    recommendation_candidate_id: int | None = None
    feedback_type: str
    rejection_reason: str
    missing_capability_text: str
    feedback_notes: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class GapAnalysisRunCreate(BaseModel):
    request_id: int
    primary_recommendation_run_id: int
    primary_recommendation_candidate_id: int
    missing_capability_text: str = Field(min_length=8)


class GapAnalysisRead(BaseModel):
    id: int
    request_id: int
    recommendation_run_id: int
    primary_solution_id: int
    missing_capability_text: str
    missing_capability_profile_text: str
    complementary_solution_ids: list[int]
    recommended_action: str
    rationale: str
    collaboration_recommended: bool
    new_development_candidate: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class RequestSolutionLinkRead(BaseModel):
    id: int
    request_id: int
    solution_id: int
    recommendation_run_id: int | None = None
    recommendation_candidate_id: int | None = None
    relation_type: str
    notes: str
    created_at: datetime
    solution: SolutionRead

    model_config = ConfigDict(from_attributes=True)


RequestDetailResponse.model_rebuild()
