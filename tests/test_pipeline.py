"""Tests for the modular pipeline runner and stub stages."""

from __future__ import annotations

import pytest

from ueba.pipeline import Pipeline, PipelineContext, PipelineError, build_stub_pipeline


class _RecordingStage:
    def __init__(self, name: str, log: list[str]) -> None:
        self.name = name
        self._log = log

    def run(self, ctx: PipelineContext) -> PipelineContext:
        self._log.append(self.name)
        ctx.metadata.setdefault("visited", []).append(self.name)
        return ctx


class _FailingStage:
    name = "broken_stage"

    def run(self, ctx: PipelineContext) -> PipelineContext:
        raise ValueError("boom")


def test_pipeline_runs_stages_in_order_and_passes_context() -> None:
    """Stages execute sequentially and share the same PipelineContext."""
    execution_log: list[str] = []
    pipeline = Pipeline(
        stages=[
            _RecordingStage("first", execution_log),
            _RecordingStage("second", execution_log),
            _RecordingStage("third", execution_log),
        ]
    )

    ctx = pipeline.run(PipelineContext(events=[{"event.category": "authentication"}]))

    assert execution_log == ["first", "second", "third"]
    assert ctx.metadata["visited"] == ["first", "second", "third"]
    assert len(ctx.events) == 1
    assert set(ctx.metadata["stage_timings_ms"].keys()) == {"first", "second", "third"}


def test_pipeline_wraps_stage_exception_with_stage_name() -> None:
    """An exception in any stage raises PipelineError naming that stage."""
    execution_log: list[str] = []
    pipeline = Pipeline(
        stages=[
            _RecordingStage("ok_stage", execution_log),
            _FailingStage(),
            _RecordingStage("never_reached", execution_log),
        ]
    )

    with pytest.raises(PipelineError) as exc_info:
        pipeline.run()

    assert exc_info.value.stage_name == "broken_stage"
    assert "broken_stage" in str(exc_info.value)
    assert isinstance(exc_info.value.cause, ValueError)
    assert execution_log == ["ok_stage"]


def test_stub_pipeline_runs_end_to_end() -> None:
    """The default 6-stage W1-W2 stub pipeline runs cleanly on dummy context."""
    pipeline = build_stub_pipeline()
    assert [s.name for s in pipeline.stages] == [
        "es_reader",
        "feature_extractor",
        "baseline_engine",
        "anomaly_model",
        "risk_scorer",
        "detection_emitter",
    ]

    ctx = pipeline.run(PipelineContext(events=[{"@timestamp": "2026-11-20T12:00:00Z"}]))
    assert len(ctx.events) == 1
    assert len(ctx.metadata["stage_timings_ms"]) == 6
