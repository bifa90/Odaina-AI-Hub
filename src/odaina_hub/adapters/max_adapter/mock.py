"""In-memory fallback handlers for Mock Mode (no 3ds Max required).

When pymxs is unavailable (CI, demos, tests), MaxAdapter registers these
``_mock_*`` handlers instead of the real pymxs ones, so a dummy object can be
created and the whole pipeline exercised without opening 3ds Max.
"""

from __future__ import annotations


class MockMixin:
    """Mock-mode handlers operating on self._scene / self._materials."""

    @staticmethod
    def _mvec(value, default=(0.0, 0.0, 0.0)):
        if isinstance(value, (list, tuple)) and len(value) == 3:
            try:
                return [float(v) for v in value]
            except (TypeError, ValueError):
                return list(default)
        return list(default)

    def _mget(self, name):
        return self._scene.get(name)

    # -- geometry -----------------------------------------------------------
    def _mock_create_primitive(self, a):
        name = a.get("name") or a.get("primitive", "Box")
        self._scene[name] = {
            "name": name, "class": a.get("primitive", "box"),
            "location": self._mvec(a.get("location")),
            "size": self._mvec(a.get("size"), (1, 1, 1)), "material": None,
        }
        return name

    def _mock_create_extended_primitive(self, a):
        name = a.get("name") or a.get("primitive", "Extended")
        self._scene[name] = {
            "name": name, "class": a.get("primitive", "extended"),
            "location": self._mvec(a.get("location")), "material": None,
        }
        return name

    def _mock_create_spline(self, a):
        name = a.get("name") or a.get("kind", "Spline")
        self._scene[name] = {
            "name": name, "class": a.get("kind", "spline"),
            "location": self._mvec(a.get("location")), "material": None,
        }
        return name

    # -- transform ----------------------------------------------------------
    def _mock_set_transform(self, a):
        obj = self._mget(a.get("object"))
        if obj is None:
            return f"SKIP: '{a.get('object')}' missing"
        if "location" in a:
            obj["location"] = self._mvec(a["location"])
        if "rotation" in a:
            obj["rotation"] = self._mvec(a["rotation"])
        if "scale" in a:
            obj["scale"] = self._mvec(a["scale"], (1, 1, 1))
        return obj["name"]

    def _mock_move_object(self, a):
        obj = self._mget(a.get("object"))
        if obj is None:
            return "SKIP"
        d = self._mvec(a.get("delta"))
        loc = obj.get("location", [0, 0, 0])
        obj["location"] = [loc[i] + d[i] for i in range(3)]
        return obj["name"]

    def _mock_rotate_object(self, a):
        obj = self._mget(a.get("object"))
        if obj is None:
            return "SKIP"
        obj["rotation"] = self._mvec(a.get("delta"))
        return obj["name"]

    def _mock_scale_object(self, a):
        obj = self._mget(a.get("object"))
        if obj is None:
            return "SKIP"
        obj["scale"] = self._mvec(a.get("scale"), (1, 1, 1))
        return obj["name"]

    def _mock_set_dimensions(self, a):
        obj = self._mget(a.get("object"))
        if obj is None:
            return "SKIP"
        obj["size"] = self._mvec(a.get("size") or a.get("dimensions"), (1, 1, 1))
        return obj["name"]

    # -- modifiers / booleans -----------------------------------------------
    def _mock_add_modifier(self, a):
        obj = self._mget(a.get("object"))
        if obj is None:
            return "SKIP"
        obj.setdefault("modifiers", []).append(a.get("modifier"))
        return a.get("modifier")

    def _mock_boolean_operation(self, a):
        base = self._mget(a.get("object"))
        cutter = self._mget(a.get("cutter"))
        if base is None:
            return f"SKIP: base '{a.get('object')}' not found"
        if cutter is None:
            return f"SKIP: cutter '{a.get('cutter')}' not found"
        return "boolean done"

    # -- materials ----------------------------------------------------------
    def _mock_create_material(self, a):
        name = a.get("material") or a.get("name") or "Material"
        self._materials.setdefault(name, {"name": name, "type": a.get("type", "physical")})
        return name

    def _mock_assign_material(self, a):
        obj = self._mget(a.get("object"))
        if obj is None:
            return "SKIP"
        mat = a.get("material")
        self._materials.setdefault(mat, {"name": mat, "type": "physical"})
        obj["material"] = mat
        return mat

    def _mock_set_material_property(self, a):
        mat = self._materials.get(a.get("material"))
        if mat is None:
            return "SKIP"
        mat[a.get("property")] = a.get("value")
        return "updated"

    # -- lights / cameras ---------------------------------------------------
    def _mock_create_light(self, a):
        name = a.get("name") or "Light"
        self._scene[name] = {
            "name": name, "class": "light",
            "location": self._mvec(a.get("location"), (0, 0, 100)), "material": None,
        }
        return name

    def _mock_create_camera(self, a):
        name = a.get("name") or "Camera"
        self._scene[name] = {
            "name": name, "class": "camera",
            "location": self._mvec(a.get("location"), (0, -200, 100)), "material": None,
        }
        return name

    # -- organize / utilities -----------------------------------------------
    def _mock_create_group(self, a):
        names = a.get("objects", [])
        objs = [self._mget(n) for n in names if self._mget(n) is not None]
        if not objs:
            return "SKIP"
        grp = a.get("name") or "Group"
        self._scene[grp] = {
            "name": grp, "class": "group",
            "members": [o["name"] for o in objs], "material": None,
        }
        return grp

    def _mock_select_objects(self, a):
        names = a.get("objects", [])
        if isinstance(names, str):
            names = [names]
        return f"selected {len(names)}"

    def _mock_deselect_all(self, a):
        return "cleared"

    def _mock_rename(self, a):
        obj = self._mget(a.get("object"))
        if obj is None:
            return "SKIP"
        new_name = a.get("name")
        del self._scene[obj["name"]]
        obj["name"] = new_name
        self._scene[new_name] = obj
        return new_name

    def _mock_delete_object(self, a):
        name = a.get("object")
        if name not in self._scene:
            return "SKIP"
        del self._scene[name]
        return "deleted"

    def _mock_duplicate_object(self, a):
        obj = self._mget(a.get("object"))
        if obj is None:
            return "SKIP"
        new_name = a.get("name") or f"{obj['name']}_copy"
        clone = dict(obj)
        clone["name"] = new_name
        if "location" in a:
            clone["location"] = self._mvec(a["location"])
        self._scene[new_name] = clone
        return new_name
