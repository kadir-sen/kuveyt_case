from __future__ import annotations

from app.db.models import IntakeRequest, RecommendationCandidate, Solution
from app.utils.profile import canonicalize_label


OUTPUT_FAMILY_MAP = {
    "grounded answer with cited passages": "answer",
    "grounded answer with citations": "answer",
    "atifli dayanakli yanit": "answer",
    "structured summary, decisions, and action items": "summary",
    "yapilandirilmis ozet, kararlar ve aksiyonlar": "summary",
    "reviewer brief": "summary",
    "inceleyici ozeti": "summary",
    "structured extracted fields and confidence scores": "extraction",
    "structured extracted fields": "extraction",
    "yapilandirilmis cikarilmis alanlar ve guven skorlari": "extraction",
    "yapilandirilmis cikarilmis alanlar": "extraction",
    "risk score and recommended review lane": "score",
    "fraud risk score with alert reason codes": "score",
    "risk skoru ve onerilen inceleme hatti": "score",
    "alarm neden kodlariyla sahtekarlik risk skoru": "score",
    "suggested action plan and compliant response options": "action-plan",
    "next-step recommendation and missing-item checklist": "action-plan",
    "onerilen aksiyon plani ve uyumlu yanit secenekleri": "action-plan",
    "sonraki adim onerisi ve eksik oge kontrol listesi": "action-plan",
    "workflow orchestration": "workflow",
    "automated compiled report and distribution log": "workflow",
    "is akisi orkestrasyonu": "workflow",
    "otomatik derlenmis rapor ve dagitim kaydi": "workflow",
    "intent label with suggested routing queue": "classification",
    "document class and workflow path": "classification",
    "onerilen yonlendirme kuyrugu ile niyet etiketi": "classification",
    "dokuman sinifi ve is akisi rotasi": "classification",
    "customer segment labels and driver features": "analytics",
    "complaint themes and driver dashboard": "analytics",
    "scorecard view with trend indicators": "analytics",
    "sql draft and recommended dashboard assets": "analytics",
    "musteri segment etiketleri ve surucu ozellikler": "analytics",
    "sikayet temalari ve surucu gosterge paneli": "analytics",
    "trend gostergeli skor karti gorunumu": "analytics",
    "sql taslagi ve onerilen pano varliklari": "analytics",
}

RELATED_DEPARTMENTS = {
    "retail banking": {"customer experience", "branch operations"},
    "lending": {"mortgage operations", "credit policy"},
    "compliance": {"aml", "financial crime", "kyc operations"},
    "finance": {"management reporting", "enterprise analytics"},
    "enterprise analytics": {"finance", "management reporting"},
    "operations": {"employee support", "service automation", "contact center"},
    "perakende bankacilik": {"musteri deneyimi", "sube operasyonlari"},
    "krediler": {"ipotek operasyonlari", "kredi politikasi"},
    "uyum": {"aml", "finansal suc", "kyc operasyonlari"},
    "finans": {"yonetim raporlama", "kurumsal analitik"},
    "kurumsal analitik": {"finans", "yonetim raporlama"},
    "operasyon": {"calisan destegi", "servis otomasyonu", "cagri merkezi"},
}


