from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import get_settings
from app.db.base import Base
from app.db.migrations import run_sqlite_migrations
from app.db.session import SessionLocal, engine
from app.services.data_quality_service import DataQualityService
from app.services.localization_service import LocalizationService
from app.services.platform_service import PlatformService
from app.services.seed_service import SeedService

settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    run_sqlite_migrations(engine)
    db = SessionLocal()
    try:
        SeedService(db).seed_if_empty()
        LocalizationService(db).localize_demo_content()
        DataQualityService(db).enrich_database()
        PlatformService(db, settings).initialize_vector_index()
    finally:
        db.close()
    yield


app = FastAPI(
    title="YZ Cozum Talep ve Yeniden Kullanim Platformu",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_allowed_origins_list,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api")
