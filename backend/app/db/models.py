from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Department(Base):
    __tablename__ = "departments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    description: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    teams: Mapped[list["Team"]] = relationship(back_populates="department")


class Team(Base):
    __tablename__ = "teams"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    department_id: Mapped[int | None] = mapped_column(ForeignKey("departments.id"), nullable=True)
    description: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    department: Mapped["Department | None"] = relationship(back_populates="teams")


class Solution(Base):
    __tablename__ = "solutions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    solution_name: Mapped[str] = mapped_column(String(255), nullable=False)
    solution_type: Mapped[str] = mapped_column(String(100), nullable=False)
    business_problem_solved: Mapped[str] = mapped_column(Text, nullable=False)
    usage_domain_or_department: Mapped[str] = mapped_column(String(100), nullable=False)
    department_id: Mapped[int | None] = mapped_column(ForeignKey("departments.id"), nullable=True)
    owner_team: Mapped[str] = mapped_column(String(100), nullable=False)
    owner_team_id: Mapped[int | None] = mapped_column(ForeignKey("teams.id"), nullable=True)
    collaborating_teams: Mapped[list[str]] = mapped_column(JSON, default=list)
    input_data_sources: Mapped[list[str]] = mapped_column(JSON, default=list)
    data_source_categories: Mapped[list[str]] = mapped_column(JSON, default=list)
    output_type: Mapped[str] = mapped_column(String(120), nullable=False)
    output_family: Mapped[str] = mapped_column(String(80), default="")
    infrastructure_requirements: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    infrastructure_requirement_class: Mapped[str] = mapped_column(String(80), default="")
    deployment_type: Mapped[str] = mapped_column(String(50), nullable=False)
    regulation_or_data_sensitivity: Mapped[str] = mapped_column(String(100), nullable=False)
    success_metrics: Mapped[list[str]] = mapped_column(JSON, default=list)
    active_use_cases: Mapped[list[str]] = mapped_column(JSON, default=list)
    historical_requests_served: Mapped[list[str]] = mapped_column(JSON, default=list)
    technical_stack: Mapped[list[str]] = mapped_column(JSON, default=list)
    external_services_used: Mapped[list[str]] = mapped_column(JSON, default=list)
    databases_or_systems_connected: Mapped[list[str]] = mapped_column(JSON, default=list)
    created_for_request_summary: Mapped[str] = mapped_column(Text, nullable=False)
    matching_profile_text: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(String(50), nullable=False)
    served_request_count: Mapped[int] = mapped_column(Integer, default=0)
    feedback_event_count: Mapped[int] = mapped_column(Integer, default=0)
    reindex_needed: Mapped[bool] = mapped_column(Boolean, default=True)
    vector_sync_status: Mapped[str] = mapped_column(String(40), default="pending")
    vector_last_indexed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    profile_version: Mapped[int] = mapped_column(Integer, default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)

    request_links: Mapped[list["RequestSolutionLink"]] = relationship(back_populates="solution", cascade="all, delete-orphan")
    recommendation_candidates: Mapped[list["RecommendationCandidate"]] = relationship(
        back_populates="solution",
        foreign_keys="RecommendationCandidate.solution_id",
    )
    tag_links: Mapped[list["SolutionTagLink"]] = relationship(back_populates="solution", cascade="all, delete-orphan")
    profile_versions: Mapped[list["SolutionProfileVersion"]] = relationship(back_populates="solution", cascade="all, delete-orphan")


