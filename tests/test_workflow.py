"""Tests for validated JSON handoff and selective execution."""

import json

import pytest

from odaina_hub.adapters.mock_adapter import MockAdapter
from odaina_hub.core.report import ReportManager
from odaina_hub.core.workflow import Workflow


@pytest.fixture
def workflow(tmp_path):
    report = ReportManager(reports_dir=tmp_path / "logs", stats_file=tmp_path / "stats.json")
    return Workflow(MockAdapter(), report)


def script(name="Seat"):
    return json.dumps({"steps": [{"title": "Seat", "actions": [
        {"action": "create_primitive", "primitive": "box", "name": name}
    ]}]})


def test_check_insert_run(workflow):
    assert workflow.check("Create a seat", script()) == []
    plan = workflow.insert()
    plan["steps"][0]["actions"][0]["name"] = "Mutated"
    assert workflow.run_step(0) == ["Seat"]
    assert "Seat" in workflow.adapter.scene and "Mutated" not in workflow.adapter.scene
    with pytest.raises(RuntimeError, match="already executed"):
        workflow.run_step(0)


def test_rejects_missing_plan_and_invalid_json(workflow):
    findings = workflow.check("", "not json")
    assert sum(f["severity"] == "critical" for f in findings) == 2
    with pytest.raises(RuntimeError, match="validate"):
        workflow.insert()


def test_unsupported_action_blocks_insert(workflow):
    findings = workflow.check("Bad action", '{"steps":[{"title":"Bad","actions":[{"action":"run_code"}]}]}')
    assert any(f["severity"] == "critical" for f in findings)
    with pytest.raises(RuntimeError):
        workflow.insert()


def test_rechecking_invalidates_inserted_snapshot(workflow):
    workflow.check("Plan", script())
    workflow.insert()
    workflow.check("Plan", "not JSON")
    with pytest.raises(RuntimeError, match="inserted"):
        workflow.run_step(0)


def test_invalidate_after_edit_blocks_execution(workflow):
    workflow.check("Plan", script())
    workflow.insert()
    workflow.invalidate()
    with pytest.raises(RuntimeError):
        workflow.run_step(0)


def test_empty_steps_and_nonfinite_numbers_are_blocked(workflow):
    assert workflow.check("Plan", '{"steps":[{"title":"Empty","actions":[]}]}')[0]["severity"] == "critical"
    invalid = script().replace('"primitive": "box"', '"location": [NaN, 0, 0]')
    assert any(f["severity"] == "critical" for f in workflow.check("Plan", invalid))


def test_step_stops_on_failure_and_does_not_replay(workflow):
    data = {"steps": [{"title": "Mixed", "actions": [
        {"action": "delete_object", "object": "Missing"},
        {"action": "create_primitive", "name": "MustNotExist"},
    ]}]}
    assert workflow.check("Plan", json.dumps(data)) == []
    workflow.insert()
    results = workflow.run_step(0)
    assert results[0].startswith("SKIP")
    assert len(results) == 1
    assert "MustNotExist" not in workflow.adapter.scene
    with pytest.raises(RuntimeError, match="already executed"):
        workflow.run_step(0)


def test_live_event_log_written_before_report_save(workflow):
    workflow.check("Plan", script())
    lines = workflow.report.event_log.read_text(encoding="utf-8").splitlines()
    assert any(json.loads(line)["category"] == "VALIDATION" for line in lines)
    assert not workflow.report.session_json.exists()


def test_script_only_handoff_does_not_require_plan_in_tool(workflow):
    assert workflow.check_script(script()) == []
    assert workflow.insert()["steps"][0]["title"] == "Seat"
    assert workflow.run_step(0) == ["Seat"]


def test_script_only_still_blocks_invalid_json(workflow):
    assert any(f["severity"] == "critical" for f in workflow.check_script("bad"))
    with pytest.raises(RuntimeError):
        workflow.insert()
