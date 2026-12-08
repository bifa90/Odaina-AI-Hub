"""Action Registry — maps action names to handlers with required params.

Restructured from the original tool's ACTION_REGISTRY pattern and made
program-agnostic. Each adapter owns an ActionRegistry instance; the executor
and validator dispatch/check against it.
"""

from __future__ import annotations

from typing import Callable, Iterable, Optional


class ActionRegistry:
    """Registry of named action handlers.

    Handlers are callables taking a single action dict and returning a result
    string (an object name on success, or a "SKIP: ..." / "ERROR: ..." message).
    """

    def __init__(self) -> None:
        self._actions: dict[str, tuple[Callable, tuple[str, ...]]] = {}

    def register(self, name: str, required: Iterable[str] = ()):
        """Decorator registering ``func`` under ``name``.

        ``required`` lists parameter keys the validator treats as mandatory.
        """

        def decorator(func: Callable) -> Callable:
            self._actions[name] = (func, tuple(required))
            return func

        return decorator

    def add(self, name: str, handler: Callable, required: Iterable[str] = ()) -> None:
        """Register an existing callable (non-decorator form)."""
        self._actions[name] = (handler, tuple(required))

    def get(self, name: str) -> Optional[Callable]:
        entry = self._actions.get(name)
        return entry[0] if entry else None

    def required_params(self, name: str) -> tuple[str, ...]:
        entry = self._actions.get(name)
        return entry[1] if entry else ()

    def __contains__(self, name: str) -> bool:
        return name in self._actions

    def names(self) -> list[str]:
        return list(self._actions.keys())

    def items(self) -> list[tuple[str, Callable]]:
        return [(name, handler) for name, (handler, _) in self._actions.items()]

    def as_dict(self) -> dict[str, Callable]:
        """Plain ``{name: handler}`` mapping (an adapter's supported_actions)."""
        return {name: handler for name, (handler, _) in self._actions.items()}

    def clear(self) -> None:
        self._actions.clear()

    def __len__(self) -> int:
        return len(self._actions)


# Module-level default registry (parity with the original tool's global).
default_registry = ActionRegistry()
register = default_registry.register
