# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-11-26

### Added
- **Repo bootstrap (T0):** `pyproject.toml`, `.gitignore`, `.env.example`, `README.md`, and GitHub Actions CI (`ruff`, `mypy`, `pytest`).
- **Modular pipeline architecture (T1):** `Stage` protocol, `PipelineContext`, `Pipeline` runner with stage timing and `PipelineError`, 6 stub stages (`es_reader`, `feature_extractor`, `baseline_engine`, `anomaly_model`, `risk_scorer`, `detection_emitter`), and `docs/architecture.md`.
- **Detection JSON schemas (T2):** Pydantic v2 models (`EntityRef`, `TimeWindow`, `Signal`, `ModelScores`, `EvidenceRef`, `Detection`, `DetectionBatch`), `severity_from_score()` in `config.py`, `scripts/export_schemas.py`, `schemas/detection.schema.json`, and `docs/detection_schema.md`.
- **Elasticsearch client & sample data (T3):** `EsClient` with PIT + `search_after` pagination, retry/backoff, and custom exceptions; pure query builders in `es/queries.py`; `docker-compose.yml`; deterministic synthetic ECS generator (`scripts/generate_sample_ecs.py`), bulk loader (`scripts/load_sample_data.py`), and smoke test (`scripts/smoke_es.py`).
- **ECS-aligned UEBA feature spec (T4):** Single-source-of-truth `src/ueba/ecs_fields.py`, `specs/features.yaml` (20 features across authentication, process, network), `FeatureSpec` schema, `load_feature_specs()` registry validator, and `docs/ueba_feature_spec.md`.
