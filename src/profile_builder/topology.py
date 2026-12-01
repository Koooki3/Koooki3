"""Animated Unified Agent Engineering Ecosystem Topology (agent-profile -> Engineering-Infrastructure -> skill-loom).

Replaces 3 repetitive V1 cards with ONE living architectural diagram grounded in real repo design:
- Left: agent-profile (Isolated configs, credentials, sessions & Git identities)
- Center: Engineering-Infrastructure (Inspect -> Verify -> Deliver risk-gated execution core)
- Right: skill-loom (Evidence-driven, reversible skill evolution & evaluation)
- Animated via inline SMIL <animateMotion path="..."> signal packets (zero <mpath> Safari bugs).
- Strict prefers-reduced-motion fallback via internal CSS switching .motion-layer <-> .static-layer.
"""

from __future__ import annotations

from typing import Any

from .svg_primitives import svg_open_v2
from .tokens import CANVAS_WIDTH, FONT_MONO, FONT_SANS, ThemeTokens

TOPO_W = CANVAS_WIDTH
TOPO_H = 198


def render_agent_topology_v2(theme: ThemeTokens, _snapshot: dict[str, Any]) -> str:
    """Render the unified animated Agent Engineering Ecosystem SVG (<= 25 KB)."""
    w, h = TOPO_W, TOPO_H
    pfx = f"eco-{theme.name}"

    css = (
        ".static-layer { display: none; } "
        "@media (prefers-reduced-motion: reduce) { "
        ".motion-layer { display: none !important; } "
        ".static-layer { display: inline !important; } "
        "}"
    )

    defs = (
        "<defs>"
        f'<clipPath id="{pfx}-clip"><rect x="0" y="0" width="{w}" height="{h}"/></clipPath>'
        f'<linearGradient id="{pfx}-flow" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{theme.accent_ice}"/>'
        f'<stop offset="100%" stop-color="{theme.accent_violet}"/>'
        "</linearGradient>"
        f'<linearGradient id="{pfx}-core" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{theme.pill_ice_bg}" stop-opacity="{theme.pill_ice_opacity}"/>'
        f'<stop offset="100%" stop-color="{theme.pill_violet_bg}" stop-opacity="{theme.pill_violet_opacity}"/>'
        "</linearGradient>"
        "</defs>"
    )

    # Open architectural dot-grid field (nod to Engineering-Infrastructure's real diagram)
    dots = []
    for gx in range(28, w - 16, 28):
        for gy in range(22, h - 14, 28):
            dots.append(f'<circle cx="{gx}" cy="{gy}" r="0.9" fill="{theme.hairline}" opacity="0.32"/>')

    # Clean execution paths (inline path strings for Safari-safe <animateMotion>)
    p_left_to_mid = "M222,92 C250,92 254,92 280,92"
    p_mid_to_right = "M552,92 C580,92 584,92 610,92"
    p_feedback = "M710,140 C710,176 122,176 122,140"

    wires = (
        f'<g fill="none" stroke-linecap="round">'
        f'<path d="{p_left_to_mid}" stroke="{theme.accent_ice}" stroke-width="1.6" stroke-opacity="0.72"/>'
        f'<polyline points="274,87 281,92 274,97" stroke="{theme.accent_ice}" stroke-width="1.5"/>'
        f'<path d="{p_mid_to_right}" stroke="{theme.accent_violet}" stroke-width="1.6" stroke-opacity="0.72"/>'
        f'<polyline points="604,87 611,92 604,97" stroke="{theme.accent_violet}" stroke-width="1.5"/>'
        f'<path d="{p_feedback}" stroke="url(#{pfx}-flow)" stroke-width="1.2" stroke-opacity="0.52" stroke-dasharray="4 4"/>'
        f'<polyline points="117,147 122,139 127,147" stroke="{theme.accent_ice}" stroke-width="1.3" stroke-opacity="0.65"/>'
        "</g>"
    )

    # 3 Distinct architectural nodes (NOT identical SaaS cards — varied scale & structural role!)
    # 1. Left: agent-profile (Isolation Boundary)
    node_left = (
        '<g>'
        f'<rect x="18" y="42" width="204" height="96" rx="12" fill="{theme.surface_soft}" '
        f'fill-opacity="{theme.surface_soft_opacity}" stroke="{theme.accent_ice}" stroke-opacity="0.45" stroke-width="1.15"/>'
        f'<circle cx="35" cy="64" r="3.6" fill="{theme.accent_ice}"/>'
        f'<text x="47" y="69" font-family="{FONT_MONO}" font-size="14" font-weight="700" '
        f'fill="{theme.ink_primary}">agent-profile</text>'
        f'<text x="35" y="92" font-family="{FONT_SANS}" font-size="13" font-weight="600" '
        f'fill="{theme.accent_ice}">Isolation Layer</text>'
        f'<text x="35" y="114" font-family="{FONT_MONO}" font-size="11.5" '
        f'fill="{theme.ink_muted}">configs · tokens · Git ID</text>'
        "</g>"
    )

    # 2. Center: Engineering-Infrastructure (Hero Core — Inspect -> Verify -> Deliver)
    node_center = (
        '<g>'
        f'<rect x="282" y="28" width="270" height="124" rx="14" fill="url(#{pfx}-core)" '
        f'stroke="url(#{pfx}-flow)" stroke-width="1.4"/>'
        f'<circle cx="301" cy="52" r="3.8" fill="{theme.signal_mint}"/>'
        f'<text x="313" y="57" font-family="{FONT_MONO}" font-size="14.5" font-weight="700" '
        f'fill="{theme.ink_primary}">Engineering-Infrastructure</text>'
        # 3 inline pipeline stages grounded in real ei-arch.png
        f'<rect x="298" y="72" width="74" height="32" rx="7" fill="{theme.github_canvas}" fill-opacity="0.82" stroke="{theme.hairline}" stroke-width="0.9"/>'
        f'<text x="335" y="92.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="12" font-weight="600" fill="{theme.ink_primary}">Inspect</text>'
        f'<rect x="380" y="72" width="74" height="32" rx="7" fill="{theme.github_canvas}" fill-opacity="0.82" stroke="{theme.accent_ice}" stroke-opacity="0.7" stroke-width="1"/>'
        f'<text x="417" y="92.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="{theme.accent_ice}">Verify</text>'
        f'<rect x="462" y="72" width="74" height="32" rx="7" fill="{theme.github_canvas}" fill-opacity="0.82" stroke="{theme.accent_violet}" stroke-opacity="0.7" stroke-width="1"/>'
        f'<text x="499" y="92.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="{theme.accent_violet}">Deliver</text>'
        f'<text x="417" y="129" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" '
        f'fill="{theme.ink_secondary}">Codex · Claude · OpenCode · Antigravity</text>'
        "</g>"
    )

    # 3. Right: skill-loom (Evolution & Evaluation Loop)
    node_right = (
        '<g>'
        f'<rect x="612" y="42" width="202" height="96" rx="12" fill="{theme.surface_soft}" '
        f'fill-opacity="{theme.surface_soft_opacity}" stroke="{theme.accent_violet}" stroke-opacity="0.45" stroke-width="1.15"/>'
        f'<circle cx="629" cy="64" r="3.6" fill="{theme.accent_violet}"/>'
        f'<text x="641" y="69" font-family="{FONT_MONO}" font-size="14" font-weight="700" '
        f'fill="{theme.ink_primary}">skill-loom</text>'
        f'<text x="629" y="92" font-family="{FONT_SANS}" font-size="13" font-weight="600" '
        f'fill="{theme.accent_violet}">Skill Evolution</text>'
        f'<text x="629" y="114" font-family="{FONT_MONO}" font-size="11.5" '
        f'fill="{theme.ink_muted}">evals · rollback · CLI</text>'
        "</g>"
    )

    # Feedback caption
    feedback_label = (
        f'<rect x="336" y="162" width="160" height="20" rx="10" fill="{theme.github_canvas}"/>'
        f'<text x="416" y="176" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" '
        f'fill="{theme.ink_muted}">reversible skill feedback</text>'
    )

    # Animated signal packets (inline SMIL <animateMotion path="...">; negative begin avoids (0,0) parking)
    motion = (
        '<g class="motion-layer">'
        f'<circle r="3.8" fill="{theme.ribbon_ice}">'
        f'<animateMotion dur="2.6s" begin="-0.2s" repeatCount="indefinite" path="{p_left_to_mid}"/>'
        "</circle>"
        f'<circle r="3.8" fill="{theme.ribbon_violet}">'
        f'<animateMotion dur="2.6s" begin="-1.4s" repeatCount="indefinite" path="{p_mid_to_right}"/>'
        "</circle>"
        f'<circle r="3.2" fill="{theme.signal_mint}">'
        f'<animateMotion dur="6.4s" begin="-2.0s" repeatCount="indefinite" path="{p_feedback}"/>'
        "</circle>"
        "</g>"
    )

    static = (
        '<g class="static-layer">'
        f'<circle cx="251" cy="92" r="3.8" fill="{theme.ribbon_ice}"/>'
        f'<circle cx="581" cy="92" r="3.8" fill="{theme.ribbon_violet}"/>'
        f'<circle cx="416" cy="167" r="3.2" fill="{theme.signal_mint}"/>'
        "</g>"
    )

    return (
        svg_open_v2(
            w,
            h,
            "Agent Engineering Ecosystem — agent-profile, Engineering-Infrastructure, and skill-loom",
            "Unified architectural topology showing agent-profile isolation feeding Engineering-Infrastructure (Inspect, Verify, Deliver) and skill-loom reversible skill evaluation.",
            extra_css=css,
        )
        + defs
        + f'<g clip-path="url(#{pfx}-clip)">'
        + "".join(dots)
        + wires
        + node_left
        + node_center
        + node_right
        + feedback_label
        + motion
        + static
        + "</g></svg>"
    )
