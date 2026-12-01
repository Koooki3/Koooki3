# Architecture & Maintenance Guide

## Repository Structure

- `README.md` — GitHub-native profile entrypoint using `<picture>` (`prefers-color-scheme: dark|light`) with explicit `width`/`height`/`alt` and clickable card links.
- `src/profile_builder/` — Zero-dependency Python 3.12 stdlib generator:
  - `config.py` — Declarative profile facts, curated projects, upstream spotlight, and tech stack.
  - `tokens.py` — Light and Dark design tokens and exact GitHub container geometry.
  - `fetch.py` — Public GitHub REST fetcher with retries, timeouts, `incomplete_results` rejection, per-field snapshot fallback, and non-zero sanity guards.
  - `svg_primitives.py` — Pure-SVG Liquid Glass frames, icons, pills, XML escaping, and width-safe text fitting.
  - `renderers.py` — All 11 bespoke SVG card renderers (22 theme variants total).
  - `build.py` — Deterministic, idempotent file writer (`python -m profile_builder [--offline] [--check]`).
- `data/profile_snapshot.json` — Canonical sorted JSON snapshot (no volatile timestamps).
- `assets/generated/` — Repo-hosted Light and Dark SVGs (zero third-party runtime dependencies).
- `tests/` — Automated verification for sRGB alpha-composited WCAG AA, SVG security/compatibility/overflow, API fallback & ownership isolation, idempotency, and `README.md` integrity.

## Local Development & Verification

```powershell
# Offline deterministic rebuild from snapshot
$env:PYTHONPATH = "src"
python -m profile_builder --offline

# Live refresh using authenticated gh token
$env:PYTHONPATH = "src"
$env:GITHUB_TOKEN = (gh auth token)
python -m profile_builder

# Run full verification suite
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -v
```

## Automation & Operational Notes

- `.github/workflows/update-profile.yml` runs weekly (Monday 04:00 UTC) and on manual `workflow_dispatch`.
- **Zero-PAT Security**: Uses only public GitHub REST endpoints with repository-scoped `GITHUB_TOKEN` (`permissions: { contents: write }` at job level, `permissions: {}` at workflow level) and SHA-pinned GitHub Actions.
- **Idempotency**: No timestamps are embedded in `profile_snapshot.json` or SVGs; commits are created as `github-actions[bot]` only when underlying metrics or assets change.
- **60-Day Idle Note**: GitHub disables scheduled workflows after 60 days without repository commits; re-enable manually in the Actions tab if ever paused.
