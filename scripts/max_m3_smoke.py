"""Run an isolated M3 smoke test from 3ds Max's Run Script dialog."""

from __future__ import annotations

import json
import os
import sys
import traceback
import uuid
from pathlib import Path

from pymxs import runtime as rt


def main():
    src = str(Path(__file__).resolve().parent.parent / "src")
    sys.path.insert(0, src)
    created = []
    previous_selection = None
    outcome = ""
    try:
        previous_selection = list(rt.selection)
        from odaina_hub.adapters.max_adapter import MaxAdapter

        adapter = MaxAdapter()
        if adapter._mock:
            raise RuntimeError("pymxs was not detected; the real adapter is required.")
        prefix = "Odaina_M3_Test_" + uuid.uuid4().hex[:8]
        box_name = prefix + "_A"
        result = adapter.execute({
            "action": "create_primitive", "primitive": "box", "name": box_name,
            "size": [10, 10, 10], "location": [0, 0, 0],
        })
        box = rt.getNodeByName(box_name)
        if box is not None:
            created.append(box)
        if result != box_name or box is None:
            raise RuntimeError(f"Adapter did not create the expected test box: {result!r}")
        copy = rt.instance(box)
        created.append(copy)
        copy.name = prefix + "_B"
        copy.pos = rt.Point3(25, 0, 0)

        def position_diagnostics(node):
            position = node.pos
            world = node.transform.row4
            return {
                "node_pos": [float(position.x), float(position.y), float(position.z)],
                "world_matrix_position": [float(world.x), float(world.y), float(world.z)],
            }

        before_rotation = position_diagnostics(copy)
        result = adapter.execute({"action": "set_transform", "object": str(copy.name),
                                  "rotation": [0, 0, 1.5707963267948966]})
        if result != str(copy.name):
            raise RuntimeError(f"Adapter could not rotate the test instance: {result!r}")
        after_rotation = position_diagnostics(copy)
        before_world = before_rotation["world_matrix_position"]
        after_world = after_rotation["world_matrix_position"]
        if any(abs(before - after) > 0.001 for before, after in zip(before_world, after_world)):
            raise AssertionError(
                f"Rotation changed world position: before {before_world}, after {after_world}"
            )
        rt.select(rt.Array(*created))
        inventory = adapter.inventory(scope="selection", limit=300)
        if inventory["total"] != 2 or inventory["returned"] != 1:
            raise AssertionError(f"Expected two nodes grouped once: {inventory!r}")
        item = inventory["objects"][0]
        names = {entry["name"] for entry in item.get("instances", [])}
        if item["instance_count"] != 2 or names != {str(box.name), str(copy.name)}:
            raise AssertionError(f"Instance count or names are incorrect: {item!r}")
        rotated = next(entry for entry in item["instances"] if entry["name"] == str(copy.name))
        reported_position = rotated["transform"]["position"]
        if reported_position is None or any(
            abs(actual - reported) > 0.001
            for actual, reported in zip(after_world, reported_position)
        ):
            raise AssertionError(f"Inventory position does not match world position: {reported_position!r}")
        rotation = rotated["transform"]["rotation"]
        if rotation is None or abs(rotation[2] - 1.571) > 0.01:
            raise AssertionError(f"Expected a 90-degree Z rotation in radians: {rotation!r}")
        outcome = "PASS: real 3ds Max selection and instance inventory\n\n" + json.dumps(
            {"inventory": inventory, "position_diagnostics": {
                "before_rotation": before_rotation, "after_rotation": after_rotation,
            }}, ensure_ascii=False, indent=2
        )
    except Exception:
        outcome = "FAIL: 3ds Max M3 smoke test\n\n" + traceback.format_exc()
    finally:
        cleanup_errors = []
        for obj in reversed(created):
            try:
                rt.delete(obj)
            except Exception as exc:
                cleanup_errors.append(str(exc))
        if previous_selection is not None:
            try:
                rt.clearSelection()
                if previous_selection:
                    rt.select(rt.Array(*previous_selection))
            except Exception as exc:
                cleanup_errors.append(str(exc))
        if cleanup_errors:
            outcome = "FAIL: cleanup incomplete\n\n" + outcome
            outcome += "\n\nCleanup errors: " + "; ".join(cleanup_errors)
        if src in sys.path:
            sys.path.remove(src)
    output_path = os.environ.get("ODAINA_SMOKE_RESULT")
    if output_path:
        Path(output_path).write_text(outcome + "\n", encoding="utf-8")
        print(outcome)
    else:
        rt.messageBox(outcome, title="Odaina M3 Smoke Test")


main()
