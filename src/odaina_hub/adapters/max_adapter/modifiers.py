"""Modifiers, booleans and arrays (ported from the original 3ds Max tool)."""

from __future__ import annotations

import math
import re

from . import helpers as h

MODIFIER_MAP = {
    "bend": "Bend", "twist": "Twist", "taper": "Taper", "skew": "Skew",
    "stretch": "Stretch", "squeeze": "Squeeze", "noise": "Noise", "wave": "Wave",
    "ripple": "Ripple", "displace": "Displace", "push": "Push", "relax": "Relax",
    "spherify": "Spherify", "lattice": "Lattice", "turbosmooth": "TurboSmooth",
    "subsurf": "TurboSmooth", "meshsmooth": "MeshSmooth", "smooth": "Smooth",
    "tessellate": "Tessellate", "shell": "Shell", "solidify": "Shell",
    "symmetry": "Symmetry", "mirror": "Mirror", "sweep": "Sweep", "lathe": "Lathe",
    "extrude": "Extrude", "slice": "Slice", "cap": "Cap",
    "path_deform": "PathDeform", "surf_deform": "SurfDeform",
    "edit_poly": "Edit_Poly", "edit_mesh": "Edit_Mesh", "edit_normals": "Edit_Normals",
    "prooptimizer": "ProOptimizer", "uvw_map": "UVWMap", "unwrap": "Unwrap_UVW",
    "uvw_xform": "UVW_Xform", "ffd_box": "FFDBox", "ffd_cyl": "FFDCyl",
    "ffd_2x2x2": "FFD_2x2x2", "ffd_3x3x3": "FFD_3x3x3", "ffd_4x4x4": "FFD_4x4x4",
    "hair": "HairMod", "cloth": "ClothModifier", "flex": "Flex", "skin": "Skin",
    "morpher": "Morpher", "normal": "Normal",
}


