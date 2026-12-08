"""Ensure the installer payload is limited to the selected adapter and pack."""

from pathlib import Path
import subprocess
import sys


def test_max_payload_has_only_expected_program_assets():
    root = Path(__file__).resolve().parents[1]
    subprocess.run([sys.executable, str(root / "scripts" / "build_max_payload.py")], check=True)
    payload = root / "build" / "max-payload"
    assert (payload / "launch.py").exists()
    assert (payload / "src/odaina_hub/ui/app.py").exists()
    assert (payload / "src/odaina_hub/adapters/max_adapter/__init__.py").exists()
    assert not (payload / "src/odaina_hub/adapters/blender_adapter").exists()
    assert not (payload / "src/odaina_hub/adapters/photoshop_adapter").exists()
    assert sorted(p.name for p in (payload / "skills/max").iterdir()) == ["SKILL_PACK.md"]


def test_macro_uses_documented_systemtools_environment_api():
    root = Path(__file__).resolve().parents[1]
    macro = (root / "installer/max/OdainaAIHub.mcr").read_text(encoding="utf-8")
    assert 'systemTools.getEnvVariable "LOCALAPPDATA"' in macro
    assert 'localAppData == undefined' in macro
    assert r'\\OdainaAIHub\\launch.py' in macro
    assert '[launch.py]' not in macro
