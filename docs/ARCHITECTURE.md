# Architecture & Maintenance Guide (V2)

## Repository Layout

- `README.md` — Editorial GitHub Profile entrypoint with `<picture>` Dark/Light switching, inline `<!-- METRIC:* -->` markers, native `<details>` archive, and minimal `<samp>` links.
- `assets/showcase/` — Curated 1.5× retina WebP Gallery Mat plates built from genuine screenshots of `Koooki3/LEVI` and `MoFeng2223/BrimDeck` (`~108 KB` active theme total).
- `assets/generated/` — 6 deterministic Light/Dark SVGs (`hero`, `agent-ecosystem`, `signal`, `~61 KB` active theme total).
- `data/profile_snapshot.json` — Canonical sorted-key REST snapshot with zero volatile timestamps.
- `src/profile_builder/` — Zero-dependency Python 3.12 stdlib generator:
  - `generative_hero.py` — 3D parametric `(3,5)` torus-knot & `(2,3)` genga spline projector.
  - `topology.py` — Unified animated Agent Engineering Ecosystem diagram.
  - `signal_viz.py` — Static Discrete Fourier Transform (`k ≤ 4`) shipping signal + polar constellation.
  - `fetch.py` — Zero-PAT public GitHub REST client with retries, timeouts, `incomplete_results` rejection, per-field fallback, and non-zero sanity guards.
  - `build.py` — Idempotent SVG builder, obsolete asset pruner, and inline `README.md` metric syncer.
- `tests/` — Automated WCAG AA/AAA, SVG security/SMIL reduced-motion/size budget, API fallback & ownership isolation, idempotency, and `README.md` word-budget/sanitizer tests.

## Local Verification Commands

```powershell
$env:PYTHONPATH = "src"
python -m profile_builder --offline
python -m unittest discover -s tests -v
```

## GitHub Actions Automation

- `.github/workflows/update-profile.yml` runs weekly (Monday 04:00 UTC) and on `workflow_dispatch` using repository-scoped `GITHUB_TOKEN` (zero PATs), SHA-pinned Actions, top-level `permissions: {}`, and job-level `contents: write`.
- Runs the full test suite before committing `data/profile_snapshot.json`, `assets/generated/`, and updated `README.md` metric markers as `github-actions[bot]` only when diffs exist.
- `.github/workflows/ci.yml` verifies determinism (`--offline --check`) and runs all tests on pushes and PRs.
