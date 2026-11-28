"""Tests for specs/features.yaml, FeatureRegistry, and docs synchronization."""

from __future__ import annotations

from collections import Counter
from pathlib import Path

import pytest

from ueba.ecs_fields import ALL_ECS_FIELDS
from ueba.features import FeatureSpecError, load_feature_specs
from ueba.schemas.features import FeatureDomain

ROOT = Path(__file__).resolve().parent.parent
DOC_PATH = ROOT / "docs" / "ueba_feature_spec.md"


def test_feature_spec_loads_and_covers_all_domains() -> None:
    """features.yaml loads cleanly, has unique names, known ECS fields, and >=5 per domain."""
    specs = load_feature_specs()
    names = [s.name for s in specs]
    assert len(names) == len(set(names)), "Duplicate feature names found"

    domain_counts = Counter(s.domain for s in specs)
    for domain in FeatureDomain:
        assert domain_counts[domain] >= 5, f"Domain {domain} has fewer than 5 features"

    for spec in specs:
        for field in spec.ecs_fields:
            assert field in ALL_ECS_FIELDS


def test_unknown_ecs_field_raises_clear_error(tmp_path: Path) -> None:
    """Referencing an ECS field not in ecs_fields.py raises FeatureSpecError."""
    bad_yaml = tmp_path / "bad_features.yaml"
    bad_yaml.write_text(
        """
features:
  - name: bad_feat
    domain: authentication
    entity_type: user
    description: Invalid ECS field test.
    ecs_fields:
      - "nonexistent.ecs.field"
    event_filter:
      event.category: authentication
    aggregation: count
    window: "1h"
    dtype: int
    baseline_method: mean_std
    notes: ""
""".strip(),
        encoding="utf-8",
    )

    with pytest.raises(FeatureSpecError, match="nonexistent.ecs.field"):
        load_feature_specs(path=bad_yaml)


def test_docs_table_matches_features_yaml() -> None:
    """Ensure docs/ueba_feature_spec.md stays in sync with specs/features.yaml."""
    specs = load_feature_specs()
    doc_text = DOC_PATH.read_text(encoding="utf-8")

    for spec in specs:
        ecs_col = ", ".join(f"`{f}`" for f in spec.ecs_fields)
        expected_row = (
            f"| `{spec.name}` | `{spec.entity_type.value}` | `{spec.aggregation}` "
            f"| `{spec.window}` | `{spec.baseline_method}` | {ecs_col} |"
        )
        assert expected_row in doc_text, (
            f"docs/ueba_feature_spec.md is out of sync for feature '{spec.name}'. "
            f"Expected row:\n{expected_row}"
        )
