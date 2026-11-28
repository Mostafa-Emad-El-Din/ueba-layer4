"""Loader and validator for specs/features.yaml."""

from __future__ import annotations

from pathlib import Path

import yaml

from ueba.ecs_fields import ALL_ECS_FIELDS
from ueba.schemas.features import FeatureSpec

DEFAULT_SPEC_PATH = Path(__file__).resolve().parents[3] / "specs" / "features.yaml"


class FeatureSpecError(ValueError):
    """Raised when features.yaml fails schema, uniqueness, or ECS field validation."""


def load_feature_specs(
    path: Path | None = None,
    known_ecs_fields: frozenset[str] = ALL_ECS_FIELDS,
) -> list[FeatureSpec]:
    """Load, validate, and cross-check UEBA feature specs against ecs_fields.py."""
    spec_path = path or DEFAULT_SPEC_PATH
    raw = yaml.safe_load(spec_path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict) or "features" not in raw or not isinstance(raw["features"], list):
        raise FeatureSpecError(
            f"Invalid feature spec format in {spec_path}: expected top-level 'features' list"
        )

    specs: list[FeatureSpec] = []
    seen_names: set[str] = set()

    for idx, item in enumerate(raw["features"]):
        try:
            spec = FeatureSpec.model_validate(item)
        except Exception as exc:
            raise FeatureSpecError(f"Feature entry #{idx} failed validation: {exc}") from exc

        if spec.name in seen_names:
            raise FeatureSpecError(f"Duplicate feature name '{spec.name}' in {spec_path}")
        seen_names.add(spec.name)

        unknown = [field for field in spec.ecs_fields if field not in known_ecs_fields]
        if unknown:
            raise FeatureSpecError(
                f"Feature '{spec.name}' references unknown ECS field(s): {', '.join(unknown)}. "
                "Add them to src/ueba/ecs_fields.py first."
            )

        specs.append(spec)

    return specs
