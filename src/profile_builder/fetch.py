"""V3 Resilient, zero-PAT GitHub public REST fetcher with per-source isolation & atomic aggregation.

P0 Data Integrity Guarantees:
- Real immutable historical 12-month public default-branch commits via /search/commits
  (excluding Koooki3/Koooki3 self-profile commits), using exact calendar.monthrange().
- Real paginated merged upstream PRs with strict separation between BrimDeck-specific PRs
  (sources.brimdeck_prs) and all external upstream PRs (sources.external_prs).
- Full pagination across owned public repos (no 100-repo silent truncation).
- Dedicated Search API pacer (>= 2.2s between /search/* calls) + Retry-After / X-RateLimit-Reset
  handling + incomplete_results rejection.
- Closed-month history caching (reconciled automatically in week 1 of each month or via
  refresh_history=True) to stay well below GitHub Actions secondary rate limits.
- Per-source isolation & atomic aggregation: partial API failure NEVER overwrites complete history.
- Deterministic idempotency: top-level updated_date changes ONLY when canonical source data changes.
"""

from __future__ import annotations

import calendar
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from copy import deepcopy
from datetime import date, timezone, datetime
from pathlib import Path
from typing import Any, Callable

from .config import GITHUB_USERNAME, TRACKED_OWNED_REPOS, UPSTREAM_SPOTLIGHT_REPO

API_BASE = "https://api.github.com"
DEFAULT_TIMEOUT = 15
MAX_RETRIES = 3
SEARCH_MIN_INTERVAL_S = 2.25  # <= 26.6 req/min, safely under GitHub 30 req/min Search cap
SCHEMA_VERSION = 3


def build_12_month_window(ref_date: date) -> list[str]:
    """Return 12 chronological YYYY-MM labels ending at ref_date's month (or previous if day==1? No: include current month)."""
    # Anchor on the 12 completed/current months ending at ref_date's month
    # Wait: if ref_date is day 1 (e.g., Dec 1), the last 12 full/active months ending at prior month
    # when current month has 0 days elapsed, OR always include 12 months ending at prior completed month
    # if day == 1 so day-1 UTC doesn't show an empty brand-new month! Let's anchor consistently:
    anchor_year, anchor_month = ref_date.year, ref_date.month
    if ref_date.day == 1:
        total = anchor_year * 12 + (anchor_month - 1) - 1
        anchor_year, m0 = divmod(total, 12)
        anchor_month = m0 + 1
    months: list[str] = []
    for offset in range(11, -1, -1):
        total = anchor_year * 12 + (anchor_month - 1) - offset
        y, m0 = divmod(total, 12)
        months.append(f"{y:04d}-{m0 + 1:02d}")
    return months


def _month_date_range(ym: str) -> tuple[str, str]:
    y, m = int(ym[:4]), int(ym[5:7])
    last_day = calendar.monthrange(y, m)[1]
    return f"{y:04d}-{m:02d}-01", f"{y:04d}-{m:02d}-{last_day:02d}"


def default_snapshot(ref_date: date | None = None) -> dict[str, Any]:
    """Canonical v3 snapshot schema with strict per-source isolation."""
    today = ref_date or datetime.now(timezone.utc).date()
    return {
        "schema_version": SCHEMA_VERSION,
        "username": GITHUB_USERNAME,
        "updated_date": today.isoformat(),
        "sources": {
            "user_profile": {"public_repos": 0, "followers": 0},
            "owned_repos": {
                "owned_original_repos": 0,
                "owned_stars": 0,
                "featured": {
                    repo: {
                        "stars": 0,
                        "forks": 0,
                        "language": "Python",
                        "license": "Open Source",
                    }
                    for repo in TRACKED_OWNED_REPOS
                },
            },
            "brimdeck_repo": {
                "repo": UPSTREAM_SPOTLIGHT_REPO,
                "stars": 0,
                "forks": 0,
                "language": "C#",
                "license": "Apache-2.0",
            },
            "brimdeck_prs": {
                "repo": UPSTREAM_SPOTLIGHT_REPO,
                "merged_prs": 0,
                "open_prs": 0,
                "monthly_merged": {},
            },
            "external_prs": {
                "total_merged": 0,
                "total_open": 0,
                "by_repo": [],
                "monthly_merged": {},
            },
            "public_commits": {
                "scope": f"Public default-branch commits by author:{GITHUB_USERNAME} excluding {GITHUB_USERNAME}/{GITHUB_USERNAME}",
                "monthly_by_ym": {},
            },
        },
        "metrics": {
            "public_repos": 0,
            "owned_original_repos": 0,
            "owned_stars": 0,
            "brimdeck_stars": 0,
            "brimdeck_merged_prs": 0,
            "brimdeck_open_prs": 0,
            "external_merged_prs": 0,
            "external_open_prs": 0,
            "public_commits_12m": 0,
            "window_months": [],
            "monthly_commits": [],
            "monthly_brimdeck_prs": [],
        },
    }


