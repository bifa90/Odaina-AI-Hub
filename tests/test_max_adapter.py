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


def test_inventory_rejects_excess_and_invalid_scope():
    import pytest

    adapter = MaxAdapter(mock_mode=True)
    for limit in (301, 0, -1, True):
        with pytest.raises(ValueError, match="1–300"):
            adapter.inventory(scope="scene", limit=limit)
    with pytest.raises(ValueError, match="scope"):
        adapter.inventory(scope="typo")
    with pytest.raises(ValueError, match="Mock inventory"):
        adapter.inventory(scope="selection")


def test_boolean_refuses_unsafe_existing_node_names():
    from types import SimpleNamespace
    from odaina_hub.adapters.max_adapter.modifiers import ModifierMixin

    names = {'base"; malicious()': SimpleNamespace(name='base"; malicious()'),
             "cutter": SimpleNamespace(name="cutter")}
    runtime = SimpleNamespace(getNodeByName=names.get)
    handler = ModifierMixin()
    handler._rt = runtime
    result = handler.boolean_operation({"object": 'base"; malicious()', "cutter": "cutter"})
    assert result.startswith("SKIP:")
    assert "unsafe characters" in result


def test_mock_inventory_rounds_transforms():
    adapter = MaxAdapter(mock_mode=True)
    adapter.execute({"action": "create_primitive", "name": "Box", "location": [1.23456, 2, 3]})
    obj = adapter.inventory(scope="scene")["objects"][0]
    assert obj["transform"]["position"] == [1.235, 2.0, 3.0]


def test_real_inventory_does_not_hide_read_errors(monkeypatch):
    import pytest
    from odaina_hub.adapters import max_adapter

    class BrokenRuntime:
        @property
        def objects(self):
            raise RuntimeError("scene is unavailable")

    monkeypatch.setattr(max_adapter, "_detect_rt", lambda: BrokenRuntime())
    adapter = MaxAdapter()
    with pytest.raises(RuntimeError, match="Could not read inventory scope"):
        adapter.inventory(scope="scene")


def test_inventory_groups_only_shared_base_instances(monkeypatch):
    from types import SimpleNamespace
    from odaina_hub.adapters import max_adapter

    nodes = [SimpleNamespace(name="A", base=1, x=1),
             SimpleNamespace(name="B", base=1, x=2),
             SimpleNamespace(name="C", base=2, x=3)]
    rt = SimpleNamespace(objects=nodes, areNodesInstances=lambda a, b: a.base == b.base)
    monkeypatch.setattr(max_adapter, "_detect_rt", lambda: rt)
    adapter = MaxAdapter()
    monkeypatch.setattr(adapter, "_describe_node", lambda rt, node: {
        "name": node.name, "transform": {"position": [node.x, 0, 0]},
        "is_instance": False, "instance_count": 1,
    })
    result = adapter.inventory(scope="scene", limit=3)
    assert result["total"] == 3
    assert result["returned"] == 2
    assert result["objects"][0]["instance_count"] == 2
    assert [item["name"] for item in result["objects"][0]["instances"]] == ["A", "B"]
    assert result["objects"][0]["instances"][1]["transform"]["position"] == [2, 0, 0]
    assert result["objects"][1]["instance_count"] == 1
    assert adapter.inventory(scope="scene", limit=2)["truncated"] is True


def test_inventory_fails_closed_when_instance_check_fails(monkeypatch):
    import pytest
    from types import SimpleNamespace
    from odaina_hub.adapters import max_adapter

    rt = SimpleNamespace(objects=[object(), object()])
    monkeypatch.setattr(max_adapter, "_detect_rt", lambda: rt)
    adapter = MaxAdapter()
    monkeypatch.setattr(adapter, "_describe_node", lambda rt, node: {"name": "A"})
    with pytest.raises(RuntimeError, match="Could not identify scene instances"):
        adapter.inventory(scope="scene")


def test_real_layer_inventory_uses_byref_query(monkeypatch):
    import sys
    from types import SimpleNamespace
    from odaina_hub.adapters import max_adapter

    calls = []
    node = SimpleNamespace(name="Box")
    layer = SimpleNamespace(nodes=lambda ref: (calls.append(ref) or (True, [node])))
    rt = SimpleNamespace(LayerManager=SimpleNamespace(getLayerFromName=lambda name: layer))
    monkeypatch.setitem(sys.modules, "pymxs", SimpleNamespace(byref=lambda value: "reference"))
    monkeypatch.setattr(max_adapter, "_detect_rt", lambda: rt)
    adapter = MaxAdapter()
    monkeypatch.setattr(adapter, "_describe_node", lambda rt, obj: {"name": obj.name})
    result = adapter.inventory(scope="layer:Walls")
    assert calls == ["reference"]
    assert result["total"] == 1
    assert result["objects"][0]["name"] == "Box"


