from __future__ import annotations

from app.db.base import Base
from app.db.migrations import run_sqlite_migrations
from app.db.session import SessionLocal, engine
from app.services.data_quality_service import DataQualityService
from app.services.seed_service import SeedService


def main() -> None:
    Base.metadata.create_all(bind=engine)
    run_sqlite_migrations(engine)
    with SessionLocal() as db:
        SeedService(db).seed_if_empty()
        DataQualityService(db).enrich_database()
        print("Profiles regenerated and reference data synchronized.")


if __name__ == "__main__":
    main()
