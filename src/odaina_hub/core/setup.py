"""Stage-one orchestration with explicit scene-inventory consent."""

from __future__ import annotations

from .prompt_builder import PromptBuilder

MAX_INVENTORY_OBJECTS = 300


def build_prompt(adapter, skills, program, purpose, request, connectivity,
                 inventory_approved=False, scope="selection", limit=300,
                 summary_only=False):
    """Build a prompt and return it with an inventory status message.

    Inventory is never read without explicit approval or for creation requests.
    The caller should display the returned status to the user.
    """
    if purpose not in ("create", "modify"):
        raise ValueError("Invalid purpose; choose create or modify and retry.")
    if not isinstance(request, str) or not request.strip():
        raise ValueError("The request is empty; describe the task and retry.")
    if not isinstance(inventory_approved, bool):
        raise ValueError("Inventory approval must be explicit; confirm it and retry.")
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= MAX_INVENTORY_OBJECTS:
        raise ValueError("Inventory limit must be between 1 and 300; correct it and retry.")

    scene = None
    status = "Scene inventory was not requested."
    if purpose == "modify" and inventory_approved:
        scene = adapter.inventory(scope=scope, limit=limit, summary_only=summary_only)
        if scene is None:
            status = f"Scene inventory is not supported by {adapter.name}; no existing_scene was included."
        else:
            status = "Approved experimental scene inventory was included."
    prompt = PromptBuilder().build(
        purpose=purpose,
        context=adapter.snapshot(),
        request=request,
        knowledge=skills.build_knowledge_section(program, connectivity),
        refusal_instruction=skills.build_refusal_instruction(program),
        existing_scene=scene,
        output_format={
            "step_1": "PLAN: human-readable explanation of the proposed steps",
            "step_2": "SCRIPT: JSON object with meta and steps; each step has title and actions",
            "script_example": {"meta": {}, "steps": [{"title": "Example", "actions": [
                {"action": "create_primitive", "primitive": "box", "name": "Example"}
            ]}]},
            "supported_actions": sorted(adapter.supported_actions),
            "language": adapter.language,
            "instruction": "Do not output executable code; SCRIPT must contain adapter actions as JSON.",
        },
    )
    return prompt, status
