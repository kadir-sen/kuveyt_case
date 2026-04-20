from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.engine import Engine


def run_sqlite_migrations(engine: Engine) -> None:
    with engine.begin() as connection:
        existing_columns = {
            table: {row[1] for row in connection.exec_driver_sql(f"PRAGMA table_info({table})").fetchall()}
            for table in [
                "solutions",
                "requests",
                "recommendation_runs",
                "feedback_events",
                "request_solution_links",
            ]
        }

        solution_columns = {
            "department_id": "INTEGER",
            "owner_team_id": "INTEGER",
            "data_source_categories": "JSON NOT NULL DEFAULT '[]'",
            "output_family": "VARCHAR(80) NOT NULL DEFAULT ''",
            "infrastructure_requirement_class": "VARCHAR(80) NOT NULL DEFAULT ''",
            "served_request_count": "INTEGER NOT NULL DEFAULT 0",
            "feedback_event_count": "INTEGER NOT NULL DEFAULT 0",
            "reindex_needed": "BOOLEAN NOT NULL DEFAULT 1",
            "profile_version": "INTEGER NOT NULL DEFAULT 1",
        }
        for column, ddl in solution_columns.items():
            if column not in existing_columns["solutions"]:
                connection.exec_driver_sql(f"ALTER TABLE solutions ADD COLUMN {column} {ddl}")

        request_columns = {
            "department_id": "INTEGER",
            "expected_output_family": "VARCHAR(80) NOT NULL DEFAULT ''",
            "input_data_source_categories": "JSON NOT NULL DEFAULT '[]'",
        }
        for column, ddl in request_columns.items():
            if column not in existing_columns["requests"]:
                connection.exec_driver_sql(f"ALTER TABLE requests ADD COLUMN {column} {ddl}")

        run_columns = {
            "retrieved_candidate_count": "INTEGER NOT NULL DEFAULT 0",
            "weights_version": "VARCHAR(30) NOT NULL DEFAULT 'v1'",
        }
        for column, ddl in run_columns.items():
            if column not in existing_columns["recommendation_runs"]:
                connection.exec_driver_sql(f"ALTER TABLE recommendation_runs ADD COLUMN {column} {ddl}")

        feedback_columns = {
            "rejection_reason": "TEXT NOT NULL DEFAULT ''",
        }
        for column, ddl in feedback_columns.items():
            if column not in existing_columns["feedback_events"]:
                connection.exec_driver_sql(f"ALTER TABLE feedback_events ADD COLUMN {column} {ddl}")

        link_columns = {
            "recommendation_run_id": "INTEGER",
            "recommendation_candidate_id": "INTEGER",
        }
        for column, ddl in link_columns.items():
            if column not in existing_columns["request_solution_links"]:
                connection.exec_driver_sql(f"ALTER TABLE request_solution_links ADD COLUMN {column} {ddl}")

        indexes = [
            "CREATE INDEX IF NOT EXISTS ix_solutions_solution_name ON solutions (solution_name)",
            "CREATE INDEX IF NOT EXISTS ix_solutions_solution_type ON solutions (solution_type)",
            "CREATE INDEX IF NOT EXISTS ix_solutions_usage_domain ON solutions (usage_domain_or_department)",
            "CREATE INDEX IF NOT EXISTS ix_solutions_deployment_type ON solutions (deployment_type)",
            "CREATE INDEX IF NOT EXISTS ix_solutions_status ON solutions (status)",
            "CREATE INDEX IF NOT EXISTS ix_requests_created_at ON requests (created_at)",
            "CREATE INDEX IF NOT EXISTS ix_requests_department_or_domain ON requests (department_or_domain)",
            "CREATE INDEX IF NOT EXISTS ix_recommendation_runs_request_created ON recommendation_runs (request_id, created_at)",
            "CREATE INDEX IF NOT EXISTS ix_recommendation_candidates_run_rank ON recommendation_candidates (recommendation_run_id, rank)",
            "CREATE INDEX IF NOT EXISTS ix_request_solution_links_request ON request_solution_links (request_id)",
            "CREATE INDEX IF NOT EXISTS ix_request_solution_links_solution ON request_solution_links (solution_id)",
        ]
        for sql in indexes:
            connection.execute(text(sql))