def test_missing_layer_is_not_reported_as_empty(monkeypatch):
    import pytest
    from types import SimpleNamespace
    from odaina_hub.adapters import max_adapter

    rt = SimpleNamespace(LayerManager=SimpleNamespace(getLayerFromName=lambda name: None))
    monkeypatch.setattr(max_adapter, "_detect_rt", lambda: rt)
    with pytest.raises(RuntimeError, match="Could not read inventory scope"):
        MaxAdapter().inventory(scope="layer:missing")


def test_real_unknown_primitive_does_not_create_a_box(monkeypatch):
    from types import SimpleNamespace
    from odaina_hub.adapters import max_adapter

    calls = []
    rt = SimpleNamespace(
        Point3=lambda x, y, z: (x, y, z),
        Box=lambda **kwargs: calls.append(kwargs),
    )
    monkeypatch.setattr(max_adapter, "_detect_rt", lambda: rt)
    adapter = MaxAdapter()
    result = adapter.execute({"action": "create_primitive", "primitive": "typo", "name": "Test"})
    assert result.startswith("SKIP: unsupported primitive")
    assert calls == []


def test_inventory_converts_quaternion_to_euler_radians():
    from types import SimpleNamespace

    vector = SimpleNamespace(x=1.12345, y=2, z=3)
    node = SimpleNamespace(name="Box", pos=vector, rotation=object(), scale=vector,
                           parent=None, material=None, layer=SimpleNamespace(name="0"))
    rt = SimpleNamespace(quatToEuler=lambda q: SimpleNamespace(x=90, y=0, z=180),
                         classOf=lambda node: "Box")
    result = MaxAdapter(mock_mode=True)._describe_node(rt, node)
    assert result["transform"]["rotation"] == [1.571, 0.0, 3.142]
    assert result["transform"]["position"] == [1.123, 2.0, 3.0]


def test_inventory_does_not_invent_unreadable_transforms():
    from types import SimpleNamespace

    node = SimpleNamespace(name="Box", parent=None, material=None, layer=None)
    rt = SimpleNamespace(classOf=lambda node: "Box")
    result = MaxAdapter(mock_mode=True)._describe_node(rt, node)
    assert result["transform"] == {"position": None, "rotation": None, "scale": None}


def test_set_transform_restores_position_after_rotation():
    from types import SimpleNamespace
    from odaina_hub.adapters.max_adapter.geometry import GeometryMixin

    def point(x, y, z):
        return SimpleNamespace(x=x, y=y, z=z)

    class Node:
        name = "Box"
        pos = point(25, 0, 0)

        @property
        def rotation(self):
            return None

        @rotation.setter
        def rotation(self, value):
            self.pos = point(0, -25, 0)

    node = Node()
    rt = SimpleNamespace(getNodeByName=lambda name: node, Point3=point,
                         radToDeg=lambda value: value, EulerAngles=lambda *args: args)
    adapter = GeometryMixin()
    adapter._rt = rt
    assert adapter.set_transform({"object": "Box", "rotation": [0, 0, 1]}) == "Box"
    assert (node.pos.x, node.pos.y, node.pos.z) == (25, 0, 0)
    adapter.set_transform({"object": "Box", "rotation": [0, 0, 1], "location": [4, 5, 6]})
    assert (node.pos.x, node.pos.y, node.pos.z) == (4, 5, 6)
    adapter.rotate_object({"object": "Box", "delta": [0, 0, 1]})
    assert (node.pos.x, node.pos.y, node.pos.z) == (4, 5, 6)


def test_explicit_real_mode_fails_without_runtime(monkeypatch):
    import pytest
    from odaina_hub.adapters import max_adapter

    monkeypatch.setattr(max_adapter, "_detect_rt", lambda: None)
    with pytest.raises(RuntimeError, match="real execution requires pymxs"):
        MaxAdapter(mock_mode=False)
    assert MaxAdapter(mock_mode=True)._mock
    assert MaxAdapter()._mock  # Legacy automatic fallback remains available.


def test_explicit_real_mode_uses_detected_runtime(monkeypatch):
    from odaina_hub.adapters import max_adapter

    runtime = object()
    monkeypatch.setattr(max_adapter, "_detect_rt", lambda: runtime)
    adapter = MaxAdapter(mock_mode=False)
    assert not adapter._mock
    assert adapter._rt is runtime
