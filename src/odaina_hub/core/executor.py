"""Executor — dispatches plan actions through an adapter with reporting.

Restructured from the original tool's execute_action / execute_step router.
Program-agnostic: handlers come from the adapter's registry, results are
recorded in a ReportManager.
"""

from __future__ import annotations

import time
import traceback

from .validator import suggest_fix


def _is_failure(result) -> bool:
    return isinstance(result, str) and (result.startswith("SKIP") or result.startswith("ERROR"))


def execute_action(action, adapter, report) -> str:
    """Execute one action dict via the adapter. Returns a result string."""
    if not isinstance(action, dict):
        report.log_action("<invalid>", "fail", 0.0, "SKIP: invalid action")
        report.error("ROUTER", "Invalid action (not a dict).")
        return "SKIP: invalid action"

    name = action.get("action")
    report.info("ACTION", f"{name} started", {"action": name, "status": "started"})
    handler = adapter.supported_actions.get(name)
    if handler is None:
        result = f"SKIP: unknown action '{name}'"
        report.log_action(name, "fail", 0.0, result)
        report.error("ROUTER", f"Unknown action '{name}'.")
        return result

    t0 = time.time()
    try:
        result = handler(action)
        dt = time.time() - t0
        status = "fail" if _is_failure(result) else "success"
        report.log_action(name, status, dt, None if status == "success" else result)
        if status == "fail":
            report.hint("HINT", f"💡 {suggest_fix(name, result)}")
        return result
    except Exception as exc:  # noqa: BLE001 — the router must never crash a run
        dt = time.time() - t0
        report.log_action(name, "fail", dt, str(exc))
        report.error(
            "EXCEPTION",
            f"{name}: {exc}",
            {"traceback": traceback.format_exc(), "action": action},
        )
        report.hint("HINT", f"💡 {suggest_fix(name, str(exc))}")
        return f"ERROR: {exc}"


def execute_step(step, adapter, report, index=0, stop_on_failure=False) -> list[str]:
    """Execute actions in one step, optionally stopping on the first failure."""
    title = step.get("title", f"Step {index + 1}")
    actions = step.get("actions", [])
    report.info("STEP", f"#{index + 1} started", {"index": index, "status": "started"})
    t0 = time.time()
    results: list[str] = []
    success_count = 0
    fail_count = 0
    for action in actions:
        result = execute_action(action, adapter, report)
        results.append(result)
        if _is_failure(result):
            fail_count += 1
            if stop_on_failure:
                break
        else:
            success_count += 1
    report.log_step(index, title, time.time() - t0, success_count, fail_count)
    return results


def execute_plan(plan, adapter, report) -> dict:
    """Execute all steps in order. Returns the session summary."""
    steps = plan.get("steps", [])
    for i, step in enumerate(steps):
        execute_step(step, adapter, report, index=i)
    return report.summary()
