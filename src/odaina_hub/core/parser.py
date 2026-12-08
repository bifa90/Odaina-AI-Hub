"""Plan parser — turns raw JSON (string or dict) into a validated plan."""

from __future__ import annotations

import json
from pathlib import Path

from .schema import PlanSchemaError, validate_plan


def _reject_constant(value):
    raise ValueError(f"Non-finite JSON number {value} is not allowed.")


def _unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key {key!r} is not allowed.")
        result[key] = value
    return result


def parse_json(source):
    """Parse strict JSON without discarding duplicate keys or non-finite values."""
    if isinstance(source, dict):
        plan = source
    elif isinstance(source, str):
        try:
            plan = json.loads(source, parse_constant=_reject_constant, object_pairs_hook=_unique_keys)
        except json.JSONDecodeError as exc:
            raise PlanSchemaError(
                f"Plan is not valid JSON ({exc.msg} at line {exc.lineno}, "
                f"column {exc.colno}). Paste the raw JSON object the model "
                "produced, without markdown fences."
            ) from exc
        except ValueError as exc:
            raise PlanSchemaError(f"Plan is not valid JSON: {exc} Correct the JSON and retry.") from exc
    else:
        raise PlanSchemaError(
            f"Cannot parse a plan from {type(source).__name__}. "
            "Expected a JSON string or a dict — paste the plan JSON."
        )

    return plan


def parse_plan(source) -> dict:
    """Parse and structurally validate a plan, raising for all schema errors."""
    plan = parse_json(source)
    errors = validate_plan(plan)
    if errors:
        raise PlanSchemaError("Invalid plan:\n- " + "\n- ".join(errors))
    return plan


def load_plan_file(path) -> dict:
    """Load and validate a plan from a JSON file."""
    text = Path(path).read_text(encoding="utf-8")
    return parse_plan(text)
