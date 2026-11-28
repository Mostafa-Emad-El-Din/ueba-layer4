"""Common schema primitives shared across Layer 4 models."""

from __future__ import annotations

from enum import StrEnum

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, model_validator


class EntityType(StrEnum):
    """Supported UEBA entity types."""

    USER = "user"
    HOST = "host"
    IP = "ip"


class Severity(StrEnum):
    """Detection severity levels (thresholds co-designed with Layer 5B)."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class EntityRef(BaseModel):
    """Identifies the scored entity."""

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {"type": "user", "id": "jdoe"},
            ]
        },
    )

    type: EntityType
    id: str = Field(min_length=1)


class TimeWindow(BaseModel):
    """Half-open or closed UTC-aware analysis time window with ``end > start``."""

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "start": "2026-11-20T01:00:00Z",
                    "end": "2026-11-20T02:00:00Z",
                }
            ]
        },
    )

    start: AwareDatetime
    end: AwareDatetime

    @model_validator(mode="after")
    def _validate_end_after_start(self) -> TimeWindow:
        if self.end <= self.start:
            raise ValueError("TimeWindow.end must be strictly after TimeWindow.start")
        return self
