"""Validator — severity-graded checks for plans and generated scripts.

Findings are dicts: {severity, line, message, hint} where severity is one of
"critical" (blocks Insert), "warning" (allowed with a badge), or "info".
"""

from __future__ import annotations

import re

CRITICAL = "critical"
WARNING = "warning"
INFO = "info"

# Patterns treated as deprecated / non-recommended (warning).
DEPRECATED_PATTERNS = [
    (
        re.compile(r"add_modifier\s*\(\s*['\"]bevel['\"]", re.I),
        "add_modifier('bevel') only works on splines — use chamfer_box for boxes.",
    ),
    (
        re.compile(r"\bchamfer\s*\(", re.I),
        "The Max adapter does not support 'chamfer' via add_modifier; use chamfer_box / chamfer_cylinder.",
    ),
]

_ACTION_REF = re.compile(r"""['"]action['"]\s*:\s*['"]([A-Za-z_][A-Za-z0-9_]*)['"]""")


def _finding(severity, line, message, hint=""):
    return {"severity": severity, "line": line, "message": message, "hint": hint}


def suggest_fix(action_name, error_msg) -> str:
    """Map a failure to a short, actionable hint (from the original tool)."""
    em = str(error_msg).lower()
    if "not found" in em or "missing" in em or "none" in em:
        return "Check that the object exists under an identical name before referencing it."
    if "attribute" in em:
        return "The property is not supported in this version of the program."
    if "argument" in em or "type" in em:
        return "Check the data type (number / list / text) of the parameters."
    if "not appropriate" in em and "bevel" in em:
        return "The Bevel modifier works only on splines. Use chamfer_box for solids."
    if action_name == "boolean_operation":
        return "Make sure both objects exist and the tool supports ProBoolean."
    if "unable to convert" in em and "proboolean" in em:
        return "Known pymxs issue — use a recent version of the tool."
    if action_name == "add_modifier":
        return "The modifier may not be available in your version of the program."
    if action_name == "create_material":
        return "The material type may not be supported in your version."
    return "See the full report for the traceback."


def _syntax_error_line(code: str):
    """Return the 1-based line of a bracket imbalance, or None."""
    pairs = {")": "(", "]": "[", "}": "{"}
    stack: list[tuple[str, int]] = []
    line = 1
    for ch in code:
        if ch == "\n":
            line += 1
        elif ch in "([{":
            stack.append((ch, line))
        elif ch in ")]}":
            if not stack or stack[-1][0] != pairs[ch]:
                return line
            stack.pop()
    return stack[-1][1] if stack else None


def validate_plan(plan, adapter) -> list[dict]:
    """Validate a plan's actions against the adapter's registry."""
    findings: list[dict] = []
    supported = adapter.supported_actions
    registry = getattr(adapter, "registry", None)
    steps = plan.get("steps", []) if isinstance(plan, dict) else []
    if not isinstance(steps, list):
        return findings
    for i, step in enumerate(steps):
        if not isinstance(step, dict) or not isinstance(step.get("actions"), list):
            continue
        for j, action in enumerate(step["actions"]):
            if not isinstance(action, dict):
                continue
            where = f"step {i + 1}, action {j + 1}"
            name = action.get("action")
            if not isinstance(name, str) or not name.strip():
                continue  # Structural validation reports this separately.
            if name not in supported:
                findings.append(
                    _finding(
                        CRITICAL,
                        0,
                        f"Unknown action '{name}' in {where}.",
                        f"Use one of: {', '.join(sorted(supported))}.",
                    )
                )
                continue
            required = registry.required_params(name) if registry else ()
            for param in required:
                if param not in action or action[param] is None or action[param] == "":
                    findings.append(
                        _finding(
                            CRITICAL,
                            0,
                            f"Action '{name}' in {where} is missing required parameter '{param}'.",
                            f"Add '{param}' to the action.",
                        )
                    )
    return findings


def validate_script(code, adapter) -> list[dict]:
    """Heuristically validate generated script text against the adapter."""
    findings: list[dict] = []
    supported = adapter.supported_actions
    text = str(code)
    if not text.strip():
        return [_finding(INFO, 0, "Script is empty — nothing to validate.")]
    bad_line = _syntax_error_line(text)
    if bad_line is not None:
        findings.append(
            _finding(
                CRITICAL,
                bad_line,
                "Possible syntax error: unbalanced brackets.",
                "Check parentheses/brackets around this line.",
            )
        )
    for lineno, line in enumerate(text.splitlines(), start=1):
        for match in _ACTION_REF.finditer(line):
            name = match.group(1)
            if name not in supported:
                findings.append(
                    _finding(
                        CRITICAL,
                        lineno,
                        f"Unknown action '{name}'.",
                        f"Use one of: {', '.join(sorted(supported))}.",
                    )
                )
        for pattern, hint in DEPRECATED_PATTERNS:
            if pattern.search(line):
                findings.append(
                    _finding(WARNING, lineno, "Deprecated / non-recommended pattern.", hint)
                )
    return findings


def has_critical(findings) -> bool:
    return any(f["severity"] == CRITICAL for f in findings)
