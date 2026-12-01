"""V3 Deterministic build orchestrator with inline README metric sync and snapshot idempotency."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Any

from .fetch import fetch_profile_snapshot, load_snapshot, save_snapshot
from .renderers import render_all_svgs
from .svg_primitives import format_count
from .tokens import THEMES

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SNAPSHOT_PATH = REPO_ROOT / "data" / "profile_snapshot.json"
DEFAULT_OUTPUT_DIR = REPO_ROOT / "assets" / "generated"
DEFAULT_README_PATH = REPO_ROOT / "README.md"


def write_if_changed(path: Path, content: str) -> bool:
    """Write UTF-8 LF text only if content differs; returns True when modified."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.read_text(encoding="utf-8") == content:
        return False
    path.write_text(content, encoding="utf-8", newline="\n")
    return True


def sync_readme_metrics(readme_text: str, snapshot: dict[str, Any]) -> str:
    """Update scope-consistent inline live metric markers inside README.md."""
    m = snapshot.get("metrics", {})
    replacements = {
        "BRIMDECK_MERGED_PRS": str(int(m.get("brimdeck_merged_prs", 0))),
        "BRIMDECK_OPEN_PRS": str(int(m.get("brimdeck_open_prs", 0))),
        "BRIMDECK_STARS": format_count(int(m.get("brimdeck_stars", 0))),
        "EXTERNAL_MERGED_PRS": str(int(m.get("external_merged_prs", 0))),
        "EXTERNAL_OPEN_PRS": str(int(m.get("external_open_prs", 0))),
        "OWNED_REPOS": str(int(m.get("owned_original_repos", 0))),
        "PUBLIC_REPOS": str(int(m.get("public_repos", 0))),
        "PUBLIC_COMMITS_12M": str(int(m.get("public_commits_12m", 0))),
    }
    updated = readme_text
    for key, val in replacements.items():
        pattern = rf"(<!-- METRIC:{key}:START -->).*?(<!-- METRIC:{key}:END -->)"
        updated = re.sub(pattern, rf"\g<1>{val}\g<2>", updated, flags=re.DOTALL)
    return updated


def build_profile(
    offline: bool = False,
    snapshot_path: Path = DEFAULT_SNAPSHOT_PATH,
    output_dir: Path = DEFAULT_OUTPUT_DIR,
    readme_path: Path | None = DEFAULT_README_PATH,
    check_only: bool = False,
    refresh_history: bool = False,
) -> dict[str, list[str]]:
    """Fetch (unless offline), render V3 SVGs, and sync inline README metric markers."""
    existing = load_snapshot(snapshot_path)
    snapshot = existing if offline else fetch_profile_snapshot(existing=existing, refresh_history=refresh_history)

    changed: list[str] = []
    unchanged: list[str] = []

    if not offline and not check_only:
        if save_snapshot(snapshot_path, snapshot):
            changed.append(str(snapshot_path.relative_to(REPO_ROOT)))
        else:
            unchanged.append(str(snapshot_path.relative_to(REPO_ROOT)))

    expected_names: set[str] = set()
    for theme_name in sorted(THEMES.keys()):
        rendered_map = render_all_svgs(THEMES[theme_name], snapshot)
        for filename in sorted(rendered_map.keys()):
            expected_names.add(filename)
            target = output_dir / filename
            svg_text = rendered_map[filename].strip() + "\n"
            if check_only:
                current = target.read_text(encoding="utf-8") if target.exists() else ""
                (changed if current != svg_text else unchanged).append(filename)
            else:
                if write_if_changed(target, svg_text):
                    changed.append(filename)
                else:
                    unchanged.append(filename)

    if not check_only and output_dir.exists():
        for stale in sorted(output_dir.glob("*.svg")):
            if stale.name not in expected_names:
                stale.unlink()
                changed.append(f"removed:{stale.name}")

    if readme_path is not None and readme_path.exists():
        raw_readme = readme_path.read_text(encoding="utf-8")
        synced = sync_readme_metrics(raw_readme, snapshot)
        if check_only:
            if synced != raw_readme:
                changed.append(readme_path.name)
        elif synced != raw_readme:
            write_if_changed(readme_path, synced)
            changed.append(readme_path.name)

    return {"changed": changed, "unchanged": unchanged}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build Koooki3 V3 GitHub Profile assets.")
    parser.add_argument("--offline", action="store_true", help="Render strictly from data/profile_snapshot.json.")
    parser.add_argument("--check", action="store_true", help="Verify generated assets match snapshot without writing.")
    parser.add_argument("--refresh-history", action="store_true", help="Force full 12-month commit history reconciliation.")
    args = parser.parse_args(argv)

    summary = build_profile(offline=args.offline, check_only=args.check, refresh_history=args.refresh_history)
    print(f"Profile V3 build complete: {len(summary['changed'])} changed, {len(summary['unchanged'])} unchanged.")
    if args.check and summary["changed"]:
        print("Stale assets detected:", ", ".join(summary["changed"]), file=sys.stderr)
        return 1
    return 0
