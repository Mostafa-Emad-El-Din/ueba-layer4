# Detection JSON Schema (`v1.0`)

`Detection` is the canonical JSON contract emitted by **Layer 4 (UEBA)** and consumed by **Layer 5 (RAG + Policy Engine / Executor)** and **Layer 6 (Audit & Feedback)**.

All models use Pydantic v2 with `extra="forbid"`, so unknown fields fail validation loudly. The exported JSON Schema lives at [`schemas/detection.schema.json`](../schemas/detection.schema.json).

## Field Reference

| Field | Type | Required | Constraints / Default | Description |
|-------|------|----------|-----------------------|-------------|
| `schema_version` | `string` | No | `"1.0"` | Contract version |
| `detection_id` | `UUID4` | No | auto-generated | Unique detection identifier |
| `created_at` | `datetime` | No | UTC-aware `now()` | Timezone-aware creation timestamp |
| `source` | `string` | No | `"layer4-ueba"` | Emitting component |
| `entity` | `EntityRef` | Yes | `type` ∈ `{user, host, ip}`, `id` non-empty | Scored entity |
| `window` | `TimeWindow` | Yes | `start`, `end` UTC-aware; `end > start` | Analysis time window |
| `risk_score` | `float` | Yes | `0.0 <= risk_score <= 100.0` | Normalized entity risk score |
| `severity` | `Severity` | Yes | `low \| medium \| high \| critical` | Derived severity (thresholds in `config.py`, not final) |
| `confidence` | `float` | Yes | `0.0 <= confidence <= 1.0` | Model confidence |
| `top_signals` | `list[Signal]` | No | max 10, sorted by `contribution` desc | Top contributing behavioral signals |
| `model_scores` | `ModelScores` | Yes | each `0.0–100.0` or `null` | Sub-scores (`statistical`, `isolation_forest`, `graph`) |
| `evidence` | `list[EvidenceRef]` | No | `[]` | Pointers (`index`, `doc_id`, `timestamp`) to Layer 3 ECS events |
| `tags` | `list[str]` | No | `[]` | Optional tags (e.g., MITRE ATT&CK technique IDs) |

## Example Payload

```json
{
  "schema_version": "1.0",
  "detection_id": "2c8d3f2e-5f4a-4b1e-9a2d-112233445566",
  "created_at": "2026-11-20T02:00:05Z",
  "source": "layer4-ueba",
  "entity": {
    "type": "user",
    "id": "jdoe"
  },
  "window": {
    "start": "2026-11-20T01:00:00Z",
    "end": "2026-11-20T02:00:00Z"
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
      "description": "12 logins outside business hours"
    }
  ],
  "model_scores": {
    "statistical": 78.5,
    "isolation_forest": 84.0,
    "graph": null
  },
  "evidence": [
    {
      "index": "logs-sample-2026.11.20",
      "doc_id": "abc123",
      "timestamp": "2026-11-20T01:42:10Z"
    }
  ],
  "tags": ["T1078"]
}
```

## Versioning Rules

- **Minor bump (`1.0` → `1.1`):** Additive, backwards-compatible changes (new optional fields with defaults).
- **Major bump (`1.0` → `2.0`):** Breaking changes (removing/renaming fields, tightening constraints, changing enum values).

## Regenerating the JSON Schema

```bash
python scripts/export_schemas.py
```
