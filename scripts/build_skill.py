"""Builds dist/seo-humanizer.skill: the Claude skill with the engine bundled inside.

    python scripts/build_skill.py
Install it in Claude (Settings > Capabilities > Skills > upload), or unzip it in ~/.claude/skills/.
"""
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "seo-humanizer"
OUT = ROOT / "dist" / "seo-humanizer.skill"


def main():
    OUT.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(SKILL.rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts:
                z.write(f, Path("seo-humanizer") / f.relative_to(SKILL))
        for f in sorted((ROOT / "humscan").rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts:
                z.write(f, Path("seo-humanizer") / "scripts" / f.relative_to(ROOT))
    print(OUT.relative_to(ROOT), OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
