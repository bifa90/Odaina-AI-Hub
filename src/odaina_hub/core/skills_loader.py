"""SkillsLoader — builds the knowledge section and mandatory instructions.

Knowledge lives outside the tool (skills/ on GitHub). This module turns the
program's skill files into the prompt's knowledge section, honouring the
online/offline/unknown connectivity mode, and enforces the 30k-char
SKILL_PACK limit.
"""

from __future__ import annotations

from pathlib import Path

from .prompt_builder import MODIFY_INSTRUCTION

MAX_PACK_CHARS = 30_000
REPO_BASE = "https://github.com/bifa90/odaina-ai-hub"
RAW_BASE = "https://raw.githubusercontent.com/bifa90/odaina-ai-hub/main"
KNOWLEDGE_INSTRUCTION = (
    "قبل كتابة أي سكربت، اقرأ ملفات SKILL وgotchas والأمثلة أعلاه. "
    "التزم بالقواعد الواردة فيها."
)


class SkillsLoader:
    """Builds knowledge sections and mandatory prompt instructions."""

    def __init__(self, skills_root="skills", repo_base=REPO_BASE, raw_base=RAW_BASE):
        self.skills_root = Path(skills_root)
        self.repo_base = repo_base
        self.raw_base = raw_base

    # -- knowledge section --------------------------------------------------
    def build_knowledge_section(self, program, online):
        """Return the knowledge dict for ``program`` given connectivity.

        ``online`` is "online", "offline", or "unknown".
        """
        if online not in ("online", "offline", "unknown"):
            raise ValueError(
                f"Unknown connectivity '{online}'. Expected 'online', 'offline', "
                "or 'unknown' — choose the internet status before building knowledge."
            )
        if not isinstance(program, str) or not program or not program.isascii() or not all(
            c.isalnum() or c in "_-" for c in program
        ):
            raise ValueError(
                f"Program {program!r} is invalid; expected an ASCII program identifier. "
                "Choose a supported adapter identifier."
            )
        pack = self._read_pack(program)
        self._enforce_pack_size(pack)
        section = {
            "skill_library": f"{self.repo_base}/tree/main/skills",
            "program_skill": f"{self.raw_base}/skills/{program}/SKILL.md",
            "program_gotchas": f"{self.raw_base}/skills/{program}/gotchas.md",
            "examples": self._example_links(program),
            "instruction": KNOWLEDGE_INSTRUCTION,
            "inline_fallback": "",
        }
        if online in ("offline", "unknown"):
            section["inline_fallback"] = pack
        return section

    # -- mandatory instructions ---------------------------------------------
    def build_refusal_instruction(self, program):
        """Verbatim refusal instruction (spec §5-ز), templated per program."""
        return (
            "**تعليمة إلزامية للموديل:** إذا لم تستطع فتح الروابط أعلاه، "
            "**لا تكتب أي سكربت**. اطلب من المستخدم صراحةً إرفاق: "
            f"`skills/{program}/SKILL.md`، `skills/{program}/gotchas.md`، "
            f"`skills/{program}/examples/chair.md` (اختياري) من "
            f"`{self.repo_base}/tree/main/skills/{program}/` أو استخدم "
            "`inline_fallback`. لا تتجاوز هذه التعليمة أبدًا."
        )

    def build_modify_instruction(self):
        """Verbatim modify instruction (spec §5-ح)."""
        return MODIFY_INSTRUCTION

    # -- internals ----------------------------------------------------------
    def _enforce_pack_size(self, content):
        """Reject a SKILL_PACK over 30,000 chars with a clear message."""
        if len(content) > MAX_PACK_CHARS:
            raise ValueError(
                f"SKILL_PACK.md is {len(content)} chars, exceeding the "
                f"{MAX_PACK_CHARS}-char limit — compress the pack below 30k chars."
            )

    def _read_pack(self, program):
        """Read skills/{program}/SKILL_PACK.md, or '' if unavailable."""
        path = self.skills_root / program / "SKILL_PACK.md"
        try:
            return path.read_text(encoding="utf-8")
        except OSError:
            return ""

    def _example_links(self, program):
        """Raw URLs for skills/{program}/examples/*.md (empty if none)."""
        examples_dir = self.skills_root / program / "examples"
        try:
            files = sorted(examples_dir.glob("*.md"))
        except OSError:
            return []
        return [f"{self.raw_base}/skills/{program}/examples/{p.name}" for p in files]
