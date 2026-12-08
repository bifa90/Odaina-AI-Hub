"""Tests for Max geometry action handling with a simulated runtime."""

from types import SimpleNamespace

import pytest

from odaina_hub.adapters.max_adapter.geometry import GeometryMixin


def runtime():
    calls = []
    node = SimpleNamespace(name="Spline")
    rt = SimpleNamespace(
        Point3=lambda x, y, z: (x, y, z),
        Name=lambda value: value,
        SplineShape=lambda **kwargs: calls.append(("shape", kwargs)) or node,
        addNewSpline=lambda obj: calls.append(("spline", obj)),
        addKnot=lambda *args: calls.append(("knot", args)),
        updateShape=lambda obj: calls.append(("update", obj)),
        delete=lambda obj: calls.append(("delete", obj)),
    )
    handler = GeometryMixin()
    handler._rt = rt
    return handler, calls, node


def test_line_creates_one_spline_with_ordered_knots():
    handler, calls, node = runtime()
    assert handler.create_spline({"kind": "line", "name": "Path", "location": [1, 2, 3],
                                  "points": [[0, 0, 0], [10, 20, 30]]}) == "Path"
    assert calls[0] == ("shape", {"pos": (1.0, 2.0, 3.0)})
    assert [call[0] for call in calls] == ["shape", "spline", "knot", "knot", "update"]
    assert calls[2][1] == (node, 1, "corner", "line", (0.0, 0.0, 0.0))
    assert calls[3][1][-1] == (10.0, 20.0, 30.0)


@pytest.mark.parametrize("points", [[], [[0, 0, 0]], [[0, 0, 0], [1, 2]],
                                    [[0, 0, 0], [1, True, 3]],
                                    [[0, 0, 0], [1, float('nan'), 3]], "not a list"])
def test_line_rejects_invalid_points_before_creating_node(points):
    handler, calls, _ = runtime()
    assert handler.create_spline({"kind": "line", "points": points}).startswith("SKIP:")
    assert calls == []


def test_line_cleans_up_if_knot_creation_fails():
    handler, calls, node = runtime()
    def fail(*args):
        raise ValueError("invalid knot")
    handler._rt.addKnot = fail
    with pytest.raises(ValueError, match="invalid knot"):
        handler.create_spline({"kind": "line", "points": [[0, 0, 0], [1, 2, 3]]})
    assert calls[-1] == ("delete", node)
