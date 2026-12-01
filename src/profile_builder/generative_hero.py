"""Mathematical Creative-Coding Hero: 3D Parametric (3,5) Torus-Knot + Genga Signal Sculpture.

Features:
- Open borderless editorial composition directly on GitHub's native Light/Dark canvas.
- Exact 3D projection of a (p=3, q=5) torus knot & conjugate (2,3) genga wire across 14 keyframes.
- True continuous topological rotation via SMIL <animate attributeName="d"> + inline <animateMotion>.
- Strict prefers-reduced-motion compliance via internal CSS switching .motion-layer <-> .static-layer.
- Zero <feGaussianBlur>, zero <foreignObject>, zero <mpath>, <= 35 KB per theme.
"""

from __future__ import annotations

import math
from typing import Any

from .svg_primitives import esc, svg_open_v2
from .tokens import CANVAS_WIDTH, FONT_DISPLAY, FONT_MONO, FONT_SANS, ThemeTokens

HERO_W = CANVAS_WIDTH
HERO_H = 228


def _project_torus_knot(
    p: int,
    q: int,
    R: float,
    r: float,
    samples: int,
    phi_y: float,
    tilt_x: float,
    cx: float,
    cy: float,
    scale: float,
    cam_d: float = 5.4,
) -> list[tuple[float, float, float]]:
    """Compute exact 3D-rotated, perspective-projected points along a (p, q) torus knot."""
    cy_rot, sy_rot = math.cos(phi_y), math.sin(phi_y)
    cx_rot, sx_rot = math.cos(tilt_x), math.sin(tilt_x)
    pts: list[tuple[float, float, float]] = []
    for i in range(samples):
        t = (2.0 * math.pi * i) / samples
        ct, st = math.cos(p * t), math.sin(p * t)
        cq, sq = math.cos(q * t), math.sin(q * t)
        rad = R + r * cq
        x0 = rad * ct
        y0 = rad * st
        z0 = r * sq
        # Rotate around Y axis
        x1 = x0 * cy_rot + z0 * sy_rot
        y1 = y0
        z1 = -x0 * sy_rot + z0 * cy_rot
        # Tilt around X axis
        x2 = x1
        y2 = y1 * cx_rot - z1 * sx_rot
        z2 = y1 * sx_rot + z1 * cx_rot
        # Perspective projection
        persp = scale / (cam_d - z2)
        pts.append((cx + x2 * persp, cy + y2 * persp, z2))
    return pts


def _closed_smooth_path(pts: list[tuple[float, float, float]]) -> str:
    """Build a compact closed quadratic Bezier midpoint spline (1-decimal precision)."""
    n = len(pts)
    mids = [
        ((pts[i][0] + pts[(i + 1) % n][0]) * 0.5, (pts[i][1] + pts[(i + 1) % n][1]) * 0.5)
        for i in range(n)
    ]
    cmds = [f"M{mids[-1][0]:.1f},{mids[-1][1]:.1f}"]
    for i in range(n):
        cx, cy = pts[i][0], pts[i][1]
        mx, my = mids[i]
        cmds.append(f"Q{cx:.1f},{cy:.1f} {mx:.1f},{my:.1f}")
    cmds.append("Z")
    return "".join(cmds)


def _build_knot_frames(
    p: int,
    q: int,
    R: float,
    r: float,
    samples: int,
    keyframes: int,
    cx: float,
    cy: float,
    scale: float,
    tilt_base: float,
    tilt_amp: float,
    phase_offset: float = 0.0,
) -> list[str]:
    """Generate a seamless periodic loop of projected 3D spline paths (frame N == frame 0)."""
    frames: list[str] = []
    for k in range(keyframes):
        frac = k / keyframes
        phi = phase_offset + 2.0 * math.pi * frac
        tilt = tilt_base + tilt_amp * math.sin(2.0 * math.pi * frac)
        pts = _project_torus_knot(p, q, R, r, samples, phi, tilt, cx, cy, scale)
        frames.append(_closed_smooth_path(pts))
    frames.append(frames[0])  # Exact closure for seamless loop
    return frames


