"""Smoke tests — M1 placeholder (real core/adapter tests arrive in M2)."""

import odaina_hub


def test_package_imports():
    assert odaina_hub is not None


def test_version_is_prerelease():
    assert odaina_hub.__version__ == "0.01.0"
