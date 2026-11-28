"""Pydantic v2 Detection JSON schemas for Layer 4 -> Layer 5 communication."""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID, uuid4

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, field_validator

from ueba.schemas.common import EntityRef, Severity, TimeWindow


class Signal(BaseModel):
    """Single behavioral signal contributing to an entity's risk score."""

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "name": "after_hours_login_count",
                    "contribution": 0.45,
                    "observed_value": 12.0,
                    "baseline_value": 0.2,
                    "description": "12 logins outside 07:00-19:00 UTC vs baseline 0.2",
                }
            ]
        },
    )

    name: str = Field(min_length=1)
    contribution: float = Field(ge=0.0, le=1.0)
    observed_value: float
    baseline_value: float
    description: str = Field(min_length=1)


class ModelScores(BaseModel):
    """Per-model 0–100 sub-scores (graph is reserved until Jan 2027)."""

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "statistical": 78.5,
                    "isolation_forest": 84.0,
                    "graph": None,
                }
            ]
        },
    )

    statistical: float | None = Field(default=None, ge=0.0, le=100.0)
    isolation_forest: float | None = Field(default=None, ge=0.0, le=100.0)
    graph: float | None = Field(default=None, ge=0.0, le=100.0)


class EvidenceRef(BaseModel):
    """Pointer to a supporting ECS event document in Elasticsearch."""

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "index": "logs-sample-2026.11.20",
                    "doc_id": "abc123",
                    "timestamp": "2026-11-20T01:42:10Z",
                }
            ]
        },
    )

    index: str = Field(min_length=1)
    doc_id: str = Field(min_length=1)
    timestamp: AwareDatetime


class Detection(BaseModel):
    """Validated Detection JSON emitted by Layer 4 to Layer 5."""

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "schema_version": "1.0",
                    "detection_id": "2c8d3f2e-5f4a-4b1e-9a2d-112233445566",
                    "created_at": "2026-11-20T02:00:05Z",
                    "source": "layer4-ueba",
                    "entity": {"type": "user", "id": "jdoe"},
                    "window": {
                        "start": "2026-11-20T01:00:00Z",
                        "end": "2026-11-20T02:00:00Z",
                    },
                    "risk_score": 82.5,
                    "severity": "high",
                    "confidence": 0.88,
                    "top_signals": [
                        {
                            "name": "after_hours_login_count",
                            "contribution": 0.55,
                            "observed_value": 12.0,
                            "baseline_value": 0.2,
                            "description": "12 logins outside business hours",
                        }
                    ],
                    "model_scores": {
                        "statistical": 78.5,
                        "isolation_forest": 84.0,
                        "graph": None,
                    },
                    "evidence": [
                        {
                            "index": "logs-sample-2026.11.20",
                            "doc_id": "abc123",
                            "timestamp": "2026-11-20T01:42:10Z",
                        }
                    ],
                    "tags": ["T1078"],
                }
            ]
        },
    )

    schema_version: str = Field(default="1.0")
    detection_id: UUID = Field(default_factory=uuid4)
    created_at: AwareDatetime = Field(default_factory=lambda: datetime.now(UTC))
    source: str = Field(default="layer4-ueba")
    entity: EntityRef
    window: TimeWindow
    risk_score: float = Field(ge=0.0, le=100.0)
    severity: Severity
    confidence: float = Field(ge=0.0, le=1.0)
    top_signals: list[Signal] = Field(default_factory=list, max_length=10)
    model_scores: ModelScores
    evidence: list[EvidenceRef] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)

    @field_validator("top_signals")
    @classmethod
    def _sort_top_signals_desc(cls, value: list[Signal]) -> list[Signal]:
        return sorted(value, key=lambda s: s.contribution, reverse=True)


class DetectionBatch(BaseModel):
    """Batch container for emitting multiple Detection records."""

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "schema_version": "1.0",
                    "generated_at": "2026-11-20T02:00:05Z",
                    "detections": [],
                }
            ]
        },
    )

    schema_version: str = Field(default="1.0")
    generated_at: AwareDatetime = Field(default_factory=lambda: datetime.now(UTC))
    detections: list[Detection] = Field(default_factory=list)
