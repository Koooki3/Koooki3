"""V2 SVG renderer orchestrator — 3 bespoke visual artifacts (6 Light/Dark variants total)."""

from __future__ import annotations

from typing import Any

from .generative_hero import HERO_H, HERO_W, render_hero_v2
from .signal_viz import SIGNAL_H, SIGNAL_W, render_signal_v2
from .tokens import ThemeTokens
from .topology import TOPO_H, TOPO_W, render_agent_topology_v2

SVG_DIMENSIONS: dict[str, tuple[int, int]] = {
    "hero": (HERO_W, HERO_H),
    "agent-ecosystem": (TOPO_W, TOPO_H),
    "signal": (SIGNAL_W, SIGNAL_H),
}

SHOWCASE_DIMENSIONS: dict[str, tuple[int, int]] = {
    "levi-plate": (832, 416),
    "brimdeck-plate": (832, 306),
}


def render_all_svgs(theme: ThemeTokens, snapshot: dict[str, Any]) -> dict[str, str]:
    """Render all 3 V2 bespoke SVGs for a single theme."""
    return {
        f"hero-{theme.name}.svg": render_hero_v2(theme, snapshot),
        f"agent-ecosystem-{theme.name}.svg": render_agent_topology_v2(theme, snapshot),
        f"signal-{theme.name}.svg": render_signal_v2(theme, snapshot),
    }
