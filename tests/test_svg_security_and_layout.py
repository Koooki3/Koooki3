"""V3 SVG security, WCAG 2.2.2 finite motion, reduced-motion dual-layer, WebP & payload budget tests."""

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

from profile_builder.renderers import SHOWCASE_STATIC_DIMENSIONS, SVG_DIMENSIONS
from profile_builder.signal_viz import dct2_symmetric_trend

NS = {"svg": "http://www.w3.org/2000/svg"}


class TestV3SvgSecurityMotionAndBudget(unittest.TestCase):
    def test_expected_v3_asset_inventory(self) -> None:
        for base in SVG_DIMENSIONS:
            for theme in ("light", "dark"):
                self.assertTrue((SVG_DIR / f"{base}-{theme}.svg").exists(), f"Missing {base}-{theme}.svg")
        for base in SHOWCASE_STATIC_DIMENSIONS:
            for theme in ("light", "dark"):
                self.assertTrue((SHOWCASE_DIR / f"{base}-{theme}.webp").exists(), f"Missing {base}-{theme}.webp")
        for motion in ("levi-dualcam-motion.webp", "brimdeck-island-motion.webp"):
            p = SHOWCASE_DIR / motion
            self.assertTrue(p.exists(), f"Missing motion demo: {motion}")
            self.assertLessEqual(p.stat().st_size, 1_200_000, f"{motion} exceeds 1.2 MB ceiling")

    def test_svgs_security_wcag222_finite_motion_and_mobile_font_floor(self) -> None:
        for svg_path in sorted(SVG_DIR.glob("*.svg")):
            raw = svg_path.read_text(encoding="utf-8")
            size = len(raw.encode("utf-8"))
            card_key = svg_path.stem.rsplit("-", 1)[0]
            max_cap = 85_000 if card_key == "hero" else 25_000
            self.assertLessEqual(size, max_cap, f"{svg_path.name} exceeds {max_cap} B ({size} B)")

            root = ET.fromstring(raw)
            lower = raw.lower()
            for forbidden in (
                "<script",
                "<foreignobject",
                "<fegaussianblur",
                "<filter",
                "<mpath",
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

            # Mobile font-size floor check: >= 17px on Hero (832px), >= 14px on Topology (832px), >= 13px on 400px panels
            min_fs = 17.0 if card_key == "hero" else (14.0 if card_key == "agent-ecosystem" else 13.0)
            for t_el in root.findall(".//svg:text", NS):
                fs = float(t_el.attrib.get("font-size", "0"))
                self.assertGreaterEqual(
                    fs,
                    min_fs,
                    f"{svg_path.name}: font-size {fs}px < {min_fs}px mobile legibility floor ({''.join(t_el.itertext())})",
                )

            if card_key == "hero":
                # WCAG 2.2.2 Pause, Stop, Hide: finite <= 5.0s animation + prefers-reduced-motion static layer
                self.assertIn("prefers-reduced-motion: reduce", raw)
                self.assertIn('class="motion-layer"', raw)
                self.assertIn('class="static-layer"', raw)
                self.assertNotIn('repeatCount="indefinite"', raw, "Hero must use finite <= 5s settle for WCAG 2.2.2")
                for dur_m in re.findall(r'dur="([0-9.]+)s"', raw):
                    self.assertLessEqual(float(dur_m), 5.0, f"Hero animation dur {dur_m}s exceeds WCAG 2.2.2 5s limit")
            else:
                # All non-Hero SVGs strictly static (zero off-screen wasted motion)
                self.assertNotIn("<animate", lower, f"Static SVG {svg_path.name} must not animate")
                self.assertNotIn("@keyframes", lower, f"Static SVG {svg_path.name} must not animate")

    def test_dct2_symmetric_trend_has_no_periodic_wraparound_artifact(self) -> None:
        # Step signal: quiet start [0,0,0,0,0,0,0,0,0,0, 400, 400] -> left edge MUST NOT curl high like periodic DFT!
        pts = dct2_symmetric_trend([0.0] * 10 + [400.0, 400.0], max_k=3, out_steps=44)
        left_edge = pts[0][1]
        right_edge = pts[-1][1]
        self.assertLess(left_edge, 35.0, f"Left edge curled up ({left_edge:.1f}) — wraparound artifact!")
        self.assertGreater(right_edge, 220.0)

    def test_initial_active_theme_payload_under_300kb(self) -> None:
        for theme in ("light", "dark"):
            svg_b = sum(p.stat().st_size for p in SVG_DIR.glob(f"*-{theme}.svg"))
            plate_b = sum((SHOWCASE_DIR / f"{k}-{theme}.webp").stat().st_size for k in SHOWCASE_STATIC_DIMENSIONS)
            self.assertLess(svg_b + plate_b, 300_000, f"Theme {theme} initial load too large: {svg_b + plate_b:,} B")


if __name__ == "__main__":
    unittest.main()
