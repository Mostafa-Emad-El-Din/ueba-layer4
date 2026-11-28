"""Unit tests for pure Elasticsearch query builders (no network required)."""

from __future__ import annotations

from datetime import UTC, datetime

from ueba.ecs_fields import EVENT_CATEGORY, HOST_NAME, SOURCE_IP, TIMESTAMP, USER_NAME
from ueba.es.queries import (
    build_events_query,
    category_filter,
    entity_filter,
    time_range_query,
)
from ueba.schemas.common import EntityRef, EntityType, TimeWindow


def _window() -> TimeWindow:
    return TimeWindow(
        start=datetime(2026, 11, 20, 0, 0, tzinfo=UTC),
        end=datetime(2026, 11, 20, 1, 0, tzinfo=UTC),
    )


def test_time_range_query() -> None:
    """time_range_query builds a @timestamp range filter."""
    w = _window()
    q = time_range_query(w)
    assert q == {
        "range": {
            TIMESTAMP: {
                "gte": "2026-11-20T00:00:00+00:00",
                "lt": "2026-11-20T01:00:00+00:00",
            }
        }
    }


def test_category_filter() -> None:
    """category_filter builds a term filter on event.category."""
    assert category_filter("authentication") == {"term": {EVENT_CATEGORY: "authentication"}}


def test_entity_filter_mappings() -> None:
    """entity_filter maps user, host, and ip to their ECS fields."""
    assert entity_filter(EntityType.USER, "jdoe") == {"term": {USER_NAME: "jdoe"}}
    assert entity_filter("host", "wkstn-01") == {"term": {HOST_NAME: "wkstn-01"}}
    assert entity_filter(EntityType.IP, "10.10.1.11") == {"term": {SOURCE_IP: "10.10.1.11"}}


def test_build_events_query_combines_filters() -> None:
    """build_events_query combines time range, category, entity, and custom filters."""
    w = _window()
    q = build_events_query(
        w,
        filters={
            "category": "process",
            "entity": EntityRef(type=EntityType.USER, id="asmith"),
            "event.outcome": "success",
        },
    )
    filters = q["bool"]["filter"]
    assert len(filters) == 4
    assert time_range_query(w) in filters
    assert category_filter("process") in filters
    assert entity_filter(EntityType.USER, "asmith") in filters
    assert {"term": {"event.outcome": "success"}} in filters
