"""SVG security, accessibility, compatibility, size budget, and independent overflow tests."""

from __future__ import annotations

import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SVG_DIR = REPO_ROOT / "assets" / "generated"
sys.path.insert(0, str(REPO_ROOT / "src"))

from profile_builder.renderers import CARD_DIMENSIONS

NS = {"svg": "http://www.w3.org/2000/svg"}


def independent_upper_bound_width(text: str, font_size: float, bold: bool, mono: bool) -> float:
    """Independent +15% worst-case width estimator (does NOT call svg_primitives)."""
    if mono:
        return len(text) * font_size * 0.65
    avg = 0.61 if bold else 0.56
    return len(text) * font_size * avg * 1.15


class TestSvgSecurityAndLayout(unittest.TestCase):
    def test_expected_svg_inventory_exists(self) -> None:
        for base in CARD_DIMENSIONS:
            for theme in ("light", "dark"):
                p = SVG_DIR / f"{base}-{theme}.svg"
                self.assertTrue(p.exists(), f"Missing generated SVG: {p.name}")

    def test_all_svgs_security_accessibility_and_budget(self) -> None:
        per_theme_bytes = {"light": 0, "dark": 0}
        for svg_path in sorted(SVG_DIR.glob("*.svg")):
            raw = svg_path.read_text(encoding="utf-8")
            size = len(raw.encode("utf-8"))
            self.assertLess(size, 30_000, f"{svg_path.name} exceeds 30KB cap ({size} bytes)")
            theme = "dark" if svg_path.stem.endswith("-dark") else "light"
            per_theme_bytes[theme] += size

            # Valid XML
            root = ET.fromstring(raw)

            # Curated copy must fit cleanly with zero silent ellipsis truncation
            self.assertNotIn("…", raw, f"{svg_path.name} contains truncated ellipsis text")

            # Forbidden constructs for GitHub Camo & Safari safety
            lower = raw.lower()
            for forbidden in (
                "<script",
                "<foreignobject",
                "<fegaussianblur",
                "<filter",
                "javascript:",
                "data:image/",
                "data:font/",
                "@import",
                "http://",
                "https://",
            ):
                if forbidden in ("http://", "https://"):
                    # Only xmlns="http://www.w3.org/2000/svg" is permitted
                    cleaned = raw.replace("http://www.w3.org/2000/svg", "")
                    self.assertNotIn(forbidden, cleaned.lower(), f"{svg_path.name} contains external URL")
                else:
                    self.assertNotIn(forbidden, lower, f"{svg_path.name} contains forbidden construct: {forbidden}")

            # No inline event handlers
            self.assertIsNone(re.search(r"\bon[a-z]+\s*=", lower), f"{svg_path.name} has inline event handler")

            # Exact dimension match
            card_key = svg_path.stem.rsplit("-", 1)[0]
            exp_w, exp_h = CARD_DIMENSIONS[card_key]
            self.assertEqual(int(root.attrib["width"]), exp_w, svg_path.name)
            self.assertEqual(int(root.attrib["height"]), exp_h, svg_path.name)
            self.assertEqual(root.attrib["viewBox"], f"0 0 {exp_w} {exp_h}", svg_path.name)

            # Accessibility tags
            self.assertEqual(root.attrib.get("role"), "img", svg_path.name)
            self.assertTrue(root.attrib.get("aria-label"), svg_path.name)
            self.assertIsNotNone(root.find("svg:title", NS), f"{svg_path.name} missing <title>")
            self.assertIsNotNone(root.find("svg:desc", NS), f"{svg_path.name} missing <desc>")

            # ClipPath present on every card
            clips = root.findall(".//svg:clipPath", NS)
            self.assertGreaterEqual(len(clips), 2, f"{svg_path.name} must define shell & content clipPaths")

            # Reduced motion required whenever @keyframes exist
            if "@keyframes" in raw:
                self.assertIn("prefers-reduced-motion: reduce", raw, f"{svg_path.name} missing reduced-motion rule")
                # Never animate transform on SVG child nodes (Safari divergence)
                self.assertNotIn("transform:", raw.split("<style>")[1].split("</style>")[0])

            # Independent text bounds audit
            for text_el in root.findall(".//svg:text", NS):
                content = "".join(text_el.itertext()).strip()
                if not content:
                    continue
                x = float(text_el.attrib.get("x", "0"))
                fs = float(text_el.attrib.get("font-size", "12"))
                anchor = text_el.attrib.get("text-anchor", "start")
                weight = int(text_el.attrib.get("font-weight", "400"))
                mono = "Mono" in text_el.attrib.get("font-family", "")
                est_w = independent_upper_bound_width(content, fs, weight >= 600, mono)
                if anchor == "start":
                    self.assertLessEqual(
                        x + est_w,
                        exp_w - 6,
                        f"{svg_path.name}: start text '{content}' risks right overflow ({x + est_w:.1f} > {exp_w - 6})",
                    )
                elif anchor == "end":
                    self.assertGreaterEqual(
                        x - est_w,
                        6,
                        f"{svg_path.name}: end text '{content}' risks left overflow ({x - est_w:.1f} < 6)",
                    )

        # Total per-theme SVG budget < 110 KB
        for theme, total in per_theme_bytes.items():
            self.assertLess(total, 110_000, f"Theme {theme} total SVG payload too large: {total} bytes")


if __name__ == "__main__":
    unittest.main()
