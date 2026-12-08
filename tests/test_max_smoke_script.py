"""Tests for smoke-test result reporting without a 3ds Max installation."""

import runpy
from pathlib import Path
from types import SimpleNamespace


def test_batch_smoke_reports_failure_to_explicit_file(tmp_path, monkeypatch, capsys):
    from odaina_hub.adapters import max_adapter

    result = tmp_path / "result.txt"
    runtime = SimpleNamespace(selection=[], clearSelection=lambda: None)
    monkeypatch.setitem(__import__("sys").modules, "pymxs", SimpleNamespace(runtime=runtime))
    monkeypatch.setattr(max_adapter, "MaxAdapter", lambda **kwargs: (_ for _ in ()).throw(RuntimeError("test error")))
    monkeypatch.setenv("ODAINA_SMOKE_RESULT", str(result))
    runpy.run_path(str(Path(__file__).resolve().parents[1] / "scripts" / "max_m3_smoke.py"))
    assert result.read_text(encoding="utf-8").startswith("FAIL:")
    assert "test error" in result.read_text(encoding="utf-8")
    assert "FAIL:" in capsys.readouterr().out
