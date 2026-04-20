from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import (
    Department,
    FeedbackEvent,
    IntakeRequest,
    RecommendationCandidate,
    RecommendationRun,
    RequestSolutionLink,
    Solution,
    SolutionProfileVersion,
    SolutionTag,
    SolutionTagLink,
    Team,
)
from app.utils.profile import build_request_profile, build_solution_matching_profile
from app.utils.taxonomy import (
    infer_data_source_categories,
    infer_infrastructure_requirement_class,
    infer_output_family,
    infer_solution_tags,
)


class DataQualityService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def enrich_database(self) -> None:
        departments = self._sync_departments()
        teams = self._sync_teams(departments)
        self._enrich_solutions(departments, teams)
        self._enrich_requests(departments)
        self._sync_solution_tags()
        self._ensure_profile_versions()
        self._backfill_history_from_links()
        self._backfill_recommendation_history()
        self.db.commit()

    def _sync_departments(self) -> dict[str, Department]:
        names = set()
        for solution in self.db.scalars(select(Solution)).all():
            names.add(solution.usage_domain_or_department)
        for request in self.db.scalars(select(IntakeRequest)).all():
            names.add(request.department_or_domain)

        existing = {item.name: item for item in self.db.scalars(select(Department)).all()}
        for name in sorted(names):
            if name not in existing:
                department = Department(name=name, description=f"Reference department/domain for {name}")
                self.db.add(department)
                self.db.flush()
                existing[name] = department
        return existing

    def _sync_teams(self, departments: dict[str, Department]) -> dict[str, Team]:
        existing = {item.name: item for item in self.db.scalars(select(Team)).all()}
        for solution in self.db.scalars(select(Solution)).all():
            if solution.owner_team not in existing:
                team = Team(
                    name=solution.owner_team,
                    department_id=departments[solution.usage_domain_or_department].id if solution.usage_domain_or_department in departments else None,
                    description=f"Owner team for solution inventory records in {solution.usage_domain_or_department}",
                )
                self.db.add(team)
                self.db.flush()
                existing[team.name] = team
        return existing

    def _enrich_solutions(self, departments: dict[str, Department], teams: dict[str, Team]) -> None:
        for solution in self.db.scalars(select(Solution)).all():
            solution.department_id = departments.get(solution.usage_domain_or_department).id if departments.get(solution.usage_domain_or_department) else None
            solution.owner_team_id = teams.get(solution.owner_team).id if teams.get(solution.owner_team) else None
            solution.output_family = infer_output_family(solution.output_type)
            solution.data_source_categories = infer_data_source_categories(solution.input_data_sources)
            solution.infrastructure_requirement_class = infer_infrastructure_requirement_class(solution.infrastructure_requirements)
            solution.matching_profile_text = build_solution_matching_profile(solution)
            solution.served_request_count = len(solution.historical_requests_served)
            solution.reindex_needed = True if not solution.vector_last_indexed_at else False

    def _enrich_requests(self, departments: dict[str, Department]) -> None:
        for request in self.db.scalars(select(IntakeRequest)).all():
            request.department_id = departments.get(request.department_or_domain).id if departments.get(request.department_or_domain) else None
            request.expected_output_family = infer_output_family(request.expected_output)
            request.input_data_source_categories = infer_data_source_categories(request.input_data_sources)
            request.request_profile_text = build_request_profile(request)

    def _sync_solution_tags(self) -> None:
        existing_tags = {item.tag_name: item for item in self.db.scalars(select(SolutionTag)).all()}
        existing_links = {
            (link.solution_id, link.tag_id)
            for link in self.db.scalars(select(SolutionTagLink)).all()
        }
        for solution in self.db.scalars(select(Solution)).all():
            tags = infer_solution_tags(
                solution.solution_type,
                solution.output_family,
                solution.deployment_type,
                solution.usage_domain_or_department,
            )
            for tag_name in tags:
                tag = existing_tags.get(tag_name)
                if tag is None:
                    tag = SolutionTag(tag_name=tag_name, tag_type="capability", description=f"Derived tag {tag_name}")
                    self.db.add(tag)
                    self.db.flush()
                    existing_tags[tag_name] = tag
                if (solution.id, tag.id) not in existing_links:
                    self.db.add(SolutionTagLink(solution_id=solution.id, tag_id=tag.id))
                    existing_links.add((solution.id, tag.id))

    def _ensure_profile_versions(self) -> None:
        existing_solution_ids = {
            solution_id
            for (solution_id,) in self.db.execute(select(SolutionProfileVersion.solution_id).distinct()).all()
        }
        for solution in self.db.scalars(select(Solution)).all():
            if solution.id not in existing_solution_ids:
                self.db.add(
                    SolutionProfileVersion(
                        solution_id=solution.id,
                        profile_version=solution.profile_version,
                        matching_profile_text=solution.matching_profile_text,
                        source_snapshot={
                            "solution_name": solution.solution_name,
                            "solution_type": solution.solution_type,
                            "usage_domain_or_department": solution.usage_domain_or_department,
                            "output_type": solution.output_type,
                        },
                        change_reason="initial_backfill",
                    )
                )

    def _backfill_history_from_links(self) -> None:
        feedback_by_solution: dict[int, int] = {}
        for event in self.db.scalars(select(FeedbackEvent)).all():
            if event.recommendation_candidate_id is None:
                continue
            candidate = self.db.get(RecommendationCandidate, event.recommendation_candidate_id)
            if candidate is None:
                continue
            feedback_by_solution[candidate.solution_id] = feedback_by_solution.get(candidate.solution_id, 0) + 1
        for solution in self.db.scalars(select(Solution)).all():
            solution.feedback_event_count = feedback_by_solution.get(solution.id, 0)

    def _backfill_recommendation_history(self) -> None:
        has_runs = self.db.scalar(select(RecommendationRun.id).limit(1))
        if has_runs:
            return
        requests = self.db.scalars(select(IntakeRequest).order_by(IntakeRequest.id)).all()
        for request in requests:
            if request.accepted_solution_id is None:
                continue
            solution = self.db.get(Solution, request.accepted_solution_id)
            if solution is None:
                continue
            run = RecommendationRun(
                request_id=request.id,
                run_type="primary",
                status="completed",
                top_k_requested=5,
                retrieved_candidate_count=1,
                weights_version="v1",
                semantic_query_text=request.request_profile_text,
                retrieval_source="historical-seed",
                recommended_action="reuse_existing_solution",
            )
            self.db.add(run)
            self.db.flush()
            candidate = RecommendationCandidate(
                recommendation_run_id=run.id,
                solution_id=solution.id,
                rank=1,
                semantic_similarity=0.92,
                output_compatibility=0.9,
                data_source_overlap=0.85,
                deployment_fit=0.9,
                sensitivity_fit=1.0,
                department_fit=1.0,
                final_score=0.915,
                decision_hint="reuse_existing_solution",
                explanation=f"{solution.solution_name} is a historically accepted seeded recommendation for this request pattern.",
                score_breakdown={
                    "semantic_similarity": 0.92,
                    "output_compatibility": 0.9,
                    "data_source_overlap": 0.85,
                    "deployment_fit": 0.9,
                    "sensitivity_fit": 1.0,
                    "department_fit": 1.0,
                },
            )
            self.db.add(candidate)
            self.db.flush()
            if not any(event.request_id == request.id for event in self.db.scalars(select(FeedbackEvent).where(FeedbackEvent.request_id == request.id)).all()):
                self.db.add(
                    FeedbackEvent(
                        request_id=request.id,
                        recommendation_run_id=run.id,
                        recommendation_candidate_id=candidate.id,
                        feedback_type="accepted",
                        feedback_notes="Backfilled from historical seeded acceptance.",
                    )
                )
                solution.feedback_event_count += 1
