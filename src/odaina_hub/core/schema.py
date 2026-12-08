"""Plan schema — structural validation of the LLM-produced plan JSON.

The plan shape is the contract the original tool consumed and the prompt
builder asks the model to produce:

    { "meta": {...}, "steps": [ { "title": str, "actions": [ {...}, ... ] } ] }
"""

from __future__ import annotations

import math
import re

MAX_STEPS = 200

_ASCII_NAME = re.compile(r"^[A-Za-z0-9_ .\-]+$")


class PlanSchemaError(ValueError):
    """Raised when a plan does not match the required schema."""


def _is_number(value) -> bool:
    return (isinstance(value, (int, float)) and not isinstance(value, bool)
            and (not isinstance(value, float) or math.isfinite(value)))


def validate_plan(plan) -> list[str]:
    """Return a list of schema error strings (empty when valid).

    Messages follow the project pattern: what was found, what was expected,
    and how to fix it.
    """
    errors: list[str] = []

    if not isinstance(plan, dict):
        return [
            f"Plan must be a JSON object, got {type(plan).__name__}. "
            "Expected an object with a 'steps' array — fix the plan structure."
        ]

    steps = plan.get("steps")
    if steps is None:
        errors.append(
            "Plan is missing 'steps'. Expected {\"steps\": [...]} at the top level."
        )
        return errors
    if not isinstance(steps, list):
        errors.append(
            f"'steps' must be an array, got {type(steps).__name__}. "
            "Expected a list of step objects."
        )
        return errors
    if len(steps) == 0:
        errors.append(
            "'steps' is empty. Expected at least one step with a 'title' and 'actions'."
        )
    if len(steps) > MAX_STEPS:
        errors.append(
            f"Plan has {len(steps)} steps, exceeding the maximum of {MAX_STEPS}. "
            "Split the request into smaller plans."
        )

    for i, step in enumerate(steps):
        where = f"steps[{i}]"
        if not isinstance(step, dict):
            errors.append(
                f"{where} must be an object, got {type(step).__name__}. "
                'Expected {"title": ..., "actions": [...]}.'
            )
            continue
        title = step.get("title")
        if not isinstance(title, str) or not title.strip():
            errors.append(f"{where} is missing a non-empty 'title'. Every step needs a title.")
        actions = step.get("actions")
        if actions is None:
            errors.append(f"{where} is missing 'actions'. Expected an array of action objects.")
            continue
        if not isinstance(actions, list):
            errors.append(f"{where}.actions must be an array, got {type(actions).__name__}.")
            continue
        for j, action in enumerate(actions):
            awhere = f"{where}.actions[{j}]"
            if not isinstance(action, dict):
                errors.append(f"{awhere} must be an object, got {type(action).__name__}.")
                continue
            name = action.get("action")
            if not isinstance(name, str) or not name.strip():
                errors.append(f"{awhere} is missing 'action'. Every action needs an 'action' name.")
            _check_action_fields(action, awhere, errors)

    return errors


def _check_action_fields(action: dict, where: str, errors: list[str]) -> None:
    """Validate well-known fields (object names ASCII, coordinates numeric)."""
    for key in ("name", "object", "target", "cutter", "material", "layer"):
        value = action.get(key)
        if value is not None and not isinstance(value, str):
            errors.append(f"{where}.{key} must be a text name, got {type(value).__name__}.")
        elif isinstance(value, str) and value and not _ASCII_NAME.match(value):
            errors.append(
                f"{where}.{key} = {value!r} is not ASCII. "
                "Object names must be ASCII only (letters, digits, '_', ' ', '.', '-')."
            )
    for key in ("location", "size", "dimensions", "scale", "rotation", "offset", "delta", "center"):
        value = action.get(key)
        if value is None:
            continue
        if not (
            isinstance(value, (list, tuple))
            and len(value) == 3
            and all(_is_number(v) for v in value)
        ):
            errors.append(f"{where}.{key} must be a [x, y, z] array of numbers, got {value!r}.")
    for key in ("radius", "depth", "height", "width", "length", "count", "frame", "fov"):
        value = action.get(key)
        if value is not None and not _is_number(value):
            errors.append(f"{where}.{key} must be a number, got {value!r}.")
