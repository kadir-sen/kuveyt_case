from __future__ import annotations

from functools import lru_cache

from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session, selectinload

from app.core.config import Settings, get_settings
from app.db.models import (
    Department,
    FeedbackEvent,
    GapAnalysisResult,
    IntakeRequest,
    RecommendationCandidate,
    RecommendationRun,
    RequestSolutionLink,
    Solution,
    SolutionProfileVersion,
    Team,
    utc_now,
)
from app.db.seed_data import REQUEST_EXAMPLES
from app.schemas.dashboard import DashboardSummary
from app.schemas.recommendation import GapAnalysisRunCreate, RequestDetailResponse
from app.schemas.request import FeedbackAcceptCreate, FeedbackRejectCreate, RequestCreate, RequestExample
from app.schemas.solution import SolutionCreate, SolutionUpdate
from app.services.embedding_service import EmbeddingService
from app.services.localization_service import localize_payload
from app.services.matching_engine import MatchingEngine
from app.services.qdrant_service import QdrantService
from app.utils.profile import build_request_profile, build_solution_matching_profile
from app.utils.taxonomy import (
    infer_data_source_categories,
    infer_infrastructure_requirement_class,
    infer_output_family,
)


@lru_cache
def get_embedding_service() -> EmbeddingService:
    return EmbeddingService(get_settings())


@lru_cache
def get_matching_engine() -> MatchingEngine:
    return MatchingEngine()


@lru_cache
def get_qdrant_service() -> QdrantService:
    embedding_service = get_embedding_service()
    vector_size = len(embedding_service.embed_text("vector size probe"))
    service = QdrantService(get_settings(), vector_size=vector_size)
    service.ensure_collection()
    return service


