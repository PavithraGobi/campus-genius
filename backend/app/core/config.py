"""
Application configuration.

Loads settings from environment variables (and a local .env file, if present).
Keep this file the single source of truth for config — other modules should
import `settings` from here rather than reading os.environ directly.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # App
    app_name: str = "Campus Genius API"
    app_env: str = "development"

    # CORS - comma-separated origins in .env, parsed into a list below
    cors_origins: str = "http://localhost:5173,http://localhost:3000"

    # Supabase (server-side secret key only)
    supabase_url: str = ""
    supabase_service_role_key: str = ""

    # Gemini
    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.5-flash-lite"
    gemini_timeout_seconds: int = 60
    gemini_max_retries: int = 2
    embedding_model: str = "gemini-embedding-2"
    embedding_dimensions: int = 1024

    # PDF ingestion
    max_upload_size_mb: int = 10
    max_chunks_per_document: int = 300

    # Chunking
    chunk_size_words: int = 200
    chunk_overlap_words: int = 30

    # Retrieval
    retrieval_default_top_k: int = 5

    # Answer generation
    # Below this similarity score, context is treated as insufficient and
    # the LLM is not called at all — a deterministic guard against
    # hallucinating from weak/irrelevant matches. Heuristic default; revisit
    # during Phase 9 evaluation once real query/document pairs exist.
    min_similarity_threshold: float = 0.35

    # Viva question generation
    viva_default_num_questions: int = 6
    viva_default_chunk_limit: int = 8

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip().rstrip("/") for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    """Cached settings instance — avoids re-parsing the environment on every import."""
    return Settings()


settings = get_settings()
