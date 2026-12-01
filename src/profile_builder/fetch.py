"""Resilient, zero-PAT GitHub REST fetcher with per-field fallback and sanity guards."""

from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from copy import deepcopy
from pathlib import Path
from typing import Any

from .config import GITHUB_USERNAME, TRACKED_OWNED_REPOS, UPSTREAM_SPOTLIGHT_REPO

API_BASE = "https://api.github.com"
DEFAULT_TIMEOUT = 12
MAX_RETRIES = 3


def default_snapshot() -> dict[str, Any]:
    """Minimal safe baseline schema when no snapshot exists yet."""
    return {
        "username": GITHUB_USERNAME,
        "profile": {
            "public_repos": 0,
            "owned_original_repos": 0,
            "owned_stars": 0,
            "followers": 0,
        },
        "featured_repos": {
            repo: {
                "stars": 0,
                "forks": 0,
                "language": "Python",
                "license": "Open Source",
                "pushed_month": "",
            }
            for repo in TRACKED_OWNED_REPOS
        },
        "upstream_spotlight": {
            "repo": UPSTREAM_SPOTLIGHT_REPO,
            "stars": 0,
            "forks": 0,
            "language": "C#",
            "license": "Apache-2.0",
            "merged_prs": 0,
            "open_prs": 0,
        },
        "open_source": {
            "total_merged_external_prs": 0,
            "total_open_external_prs": 0,
            "external_repos_contributed": [],
        },
        "activity_cadence": {
            "months": [],
            "counts": [],
        },
    }


def load_snapshot(path: Path) -> dict[str, Any]:
    """Load existing snapshot JSON, returning default schema if absent."""
    if not path.exists():
        return default_snapshot()
    return json.loads(path.read_text(encoding="utf-8"))


def save_snapshot(path: Path, data: dict[str, Any]) -> bool:
    """Write canonical sorted JSON deterministically. Returns True if file changed."""
    path.parent.mkdir(parents=True, exist_ok=True)
    rendered = json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    if path.exists() and path.read_text(encoding="utf-8") == rendered:
        return False
    path.write_text(rendered, encoding="utf-8", newline="\n")
    return True


def _build_headers(token: str | None) -> dict[str, str]:
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "Koooki3-Profile-Builder/1.0",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def github_get_json(
    endpoint: str,
    token: str | None = None,
    timeout: int = DEFAULT_TIMEOUT,
    retries: int = MAX_RETRIES,
) -> Any | None:
    """GET a GitHub REST JSON endpoint with retry/backoff; returns None on failure."""
    url = endpoint if endpoint.startswith("http") else f"{API_BASE}/{endpoint.lstrip('/')}"
    headers = _build_headers(token)
    for attempt in range(retries):
        req = urllib.request.Request(url, headers=headers, method="GET")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                if resp.status == 200:
                    return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            if exc.code in (403, 429):
                remaining = exc.headers.get("X-RateLimit-Remaining")
                if remaining == "0":
                    print(f"[fetch] Rate limit exhausted on {endpoint}", file=sys.stderr)
                    return None
            if exc.code == 404:
                print(f"[fetch] 404 Not Found: {endpoint}", file=sys.stderr)
                return None
            if attempt == retries - 1:
                print(f"[fetch] HTTP {exc.code} on {endpoint}", file=sys.stderr)
                return None
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            if attempt == retries - 1:
                print(f"[fetch] Error on {endpoint}: {exc}", file=sys.stderr)
                return None
        time.sleep(min(2 ** attempt, 4))
    return None


def _extract_month(iso_ts: str | None) -> str:
    if not iso_ts or len(iso_ts) < 7:
        return ""
    return iso_ts[:7]


def _build_12_month_window(anchor_month: str) -> list[str]:
    """Return 12 chronological YYYY-MM labels ending at anchor_month."""
    year, month = int(anchor_month[:4]), int(anchor_month[5:7])
    months: list[str] = []
    for offset in range(11, -1, -1):
        total = year * 12 + (month - 1) - offset
        y, m = divmod(total, 12)
        months.append(f"{y:04d}-{m + 1:02d}")
    return months


