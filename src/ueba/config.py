"""Environment-driven configuration for Layer 4 UEBA."""

from __future__ import annotations

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from ueba.schemas.common import Severity


class Settings(BaseSettings):
    """Runtime settings loaded from environment variables or ``.env``."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Elasticsearch (Layer 3)
    es_url: str = Field(default="http://localhost:9200", alias="ES_URL")
    es_api_key: str | None = Field(default=None, alias="ES_API_KEY")
    es_username: str | None = Field(default=None, alias="ES_USERNAME")
    es_password: str | None = Field(default=None, alias="ES_PASSWORD")
    es_ca_certs: str | None = Field(default=None, alias="ES_CA_CERTS")
    es_verify_certs: bool = Field(default=False, alias="ES_VERIFY_CERTS")
    es_event_index_pattern: str = Field(default="logs-*", alias="ES_EVENT_INDEX_PATTERN")
    es_request_timeout: int = Field(default=30, ge=1, alias="ES_REQUEST_TIMEOUT")

    # Severity thresholds (not final — to be co-designed with Layer 5B)
    severity_medium_min: float = 40.0
    severity_high_min: float = 70.0
    severity_critical_min: float = 90.0


def severity_from_score(score: float, settings: Settings | None = None) -> Severity:
    """Map a 0–100 risk score to a Severity level using configured thresholds."""
    if not 0.0 <= score <= 100.0:
        raise ValueError(f"Risk score must be between 0 and 100, got {score}")

    cfg = settings or Settings()
    if score >= cfg.severity_critical_min:
        return Severity.CRITICAL
    if score >= cfg.severity_high_min:
        return Severity.HIGH
    if score >= cfg.severity_medium_min:
        return Severity.MEDIUM
    return Severity.LOW
