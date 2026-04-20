from __future__ import annotations

from collections.abc import Iterable

from app.utils.text import normalize_text


OUTPUT_FAMILY_KEYWORDS = {
    "answer": ["answer", "citation", "cited", "grounded", "yanit", "atif", "dayanakli"],
    "summary": ["summary", "brief", "narrative", "commentary", "digest", "ozet", "yorum", "anlati"],
    "extraction": ["extract", "field", "ocr", "structured extracted", "cikart", "alan", "dokuman cikartimi"],
    "score": ["score", "propensity", "risk", "skor", "risk"],
    "classification": ["class", "label", "intent", "routing queue", "sinif", "etiket", "niyet", "yonlendirme kuyrugu"],
    "workflow": ["workflow", "orchestration", "distribution", "task", "is akisi", "orkestrasyon", "gorev"],
    "analytics": ["dashboard", "segment", "forecast", "theme", "indicator", "sql", "gosterge paneli", "segment", "tahmin", "tema"],
    "action-plan": ["next-step", "action", "checklist", "guidance", "aksiyon", "eylem", "kontrol listesi", "sonraki adim"],
    "code": ["code", "repo", "sql draft"],
}

DATA_SOURCE_CATEGORY_KEYWORDS = {
    "documents": ["document", "pdf", "manual", "policy", "form", "template", "claim packet", "dokuman", "form", "kilavuz", "poliçe", "sablon"],
    "tickets_and_text": ["ticket", "note", "comment", "transcript", "narrative", "faq", "talep", "not", "yorum", "transkript", "sss"],
    "transactions": ["transaction", "merchant", "authorization", "payment", "islem", "uye isyeri", "odeme"],
    "customer_and_crm": ["crm", "customer", "product holdings", "campaign", "footfall", "musteri", "urun sahipligi", "kampanya"],
    "operational_events": ["event", "telemetry", "calendar", "workflow", "status", "olay", "telemetri", "takvim", "durum"],
    "code_and_repo": ["git", "repository", "architecture decision record", "sql template", "repo", "mimari karar kaydi", "sql sablonu"],
    "market_and_research": ["market data", "analyst", "rate movement", "piyasa verisi", "analist", "faiz hareketi"],
}


def infer_output_family(output_type: str) -> str:
    normalized = normalize_text(output_type)
    for family, keywords in OUTPUT_FAMILY_KEYWORDS.items():
        if any(keyword in normalized for keyword in keywords):
            return family
    return "other"


def infer_data_source_categories(data_sources: Iterable[str]) -> list[str]:
    normalized_sources = [normalize_text(source) for source in data_sources if source]
    categories: list[str] = []
    for category, keywords in DATA_SOURCE_CATEGORY_KEYWORDS.items():
        if any(any(keyword in source for keyword in keywords) for source in normalized_sources):
            categories.append(category)
    return categories or ["other"]


def infer_infrastructure_requirement_class(requirements: dict) -> str:
    normalized = normalize_text(" ".join(f"{key} {value}" for key, value in requirements.items()))
    if "gpu required" in normalized or "gpu preferred" in normalized:
        return "gpu-enabled"
    if "low-latency" in normalized:
        return "low-latency"
    if "batch" in normalized:
        return "batch-analytics"
    return "cpu-standard"


def infer_solution_tags(solution_type: str, output_family: str, deployment_type: str, department: str) -> list[str]:
    tags = {
        normalize_text(solution_type),
        output_family,
        normalize_text(deployment_type),
        normalize_text(department),
    }
    type_to_extra = {
        "rag": {"knowledge-search"},
        "ocr": {"document-ai"},
        "workflow": {"workflow-automation"},
        "n8n": {"workflow-automation"},
        "scorecard": {"risk-scoring"},
        "classifier": {"classification"},
        "coding assistant": {"developer-enablement"},
        "agent": {"agentic-assistant"},
        "analytics": {"decision-support"},
        "llm": {"llm-application"},
    }
    tags.update(type_to_extra.get(normalize_text(solution_type), set()))
    return sorted(tag for tag in tags if tag and tag != "other")
