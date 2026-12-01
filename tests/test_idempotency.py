"""Idempotency & determinism tests for the profile asset generator."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from profile_builder.build import DEFAULT_OUTPUT_DIR, DEFAULT_SNAPSHOT_PATH, build_profile


class TestBuildIdempotency(unittest.TestCase):
    def test_committed_assets_match_snapshot(self) -> None:
        result = build_profile(offline=True, check_only=True)
        self.assertEqual(result["changed"], [], f"Stale assets out of sync with snapshot: {result['changed']}")
        self.assertEqual(len(result["unchanged"]), 22)

    def test_repeated_offline_builds_are_byte_identical(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "generated"
            first = build_profile(offline=True, snapshot_path=DEFAULT_SNAPSHOT_PATH, output_dir=out_dir)
            self.assertEqual(len(first["changed"]), 22)
            second = build_profile(offline=True, snapshot_path=DEFAULT_SNAPSHOT_PATH, output_dir=out_dir)
            self.assertEqual(second["changed"], [])
            self.assertEqual(len(second["unchanged"]), 22)

            for svg in sorted(DEFAULT_OUTPUT_DIR.glob("*.svg")):
                self.assertEqual(svg.read_bytes(), (out_dir / svg.name).read_bytes(), svg.name)


if __name__ == "__main__":
    unittest.main()
