"""V3 SVG renderer orchestrator — 4 bespoke artifacts (8 Light/Dark variants total)."""

from __future__ import annotations

from typing import Any

from .generative_hero import HERO_H, HERO_W, render_hero_v3
from .signal_viz import PANEL_H, PANEL_W, render_signal_commits_v3, render_signal_map_v3
from .tokens import ThemeTokens
from .topology import TOPO_H, TOPO_W, render_agent_topology_v3

SVG_DIMENSIONS: dict[str, tuple[int, int]] = {
    "hero": (HERO_W, HERO_H),
    "agent-ecosystem": (TOPO_W, TOPO_H),
    "signal-commits": (PANEL_W, PANEL_H),
    "signal-map": (PANEL_W, PANEL_H),
}

SHOWCASE_STATIC_DIMENSIONS: dict[str, tuple[int, int]] = {
    "levi-plate": (832, 416),
    "brimdeck-plate": (832, 184),
}


def render_all_svgs(theme: ThemeTokens, snapshot: dict[str, Any]) -> dict[str, str]:
    """Render all 4 V3 bespoke SVGs for a single theme."""
    return {
        f"hero-{theme.name}.svg": render_hero_v3(theme, snapshot),
        f"agent-ecosystem-{theme.name}.svg": render_agent_topology_v3(theme, snapshot),
        f"signal-commits-{theme.name}.svg": render_signal_commits_v3(theme, snapshot),
        f"signal-map-{theme.name}.svg": render_signal_map_v3(theme, snapshot),
    }
