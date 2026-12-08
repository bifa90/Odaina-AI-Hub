"""MaxAdapter — 3ds Max (MAXScript) adapter.

Ports the original single-program tool's actions to the BaseAdapter
interface. When pymxs is unavailable (CI, demos, tests) the adapter runs in
Mock Mode: handlers operate on an in-memory scene so a dummy object can be
created without opening 3ds Max. Use mock_mode=False to require the real
runtime and fail instead of silently falling back.
"""

from __future__ import annotations

import math

from ..base import BaseAdapter
from .geometry import GeometryMixin
from .materials import MaterialMixin
from .mock import MockMixin
from .modifiers import ModifierMixin
from .organize import OrganizeMixin
from .validation import validate_material_actions


def _detect_rt():
    try:
        from pymxs import runtime as rt

        return rt
    except Exception:
        return None


class MaxAdapter(
    GeometryMixin, ModifierMixin, MaterialMixin, OrganizeMixin, MockMixin, BaseAdapter
):
    """3ds Max adapter (real pymxs handlers, with a Mock Mode fallback)."""

    name = "3ds Max"
    language = "maxscript"
    skill_dir = "skills/max"

    def __init__(self, mock_mode=None):
        self._scene: dict[str, dict] = {}
        self._materials: dict[str, dict] = {}
        rt = _detect_rt()
        if mock_mode is False and rt is None:
            raise RuntimeError(
                "3ds Max runtime is unavailable; real execution requires pymxs inside "
                "3ds Max. Run the Max bootstrap inside 3ds Max and retry."
            )
        self._mock = bool(mock_mode) or rt is None
        self._rt = None if self._mock else rt
        super().__init__()

    # -- registration -------------------------------------------------------
    def _register_actions(self):
        r = self.registry
        # (action, required, real_attr, mock_attr)
        table = [
            ("create_primitive", ["name"], "create_primitive", "_mock_create_primitive"),
            ("create_extended_primitive", ["name"], "create_extended_primitive", "_mock_create_extended_primitive"),
            ("create_spline", ["name"], "create_spline", "_mock_create_spline"),
            ("set_transform", ["object"], "set_transform", "_mock_set_transform"),
            ("move_object", ["object"], "move_object", "_mock_move_object"),
            ("rotate_object", ["object"], "rotate_object", "_mock_rotate_object"),
            ("scale_object", ["object"], "scale_object", "_mock_scale_object"),
            ("set_dimensions", ["object"], "set_dimensions", "_mock_set_dimensions"),
            ("align_objects", ["object", "target"], "align_objects", None),
            ("mirror_object", ["object"], "mirror_object", None),
            ("freeze_transform", ["object"], "freeze_transform", None),
            ("add_modifier", ["object", "modifier"], "add_modifier", "_mock_add_modifier"),
            ("remove_modifier", ["object"], "remove_modifier", None),
            ("apply_modifier", ["object"], "apply_modifier", None),
            ("collapse_stack", ["object"], "collapse_stack", None),
            ("boolean_operation", ["object", "cutter"], "boolean_operation", "_mock_boolean_operation"),
            ("create_array_linear", ["object"], "create_array_linear", None),
            ("create_array_radial", ["object"], "create_array_radial", None),
            ("create_material", ["material"], "create_material", "_mock_create_material"),
            ("assign_material", ["object", "material"], "assign_material", "_mock_assign_material"),
            ("set_material_property", ["material", "property"], "set_material_property", "_mock_set_material_property"),
            ("create_light", ["name"], "create_light", "_mock_create_light"),
            ("set_light_property", ["object"], "set_light_property", None),
            ("create_camera", ["name"], "create_camera", "_mock_create_camera"),
            ("set_camera_fov", ["object"], "set_camera_fov", None),
            ("set_active_camera", ["object"], "set_active_camera", None),
            ("create_group", ["objects"], "create_group", "_mock_create_group"),
            ("ungroup", ["object"], "ungroup", None),
            ("create_layer", ["name"], "create_layer", None),
            ("move_to_layer", ["object", "layer"], "move_to_layer", None),
            ("set_layer_visibility", ["layer"], "set_layer_visibility", None),
            ("select_objects", [], "select_objects", "_mock_select_objects"),
            ("select_by_type", [], "select_by_type", None),
            ("deselect_all", [], "deselect_all", "_mock_deselect_all"),
            ("rename", ["object", "name"], "rename", "_mock_rename"),
            ("delete_object", ["object"], "delete_object", "_mock_delete_object"),
            ("duplicate_object", ["object"], "duplicate_object", "_mock_duplicate_object"),
            ("set_visibility", ["object"], "set_visibility", None),
            ("set_wirecolor", ["object"], "set_wirecolor", None),
            ("set_keyframe", ["object"], "set_keyframe", None),
            ("set_time_range", [], "set_time_range", None),
            ("set_current_time", [], "set_current_time", None),
            ("set_render_engine", [], "set_render_engine", None),
            ("set_render_resolution", [], "set_render_resolution", None),
            ("set_render_output", [], "set_render_output", None),
            ("render_frame", [], "render_frame", None),
            ("import_file", ["path"], "import_file", None),
            ("export_file", ["path"], "export_file", None),
            ("save_scene", ["path"], "save_scene", None),
            ("merge_scene", ["path"], "merge_scene", None),
            ("set_world_background", [], "set_world_background", None),
            ("clear_scene", [], "clear_scene", None),
        ]
        for action, required, real_attr, mock_attr in table:
            attr = mock_attr if self._mock else real_attr
            handler = getattr(self, attr, None) if attr else None
            if handler is not None:
                r.register(action, required=required)(handler)

    # -- BaseAdapter API ----------------------------------------------------
    def validate_plan_actions(self, plan):
        """Report known Max-specific parameter mismatches."""
        return validate_material_actions(plan)

    def snapshot(self) -> dict:
        if self._mock:
            return {
                "program": self.name,
                "language": self.language,
                "version": "0.0-mock",
                "units": "generic",
                "render_engine": "none",
                "object_count": len(self._scene),
                "material_count": len(self._materials),
                "object_types": sorted({o.get("class", "?") for o in self._scene.values()}),
            }
        rt = self._rt
        try:
            ver = rt.maxVersion()
            version = f"{ver[0]}.{ver[1]}"
        except Exception:
            version = "unknown"
        try:
            units = str(rt.unitsType)
        except Exception:
            units = "unknown"
        try:
            engine = str(rt.renderers.current)
        except Exception:
            engine = "unknown"
        try:
            objects = list(rt.objects)
            types = sorted({str(rt.classOf(o)) for o in objects})
            count = len(objects)
        except Exception:
            types, count = [], 0
        return {
            "program": self.name,
            "language": self.language,
            "version": version,
            "units": units,
            "render_engine": engine,
            "object_count": count,
            "object_types": types,
        }

    def install_hint(self) -> str:
        return (
            "3ds Max: run the bundled max_bootstrap macro (or install.ms) to copy "
            "the runner into #userScripts and register the 'Odaina AI Hub' button "
            "under Customize > Customize User Interface > Toolbars."
        )

    def inventory(self, scope="selection", limit=300, max_depth=5, summary_only=False):
        if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= 300:
            raise ValueError(
                f"Inventory limit {limit!r} is invalid; expected 1–300 objects. "
                "Choose a limit within that range."
            )
        if scope not in ("selection", "scene") and not (
            isinstance(scope, str) and scope.startswith("layer:") and scope[6:]
        ):
            raise ValueError(
                f"Inventory scope {scope!r} is invalid; expected selection, scene or "
                "layer:<name>. Choose an explicit scope."
            )
        if self._mock and scope != "scene":
            raise ValueError(
                f"Mock inventory cannot inspect {scope!r}; expected scene scope. "
                "Use scope='scene' or run in 3ds Max."
            )
        if self._mock:
            return self._mock_inventory(scope, limit, summary_only)
        rt = self._rt
        try:
            if scope == "selection":
                nodes = list(rt.selection)
            elif isinstance(scope, str) and scope.startswith("layer:"):
                layer = rt.LayerManager.getLayerFromName(scope.split(":", 1)[1])
                if layer is None:
                    raise ValueError("Layer does not exist")
                from pymxs import byref

                success, layer_nodes = layer.nodes(byref(None))
                if not success:
                    raise RuntimeError("Layer node query failed")
                nodes = list(layer_nodes) if layer_nodes is not None else []
            else:
                nodes = list(rt.objects)
        except Exception as exc:
            raise RuntimeError(
                f"Could not read inventory scope {scope!r}; expected accessible scene nodes. "
                "Check the scope and 3ds Max scene, then retry."
            ) from exc
        total = len(nodes)
        if summary_only:
            by_type: dict[str, int] = {}
            for o in nodes:
                cls = str(rt.classOf(o))
                by_type[cls] = by_type.get(cls, 0) + 1
            return {
                "scope": scope, "summary_only": True, "total": total,
                "by_type": by_type, "truncated": total > limit, "objects": [],
            }
        items = self._group_instances(rt, nodes[:limit])
        return {
            "scope": scope, "summary_only": False, "total": total,
            "returned": len(items), "truncated": total > limit, "objects": items,
        }

    # -- inventory internals --------------------------------------------------
    def _group_instances(self, rt, nodes):
        """Group shared-base instances within the inspected scope and limit."""
        groups = []
        for node in nodes:
            match = None
            for representative, item in groups:
                try:
                    same = rt.areNodesInstances(representative, node)
                except Exception as exc:
                    raise RuntimeError(
                        "Could not identify scene instances; expected areNodesInstances "
                        "to work. Check the 3ds Max runtime and retry."
                    ) from exc
                if same:
                    match = item
                    break
            description = self._describe_node(rt, node)
            if match is None:
                groups.append((node, description))
                continue
            if "instances" not in match:
                match["instances"] = [{"name": match["name"], "transform": match["transform"]}]
            match["instances"].append({"name": description["name"], "transform": description["transform"]})
            match["instance_count"] += 1
            match["is_instance"] = True
        return [item for _, item in groups]

    @staticmethod
    def _r3(values):
        return [round(float(v), 3) for v in values]

    def _describe_node(self, rt, obj):
        def _name(node):
            try:
                return str(node.name) if node is not None else None
            except Exception:
                return None

        try:
            pos = self._r3([obj.pos.x, obj.pos.y, obj.pos.z])
        except Exception:
            pos = None
        try:
            euler = rt.quatToEuler(obj.rotation)
            rot = self._r3([math.radians(euler.x), math.radians(euler.y), math.radians(euler.z)])
        except Exception:
            rot = None
        try:
            scl = self._r3([obj.scale.x, obj.scale.y, obj.scale.z])
        except Exception:
            scl = None
        try:
            bb_min, bb_max = rt.NodeGetBoundingBox(obj, rt.Matrix3(1))
            bbox = {
                "min": self._r3([bb_min.x, bb_min.y, bb_min.z]),
                "max": self._r3([bb_max.x, bb_max.y, bb_max.z]),
                "size": self._r3([
                    abs(bb_max.x - bb_min.x), abs(bb_max.y - bb_min.y), abs(bb_max.z - bb_min.z)
                ]),
            }
        except Exception:
            bbox = None
        try:
            material = str(obj.material.name) if obj.material is not None else None
        except Exception:
            material = None
        try:
            is_instance = bool(obj.isInstance or obj.isLinked)
        except Exception:
            is_instance = False
        try:
            layer = str(obj.layer.name)
        except Exception:
            layer = None
        return {
            "name": _name(obj),
            "class": str(rt.classOf(obj)),
            "parent": _name(obj.parent),
            "layer": layer,
            "transform": {"position": pos, "rotation": rot, "scale": scl},
            "bbox": bbox,
            "material": material,
            "is_instance": is_instance,
            "instance_count": 1,
        }

    def _mock_inventory(self, scope, limit, summary_only):
        objects = list(self._scene.values())
        if summary_only:
            by_type: dict[str, int] = {}
            for obj in objects:
                by_type[obj.get("class", "?")] = by_type.get(obj.get("class", "?"), 0) + 1
            return {
                "scope": scope, "summary_only": True, "total": len(objects),
                "by_type": by_type, "truncated": len(objects) > limit, "objects": [],
            }
        items = []
        for obj in objects[:limit]:
            items.append(
                {
                    "name": obj["name"],
                    "class": obj.get("class", "?"),
                    "parent": obj.get("parent"),
                    "layer": obj.get("layer", "Default"),
                    "transform": {
                        "position": self._r3(obj.get("location", [0, 0, 0])),
                        "rotation": self._r3(obj.get("rotation", [0, 0, 0])),
                        "scale": self._r3(obj.get("scale", [1, 1, 1])),
                    },
                    "bbox": obj.get("bbox"),
                    "material": obj.get("material"),
                    "is_instance": False,
                    "instance_count": 1,
                }
            )
        return {
            "scope": scope, "summary_only": False, "total": len(objects),
            "returned": len(items), "truncated": len(objects) > limit, "objects": items,
        }
