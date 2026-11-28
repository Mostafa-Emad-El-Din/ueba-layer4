"""Export Pydantic Detection JSON schema to schemas/detection.schema.json."""

from __future__ import annotations

import json
from pathlib import Path

from ueba.schemas.detection import Detection

ROOT = Path(__file__).resolve().parent.parent
OUTPUT_PATH = ROOT / "schemas" / "detection.schema.json"


def main() -> None:
    """Write formatted JSON Schema for Detection to disk."""
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    schema = Detection.model_json_schema()
    OUTPUT_PATH.write_text(json.dumps(schema, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