def load_snapshot(path: Path) -> dict[str, Any]:
    """Load existing snapshot, upgrading seamlessly if v2 or missing."""
    if not path.exists():
        return default_snapshot()
    raw = json.loads(path.read_text(encoding="utf-8"))
    if raw.get("schema_version") == SCHEMA_VERSION and "sources" in raw and "metrics" in raw:
        return raw
    # Seamless migration seed from v2 snapshot
    migrated = default_snapshot()
    prof = raw.get("profile", {})
    up = raw.get("upstream_spotlight", {})
    oss = raw.get("open_source", {})
    migrated["sources"]["user_profile"]["public_repos"] = int(prof.get("public_repos", 0))
    migrated["sources"]["user_profile"]["followers"] = int(prof.get("followers", 0))
    migrated["sources"]["owned_repos"]["owned_original_repos"] = int(prof.get("owned_original_repos", 0))
    migrated["sources"]["owned_repos"]["owned_stars"] = int(prof.get("owned_stars", 0))
    migrated["sources"]["brimdeck_repo"]["stars"] = int(up.get("stars", 0))
    migrated["sources"]["brimdeck_repo"]["forks"] = int(up.get("forks", 0))
    migrated["sources"]["brimdeck_prs"]["merged_prs"] = int(up.get("merged_prs", 0))
    migrated["sources"]["brimdeck_prs"]["open_prs"] = int(up.get("open_prs", 0))
    migrated["sources"]["external_prs"]["total_merged"] = int(oss.get("total_merged_external_prs", 0))
    migrated["sources"]["external_prs"]["total_open"] = int(oss.get("total_open_external_prs", 0))
    return migrated


def save_snapshot(path: Path, data: dict[str, Any]) -> bool:
    """Write canonical sorted JSON deterministically with LF. Returns True if file changed."""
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
        "User-Agent": "Koooki3-Profile-Builder/3.0",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


class _SearchPacer:
    """Enforces >= 2.25s spacing between /search/* calls to stay under 30 req/min."""

    def __init__(self, min_interval: float = SEARCH_MIN_INTERVAL_S, sleep_fn: Callable[[float], None] = time.sleep):
        self._min_interval = min_interval
        self._sleep = sleep_fn
        self._last_ts: float | None = None

    def pace(self, endpoint: str) -> None:
        if not endpoint.lstrip("/").startswith("search/"):
            return
        now = time.monotonic()
        if self._last_ts is not None:
            wait = self._min_interval - (now - self._last_ts)
            if wait > 0:
                self._sleep(wait)
        self._last_ts = time.monotonic()


