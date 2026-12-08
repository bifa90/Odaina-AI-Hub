"""Tests for the 3ds Max adapter — exercised in Mock Mode (no 3ds Max)."""

from odaina_hub.adapters.max_adapter import MaxAdapter


def test_create_dummy_object_in_mock_mode():
    adapter = MaxAdapter(mock_mode=True)
    result = adapter.execute(
        {
            "action": "create_primitive",
            "primitive": "cube",
            "name": "Chair_Seat",
            "location": [0, 0, 45],
            "size": [450, 450, 50],
        }
    )
    assert result == "Chair_Seat"
    assert "Chair_Seat" in adapter._scene
    assert adapter._scene["Chair_Seat"]["location"] == [0.0, 0.0, 45.0]


def test_mock_mode_assign_material():
    adapter = MaxAdapter(mock_mode=True)
    adapter.execute({"action": "create_primitive", "name": "Seat"})
    result = adapter.execute(
        {"action": "assign_material", "object": "Seat", "material": "Wood_Oak"}
    )
    assert result == "Wood_Oak"
    assert adapter._scene["Seat"]["material"] == "Wood_Oak"


def test_mock_mode_unknown_action_skips():
    adapter = MaxAdapter(mock_mode=True)
    assert adapter.execute({"action": "nope"}).startswith("SKIP")


def test_adapter_metadata():
    adapter = MaxAdapter(mock_mode=True)
    assert adapter.name == "3ds Max"
    assert adapter.language == "maxscript"
    assert adapter.skill_dir == "skills/max"


def test_supported_actions_is_dict_and_populated():
    adapter = MaxAdapter(mock_mode=True)
    assert isinstance(adapter.supported_actions, dict)
    assert "create_primitive" in adapter.supported_actions
    assert "assign_material" in adapter.supported_actions
    assert "boolean_operation" in adapter.supported_actions


def test_snapshot_shape():
    adapter = MaxAdapter(mock_mode=True)
    snap = adapter.snapshot()
    assert snap["program"] == "3ds Max"
    assert snap["language"] == "maxscript"
    assert "object_count" in snap


def test_inventory_shape_and_truncation():
    adapter = MaxAdapter(mock_mode=True)
    for i in range(5):
        adapter.execute({"action": "create_primitive", "name": f"Obj_{i}"})
    inv = adapter.inventory(scope="scene", limit=3)
    assert inv["total"] == 5
    assert inv["returned"] == 3
    assert inv["truncated"] is True
    assert len(inv["objects"]) == 3
    obj = inv["objects"][0]
    assert set(obj) >= {"name", "class", "parent", "layer", "transform", "bbox", "material"}
    summary = adapter.inventory(scope="scene", summary_only=True)
    assert summary["summary_only"] is True
    assert summary["by_type"]


def test_install_hint_is_string():
    adapter = MaxAdapter(mock_mode=True)
    assert isinstance(adapter.install_hint(), str) and adapter.install_hint()


def test_validate_script_delegates_to_core():
    adapter = MaxAdapter(mock_mode=True)
    findings = adapter.validate_script('{"action": "teleport"}\n')
    assert isinstance(findings, list)
    assert any(f["severity"] == "critical" for f in findings)
