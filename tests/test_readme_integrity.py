"""V2 Integrity, text-budget subtraction, accessibility, and GitHub sanitizer tests for README.md."""

from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
README_PATH = REPO_ROOT / "README.md"
sys.path.insert(0, str(REPO_ROOT / "src"))

from profile_builder.renderers import SHOWCASE_DIMENSIONS, SVG_DIMENSIONS


class TestReadmeIntegrityV2(unittest.TestCase):
    def setUp(self) -> None:
        self.text = README_PATH.read_text(encoding="utf-8")

    def test_no_stripped_or_unsafe_attributes(self) -> None:
        self.assertNotIn("style=", self.text.lower())
        self.assertNotIn("class=", self.text.lower())
        self.assertNotIn("<script", self.text.lower())
        # Never use compound media queries stripped by GitHub sanitizer
        self.assertNotIn("prefers-reduced-motion", self.text.lower())
        # HTML comments inside Markdown backticks render literally on GitHub!
        for code_span in re.findall(r"`[^`]+`", self.text):
            self.assertNotIn("<!--", code_span, f"HTML comment inside inline code renders literally: {code_span}")

    def test_all_media_assets_exist_and_match_dimensions(self) -> None:
        srcsets = re.findall(r'srcset="([^"]+)"', self.text)
        srcs = re.findall(r'<img[^>]+src="([^"]+)"', self.text)
        self.assertEqual(len(srcsets), 10)  # 5 visual plates/SVGs x 2 themes
        self.assertEqual(len(srcs), 5)

        for rel in srcsets + srcs:
            self.assertFalse(rel.startswith("/"), f"Use relative path without leading slash: {rel}")
            self.assertTrue((REPO_ROOT / rel).exists(), f"Missing referenced asset: {rel}")

        all_dims = {**SVG_DIMENSIONS, **SHOWCASE_DIMENSIONS}
        img_tags = re.findall(r"<img\b[^>]+>", self.text)
        self.assertEqual(len(img_tags), 5)
        for tag in img_tags:
            w_m = re.search(r'width="(\d+)"', tag)
            h_m = re.search(r'height="(\d+)"', tag)
            alt_m = re.search(r'alt="([^"]+)"', tag)
            src_m = re.search(r'src="([^"]+)"', tag)
            self.assertIsNotNone(w_m)
            self.assertIsNotNone(h_m)
            self.assertIsNotNone(alt_m)
            self.assertGreaterEqual(len(alt_m.group(1)), 30, f"Alt text too brief: {tag}")
            key = Path(src_m.group(1)).stem.rsplit("-", 1)[0]
            exp_w, exp_h = all_dims[key]
            self.assertEqual(int(w_m.group(1)), exp_w, key)
            self.assertEqual(int(h_m.group(1)), exp_h, key)
            self.assertLessEqual(int(w_m.group(1)), 846)

    def test_radical_visible_text_subtraction(self) -> None:
        # Strip collapsed <details> archive + HTML tags/comments to count visible first-screen prose words
        visible = re.sub(r"<details>.*?</details>", "", self.text, flags=re.DOTALL)
        visible = re.sub(r"<!--.*?-->", "", visible, flags=re.DOTALL)
        visible = re.sub(r"<[^>]+>", " ", visible)
        visible = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", visible)
        words = re.findall(r"[A-Za-z0-9@][A-Za-z0-9@_.-]*", visible)
        # V1 had ~420 visible words; V2 enforces >= 60% reduction (<= 170 visible words)
        self.assertLessEqual(len(words), 170, f"Too much visible text ({len(words)} words > 170)")

    def test_explicit_upstream_attribution_and_details_archive(self) -> None:
        self.assertIn("MoFeng2223/BrimDeck", self.text)
        self.assertIn("@MoFeng2223/BrimDeck", self.text)
        self.assertIn("<details>", self.text)
        self.assertIn("<summary>", self.text)


if __name__ == "__main__":
    unittest.main()