def github_get_json(
    endpoint: str,
    token: str | None = None,
    timeout: int = DEFAULT_TIMEOUT,
    retries: int = MAX_RETRIES,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> Any | None:
    """GET a GitHub REST JSON endpoint with Retry-After / X-RateLimit-Reset backoff."""
    url = endpoint if endpoint.startswith("http") else f"{API_BASE}/{endpoint.lstrip('/')}"
    headers = _build_headers(token)
    for attempt in range(retries):
        req = urllib.request.Request(url, headers=headers, method="GET")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                if resp.status == 200:
                    return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                print(f"[fetch] 404 Not Found: {endpoint}", file=sys.stderr)
                return None
            if exc.code in (403, 429) and attempt < retries - 1:
                retry_after = exc.headers.get("Retry-After")
                reset_ts = exc.headers.get("X-RateLimit-Reset")
                if retry_after and retry_after.isdigit():
                    wait_s = min(65.0, max(1.0, float(retry_after)))
                elif reset_ts and reset_ts.isdigit():
                    wait_s = min(65.0, max(1.0, float(int(reset_ts) - int(time.time()) + 1)))
                else:
                    wait_s = min(15.0, float(2 ** (attempt + 1)))
                print(f"[fetch] HTTP {exc.code} on {endpoint}; sleeping {wait_s:.1f}s before retry", file=sys.stderr)
                sleep_fn(wait_s)
                continue
            if attempt == retries - 1:
                print(f"[fetch] HTTP {exc.code} on {endpoint}", file=sys.stderr)
                return None
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            if attempt == retries - 1:
                print(f"[fetch] Error on {endpoint}: {exc}", file=sys.stderr)
                return None
        sleep_fn(min(4.0, float(2 ** attempt)))
    return None


def _search_issues_all(
    query: str,
    token: str | None,
    getter,
    pacer: _SearchPacer,
    count_only: bool = False,
    max_pages: int = 10,
) -> tuple[int | None, list[dict[str, Any]]]:
    """Paginate /search/issues safely; rejects incomplete_results and deduplicates items."""
    encoded = urllib.parse.quote(query, safe=":+")
    per_page = 1 if count_only else 100
    seen_urls: set[str] = set()
    items: list[dict[str, Any]] = []
    total_count: int | None = None

    pages = 1 if count_only else max_pages
    for page in range(1, pages + 1):
        ep = f"search/issues?q={encoded}&per_page={per_page}&page={page}&sort=created&order=desc"
        pacer.pace(ep)
        data = getter(ep, token=token)
        if not isinstance(data, dict) or data.get("incomplete_results") is True:
            return None, []
        if "total_count" not in data or not isinstance(data.get("items"), list):
            return None, []
        total_count = int(data["total_count"])
        if count_only:
            return total_count, []
        batch = data["items"]
        for it in batch:
            key = str(it.get("html_url") or it.get("url") or id(it))
            if key not in seen_urls:
                seen_urls.add(key)
                items.append(it)
        if len(items) >= total_count or len(batch) < per_page:
            break
    return total_count, items


def _fetch_all_owned_repos(username: str, token: str | None, getter, max_pages: int = 10) -> list[dict[str, Any]] | None:
    """Paginate users/{username}/repos cleanly without 100-repo silent truncation."""
    all_repos: list[dict[str, Any]] = []
    for page in range(1, max_pages + 1):
        batch = getter(f"users/{username}/repos?per_page=100&type=owner&sort=pushed&page={page}", token=token)
        if not isinstance(batch, list):
            return None  # Partial failure aborts repo refresh atomically
        all_repos.extend(batch)
        if len(batch) < 100:
            break
    return all_repos


def _monotonic_guard(prev: int, candidate: int, field: str) -> int:
    """Protect monotonic/high-inertia counters from transient 0 drops (never applied to open_prs or quiet months)."""
    if prev > 0 and candidate == 0:
        print(f"[fetch] Monotonic guard preserved {field}={prev} (refused drop to 0)", file=sys.stderr)
        return prev
    return candidate


def _extract_pr_merge_month(item: dict[str, Any]) -> str:
    """Extract immutable merge month YYYY-MM from a merged PR search item."""
    pr_obj = item.get("pull_request") if isinstance(item.get("pull_request"), dict) else {}
    ts = pr_obj.get("merged_at") or item.get("closed_at") or ""
    return str(ts)[:7] if len(str(ts)) >= 7 else ""


def _aggregate_metrics(sources: dict[str, Any], window_months: list[str], prev_metrics: dict[str, Any]) -> dict[str, Any]:
    """Atomically derive metrics strictly from validated per-source payloads."""
    user_p = sources["user_profile"]
    owned = sources["owned_repos"]
    brim_repo = sources["brimdeck_repo"]
    brim_prs = sources["brimdeck_prs"]
    ext_prs = sources["external_prs"]
    commits_map = sources["public_commits"].get("monthly_by_ym", {})

    # Atomic 12-month series check: emit new window ONLY when all 12 months are verified ints
    all_complete = all(isinstance(commits_map.get(ym), int) for ym in window_months)
    if all_complete and len(window_months) == 12:
        out_months = list(window_months)
        out_commits = [int(commits_map[ym]) for ym in window_months]
        brim_monthly = brim_prs.get("monthly_merged", {})
        out_brim_monthly = [int(brim_monthly.get(ym, 0)) for ym in window_months]
    else:
        # Preserve previous complete 12-month series atomically
        out_months = list(prev_metrics.get("window_months") or [])
        out_commits = [int(x) for x in (prev_metrics.get("monthly_commits") or [])]
        out_brim_monthly = [int(x) for x in (prev_metrics.get("monthly_brimdeck_prs") or [])]

    return {
        "public_repos": int(user_p.get("public_repos", 0)),
        "owned_original_repos": int(owned.get("owned_original_repos", 0)),
        "owned_stars": int(owned.get("owned_stars", 0)),
        "brimdeck_stars": int(brim_repo.get("stars", 0)),
        "brimdeck_merged_prs": int(brim_prs.get("merged_prs", 0)),
        "brimdeck_open_prs": int(brim_prs.get("open_prs", 0)),
        "external_merged_prs": int(ext_prs.get("total_merged", 0)),
        "external_open_prs": int(ext_prs.get("total_open", 0)),
        "public_commits_12m": sum(out_commits),
        "window_months": out_months,
        "monthly_commits": out_commits,
        "monthly_brimdeck_prs": out_brim_monthly,
    }


def fetch_profile_snapshot(
    existing: dict[str, Any] | None = None,
    token: str | None = None,
    getter=github_get_json,
    reference_date: date | None = None,
    refresh_history: bool = False,
    pacer_interval: float = SEARCH_MIN_INTERVAL_S,
) -> dict[str, Any]:
    """Fetch live public GitHub REST data into isolated per-source slots and aggregate atomically."""
    today = reference_date or datetime.now(timezone.utc).date()
    base = deepcopy(existing) if existing else default_snapshot(today)
    if base.get("schema_version") != SCHEMA_VERSION:
        base = default_snapshot(today)

    prev_sources = deepcopy(base["sources"])
    prev_metrics = deepcopy(base["metrics"])
    sources = deepcopy(base["sources"])
    degraded: list[str] = []

    resolved_token = token if token is not None else (os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN"))
    pacer = _SearchPacer(min_interval=pacer_interval)

    # 1. Source: user_profile
    user = getter(f"users/{GITHUB_USERNAME}", token=resolved_token)
    if isinstance(user, dict) and user.get("login", "").lower() == GITHUB_USERNAME.lower():
        prev_pub = int(sources["user_profile"].get("public_repos", 0))
        sources["user_profile"] = {
            "public_repos": _monotonic_guard(prev_pub, int(user.get("public_repos", prev_pub)), "public_repos"),
            "followers": int(user.get("followers", 0)),
        }
    else:
        degraded.append("user_profile")

    # 2. Source: owned_repos (full pagination, strictly non-fork owned repos)
    repos = _fetch_all_owned_repos(GITHUB_USERNAME, resolved_token, getter)
    if repos is not None and len(repos) > 0:
        owned_non_forks = [
            r for r in repos
            if isinstance(r, dict)
            and not r.get("fork", False)
            and (r.get("owner") or {}).get("login", "").lower() == GITHUB_USERNAME.lower()
        ]
        prev_owned = int(sources["owned_repos"].get("owned_original_repos", 0))
        repo_by_full = {r.get("full_name", "").lower(): r for r in owned_non_forks}
        featured = deepcopy(sources["owned_repos"].get("featured", {}))
        for slug in TRACKED_OWNED_REPOS:
            match = repo_by_full.get(slug.lower())
            if match:
                prev_entry = featured.get(slug, {})
                lic = (match.get("license") or {}).get("spdx_id")
                if not lic or lic == "NOASSERTION":
                    lic = prev_entry.get("license") or "Open Source"
                featured[slug] = {
                    "stars": int(match.get("stargazers_count", 0)),
                    "forks": int(match.get("forks_count", 0)),
                    "language": match.get("language") or prev_entry.get("language") or "Python",
                    "license": lic,
                }
        sources["owned_repos"] = {
            "owned_original_repos": _monotonic_guard(prev_owned, len(owned_non_forks), "owned_original_repos"),
            "owned_stars": sum(int(r.get("stargazers_count", 0)) for r in owned_non_forks),
            "featured": featured,
        }
    else:
        degraded.append("owned_repos")

    # 3. Source: brimdeck_repo (strictly upstream repo metadata)
    up_meta = getter(f"repos/{UPSTREAM_SPOTLIGHT_REPO}", token=resolved_token)
    if isinstance(up_meta, dict) and up_meta.get("full_name"):
        prev_stars = int(sources["brimdeck_repo"].get("stars", 0))
        lic = (up_meta.get("license") or {}).get("spdx_id")
        sources["brimdeck_repo"] = {
            "repo": UPSTREAM_SPOTLIGHT_REPO,
            "stars": _monotonic_guard(prev_stars, int(up_meta.get("stargazers_count", prev_stars)), "brimdeck_stars"),
            "forks": int(up_meta.get("forks_count", 0)),
            "language": up_meta.get("language") or "C#",
            "license": lic if (lic and lic != "NOASSERTION") else sources["brimdeck_repo"].get("license", "Apache-2.0"),
        }
    else:
        degraded.append("brimdeck_repo")

    # 4. Source: brimdeck_prs (strictly scoped to MoFeng2223/BrimDeck — never conflated with external_prs!)
    brim_merged_total, brim_items = _search_issues_all(
        f"type:pr+author:{GITHUB_USERNAME}+is:merged+repo:{UPSTREAM_SPOTLIGHT_REPO}",
        resolved_token,
        getter,
        pacer,
        count_only=False,
    )
    brim_open_total, _ = _search_issues_all(
        f"type:pr+author:{GITHUB_USERNAME}+is:open+repo:{UPSTREAM_SPOTLIGHT_REPO}",
        resolved_token,
        getter,
        pacer,
        count_only=True,
    )
    if brim_merged_total is not None:
        prev_bm = int(sources["brimdeck_prs"].get("merged_prs", 0))
        guarded_bm = _monotonic_guard(prev_bm, brim_merged_total, "brimdeck_merged_prs")
        brim_monthly: Counter[str] = Counter()
        for it in brim_items:
            ym = _extract_pr_merge_month(it)
            if ym:
                brim_monthly[ym] += 1
        sources["brimdeck_prs"]["merged_prs"] = guarded_bm
        if brim_monthly or guarded_bm == 0:
            sources["brimdeck_prs"]["monthly_merged"] = dict(sorted(brim_monthly.items()))
    else:
        degraded.append("brimdeck_prs.merged")

    if brim_open_total is not None:
        # Legitimate 0 allowed cleanly for open PRs!
        sources["brimdeck_prs"]["open_prs"] = brim_open_total
    else:
        degraded.append("brimdeck_prs.open")

    # 5. Source: external_prs (all external upstream repos, strictly separated from brimdeck_prs)
    ext_merged_total, ext_items = _search_issues_all(
        f"type:pr+author:{GITHUB_USERNAME}+is:merged+-user:{GITHUB_USERNAME}",
        resolved_token,
        getter,
        pacer,
        count_only=False,
    )
    ext_open_total, _ = _search_issues_all(
        f"type:pr+author:{GITHUB_USERNAME}+is:open+-user:{GITHUB_USERNAME}",
        resolved_token,
        getter,
        pacer,
        count_only=True,
    )
    if ext_merged_total is not None:
        prev_em = int(sources["external_prs"].get("total_merged", 0))
        guarded_em = _monotonic_guard(prev_em, ext_merged_total, "external_merged_prs")
        by_repo: Counter[str] = Counter()
        ext_monthly: Counter[str] = Counter()
        for it in ext_items:
            slug = str(it.get("repository_url", "")).replace(f"{API_BASE}/repos/", "")
            if slug:
                by_repo[slug] += 1
            ym = _extract_pr_merge_month(it)
            if ym:
                ext_monthly[ym] += 1
        sources["external_prs"]["total_merged"] = guarded_em
        if by_repo or guarded_em == 0:
            sources["external_prs"]["by_repo"] = [
                {"repo": slug, "merged_prs": cnt}
                for slug, cnt in sorted(by_repo.items(), key=lambda kv: (-kv[1], kv[0]))
            ]
        if ext_monthly or guarded_em == 0:
            sources["external_prs"]["monthly_merged"] = dict(sorted(ext_monthly.items()))
    else:
        degraded.append("external_prs.merged")

    if ext_open_total is not None:
        sources["external_prs"]["total_open"] = ext_open_total
    else:
        degraded.append("external_prs.open")

    # 6. Source: public_commits (real 12-month default-branch public commits, excluding self-profile repo)
    window_months = build_12_month_window(today)
    existing_map: dict[str, int] = dict(sources["public_commits"].get("monthly_by_ym", {}))
    # Reconcile full 12m in first week of month or on explicit refresh_history; otherwise cache closed months >2m old
    reconcile_all = refresh_history or (today.day <= 7) or (len(existing_map) < 12)
    recent_cutoff_idx = max(0, len(window_months) - 2)
    updated_map = dict(existing_map)
    commit_failures: list[str] = []

    for idx, ym in enumerate(window_months):
        is_cached_closed = (idx < recent_cutoff_idx) and isinstance(existing_map.get(ym), int)
        if not reconcile_all and is_cached_closed:
            continue
        start_d, end_d = _month_date_range(ym)
        q = f"author:{GITHUB_USERNAME}+-repo:{GITHUB_USERNAME}/{GITHUB_USERNAME}+committer-date:{start_d}..{end_d}"
        ep = f"search/commits?q={urllib.parse.quote(q, safe=':+-.')}&per_page=1"
        pacer.pace(ep)
        res = getter(ep, token=resolved_token)
        if isinstance(res, dict) and res.get("incomplete_results") is False and "total_count" in res:
            # Legitimate 0 commits in a quiet month is valid and stored cleanly!
            updated_map[ym] = int(res["total_count"])
        else:
            commit_failures.append(ym)

    if not commit_failures:
        # Prune stale months outside current 12-month window cleanly only on full success
        sources["public_commits"]["monthly_by_ym"] = {ym: int(updated_map[ym]) for ym in window_months}
    else:
        degraded.append(f"public_commits({','.join(commit_failures)})")
        # Atomic protection: keep any verified months we had before without corrupting the complete window
        sources["public_commits"]["monthly_by_ym"] = existing_map

    if degraded:
        print(f"[fetch] Degraded sources (preserved prior valid state): {', '.join(degraded)}", file=sys.stderr)

    new_metrics = _aggregate_metrics(sources, window_months, prev_metrics)

    # Preserve idempotency: only advance updated_date when canonical sources or metrics actually changed!
    data_changed = (
        json.dumps(sources, sort_keys=True) != json.dumps(prev_sources, sort_keys=True)
        or json.dumps(new_metrics, sort_keys=True) != json.dumps(prev_metrics, sort_keys=True)
    )
    return {
        "schema_version": SCHEMA_VERSION,
        "username": GITHUB_USERNAME,
        "updated_date": today.isoformat() if data_changed else str(base.get("updated_date") or today.isoformat()),
        "sources": sources,
        "metrics": new_metrics,
    }
