"""Stub pipeline stages for Weeks 1–2 skeleton.

Each stage is stateless/dependency-injected and implements the Stage protocol.
Actual scoring, baseline, and model logic will be implemented in W3–W4.
"""

from __future__ import annotations

import logging
from typing import Any

from ueba.pipeline.base import Pipeline, PipelineContext

logger = logging.getLogger(__name__)


class EsReaderStage:
    """Pulls ECS events for a time window from Elasticsearch (Layer 3)."""

    name = "es_reader"

    def __init__(self, client: Any = None, filters: dict[str, Any] | None = None) -> None:
        self._client = client
        self._filters = filters

    def run(self, ctx: PipelineContext) -> PipelineContext:
        """Read events into ``ctx.events`` (or pass through preloaded events)."""
        if self._client is not None and ctx.window is not None:
            ctx.events = list(self._client.iter_events(ctx.window, filters=self._filters))
            logger.info("EsReaderStage loaded %d events from ES", len(ctx.events))
        else:
            # TODO(W3): Require configured EsClient in production runs.
            logger.info(
                "EsReaderStage stub pass-through (%d existing events)", len(ctx.events)
            )
        return ctx


class FeatureExtractorStage:
    """Aggregates raw ECS events into per-entity behavioral feature vectors."""

    name = "feature_extractor"

    def __init__(self, feature_spec: Any = None) -> None:
        self._feature_spec = feature_spec

    def run(self, ctx: PipelineContext) -> PipelineContext:
        """Extract features into ``ctx.features``."""
        # TODO(W3): Implement ECS event -> per-entity feature aggregation per specs/features.yaml.
        logger.info(
            "FeatureExtractorStage stub pass-through (events=%d)", len(ctx.events)
        )
        return ctx


class BaselineEngineStage:
    """Computes per-entity / per-role statistical baselines (mean & std)."""

    name = "baseline_engine"

    def run(self, ctx: PipelineContext) -> PipelineContext:
        """Compute statistical anomaly scores against entity baselines."""
        # TODO(W3): Implement rolling mean/std & rarity baselines in ueba-features-*.
        logger.info(
            "BaselineEngineStage stub pass-through (entities=%d)", len(ctx.features)
        )
        return ctx


class AnomalyModelStage:
    """Runs Isolation Forest (and later graph UEBA) over entity feature vectors."""

    name = "anomaly_model"

    def run(self, ctx: PipelineContext) -> PipelineContext:
        """Score feature vectors with trained anomaly detection models."""
        # TODO(W3): Implement Isolation Forest wrapper; TODO(2027-01): Graph UEBA.
        logger.info(
            "AnomalyModelStage stub pass-through (entities=%d)", len(ctx.features)
        )
        return ctx


class RiskScorerStage:
    """Normalizes model outputs to 0–100 and selects top contributing signals."""

    name = "risk_scorer"

    def run(self, ctx: PipelineContext) -> PipelineContext:
        """Combine statistical and model scores into normalized 0–100 risk scores."""
        # TODO(W3): Implement score normalization and signal attribution.
        logger.info(
            "RiskScorerStage stub pass-through (scores=%d)", len(ctx.scores)
        )
        return ctx


class DetectionEmitterStage:
    """Builds and validates Detection JSON payloads for Layer 5."""

    name = "detection_emitter"

    def run(self, ctx: PipelineContext) -> PipelineContext:
        """Validate and emit Detection objects."""
        # TODO(W3): Construct DetectionBatch and publish to Layer 5 sink.
        logger.info(
            "DetectionEmitterStage stub pass-through (detections=%d)",
            len(ctx.detections),
        )
        return ctx


def build_stub_pipeline(es_client: Any = None, feature_spec: Any = None) -> Pipeline:
    """Construct the default 6-stage Layer 4 pipeline with W1–W2 stub stages."""
    return Pipeline(
        stages=[
            EsReaderStage(client=es_client),
            FeatureExtractorStage(feature_spec=feature_spec),
            BaselineEngineStage(),
            AnomalyModelStage(),
            RiskScorerStage(),
            DetectionEmitterStage(),
        ]
    )
