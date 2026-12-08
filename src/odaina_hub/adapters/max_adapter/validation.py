"""Checks for known adapter-specific parameter mismatches."""


def validate_material_actions(plan):
    """Warn when Standard materials request unsupported physical fields."""
    findings = []
    steps = plan.get("steps") if isinstance(plan, dict) else None
    if not isinstance(steps, list):
        return findings
    for i, step in enumerate(steps):
        actions = step.get("actions") if isinstance(step, dict) else None
        if not isinstance(actions, list):
            continue
        for j, action in enumerate(actions):
            if not isinstance(action, dict) or action.get("action") != "create_material":
                continue
            if str(action.get("type", "physical")).lower() != "standard":
                continue
            ignored = [key for key in ("base_color", "metallic", "roughness") if key in action]
            if ignored:
                findings.append({
                    "severity": "warning", "line": 0,
                    "message": f"Step {i + 1}, action {j + 1}: Standard material ignores {', '.join(ignored)} in this adapter.",
                    "hint": "Use diffuse for Standard color, or consider a supported Physical material; verify in Max.",
                })
    return findings
