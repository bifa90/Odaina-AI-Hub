"""Geometry + transform actions (ported from the original 3ds Max tool)."""

from __future__ import annotations

import math

from . import helpers as h


class GeometryMixin:
    """Real (pymxs) geometry and transform handlers. Requires self._rt."""

    # -- geometry -----------------------------------------------------------
    def create_primitive(self, a):
        rt = self._rt
        prim = str(a.get("primitive", "cube")).lower().strip().replace(" ", "_")
        loc = h.vec3(a.get("location"), (0, 0, 0))
        pos = h.to_point3(rt, loc)
        name = h.safe_name(a.get("name"), prim.title())
        abs_dims, scalar_size, _ = h.resolve_dims(a)
        scale = a.get("scale", [1, 1, 1])
        if not isinstance(scale, (list, tuple)) or len(scale) != 3:
            scale = [1, 1, 1]
        obj = None
        if prim in ("cube", "box"):
            if abs_dims:
                obj = rt.Box(width=abs_dims[0], length=abs_dims[1], height=abs_dims[2], pos=pos)
            else:
                obj = rt.Box(
                    width=scalar_size * float(scale[0]),
                    length=scalar_size * float(scale[1]),
                    height=scalar_size * float(scale[2]),
                    pos=pos,
                )
        elif prim in ("sphere", "uv_sphere", "ico_sphere"):
            r = abs_dims[0] / 2.0 if abs_dims else float(a.get("radius", scalar_size / 2.0))
            obj = rt.Sphere(radius=r, pos=pos)
            if not abs_dims and "scale" in a:
                obj.scale = h.to_point3(rt, scale)
        elif prim == "cylinder":
            if abs_dims:
                r, hh = abs_dims[0] / 2.0, abs_dims[2]
            else:
                r, hh = float(a.get("radius", 0.5)), float(a.get("depth", scalar_size))
            obj = rt.Cylinder(radius=r, height=hh, pos=pos)
            if not abs_dims and "scale" in a:
                obj.scale = h.to_point3(rt, scale)
        elif prim in ("cone", "pyramid"):
            if abs_dims:
                r, hh = abs_dims[0] / 2.0, abs_dims[2]
            else:
                r, hh = float(a.get("radius", 0.5)), float(a.get("depth", scalar_size))
            obj = rt.Cone(radius1=r, radius2=0, height=hh, pos=pos)
        elif prim in ("torus", "donut"):
            obj = rt.Torus(
                radius1=float(a.get("major_radius", scalar_size / 2.0)),
                radius2=float(a.get("minor_radius", scalar_size / 10.0)),
                pos=pos,
            )
        elif prim == "plane":
            if abs_dims:
                obj = rt.Plane(width=abs_dims[0], length=abs_dims[1], pos=pos)
            else:
                obj = rt.Plane(width=scalar_size, length=scalar_size, pos=pos)
        elif prim == "teapot":
            obj = rt.Teapot(pos=pos)
        elif prim == "tube":
            obj = rt.Tube(pos=pos)
        elif prim == "circle":
            obj = rt.Circle(pos=pos)
        else:
            return (
                f"SKIP: unsupported primitive '{prim}'; expected a supported 3ds Max "
                "primitive. Choose a primitive from the adapter reference."
            )
        if obj:
            try:
                obj.name = name
            except Exception:
                pass
            if "rotation" in a:
                try:
                    obj.rotation = h.to_euler_radians(rt, h.vec3(a["rotation"]))
                except Exception:
                    pass
            return obj.name
        return "SKIP: unknown primitive"

    def create_extended_primitive(self, a):
        rt = self._rt
        prim = str(a.get("primitive", "")).lower().strip()
        pos = h.to_point3(rt, h.vec3(a.get("location"), (0, 0, 0)))
        name = h.safe_name(a.get("name"), prim.title())
        obj = None
        if prim == "chamfer_box":
            obj = rt.ChamferBox(
                width=float(a.get("width", 2)), length=float(a.get("length", 2)),
                height=float(a.get("height", 2)), fillet=float(a.get("fillet", 0.1)), pos=pos,
            )
        elif prim == "chamfer_cylinder":
            obj = rt.ChamferCyl(
                radius=float(a.get("radius", 0.5)), height=float(a.get("height", 2)),
                fillet=float(a.get("fillet", 0.1)), pos=pos,
            )
        elif prim == "capsule":
            obj = rt.Capsule(radius=float(a.get("radius", 0.5)), height=float(a.get("height", 2)), pos=pos)
        elif prim == "prism":
            obj = rt.Prism(sides=int(a.get("sides", 3)), pos=pos)
        elif prim == "hedra":
            obj = rt.Hedra(radius=float(a.get("radius", 1.0)), pos=pos)
        elif prim == "gengon":
            obj = rt.Gengon(sides=int(a.get("sides", 6)), pos=pos)
        elif prim == "l_ext":
            obj = rt.LExt(pos=pos)
        elif prim == "c_ext":
            obj = rt.CExt(pos=pos)
        elif prim == "oil_tank":
            obj = rt.OilTank(pos=pos)
        elif prim == "spindle":
            obj = rt.Spindle(pos=pos)
        elif prim == "ring_wave":
            obj = rt.Ringwave(pos=pos)
        elif prim == "hose":
            obj = rt.Hose(pos=pos)
        if obj:
            try:
                obj.name = name
            except Exception:
                pass
            return obj.name
        return "SKIP: unknown extended primitive"

    def create_spline(self, a):
        rt = self._rt
        kind = str(a.get("kind", "")).lower()
        pos = h.to_point3(rt, h.vec3(a.get("location"), (0, 0, 0)))
        name = h.safe_name(a.get("name"), kind.title())
        obj = None
        if kind == "rectangle":
            obj = rt.Rectangle(width=float(a.get("width", 2)), length=float(a.get("length", 2)), pos=pos)
        elif kind == "circle":
            obj = rt.Circle(radius=float(a.get("radius", 1.0)), pos=pos)
        elif kind == "ellipse":
            obj = rt.Ellipse(length=float(a.get("length", 2)), width=float(a.get("width", 1)), pos=pos)
        elif kind == "ngon":
            obj = rt.NGon(radius=float(a.get("radius", 1.0)), nsides=int(a.get("sides", 6)), pos=pos)
        elif kind == "helix":
            obj = rt.Helix(radius1=float(a.get("r1", 1)), radius2=float(a.get("r2", 1)), height=float(a.get("height", 3)), pos=pos)
        elif kind == "arc":
            obj = rt.Arc(radius=float(a.get("radius", 1)), from_=float(a.get("from_", 0)), to=float(a.get("to", 180)), pos=pos)
        elif kind == "text":
            obj = rt.Text(text=str(a.get("text", "Sample")), pos=pos)
        elif kind == "star":
            obj = rt.Star(radius1=float(a.get("r1", 1)), radius2=float(a.get("r2", 0.5)), numPoints=int(a.get("points", 6)), pos=pos)
        elif kind == "line":
            pts = a.get("points", [])
            if not isinstance(pts, (list, tuple)) or len(pts) < 2 or any(
                not isinstance(p, (list, tuple)) or len(p) != 3 or any(
                    isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v)
                    for v in p
                ) for p in pts
            ):
                return (
                    "SKIP: invalid line points; expected at least two finite [x, y, z] "
                    "arrays. Correct the points and retry."
                )
            obj = rt.SplineShape(pos=pos)
            try:
                rt.addNewSpline(obj)
                for point in pts:
                    rt.addKnot(obj, 1, rt.Name("corner"), rt.Name("line"), h.to_point3(rt, point))
                rt.updateShape(obj)
            except Exception:
                try:
                    rt.delete(obj)
                except Exception as cleanup_error:
                    raise RuntimeError(
                        "Spline creation failed and its temporary object could not be removed; "
                        "expected a complete spline. Inspect and delete the temporary object."
                    ) from cleanup_error
                raise
        if obj:
            try:
                obj.name = name
            except Exception:
                pass
            return obj.name
        return "SKIP: unknown spline"

    # -- transform ----------------------------------------------------------
    def set_transform(self, a):
        rt = self._rt
        obj = h.get_object(rt, a.get("object"))
        if obj is None:
            return f"SKIP: '{a.get('object')}' missing"
        if not any(key in a for key in ("location", "rotation", "scale")):
            return obj.name
        position = obj.pos
        position = rt.Point3(position.x, position.y, position.z)
        if "rotation" in a:
            obj.rotation = h.to_euler_radians(rt, h.vec3(a["rotation"]))
        if "scale" in a:
            obj.scale = h.to_point3(rt, h.vec3(a["scale"], (1, 1, 1)))
        obj.pos = h.to_point3(rt, h.vec3(a["location"])) if "location" in a else position
        return obj.name

    def move_object(self, a):
        rt = self._rt
        obj = h.get_object(rt, a.get("object"))
        if obj is None:
            return "SKIP"
        d = h.vec3(a.get("delta"), (0, 0, 0))
        obj.pos = rt.Point3(obj.pos.x + d[0], obj.pos.y + d[1], obj.pos.z + d[2])
        return obj.name

    def rotate_object(self, a):
        rt = self._rt
        obj = h.get_object(rt, a.get("object"))
        if obj is None:
            return "SKIP"
        position = obj.pos
        position = rt.Point3(position.x, position.y, position.z)
        obj.rotation = h.to_euler_radians(rt, h.vec3(a.get("delta"), (0, 0, 0)))
        obj.pos = position
        return obj.name

    def scale_object(self, a):
        rt = self._rt
        obj = h.get_object(rt, a.get("object"))
        if obj is None:
            return "SKIP"
        obj.scale = h.to_point3(rt, h.vec3(a.get("scale"), (1, 1, 1)))
        return obj.name

    def set_dimensions(self, a):
        rt = self._rt
        obj = h.get_object(rt, a.get("object"))
        if obj is None:
            return "SKIP"
        abs_dims, scalar_size, _ = h.resolve_dims(a)
        if abs_dims:
            dims = abs_dims
        elif "dimensions" in a and isinstance(a["dimensions"], (list, tuple)):
            dims = h.vec3(a["dimensions"], (1, 1, 1))
        else:
            dims = [scalar_size, scalar_size, scalar_size]
        try:
            bb_min, bb_max = rt.NodeGetBoundingBox(obj, rt.Matrix3(1))
            cur = (
                abs(bb_max.x - bb_min.x) or 1.0,
                abs(bb_max.y - bb_min.y) or 1.0,
                abs(bb_max.z - bb_min.z) or 1.0,
            )
            s = obj.scale
            obj.scale = rt.Point3(
                s.x * dims[0] / cur[0], s.y * dims[1] / cur[1], s.z * dims[2] / cur[2]
            )
            return obj.name
        except Exception as e:
            return f"SKIP: {e}"

    def align_objects(self, a):
        rt = self._rt
        src = h.get_object(rt, a.get("object"))
        tgt = h.get_object(rt, a.get("target"))
        if src is None or tgt is None:
            return "SKIP"
        axis = str(a.get("axis", "z")).lower()
        if axis == "x":
            src.pos = rt.Point3(tgt.pos.x, src.pos.y, src.pos.z)
        elif axis == "y":
            src.pos = rt.Point3(src.pos.x, tgt.pos.y, src.pos.z)
        elif axis == "z":
            src.pos = rt.Point3(src.pos.x, src.pos.y, tgt.pos.z)
        return "aligned"

    def mirror_object(self, a):
        rt = self._rt
        obj = h.get_object(rt, a.get("object"))
        if obj is None:
            return "SKIP"
        axis = str(a.get("axis", "x")).lower()
        if axis == "x":
            obj.scale = rt.Point3(-obj.scale.x, obj.scale.y, obj.scale.z)
        elif axis == "y":
            obj.scale = rt.Point3(obj.scale.x, -obj.scale.y, obj.scale.z)
        elif axis == "z":
            obj.scale = rt.Point3(obj.scale.x, obj.scale.y, -obj.scale.z)
        return "mirrored"

    def freeze_transform(self, a):
        rt = self._rt
        obj = h.get_object(rt, a.get("object"))
        if obj is None:
            return "SKIP"
        rt.ResetXForm(obj)
        return "frozen"
