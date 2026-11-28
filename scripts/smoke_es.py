"""Connectivity and query smoke test against Elasticsearch."""

from __future__ import annotations

import sys
from datetime import UTC, datetime

from ueba.config import Settings
from ueba.ecs_fields import EVENT_CATEGORY, TIMESTAMP, USER_NAME
from ueba.es.client import EsClient
from ueba.es.exceptions import EsError
from ueba.schemas.common import TimeWindow


def main() -> int:
    """Ping ES, count events, and print sample docs per category."""
    settings = Settings()
    window = TimeWindow(
        start=datetime(2026, 11, 20, 0, 0, tzinfo=UTC),
        end=datetime(2026, 11, 21, 0, 0, tzinfo=UTC),
    )

    try:
        with EsClient(settings=settings) as client:
            if not client.ping():
                print("ERROR: Elasticsearch ping returned False", file=sys.stderr)
                return 1

            health = client.cluster_health()
            print(f"Cluster status: {health.get('status')} ({settings.es_url})")

            total = client.count_events(window)
            print(f"Total events in window: {total}")
            if total == 0:
                print("ERROR: Expected > 0 events in sample window", file=sys.stderr)
                return 1

            for category in ("authentication", "process", "network"):
                docs = client.search_events(window, filters={"category": category}, size=2)
                print(f"\n[{category}] sample count={len(docs)}")
                for doc in docs:
                    print(
                        f"  {doc.get(TIMESTAMP)} | user={doc.get(USER_NAME)} "
                        f"| category={doc.get(EVENT_CATEGORY)}"
                    )
                if not docs:
                    print(f"ERROR: No events returned for category '{category}'", file=sys.stderr)
                    return 1
    except EsError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print("\nSmoke test passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
