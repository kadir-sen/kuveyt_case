from __future__ import annotations

from collections.abc import Iterable

from app.db.models import IntakeRequest, Solution
from app.utils.text import normalize_text
from app.utils.taxonomy import infer_data_source_categories, infer_infrastructure_requirement_class, infer_output_family


OUTPUT_FAMILY_LABELS_TR = {
    "answer": "yanit",
    "summary": "ozet",
    "extraction": "cikartim",
    "score": "skor",
    "classification": "siniflandirma",
    "workflow": "is akisi",
    "analytics": "analitik",
    "action-plan": "aksiyon plani",
    "code": "kod",
    "other": "diger",
}

DATA_SOURCE_CATEGORY_LABELS_TR = {
    "documents": "dokumanlar",
    "tickets_and_text": "talep ve metinler",
    "transactions": "islemler",
    "customer_and_crm": "musteri ve CRM",
    "operational_events": "operasyonel olaylar",
    "code_and_repo": "kod ve repo",
    "market_and_research": "piyasa ve arastirma",
    "other": "diger",
}

INFRASTRUCTURE_CLASS_LABELS_TR = {
    "gpu-enabled": "GPU destekli",
    "low-latency": "dusuk gecikmeli",
    "batch-analytics": "toplu analitik",
    "cpu-standard": "standart CPU",
}


def render_list(items: Iterable[str]) -> str:
    cleaned = [item.strip() for item in items if item and item.strip()]
    return ", ".join(cleaned)


def _localize_output_family(value: str) -> str:
    return OUTPUT_FAMILY_LABELS_TR.get(value, value)


def _localize_data_source_categories(values: list[str]) -> str:
    return render_list(DATA_SOURCE_CATEGORY_LABELS_TR.get(value, value) for value in values)


def _localize_infrastructure_class(value: str) -> str:
    return INFRASTRUCTURE_CLASS_LABELS_TR.get(value, value)


def build_solution_matching_profile(payload: Solution | dict) -> str:
    if isinstance(payload, dict):
        solution_name = payload["solution_name"]
        solution_type = payload["solution_type"]
        business_problem_solved = payload["business_problem_solved"]
        usage_domain_or_department = payload["usage_domain_or_department"]
        input_data_sources = payload["input_data_sources"]
        output_type = payload["output_type"]
        output_family = payload.get("output_family") or infer_output_family(output_type)
        deployment_type = payload["deployment_type"]
        regulation_or_data_sensitivity = payload["regulation_or_data_sensitivity"]
        success_metrics = payload["success_metrics"]
        active_use_cases = payload["active_use_cases"]
        historical_requests_served = payload["historical_requests_served"]
        technical_stack = payload["technical_stack"]
        external_services_used = payload["external_services_used"]
        databases_or_systems_connected = payload["databases_or_systems_connected"]
        created_for_request_summary = payload["created_for_request_summary"]
        owner_team = payload["owner_team"]
        data_source_categories = payload.get("data_source_categories") or infer_data_source_categories(input_data_sources)
        infrastructure_requirement_class = payload.get("infrastructure_requirement_class") or infer_infrastructure_requirement_class(
            payload["infrastructure_requirements"]
        )
    else:
        solution_name = payload.solution_name
        solution_type = payload.solution_type
        business_problem_solved = payload.business_problem_solved
        usage_domain_or_department = payload.usage_domain_or_department
        input_data_sources = payload.input_data_sources
        output_type = payload.output_type
        output_family = payload.output_family or infer_output_family(output_type)
        deployment_type = payload.deployment_type
        regulation_or_data_sensitivity = payload.regulation_or_data_sensitivity
        success_metrics = payload.success_metrics
        active_use_cases = payload.active_use_cases
        historical_requests_served = payload.historical_requests_served
        technical_stack = payload.technical_stack
        external_services_used = payload.external_services_used
        databases_or_systems_connected = payload.databases_or_systems_connected
        created_for_request_summary = payload.created_for_request_summary
        owner_team = payload.owner_team
        data_source_categories = payload.data_source_categories or infer_data_source_categories(input_data_sources)
        infrastructure_requirement_class = (
            payload.infrastructure_requirement_class
            or infer_infrastructure_requirement_class(payload.infrastructure_requirements)
        )

    return " ".join(
        [
            f"{solution_name}, {solution_type} tipinde bir cozumu ifade eder.",
            f"Cozdugu is problemi: {business_problem_solved}.",
            f"Kullanim alani: {usage_domain_or_department}.",
            f"Kullandigi veri kaynaklari: {render_list(input_data_sources) or 'kurum ici yapilandirilmis ve yapilandirilmamis veriler'}.",
            f"Girdi veri kategorileri: {_localize_data_source_categories(data_source_categories) or 'diger'}.",
            f"Urettigi cikti: {output_type}.",
            f"Cikti ailesi: {_localize_output_family(output_family)}.",
            f"Tipik kurulum tercihi: {deployment_type}.",
            f"Uygun oldugu hassasiyet seviyesi: {regulation_or_data_sensitivity}.",
            f"Altyapi sinifi: {_localize_infrastructure_class(infrastructure_requirement_class)}.",
            f"Basari olcumleri: {render_list(success_metrics) or 'is sonuclari ve operasyonel verimlilik'}.",
            f"Aktif kullanim senaryolari: {render_list(active_use_cases) or 'ekibe ozel operasyonel senaryolar'}.",
            f"Hizmet verilen gecmis talepler: {render_list(historical_requests_served) or 'benzer kurum ici talepler'}.",
            f"Ilk olusturulma nedeni: {created_for_request_summary}.",
            f"Sorumlu ekip: {owner_team}.",
            f"Temel teknoloji baglami: {render_list(technical_stack)}; dis servisler: {render_list(external_services_used) or 'yok'}.",
            f"Bagli sistemler: {render_list(databases_or_systems_connected) or 'kurum ici sistemler'}.",
        ]
    )


