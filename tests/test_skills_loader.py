"""Tests for core.skills_loader — knowledge sections and instructions."""

import pytest

from odaina_hub.core.prompt_builder import MODIFY_INSTRUCTION
from odaina_hub.core.skills_loader import MAX_PACK_CHARS, SkillsLoader


def _make_skills(tmp_path, program="max", pack="PACK CONTENT", examples=("chair.md",)):
    root = tmp_path / "skills"
    prog = root / program
    (prog / "examples").mkdir(parents=True)
    if pack is not None:
        (prog / "SKILL_PACK.md").write_text(pack, encoding="utf-8")
    for ex in examples:
        (prog / "examples" / ex).write_text("# example", encoding="utf-8")
    return root


def test_online_uses_links_no_inline(tmp_path):
    loader = SkillsLoader(skills_root=_make_skills(tmp_path))
    section = loader.build_knowledge_section("max", "online")
    assert section["program_skill"].endswith("skills/max/SKILL.md")
    assert section["program_gotchas"].endswith("skills/max/gotchas.md")
    assert section["skill_library"].endswith("/tree/main/skills")
    assert section["examples"] and section["examples"][0].endswith("examples/chair.md")
    assert section["inline_fallback"] == ""
    assert "SKILL" in section["instruction"]


def test_offline_uses_inline_pack(tmp_path):
    loader = SkillsLoader(skills_root=_make_skills(tmp_path, pack="THE PACK"))
    section = loader.build_knowledge_section("max", "offline")
    assert section["inline_fallback"] == "THE PACK"


def test_unknown_uses_both(tmp_path):
    loader = SkillsLoader(skills_root=_make_skills(tmp_path, pack="THE PACK"))
    section = loader.build_knowledge_section("max", "unknown")
    assert section["program_skill"].endswith("SKILL.md")
    assert section["inline_fallback"] == "THE PACK"


def test_missing_pack_degrades_gracefully(tmp_path):
    loader = SkillsLoader(skills_root=_make_skills(tmp_path, pack=None))
    section = loader.build_knowledge_section("max", "offline")
    assert section["inline_fallback"] == ""


def test_missing_program_dir_no_crash(tmp_path):
    loader = SkillsLoader(skills_root=tmp_path / "skills")
    section = loader.build_knowledge_section("nonexistent", "unknown")
    assert section["inline_fallback"] == ""
    assert section["examples"] == []


def test_oversized_pack_rejected(tmp_path):
    big = "x" * (MAX_PACK_CHARS + 1)
    loader = SkillsLoader(skills_root=_make_skills(tmp_path, pack=big))
    with pytest.raises(ValueError, match="compress the pack below 30k chars"):
        loader.build_knowledge_section("max", "offline")


def test_enforce_pack_size_direct():
    loader = SkillsLoader()
    loader._enforce_pack_size("x" * MAX_PACK_CHARS)  # exactly at limit: OK
    with pytest.raises(ValueError, match="30k"):
        loader._enforce_pack_size("x" * (MAX_PACK_CHARS + 1))


def test_invalid_connectivity_raises(tmp_path):
    loader = SkillsLoader(skills_root=_make_skills(tmp_path))
    with pytest.raises(ValueError):
        loader.build_knowledge_section("max", "sometimes")


def test_refusal_instruction_is_program_specific():
    loader = SkillsLoader()
    text = loader.build_refusal_instruction("max")
    assert "skills/max/SKILL.md" in text
    assert "لا تكتب أي سكربت" in text
    assert "inline_fallback" in text
    blender = loader.build_refusal_instruction("blender")
    assert "skills/blender/SKILL.md" in blender


def test_modify_instruction_matches_prompt_builder():
    loader = SkillsLoader()
    assert loader.build_modify_instruction() == MODIFY_INSTRUCTION


def test_online_also_rejects_oversized_pack(tmp_path):
    loader = SkillsLoader(skills_root=_make_skills(tmp_path, pack="x" * (MAX_PACK_CHARS + 1)))
    with pytest.raises(ValueError, match="compress the pack below 30k chars"):
        loader.build_knowledge_section("max", "online")


def test_program_cannot_escape_skills_root(tmp_path):
    loader = SkillsLoader(skills_root=tmp_path)
    with pytest.raises(ValueError, match="program identifier"):
        loader.build_knowledge_section("../private", "offline")


def test_max_refusal_instruction_matches_spec_verbatim():
    expected = (
        "**تعليمة إلزامية للموديل:** إذا لم تستطع فتح الروابط أعلاه، "
        "**لا تكتب أي سكربت**. اطلب من المستخدم صراحةً إرفاق: "
        "`skills/max/SKILL.md`، `skills/max/gotchas.md`، "
        "`skills/max/examples/chair.md` (اختياري) من "
        "`https://github.com/bifa90/odaina-ai-hub/tree/main/skills/max/` "
        "أو استخدم `inline_fallback`. لا تتجاوز هذه التعليمة أبدًا."
    )
    assert SkillsLoader().build_refusal_instruction("max") == expected
