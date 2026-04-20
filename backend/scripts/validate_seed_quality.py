from __future__ import annotations

import sqlite3
from pathlib import Path


DB_PATH = Path(__file__).resolve().parents[2] / "app.db"


def main() -> None:
    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    checks = {
        "missing_matching_profile": "SELECT COUNT(*) FROM solutions WHERE matching_profile_text IS NULL OR TRIM(matching_profile_text) = ''",
        "missing_output_family": "SELECT COUNT(*) FROM solutions WHERE output_family IS NULL OR TRIM(output_family) = ''",
        "missing_data_source_categories": "SELECT COUNT(*) FROM solutions WHERE data_source_categories IS NULL OR data_source_categories = '[]'",
        "missing_infra_class": "SELECT COUNT(*) FROM solutions WHERE infrastructure_requirement_class IS NULL OR TRIM(infrastructure_requirement_class) = ''",
        "missing_department_reference": "SELECT COUNT(*) FROM solutions WHERE department_id IS NULL",
        "missing_owner_team_reference": "SELECT COUNT(*) FROM solutions WHERE owner_team_id IS NULL",
        "missing_request_profile_text": "SELECT COUNT(*) FROM requests WHERE request_profile_text IS NULL OR TRIM(request_profile_text) = ''",
    }

    print(f"Database: {DB_PATH}")
    print("\nValidation summary")
    failures = 0
    for label, sql in checks.items():
        cursor.execute(sql)
        value = cursor.fetchone()[0]
        print(f"- {label}: {value}")
        failures += value

    print("\nResult")
    if failures == 0:
        print("- Seed and profile quality checks passed.")
    else:
        print(f"- Found {failures} incomplete records across the configured checks.")

    connection.close()


if __name__ == "__main__":
    main()