def build_request_profile(payload: IntakeRequest | dict, missing_capability_text: str = "") -> str:
    if isinstance(payload, dict):
        request_title = payload["request_title"]
        request_description = payload["request_description"]
        department_or_domain = payload["department_or_domain"]
        expected_output = payload["expected_output"]
        expected_output_family = payload.get("expected_output_family") or infer_output_family(expected_output)
        input_data_sources = payload["input_data_sources"]
        input_data_source_categories = payload.get("input_data_source_categories") or infer_data_source_categories(input_data_sources)
        deployment_preference = payload["deployment_preference"]
        sensitivity_requirement = payload["sensitivity_requirement"]
        business_objective = payload.get("business_objective", "")
        known_similar_solution = payload.get("known_similar_solution", "")
    else:
        request_title = payload.request_title
        request_description = payload.request_description
        department_or_domain = payload.department_or_domain
        expected_output = payload.expected_output
        expected_output_family = payload.expected_output_family or infer_output_family(expected_output)
        input_data_sources = payload.input_data_sources
        input_data_source_categories = payload.input_data_source_categories or infer_data_source_categories(input_data_sources)
        deployment_preference = payload.deployment_preference
        sensitivity_requirement = payload.sensitivity_requirement
        business_objective = payload.business_objective
        known_similar_solution = payload.known_similar_solution

    parts = [
        f"Talep basligi: {request_title}.",
        f"Talep aciklamasi: {request_description}.",
        f"Departman veya alan: {department_or_domain}.",
        f"Beklenen cikti: {expected_output}.",
        f"Beklenen cikti ailesi: {_localize_output_family(expected_output_family)}.",
        f"Girdi veri kaynaklari: {render_list(input_data_sources) or 'belirtilmedi'}.",
        f"Girdi veri kategorileri: {_localize_data_source_categories(input_data_source_categories)}.",
        f"Kurulum tercihi: {deployment_preference}.",
        f"Hassasiyet gereksinimi: {sensitivity_requirement}.",
    ]
    if business_objective:
        parts.append(f"Is hedefi: {business_objective}.")
    if known_similar_solution:
        parts.append(f"Bilinen benzer cozum: {known_similar_solution}.")
    if missing_capability_text:
        parts.append(f"Aranacak eksik yetkinlik: {missing_capability_text}.")
    return " ".join(parts)


def canonicalize_label(value: str) -> str:
    return normalize_text(value)
