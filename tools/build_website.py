#!/usr/bin/env python3
"""Build the website's installation prompts from the canonical README."""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "website" / "prompts.js"
PRIMARY = {"Codex", "Claude Code", "Cursor", "TRAE"}


def render():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    start = readme.index("### 2.1 按 AI 工具复制安装提示词")
    end = readme.index("### 3. 第一次使用：初始化项目", start)
    section = readme[start:end]
    pairs = re.findall(r"^#### ([^\n]+)\n(?:(?!^#### ).)*?```text\n(.*?)\n```", section, re.M | re.S)
    prompts = dict(pairs)
    if not PRIMARY.issubset(prompts) or "其他工具或无法原生安装时" not in prompts:
        raise ValueError("README is missing required installation prompts")
    return "window.MEMORY_PROMPTS = " + json.dumps(prompts, ensure_ascii=False, indent=2) + ";\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    content = render()
    if args.check:
        if not OUTPUT.exists() or OUTPUT.read_text(encoding="utf-8") != content:
            print("Website prompts are out of date. Run python tools/build_website.py", file=sys.stderr)
            return 1
        print("Website prompts are current")
    else:
        OUTPUT.write_text(content, encoding="utf-8")
        print("Built", OUTPUT.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
