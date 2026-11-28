"""Elasticsearch client wrapper for querying offline and cluster ECS indices."""

from __future__ import annotations

import logging
import time
from collections.abc import Callable, Iterator
from typing import Any, TypeVar

from elastic_transport import ConnectionError as EsTransportConnectionError
from elastic_transport import ConnectionTimeout
from elasticsearch import ApiError, Elasticsearch, NotFoundError

from ueba.config import Settings
from ueba.ecs_fields import TIMESTAMP
from ueba.es.exceptions import EsConnectionError, EsQueryError, IndexNotFoundError
from ueba.es.queries import build_events_query
from ueba.schemas.common import TimeWindow

logger = logging.getLogger(__name__)

_T = TypeVar("_T")


class EsClient:
    """Thin, retry-capable wrapper around ``elasticsearch.Elasticsearch``."""

    def __init__(
        self,
        settings: Settings | None = None,
        client: Elasticsearch | None = None,
        max_retries: int = 3,
        backoff_base_seconds: float = 0.5,
    ) -> None:
        self._settings = settings or Settings()
        self._max_retries = max(1, max_retries)
        self._backoff_base = max(0.0, backoff_base_seconds)
        self._owns_client = client is None
        self._client = client if client is not None else self._build_client(self._settings)

    @staticmethod
    def _build_client(cfg: Settings) -> Elasticsearch:
        kwargs: dict[str, Any] = {
            "hosts": [cfg.es_url],
            "request_timeout": cfg.es_request_timeout,
            "verify_certs": cfg.es_verify_certs,
        }
        if cfg.es_api_key:
            kwargs["api_key"] = cfg.es_api_key
        elif cfg.es_username and cfg.es_password:
            kwargs["basic_auth"] = (cfg.es_username, cfg.es_password)
        if cfg.es_ca_certs:
            kwargs["ca_certs"] = cfg.es_ca_certs
        return Elasticsearch(**kwargs)

    def __enter__(self) -> EsClient:
        return self

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
        self.close()

    def close(self) -> None:
        """Close the underlying Elasticsearch transport if owned by this wrapper."""
        if self._owns_client:
            self._client.close()

    def _call_with_retry(self, op_name: str, fn: Callable[[], _T]) -> _T:
        last_exc: Exception | None = None
        for attempt in range(1, self._max_retries + 1):
            try:
                return fn()
            except (EsTransportConnectionError, ConnectionTimeout) as exc:
                last_exc = exc
                if attempt >= self._max_retries:
                    break
                delay = self._backoff_base * (2 ** (attempt - 1))
                logger.warning(
                    "ES %s transient error (attempt %d/%d): %s; retrying in %.2fs",
                    op_name,
                    attempt,
                    self._max_retries,
                    exc,
                    delay,
                )
                if delay > 0:
                    time.sleep(delay)
            except NotFoundError as exc:
                raise IndexNotFoundError(
                    f"Elasticsearch index not found during {op_name}: {exc}"
                ) from exc
            except ApiError as exc:
                raise EsQueryError(
                    f"Elasticsearch API error during {op_name}: {exc}"
                ) from exc

        raise EsConnectionError(
            f"Elasticsearch connection failed during {op_name} after "
            f"{self._max_retries} attempts: {last_exc}"
        ) from last_exc

    def ping(self) -> bool:
        """Return True if the Elasticsearch cluster responds to ping."""
        return bool(self._call_with_retry("ping", self._client.ping))

    def cluster_health(self) -> dict[str, Any]:
        """Fetch cluster health metadata."""
        resp = self._call_with_retry("cluster_health", self._client.cluster.health)
        return dict(resp)

    def index_exists(self, pattern: str | None = None) -> bool:
        """Return True if the given index or pattern exists."""
        target = pattern or self._settings.es_event_index_pattern
        return bool(
            self._call_with_retry(
                "index_exists",
                lambda: self._client.indices.exists(index=target),
            )
        )

    def count_events(
        self,
        window: TimeWindow,
        filters: dict[str, Any] | None = None,
    ) -> int:
        """Count ECS events matching the window and optional filters."""
        query = build_events_query(window, filters)
        resp = self._call_with_retry(
            "count_events",
            lambda: self._client.count(
                index=self._settings.es_event_index_pattern,
                query=query,
            ),
        )
        return int(resp["count"])

    def search_events(
        self,
        window: TimeWindow,
        filters: dict[str, Any] | None = None,
        fields: list[str] | None = None,
        size: int = 1000,
    ) -> list[dict[str, Any]]:
        """Search up to ``size`` ECS events ordered by ``@timestamp``."""
        query = build_events_query(window, filters)
        source_arg: bool | dict[str, Any] = (
            {"includes": fields} if fields is not None else True
        )
        resp = self._call_with_retry(
            "search_events",
            lambda: self._client.search(
                index=self._settings.es_event_index_pattern,
                query=query,
                size=size,
                sort=[{TIMESTAMP: {"order": "asc"}}],
                source=source_arg,
            ),
        )
        hits = resp.get("hits", {}).get("hits", [])
        return [self._hit_to_doc(hit) for hit in hits]

    def iter_events(
        self,
        window: TimeWindow,
        filters: dict[str, Any] | None = None,
        batch_size: int = 1000,
        keep_alive: str = "1m",
    ) -> Iterator[dict[str, Any]]:
        """Stream all matching ECS events using PIT + ``search_after`` pagination."""
        query = build_events_query(window, filters)
        pit_resp = self._call_with_retry(
            "open_point_in_time",
            lambda: self._client.open_point_in_time(
                index=self._settings.es_event_index_pattern,
                keep_alive=keep_alive,
            ),
        )
        pit_id: str = pit_resp["id"]
        search_after: list[Any] | None = None

        try:
            while True:
                kwargs: dict[str, Any] = {
                    "size": batch_size,
                    "query": query,
                    "pit": {"id": pit_id, "keep_alive": keep_alive},
                    "sort": [
                        {TIMESTAMP: {"order": "asc"}},
                        {"_shard_doc": {"order": "asc"}},
                    ],
                }
                if search_after is not None:
                    kwargs["search_after"] = search_after

                def _run_search(kw: dict[str, Any] = kwargs) -> Any:
                    return self._client.search(**kw)

                resp = self._call_with_retry("search_after", _run_search)
                hits = resp.get("hits", {}).get("hits", [])
                if not hits:
                    break

                for hit in hits:
                    yield self._hit_to_doc(hit)

                search_after = hits[-1].get("sort")
                if len(hits) < batch_size or search_after is None:
                    break
        finally:
            try:
                self._client.close_point_in_time(id=pit_id)
            except Exception as exc:  # pragma: no cover - best-effort cleanup
                logger.warning("Failed to close PIT %s: %s", pit_id, exc)

    @staticmethod
    def _hit_to_doc(hit: dict[str, Any]) -> dict[str, Any]:
        doc = dict(hit.get("_source", {}))
        doc.setdefault("_id", hit.get("_id"))
        doc.setdefault("_index", hit.get("_index"))
        return doc
