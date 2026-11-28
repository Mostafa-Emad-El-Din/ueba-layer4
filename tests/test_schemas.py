"""Tests for Detection JSON schemas and severity mapping."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest
from pydantic import ValidationError

from ueba.config import Settings, severity_from_score
from ueba.schemas import (
    Detection,
    DetectionBatch,
    EntityRef,
    EntityType,
    EvidenceRef,
    ModelScores,
    Severity,
    Signal,
    TimeWindow,
)


def _make_valid_detection(**overrides: object) -> Detection:
    start = datetime(2026, 11, 20, 1, 0, tzinfo=UTC)
    end = datetime(2026, 11, 20, 2, 0, tzinfo=UTC)
    payload: dict[str, object] = {
        "entity": EntityRef(type=EntityType.USER, id="jdoe"),
        "window": TimeWindow(start=start, end=end),
        "risk_score": 75.0,
        "severity": Severity.HIGH,
        "confidence": 0.85,
        "top_signals": [
            Signal(
                name="s1",
                contribution=0.2,
                observed_value=5.0,
                baseline_value=1.0,
                description="low contrib",
            ),
            Signal(
                name="s2",
                contribution=0.6,
                observed_value=10.0,
                baseline_value=1.0,
                description="high contrib",
            ),
        ],
        "model_scores": ModelScores(statistical=70.0, isolation_forest=80.0),
        "evidence": [
            EvidenceRef(
                index="logs-sample-2026.11.20",
                doc_id="doc-1",
                timestamp=start + timedelta(minutes=15),
            )
        ],
        "tags": ["T1078"],
    }
    payload.update(overrides)
    return Detection(**payload)  # type: ignore[arg-type]


def test_detection_json_round_trip_and_signal_sorting() -> None:
    """Valid Detection round-trips through JSON and sorts top_signals descending."""
    det = _make_valid_detection()
    assert [s.name for s in det.top_signals] == ["s2", "s1"]

    raw_json = det.model_dump_json()
    restored = Detection.model_validate_json(raw_json)
    assert restored == det

    batch = DetectionBatch(detections=[det])
    assert DetectionBatch.model_validate_json(batch.model_dump_json()) == batch


@pytest.mark.parametrize("bad_score", [-0.1, 100.1])
def test_rejects_out_of_range_risk_score(bad_score: float) -> None:
    """Risk scores outside [0, 100] are rejected."""
    with pytest.raises(ValidationError):
        _make_valid_detection(risk_score=bad_score)


def test_rejects_confidence_above_one() -> None:
    """Confidence > 1.0 is rejected."""
    with pytest.raises(ValidationError):
        _make_valid_detection(confidence=1.01)


def test_rejects_unknown_field() -> None:
    """Unknown fields are rejected due to extra='forbid'."""
    with pytest.raises(ValidationError):
        _make_valid_detection(unexpected_field="nope")


def test_rejects_invalid_time_window() -> None:
    """TimeWindow rejects end <= start."""
    t = datetime(2026, 11, 20, 1, 0, tzinfo=UTC)
    with pytest.raises(ValidationError):
        TimeWindow(start=t, end=t)
    with pytest.raises(ValidationError):
        TimeWindow(start=t, end=t - timedelta(minutes=1))


def test_rejects_naive_datetime() -> None:
    """Naive datetimes without tzinfo are rejected."""
    naive_start = datetime(2026, 11, 20, 1, 0)
    aware_end = datetime(2026, 11, 20, 2, 0, tzinfo=UTC)
    with pytest.raises(ValidationError):
        TimeWindow(start=naive_start, end=aware_end)

    with pytest.raises(ValidationError):
        _make_valid_detection(created_at=datetime(2026, 11, 20, 2, 0))


def test_rejects_more_than_ten_signals() -> None:
    """More than 10 top_signals are rejected."""
    signals = [
        Signal(
            name=f"sig_{i}",
            contribution=0.05,
            observed_value=1.0,
            baseline_value=0.0,
            description="test",
        )
        for i in range(11)
    ]
    with pytest.raises(ValidationError):
        _make_valid_detection(top_signals=signals)


def test_severity_from_score() -> None:
    """severity_from_score maps scores to expected levels."""
    cfg = Settings()
    assert severity_from_score(0.0, cfg) == Severity.LOW
    assert severity_from_score(39.9, cfg) == Severity.LOW
    assert severity_from_score(40.0, cfg) == Severity.MEDIUM
    assert severity_from_score(70.0, cfg) == Severity.HIGH
    assert severity_from_score(90.0, cfg) == Severity.CRITICAL
