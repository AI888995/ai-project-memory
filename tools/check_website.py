#!/usr/bin/env python3
"""Validate the static website before publishing to GitHub Pages."""
import hashlib
import json
import re
import shutil
import subprocess
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "website"


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.references = []
        self.tabs = set()
        self.duplicates = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        identifier = attrs.get("id")
        if identifier:
            if identifier in self.ids:
                self.duplicates.append(identifier)
            self.ids.add(identifier)
        if tag == "button" and attrs.get("role") == "tab":
            self.tabs.add(attrs.get("data-tool"))
        for name in ("src", "href"):
            if attrs.get(name):
                self.references.append(attrs[name])

    handle_startendtag = handle_starttag


def main():
    page = Page()
    page.feed((SITE / "index.html").read_text(encoding="utf-8"))
    assert not page.duplicates, "Duplicate IDs: " + repr(page.duplicates)
    assert {"features", "install", "guide", "memory-scene", "tool-panel",
            "prompt-lines", "copy-prompt", "theme-select", "motion-toggle",
            "glass-light", "glass-dark"}.issubset(page.ids), "Missing page controls"
    for reference in page.references:
        url = urlsplit(reference)
        if url.scheme or url.netloc:
            continue
        if url.path:
            path = (SITE / unquote(url.path)).resolve()
            assert SITE.resolve() in path.parents and path.is_file(), "Missing file: " + reference
        elif url.fragment:
            assert url.fragment in page.ids, "Missing anchor: " + reference

    prompt_source = (SITE / "prompts.js").read_text(encoding="utf-8")
    prompts = json.loads(prompt_source[len("window.MEMORY_PROMPTS = "):].strip().rstrip(";"))
    assert page.tabs - {"other"} <= set(prompts), "Missing installation prompt"
    assert "其他工具或无法原生安装时" in prompts, "Missing manual installation prompt"

    for asset in ("memory-core.webp", "shared-files.webp", "context-orbit.webp", "handoff.webp"):
        assert (SITE / "assets" / asset).stat().st_size > 1000, "Invalid artwork: " + asset
    for path in ("vendor/three/three.module.min.js", "vendor/three/three.core.min.js",
                 "vendor/three/LICENSE", "vendor/glasswork-lens.js", "vendor/GLASSWORK-LICENSE.txt"):
        assert (SITE / path).is_file(), "Missing vendor resource: " + path

    css_bytes = (SITE / "styles.css").read_bytes()
    rev = hashlib.sha256(css_bytes).hexdigest()[:12]
    assert "styles.css?rev=" + rev in page.references, "Update the stylesheet cache revision"
    css = css_bytes.decode("utf-8")
    for feature in ("prefers-reduced-motion", "prefers-reduced-transparency", "forced-colors",
                    ':root[data-theme="light"]', ".feature-card", ".install-workspace"):
        assert feature in css, "Missing style feature: " + feature

    node = shutil.which("node")
    if node:
        for name in ("app.js", "site-effects.js", "memory-scene.js", "glass-effects.js"):
            source = (SITE / name).read_text(encoding="utf-8")
            subprocess.run([node, "--input-type=module", "--check"], input=source, text=True, check=True)
    else:
        print("Node.js unavailable, skipping JavaScript syntax checks.")
    print("Website checks passed")


if __name__ == "__main__":
    main()