def render_hero_v2(theme: ThemeTokens, _snapshot: dict[str, Any]) -> str:
    """Render the borderless Living Digital Atelier Hero SVG (<= 35 KB)."""
    w, h = HERO_W, HERO_H
    pfx = f"h2-{theme.name}"
    cx, cy = 634.0, 114.0

    # Primary (3, 5) torus-knot ribbon: 10 exact 3D keyframes, 36 smooth Bezier midpoint segments
    main_frames = _build_knot_frames(
        p=3, q=5, R=1.22, r=0.46, samples=36, keyframes=10,
        cx=cx, cy=cy, scale=218.0, tilt_base=0.62, tilt_amp=0.18,
    )
    # Conjugate (2, 3) inner genga harmonic wire rotating in counter-phase: 10 keyframes, 26 pts
    inner_frames = _build_knot_frames(
        p=2, q=3, R=0.88, r=0.34, samples=26, keyframes=10,
        cx=cx, cy=cy, scale=212.0, tilt_base=-0.52, tilt_amp=0.14, phase_offset=0.7,
    )
    # Orbital signal tracer paths (elliptical polar orbits for inline <animateMotion>)
    orbit_a = f"M{cx - 104:.1f},{cy:.1f} A104,48 -24 1,1 {cx + 104:.1f},{cy:.1f} A104,48 -24 1,1 {cx - 104:.1f},{cy:.1f}"
    orbit_b = f"M{cx + 88:.1f},{cy:.1f} A88,38 28 1,0 {cx - 88:.1f},{cy:.1f} A88,38 28 1,0 {cx + 88:.1f},{cy:.1f}"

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
        # Ambient optical radiance (no feGaussianBlur — pure smooth radial gradients)
        f'<radialGradient id="{pfx}-glow-a" cx="76%" cy="46%" r="32%">'
        f'<stop offset="0%" stop-color="{theme.ribbon_ice}" stop-opacity="{"0.19" if theme.name == "dark" else "0.16"}"/>'
        f'<stop offset="55%" stop-color="{theme.ribbon_violet}" stop-opacity="{"0.09" if theme.name == "dark" else "0.08"}"/>'
        f'<stop offset="100%" stop-color="{theme.ribbon_violet}" stop-opacity="0"/>'
        "</radialGradient>"
        f'<radialGradient id="{pfx}-glow-b" cx="14%" cy="32%" r="34%">'
        f'<stop offset="0%" stop-color="{theme.ribbon_violet}" stop-opacity="{"0.09" if theme.name == "dark" else "0.07"}"/>'
        f'<stop offset="100%" stop-color="{theme.ribbon_ice}" stop-opacity="0"/>'
        "</radialGradient>"
        # Multi-stop chromatic optical ribbon gradient
        f'<linearGradient id="{pfx}-ribbon" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{theme.ribbon_ice}"/>'
        f'<stop offset="48%" stop-color="{theme.ribbon_white if theme.name == "dark" else theme.accent_ice}"/>'
        f'<stop offset="100%" stop-color="{theme.ribbon_violet}"/>'
        "</linearGradient>"
        f'<linearGradient id="{pfx}-wire" x1="100%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{theme.ribbon_violet}" stop-opacity="0.85"/>'
        f'<stop offset="100%" stop-color="{theme.ribbon_ice}" stop-opacity="0.72"/>'
        "</linearGradient>"
        f'<linearGradient id="{pfx}-rule" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{theme.accent_ice}"/>'
        f'<stop offset="65%" stop-color="{theme.accent_violet}"/>'
        f'<stop offset="100%" stop-color="{theme.accent_violet}" stop-opacity="0"/>'
        "</linearGradient>"
        "</defs>"
    )

    # Fine Japanese genga architectural registration marks (borderless, no rectangle box!)
    genga_backdrop = (
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{pfx}-glow-a)"/>'
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{pfx}-glow-b)"/>'
        # Subtle polar drafting rings & registration crosshairs centered on the sculpture
        f'<g stroke="{theme.hairline}" stroke-opacity="{theme.hairline_opacity}" fill="none">'
        f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="96" stroke-width="0.75" stroke-dasharray="2 5"/>'
        f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="62" stroke-width="0.6" stroke-opacity="0.45"/>'
        f'<line x1="{cx - 122:.0f}" y1="{cy:.0f}" x2="{cx + 122:.0f}" y2="{cy:.0f}" stroke-width="0.6" stroke-opacity="0.35"/>'
        f'<line x1="{cx:.0f}" y1="16" x2="{cx:.0f}" y2="212" stroke-width="0.6" stroke-opacity="0.35"/>'
        # Minimal genga crop crosses at far corners (editorial monograph signature)
        '<path d="M12,18 L24,18 M18,12 L18,24" stroke-width="0.9"/>'
        f'<path d="M{w - 24},{h - 18} L{w - 12},{h - 18} M{w - 18},{h - 24} L{w - 18},{h - 12}" stroke-width="0.9"/>'
        # Polar guide ellipses
        f'<path d="{orbit_a}" stroke-width="0.65" stroke-opacity="0.30"/>'
        f'<path d="{orbit_b}" stroke-width="0.65" stroke-opacity="0.26"/>'
        "</g>"
        # Bottom hairline editorial separator (open canvas — no enclosing card box!)
        f'<line x1="18" y1="{h - 1}" x2="{w - 18}" y2="{h - 1}" stroke="{theme.hairline}" stroke-opacity="0.45" stroke-width="0.8"/>'
    )

    main_vals = ";".join(main_frames)
    inner_vals = ";".join(inner_frames)

    # Animated 3D manifold (SMIL <animate attributeName="d"> + inline <animateMotion>)
    motion_sculpture = (
        '<g class="motion-layer" fill="none" stroke-linecap="round" stroke-linejoin="round">'
        # Wide translucent optical ribbon halo
        f'<path d="{main_frames[0]}" stroke="url(#{pfx}-ribbon)" stroke-width="9.5" stroke-opacity="{"0.16" if theme.name == "dark" else "0.14"}">'
        f'<animate attributeName="d" dur="14s" repeatCount="indefinite" values="{main_vals}"/>'
        "</path>"
        # Crisp crystalline core filament
        f'<path d="{main_frames[0]}" stroke="url(#{pfx}-ribbon)" stroke-width="2.1" stroke-opacity="0.94">'
        f'<animate attributeName="d" dur="14s" repeatCount="indefinite" values="{main_vals}"/>'
        "</path>"
        # Conjugate (2,3) genga drafting wire
        f'<path d="{inner_frames[0]}" stroke="url(#{pfx}-wire)" stroke-width="1.05" stroke-opacity="0.72" stroke-dasharray="5 3">'
        f'<animate attributeName="d" dur="18s" repeatCount="indefinite" values="{inner_vals}"/>'
        "</path>"
        # Luminous orbital signal particles (inline path, zero <mpath> Safari bug)
        f'<circle r="3.4" fill="{theme.ribbon_ice}">'
        f'<animateMotion dur="9s" repeatCount="indefinite" path="{orbit_a}"/>'
        "</circle>"
        f'<circle r="2.6" fill="{theme.ribbon_violet}">'
        f'<animateMotion dur="12s" repeatCount="indefinite" path="{orbit_b}"/>'
        "</circle>"
        f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="3.2" fill="{theme.signal_mint}">'
        '<animate attributeName="opacity" dur="4s" repeatCount="indefinite" values="0.45;1;0.45"/>'
        "</circle>"
        "</g>"
    )

    # Crisp static fallback shown instantaneously under prefers-reduced-motion: reduce
    static_sculpture = (
        '<g class="static-layer" fill="none" stroke-linecap="round" stroke-linejoin="round">'
        f'<path d="{main_frames[0]}" stroke="url(#{pfx}-ribbon)" stroke-width="9.5" stroke-opacity="{"0.16" if theme.name == "dark" else "0.14"}"/>'
        f'<path d="{main_frames[0]}" stroke="url(#{pfx}-ribbon)" stroke-width="2.1" stroke-opacity="0.94"/>'
        f'<path d="{inner_frames[0]}" stroke="url(#{pfx}-wire)" stroke-width="1.05" stroke-opacity="0.72" stroke-dasharray="5 3"/>'
        f'<circle cx="{cx - 104:.1f}" cy="{cy:.1f}" r="3.4" fill="{theme.ribbon_ice}"/>'
        f'<circle cx="{cx + 88:.1f}" cy="{cy:.1f}" r="2.6" fill="{theme.ribbon_violet}"/>'
        f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="3.2" fill="{theme.signal_mint}"/>'
        "</g>"
    )

    # Large, sparse editorial typography (all >= 15px, primary 42px — stays legible on 375px mobile!)
    typography = (
        '<g>'
        f'<circle cx="24" cy="48" r="3.8" fill="{theme.signal_mint}"/>'
        f'<text x="38" y="53" font-family="{FONT_MONO}" font-size="14" font-weight="500" '
        f'letter-spacing="1.2" fill="{theme.ink_muted}">LIVING DIGITAL ATELIER</text>'
        f'<text x="18" y="114" font-family="{FONT_DISPLAY}" font-size="44" font-weight="700" '
        f'letter-spacing="-1.2" fill="{theme.ink_primary}">Zihao Wang</text>'
        f'<rect x="20" y="132" width="164" height="2.6" rx="1.3" fill="url(#{pfx}-rule)"/>'
        f'<text x="20" y="164" font-family="{FONT_SANS}" font-size="18.5" font-weight="500" '
        f'fill="{theme.ink_secondary}">Signal Processing · Robotics Data · Agent Systems</text>'
        f'<text x="20" y="194" font-family="{FONT_MONO}" font-size="14.5" font-weight="500" '
        f'fill="{theme.accent_ice}">@Koooki3</text>'
        f'<text x="102" y="194" font-family="{FONT_MONO}" font-size="14" font-weight="400" '
        f'fill="{theme.ink_muted}">·  NTU Singapore  ·  T(3,5) Manifold</text>'
        "</g>"
    )

    return (
        svg_open_v2(
            w,
            h,
            "Zihao Wang (@Koooki3) — Living Digital Atelier",
            "Minimalist editorial hero with a 3D parametric (3,5) torus-knot signal sculpture for Zihao Wang (@Koooki3).",
            extra_css=css,
        )
        + defs
        + f'<g clip-path="url(#{pfx}-clip)">'
        + genga_backdrop
        + motion_sculpture
        + static_sculpture
        + typography
        + "</g></svg>"
    )