class ModifierMixin:
    """Real (pymxs) modifier / boolean / array handlers. Requires self._rt."""

    def add_modifier(self, a):
        rt = self._rt
        obj = h.get_object(rt, a.get("object"))
        if obj is None:
            return "SKIP"
        kind = str(a.get("modifier", "")).lower().strip()
        if kind == "bevel":
            if not h.is_spline(rt, obj):
                cls = str(rt.classOf(obj))
                return (
                    f"SKIP: 'bevel' works only on splines. Object '{obj.name}' is {cls}. "
                    "For beveled boxes, use 'create_extended_primitive' with 'chamfer_box'."
                )
            try:
                mod = rt.Bevel()
                rt.addModifier(obj, mod)
                for k, v in a.items():
                    if k in ("action", "object", "modifier"):
                        continue
                    try:
                        setattr(mod, k, v)
                    except Exception:
                        pass
                return mod.name
            except Exception as e:
                return f"SKIP: {e}"
        if kind == "chamfer":
            return (
                "SKIP: 'chamfer' is not supported by this adapter. "
                "Use 'create_extended_primitive' with 'chamfer_box' or 'chamfer_cylinder'."
            )
        max_name = MODIFIER_MAP.get(kind)
        if max_name is None:
            return f"SKIP: '{kind}' unknown"
        mod_class = getattr(rt, max_name, None)
        if mod_class is None:
            return f"SKIP: {max_name} unavailable in this 3ds Max version"
        try:
            mod = mod_class()
            rt.addModifier(obj, mod)
            for k, v in a.items():
                if k in ("action", "object", "modifier"):
                    continue
                try:
                    setattr(mod, k, v)
                except Exception:
                    pass
            return mod.name
        except Exception as e:
            return f"SKIP: {e}"

    def remove_modifier(self, a):
        rt = self._rt
        obj = h.get_object(rt, a.get("object"))
        if obj is None:
            return "SKIP"
        mod_name = str(a.get("modifier") or "")
        for m in obj.modifiers:
            if m.name == mod_name:
                rt.deleteModifier(obj, m)
                return "removed"
        return "SKIP: modifier not found"

    def apply_modifier(self, a):
        rt = self._rt
        obj = h.get_object(rt, a.get("object"))
        if obj is None:
            return "SKIP"
        rt.convertToPoly(obj)
        return "applied"

    def collapse_stack(self, a):
        rt = self._rt
        obj = h.get_object(rt, a.get("object"))
        if obj is None:
            return "SKIP"
        rt.collapseStack(obj)
        return "collapsed"

    def boolean_operation(self, a):
        rt = self._rt
        base = h.get_object(rt, a.get("object"))
        cutter = h.get_object(rt, a.get("cutter"))
        if base is None:
            return f"SKIP: base '{a.get('object')}' not found"
        if cutter is None:
            return f"SKIP: cutter '{a.get('cutter')}' not found"
        op = str(a.get("operation", "union")).lower()
        op_code = {"union": 0, "subtract": 1, "intersect": 2, "merge": 3}.get(op, 0)
        base_name = str(base.name)
        cutter_name = str(cutter.name)
        if any(not re.fullmatch(r"[A-Za-z0-9_ .-]+", name) for name in (base_name, cutter_name)):
            return (
                "SKIP: Boolean operand name contains unsafe characters; expected ASCII "
                "letters, digits, spaces, underscores, dots or hyphens. Rename the operands."
            )
        try:
            script = (
                "(\n"
                f'    local __b = getNodeByName "{base_name}"\n'
                f'    local __c = getNodeByName "{cutter_name}"\n'
                "    if __b != undefined and __c != undefined then (\n"
                "        local __pb = ProBoolean()\n"
                "        addModifier __b __pb\n"
                f"        __pb.operation = {op_code}\n"
                "        __pb.addObject = __c\n"
                '        "OK"\n'
                '    ) else "MISSING"\n'
                ")\n"
            )
            result = str(rt.execute(script)).strip()
            if result == "OK":
                return "boolean done (ProBoolean)"
            if result == "MISSING":
                return "SKIP: object disappeared"
        except Exception:
            pass
        try:
            script2 = (
                "(\n"
                f'    local __b = getNodeByName "{base_name}"\n'
                f'    local __c = getNodeByName "{cutter_name}"\n'
                "    if __b != undefined and __c != undefined then (\n"
                "        local __bo = Boolean()\n"
                "        addModifier __b __bo\n"
                f"        __bo.operation = {op_code}\n"
                "        __bo.addOperand __c\n"
                '        "OK"\n'
                '    ) else "MISSING"\n'
                ")\n"
            )
            result2 = str(rt.execute(script2)).strip()
            if result2 == "OK":
                return "boolean done (classic Boolean)"
        except Exception:
            pass
        return "SKIP: all boolean methods failed"

    def create_array_linear(self, a):
        rt = self._rt
        obj = h.get_object(rt, a.get("object"))
        if obj is None:
            return "SKIP"
        count = int(a.get("count", 3))
        offset = h.vec3(a.get("offset"), (10, 0, 0))
        for i in range(1, count):
            new_obj = rt.copy(obj)
            new_obj.pos = rt.Point3(
                obj.pos.x + offset[0] * i, obj.pos.y + offset[1] * i, obj.pos.z + offset[2] * i
            )
            new_obj.name = f"{obj.name}_{i + 1:02d}"
        return f"created {count - 1} copies"

    def create_array_radial(self, a):
        rt = self._rt
        obj = h.get_object(rt, a.get("object"))
        if obj is None:
            return "SKIP"
        count = int(a.get("count", 6))
        radius = float(a.get("radius", 10))
        center = h.vec3(a.get("center"), (0, 0, 0))
        for i in range(1, count):
            angle = (2 * math.pi / count) * i
            new_obj = rt.copy(obj)
            new_obj.pos = rt.Point3(
                center[0] + radius * math.cos(angle), center[1] + radius * math.sin(angle), center[2]
            )
            new_obj.name = f"{obj.name}_{i + 1:02d}"
        return f"created {count - 1} copies"