class PlatformService:
    def __init__(self, db: Session, settings: Settings) -> None:
        self.db = db
        self.settings = settings
        self.embedding_service = get_embedding_service()
        self.matching_engine = get_matching_engine()
        self.qdrant_service = get_qdrant_service()

    def list_request_examples(self) -> list[RequestExample]:
        return [RequestExample(**localize_payload(self._map_request_payload(item))) for item in REQUEST_EXAMPLES]

    def list_solutions(self, search: str | None = None) -> list[Solution]:
        query = select(Solution).order_by(Solution.solution_name.asc())
        if search:
            like_term = f"%{search.lower()}%"
            query = query.where(
                Solution.solution_name.ilike(like_term)
                | Solution.business_problem_solved.ilike(like_term)
                | Solution.owner_team.ilike(like_term)
                | Solution.usage_domain_or_department.ilike(like_term)
            )
        return list(self.db.scalars(query))

    def get_solution(self, solution_id: int) -> Solution | None:
        return self.db.get(Solution, solution_id)

    def create_solution(self, payload: SolutionCreate) -> Solution:
        solution_data = payload.model_dump()
        self._prepare_solution_payload(solution_data)
        solution = Solution(**solution_data)
        self.db.add(solution)
        self.db.flush()
        self._record_solution_profile_version(solution, change_reason="solution_created")
        self._index_solution(solution)
        self.db.commit()
        self.db.refresh(solution)
        return solution

    def update_solution(self, solution_id: int, payload: SolutionUpdate) -> Solution | None:
        solution = self.get_solution(solution_id)
        if solution is None:
            return None
        previous_profile = solution.matching_profile_text
        for key, value in payload.model_dump().items():
            setattr(solution, key, value)
        self._prepare_solution_entity(solution)
        if solution.matching_profile_text != previous_profile:
            solution.profile_version += 1
            self._record_solution_profile_version(solution, change_reason="solution_updated")
        self._index_solution(solution)
        self.db.commit()
        self.db.refresh(solution)
        return solution

    def reindex_solutions(self) -> dict[str, str | int]:
        solutions = self.list_solutions()
        self.qdrant_service.ensure_collection()
        vectors = self.embedding_service.embed_texts([solution.matching_profile_text or build_solution_matching_profile(solution) for solution in solutions])
        payloads: list[tuple[Solution, list[float]]] = []
        for solution, vector in zip(solutions, vectors, strict=False):
            if not solution.matching_profile_text:
                self._prepare_solution_entity(solution)
            solution.vector_sync_status = "indexed"
            solution.vector_last_indexed_at = utc_now()
            solution.reindex_needed = False
            payloads.append((solution, vector))
        self.qdrant_service.upsert_many(payloads)
        self.db.commit()
        return {
            "collection": self.settings.qdrant_collection_name,
            "indexed_solution_count": len(solutions),
            "retrieval_source": "qdrant" if self.qdrant_service.enabled else "in-memory-fallback",
        }

    def create_request(self, payload: RequestCreate) -> IntakeRequest:
        request_data = payload.model_dump()
        self._prepare_request_payload(request_data)
        request = IntakeRequest(**request_data)
        self.db.add(request)
        self.db.commit()
        self.db.refresh(request)
        return request

    def get_request_detail(self, request_id: int) -> RequestDetailResponse | None:
        request = self.db.scalar(
            select(IntakeRequest)
            .options(
                selectinload(IntakeRequest.recommendation_runs)
                .selectinload(RecommendationRun.candidates)
                .selectinload(RecommendationCandidate.solution),
                selectinload(IntakeRequest.feedback_events),
                selectinload(IntakeRequest.gap_analysis_results),
                selectinload(IntakeRequest.request_solution_links).selectinload(RequestSolutionLink.solution),
            )
            .where(IntakeRequest.id == request_id)
        )
        if request is None:
            return None
        primary_run = next((run for run in sorted(request.recommendation_runs, key=lambda item: item.created_at, reverse=True) if run.run_type == "primary"), None)
        secondary_run = next((run for run in sorted(request.recommendation_runs, key=lambda item: item.created_at, reverse=True) if run.run_type == "secondary"), None)
        gap_analysis = sorted(request.gap_analysis_results, key=lambda item: item.created_at, reverse=True)[0] if request.gap_analysis_results else None
        return RequestDetailResponse(
            request=request,
            primary_run=primary_run,
            secondary_run=secondary_run,
            gap_analysis=gap_analysis,
            feedback_events=sorted(request.feedback_events, key=lambda item: item.created_at, reverse=True),
            request_solution_links=sorted(request.request_solution_links, key=lambda item: item.created_at, reverse=True),
        )

    def run_recommendation(self, request_id: int, run_type: str = "primary", top_k: int = 5, missing_capability_text: str = "") -> RecommendationRun | None:
        request = self.db.get(IntakeRequest, request_id)
        if request is None:
            return None
        semantic_query_text = build_request_profile(request, missing_capability_text=missing_capability_text)
        query_vector = self.embedding_service.embed_text(semantic_query_text)
        matches = self.qdrant_service.search(query_vector=query_vector, limit=top_k + (1 if run_type == "secondary" else 0))
        solution_ids = [match.solution_id for match in matches]
        solutions = {
            solution.id: solution
            for solution in self.db.scalars(select(Solution).where(Solution.id.in_(solution_ids))).all()
        }
        ordered_candidates: list[tuple[Solution, float]] = []
        for match in matches:
            solution = solutions.get(match.solution_id)
            if solution is None:
                continue
            ordered_candidates.append((solution, match.score))
        primary_solution_id = None
        if run_type == "secondary":
            previous_primary = self.db.scalar(
                select(RecommendationCandidate)
                .join(RecommendationRun)
                .where(RecommendationRun.request_id == request_id, RecommendationRun.run_type == "primary")
                .order_by(RecommendationRun.created_at.desc(), RecommendationCandidate.rank.asc())
            )
            primary_solution_id = previous_primary.solution_id if previous_primary else None
            ordered_candidates = [item for item in ordered_candidates if item[0].id != primary_solution_id]
        ranked_candidates = self.matching_engine.rerank(
            request=request,
            candidate_solutions=ordered_candidates[:top_k],
            primary_solution_id=primary_solution_id,
        )
        recommendation_run = RecommendationRun(
            request_id=request.id,
            run_type=run_type,
            status="completed",
            top_k_requested=top_k,
            retrieved_candidate_count=len(ordered_candidates),
            weights_version="v1_55_10_10_10_10_05",
            semantic_query_text=semantic_query_text,
            missing_capability_text=missing_capability_text,
            missing_capability_profile_text=semantic_query_text if missing_capability_text else "",
            retrieval_source="qdrant" if self.qdrant_service.enabled else "in-memory-fallback",
        )
        self.db.add(recommendation_run)
        self.db.flush()
        for candidate in ranked_candidates:
            candidate.recommendation_run_id = recommendation_run.id
            self.db.add(candidate)
        top_candidate = ranked_candidates[0] if ranked_candidates else None
        recommendation_run.recommended_action = top_candidate.decision_hint if top_candidate else "new_solution_candidate"
        request.status = "recommended" if run_type == "primary" else "gap_reviewed"
        self.db.commit()
        return self.get_recommendation_run(recommendation_run.id)

    def get_recommendation_run(self, run_id: int) -> RecommendationRun | None:
        return self.db.scalar(
            select(RecommendationRun)
            .options(selectinload(RecommendationRun.candidates).selectinload(RecommendationCandidate.solution))
            .where(RecommendationRun.id == run_id)
        )

    def accept_recommendation(self, payload: FeedbackAcceptCreate) -> tuple[IntakeRequest | None, RecommendationRun | None]:
        request = self.db.get(IntakeRequest, payload.request_id)
        run = self.get_recommendation_run(payload.recommendation_run_id)
        candidate = self.db.get(RecommendationCandidate, payload.recommendation_candidate_id)
        if request is None or run is None or candidate is None:
            return None, None
        if request.feedback_events:
            raise ValueError("Bu talep icin zaten geri bildirim mevcut")
        solution = self.db.get(Solution, candidate.solution_id)
        if solution is None:
            return None, None
        feedback = FeedbackEvent(
            request_id=request.id,
            recommendation_run_id=run.id,
            recommendation_candidate_id=candidate.id,
            feedback_type="accepted",
            feedback_notes=payload.feedback_notes,
        )
        self.db.add(feedback)
        link = RequestSolutionLink(
            request_id=request.id,
            solution_id=solution.id,
            recommendation_run_id=run.id,
            recommendation_candidate_id=candidate.id,
            relation_type="reuse_existing_solution" if candidate.decision_hint == "reuse_existing_solution" else "accepted_solution",
            notes=payload.feedback_notes,
        )
        self.db.add(link)
        request.accepted_solution_id = solution.id
        request.latest_decision_outcome = candidate.decision_hint
        request.status = "accepted"
        if request.request_title not in solution.historical_requests_served:
            solution.historical_requests_served = [*solution.historical_requests_served, request.request_title]
        use_case_summary = request.request_description[:160]
        if use_case_summary not in solution.active_use_cases:
            solution.active_use_cases = [*solution.active_use_cases, use_case_summary][-10:]
        solution.served_request_count = len(solution.historical_requests_served)
        solution.feedback_event_count += 1
        previous_profile = solution.matching_profile_text
        self._prepare_solution_entity(solution)
        if solution.matching_profile_text != previous_profile:
            solution.profile_version += 1
            self._record_solution_profile_version(solution, change_reason="accepted_request_enrichment")
        self._index_solution(solution)
        self.db.commit()
        self.db.refresh(request)
        return request, self.get_recommendation_run(run.id)

    def reject_recommendation(self, payload: FeedbackRejectCreate) -> tuple[IntakeRequest | None, RecommendationRun | None]:
        request = self.db.get(IntakeRequest, payload.request_id)
        run = self.get_recommendation_run(payload.recommendation_run_id)
        candidate = self.db.get(RecommendationCandidate, payload.recommendation_candidate_id)
        if request is None or run is None or candidate is None:
            return None, None
        if request.feedback_events:
            raise ValueError("Bu talep icin zaten geri bildirim mevcut")
        feedback = FeedbackEvent(
            request_id=request.id,
            recommendation_run_id=run.id,
            recommendation_candidate_id=candidate.id,
            feedback_type="rejected",
            rejection_reason=payload.rejection_reason,
            missing_capability_text=payload.missing_capability_text,
            feedback_notes=payload.feedback_notes,
        )
        self.db.add(feedback)
        request.status = "rejected"
        request.latest_decision_outcome = "gap_analysis_pending"
        solution = self.db.get(Solution, candidate.solution_id)
        if solution is not None:
            solution.feedback_event_count += 1
        self.db.commit()
        gap_payload = GapAnalysisRunCreate(
            request_id=request.id,
            primary_recommendation_run_id=run.id,
            primary_recommendation_candidate_id=candidate.id,
            missing_capability_text=payload.missing_capability_text,
        )
        secondary_run = self.run_gap_analysis(gap_payload)
        refreshed_request = self.db.get(IntakeRequest, request.id)
        return refreshed_request, secondary_run

    def run_gap_analysis(self, payload: GapAnalysisRunCreate) -> RecommendationRun | None:
        request = self.db.get(IntakeRequest, payload.request_id)
        primary_candidate = self.db.get(RecommendationCandidate, payload.primary_recommendation_candidate_id)
        if request is None or primary_candidate is None:
            return None
        secondary_run = self.run_recommendation(
            request_id=request.id,
            run_type="secondary",
            top_k=5,
            missing_capability_text=payload.missing_capability_text,
        )
        if secondary_run is None:
            return None
        complementary_solution_ids = [candidate.solution_id for candidate in secondary_run.candidates[:2]]
        decision, rationale, collaboration_recommended, new_development_candidate = self._gap_decision(
            primary_candidate=primary_candidate,
            secondary_run=secondary_run,
        )
        gap_analysis = GapAnalysisResult(
            request_id=request.id,
            recommendation_run_id=secondary_run.id,
            primary_solution_id=primary_candidate.solution_id,
            missing_capability_text=payload.missing_capability_text,
            missing_capability_profile_text=build_request_profile(request, missing_capability_text=payload.missing_capability_text),
            complementary_solution_ids=complementary_solution_ids,
            recommended_action=decision,
            rationale=rationale,
            collaboration_recommended=collaboration_recommended,
            new_development_candidate=new_development_candidate,
        )
        self.db.add(gap_analysis)
        request.latest_decision_outcome = decision
        request.status = "gap_analysis_completed"
        secondary_run.recommended_action = decision
        if collaboration_recommended and complementary_solution_ids:
            complementary_candidates = secondary_run.candidates[:2]
            for candidate in complementary_candidates:
                self.db.add(
                    RequestSolutionLink(
                        request_id=request.id,
                        solution_id=candidate.solution_id,
                        recommendation_run_id=secondary_run.id,
                        recommendation_candidate_id=candidate.id,
                        relation_type="complementary_candidate",
                        notes=payload.missing_capability_text,
                    )
                )
        self.db.commit()
        return self.get_recommendation_run(secondary_run.id)

    def get_latest_gap_analysis(self, request_id: int) -> GapAnalysisResult | None:
        return self.db.scalar(
            select(GapAnalysisResult)
            .where(GapAnalysisResult.request_id == request_id)
            .order_by(GapAnalysisResult.created_at.desc())
        )

    def get_dashboard_summary(self) -> DashboardSummary:
        total_solutions = self.db.scalar(select(func.count()).select_from(Solution)) or 0
        total_requests = self.db.scalar(select(func.count()).select_from(IntakeRequest)) or 0
        accepted_matches = self.db.scalar(
            select(func.count()).select_from(FeedbackEvent).where(FeedbackEvent.feedback_type == "accepted")
        ) or 0
        rejected_matches = self.db.scalar(
            select(func.count()).select_from(FeedbackEvent).where(FeedbackEvent.feedback_type == "rejected")
        ) or 0
        new_development_candidates = self.db.scalar(
            select(func.count()).select_from(GapAnalysisResult).where(GapAnalysisResult.new_development_candidate.is_(True))
        ) or 0
        recent_requests = list(self.db.scalars(select(IntakeRequest).order_by(desc(IntakeRequest.created_at)).limit(6)))
        return DashboardSummary(
            total_solutions=total_solutions,
            total_requests=total_requests,
            accepted_matches=accepted_matches,
            rejected_matches=rejected_matches,
            new_development_candidates=new_development_candidates,
            vector_index_status="qdrant" if self.qdrant_service.enabled else "in-memory-fallback",
            recent_requests=recent_requests,
        )

    def initialize_vector_index(self) -> dict[str, str | int]:
        return self.reindex_solutions()

    def _index_solution(self, solution: Solution) -> None:
        self._prepare_solution_entity(solution)
        vector = self.embedding_service.embed_text(solution.matching_profile_text)
        self.qdrant_service.ensure_collection()
        self.qdrant_service.upsert_solution(solution, vector)
        solution.vector_sync_status = "indexed"
        solution.vector_last_indexed_at = utc_now()
        solution.reindex_needed = False

    def _prepare_solution_payload(self, payload: dict) -> None:
        department = self._get_or_create_department(payload["usage_domain_or_department"])
        owner_team = self._get_or_create_team(payload["owner_team"], department.id if department else None)
        payload["department_id"] = department.id if department else None
        payload["owner_team_id"] = owner_team.id if owner_team else None
        payload["output_family"] = infer_output_family(payload["output_type"])
        payload["data_source_categories"] = infer_data_source_categories(payload["input_data_sources"])
        payload["infrastructure_requirement_class"] = infer_infrastructure_requirement_class(payload["infrastructure_requirements"])
        payload["served_request_count"] = len(payload.get("historical_requests_served", []))
        payload["matching_profile_text"] = build_solution_matching_profile(payload)
        payload["reindex_needed"] = True

    def _prepare_solution_entity(self, solution: Solution) -> None:
        department = self._get_or_create_department(solution.usage_domain_or_department)
        owner_team = self._get_or_create_team(solution.owner_team, department.id if department else None)
        solution.department_id = department.id if department else None
        solution.owner_team_id = owner_team.id if owner_team else None
        solution.output_family = infer_output_family(solution.output_type)
        solution.data_source_categories = infer_data_source_categories(solution.input_data_sources)
        solution.infrastructure_requirement_class = infer_infrastructure_requirement_class(solution.infrastructure_requirements)
        solution.served_request_count = len(solution.historical_requests_served)
        solution.matching_profile_text = build_solution_matching_profile(solution)
        solution.reindex_needed = True

    def _prepare_request_payload(self, payload: dict) -> None:
        department = self._get_or_create_department(payload["department_or_domain"])
        payload["department_id"] = department.id if department else None
        payload["expected_output_family"] = infer_output_family(payload["expected_output"])
        payload["input_data_source_categories"] = infer_data_source_categories(payload["input_data_sources"])
        payload["request_profile_text"] = build_request_profile(payload)

    def _record_solution_profile_version(self, solution: Solution, change_reason: str) -> None:
        self.db.add(
            SolutionProfileVersion(
                solution_id=solution.id,
                profile_version=solution.profile_version,
                matching_profile_text=solution.matching_profile_text,
                source_snapshot=self._solution_snapshot(solution),
                change_reason=change_reason,
            )
        )

    def _solution_snapshot(self, solution: Solution) -> dict:
        return {
            "solution_name": solution.solution_name,
            "solution_type": solution.solution_type,
            "usage_domain_or_department": solution.usage_domain_or_department,
            "owner_team": solution.owner_team,
            "input_data_sources": solution.input_data_sources,
            "data_source_categories": solution.data_source_categories,
            "output_type": solution.output_type,
            "output_family": solution.output_family,
            "deployment_type": solution.deployment_type,
            "regulation_or_data_sensitivity": solution.regulation_or_data_sensitivity,
            "status": solution.status,
            "served_request_count": solution.served_request_count,
        }

    def _get_or_create_department(self, name: str) -> Department | None:
        cleaned = name.strip()
        if not cleaned:
            return None
        department = self.db.scalar(select(Department).where(Department.name == cleaned))
        if department is None:
            department = Department(name=cleaned, description=f"Reference department/domain for {cleaned}")
            self.db.add(department)
            self.db.flush()
        return department

    def _get_or_create_team(self, name: str, department_id: int | None) -> Team | None:
        cleaned = name.strip()
        if not cleaned:
            return None
        team = self.db.scalar(select(Team).where(Team.name == cleaned))
        if team is None:
            team = Team(
                name=cleaned,
                department_id=department_id,
                description=f"Owner team reference for {cleaned}",
            )
            self.db.add(team)
            self.db.flush()
        elif team.department_id is None and department_id is not None:
            team.department_id = department_id
        return team

    def _gap_decision(
        self,
        primary_candidate: RecommendationCandidate,
        secondary_run: RecommendationRun,
    ) -> tuple[str, str, bool, bool]:
        top_secondary = secondary_run.candidates[0] if secondary_run.candidates else None
        if top_secondary and top_secondary.final_score >= 0.8:
            return (
                "reuse_existing_solution",
                "Ikinci turdaki aday, eksik yetkinligi dogrudan ve guclu bicimde karsiladigi icin yeniden kullanim oneriliyor.",
                False,
                False,
            )
        if top_secondary and primary_candidate.final_score >= 0.62 and top_secondary.final_score >= 0.58:
            return (
                "collaborate_across_solutions",
                "Ilk cozum temel ihtiyaci karsiliyor; ikinci bir cozum de eksik yetkinligi tamamlayabilir.",
                True,
                False,
            )
        if primary_candidate.final_score >= 0.68:
            return (
                "extend_existing_solution",
                "Birincil cozum talebe yakin kaliyor ve eksik yetkinlik genisletme ile kapatilabilecek kadar sinirli gorunuyor.",
                False,
                False,
            )
        return (
            "create_new_solution",
            "Ne ilk cozum ne de ikinci tur adaylar yeterli kapsami sagliyor; bu nedenle yeni gelistirme oneriliyor.",
            False,
            True,
        )

    def _map_request_payload(self, payload: dict) -> dict:
        return {
            "request_title": payload["request_title"],
            "request_description": payload["request_description"],
            "department_or_domain": payload.get("department_or_domain", payload.get("department", "")),
            "expected_output": payload["expected_output"],
            "input_data_sources": payload.get("input_data_sources", payload.get("data_sources", [])),
            "deployment_preference": payload["deployment_preference"],
            "sensitivity_requirement": payload.get("sensitivity_requirement", payload.get("sensitivity_level", "")),
            "business_objective": payload.get("business_objective", ", ".join(payload.get("objective_kpis", []))),
            "known_similar_solution": payload.get("known_similar_solution", ""),
        }
