# Architecture & Maintenance Guide (V3)

## Data Integrity Pipeline (`src/profile_builder/fetch.py` — Schema v3)

- **Zero-PAT Public REST Only**: Uses repository-scoped `GITHUB_TOKEN` strictly on public endpoints — zero private repository or credential leakage.
- **Immutable Historical Activity**:
  - `sources.public_commits`: 12-month default-branch public commits via `/search/commits?q=author:Koooki3+-repo:Koooki3/Koooki3+committer-date:...` with exact `calendar.monthrange()` bounds (replaces V2's mutable `pushed_at * 2` proxy).
  - `sources.brimdeck_prs` vs `sources.external_prs`: Queried and stored independently with full pagination and deduplication (`per_page=1` for count-only calls).
  - `sources.owned_repos`: Paginated until `len(batch) < 100`, strictly excluding forks from owned counts and star sums.
- **Rate-Limit Pacer & Atomic Fallback**:
  - Dedicated `_SearchPacer` enforces `>= 2.25s` spacing (`<= 26.6 req/min`) across all `/search/*` requests and honors `Retry-After` / `X-RateLimit-Reset` on `403`/`429`.
  - Closed months older than 2 months are cached on weekly runs and reconciled automatically in week 1 of each month (`today.day <= 7`) or via `--refresh-history`.
  - Any `incomplete_results: true` or partial failure preserves the prior complete source snapshot atomically. Legitimate `0` counts (e.g. `open_prs == 0`, quiet months) update cleanly; monotonic guards protect high-inertia counters (`merged_prs`, `public_repos`, `brimdeck_stars`).
  - `updated_date` advances ONLY when canonical `sources` or `metrics` change, preserving strict CI idempotency.

## Verification & Browser QA

```powershell
# Offline rebuild & stdlib verification suite (16 tests)
$env:PYTHONPATH = "src"
python -m profile_builder --offline
python -m unittest discover -s tests -v

# Real Chromium (Chrome + Edge) visual, BBox, Reduced-Motion & SMIL settle QA
python scripts/verify_browsers.py
```

## GitHub Actions

- `.github/workflows/update-profile.yml`: Weekly (Monday 04:00 UTC) + `workflow_dispatch`, SHA-pinned actions, `permissions: {}` top-level / `contents: write` job-level, runs full 16-test verification before committing `data/profile_snapshot.json`, `assets/generated/`, and scope-consistent `README.md` metric markers as `github-actions[bot]`.
- `.github/workflows/ci.yml`: Runs `--offline --check` determinism check + 16 unit tests on pushes and PRs.
