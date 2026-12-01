"""Deterministic, idempotent build orchestrator for Koooki3 GitHub Profile assets."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .fetch import fetch_profile_snapshot, load_snapshot, save_snapshot
from .renderers import render_all_svgs
from .tokens import THEMES

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SNAPSHOT_PATH = REPO_ROOT / "data" / "profile_snapshot.json"
DEFAULT_OUTPUT_DIR = REPO_ROOT / "assets" / "generated"


def write_if_changed(path: Path, content: str) -> bool:
    """Write UTF-8 text only if content differs; returns True when modified."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.read_text(encoding="utf-8") == content:
        return False
    path.write_text(content, encoding="utf-8", newline="\n")
    return True


def build_profile(
    offline: bool = False,
    snapshot_path: Path = DEFAULT_SNAPSHOT_PATH,
    output_dir: Path = DEFAULT_OUTPUT_DIR,
    check_only: bool = False,
) -> dict[str, list[str]]:
    """Fetch (unless offline) and render all Light & Dark SVGs deterministically."""
    existing = load_snapshot(snapshot_path)
    snapshot = existing if offline else fetch_profile_snapshot(existing=existing)

    changed: list[str] = []
    unchanged: list[str] = []

    if not offline and not check_only:
        if save_snapshot(snapshot_path, snapshot):
            changed.append(str(snapshot_path.relative_to(REPO_ROOT)))
        else:
            unchanged.append(str(snapshot_path.relative_to(REPO_ROOT)))

    for theme_name in sorted(THEMES.keys()):
        rendered_map = render_all_svgs(THEMES[theme_name], snapshot)
        for filename in sorted(rendered_map.keys()):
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

    return {"changed": changed, "unchanged": unchanged}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build Koooki3 GitHub Profile SVG assets.")
    parser.add_argument("--offline", action="store_true", help="Render strictly from data/profile_snapshot.json.")
    parser.add_argument("--check", action="store_true", help="Verify generated assets match snapshot without writing.")
    args = parser.parse_args(argv)

    summary = build_profile(offline=args.offline, check_only=args.check)
    print(f"Profile build complete: {len(summary['changed'])} changed, {len(summary['unchanged'])} unchanged.")
    if args.check and summary["changed"]:
        print("Stale assets detected:", ", ".join(summary["changed"]), file=sys.stderr)
        return 1
    return 0
