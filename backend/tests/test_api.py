from fastapi.testclient import TestClient

from app.main import app


def test_seeded_solutions_and_dashboard_summary_load() -> None:
    with TestClient(app) as client:
        solutions = client.get("/api/solutions")
        assert solutions.status_code == 200
        assert len(solutions.json()) >= 20

        summary = client.get("/api/dashboard/summary")
        assert summary.status_code == 200
        body = summary.json()
        assert body["total_solutions"] >= 20
        assert body["vector_index_status"] in {"qdrant", "in-memory-fallback"}


def test_request_creation_and_primary_recommendation_run() -> None:
    payload = {
        "request_title": "Branch policy assistant with citations",
        "request_description": "Retail teams need a secure assistant that answers branch policy questions with grounded citations.",
        "department_or_domain": "Retail Banking",
        "expected_output": "Grounded answer with citations",
        "input_data_sources": ["policy documents", "product manuals", "fee tables"],
        "deployment_preference": "Hybrid",
        "sensitivity_requirement": "Internal confidential",
        "business_objective": "Reduce handling time and improve first-contact resolution",
        "known_similar_solution": "",
    }
    with TestClient(app) as client:
        request = client.post("/api/requests", json=payload)
        assert request.status_code == 201
        request_id = request.json()["id"]

        run = client.post("/api/recommendations/run", json={"request_id": request_id, "run_type": "primary", "top_k": 5})
        assert run.status_code == 201
        run_body = run.json()
        assert run_body["run"]["candidates"]
        assert run_body["run"]["candidates"][0]["final_score"] <= 1.0


def test_accept_flow_creates_request_solution_link() -> None:
    payload = {
        "request_title": "On-prem LLM hosting capability",
        "request_description": "The AI platform team needs a reusable on-prem deployment kit for LLM workloads, gateways, and observability.",
        "department_or_domain": "AI Platform",
        "expected_output": "Managed internal LLM hosting capability",
        "input_data_sources": ["container images", "evaluation suites"],
        "deployment_preference": "On-prem",
        "sensitivity_requirement": "Restricted internal code",
        "business_objective": "Reduce time to deploy pilot models",
        "known_similar_solution": "",
    }
    with TestClient(app) as client:
        request = client.post("/api/requests", json=payload)
        request_id = request.json()["id"]
        run = client.post("/api/recommendations/run", json={"request_id": request_id, "run_type": "primary", "top_k": 5})
        candidate = run.json()["run"]["candidates"][0]

        accepted = client.post(
            "/api/feedback/accept",
            json={
                "request_id": request_id,
                "recommendation_run_id": run.json()["run"]["id"],
                "recommendation_candidate_id": candidate["id"],
                "feedback_notes": "Direct reuse is appropriate.",
            },
        )
        assert accepted.status_code == 200

        detail = client.get(f"/api/requests/{request_id}")
        assert detail.status_code == 200
        detail_body = detail.json()
        assert detail_body["request"]["accepted_solution_id"] == candidate["solution_id"]
        assert detail_body["request_solution_links"]


def test_reject_flow_requires_missing_capability_and_produces_second_pass_run() -> None:
    payload = {
        "request_title": "Mortgage OCR with orchestration",
        "request_description": "Mortgage operations need OCR extraction and a missing-document workflow coordinator before underwriting.",
        "department_or_domain": "Lending",
        "expected_output": "Extracted fields and missing-item checklist",
        "input_data_sources": ["scanned PDFs", "application forms", "document checklist"],
        "deployment_preference": "On-prem",
        "sensitivity_requirement": "Customer PII",
        "business_objective": "Increase straight-through processing",
        "known_similar_solution": "",
    }
    with TestClient(app) as client:
        request = client.post("/api/requests", json=payload)
        request_id = request.json()["id"]
        run = client.post("/api/recommendations/run", json={"request_id": request_id, "run_type": "primary", "top_k": 5})
        run_body = run.json()
        candidate = run_body["run"]["candidates"][0]

        rejected = client.post(
            "/api/feedback/reject",
            json={
                "request_id": request_id,
                "recommendation_run_id": run_body["run"]["id"],
                "recommendation_candidate_id": candidate["id"],
                "missing_capability_text": "Need missing-document coordination and workflow orchestration in addition to OCR.",
                "feedback_notes": "Second-pass search should look for complementary workflow capability.",
            },
        )
        assert rejected.status_code == 200
        rejected_body = rejected.json()
        assert rejected_body["run"]["run_type"] == "secondary"
        assert rejected_body["run"]["candidates"]

        gap = client.get(f"/api/gap-analysis/{request_id}")
        assert gap.status_code == 200
        assert gap.json()["recommended_action"] in {
            "reuse_existing_solution",
            "extend_existing_solution",
            "collaborate_across_solutions",
            "create_new_solution",
        }
