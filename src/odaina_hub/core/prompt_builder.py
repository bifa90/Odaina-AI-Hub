"""Prompt builder — assembles the Stage-1 prompt JSON for the LLM.

Produces the structure from the spec: context, purpose, existing_scene
(modify only), request, knowledge, refusal/modify instructions, output_format
and constraints. The knowledge section itself is built by skills_loader (M3);
here it is accepted as an input, as is the program-specific refusal
instruction (skills_loader.build_refusal_instruction).
"""

from __future__ import annotations

# Verbatim modify instruction (spec §5-ح). Program-agnostic, so it lives here;
# skills_loader.build_modify_instruction (M3) re-exports it.
MODIFY_INSTRUCTION = (
    "**تعليمة إلزامية عند التعديل:** المشهد مدرج في `existing_scene`. "
    "عدّل فقط الكائنات المذكورة. لا تُنشئ كائنات جديدة إلا إذا طُلب. "
    "حافظ على أسماء وأماكن غير المستهدف. إن كان `truncated == true`، "
    "صرّح بذلك في خطتك واطلب تضييق النطاق إن لزم."
)


class PromptBuilder:
    """Builds the Stage-1 prompt dict."""

    def build(
        self,
        purpose,
        context,
        request,
        knowledge,
        refusal_instruction,
        output_format=None,
        constraints=None,
        existing_scene=None,
        modify_instruction=None,
    ) -> dict:
        """Assemble the prompt.

        ``purpose`` is "create" or "modify". ``existing_scene`` and its
        modify instruction are included only when a scene was supplied for
        "modify". Raises ValueError for an unknown purpose.
        """
        if purpose not in ("create", "modify"):
            raise ValueError(
                f"Unknown purpose '{purpose}'. Expected 'create' or 'modify' — "
                "choose the purpose before generating the prompt."
            )

        prompt = {
            "context": context,
            "purpose": purpose,
            "request": request,
            "knowledge": knowledge,
            "refusal_instruction": refusal_instruction,
            "output_format": output_format
            or {"step_1": "PLAN", "step_2": "SCRIPT", "language": "maxscript"},
            "constraints": list(constraints) if constraints else [],
        }
        if purpose == "modify" and existing_scene is not None:
            prompt["existing_scene"] = existing_scene
            prompt["modify_instruction"] = modify_instruction or MODIFY_INSTRUCTION
        return prompt
