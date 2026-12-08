"""Prepare only the Max runtime and fallback skill pack for the installer."""

from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "build" / "max-payload"


def main():
    if TARGET.exists():
        shutil.rmtree(TARGET)
    TARGET.mkdir(parents=True, exist_ok=True)
    package = ROOT / "src" / "odaina_hub"
    destination = TARGET / "src" / "odaina_hub"
    for part in ("core", "ui", "adapters/max_adapter"):
        shutil.copytree(package / part, destination / part, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    for file in ("__init__.py", "adapters/__init__.py", "adapters/base.py"):
        (destination / file).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(package / file, destination / file)
    skills = TARGET / "skills" / "max"
    skills.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "skills" / "max" / "SKILL_PACK.md", skills / "SKILL_PACK.md")
    shutil.copy2(ROOT / "installer" / "max" / "launch.py", TARGET / "launch.py")
    shutil.copy2(ROOT / "LICENSE", TARGET / "LICENSE")


if __name__ == "__main__":
    main()