class MatchingEngine:
    def rerank(
        self,
        request: IntakeRequest,
        candidate_solutions: list[tuple[Solution, float]],
        primary_solution_id: int | None = None,
    ) -> list[RecommendationCandidate]:
        ranked: list[RecommendationCandidate] = []
        for solution, raw_semantic_score in candidate_solutions:
            semantic_similarity = self._normalize_semantic(raw_semantic_score)
            output_compatibility = self._score_output(request.expected_output, solution.output_type)
            data_source_overlap = self._score_data_sources(request.input_data_sources, solution.input_data_sources)
            deployment_fit = self._score_deployment(request.deployment_preference, solution.deployment_type)
            sensitivity_fit = self._score_sensitivity(
                request.sensitivity_requirement,
                solution.regulation_or_data_sensitivity,
            )
            department_fit = self._score_department(
                request.department_or_domain,
                solution.usage_domain_or_department,
            )
            final_score = round(
                (semantic_similarity * 0.55)
                + (output_compatibility * 0.10)
                + (data_source_overlap * 0.10)
                + (deployment_fit * 0.10)
                + (sensitivity_fit * 0.10)
                + (department_fit * 0.05),
                4,
            )
            decision_hint = self._decision_hint(final_score, solution.id == primary_solution_id)
            explanation = self._explanation(
                solution=solution,
                semantic_similarity=semantic_similarity,
                output_compatibility=output_compatibility,
                data_source_overlap=data_source_overlap,
                deployment_fit=deployment_fit,
                sensitivity_fit=sensitivity_fit,
                department_fit=department_fit,
                decision_hint=decision_hint,
            )
            ranked.append(
                RecommendationCandidate(
                    recommendation_run_id=0,
                    solution_id=solution.id,
                    rank=0,
                    semantic_similarity=semantic_similarity,
                    output_compatibility=output_compatibility,
                    data_source_overlap=data_source_overlap,
                    deployment_fit=deployment_fit,
                    sensitivity_fit=sensitivity_fit,
                    department_fit=department_fit,
                    final_score=final_score,
                    decision_hint=decision_hint,
                    explanation=explanation,
                    score_breakdown={
                        "semantic_similarity": semantic_similarity,
                        "output_compatibility": output_compatibility,
                        "data_source_overlap": data_source_overlap,
                        "deployment_fit": deployment_fit,
                        "sensitivity_fit": sensitivity_fit,
                        "department_fit": department_fit,
                    },
                    complementary_to_solution_id=primary_solution_id if primary_solution_id and solution.id != primary_solution_id else None,
                )
            )
        ranked.sort(key=lambda item: item.final_score, reverse=True)
        for rank, candidate in enumerate(ranked, start=1):
            candidate.rank = rank
        return ranked

    def _normalize_semantic(self, score: float) -> float:
        if score < 0:
            return round((score + 1.0) / 2.0, 4)
        return round(min(score, 1.0), 4)

    def _score_output(self, request_output: str, solution_output: str) -> float:
        left = canonicalize_label(request_output)
        right = canonicalize_label(solution_output)
        if left == right:
            return 1.0
        if left in right or right in left:
            return 0.8
        left_family = OUTPUT_FAMILY_MAP.get(left)
        right_family = OUTPUT_FAMILY_MAP.get(right)
        if left_family and left_family == right_family:
            return 0.65
        return 0.0

    def _score_data_sources(self, request_sources: list[str], solution_sources: list[str]) -> float:
        left = {canonicalize_label(item) for item in request_sources if item}
        right = {canonicalize_label(item) for item in solution_sources if item}
        if not left or not right:
            return 0.0
        direct_matches = len(left & right)
        partial_matches = 0
        for left_item in left - right:
            partial_matches += int(any(self._token_overlap(left_item, right_item) >= 0.5 for right_item in right))
        return round(min(1.0, (direct_matches + (partial_matches * 0.5)) / len(left)), 4)

    def _score_deployment(self, request_deployment: str, solution_deployment: str) -> float:
        left = canonicalize_label(request_deployment)
        right = canonicalize_label(solution_deployment)
        if left == right:
            return 1.0
        if right in {"hybrid", "hibrit"}:
            return 0.75
        if left in {"hybrid", "hibrit"} and right in {"cloud", "on-prem", "bulut", "sirket ici"}:
            return 0.6
        return 0.0

    def _score_sensitivity(self, request_sensitivity: str, solution_sensitivity: str) -> float:
        order = {
            "internal confidential": 1,
            "customer sensitive": 2,
            "customer pii": 3,
            "restricted internal documents": 3,
            "restricted internal code": 4,
            "highly sensitive financial": 5,
            "kurum ici gizli": 1,
            "musteri hassas verisi": 2,
            "musteri kisisel verisi": 3,
            "erisim kisitli kurum ici dokumanlar": 3,
            "erisim kisitli kurum ici kod": 4,
            "yuksek hassasiyetli finansal veri": 5,
        }
        request_rank = order.get(canonicalize_label(request_sensitivity), 1)
        solution_rank = order.get(canonicalize_label(solution_sensitivity), 1)
        if solution_rank >= request_rank:
            return 1.0
        if solution_rank + 1 == request_rank:
            return 0.5
        return 0.0

    def _score_department(self, request_department: str, solution_department: str) -> float:
        left = canonicalize_label(request_department)
        right = canonicalize_label(solution_department)
        if left == right:
            return 1.0
        if right in RELATED_DEPARTMENTS.get(left, set()) or left in RELATED_DEPARTMENTS.get(right, set()):
            return 0.5
        return 0.0

    def _decision_hint(self, score: float, is_complementary: bool) -> str:
        if score >= 0.82 and not is_complementary:
            return "reuse_existing_solution"
        if score >= 0.7:
            return "extend_existing_solution"
        if score >= 0.56:
            return "collaborate_with_adjacent_solution"
        return "new_solution_candidate"

    def _explanation(
        self,
        solution: Solution,
        semantic_similarity: float,
        output_compatibility: float,
        data_source_overlap: float,
        deployment_fit: float,
        sensitivity_fit: float,
        department_fit: float,
        decision_hint: str,
    ) -> str:
        strengths = [
            ("anlamsal benzerlik", semantic_similarity),
            ("cikti uyumu", output_compatibility),
            ("veri kaynagi ortusmesi", data_source_overlap),
            ("kurulum uyumu", deployment_fit),
            ("hassasiyet uyumu", sensitivity_fit),
            ("departman uyumu", department_fit),
        ]
        top_strengths = ", ".join(label for label, _ in sorted(strengths, key=lambda item: item[1], reverse=True)[:3])
        return (
            f"{solution.solution_name}, {top_strengths} alanlarinda guclu performans gosterdigi icin oneriliyor. "
            f"Guncel onerilen aksiyon: {decision_hint.replace('_', ' ')}."
        )

    def _token_overlap(self, left: str, right: str) -> float:
        left_tokens = set(left.split())
        right_tokens = set(right.split())
        if not left_tokens or not right_tokens:
            return 0.0
        return len(left_tokens & right_tokens) / len(left_tokens | right_tokens)
