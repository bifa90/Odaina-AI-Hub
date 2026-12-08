# Changelog

All notable changes to Odaina AI Hub will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Core (`src/odaina_hub/core/`): `registry`, `schema`, `parser`, `executor`,
  `report`, `validator`, `prompt_builder`.
- `BaseAdapter` interface (`adapters/base.py`) and the in-memory `MockAdapter`.
- Tests for the core and the mock adapter (43 passing).
- Project logo (`docs/assets/logo.svg`) in the README.

## [0.01.0] - 2026-12-08

> **Pre-release** — early development snapshot (M1: repository structure).

### Added

- Repository structure (`src/odaina_hub/`, `skills/`, `docs/`, `examples/`,
  `tests/`, `.github/`).
- Initial bilingual `README.md` (Arabic + English) with the mandatory
  security warning.
- `SECURITY.md`, `LICENSE` (MIT), `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`.
- `config.json` with the experimental scene-inventory limits
  (`schema_version: "1.0"`).
- CI workflow (`.github/workflows/ci.yml`) running `pytest` on Windows +
  Ubuntu, Python 3.10/3.11.
- `.pre-commit-config.yaml` (ruff + black + `SKILL_PACK.md` ≤ 30,000-char
  check) and `scripts/check_skill_pack_size.py`.

### Notes

- Core, adapters, UI, installer, and skills content arrive in M2–M6.
- Screenshots and the v0.1.0 release arrive in M7.
