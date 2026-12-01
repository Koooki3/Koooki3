"""V3 P0 Data Integrity, Pagination, Partial-Failure Atomic Fallback, Idempotency & Isolation Tests."""

from __future__ import annotations

import json
import sys
import unittest
import urllib.parse
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from profile_builder.fetch import _aggregate_metrics, default_snapshot, fetch_profile_snapshot


class TestFetchV3DataIntegrity(unittest.TestCase):
    def test_total_outage_preserves_entire_snapshot_and_date(self) -> None:
        seed = default_snapshot(date(2026, 11, 30))
        seed["sources"]["user_profile"]["public_repos"] = 28
        seed["sources"]["brimdeck_prs"]["merged_prs"] = 88
        months = [f"2026-{m:02d}" for m in range(1, 13)]
        seed["sources"]["public_commits"]["monthly_by_ym"] = {f"2026-{m:02d}": m * 5 for m in range(1, 13)}
        seed["metrics"] = _aggregate_metrics(seed["sources"], months, seed["metrics"])

        out = fetch_profile_snapshot(
            existing=seed,
            token=None,
            getter=lambda _ep, token=None: None,
            reference_date=date(2026, 12, 1),
            pacer_interval=0.0,
        )
        self.assertEqual(out, seed)

    def test_partial_monthly_commit_failure_is_atomic_and_never_corrupts_history(self) -> None:
        seed = default_snapshot(date(2026, 11, 30))
        prev_months = ["2025-12"] + [f"2026-{m:02d}" for m in range(1, 12)]
        prev_counts = [0, 0, 2, 25, 82, 15, 0, 0, 0, 30, 507, 211]
        seed["sources"]["public_commits"]["monthly_by_ym"] = dict(zip(prev_months, prev_counts))
        seed["metrics"]["window_months"] = prev_months
        seed["metrics"]["monthly_commits"] = prev_counts
        seed["metrics"]["public_commits_12m"] = sum(prev_counts)

        def partial_fail(ep: str, token=None):
            if ep.startswith("search/commits"):
                if "2026-10" in ep:
                    return {"total_count": 0, "incomplete_results": True, "items": []}  # MUST reject!
                return {"total_count": 99, "incomplete_results": False, "items": []}
            return None

        out = fetch_profile_snapshot(
            existing=seed,
            token=None,
            getter=partial_fail,
            reference_date=date(2026, 12, 1),
            refresh_history=True,
            pacer_interval=0.0,
        )
        # Because 2026-10 returned incomplete_results=True, ENTIRE 12-month history must stay intact!
        self.assertEqual(out["metrics"]["monthly_commits"], prev_counts)
        self.assertEqual(out["metrics"]["public_commits_12m"], sum(prev_counts))

    def test_brimdeck_prs_strictly_separated_from_external_prs_and_legitimate_zero_open_allowed(self) -> None:
        seed = default_snapshot(date(2026, 11, 30))
        seed["sources"]["brimdeck_prs"]["open_prs"] = 8
        seed["sources"]["brimdeck_prs"]["merged_prs"] = 88

        def fake_get(ep: str, token=None):
            uep = urllib.parse.unquote(ep)
            if uep == "users/Koooki3":
                return {"login": "Koooki3", "public_repos": 2, "followers": 2}
            if uep.startswith("users/Koooki3/repos") and "page=1" in uep:
                return [
                    {"name": "LEVI", "full_name": "Koooki3/LEVI", "fork": False, "stargazers_count": 4, "forks_count": 0, "language": "Python", "license": {"spdx_id": "Apache-2.0"}, "owner": {"login": "Koooki3"}},
                    {"name": "BrimDeck", "full_name": "Koooki3/BrimDeck", "fork": True, "stargazers_count": 999, "forks_count": 10, "language": "C#", "owner": {"login": "Koooki3"}},
                ]
            if uep == "repos/MoFeng2223/BrimDeck":
                return {"full_name": "MoFeng2223/BrimDeck", "stargazers_count": 1150, "forks_count": 110, "language": "C#", "license": {"spdx_id": "Apache-2.0"}}
            if "repo:MoFeng2223/BrimDeck" in uep and "is:merged" in uep:
                return {"total_count": 88, "incomplete_results": False, "items": [
                    {"html_url": "https://github.com/MoFeng2223/BrimDeck/pull/1", "closed_at": "2026-11-10T00:00:00Z"}
                ]}
            if "repo:MoFeng2223/BrimDeck" in uep and "is:open" in uep:
                # Verified 0 open PRs MUST update to 0 (never stuck at 8!)
                return {"total_count": 0, "incomplete_results": False, "items": []}
            if "-user:Koooki3" in uep and "is:merged" in uep:
                # External PRs total = 95 (> BrimDeck's 88!)
                return {"total_count": 95, "incomplete_results": False, "items": [
                    {"html_url": "https://github.com/other/repo/pull/1", "repository_url": "https://api.github.com/repos/other/repo", "closed_at": "2026-11-12T00:00:00Z"}
                ]}
            if "-user:Koooki3" in uep and "is:open" in uep:
                return {"total_count": 2, "incomplete_results": False, "items": []}
            if uep.startswith("search/commits"):
                # Must exclude self-profile repo Koooki3/Koooki3!
                self.assertIn("-repo:Koooki3/Koooki3", uep)
                return {"total_count": 10, "incomplete_results": False, "items": []}
            return None

        out = fetch_profile_snapshot(
            existing=seed,
            token=None,
            getter=fake_get,
            reference_date=date(2026, 12, 1),
            pacer_interval=0.0,
        )
        # Strict separation: BrimDeck = 88 merged / 0 open, External = 95 merged / 2 open
        self.assertEqual(out["metrics"]["brimdeck_merged_prs"], 88)
        self.assertEqual(out["metrics"]["brimdeck_open_prs"], 0)
        self.assertEqual(out["metrics"]["external_merged_prs"], 95)
        self.assertEqual(out["metrics"]["external_open_prs"], 2)
        # Fork stars NEVER leak into owned_stars
        self.assertEqual(out["metrics"]["owned_original_repos"], 1)
        self.assertEqual(out["metrics"]["owned_stars"], 4)
        self.assertEqual(out["metrics"]["public_commits_12m"], 120)

    def test_unchanged_data_does_not_mutate_updated_date_idempotency(self) -> None:
        seed = default_snapshot(date(2026, 11, 20))
        prev_months = ["2025-12"] + [f"2026-{m:02d}" for m in range(1, 12)]
        seed["sources"]["public_commits"]["monthly_by_ym"] = {m: 0 for m in prev_months}
        seed["metrics"]["window_months"] = prev_months
        seed["metrics"]["monthly_commits"] = [0] * 12
        seed["metrics"]["monthly_brimdeck_prs"] = [0] * 12

        out = fetch_profile_snapshot(
            existing=seed,
            token=None,
            getter=lambda _ep, token=None: None,
            reference_date=date(2026, 12, 15),
            pacer_interval=0.0,
        )
        self.assertEqual(out["updated_date"], "2026-11-20")
        self.assertEqual(json.dumps(out, sort_keys=True), json.dumps(seed, sort_keys=True))


if __name__ == "__main__":
    unittest.main()
