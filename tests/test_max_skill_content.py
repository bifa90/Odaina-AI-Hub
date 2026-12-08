"""Validate the bundled Max skill examples against the current action schema."""

import json
import re
from pathlib import Path

import pytest

from odaina_hub.adapters.max_adapter import MaxAdapter
from odaina_hub.core.schema import validate_plan
from odaina_hub.core.validator import validate_plan as validate_actions

ROOT = Path(__file__).resolve().parents[1]


def extract_json(path):
    text = (ROOT / path).read_text(encoding="utf-8")
    match = re.search(r"```json\s*(.*?)\s*```", text, re.DOTALL)
    assert match, f"No JSON example in {path}"
    return json.loads(match.group(1))


@pytest.mark.parametrize("path", ["skills/max/examples/chair.md", "skills/max/SKILL_PACK.md"])
def test_chair_examples_match_schema_and_adapter(path):
    plan = extract_json(path)
    adapter = MaxAdapter(mock_mode=True)
    assert validate_plan(plan) == []
    assert validate_actions(plan, adapter) == []
    actions = [action for step in plan["steps"] for action in step["actions"]]
    names = [action["name"] for action in actions]
    assert len(names) == len(set(names)) == 6
    for action in actions:
        assert not adapter.execute(action).startswith(("SKIP", "ERROR"))


def test_example_and_offline_pack_have_same_actions():
    def actions(path):
        return [action for step in extract_json(path)["steps"] for action in step["actions"]]
    assert actions("skills/max/examples/chair.md") == actions("skills/max/SKILL_PACK.md")


def test_chamfer_message_describes_adapter_limit_not_max_capability():
    from types import SimpleNamespace
    from odaina_hub.adapters.max_adapter.modifiers import ModifierMixin

    handler = ModifierMixin()
    handler._rt = SimpleNamespace(getNodeByName=lambda name: SimpleNamespace(name=name))
    result = handler.add_modifier({"object": "Box", "modifier": "chamfer"})
    assert "not supported by this adapter" in result
    assert "not a standalone modifier" not in result
