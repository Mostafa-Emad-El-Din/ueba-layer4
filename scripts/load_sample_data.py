"""Bulk-load synthetic ECS NDJSON events into Elasticsearch."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from elasticsearch.helpers import bulk

from ueba.config import Settings
from ueba.es.client import EsClient


def load_ndjson(path: Path) -> list[dict[str, Any]]:
    """Read NDJSON lines into a list of dicts."""
    docs: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as fh:
        for line in fh:
            stripped = line.strip()
            if stripped:
                docs.append(json.loads(stripped))
    return docs


def main() -> None:
    """Bulk-index sample ECS events into ``logs-sample-2026.11.20``."""
    parser = argparse.ArgumentParser(description="Load synthetic ECS NDJSON into Elasticsearch.")
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("data/sample_ecs.ndjson"),
        help="Input NDJSON file (default: data/sample_ecs.ndjson)",
    )
    parser.add_argument(
        "--index",
        default="logs-sample-2026.11.20",
        help="Target index name (default: logs-sample-2026.11.20)",
    )
    args = parser.parse_args()

    docs = load_ndjson(args.input)
    settings = Settings()
    with EsClient(settings=settings) as wrapper:
        actions = ({"_index": args.index, "_source": doc} for doc in docs)
        success, errors = bulk(wrapper._client, actions, refresh=True)
        print(f"Indexed {success} documents into '{args.index}' (errors={errors})")


if __name__ == "__main__":
    main()
