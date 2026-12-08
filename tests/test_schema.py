"""Tests for core.schema — plan structure validation."""

from odaina_hub.core.schema import MAX_STEPS, validate_plan


def _plan(steps):
    return {"meta": {"title": "t", "language": "maxscript"}, "steps": steps}


def test_valid_plan_has_no_errors():
    plan = _plan(
        [
            {
                "title": "Base",
                "actions": [
                    {
                        "action": "create_primitive",
                        "primitive": "cube",
                        "name": "Seat",
                        "location": [0, 0, 45],
                        "size": [450, 450, 50],
                    },
                    {"action": "assign_material", "object": "Seat", "material": "Wood_Oak"},
                ],
            }
        ]
    )
    assert validate_plan(plan) == []


def test_plan_must_be_object():
    assert validate_plan([1, 2, 3])


def test_missing_steps():
    assert any("steps" in e for e in validate_plan({"meta": {}}))


def test_steps_must_be_list():
    assert validate_plan({"steps": "nope"})


def test_empty_steps():
    assert validate_plan({"steps": []})


def test_too_many_steps_rejected():
    steps = [{"title": f"S{i}", "actions": []} for i in range(MAX_STEPS + 1)]
    errors = validate_plan(_plan(steps))
    assert any(str(MAX_STEPS) in e for e in errors)


def test_step_needs_title_and_actions():
    assert validate_plan(_plan([{"actions": []}]))
    assert validate_plan(_plan([{"title": "x"}]))


def test_action_needs_action_name():
    assert validate_plan(_plan([{"title": "x", "actions": [{"name": "y"}]}]))


def test_non_ascii_object_name_rejected():
    plan = _plan(
        [{"title": "x", "actions": [{"action": "create_primitive", "name": "كرسي"}]}]
    )
    assert any("ASCII" in e for e in validate_plan(plan))


def test_non_numeric_coordinates_rejected():
    plan = _plan(
        [
            {
                "title": "x",
                "actions": [
                    {"action": "create_primitive", "name": "A", "location": [0, "y", 0]}
                ],
            }
        ]
    )
    assert validate_plan(plan)
