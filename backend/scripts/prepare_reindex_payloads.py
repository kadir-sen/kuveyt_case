from __future__ import annotations

import json

from sqlalchemy import select

from app.db.session import SessionLocal
from app.db.models import Solution


def main() -> None:
    with SessionLocal() as db:
        solutions = db.scalars(select(Solution).order_by(Solution.id)).all()
        for solution in solutions:
            payload = {
                "solution_id": solution.id,
                "solution_name": solution.solution_name,
                "matching_profile_text": solution.matching_profile_text,
                "payload": {
                    "solution_type": solution.solution_type,
                    "usage_domain_or_department": solution.usage_domain_or_department,
                    "department_id": solution.department_id,
                    "output_type": solution.output_type,
                    "output_family": solution.output_family,
                    "deployment_type": solution.deployment_type,
                    "regulation_or_data_sensitivity": solution.regulation_or_data_sensitivity,
                    "data_source_categories": solution.data_source_categories,
                    "infrastructure_requirement_class": solution.infrastructure_requirement_class,
                    "status": solution.status,
                    "owner_team": solution.owner_team,
                    "profile_version": solution.profile_version,
                },
            }
            print(json.dumps(payload, ensure_ascii=True))


if __name__ == "__main__":
    main()
