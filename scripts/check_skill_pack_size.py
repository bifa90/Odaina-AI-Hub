"""Pre-commit check: every skills/*/SKILL_PACK.md must be <= 30,000 chars.

Exits non-zero with a clear message when a pack is too large, so oversized
packs are rejected before they reach the prompt builder (see skills_loader).
"""

from __future__ import annotations

import sys
from pathlib import Path

MAX_CHARS = 30_000
ROOT = Path(__file__).resolve().parent.parent
PATTERN = "skills/*/SKILL_PACK.md"


def main() -> int:
    failures = []
    for path in sorted(ROOT.glob(PATTERN)):
        text = path.read_text(encoding="utf-8")
        if len(text) > MAX_CHARS:
            failures.append(
                f"{path.relative_to(ROOT)}: {len(text)} chars "
                f"(limit {MAX_CHARS}) — compress the pack below 30k chars"
            )
    if failures:
        print("SKILL_PACK.md size check FAILED:")
        for line in failures:
            print(f"  - {line}")
        return 1
    print("SKILL_PACK.md size check passed (<= 30000 chars).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
