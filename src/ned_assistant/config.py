"""Validated application configuration backed by environment variables and .env."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parents[2]
PLACEHOLDER_KEYS = {"", "your_gemini_api_key_here", "changeme", "replace_me"}


class Settings(BaseSettings):
    """Centralized validated configuration for the NED AI Admission Assistant."""

    model_config = SettingsConfigDict(
        env_file=str(REPO_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # API & Models
    gemini_api_key: SecretStr | None = Field(default=None, alias="GEMINI_API_KEY")
    chat_model: str = Field(default="gemini-3.5-flash-lite", alias="CHAT_MODEL")
    chat_fallback_models: str = Field(
        default="gemini-3.8-flash,gemini-3.7-flash,gemini-3.5-flash",
        alias="CHAT_FALLBACK_MODELS",
    )
    embed_model: str = Field(default="gemini-embedding-001", alias="EMBED_MODEL")
    ocr_model: str = Field(default="gemini-3.5-flash-lite", alias="OCR_MODEL")

    # Prospectus metadata
    prospectus_year: str = Field(default="2025", alias="PROSPECTUS_YEAR")
    page_offset: int = Field(default=7, ge=0, le=50, alias="PAGE_OFFSET")

    # Paths
    data_dir: Path = Field(default=REPO_ROOT / "data")
    pdf_path: Path = Field(default=REPO_ROOT / "data" / "UGProspectus2025.pdf")
    ocr_txt_path: Path = Field(default=REPO_ROOT / "data" / "UGProspectus2025_ocr.txt")
    cache_dir: Path = Field(default=REPO_ROOT / ".cache")
    vector_db_path: Path = Field(default=REPO_ROOT / "chroma_db" / "vector_store.db")
    bm25_index_path: Path = Field(default=REPO_ROOT / "chroma_db" / "bm25_index.json")
    system_prompt_path: Path = Field(default=REPO_ROOT / "systemprompt.txt")

    # Retrieval tuning
    top_k: int = Field(default=5, ge=1, le=20, alias="TOP_K")
    hybrid_dense_weight: float = Field(default=0.7, ge=0.0, le=1.0, alias="HYBRID_DENSE_WEIGHT")
    hybrid_bm25_weight: float = Field(default=0.3, ge=0.0, le=1.0, alias="HYBRID_BM25_WEIGHT")
    min_retrieval_score: float = Field(default=0.15, ge=0.0, le=1.0, alias="MIN_RETRIEVAL_SCORE")

    # Security & reliability
    max_query_length: int = Field(default=800, ge=50, le=4000, alias="MAX_QUERY_LENGTH")
    rate_limit_max_requests: int = Field(default=20, ge=1, le=1000, alias="RATE_LIMIT_MAX_REQUESTS")
    rate_limit_window_seconds: int = Field(
        default=60, ge=1, le=3600, alias="RATE_LIMIT_WINDOW_SECONDS"
    )
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field(
        default="INFO", alias="LOG_LEVEL"
    )

    @field_validator("chat_model", "embed_model", "ocr_model")
    @classmethod
    def _strip_non_empty(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Model name must not be empty.")
        return cleaned

    @property
    def has_api_key(self) -> bool:
        if self.gemini_api_key is None:
            return False
        raw = self.gemini_api_key.get_secret_value().strip()
        return raw.lower() not in PLACEHOLDER_KEYS

    def get_api_key_or_none(self) -> str | None:
        if not self.has_api_key or self.gemini_api_key is None:
            return None
        return self.gemini_api_key.get_secret_value().strip()

    @property
    def ordered_chat_models(self) -> list[str]:
        candidates = [self.chat_model] + [
            m.strip() for m in self.chat_fallback_models.split(",") if m.strip()
        ]
        seen: set[str] = set()
        ordered: list[str] = []
        for model in candidates:
            if model not in seen:
                seen.add(model)
                ordered.append(model)
        return ordered

    @property
    def pages_cache_dir(self) -> Path:
        return self.cache_dir / "pages"

    @property
    def embeddings_cache_path(self) -> Path:
        return self.cache_dir / "embeddings_cache.json"

    @property
    def manifest_path(self) -> Path:
        return self.bm25_index_path.parent / "index_manifest.json"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached validated Settings instance."""
    return Settings()


def reset_settings_cache() -> None:
    """Clear settings cache (useful in tests)."""
    get_settings.cache_clear()
