"""BaseAdapter — the unified interface every program adapter implements.

Adapters stay thin: they translate between the core's action dicts and the
host program's API. See docs/adding_an_adapter.md (M5).
"""

from __future__ import annotations

from ..core.registry import ActionRegistry


class BaseAdapter:
    """Interface for a host-program adapter."""

    name: str = "Base"
    language: str = "python"
    skill_dir: str = "skills/base"

    def __init__(self) -> None:
        self.registry = ActionRegistry()
        self._register_actions()

    # -- to implement -------------------------------------------------------
    def _register_actions(self) -> None:
        """Register action handlers into self.registry (override)."""
        raise NotImplementedError

    # -- core API -----------------------------------------------------------
    @property
    def supported_actions(self) -> dict:
        """Plain {name: handler} mapping of supported actions."""
        return self.registry.as_dict()

    def execute(self, action: dict) -> str:
        """Execute one action dict. Returns a result string."""
        handler = self.supported_actions.get(action.get("action"))
        if handler is None:
            return f"SKIP: unknown action '{action.get('action')}'"
        return handler(action)

    def snapshot(self) -> dict:
        """Return a dict describing the host program environment."""
        raise NotImplementedError

    def validate_script(self, code: str) -> list[dict]:
        """Return severity-graded findings for generated script text."""
        from ..core.validator import validate_script

        return validate_script(code, self)

    def validate_plan_actions(self, plan: dict) -> list[dict]:
        """Return adapter-specific findings for structured actions, if any."""
        return []

    def install_hint(self) -> str:
        """Human-readable hint for installing the bootstrap into the host."""
        raise NotImplementedError

    def inventory(
        self,
        scope: str = "selection",
        limit: int = 300,
        max_depth: int = 5,
        summary_only: bool = False,
    ):
        """Inventory the scene, or None if the program does not support it."""
        return None
