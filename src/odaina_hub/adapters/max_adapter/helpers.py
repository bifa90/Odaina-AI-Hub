"""Helpers ported from the original 3ds Max tool.

Pure helpers (safe_name, vec3, resolve_dims) need no runtime; the rest take
the pymxs ``rt`` runtime explicitly so they stay testable and program-scoped.
"""

from __future__ import annotations

import re


def safe_name(value, fallback="Object"):
    value = str(value or fallback).strip()
    value = re.sub(r"[^\w .\-]+", "_", value, flags=re.UNICODE)
    return value[:60] or fallback


def vec3(value, default=(0.0, 0.0, 0.0)):
    if not isinstance(value, (list, tuple)) or len(value) != 3:
        return tuple(default)
    try:
        return tuple(float(x) for x in value)
    except (ValueError, TypeError):
        return tuple(default)


def to_point3(rt, v):
    return rt.Point3(float(v[0]), float(v[1]), float(v[2]))


def to_euler_radians(rt, v):
    try:
        return rt.EulerAngles(rt.radToDeg(float(v[0])), rt.radToDeg(float(v[1])), rt.radToDeg(float(v[2])))
    except Exception:
        return rt.EulerAngles(0, 0, 0)


def to_color(rt, rgb_float):
    if not isinstance(rgb_float, (list, tuple)) or len(rgb_float) < 3:
        return rt.Color(128, 128, 128)
    r = int(max(0.0, min(1.0, float(rgb_float[0]))) * 255)
    g = int(max(0.0, min(1.0, float(rgb_float[1]))) * 255)
    b = int(max(0.0, min(1.0, float(rgb_float[2]))) * 255)
    return rt.Color(r, g, b)


def resolve_dims(a):
    """Extract [w, h, d] from any size/dimensions form (from the original)."""
    size_raw = a.get("size", None)
    dims_raw = a.get("dimensions", None)
    if isinstance(size_raw, (list, tuple)) and len(size_raw) == 3:
        try:
            return [float(x) for x in size_raw], 2.0, True
        except (ValueError, TypeError):
            pass
    if isinstance(dims_raw, (list, tuple)) and len(dims_raw) == 3:
        try:
            return [float(x) for x in dims_raw], 2.0, True
        except (ValueError, TypeError):
            pass
    if isinstance(size_raw, (int, float)):
        return None, float(size_raw), False
    return None, 2.0, False


def get_object(rt, name):
    if not name:
        return None
    try:
        return rt.getNodeByName(str(name))
    except Exception:
        return None


def get_material(rt, name):
    if not name:
        return None
    try:
        for m in rt.sceneMaterials:
            if m.name == str(name):
                return m
    except Exception:
        pass
    return None


def is_spline(rt, obj):
    try:
        cls = str(rt.classOf(obj))
        spline_classes = (
            "Line", "SplineShape", "Circle", "Rectangle", "NGon", "Arc", "Star",
            "Ellipse", "Text", "Helix", "Donut", "Section", "EllipseShape", "ArcShape",
        )
        if cls in spline_classes:
            return True
        try:
            if rt.superClassOf(obj) == rt.Shape:
                return True
        except Exception:
            pass
    except Exception:
        pass
    return False
