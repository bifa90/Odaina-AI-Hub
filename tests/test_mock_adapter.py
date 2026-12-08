"""Tests for the mock adapter — in-memory action semantics."""

from odaina_hub.adapters.mock_adapter import MockAdapter


def test_create_primitive_adds_to_scene():
    adapter = MockAdapter()
    result = adapter.execute(
        {
            "action": "create_primitive",
            "primitive": "cube",
            "name": "Seat",
            "location": [0, 0, 45],
            "size": [450, 450, 50],
        }
    )
    assert result == "Seat"
    assert "Seat" in adapter.scene
    assert adapter.scene["Seat"]["location"] == [0.0, 0.0, 45.0]


def test_assign_material_to_missing_object_skips():
    adapter = MockAdapter()
    result = adapter.execute(
        {"action": "assign_material", "object": "Ghost", "material": "Wood"}
    )
    assert result == "SKIP"


def test_assign_material_creates_material():
    adapter = MockAdapter()
    adapter.execute({"action": "create_primitive", "name": "Seat"})
    result = adapter.execute(
        {"action": "assign_material", "object": "Seat", "material": "Wood_Oak"}
    )
    assert result == "Wood_Oak"
    assert adapter.scene["Seat"]["material"] == "Wood_Oak"


def test_unknown_action_skips():
    adapter = MockAdapter()
    assert adapter.execute({"action": "nope"}).startswith("SKIP")


def test_set_transform_and_move():
    adapter = MockAdapter()
    adapter.execute({"action": "create_primitive", "name": "A", "location": [0, 0, 0]})
    adapter.execute({"action": "set_transform", "object": "A", "location": [10, 20, 30]})
    assert adapter.scene["A"]["location"] == [10.0, 20.0, 30.0]
    adapter.execute({"action": "move_object", "object": "A", "delta": [1, 2, 3]})
    assert adapter.scene["A"]["location"] == [11.0, 22.0, 33.0]


def test_delete_and_rename():
    adapter = MockAdapter()
    adapter.execute({"action": "create_primitive", "name": "A"})
    adapter.execute({"action": "rename", "object": "A", "name": "B"})
    assert "B" in adapter.scene and "A" not in adapter.scene
    adapter.execute({"action": "delete_object", "object": "B"})
    assert adapter.scene == {}


def test_boolean_requires_both_objects():
    adapter = MockAdapter()
    adapter.execute({"action": "create_primitive", "name": "Base"})
    result = adapter.execute(
        {"action": "boolean_operation", "object": "Base", "cutter": "Missing"}
    )
    assert result.startswith("SKIP")


def test_snapshot_shape():
    adapter = MockAdapter()
    snap = adapter.snapshot()
    assert snap["program"] == "Mock"
    assert "object_count" in snap


def test_inventory_shape_and_truncation():
    adapter = MockAdapter()
    for i in range(5):
        adapter.execute({"action": "create_primitive", "name": f"Obj_{i}"})
    inv = adapter.inventory(scope="scene", limit=3)
    assert inv["total"] == 5
    assert inv["returned"] == 3
    assert inv["truncated"] is True
    assert len(inv["objects"]) == 3
    summary = adapter.inventory(scope="scene", summary_only=True)
    assert summary["summary_only"] is True
    assert summary["by_type"]


def test_supported_actions_is_dict():
    adapter = MockAdapter()
    assert isinstance(adapter.supported_actions, dict)
    assert "create_primitive" in adapter.supported_actions
