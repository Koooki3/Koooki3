"""Unit tests for resilient GitHub REST fallback, sanity guards, and strict ownership separation."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from profile_builder.fetch import default_snapshot, fetch_profile_snapshot


class TestFetchFallbackAndTruthfulness(unittest.TestCase):
    def test_total_api_outage_preserves_existing_snapshot(self) -> None:
        seed = default_snapshot()
        seed["profile"]["public_repos"] = 28
        seed["profile"]["owned_original_repos"] = 19
        seed["upstream_spotlight"]["merged_prs"] = 88
        seed["upstream_spotlight"]["stars"] = 1105

        result = fetch_profile_snapshot(existing=seed, token=None, getter=lambda _ep, token=None: None)
        self.assertEqual(result, seed)

    def test_incomplete_search_results_rejected_without_clobbering(self) -> None:
        seed = default_snapshot()
        seed["upstream_spotlight"]["merged_prs"] = 88
        seed["open_source"]["total_merged_external_prs"] = 88

        def fake_get(endpoint: str, token=None):
            if endpoint.startswith("search/issues"):
                return {"total_count": 0, "incomplete_results": True, "items": []}
            return None

        result = fetch_profile_snapshot(existing=seed, token=None, getter=fake_get)
        self.assertEqual(result["upstream_spotlight"]["merged_prs"], 88)
        self.assertEqual(result["open_source"]["total_merged_external_prs"], 88)

    def test_sanity_guard_refuses_zero_drop_and_excludes_forks_from_owned_stars(self) -> None:
        seed = default_snapshot()
        seed["upstream_spotlight"]["merged_prs"] = 88

        def fake_get(endpoint: str, token=None):
            if endpoint == "users/Koooki3":
                return {"login": "Koooki3", "public_repos": 3, "followers": 5}
            if endpoint.startswith("users/Koooki3/repos"):
                return [
                    {
                        "name": "LEVI",
                        "full_name": "Koooki3/LEVI",
                        "fork": False,
                        "stargazers_count": 3,
                        "forks_count": 1,
                        "language": "Python",
                        "license": {"spdx_id": "Apache-2.0"},
                        "pushed_at": "2026-11-19T00:00:00Z",
                        "owner": {"login": "Koooki3"},
                    },
                    {
                        "name": "BrimDeck",
                        "full_name": "Koooki3/BrimDeck",
                        "fork": True,  # Fork MUST be excluded from owned counts & owned stars
                        "stargazers_count": 999,
                        "forks_count": 50,
                        "language": "C#",
                        "pushed_at": "2026-11-30T00:00:00Z",
                        "owner": {"login": "Koooki3"},
                    },
                ]
            if endpoint == "repos/MoFeng2223/BrimDeck":
                return {
                    "full_name": "MoFeng2223/BrimDeck",
                    "stargazers_count": 1200,
                    "forks_count": 110,
                    "language": "C#",
                    "license": {"spdx_id": "Apache-2.0"},
                }
            if "repo:MoFeng2223/BrimDeck" in endpoint and "is:merged" in endpoint:
                return {"total_count": 0, "incomplete_results": False, "items": []}
            return None

        result = fetch_profile_snapshot(existing=seed, token=None, getter=fake_get)
        # Only non-fork owned repo counted, and fork/upstream stars never leak into owned_stars
        self.assertEqual(result["profile"]["owned_original_repos"], 1)
        self.assertEqual(result["profile"]["owned_stars"], 3)
        self.assertEqual(result["upstream_spotlight"]["stars"], 1200)
        # Sanity guard blocks transient 88 -> 0 drop
        self.assertEqual(result["upstream_spotlight"]["merged_prs"], 88)


if __name__ == "__main__":
    unittest.main()
