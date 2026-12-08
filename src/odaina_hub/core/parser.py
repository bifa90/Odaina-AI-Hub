"""Plan parser — turns raw JSON (string or dict) into a validated plan."""

from __future__ import annotations

import json
from pathlib import Path

from .schema import PlanSchemaError, validate_plan


def _reject_constant(value):
    raise ValueError(f"Non-finite JSON number {value} is not allowed.")


def parse_plan(source) -> dict:
    """Parse and validate a plan from a JSON string or an existing dict.

    Returns the plan dict. Raises PlanSchemaError with a clear message when
    the JSON is malformed or the structure is invalid.
    """
    if isinstance(source, dict):
        plan = source
    elif isinstance(source, str):
        try:
            plan = json.loads(source, parse_constant=_reject_constant)
        except json.JSONDecodeError as exc:
            raise PlanSchemaError(
                f"Plan is not valid JSON ({exc.msg} at line {exc.lineno}, "
                f"column {exc.colno}). Paste the raw JSON object the model "
                "produced, without markdown fences."
            ) from exc
        except ValueError as exc:
            raise PlanSchemaError(f"Plan is not valid JSON: {exc} Use finite numbers and retry.") from exc
    else:
        raise PlanSchemaError(
            f"Cannot parse a plan from {type(source).__name__}. "
            "Expected a JSON string or a dict — paste the plan JSON."
        )

    errors = validate_plan(plan)
    if errors:
        raise PlanSchemaError("Invalid plan:\n- " + "\n- ".join(errors))
    return plan


def load_plan_file(path) -> dict:
    """Load and validate a plan from a JSON file."""
    text = Path(path).read_text(encoding="utf-8")
    return parse_plan(text)
