from __future__ import annotations

from app.db.models import GapAnalysisResult, IntakeRequest, Recommendation, Solution
from app.services.explanation_service import ExplanationService
from app.utils.text import normalize_text


DIMENSION_LABELS = {
    "output_similarity": "Output format or deliverable differs",
    "data_source_similarity": "Required data sources are not sufficiently covered",
    "department_similarity": "Usage context is in a different department or journey",
    "solution_type_similarity": "Requested solution style differs from current capability",
    "deployment_compatibility": "Deployment preference is not fully aligned",
    "regulation_compatibility": "Sensitivity or control posture is not fully aligned",
    "infrastructure_compatibility": "Infrastructure footprint may need change",
    "objective_similarity": "Target KPI or objective is only partially covered",
    "target_user_similarity": "Target operating users are different from current users",
}


class GapAnalysisService:
    def __init__(self, explanation_service: ExplanationService) -> None:
        self.explanation_service = explanation_service

    def analyze(
        self,
        request: IntakeRequest,
        primary_recommendation: Recommendation,
        primary_solution: Solution,
        secondary_recommendations: list[Recommendation],
        rejection_reason: str,
    ) -> GapAnalysisResult:
        missing_capabilities = self._extract_missing_capabilities(primary_recommendation, rejection_reason)
        top_secondary = secondary_recommendations[0] if secondary_recommendations else None

        extend_existing = primary_recommendation.overall_score >= 0.72 and len(missing_capabilities) <= 3
        collaboration_recommended = bool(
            top_secondary
            and top_secondary.overall_score >= 0.62
            and top_secondary.solution_id != primary_solution.id
        )
        new_development_candidate = not extend_existing and not collaboration_recommended

        if extend_existing:
            recommended_path = "extend_existing"
        elif collaboration_recommended:
            recommended_path = "collaborate"
        else:
            recommended_path = "new_development"

        secondary_note = ""
        if top_secondary:
            secondary_note = (
                f" Secondary recommendation {top_secondary.solution.solution_name} can cover adjacent needs with a "
                f"{top_secondary.recommendation_decision.replace('_', ' ')} posture."
            )

        fallback_summary = (
            f"The primary match {primary_solution.solution_name} does not fully satisfy the request because "
            f"{'; '.join(missing_capabilities)}."
            f"{secondary_note}"
        )
        gap_summary = self.explanation_service.build_gap_summary(
            request_summary={
                "title": request.request_title,
                "description": request.request_description,
                "department": request.department,
            },
            solution_summary={
                "solution_name": primary_solution.solution_name,
                "owner_team": primary_solution.owner_team,
                "solution_type": primary_solution.solution_type,
            },
            missing_capabilities=missing_capabilities,
            fallback_text=fallback_summary,
        )

        collaboration_notes = ""
        if collaboration_recommended and top_secondary:
            collaboration_notes = (
                f"Consider a collaboration between {primary_solution.owner_team} and "
                f"{top_secondary.solution.owner_team} to combine reuse with missing capabilities."
            )

        return GapAnalysisResult(
            request_id=request.id,
            primary_solution_id=primary_solution.id,
            missing_capabilities=missing_capabilities,
            gap_summary=gap_summary,
            extend_existing=extend_existing,
            collaboration_recommended=collaboration_recommended,
            new_development_candidate=new_development_candidate,
            recommended_path=recommended_path,
            collaboration_notes=collaboration_notes,
        )

    def _extract_missing_capabilities(self, recommendation: Recommendation, rejection_reason: str) -> list[str]:
        gaps = [
            label
            for dimension, label in DIMENSION_LABELS.items()
            if recommendation.matching_dimensions.get(dimension, 1.0) < 0.55
        ]
        reason = normalize_text(rejection_reason)
        if "real time" in reason or "latency" in reason:
            gaps.append("Latency or real-time operating needs are missing")
        if "ocr" in reason or "extract" in reason:
            gaps.append("Document extraction capability is missing")
        if "approval" in reason or "workflow" in reason:
            gaps.append("Workflow orchestration depth is missing")
        if "dashboard" in reason or "visual" in reason:
            gaps.append("Decision-ready dashboard or visual output is missing")
        if "on-prem" in reason:
            gaps.append("On-prem deployment requirement needs stronger support")
        if not gaps:
            gaps.append("The request requires capability depth beyond the closest current solution")
        return list(dict.fromkeys(gaps))