class IntakeRequest(Base):
    __tablename__ = "requests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    request_title: Mapped[str] = mapped_column(String(255), nullable=False)
    request_description: Mapped[str] = mapped_column(Text, nullable=False)
    department_or_domain: Mapped[str] = mapped_column(String(100), nullable=False)
    department_id: Mapped[int | None] = mapped_column(ForeignKey("departments.id"), nullable=True)
    expected_output: Mapped[str] = mapped_column(String(120), nullable=False)
    expected_output_family: Mapped[str] = mapped_column(String(80), default="")
    input_data_sources: Mapped[list[str]] = mapped_column(JSON, default=list)
    input_data_source_categories: Mapped[list[str]] = mapped_column(JSON, default=list)
    deployment_preference: Mapped[str] = mapped_column(String(50), nullable=False)
    sensitivity_requirement: Mapped[str] = mapped_column(String(100), nullable=False)
    business_objective: Mapped[str] = mapped_column(Text, default="")
    known_similar_solution: Mapped[str] = mapped_column(String(255), default="")
    request_profile_text: Mapped[str] = mapped_column(Text, default="")
    latest_decision_outcome: Mapped[str | None] = mapped_column(String(80), nullable=True)
    accepted_solution_id: Mapped[int | None] = mapped_column(ForeignKey("solutions.id"), nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="submitted")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)

    recommendation_runs: Mapped[list["RecommendationRun"]] = relationship(back_populates="request", cascade="all, delete-orphan")
    feedback_events: Mapped[list["FeedbackEvent"]] = relationship(back_populates="request", cascade="all, delete-orphan")
    gap_analysis_results: Mapped[list["GapAnalysisResult"]] = relationship(back_populates="request", cascade="all, delete-orphan")
    request_solution_links: Mapped[list["RequestSolutionLink"]] = relationship(back_populates="request", cascade="all, delete-orphan")


