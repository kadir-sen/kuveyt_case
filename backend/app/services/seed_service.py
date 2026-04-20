from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import IntakeRequest, RequestSolutionLink, Solution
from app.db.seed_data import SEED_HISTORICAL_REQUESTS, SEED_SOLUTIONS
from app.utils.profile import build_request_profile, build_solution_matching_profile


class SeedService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def seed_if_empty(self) -> None:
        if self.db.scalar(select(Solution.id).limit(1)):
            return

        solutions_by_name: dict[str, Solution] = {}
        for payload in SEED_SOLUTIONS:
            solution_payload = {
                **payload,
                "usage_domain_or_department": payload["usage_domain"],
                "matching_profile_text": "",
            }
            solution_payload.pop("usage_domain")
            solution = Solution(**solution_payload)
            solution.matching_profile_text = build_solution_matching_profile(solution_payload)
            self.db.add(solution)
            self.db.flush()
            solutions_by_name[solution.solution_name] = solution

        for payload in SEED_HISTORICAL_REQUESTS:
            selected_solution_name = payload["selected_solution_name"]
            request_payload = {
                "request_title": payload["request_title"],
                "request_description": payload["request_description"],
                "department_or_domain": payload.get("department_or_domain", payload.get("department", "")),
                "expected_output": payload["expected_output"],
                "input_data_sources": payload.get("input_data_sources", payload.get("data_sources", [])),
                "deployment_preference": payload["deployment_preference"],
                "sensitivity_requirement": payload.get("sensitivity_requirement", payload.get("sensitivity_level", "")),
                "business_objective": payload.get("business_objective", ", ".join(payload.get("objective_kpis", []))),
                "known_similar_solution": payload.get("known_similar_solution", ""),
                "latest_decision_outcome": payload.get("resolution_path"),
                "status": payload.get("status", "accepted"),
            }
            request_payload["request_profile_text"] = build_request_profile(request_payload)
            solution = solutions_by_name.get(selected_solution_name)
            request_payload["accepted_solution_id"] = solution.id if solution else None
            request = IntakeRequest(**request_payload)
            self.db.add(request)
            self.db.flush()
            if solution is not None:
                self.db.add(
                    RequestSolutionLink(
                        request_id=request.id,
                        solution_id=solution.id,
                        relation_type=payload.get("resolution_path", "reuse_existing_solution"),
                        notes=request.request_title,
                    )
                )

        self.db.commit()
