# Changelog

All notable changes to Odaina AI Hub will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Core (`src/odaina_hub/core/`): `registry`, `schema`, `parser`, `executor`,
  `report`, `validator`, `prompt_builder`, `skills_loader`.
- `BaseAdapter` interface (`adapters/base.py`) and the in-memory `MockAdapter`.
- 3ds Max adapter (`adapters/max_adapter/`) porting the original tool's
  actions, with a Mock Mode (in-memory) fallback so it runs without 3ds Max.
- `skills/max/` knowledge library (`SKILL.md`, `gotchas.md`,
  `api_reference.md`, `examples/chair.md`, `SKILL_PACK.md`).
- `SkillsLoader` (`core/skills_loader.py`): online/offline/unknown knowledge
  sections, per-program refusal instruction, verbatim modify instruction,
  and the 30k-char `SKILL_PACK` limit.
- Tests for the core, the mock adapter, the 3ds Max adapter and the skills
  loader (90 passing).
- Documented the skills-authoring methodology and reviewed Max knowledge
  sources; corrected unsupported Chamfer guidance and added tested examples.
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
