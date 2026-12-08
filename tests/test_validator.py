"""Tests for core.validator — severity-graded findings."""

from odaina_hub.adapters.mock_adapter import MockAdapter
from odaina_hub.core.validator import has_critical, validate_plan, validate_script


def test_clean_plan_has_no_critical():
    adapter = MockAdapter()
    plan = {
        "steps": [
            {
                "title": "S",
                "actions": [
                    {"action": "create_primitive", "name": "A"},
                    {"action": "assign_material", "object": "A", "material": "M"},
                ],
            }
        ]
    }
    findings = validate_plan(plan, adapter)
    assert not has_critical(findings)


def test_unknown_action_is_critical():
    adapter = MockAdapter()
    plan = {"steps": [{"title": "S", "actions": [{"action": "teleport", "object": "A"}]}]}
    findings = validate_plan(plan, adapter)
    assert has_critical(findings)
    assert any(f["severity"] == "critical" and "teleport" in f["message"] for f in findings)


def test_missing_required_param_is_critical():
    adapter = MockAdapter()
    plan = {"steps": [{"title": "S", "actions": [{"action": "assign_material", "object": "A"}]}]}
    findings = validate_plan(plan, adapter)
    assert has_critical(findings)
    assert any("material" in f["message"] for f in findings)


def test_script_unknown_action_reports_line():
    adapter = MockAdapter()
    code = '{"action": "create_primitive", "name": "A"}\n{"action": "teleport", "object": "A"}\n'
    findings = validate_script(code, adapter)
    critical = [f for f in findings if f["severity"] == "critical"]
    assert critical and critical[0]["line"] == 2


def test_script_deprecated_pattern_is_warning():
    adapter = MockAdapter()
    code = "add_modifier('bevel', object='A')\n"
    findings = validate_script(code, adapter)
    assert any(f["severity"] == "warning" for f in findings)
    assert not has_critical(findings)


def test_script_unbalanced_brackets_is_critical():
    adapter = MockAdapter()
    findings = validate_script("x = (1 + 2\n", adapter)
    assert has_critical(findings)


def test_adapter_validate_script_delegates():
    adapter = MockAdapter()
    findings = adapter.validate_script('{"action": "teleport"}\n')
    assert isinstance(findings, list)
    assert has_critical(findings)
