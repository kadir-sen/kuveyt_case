from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class SolutionBase(BaseModel):
    solution_name: str
    solution_type: str
    business_problem_solved: str
    usage_domain_or_department: str
    owner_team: str
    collaborating_teams: list[str] = Field(default_factory=list)
    input_data_sources: list[str] = Field(default_factory=list)
    output_type: str
    infrastructure_requirements: dict[str, Any] = Field(default_factory=dict)
    deployment_type: str
    regulation_or_data_sensitivity: str
    success_metrics: list[str] = Field(default_factory=list)
    active_use_cases: list[str] = Field(default_factory=list)
    historical_requests_served: list[str] = Field(default_factory=list)
    technical_stack: list[str] = Field(default_factory=list)
    external_services_used: list[str] = Field(default_factory=list)
    databases_or_systems_connected: list[str] = Field(default_factory=list)
    created_for_request_summary: str
    status: str


class SolutionCreate(SolutionBase):
    pass


class SolutionUpdate(SolutionBase):
    pass


class SolutionRead(SolutionBase):
    id: int
    department_id: int | None = None
    owner_team_id: int | None = None
    data_source_categories: list[str]
    output_family: str
    infrastructure_requirement_class: str
    matching_profile_text: str
    served_request_count: int
    feedback_event_count: int
    reindex_needed: bool
    vector_sync_status: str
    vector_last_indexed_at: datetime | None = None
    profile_version: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
