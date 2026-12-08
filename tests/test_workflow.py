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


def test_script_label_is_removed_with_visible_notice(workflow):
    findings = workflow.check_script("  SCRIPT:\n" + script())
    assert not any(f["severity"] == "critical" for f in findings)
    assert any(f["severity"] == "info" and "SCRIPT:" in f["message"] for f in findings)
    assert workflow.insert()["steps"][0]["actions"][0]["name"] == "Seat"


def test_multiple_structural_and_action_errors_are_reported_together(workflow):
    data = {"steps": [
        {"title": "", "actions": [
            {"action": "does_not_exist"},
            {"action": "assign_material", "object": "Seat"},
            {"action": "create_primitive", "name": "A", "location": [1, 2]},
            {"action": "create_primitive", "name": None},
        ]},
        {"title": "Empty", "actions": []},
        "bad step",
    ]}
    findings = workflow.check_script(json.dumps(data))
    messages = "\n".join(f["message"] for f in findings)
    for text in ("non-empty 'title'", "does_not_exist", "material", "location", "name", "no actions", "must be an object"):
        assert text in messages
    with pytest.raises(RuntimeError):
        workflow.insert()


def test_json_syntax_failure_blocks_deeper_checks(workflow):
    findings = workflow.check_script('SCRIPT: {"steps": [')
    assert any("Fix the JSON syntax first" in f["hint"] for f in findings)
    with pytest.raises(RuntimeError):
        workflow.insert()


def test_label_does_not_allow_additional_prose_or_duplicate_keys(workflow):
    for text in ("SCRIPT: " + script() + " extra", "Note: " + script(),
                 'SCRIPT: {"steps":[], "steps":[]}'):
        assert any(f["severity"] == "critical" for f in workflow.check_script(text))
        with pytest.raises(RuntimeError):
            workflow.insert()


def test_json_brackets_in_metadata_are_not_a_syntax_error(workflow):
    data = json.loads(script())
    data["meta"] = {"note": "unmatched ( in explanatory text"}
    assert not any(f["severity"] == "critical" for f in workflow.check_script(json.dumps(data)))


def test_malformed_action_types_and_nonfinite_fields_are_reported_without_crash(workflow):
    text = '{"steps":[{"title":"One","actions":[{"action": [], "name": 42}, {"action":"create_primitive", "name":"A", "location":[1e999,0,0]}]}]}'
    findings = workflow.check_script(text)
    messages = "\n".join(f["message"] for f in findings)
    assert "missing 'action'" in messages
    assert "must be a text name" in messages
    assert "location" in messages
    with pytest.raises(RuntimeError):
        workflow.insert()


def test_fenced_json_with_label_and_prose_is_extracted(workflow):
    text = "SCRIPT:\n```json\n" + script() + "\n```\nExplanation."
    findings = workflow.check_script(text)
    assert not any(f["severity"] == "critical" for f in findings)
    assert any("outside" in f["message"] for f in findings)
    assert workflow.insert()["steps"][0]["actions"][0]["name"] == "Seat"


def test_bare_fenced_json_and_raw_json_both_work(workflow):
    for text in ("```\n" + script() + "\n```", "```JSON\r\n" + script() + "\r\n```", script()):
        assert not any(f["severity"] == "critical" for f in workflow.check_script(text))
        workflow.insert()


def test_incomplete_multiple_or_wrong_language_fences_are_rejected(workflow):
    for text in ("```json\n" + script(),
                 "```json\n" + script() + "\n```\n```json\n" + script() + "\n```",
                 "```python\n" + script() + "\n```"):
        assert any(f["severity"] == "critical" for f in workflow.check_script(text))
        with pytest.raises(RuntimeError):
            workflow.insert()


def test_extra_text_with_no_fence_is_not_silently_discarded(workflow):
    assert any(f["severity"] == "critical" for f in workflow.check_script("Here is the script:\n" + script()))
