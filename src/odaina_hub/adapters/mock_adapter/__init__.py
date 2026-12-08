"""MockAdapter — an in-memory fake of a host program, for tests and demos.

Mirrors the action semantics of the original 3ds Max tool but operates on a
plain dict instead of a live scene, so the core can be tested without opening
3ds Max, Blender, or Photoshop.
"""

from __future__ import annotations

from ..base import BaseAdapter


class MockAdapter(BaseAdapter):
    """In-memory adapter used to test the core without a host program."""

    name = "Mock"
    language = "python"
    skill_dir = "skills/mock"

    def __init__(self) -> None:
        self.scene: dict[str, dict] = {}
        self.materials: dict[str, dict] = {}
        super().__init__()

    # -- action registration ------------------------------------------------
    def _register_actions(self) -> None:
        r = self.registry
        r.register("create_primitive", required=["name"])(self.create_primitive)
        r.register("create_extended_primitive", required=["name"])(self.create_extended_primitive)
        r.register("create_spline", required=["name"])(self.create_spline)
        r.register("set_transform", required=["object"])(self.set_transform)
        r.register("move_object", required=["object"])(self.move_object)
        r.register("rotate_object", required=["object"])(self.rotate_object)
        r.register("scale_object", required=["object"])(self.scale_object)
        r.register("set_dimensions", required=["object"])(self.set_dimensions)
        r.register("create_material", required=["material"])(self.create_material)
        r.register("assign_material", required=["object", "material"])(self.assign_material)
        r.register("set_material_property", required=["material", "property"])(
            self.set_material_property
        )
        r.register("delete_object", required=["object"])(self.delete_object)
        r.register("rename", required=["object", "name"])(self.rename)
        r.register("duplicate_object", required=["object"])(self.duplicate_object)
        r.register("select_objects")(self.select_objects)
        r.register("deselect_all")(self.deselect_all)
        r.register("create_group", required=["objects"])(self.create_group)
        r.register("boolean_operation", required=["object", "cutter"])(self.boolean_operation)
        r.register("add_modifier", required=["object", "modifier"])(self.add_modifier)
        r.register("create_light", required=["name"])(self.create_light)
        r.register("create_camera", required=["name"])(self.create_camera)

    # -- helpers ------------------------------------------------------------
    def _get(self, name):
        return self.scene.get(name)

    @staticmethod
    def _vec(value, default=(0.0, 0.0, 0.0)):
        if isinstance(value, (list, tuple)) and len(value) == 3:
            try:
                return [float(v) for v in value]
            except (TypeError, ValueError):
                return list(default)
        return list(default)

    # -- geometry -----------------------------------------------------------
    def create_primitive(self, a):
        name = a.get("name") or a.get("primitive", "Box")
        self.scene[name] = {
            "name": name,
            "class": a.get("primitive", "box"),
            "location": self._vec(a.get("location")),
            "size": self._vec(a.get("size"), (1, 1, 1)),
            "material": None,
        }
        return name

    def create_extended_primitive(self, a):
        name = a.get("name") or a.get("primitive", "Extended")
        self.scene[name] = {
            "name": name,
            "class": a.get("primitive", "extended"),
            "location": self._vec(a.get("location")),
            "material": None,
        }
        return name

    def create_spline(self, a):
        name = a.get("name") or a.get("kind", "Spline")
        self.scene[name] = {
            "name": name,
            "class": a.get("kind", "spline"),
            "location": self._vec(a.get("location")),
            "material": None,
        }
        return name

    # -- transform ----------------------------------------------------------
    def set_transform(self, a):
        obj = self._get(a.get("object"))
        if obj is None:
            return f"SKIP: '{a.get('object')}' missing"
        if "location" in a:
            obj["location"] = self._vec(a["location"])
        if "rotation" in a:
            obj["rotation"] = self._vec(a["rotation"])
        if "scale" in a:
            obj["scale"] = self._vec(a["scale"], (1, 1, 1))
        return obj["name"]

    def move_object(self, a):
        obj = self._get(a.get("object"))
        if obj is None:
            return "SKIP"
        d = self._vec(a.get("delta"))
        loc = obj.get("location", [0, 0, 0])
        obj["location"] = [loc[i] + d[i] for i in range(3)]
        return obj["name"]

    def rotate_object(self, a):
        obj = self._get(a.get("object"))
        if obj is None:
            return "SKIP"
        obj["rotation"] = self._vec(a.get("delta"))
        return obj["name"]

    def scale_object(self, a):
        obj = self._get(a.get("object"))
        if obj is None:
            return "SKIP"
        obj["scale"] = self._vec(a.get("scale"), (1, 1, 1))
        return obj["name"]

    def set_dimensions(self, a):
        obj = self._get(a.get("object"))
        if obj is None:
            return "SKIP"
        obj["size"] = self._vec(a.get("size") or a.get("dimensions"), (1, 1, 1))
        return obj["name"]

    # -- materials ----------------------------------------------------------
    def create_material(self, a):
        name = a.get("material") or a.get("name") or "Material"
        self.materials.setdefault(name, {"name": name, "type": a.get("type", "physical")})
        return name

    def assign_material(self, a):
        obj = self._get(a.get("object"))
        if obj is None:
            return "SKIP"
        mat = a.get("material")
        self.materials.setdefault(mat, {"name": mat, "type": "physical"})
        obj["material"] = mat
        return mat

    def set_material_property(self, a):
        mat = self.materials.get(a.get("material"))
        if mat is None:
            return "SKIP"
        mat[a.get("property")] = a.get("value")
        return "updated"

    # -- utilities ----------------------------------------------------------
    def delete_object(self, a):
        name = a.get("object")
        if name not in self.scene:
            return "SKIP"
        del self.scene[name]
        return "deleted"

    def rename(self, a):
        obj = self._get(a.get("object"))
        if obj is None:
            return "SKIP"
        new_name = a.get("name")
        del self.scene[obj["name"]]
        obj["name"] = new_name
        self.scene[new_name] = obj
        return new_name

    def duplicate_object(self, a):
        obj = self._get(a.get("object"))
        if obj is None:
            return "SKIP"
        new_name = a.get("name") or f"{obj['name']}_copy"
        clone = dict(obj)
        clone["name"] = new_name
        if "location" in a:
            clone["location"] = self._vec(a["location"])
        self.scene[new_name] = clone
        return new_name

    def select_objects(self, a):
        names = a.get("objects", [])
        if isinstance(names, str):
            names = [names]
        return f"selected {len(names)}"

    def deselect_all(self, a):
        return "cleared"

    def create_group(self, a):
        names = a.get("objects", [])
        objs = [self._get(n) for n in names if self._get(n) is not None]
        if not objs:
            return "SKIP"
        grp = a.get("name") or "Group"
        self.scene[grp] = {
            "name": grp,
            "class": "group",
            "members": [o["name"] for o in objs],
            "material": None,
        }
        return grp

    def boolean_operation(self, a):
        base = self._get(a.get("object"))
        cutter = self._get(a.get("cutter"))
        if base is None:
            return f"SKIP: base '{a.get('object')}' not found"
        if cutter is None:
            return f"SKIP: cutter '{a.get('cutter')}' not found"
        return "boolean done"

    def add_modifier(self, a):
        obj = self._get(a.get("object"))
        if obj is None:
            return "SKIP"
        obj.setdefault("modifiers", []).append(a.get("modifier"))
        return a.get("modifier")

    def create_light(self, a):
        name = a.get("name") or "Light"
        self.scene[name] = {
            "name": name,
            "class": "light",
            "location": self._vec(a.get("location"), (0, 0, 100)),
            "material": None,
        }
        return name

    def create_camera(self, a):
        name = a.get("name") or "Camera"
        self.scene[name] = {
            "name": name,
            "class": "camera",
            "location": self._vec(a.get("location"), (0, -200, 100)),
            "material": None,
        }
        return name

    # -- BaseAdapter API ----------------------------------------------------
    def snapshot(self) -> dict:
        return {
            "program": self.name,
            "language": self.language,
            "version": "0.0-mock",
            "units": "generic",
            "render_engine": "none",
            "object_count": len(self.scene),
            "material_count": len(self.materials),
            "object_types": sorted({o.get("class", "?") for o in self.scene.values()}),
        }

    def install_hint(self) -> str:
        return "Mock adapter: no installation required (in-memory only)."

    def inventory(self, scope="selection", limit=300, max_depth=5, summary_only=False):
        objects = list(self.scene.values())
        if summary_only:
            by_type: dict[str, int] = {}
            for obj in objects:
                by_type[obj.get("class", "?")] = by_type.get(obj.get("class", "?"), 0) + 1
            return {
                "scope": scope,
                "summary_only": True,
                "total": len(objects),
                "by_type": by_type,
                "truncated": len(objects) > limit,
                "objects": [],
            }
        truncated = len(objects) > limit
        items = []
        for obj in objects[:limit]:
            items.append(
                {
                    "name": obj["name"],
                    "class": obj.get("class", "?"),
                    "parent": obj.get("parent"),
                    "layer": obj.get("layer", "Default"),
                    "transform": {
                        "position": obj.get("location", [0, 0, 0]),
                        "rotation": obj.get("rotation", [0, 0, 0]),
                        "scale": obj.get("scale", [1, 1, 1]),
                    },
                    "bbox": obj.get("bbox"),
                    "material": obj.get("material"),
                    "is_instance": False,
                    "instance_count": 1,
                }
            )
        return {
            "scope": scope,
            "summary_only": False,
            "total": len(objects),
            "returned": len(items),
            "truncated": truncated,
            "objects": items,
        }
