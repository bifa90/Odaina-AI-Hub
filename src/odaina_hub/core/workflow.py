"""Validated handoff from a human plan to JSON adapter actions."""

from __future__ import annotations

from copy import deepcopy

from .executor import execute_step
from .parser import parse_plan
from .schema import PlanSchemaError
from .validator import has_critical, validate_plan, validate_script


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
        try:
            parsed = parse_plan(script_text)
        except PlanSchemaError as exc:
            findings.append({"severity": "critical", "line": 0, "message": str(exc),
                             "hint": "Paste a JSON object with steps and actions."})
            parsed = None
        if parsed is not None:
            findings.extend(validate_plan(parsed, self.adapter))
            findings.extend(validate_script(script_text, self.adapter))
            for i, step in enumerate(parsed["steps"]):
                if not step["actions"]:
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
