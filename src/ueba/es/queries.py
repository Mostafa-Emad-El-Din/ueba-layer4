"""Pure Elasticsearch query builders aligned with ecs_fields.py."""

from __future__ import annotations

from typing import Any

from ueba.ecs_fields import (
    EVENT_CATEGORY,
    HOST_NAME,
    SOURCE_IP,
    TIMESTAMP,
    USER_NAME,
)
from ueba.schemas.common import EntityRef, EntityType, TimeWindow

_ENTITY_FIELD_MAP: dict[EntityType, str] = {
    EntityType.USER: USER_NAME,
    EntityType.HOST: HOST_NAME,
    EntityType.IP: SOURCE_IP,
}


def time_range_query(window: TimeWindow) -> dict[str, Any]:
    """Build an Elasticsearch range filter on ``@timestamp``."""
    return {
        "range": {
            TIMESTAMP: {
                "gte": window.start.isoformat(),
                "lt": window.end.isoformat(),
            }
        }
    }


def category_filter(category: str) -> dict[str, Any]:
    """Build a term filter on ``event.category``."""
    return {"term": {EVENT_CATEGORY: category}}


def entity_filter(entity_type: EntityType | str, entity_id: str) -> dict[str, Any]:
    """Build a term filter mapping entity_type to its ECS field."""
    etype = EntityType(entity_type)
    field_name = _ENTITY_FIELD_MAP[etype]
    return {"term": {field_name: entity_id}}


def build_events_query(
    window: TimeWindow,
    filters: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Combine time range and optional filters into a bool query."""
    filter_clauses: list[dict[str, Any]] = [time_range_query(window)]

    if filters:
        if "category" in filters and filters["category"] is not None:
            cat = filters["category"]
            if isinstance(cat, (list, tuple, set)):
                filter_clauses.append({"terms": {EVENT_CATEGORY: list(cat)}})
            else:
                filter_clauses.append(category_filter(str(cat)))

        if "entity" in filters and isinstance(filters["entity"], EntityRef):
            ent: EntityRef = filters["entity"]
            filter_clauses.append(entity_filter(ent.type, ent.id))
        elif "entity_type" in filters and "entity_id" in filters:
            filter_clauses.append(
                entity_filter(filters["entity_type"], str(filters["entity_id"]))
            )

        reserved = {"category", "entity", "entity_type", "entity_id"}
        for key, value in filters.items():
            if key in reserved or value is None:
                continue
            if isinstance(value, (list, tuple, set)):
                filter_clauses.append({"terms": {key: list(value)}})
            else:
                filter_clauses.append({"term": {key: value}})

    return {"bool": {"filter": filter_clauses}}
