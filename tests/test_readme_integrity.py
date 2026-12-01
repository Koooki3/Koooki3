"""V3 Integrity, lazy-loaded motion syntax, scope consistency, and GitHub sanitizer tests for README.md."""

from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
README_PATH = REPO_ROOT / "README.md"
sys.path.insert(0, str(REPO_ROOT / "src"))

from profile_builder.renderers import SHOWCASE_STATIC_DIMENSIONS, SVG_DIMENSIONS


class TestReadmeIntegrityV3(unittest.TestCase):
    def setUp(self) -> None:
        self.text = README_PATH.read_text(encoding="utf-8")

    def test_no_stripped_attributes_or_comments_in_backticks(self) -> None:
        self.assertNotIn("style=", self.text.lower())
        self.assertNotIn("class=", self.text.lower())
        self.assertNotIn("<script", self.text.lower())
        self.assertNotIn("prefers-reduced-motion", self.text.lower())
        for code_span in re.findall(r"`[^`]+`", self.text):
            self.assertNotIn("<!--", code_span, f"HTML comment inside inline code renders literally: {code_span}")

    def test_all_media_assets_exist_match_dimensions_and_fit_desktop(self) -> None:
        srcsets = re.findall(r'srcset="([^"]+)"', self.text)
        srcs = re.findall(r'<img[^>]+src="([^"]+)"', self.text)
        self.assertEqual(len(srcsets), 12)  # 6 visual <picture> elements x 2 themes
        self.assertEqual(len(srcs), 6)

        for rel in srcsets + srcs:
            self.assertFalse(rel.startswith("/"))
            self.assertTrue((REPO_ROOT / rel).exists(), f"Missing referenced asset: {rel}")

        all_dims = {**SVG_DIMENSIONS, **SHOWCASE_STATIC_DIMENSIONS}
        img_tags = re.findall(r"<img\b[^>]+>", self.text)
        self.assertEqual(len(img_tags), 6)
        for tag in img_tags:
            w_m = re.search(r'width="(\d+)"', tag)
            h_m = re.search(r'height="(\d+)"', tag)
            alt_m = re.search(r'alt="([^"]+)"', tag)
            src_m = re.search(r'src="([^"]+)"', tag)
            self.assertIsNotNone(w_m)
            self.assertIsNotNone(h_m)
            self.assertIsNotNone(alt_m)
            self.assertGreaterEqual(len(alt_m.group(1)), 30)
            key = Path(src_m.group(1)).stem.rsplit("-", 1)[0]
            exp_w, exp_h = all_dims[key]
            self.assertEqual(int(w_m.group(1)), exp_w, key)
            self.assertEqual(int(h_m.group(1)), exp_h, key)

        # Verify paired 400px Signal row fits <= 846px desktop container with single space
        for block in re.findall(r'<p align="center">(.*?)</p>', self.text, flags=re.DOTALL):
            widths = [int(w) for w in re.findall(r'width="(\d+)"', block)]
            if len(widths) == 2:
                self.assertLessEqual(sum(widths) + 10, 846)

    def test_motion_demos_use_relative_markdown_inside_details_for_github_lazy_loading(self) -> None:
        md_imgs = re.findall(r"!\[[^\]]+\]\(([^)]+)\)", self.text)
        self.assertIn("assets/showcase/levi-dualcam-motion.webp", md_imgs)
        self.assertIn("assets/showcase/brimdeck-island-motion.webp", md_imgs)
        for rel in md_imgs:
            self.assertFalse(rel.startswith("http"), "Motion clips must be relative repo paths (no Camo strip)")
            self.assertTrue((REPO_ROOT / rel).exists(), f"Missing motion clip: {rel}")

    def test_radical_visible_text_subtraction_and_scope_consistency(self) -> None:
        visible = re.sub(r"<details>.*?</details>", "", self.text, flags=re.DOTALL)
        visible = re.sub(r"<!--.*?-->", "", visible, flags=re.DOTALL)
        visible = re.sub(r"<[^>]+>", " ", visible)
        visible = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", visible)
        words = re.findall(r"[A-Za-z0-9@][A-Za-z0-9@_.-]*", visible)
        self.assertLessEqual(len(words), 185, f"Visible text too dense ({len(words)} words > 185)")
        # Scope consistency markers present
        self.assertIn("METRIC:BRIMDECK_MERGED_PRS:START", self.text)
        self.assertIn("METRIC:BRIMDECK_OPEN_PRS:START", self.text)
        self.assertIn("METRIC:EXTERNAL_MERGED_PRS:START", self.text)
        self.assertIn("METRIC:EXTERNAL_OPEN_PRS:START", self.text)
        self.assertIn("METRIC:PUBLIC_COMMITS_12M:START", self.text)


if __name__ == "__main__":
    unittest.main()
