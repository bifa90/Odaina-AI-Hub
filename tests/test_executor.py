"""Tests for core.executor — dispatch, reporting, failure handling."""

from odaina_hub.adapters.mock_adapter import MockAdapter
from odaina_hub.core.executor import execute_action, execute_plan, execute_step
from odaina_hub.core.report import ReportManager


def _report(tmp_path):
    return ReportManager(
        adapter_name="Mock",
        reports_dir=tmp_path / "logs",
        stats_file=tmp_path / "stats.json",
    )


def _chair_plan():
    return {
        "meta": {"title": "Chair", "language": "maxscript"},
        "steps": [
            {
                "title": "Base",
                "actions": [
                    {
                        "action": "create_primitive",
                        "primitive": "cube",
                        "name": "Seat",
                        "location": [0, 0, 45],
                        "size": [450, 450, 50],
                    },
                    {"action": "assign_material", "object": "Seat", "material": "Wood_Oak"},
                ],
            },
            {
                "title": "Legs",
                "actions": [
                    {
                        "action": "create_primitive",
                        "primitive": "cylinder",
                        "name": "Leg_01",
                        "location": [-180, -180, 0],
                        "radius": 20,
                        "depth": 45,
                    }
                ],
            },
        ],
    }


def test_execute_plan_success(tmp_path):
    adapter = MockAdapter()
    report = _report(tmp_path)
    summary = execute_plan(_chair_plan(), adapter, report)
    assert summary["total_actions"] == 3
    assert summary["total_success"] == 3
    assert summary["total_fail"] == 0
    assert "Seat" in adapter.scene and "Leg_01" in adapter.scene
    assert adapter.scene["Seat"]["material"] == "Wood_Oak"


def test_execute_step_returns_results(tmp_path):
    adapter = MockAdapter()
    report = _report(tmp_path)
    results = execute_step(_chair_plan()["steps"][0], adapter, report, index=0)
    assert results == ["Seat", "Wood_Oak"]


def test_unknown_action_is_skip_and_logged(tmp_path):
    adapter = MockAdapter()
    report = _report(tmp_path)
    result = execute_action({"action": "does_not_exist"}, adapter, report)
    assert result.startswith("SKIP")
    assert report.summary()["total_fail"] == 1


def test_missing_object_is_skip_with_hint(tmp_path):
    adapter = MockAdapter()
    report = _report(tmp_path)
    result = execute_action(
        {"action": "assign_material", "object": "Ghost", "material": "M"},
        adapter,
        report,
    )
    assert result == "SKIP"
    assert report.hints  # a suggestion was recorded


def test_handler_exception_becomes_error(tmp_path):
    adapter = MockAdapter()

    def boom(action):
        raise RuntimeError("kaboom")

    adapter.registry.add("boom", boom)
    report = _report(tmp_path)
    result = execute_action({"action": "boom"}, adapter, report)
    assert result.startswith("ERROR")
    assert report.errors


def test_report_save_writes_files(tmp_path):
    adapter = MockAdapter()
    report = _report(tmp_path)
    execute_plan(_chair_plan(), adapter, report)
    txt = report.save()
    assert txt.endswith(".txt")
    assert report.session_json.exists()
    assert report.stats_file.exists()


def test_execution_timeline_records_start_and_success(tmp_path):
    adapter = MockAdapter()
    report = _report(tmp_path)
    execute_step(_chair_plan()["steps"][0], adapter, report)
    events = [entry for entry in report.entries if entry["category"] in {"STEP", "ACTION"}]
    assert events[0]["extra"]["status"] == "started"
    assert [entry.get("extra", {}).get("status") for entry in events].count("started") == 3
    assert [entry.get("extra", {}).get("status") for entry in events].count("success") == 2
    report.save()
    assert '"status": "success"' in report.session_json.read_text(encoding="utf-8")


def test_reports_in_same_second_do_not_overwrite(tmp_path):
    first = _report(tmp_path)
    second = _report(tmp_path)
    assert first.session_json != second.session_json
    first.save()
    second.save()
    assert first.session_json.exists() and second.session_json.exists()