class RecommendationRun(Base):
    __tablename__ = "recommendation_runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    request_id: Mapped[int] = mapped_column(ForeignKey("requests.id"), nullable=False)
    run_type: Mapped[str] = mapped_column(String(30), nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="completed")
    top_k_requested: Mapped[int] = mapped_column(Integer, default=5)
    retrieved_candidate_count: Mapped[int] = mapped_column(Integer, default=0)
    weights_version: Mapped[str] = mapped_column(String(30), default="v1")
    semantic_query_text: Mapped[str] = mapped_column(Text, nullable=False)
    missing_capability_text: Mapped[str] = mapped_column(Text, default="")
    missing_capability_profile_text: Mapped[str] = mapped_column(Text, default="")
    retrieval_source: Mapped[str] = mapped_column(String(40), default="qdrant")
    recommended_action: Mapped[str | None] = mapped_column(String(80), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    request: Mapped["IntakeRequest"] = relationship(back_populates="recommendation_runs")
    candidates: Mapped[list["RecommendationCandidate"]] = relationship(
        back_populates="recommendation_run",
        cascade="all, delete-orphan",
        order_by="RecommendationCandidate.rank",
    )


class RecommendationCandidate(Base):
    __tablename__ = "recommendation_candidates"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    recommendation_run_id: Mapped[int] = mapped_column(ForeignKey("recommendation_runs.id"), nullable=False)
    solution_id: Mapped[int] = mapped_column(ForeignKey("solutions.id"), nullable=False)
    rank: Mapped[int] = mapped_column(Integer, nullable=False)
    semantic_similarity: Mapped[float] = mapped_column(Float, nullable=False)
    output_compatibility: Mapped[float] = mapped_column(Float, nullable=False)
    data_source_overlap: Mapped[float] = mapped_column(Float, nullable=False)
    deployment_fit: Mapped[float] = mapped_column(Float, nullable=False)
    sensitivity_fit: Mapped[float] = mapped_column(Float, nullable=False)
    department_fit: Mapped[float] = mapped_column(Float, nullable=False)
    final_score: Mapped[float] = mapped_column(Float, nullable=False)
    decision_hint: Mapped[str] = mapped_column(String(80), nullable=False)
    explanation: Mapped[str] = mapped_column(Text, nullable=False)
    score_breakdown: Mapped[dict[str, float]] = mapped_column(JSON, default=dict)
    complementary_to_solution_id: Mapped[int | None] = mapped_column(ForeignKey("solutions.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    recommendation_run: Mapped["RecommendationRun"] = relationship(back_populates="candidates", foreign_keys=[recommendation_run_id])
    solution: Mapped["Solution"] = relationship(back_populates="recommendation_candidates", foreign_keys=[solution_id])


class FeedbackEvent(Base):
    __tablename__ = "feedback_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    request_id: Mapped[int] = mapped_column(ForeignKey("requests.id"), nullable=False)
    recommendation_run_id: Mapped[int | None] = mapped_column(ForeignKey("recommendation_runs.id"), nullable=True)
    recommendation_candidate_id: Mapped[int | None] = mapped_column(ForeignKey("recommendation_candidates.id"), nullable=True)
    feedback_type: Mapped[str] = mapped_column(String(40), nullable=False)
    rejection_reason: Mapped[str] = mapped_column(Text, default="")
    missing_capability_text: Mapped[str] = mapped_column(Text, default="")
    feedback_notes: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    request: Mapped["IntakeRequest"] = relationship(back_populates="feedback_events")


class GapAnalysisResult(Base):
    __tablename__ = "gap_analysis_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    request_id: Mapped[int] = mapped_column(ForeignKey("requests.id"), nullable=False)
    recommendation_run_id: Mapped[int] = mapped_column(ForeignKey("recommendation_runs.id"), nullable=False)
    primary_solution_id: Mapped[int] = mapped_column(ForeignKey("solutions.id"), nullable=False)
    missing_capability_text: Mapped[str] = mapped_column(Text, nullable=False)
    missing_capability_profile_text: Mapped[str] = mapped_column(Text, nullable=False)
    complementary_solution_ids: Mapped[list[int]] = mapped_column(JSON, default=list)
    recommended_action: Mapped[str] = mapped_column(String(80), nullable=False)
    rationale: Mapped[str] = mapped_column(Text, nullable=False)
    collaboration_recommended: Mapped[bool] = mapped_column(Boolean, default=False)
    new_development_candidate: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    request: Mapped["IntakeRequest"] = relationship(back_populates="gap_analysis_results")


class RequestSolutionLink(Base):
    __tablename__ = "request_solution_links"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    request_id: Mapped[int] = mapped_column(ForeignKey("requests.id"), nullable=False)
    solution_id: Mapped[int] = mapped_column(ForeignKey("solutions.id"), nullable=False)
    recommendation_run_id: Mapped[int | None] = mapped_column(ForeignKey("recommendation_runs.id"), nullable=True)
    recommendation_candidate_id: Mapped[int | None] = mapped_column(ForeignKey("recommendation_candidates.id"), nullable=True)
    relation_type: Mapped[str] = mapped_column(String(80), nullable=False)
    notes: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    request: Mapped["IntakeRequest"] = relationship(back_populates="request_solution_links")
    solution: Mapped["Solution"] = relationship(back_populates="request_links")


class SolutionTag(Base):
    __tablename__ = "solution_tags"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    tag_name: Mapped[str] = mapped_column(String(80), nullable=False, unique=True)
    tag_type: Mapped[str] = mapped_column(String(40), default="capability")
    description: Mapped[str] = mapped_column(Text, default="")

    links: Mapped[list["SolutionTagLink"]] = relationship(back_populates="tag", cascade="all, delete-orphan")


class SolutionTagLink(Base):
    __tablename__ = "solution_tag_links"
    __table_args__ = (UniqueConstraint("solution_id", "tag_id", name="uq_solution_tag_link"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    solution_id: Mapped[int] = mapped_column(ForeignKey("solutions.id"), nullable=False)
    tag_id: Mapped[int] = mapped_column(ForeignKey("solution_tags.id"), nullable=False)

    solution: Mapped["Solution"] = relationship(back_populates="tag_links")
    tag: Mapped["SolutionTag"] = relationship(back_populates="links")


class SolutionProfileVersion(Base):
    __tablename__ = "solution_profile_versions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    solution_id: Mapped[int] = mapped_column(ForeignKey("solutions.id"), nullable=False)
    profile_version: Mapped[int] = mapped_column(Integer, nullable=False)
    matching_profile_text: Mapped[str] = mapped_column(Text, nullable=False)
    source_snapshot: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    change_reason: Mapped[str] = mapped_column(String(80), default="seed_or_regeneration")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    solution: Mapped["Solution"] = relationship(back_populates="profile_versions")
