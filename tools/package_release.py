#!/usr/bin/env python3
"""Build or check a deterministic skill release ZIP; standard-library only."""
import argparse
import hashlib
import re
import stat
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skill" / "ai-project-memory"
VERSION = "4.6"

def source_files():
    paths = {}
    for p in sorted(SKILL.rglob("*")):
        rel = p.relative_to(SKILL)
        if any(part == "__pycache__" or part.startswith(".") for part in rel.parts) or p.suffix == ".pyc":
            continue
        info = p.lstat()
        if p.is_symlink() or getattr(info, "st_file_attributes", 0) & 0x400:
            raise ValueError("Linked source rejected: " + str(rel))
        if p.is_dir():
            continue
        if not stat.S_ISREG(info.st_mode):
            raise ValueError("Non-regular source rejected: " + str(rel))
        paths["ai-project-memory/" + rel.as_posix()] = p.read_bytes()
    return paths

def check(path, expected):
    with zipfile.ZipFile(path) as z:
        if z.testzip() is not None or len(z.namelist()) != len(set(z.namelist())):
            raise ValueError("ZIP integrity or duplicate-entry failure")
        if set(z.namelist()) != set(expected):
            raise ValueError("ZIP file list differs from skill source")
        for name, data in expected.items():
            if z.read(name) != data:
                raise ValueError("ZIP differs from source: " + name)
    print("Verified", len(expected), "files;", "SHA-256:", hashlib.sha256(path.read_bytes()).hexdigest())

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="Verify existing ZIP without rewriting it")
    args = ap.parse_args()
    try:
        version = re.search(r"V(\d+\.\d+)", (SKILL / "SKILL.md").read_text(encoding="utf-8")).group(1)
        if version != VERSION:
            raise ValueError("Update package_version and SKILL.md consistently")
        paths = source_files()
        if paths["ai-project-memory/LICENSE"] != (ROOT / "LICENSE").read_bytes():
            raise ValueError("Root and skill licenses differ")
        for required in ("SKILL.md", "README.md", "LICENSE", "references/workflow-v43.md", "scripts/memory_workflow.py", "scripts/project_assistant.py", "scripts/render_dashboard.py", "references/workspace-v45.md", "references/context-v46.md", "references/coordination-v46.md", "scripts/memory_context.py", "scripts/memory_coordination.py"):
            if "ai-project-memory/" + required not in paths:
                raise ValueError("Required file missing: " + required)
        folder = ROOT / "releases"
        path = folder / ("ai-project-memory-v" + VERSION + ".zip")
        if not args.check:
            folder.mkdir(exist_ok=True)
            with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as z:
                for name, data in sorted(paths.items()):
                    zi = zipfile.ZipInfo(name, date_time=(2026, 12, 21, 0, 0, 0))
                    zi.compress_type = zipfile.ZIP_DEFLATED
                    zi.external_attr = 0o100644 << 16
                    z.writestr(zi, data)
        check(path, paths)
        return 0
    except (OSError, ValueError, KeyError, AttributeError, zipfile.BadZipFile) as exc:
        print("Release check failed:", exc, file=sys.stderr)
        return 1

if __name__ == "__main__":
    sys.exit(main())
