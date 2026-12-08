# Contributing to Odaina AI Hub

Thanks for your interest in contributing! Odaina AI Hub is a free, open-source
(MIT) bridge between LLMs and engineering software.

## Development setup

Requires **Python 3.10+**.

```bash
git clone https://github.com/bifa90/odaina-ai-hub.git
cd odaina-ai-hub
pip install -e ".[dev]"
pre-commit install
pytest
```

## Code style

- **Python 3.10+**, PySide6 with PySide2 fallback. No other runtime
  dependencies (pytest for development only).
- Format/lint with **ruff** and **black** (configured in `pyproject.toml` and
  `.pre-commit-config.yaml`).
- Keep every file **≤ 400 lines**, short docstrings, **no `print` in the core**
  (use the report/logging system).
- Error messages follow the pattern: *what you did + what was expected + how to
  fix it*.

## Architecture rules

- **Core stays program-agnostic.** Everything shared lives in
  `src/odaina_hub/core/`.
- **One adapter per program**, implementing the `BaseAdapter` interface
  (`src/odaina_hub/adapters/base.py`). See `docs/adding_an_adapter.md`
  (coming soon).
- **Knowledge lives outside the tool.** Skills are Markdown files under
  `skills/` on GitHub — never bundled in full in the installer (only
  `SKILL_PACK.md`, ≤ 30,000 chars). See `docs/contributing_skill.md`
  (coming soon).
- A new adapter is not accepted without `SKILL.md` + `gotchas.md` +
  `SKILL_PACK.md`.

## Tests

- Run `pytest`. Tests target the `mock_adapter` and the core.
- `test_scene_inventory.py` and `test_skills_loader.py` have mandatory
  coverage lists — see `docs/ACCEPTANCE.md` (coming soon).

## Pull requests

- One milestone per PR (M1–M7). Reference the tracking issue and comment
  `M# complete` when done.
- Make sure CI is green (Windows + Ubuntu, Python 3.10/3.11).

## Code of conduct

This project follows the [Contributor Covenant](CODE_OF_CONDUCT.md).
