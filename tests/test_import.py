"""Smoke test for package import."""

import ueba


def test_package_version() -> None:
    """Verify the package exposes a version string."""
    assert ueba.__version__ == "0.1.0"