def _search_merged_prs_paginated(
    query: str,
    token: str | None,
    getter=github_get_json,
    max_pages: int = 3,
) -> tuple[int | None, list[dict[str, Any]]]:
    """Fetch search/issues results safely; reject incomplete_results."""
    encoded = urllib.parse.quote(query, safe=":+")
    items: list[dict[str, Any]] = []
    total_count: int | None = None
    for page in range(1, max_pages + 1):
        data = getter(f"search/issues?q={encoded}&per_page=100&page={page}&sort=created&order=desc", token=token)
        if not isinstance(data, dict) or data.get("incomplete_results") is True:
            return None, []
        if "total_count" not in data or not isinstance(data.get("items"), list):
            return None, []
        total_count = int(data["total_count"])
        batch = data["items"]
        items.extend(batch)
        if len(items) >= total_count or len(batch) < 100:
            break
    return total_count, items


def _sanity_guard_non_zero(prev: int, candidate: int, field_name: str) -> int:
    """Prevent transient API anomalies from zeroing out previously non-zero metrics."""
    if prev > 0 and candidate == 0:
        print(f"[fetch] Sanity guard preserved {field_name}={prev} (refused drop to 0)", file=sys.stderr)
        return prev
    return candidate


def fetch_profile_snapshot(
    existing: dict[str, Any] | None = None,
    token: str | None = None,
    getter=github_get_json,
) -> dict[str, Any]:
    """Fetch live GitHub REST data and merge per-field over existing snapshot safely."""
    base = deepcopy(existing) if existing else default_snapshot()
    resolved_token = token if token is not None else (os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN"))
    activity_months: Counter[str] = Counter()

    # 1. User profile summary
    user = getter(f"users/{GITHUB_USERNAME}", token=resolved_token)
    if isinstance(user, dict) and user.get("login", "").lower() == GITHUB_USERNAME.lower():
        prev_public = int(base["profile"].get("public_repos", 0))
        base["profile"]["public_repos"] = _sanity_guard_non_zero(
            prev_public, int(user.get("public_repos", prev_public)), "public_repos"
        )
        base["profile"]["followers"] = int(user.get("followers", base["profile"].get("followers", 0)))

    # 2. Owned public repositories (strictly filtered: owner == Koooki3 and not fork)
    repos = getter(f"users/{GITHUB_USERNAME}/repos?per_page=100&type=owner&sort=pushed", token=resolved_token)
    if isinstance(repos, list) and len(repos) > 0:
        owned_non_forks = [
            r for r in repos
            if isinstance(r, dict)
            and not r.get("fork", False)
            and (r.get("owner") or {}).get("login", "").lower() == GITHUB_USERNAME.lower()
        ]
        prev_owned = int(base["profile"].get("owned_original_repos", 0))
        base["profile"]["owned_original_repos"] = _sanity_guard_non_zero(
            prev_owned, len(owned_non_forks), "owned_original_repos"
        )
        # Strict anti-overclaiming: sum stars ONLY from owned non-fork repositories
        owned_stars = sum(int(r.get("stargazers_count", 0)) for r in owned_non_forks)
        base["profile"]["owned_stars"] = owned_stars

        repo_by_full = {r.get("full_name", "").lower(): r for r in owned_non_forks}
        for repo_slug in TRACKED_OWNED_REPOS:
            match = repo_by_full.get(repo_slug.lower())
            if match:
                prev_entry = base["featured_repos"].get(repo_slug, {})
                lic = (match.get("license") or {}).get("spdx_id")
                if not lic or lic == "NOASSERTION":
                    lic = prev_entry.get("license") or "Open Source"
                base["featured_repos"][repo_slug] = {
                    "stars": int(match.get("stargazers_count", 0)),
                    "forks": int(match.get("forks_count", 0)),
                    "language": match.get("language") or prev_entry.get("language") or "Python",
                    "license": lic,
                    "pushed_month": _extract_month(match.get("pushed_at")),
                }

        for r in owned_non_forks:
            # Exclude self-profile repo from shipping cadence so automation commits never distort it
            if r.get("name", "").lower() == GITHUB_USERNAME.lower():
                continue
            m = _extract_month(r.get("pushed_at"))
            if m:
                activity_months[m] += 2  # Active repository shipping weight

    # 3. Upstream spotlight repository metadata (strictly separated from owned totals)
    upstream_repo = UPSTREAM_SPOTLIGHT_REPO
    up_meta = getter(f"repos/{upstream_repo}", token=resolved_token)
    if isinstance(up_meta, dict) and up_meta.get("full_name"):
        prev_up_stars = int(base["upstream_spotlight"].get("stars", 0))
        base["upstream_spotlight"]["stars"] = _sanity_guard_non_zero(
            prev_up_stars, int(up_meta.get("stargazers_count", prev_up_stars)), "upstream_stars"
        )
        base["upstream_spotlight"]["forks"] = int(up_meta.get("forks_count", 0))
        base["upstream_spotlight"]["language"] = up_meta.get("language") or "C#"
        lic = (up_meta.get("license") or {}).get("spdx_id")
        if lic and lic != "NOASSERTION":
            base["upstream_spotlight"]["license"] = lic

    # 4. Upstream merged PRs (strictly is:merged, never is:closed, rejecting incomplete_results)
    ext_total, ext_items = _search_merged_prs_paginated(
        f"type:pr+author:{GITHUB_USERNAME}+is:merged+-user:{GITHUB_USERNAME}",
        token=resolved_token,
        getter=getter,
    )
    if ext_total is not None:
        prev_ext = int(base["open_source"].get("total_merged_external_prs", 0))
        base["open_source"]["total_merged_external_prs"] = _sanity_guard_non_zero(
            prev_ext, ext_total, "total_merged_external_prs"
        )
        repo_pr_counts: Counter[str] = Counter()
        for item in ext_items:
            repo_slug = str(item.get("repository_url", "")).replace(f"{API_BASE}/repos/", "")
            if repo_slug:
                repo_pr_counts[repo_slug] += 1
            pr_month = _extract_month(item.get("closed_at") or item.get("created_at"))
            if pr_month:
                activity_months[pr_month] += 1
        if repo_pr_counts:
            base["open_source"]["external_repos_contributed"] = [
                {"repo": slug, "merged_prs": count}
                for slug, count in sorted(repo_pr_counts.items(), key=lambda kv: (-kv[1], kv[0]))
            ]

    brim_total, _ = _search_merged_prs_paginated(
        f"type:pr+author:{GITHUB_USERNAME}+is:merged+repo:{upstream_repo}",
        token=resolved_token,
        getter=getter,
        max_pages=1,
    )
    if brim_total is not None:
        prev_brim = int(base["upstream_spotlight"].get("merged_prs", 0))
        base["upstream_spotlight"]["merged_prs"] = _sanity_guard_non_zero(
            prev_brim, brim_total, "brimdeck_merged_prs"
        )

    # 5. Open external PRs
    open_ext_total, _ = _search_merged_prs_paginated(
        f"type:pr+author:{GITHUB_USERNAME}+is:open+-user:{GITHUB_USERNAME}",
        token=resolved_token,
        getter=getter,
        max_pages=1,
    )
    if open_ext_total is not None:
        base["open_source"]["total_open_external_prs"] = open_ext_total

    open_brim_total, _ = _search_merged_prs_paginated(
        f"type:pr+author:{GITHUB_USERNAME}+is:open+repo:{upstream_repo}",
        token=resolved_token,
        getter=getter,
        max_pages=1,
    )
    if open_brim_total is not None:
        base["upstream_spotlight"]["open_prs"] = open_brim_total

    # 6. Deterministic 12-month shipping cadence (anchored on latest active month, no volatile wall-clock)
    if activity_months:
        anchor = max(activity_months.keys())
        months = _build_12_month_window(anchor)
        counts = [int(activity_months.get(m, 0)) for m in months]
        if sum(counts) > 0:
            base["activity_cadence"] = {"months": months, "counts": counts}

    return base
