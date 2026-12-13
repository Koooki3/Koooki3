"""V3 Organic Agent Engineering Ecosystem Schematic (832x214, STATIC).

Replaces V2's 3 rectangular boxes and off-screen animation with an open architectural rail/bus
schematic that explicitly distinguishes real engineering relationships:
- HOST BOUNDARY (dotted bracket): agent-profile — isolated configs, tokens, sessions & Git IDs
- RUNTIME KIT (solid optical bus): Engineering-Infrastructure — Inspect -> Verify -> Deliver
- STANDALONE CLI (dashed feedback arc): skill-loom — evidence-driven skill evolution & rollback

Strictly STATIC (Hero owns the sole calm kinetic moment) with sparse >= 14px structural typography;
detailed capabilities and direct per-repo links live in responsive native Markdown right beneath.
"""

from __future__ import annotations

from typing import Any

from .svg_primitives import svg_open_v2
from .tokens import CANVAS_WIDTH, FONT_MONO, FONT_SANS, ThemeTokens

TOPO_W = CANVAS_WIDTH
TOPO_H = 214


def render_agent_topology_v3(theme: ThemeTokens, _snapshot: dict[str, Any]) -> str:
    """Render static, non-boxy schematic topology for the 3-project Agent Engineering Ecosystem."""
    w, h = TOPO_W, TOPO_H
    pfx = f"eco3-{theme.name}"

    defs = (
        "<defs>"
        f'<clipPath id="{pfx}-clip"><rect x="0" y="0" width="{w}" height="{h}"/></clipPath>'
        f'<linearGradient id="{pfx}-bus" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{theme.accent_ice}"/>'
        f'<stop offset="100%" stop-color="{theme.accent_violet}"/>'
        "</linearGradient>"
        f'<radialGradient id="{pfx}-core-glow" cx="50%" cy="48%" r="36%">'
        f'<stop offset="0%" stop-color="{theme.ribbon_ice}" stop-opacity="{"0.14" if theme.name == "dark" else "0.11"}"/>'
        f'<stop offset="100%" stop-color="{theme.ribbon_violet}" stop-opacity="0"/>'
        "</radialGradient>"
        "</defs>"
    )

    # Subtle schematic grid field (open canvas, zero heavy box container)
    grid = [
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{pfx}-core-glow)"/>',
        f'<line x1="18" y1="1" x2="{w - 18}" y2="1" stroke="{theme.hairline}" stroke-opacity="0.45" stroke-width="0.8"/>',
        f'<line x1="18" y1="{h - 1}" x2="{w - 18}" y2="{h - 1}" stroke="{theme.hairline}" stroke-opacity="0.45" stroke-width="0.8"/>',
    ]
    for gx in range(32, w - 16, 32):
        for gy in range(26, h - 18, 32):
            grid.append(f'<circle cx="{gx}" cy="{gy}" r="0.9" fill="{theme.hairline}" opacity="0.28"/>')

    # Main horizontal optical execution bus (y = 104)
    bus = (
        '<g fill="none" stroke-linecap="round" stroke-linejoin="round">'
        # Left dotted link: Host Boundary -> Runtime Kit (environment isolation boundary)
        f'<line x1="214" y1="104" x2="266" y2="104" stroke="{theme.accent_ice}" stroke-width="2" stroke-dasharray="2 5"/>'
        f'<polyline points="258,98 266,104 258,110" stroke="{theme.accent_ice}" stroke-width="1.8"/>'
        # Center solid execution bus: Inspect -> Verify -> Deliver
        f'<line x1="274" y1="104" x2="564" y2="104" stroke="url(#{pfx}-bus)" stroke-width="3"/>'
        # Right dashed link: Runtime Kit -> Standalone Eval CLI (conceptual / offline evolution loop)
        f'<line x1="572" y1="104" x2="626" y2="104" stroke="{theme.accent_violet}" stroke-width="1.8" stroke-dasharray="6 4"/>'
        f'<polyline points="618,98 626,104 618,110" stroke="{theme.accent_violet}" stroke-width="1.8"/>'
        # Curved dashed feedback arc back from skill-loom to agent-profile / kit
        f'<path d="M722,138 C722,184 114,184 114,142" stroke="url(#{pfx}-bus)" stroke-width="1.4" stroke-opacity="0.58" stroke-dasharray="5 5"/>'
        f'<polyline points="108,149 114,140 120,149" stroke="{theme.accent_ice}" stroke-width="1.5" stroke-opacity="0.72"/>'
        "</g>"
    )

    # 1. Left: HOST BOUNDARY (open architectural bracket — NOT a card box!)
    left_zone = (
        '<g>'
        f'<path d="M36,52 L20,52 L20,140 L36,140" fill="none" stroke="{theme.accent_ice}" stroke-width="1.8" stroke-dasharray="3 3"/>'
        f'<path d="M196,52 L212,52 L212,140 L196,140" fill="none" stroke="{theme.accent_ice}" stroke-width="1.8" stroke-dasharray="3 3"/>'
        f'<text x="116" y="72" text-anchor="middle" font-family="{FONT_MONO}" font-size="14" font-weight="600" '
        f'letter-spacing="0.8" fill="{theme.accent_ice}">HOST BOUNDARY</text>'
        f'<text x="116" y="108" text-anchor="middle" font-family="{FONT_MONO}" font-size="19" font-weight="700" '
        f'fill="{theme.ink_primary}">agent-profile</text>'
        f'<text x="116" y="130" text-anchor="middle" font-family="{FONT_SANS}" font-size="14" '
        f'fill="{theme.ink_muted}">Isolated Profiles</text>'
        "</g>"
    )

    # 2. Center: RUNTIME KIT (open 3-node execution rail — Inspect -> Verify -> Deliver)
    center_zone = (
        '<g>'
        f'<circle cx="304" cy="30" r="4" fill="{theme.signal_mint}"/>'
        f'<text x="318" y="36" font-family="{FONT_MONO}" font-size="14" font-weight="600" '
        f'letter-spacing="0.8" fill="{theme.ink_muted}">RUNTIME KIT (SHARED)</text>'
        f'<text x="419" y="64" text-anchor="middle" font-family="{FONT_MONO}" font-size="19.5" font-weight="700" '
        f'fill="{theme.ink_primary}">Engineering-Infrastructure</text>'
        f'<text x="419" y="84" text-anchor="middle" font-family="{FONT_MONO}" font-size="14" font-weight="600" '
        f'fill="{theme.accent_ice}">+ Research-Infrastructure</text>'
        # 3 crisp circular stage nodes sitting directly on the solid optical rail (y=104)
        f'<circle cx="312" cy="104" r="10" fill="{theme.github_canvas}" stroke="{theme.accent_ice}" stroke-width="2.4"/>'
        f'<circle cx="312" cy="104" r="3.6" fill="{theme.accent_ice}"/>'
        f'<text x="312" y="136" text-anchor="middle" font-family="{FONT_MONO}" font-size="15" font-weight="700" fill="{theme.ink_primary}">Inspect</text>'
        f'<circle cx="419" cy="104" r="11" fill="{theme.pill_ice_bg}" stroke="url(#{pfx}-bus)" stroke-width="2.6"/>'
        f'<circle cx="419" cy="104" r="4" fill="{theme.signal_mint}"/>'
        f'<text x="419" y="136" text-anchor="middle" font-family="{FONT_MONO}" font-size="15" font-weight="700" fill="{theme.accent_ice}">Verify</text>'
        f'<circle cx="526" cy="104" r="10" fill="{theme.github_canvas}" stroke="{theme.accent_violet}" stroke-width="2.4"/>'
        f'<circle cx="526" cy="104" r="3.6" fill="{theme.accent_violet}"/>'
        f'<text x="526" y="136" text-anchor="middle" font-family="{FONT_MONO}" font-size="15" font-weight="700" fill="{theme.accent_violet}">Deliver</text>'
        "</g>"
    )

    # 3. Right: STANDALONE CLI (open circular evolution glyph + bold title)
    right_zone = (
        '<g>'
        f'<circle cx="722" cy="104" r="46" fill="{theme.surface_soft}" fill-opacity="0.72" '
        f'stroke="{theme.accent_violet}" stroke-opacity="0.58" stroke-width="1.6" stroke-dasharray="6 4"/>'
        f'<text x="722" y="42" text-anchor="middle" font-family="{FONT_MONO}" font-size="14" font-weight="600" '
        f'letter-spacing="0.8" fill="{theme.accent_violet}">STANDALONE CLI</text>'
        f'<text x="722" y="102" text-anchor="middle" font-family="{FONT_MONO}" font-size="18.5" font-weight="700" '
        f'fill="{theme.ink_primary}">skill-loom</text>'
        f'<text x="722" y="123" text-anchor="middle" font-family="{FONT_SANS}" font-size="14" '
        f'fill="{theme.ink_muted}">Skill Evals</text>'
        "</g>"
    )

    # Clean feedback label (large 14px)
    feedback_tag = (
        f'<rect x="306" y="169" width="226" height="24" rx="12" fill="{theme.github_canvas}"/>'
        f'<text x="419" y="186" text-anchor="middle" font-family="{FONT_MONO}" font-size="14" '
        f'fill="{theme.ink_muted}">reversible skill feedback</text>'
    )

    return (
        svg_open_v2(
            w,
            h,
            "Agent Engineering Ecosystem — Host Boundary, Runtime Kit, and Standalone Eval CLI",
            "Open architectural schematic distinguishing agent-profile (host boundary), Engineering-Infrastructure (shared runtime kit: Inspect, Verify, Deliver), and skill-loom (standalone eval CLI).",
        )
        + defs
        + f'<g clip-path="url(#{pfx}-clip)">'
        + "".join(grid)
        + bus
        + left_zone
        + center_zone
        + right_zone
        + feedback_tag
        + "</g></svg>"
    )
