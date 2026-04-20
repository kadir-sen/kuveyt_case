from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class RequestCreate(BaseModel):
    request_title: str = Field(min_length=5, max_length=255)
    request_description: str = Field(min_length=20)
    department_or_domain: str
    expected_output: str
    input_data_sources: list[str] = Field(default_factory=list)
    deployment_preference: str
    sensitivity_requirement: str
    business_objective: str = ""
    known_similar_solution: str = ""


class RequestRead(RequestCreate):
    id: int
    department_id: int | None = None
    expected_output_family: str
    input_data_source_categories: list[str]
    request_profile_text: str
    latest_decision_outcome: str | None = None
    accepted_solution_id: int | None = None
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class RequestExample(RequestCreate):
    pass


class FeedbackAcceptCreate(BaseModel):
    request_id: int
    recommendation_run_id: int
    recommendation_candidate_id: int
    feedback_notes: str = ""


class FeedbackRejectCreate(BaseModel):
    request_id: int
    recommendation_run_id: int
    recommendation_candidate_id: int
    rejection_reason: str = ""
    missing_capability_text: str = Field(min_length=8)
    feedback_notes: str = ""
