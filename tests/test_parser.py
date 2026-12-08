"""Tests for core.parser — JSON parsing and schema enforcement."""

import pytest

from odaina_hub.core.parser import parse_plan
from odaina_hub.core.schema import PlanSchemaError


def test_parse_valid_json_string():
    plan = parse_plan(
        '{"steps": [{"title": "S", "actions": [{"action": "create_primitive", "name": "A"}]}]}'
    )
    assert plan["steps"][0]["title"] == "S"


def test_parse_dict_passthrough():
    source = {"steps": [{"title": "S", "actions": []}]}
    assert parse_plan(source) == source


def test_parse_invalid_json_raises():
    with pytest.raises(PlanSchemaError):
        parse_plan("{not json")


def test_parse_invalid_structure_raises():
    with pytest.raises(PlanSchemaError):
        parse_plan({"steps": "nope"})


def test_parse_rejects_too_many_steps():
    steps = [{"title": f"S{i}", "actions": []} for i in range(201)]
    with pytest.raises(PlanSchemaError):
        parse_plan({"steps": steps})


def test_parse_rejects_duplicate_keys():
    with pytest.raises(PlanSchemaError, match="Duplicate JSON key"):
        parse_plan('{"steps": [], "steps": []}')
