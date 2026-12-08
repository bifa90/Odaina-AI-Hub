"""Validate known Standard/Physical material field mismatches."""

import json

from odaina_hub.adapters.max_adapter import MaxAdapter
from odaina_hub.core.report import ReportManager
from odaina_hub.core.workflow import Workflow


def test_standard_material_physical_fields_warn_without_blocking(tmp_path):
    adapter = MaxAdapter(mock_mode=True)
    report = ReportManager(reports_dir=tmp_path / "logs", stats_file=tmp_path / "stats.json")
    workflow = Workflow(adapter, report)
    script = json.dumps({"steps": [{"title": "Materials", "actions": [
        {"action": "create_material", "material": "Fabric", "type": "standard",
         "base_color": [0.18, 0.18, 0.18], "metallic": 0, "roughness": 0.85},
        {"action": "create_material", "material": "Wood", "type": "standard", "diffuse": [0.2, 0.1, 0.1]},
        {"action": "create_material", "material": "Metal", "type": "physical", "metallic": 0.8},
    ]}]})
    findings = workflow.check_script(script)
    warnings = [f for f in findings if f["severity"] == "warning"]
    assert len(warnings) == 1
    assert all(field in warnings[0]["message"] for field in ("base_color", "metallic", "roughness"))
    assert "diffuse" in warnings[0]["hint"]
    assert workflow.insert()["steps"][0]["actions"][0]["material"] == "Fabric"


def test_malformed_plan_does_not_break_max_warnings():
    adapter = MaxAdapter(mock_mode=True)
    assert adapter.validate_plan_actions({"steps": [None, {"actions": [None]}, {"actions": "bad"}]}) == []
