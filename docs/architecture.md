# Layer 4 (UEBA) Architecture

## Overview

Layer 4 is the behavioral analytics and anomaly-scoring engine in the six-layer closed-loop security system. It reads ECS-normalized security telemetry from **Layer 3 (Elasticsearch)**, transforms raw events into per-entity behavioral feature vectors, scores anomalies on a `0–100` risk scale, and emits validated **Detection JSON** payloads to **Layer 5 (RAG + Policy Engine / Executor)**.

## Component Diagram

```mermaid
flowchart LR
    L3[("Layer 3: Elasticsearch<br/>(ECS indices: logs-*)")]
    SPEC["specs/features.yaml<br/>+ ecs_fields.py"]

    subgraph L4["Layer 4: UEBA Pipeline"]
        direction LR
        S1["1. ES Reader"]
        S2["2. Feature Extractor"]
        S3["3. Baseline Engine<br/>(TODO W3)"]
        S4["4. Anomaly Model<br/>(TODO W3)"]
        S5["5. Risk Scorer<br/>(TODO W3)"]
        S6["6. Detection Emitter"]
        S1 --> S2 --> S3 --> S4 --> S5 --> S6
    end

    L5["Layer 5: RAG Assistant<br/>& Policy Engine"]

    L3 -->|"EsClient.iter_events()"| S1
    SPEC -.->|"FeatureRegistry"| S2
    S6 -->|"Detection JSON<br/>(schemas/detection.schema.json)"| L5
```

## Data Flow & Stage Contracts

All stages implement the `Stage` protocol (`src/ueba/pipeline/base.py`) and pass a mutable `PipelineContext` object:

| # | Stage | Reads from `PipelineContext` | Writes to `PipelineContext` | W1–W2 Status |
|---|-------|------------------------------|-----------------------------|--------------|
| 1 | `EsReaderStage` | `window` | `events` | Queries ES via `EsClient` when provided, else pass-through |
| 2 | `FeatureExtractorStage` | `events`, `window` | `features` | Stub pass-through (`TODO(W3)`) |
| 3 | `BaselineEngineStage` | `features` | `scores` | Stub pass-through (`TODO(W3)`) |
| 4 | `AnomalyModelStage` | `features` | `scores` | Stub pass-through (`TODO(W3)`) |
| 5 | `RiskScorerStage` | `scores`, `features` | `scores` / `detections` | Stub pass-through (`TODO(W3)`) |
| 6 | `DetectionEmitterStage` | `detections` | `detections` | Stub pass-through (`TODO(W3)`) |

### Design Principles

- **Dependency injection:** Stages accept their dependencies (`EsClient`, `FeatureSpec`, etc.) in `__init__` rather than reading global singletons. This allows the same pipeline to run in batch scripts, unit tests with mocks, or a future sliding-window service.
- **Swappable stages:** Any stage can be replaced as long as it satisfies `Stage` (`name: str` and `run(ctx: PipelineContext) -> PipelineContext`).

## Error Handling

- `Pipeline.run()` wraps any exception raised inside a stage in `PipelineError(stage_name, cause)`, preserving the original exception via `raise ... from exc` and logging the stage name and elapsed milliseconds.
- Elasticsearch transport and query errors are mapped to `EsConnectionError`, `EsQueryError`, and `IndexNotFoundError` in `src/ueba/es/exceptions.py`.

## Configuration

All runtime settings are environment-driven via `src/ueba/config.py` (`.env.example`):

- `ES_URL`, `ES_API_KEY` or `ES_USERNAME`/`ES_PASSWORD`, `ES_CA_CERTS`, `ES_VERIFY_CERTS`
- `ES_EVENT_INDEX_PATTERN` (default `logs-*`)
- `ES_REQUEST_TIMEOUT` (default `30` seconds)

ECS field names are centralized in `src/ueba/ecs_fields.py` so Layer 4 can reconcile with Layer 3's final ECS dictionary in one place.

## Inter-Layer Interfaces

- **Input (Layer 3 → Layer 4):** ECS-normalized documents queried from `ES_EVENT_INDEX_PATTERN` using `search_after` + point-in-time pagination sorted by `@timestamp`.
- **Output (Layer 4 → Layer 5):** Validated `Detection` / `DetectionBatch` JSON conforming to `schemas/detection.schema.json` (see `docs/detection_schema.md`).
