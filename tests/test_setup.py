"""Stage-one consent and unsupported-inventory tests."""

import pytest

from odaina_hub.core.setup import build_prompt
from odaina_hub.core.skills_loader import SkillsLoader


class Adapter:
    name = "Photoshop"
    language = "jsx"
    supported_actions = {}

    def __init__(self, scene=None):
        self.scene = scene
        self.calls = []

    def snapshot(self):
        return {"program": self.name}

    def inventory(self, **kwargs):
        self.calls.append(kwargs)
        return self.scene


def make(adapter, purpose="modify", **kwargs):
    return build_prompt(adapter, SkillsLoader(), "max", purpose, "change it", "online", **kwargs)


def test_no_inventory_without_consent():
    adapter = Adapter({"objects": []})
    prompt, status = make(adapter)
    assert not adapter.calls
    assert "existing_scene" not in prompt
    assert "modify_instruction" not in prompt
    assert "not requested" in status


def test_creation_never_collects_inventory_even_if_approved():
    adapter = Adapter({"objects": []})
    prompt, _ = make(adapter, purpose="create", inventory_approved=True)
    assert not adapter.calls
    assert "existing_scene" not in prompt


def test_approved_modify_collects_only_requested_scope():
    scene = {"objects": [{"name": "A"}]}
    adapter = Adapter(scene)
    prompt, status = make(adapter, inventory_approved=True, scope="selection", limit=5)
    assert adapter.calls == [{"scope": "selection", "limit": 5, "summary_only": False}]
    assert prompt["existing_scene"] == scene
    assert "modify_instruction" in prompt
    assert "included" in status


def test_unsupported_inventory_does_not_create_existing_scene():
    adapter = Adapter()
    prompt, status = make(adapter, inventory_approved=True)
    assert "existing_scene" not in prompt
    assert "Photoshop" in status and "not supported" in status
    assert prompt["output_format"]["language"] == "jsx"


@pytest.mark.parametrize("limit", [0, 301, True, 1.5])
def test_invalid_limit_is_rejected_before_inventory(limit):
    adapter = Adapter()
    with pytest.raises(ValueError, match="between 1 and 300"):
        make(adapter, inventory_approved=True, limit=limit)
    assert not adapter.calls


def test_non_boolean_consent_is_rejected():
    adapter = Adapter()
    with pytest.raises(ValueError, match="explicit"):
        make(adapter, inventory_approved="yes")
    assert not adapter.calls


def test_model_is_asked_to_wait_for_plan_approval():
    prompt, _ = make(Adapter(), purpose="create")
    format_spec = prompt["output_format"]
    assert "Do not emit SCRIPT or JSON yet" in format_spec["step_1"]
    assert "explicitly approves in a later message" in format_spec["step_2"]
    assert "base pivot" in format_spec["coordinate_contract"]


def test_prompt_requests_single_json_fenced_block_after_approval():
    prompt, _ = make(Adapter(), purpose="create")
    step = prompt["output_format"]["step_2"]
    assert "fenced code block tagged json" in step
    assert "no other code blocks" in step


def test_user_renderer_version_and_material_are_prompt_context_only():
    prompt, _ = make(Adapter(), purpose="create", renderer="V-Ray", renderer_version="6.2",
                     material_model="standard")
    preferences = prompt["context"]["material_preferences"]
    assert preferences["renderer"] == "V-Ray"
    assert preferences["renderer_version"] == "6.2"
    assert preferences["material_model"] == "standard"
    assert "not detected" in preferences["source"]
    assert "not implemented" in preferences["instruction"]
    assert "Do not change" in preferences["instruction"]


def test_renderer_defaults_and_version_without_name():
    prompt, _ = make(Adapter(), purpose="create")
    assert prompt["context"]["material_preferences"]["renderer"] == "not specified"
    with pytest.raises(ValueError, match="without a renderer"):
        make(Adapter(), renderer="Not specified", renderer_version="6")
    with pytest.raises(ValueError, match="Unknown material model"):
        make(Adapter(), material_model="vray")
