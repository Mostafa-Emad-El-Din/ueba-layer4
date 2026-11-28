# ueba-layer4

Layer 4 (UEBA / SWE) of the six-layer closed-loop security system (UEBA + SIEM + SDN response).

Reads ECS-normalized events from Elasticsearch (Layer 3), aggregates per-entity behavioral features, scores entities (0–100), and emits validated **Detection JSON** to Layer 5.

> **Current milestone (Weeks 1–2 / v0.1.0):** Modular pipeline skeleton, Pydantic Detection JSON schemas, offline Elasticsearch client + synthetic ECS sample data, and ECS-aligned UEBA feature specification.

## Quick Start

Requires **Python 3.11+** (and Docker for local dev Elasticsearch).

### 1. Install

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Linux / macOS:
# source .venv/bin/activate

pip install -e ".[dev]"
cp .env.example .env
```

### 2. Start local dev Elasticsearch (optional)

> **Note:** `docker-compose.yml` disables Elasticsearch security and is for **local development only**.

```bash
docker compose up -d
```

### 3. Generate & load synthetic ECS sample data

```bash
python scripts/generate_sample_ecs.py
python scripts/load_sample_data.py
python scripts/smoke_es.py
```

### 4. Run the pipeline skeleton

```bash
python -c "from ueba.pipeline import build_stub_pipeline, PipelineContext; ctx = build_stub_pipeline().run(PipelineContext()); print('Stages:', list(ctx.metadata['stage_timings_ms']))"
```

## Development Checks

```bash
ruff check .
mypy src
pytest
```

To regenerate the Detection JSON Schema after editing `src/ueba/schemas/detection.py`:

```bash
python scripts/export_schemas.py
```

## Documentation

- [Architecture](docs/architecture.md)
- [Detection JSON Schema](docs/detection_schema.md)
- [UEBA Feature Specification](docs/ueba_feature_spec.md)
