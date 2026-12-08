"""Validated handoff from a human plan to JSON adapter actions."""

from __future__ import annotations

from copy import deepcopy

from .executor import execute_step
from .parser import parse_json
from .schema import PlanSchemaError, validate_plan as validate_schema
from .script_input import extract_script
from .validator import has_critical, validate_plan


class Workflow:
    """Keep execution restricted to an explicitly validated JSON snapshot."""

    def __init__(self, adapter, report):
        self.adapter = adapter
        self.report = report
        self._candidate = None
        self._inserted = None
        self.completed = set()

    def invalidate(self):
        """Discard earlier validation and inserted work after editing."""
        self._candidate = None
        self._inserted = None
        self.completed.clear()

    def check(self, plan_text, script_text):
        """Compatibility entry point for callers validating both inputs."""
        return self._check(script_text, plan_text=plan_text, require_plan=True)

    def check_script(self, script_text):
        """Validate JSON after the user reviews the plan outside the tool."""
        return self._check(script_text)

    def _check(self, script_text, plan_text=None, require_plan=False):
        self.invalidate()
        findings = []
        if require_plan and (not isinstance(plan_text, str) or not plan_text.strip()):
            findings.append({"severity": "critical", "line": 0,
                             "message": "PLAN is empty.", "hint": "Paste the human-readable PLAN."})
        parsed_ok = False
        try:
            text, notice = extract_script(script_text)
            if notice:
                findings.append({"severity": "warning" if notice.startswith("Text outside") else "info",
                                 "line": 0, "message": notice,
                                 "hint": "Review the omitted text; only parsed JSON will be inserted."})
            parsed = parse_json(text)
            parsed_ok = True
        except PlanSchemaError as exc:
            findings.append({"severity": "critical", "line": 0, "message": str(exc),
                             "hint": "Fix the JSON syntax first; other checks require valid JSON."})
            parsed = None
        if parsed_ok:
            findings.extend({"severity": "critical", "line": 0, "message": message,
                             "hint": "Correct this structural issue and validate again."}
                            for message in validate_schema(parsed))
            findings.extend(validate_plan(parsed, self.adapter))
            adapter_checks = getattr(self.adapter, "validate_plan_actions", None)
            if callable(adapter_checks):
                findings.extend(adapter_checks(parsed))
            steps = parsed.get("steps") if isinstance(parsed, dict) else None
            if isinstance(steps, list):
                for i, step in enumerate(steps):
                    if isinstance(step, dict) and step.get("actions") == []:
                        findings.append({"severity": "critical", "line": 0,
                                         "message": f"Step {i + 1} has no actions.",
                                         "hint": "Add an action or remove the empty step."})
        self.report.info("VALIDATION", "Validation completed", {
            "critical": sum(f["severity"] == "critical" for f in findings),
            "warning": sum(f["severity"] == "warning" for f in findings),
        })
        if parsed is not None and not has_critical(findings):
            self._candidate = deepcopy(parsed)
        return findings

    def insert(self):
        """Insert only the most recent successfully checked snapshot."""
        if self._candidate is None:
            raise RuntimeError("No valid SCRIPT to insert; correct findings and validate again.")
        self._inserted = deepcopy(self._candidate)
        self.completed.clear()
        self.report.info("INSERT", "Validated actions inserted", {"steps": len(self._inserted["steps"])})
        return deepcopy(self._inserted)

    def run_step(self, index):
        """Run one inserted step at most once per insertion."""
        if self._inserted is None:
            raise RuntimeError("No validated actions inserted; validate and insert first.")
        if isinstance(index, bool) or not isinstance(index, int) or not 0 <= index < len(self._inserted["steps"]):
            raise ValueError("Invalid step index; select an existing step.")
        if index in self.completed:
            raise RuntimeError("Step already executed; reinsert deliberately before rerunning it.")
        # Mark before dispatch: a partial failure must not be silently replayed.
        self.completed.add(index)
        return execute_step(self._inserted["steps"][index], self.adapter, self.report,
                            index=index, stop_on_failure=True)
