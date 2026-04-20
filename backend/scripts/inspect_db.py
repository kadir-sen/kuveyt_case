from __future__ import annotations

import sqlite3
from pathlib import Path


DB_PATH = Path(__file__).resolve().parents[2] / "app.db"


def main() -> None:
    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    tables = [
        "solutions",
        "requests",
        "recommendation_runs",
        "recommendation_candidates",
        "feedback_events",
        "gap_analysis_results",
        "request_solution_links",
        "departments",
        "teams",
        "solution_tags",
        "solution_tag_links",
        "solution_profile_versions",
    ]

    print(f"Database: {DB_PATH}")
    print("\nRow counts")
    for table in tables:
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table,))
        if cursor.fetchone() is None:
            print(f"- {table}: MISSING")
            continue
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        print(f"- {table}: {cursor.fetchone()[0]}")

    print("\nSample solution cards")
    for row in cursor.execute(
        """
        SELECT
            solution_name,
            solution_type,
            usage_domain_or_department,
            output_family,
            infrastructure_requirement_class,
            served_request_count,
            feedback_event_count,
            profile_version
        FROM solutions
        ORDER BY id
        LIMIT 8
        """
    ):
        print("-", row)

    print("\nTop derived tags")
    for row in cursor.execute(
        """
        SELECT st.tag_name, COUNT(*) AS tag_count
        FROM solution_tag_links sl
        JOIN solution_tags st ON st.id = sl.tag_id
        GROUP BY st.tag_name
        ORDER BY tag_count DESC, st.tag_name ASC
        LIMIT 12
        """
    ):
        print("-", row)

    connection.close()


if __name__ == "__main__":
    main()
