#!/usr/bin/env python3
"""Check the website's liquid-glass resources and adaptation helpers."""
import base64
import re
import subprocess
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "website"


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.assets = []
        self.ranges = {}

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "script" and attrs.get("src"):
            self.assets.append(attrs["src"])
        if tag == "link" and attrs.get("rel") == "stylesheet":
            self.assets.append(attrs["href"])
        if tag == "input" and attrs.get("type") == "range":
            self.ranges[attrs.get("id")] = (attrs.get("min"), attrs.get("max"), attrs.get("value"))


def main():
    page = Page()
    html = (SITE / "index.html").read_text(encoding="utf-8")
    page.feed(html)
    svg = re.search(r'<svg viewBox="0 0 680 410".*?</svg>', html, re.S)
    assert svg, "Missing hero SVG"
    ET.fromstring(svg.group())
    assert len(page.ids) == len(set(page.ids)), "Duplicate HTML or SVG id"
    for asset in page.assets:
        assert (SITE / asset).is_file(), "Missing asset: " + asset
    for kind in ("light", "dark"):
        assert page.ranges["glass-" + kind] == ("0", "1.5", "1")
        ET.parse(SITE / ("glass-scene-" + kind + ".svg"))
    assert "glass-card-sheen" in page.ids and "glass-card-edge" in page.ids
    css = (SITE / "liquid-glass.css").read_text(encoding="utf-8")
    assert chr(92) + "n" not in css, "Unexpected escaped newline in CSS"
    for token in ("prefers-color-scheme: dark", "prefers-reduced-motion: reduce",
                  "prefers-reduced-transparency: reduce", "forced-colors: active",
                  "backdrop-filter:", "--glass-lens", "@property --glass-"):
        assert token in css, "Missing CSS protection: " + token
    script = (SITE / "liquid-glass.js").read_text(encoding="utf-8")
    for path in re.findall(r'from "(\./[^"]+)"', script):
        assert (SITE / path).is_file(), "Missing import: " + path
    for kind in ("light", "dark"):
        assert "glass-scene-" + kind + ".svg" in script
    assert "MIT License" in (SITE / "vendor/GLASSWORK-LICENSE.txt").read_text(encoding="utf-8")
    for script_path in ("liquid-glass.js", "vendor/glasswork-lens.js", "vendor/glasswork-adapt.js"):
        subprocess.run(["node", "--input-type=module", "--check"],
                       input=(SITE / script_path).read_bytes(), check=True)
    source = (SITE / "vendor/glasswork-adapt.js").read_bytes()
    module = "data:text/javascript;base64," + base64.b64encode(source).decode("ascii")
    checks = r"""
import assert from 'node:assert/strict';
const m = await import(process.argv[1]);
assert.equal(m.pickInk(.49, 'dark'), 'dark');
assert.equal(m.pickInk(.54, 'light'), 'light');
assert.equal(m.pickInk(.56, 'light'), 'dark');
assert.equal(m.pickInk(.44, 'dark'), 'light');
const a = m.adapt({ luminance: .6, texture: .4, color: [80, 140, 220] }, 'dark');
assert.ok(a.density >= 0 && a.density <= 1 && a.saturate >= .45 && a.saturate <= 1);
assert.ok(m.tintFloor(.25, .3, 'dark', 1) > m.tintFloor(.85, .02, 'dark', 1));
assert.ok(m.contrast([0, 0, 0], [255, 255, 255]) >= 20);
"""
    subprocess.run(["node", "--input-type=module", "-e", checks, module], check=True)
    print("Website liquid-glass checks passed")


if __name__ == "__main__":
    main()

