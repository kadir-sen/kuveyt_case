from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    database_url: str = "sqlite:///./app.db"
    qdrant_url: str = "http://localhost:6333"
    qdrant_collection_name: str = "ai_solution_profiles"
    embedding_model_name: str = "sentence-transformers/all-MiniLM-L6-v2"
    llm_provider: str = "none"
    llm_base_url: str = ""
    llm_api_key: str = ""
    llm_model_name: str = ""
    cors_allowed_origins: str = "http://localhost:3000,http://localhost:5173,http://localhost:4173"
    frontend_api_base_url: str = "http://localhost:8000/api"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def llm_enabled(self) -> bool:
        return bool(self.llm_provider and self.llm_provider != "none" and self.llm_api_key)

    @property
    def cors_allowed_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_allowed_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
