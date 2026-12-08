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
            "step_1": (
                "Reply only with a human-readable PLAN, assumptions, units and key positions. "
                "Ask the user to approve or request changes, then stop. Do not emit SCRIPT or JSON yet."
            ),
            "step_2": (
                "Only after the user explicitly approves in a later message, return one JSON "
                "object with meta and steps; each step has title and actions. Put the entire "
                "JSON object inside exactly one fenced code block tagged json, with no other "
                "code blocks. If changes are requested, revise the plan and ask again."
            ),
            "script_example": {"meta": {}, "steps": [{"title": "Example", "actions": [
                {"action": "create_primitive", "primitive": "box", "name": "Example"}
            ]}]},
            "supported_actions": sorted(adapter.supported_actions),
            "language": adapter.language,
            "instruction": "Never output executable code; SCRIPT must contain adapter actions as JSON.",
            "planning_checks": (
                "Use scene units, state assumptions, derive locations from object pivot conventions, "
                "calculate contact heights and check requested elements are present. "
                "Do not interpret action success as visual validation."
            ),
        },
    )
    if program == "max":
        prompt["output_format"]["coordinate_contract"] = (
            "For unrotated box primitives, size is [width X, length Y, height Z]; "
            "location is at the base pivot, not the vertical centre. For an unrotated "
            "cylinder with positive depth, location is at the base centre and depth is height. "
            "Check the working coordinate system and units. For parts meeting at height H, "
            "compute bottom and top explicitly. Confirm in the target 3ds Max version."
        )
    return prompt, status
