"""Core pipeline abstractions: Stage protocol, PipelineContext, and Pipeline runner."""

from __future__ import annotations

import logging
import time
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any, Protocol, runtime_checkable

logger = logging.getLogger(__name__)


class PipelineError(RuntimeError):
    """Raised when a pipeline stage fails, preserving the failing stage name."""

    def __init__(self, stage_name: str, cause: Exception) -> None:
        self.stage_name = stage_name
        self.cause = cause
        super().__init__(f"Pipeline failed at stage '{stage_name}': {cause}")


@dataclass
class PipelineContext:
    """Mutable state passed sequentially through pipeline stages."""

    window: Any = None
    events: list[dict[str, Any]] = field(default_factory=list)
    features: dict[str, dict[str, float]] = field(default_factory=dict)
    scores: dict[str, dict[str, float]] = field(default_factory=dict)
    detections: list[Any] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


@runtime_checkable
class Stage(Protocol):
    """Protocol implemented by every swappable pipeline stage."""

    name: str

    def run(self, ctx: PipelineContext) -> PipelineContext:
        """Execute this stage on the given context and return the updated context."""
        ...


class Pipeline:
    """Executes an ordered sequence of stages against a PipelineContext."""

    def __init__(self, stages: Sequence[Stage]) -> None:
        self._stages = list(stages)

    @property
    def stages(self) -> tuple[Stage, ...]:
        """Return the configured stages in execution order."""
        return tuple(self._stages)

    def run(self, ctx: PipelineContext | None = None) -> PipelineContext:
        """Run all stages in order, logging per-stage duration."""
        current = ctx if ctx is not None else PipelineContext()
        timings: dict[str, float] = {}

        for stage in self._stages:
            start = time.perf_counter()
            logger.info("Starting stage '%s'", stage.name)
            try:
                current = stage.run(current)
            except Exception as exc:
                elapsed_ms = (time.perf_counter() - start) * 1000.0
                logger.exception(
                    "Stage '%s' failed after %.2f ms", stage.name, elapsed_ms
                )
                raise PipelineError(stage.name, exc) from exc

            elapsed_ms = (time.perf_counter() - start) * 1000.0
            timings[stage.name] = elapsed_ms
            logger.info("Completed stage '%s' in %.2f ms", stage.name, elapsed_ms)

        current.metadata["stage_timings_ms"] = timings
        return current
