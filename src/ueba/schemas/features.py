"""Pydantic v2 models for the ECS-aligned UEBA feature specification."""

from __future__ import annotations

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from ueba.schemas.common import EntityType


class FeatureDomain(StrEnum):
    """Supported telemetry domains for UEBA features."""

    AUTHENTICATION = "authentication"
    PROCESS = "process"
    NETWORK = "network"


class FeatureSpec(BaseModel):
    """Machine-readable specification for a single UEBA behavioral feature."""

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "name": "auth_failed_login_count",
                    "domain": "authentication",
                    "entity_type": "user",
                    "description": (
                        "Count of failed authentication events for the user in the window."
                    ),
                    "ecs_fields": ["event.category", "event.outcome", "user.name", "@timestamp"],
                    "event_filter": {
                        "event.category": "authentication",
                        "event.outcome": "failure",
                    },
                    "aggregation": "count",
                    "window": "1h",
                    "dtype": "int",
                    "baseline_method": "mean_std",
                    "notes": "High values may indicate brute-force or password spraying.",
                }
            ]
        },
    )

    name: str = Field(min_length=1)
    domain: FeatureDomain
    entity_type: EntityType
    description: str = Field(min_length=1)
    ecs_fields: list[str] = Field(min_length=1)
    event_filter: dict[str, Any]
    aggregation: str = Field(min_length=1)
    window: str = Field(min_length=1)
    dtype: str = Field(pattern="^(int|float)$")
    baseline_method: str = Field(min_length=1)
    notes: str = ""
