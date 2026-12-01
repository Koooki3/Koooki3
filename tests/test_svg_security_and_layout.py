"""V2 SVG security, SMIL reduced-motion fallback, accessibility, size cap, and layout bounds tests."""

from __future__ import annotations

import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SVG_DIR = REPO_ROOT / "assets" / "generated"
SHOWCASE_DIR = REPO_ROOT / "assets" / "showcase"
sys.path.insert(0, str(REPO_ROOT / "src"))

from profile_builder.renderers import SHOWCASE_DIMENSIONS, SVG_DIMENSIONS

NS = {"svg": "http://www.w3.org/2000/svg"}


class TestV2SvgSecurityAndBudget(unittest.TestCase):
    def test_expected_v2_asset_inventory(self) -> None:
        for base in SVG_DIMENSIONS:
            for theme in ("light", "dark"):
                self.assertTrue((SVG_DIR / f"{base}-{theme}.svg").exists(), f"Missing {base}-{theme}.svg")
        for base in SHOWCASE_DIMENSIONS:
            for theme in ("light", "dark"):
                self.assertTrue((SHOWCASE_DIR / f"{base}-{theme}.webp").exists(), f"Missing {base}-{theme}.webp")

    def test_svgs_security_smil_reduced_motion_and_size(self) -> None:
        animated_svgs = {"hero", "agent-ecosystem"}
        for svg_path in sorted(SVG_DIR.glob("*.svg")):
            raw = svg_path.read_text(encoding="utf-8")
            size = len(raw.encode("utf-8"))
            card_key = svg_path.stem.rsplit("-", 1)[0]
            max_cap = 36_000 if card_key == "hero" else 25_000
            self.assertLessEqual(size, max_cap, f"{svg_path.name} exceeds {max_cap} B ({size} B)")

            root = ET.fromstring(raw)
            lower = raw.lower()
            for forbidden in (
                "<script",
                "<foreignobject",
                "<fegaussianblur",
                "<filter",
                "<mpath",  # Safari <animateMotion><mpath> bug forbidden
                "javascript:",
                "data:image/",
                "data:font/",
                "@import",
            ):
                self.assertNotIn(forbidden, lower, f"{svg_path.name} contains forbidden {forbidden}")

            cleaned = raw.replace("http://www.w3.org/2000/svg", "")
            self.assertNotIn("http://", cleaned.lower())
            self.assertNotIn("https://", cleaned.lower())
            self.assertIsNone(re.search(r"\bon[a-z]+\s*=", lower), svg_path.name)

            exp_w, exp_h = SVG_DIMENSIONS[card_key]
            self.assertEqual(int(root.attrib["width"]), exp_w)
            self.assertEqual(int(root.attrib["height"]), exp_h)
            self.assertEqual(root.attrib["viewBox"], f"0 0 {exp_w} {exp_h}")
            self.assertEqual(root.attrib.get("role"), "img")
            self.assertTrue(root.attrib.get("aria-label"))
            self.assertIsNotNone(root.find("svg:title", NS))
            self.assertIsNotNone(root.find("svg:desc", NS))

            # Verify strict SMIL reduced-motion dual-layer fallback on animated SVGs, and 0 animations on static SVGs
            if card_key in animated_svgs:
                self.assertIn("prefers-reduced-motion: reduce", raw, svg_path.name)
                self.assertIn('class="motion-layer"', raw, svg_path.name)
                self.assertIn('class="static-layer"', raw, svg_path.name)
            else:
                self.assertNotIn("<animate", lower, f"Static SVG {svg_path.name} must not animate")
                self.assertNotIn("@keyframes", lower, f"Static SVG {svg_path.name} must not animate")

    def test_total_active_theme_media_payload_well_under_2mb(self) -> None:
        for theme in ("light", "dark"):
            svg_bytes = sum(p.stat().st_size for p in SVG_DIR.glob(f"*-{theme}.svg"))
            webp_bytes = sum(p.stat().st_size for p in SHOWCASE_DIR.glob(f"*-{theme}.webp"))
            total = svg_bytes + webp_bytes
            # Adversarial target: active theme total < 400 KB (5x stricter than 2 MB brief ceiling)
            self.assertLess(total, 400_000, f"Theme {theme} active media payload too large: {total:,} B")


if __name__ == "__main__":
    unittest.main()
