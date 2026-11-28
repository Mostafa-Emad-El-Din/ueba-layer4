"""Unit tests for EsClient using a mocked Elasticsearch transport."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any
from unittest.mock import MagicMock

import pytest
from elastic_transport import ConnectionTimeout
from elasticsearch import ApiError, NotFoundError

from ueba.config import Settings
from ueba.es.client import EsClient
from ueba.es.exceptions import EsConnectionError, EsQueryError, IndexNotFoundError
from ueba.schemas.common import TimeWindow


def _window() -> TimeWindow:
    return TimeWindow(
        start=datetime(2026, 11, 20, 0, 0, tzinfo=UTC),
        end=datetime(2026, 11, 20, 1, 0, tzinfo=UTC),
    )


def test_iter_events_paginates_with_pit_and_search_after() -> None:
    """iter_events opens PIT, pages via search_after, and closes PIT."""
    mock_es = MagicMock()
    mock_es.open_point_in_time.return_value = {"id": "pit-123"}
    mock_es.search.side_effect = [
        {
            "hits": {
                "hits": [
                    {
                        "_id": "1",
                        "_index": "logs-sample-1",
                        "_source": {"@timestamp": "2026-11-20T00:01:00Z"},
                        "sort": [1, 0],
                    },
                    {
                        "_id": "2",
                        "_index": "logs-sample-1",
                        "_source": {"@timestamp": "2026-11-20T00:02:00Z"},
                        "sort": [2, 0],
                    },
                ]
            }
        },
        {
            "hits": {
                "hits": [
                    {
                        "_id": "3",
                        "_index": "logs-sample-1",
                        "_source": {"@timestamp": "2026-11-20T00:03:00Z"},
                        "sort": [3, 0],
                    }
                ]
            }
        },
    ]

    with EsClient(settings=Settings(), client=mock_es, backoff_base_seconds=0.0) as client:
        docs = list(client.iter_events(_window(), batch_size=2))

    assert [d["_id"] for d in docs] == ["1", "2", "3"]
    assert mock_es.open_point_in_time.call_count == 1
    assert mock_es.search.call_count == 2
    second_call_kwargs: dict[str, Any] = mock_es.search.call_args_list[1].kwargs
    assert second_call_kwargs["search_after"] == [2, 0]
    mock_es.close_point_in_time.assert_called_once_with(id="pit-123")


def test_retry_on_transient_timeout_then_succeeds() -> None:
    """Transient ConnectionTimeout is retried up to max_retries."""
    mock_es = MagicMock()
    mock_es.ping.side_effect = [ConnectionTimeout("timed out"), True]

    client = EsClient(
        settings=Settings(),
        client=mock_es,
        max_retries=2,
        backoff_base_seconds=0.0,
    )
    assert client.ping() is True
    assert mock_es.ping.call_count == 2


def test_exhausted_retries_raises_es_connection_error() -> None:
    """Persistent connection errors raise EsConnectionError."""
    mock_es = MagicMock()
    mock_es.ping.side_effect = ConnectionTimeout("timed out")

    client = EsClient(
        settings=Settings(),
        client=mock_es,
        max_retries=2,
        backoff_base_seconds=0.0,
    )
    with pytest.raises(EsConnectionError):
        client.ping()


def test_not_found_maps_to_index_not_found_error() -> None:
    """Elasticsearch NotFoundError maps to IndexNotFoundError."""
    mock_es = MagicMock()
    meta = MagicMock(status=404)
    mock_es.count.side_effect = NotFoundError("missing", meta=meta, body={})

    client = EsClient(settings=Settings(), client=mock_es, backoff_base_seconds=0.0)
    with pytest.raises(IndexNotFoundError):
        client.count_events(_window())


def test_api_error_maps_to_es_query_error() -> None:
    """Elasticsearch ApiError maps to EsQueryError."""
    mock_es = MagicMock()
    meta = MagicMock(status=400)
    mock_es.search.side_effect = ApiError("bad query", meta=meta, body={})

    client = EsClient(settings=Settings(), client=mock_es, backoff_base_seconds=0.0)
    with pytest.raises(EsQueryError):
        client.search_events(_window())
