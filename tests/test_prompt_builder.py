"""Tests for core.prompt_builder — Stage-1 prompt assembly."""

import pytest

from odaina_hub.core.prompt_builder import MODIFY_INSTRUCTION, PromptBuilder


def test_create_prompt_shape():
    prompt = PromptBuilder().build(
        purpose="create",
        context={"program": "Mock"},
        request="make a chair",
        knowledge={"skill_library": "x"},
        refusal_instruction="REFUSE",
    )
    assert prompt["purpose"] == "create"
    assert prompt["request"] == "make a chair"
    assert prompt["refusal_instruction"] == "REFUSE"
    assert prompt["output_format"]["step_1"] == "PLAN"
    assert "existing_scene" not in prompt
    assert "modify_instruction" not in prompt


def test_modify_prompt_includes_scene_and_instruction():
    prompt = PromptBuilder().build(
        purpose="modify",
        context={},
        request="move it",
        knowledge={},
        refusal_instruction="REFUSE",
        existing_scene={"objects": []},
    )
    assert prompt["existing_scene"] == {"objects": []}
    assert prompt["modify_instruction"] == MODIFY_INSTRUCTION


def test_unknown_purpose_raises():
    with pytest.raises(ValueError):
        PromptBuilder().build(
            purpose="delete",
            context={},
            request="x",
            knowledge={},
            refusal_instruction="R",
        )
