"""Normalize an unambiguous JSON code block without executing text."""

from __future__ import annotations

import re

from .schema import PlanSchemaError

_FENCE_LINE = re.compile(r"(?m)^ {0,3}```[^\r\n]*")
_JSON_BLOCK = re.compile(
    r"^ {0,3}```(?:json)?[ \t]*\r?\n(?P<body>.*?)^ {0,3}```[ \t]*(?=\r?$)",
    re.IGNORECASE | re.MULTILINE | re.DOTALL,
)


def extract_script(source):
    """Return JSON text and a visible notice; reject ambiguous fences."""
    if not isinstance(source, str):
        return source, None
    fence_lines = list(_FENCE_LINE.finditer(source))
    if fence_lines:
        if len(fence_lines) != 2:
            raise PlanSchemaError("Expected exactly one complete JSON code block; remove extra or incomplete blocks.")
        match = _JSON_BLOCK.search(source)
        if not match or match.start() != fence_lines[0].start() or match.end() != fence_lines[1].end():
            raise PlanSchemaError("Expected a fenced JSON code block tagged json or untagged; correct the fences and retry.")
        outside = source[:match.start()].strip() or source[match.end():].strip()
        notice = ("Text outside the JSON code block was ignored; only the block was validated."
                  if outside else "Extracted JSON from the fenced code block.")
        return match.group("body"), notice
    text, removed = re.subn(r"\A\s*SCRIPT\s*:\s*", "", source, count=1, flags=re.IGNORECASE)
    return text, "Removed the leading SCRIPT: label for JSON validation." if removed else None
