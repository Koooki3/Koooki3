"""Integrity and GitHub rendering compliance tests for README.md."""

from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
README_PATH = REPO_ROOT / "README.md"
sys.path.insert(0, str(REPO_ROOT / "src"))

from profile_builder.renderers import CARD_DIMENSIONS


class TestReadmeIntegrity(unittest.TestCase):
    def setUp(self) -> None:
        self.text = README_PATH.read_text(encoding="utf-8")

    def test_no_stripped_attributes(self) -> None:
        self.assertNotIn("style=", self.text.lower())
        self.assertNotIn("class=", self.text.lower())
        self.assertNotIn("<script", self.text.lower())

    def test_all_asset_references_exist_and_match_dimensions(self) -> None:
        srcsets = re.findall(r'srcset="([^"]+)"', self.text)
        srcs = re.findall(r'<img[^>]+src="([^"]+)"', self.text)
        self.assertGreaterEqual(len(srcsets), 22)
        self.assertGreaterEqual(len(srcs), 11)

        for rel in srcsets + srcs:
            self.assertFalse(rel.startswith("/"), f"Use relative path without leading slash: {rel}")
            self.assertTrue((REPO_ROOT / rel).exists(), f"Missing referenced asset: {rel}")

        img_tags = re.findall(r"<img\b[^>]+>", self.text)
        self.assertEqual(len(img_tags), 11)
        for tag in img_tags:
            w_m = re.search(r'width="(\d+)"', tag)
            h_m = re.search(r'height="(\d+)"', tag)
            alt_m = re.search(r'alt="([^"]+)"', tag)
            src_m = re.search(r'src="([^"]+)"', tag)
            self.assertIsNotNone(w_m, f"Missing explicit width: {tag}")
            self.assertIsNotNone(h_m, f"Missing explicit height: {tag}")
            self.assertIsNotNone(alt_m, f"Missing alt attribute: {tag}")
            self.assertGreaterEqual(len(alt_m.group(1)), 20, f"Alt text too brief: {tag}")
            card_key = Path(src_m.group(1)).stem.rsplit("-", 1)[0]
            exp_w, exp_h = CARD_DIMENSIONS[card_key]
            self.assertEqual(int(w_m.group(1)), exp_w, card_key)
            self.assertEqual(int(h_m.group(1)), exp_h, card_key)

    def test_paired_rows_fit_github_desktop_container(self) -> None:
        # GitHub Profile .Box-body.p-4 desktop usable width is ~846px
        blocks = re.findall(r"<p align=\"center\">(.*?)</p>", self.text, flags=re.DOTALL)
        self.assertGreaterEqual(len(blocks), 7)
        for block in blocks:
            # No blank lines inside <a><picture> blocks
            self.assertNotIn("\n\n", block.strip(), "Blank line inside <p> breaks CommonMark HTML block")
            widths = [int(w) for w in re.findall(r'width="(\d+)"', block)]
            if len(widths) == 2:
                self.assertLessEqual(sum(widths) + 12, 846, f"Paired row exceeds 846px GitHub limit: {widths}")

    def test_upstream_attribution_is_explicit(self) -> None:
        self.assertIn("MoFeng2223/BrimDeck", self.text)
        self.assertIn("@MoFeng2223", self.text)


if __name__ == "__main__":
    unittest.main()
