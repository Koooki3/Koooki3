"""Static Signal-Processing Data Visualization: Discrete Fourier Shipping Signal + Repo Constellation.

Mathematically maps real 12-month GitHub REST data:
- Primary visual layer: Exact discrete monthly data stems & nodes (truth-first).
- Secondary visual layer: Subtle real Discrete Fourier Transform (DFT, k=0..4) harmonic envelope.
- Right panel: Polar Repository & Upstream Constellation driven strictly by real snapshot counts.
- Strictly STATIC (0 animations) to preserve calm gallery cadence and mobile battery.
"""

from __future__ import annotations

import math
from typing import Any

from .svg_primitives import esc, format_count, svg_open_v2
from .tokens import CANVAS_WIDTH, FONT_MONO, FONT_SANS, ThemeTokens

SIGNAL_W = CANVAS_WIDTH
SIGNAL_H = 188


def _dft_lowpass_curve(samples: list[float], max_k: int, out_steps: int) -> list[tuple[float, float]]:
    """Compute real Discrete Fourier Transform low-pass reconstruction on [0, N-1]."""
    n = len(samples)
    if n == 0:
        return []
    # Compute DFT coefficients X[k]
    re = [0.0] * (max_k + 1)
    im = [0.0] * (max_k + 1)
    for k in range(max_k + 1):
        for i, val in enumerate(samples):
            ang = 2.0 * math.pi * k * i / n
            re[k] += val * math.cos(ang)
            im[k] -= val * math.sin(ang)
        re[k] /= n
        im[k] /= n

    # Reconstruct continuous envelope
    pts: list[tuple[float, float]] = []
    for s in range(out_steps + 1):
        t = (n - 1) * (s / out_steps)
        y = re[0]
        for k in range(1, max_k + 1):
            ang = 2.0 * math.pi * k * t / n
            factor = 1.0 if (k == n / 2) else 2.0
            y += factor * (re[k] * math.cos(ang) - im[k] * math.sin(ang))
        pts.append((t, max(0.0, y)))
    return pts


def render_signal_v2(theme: ThemeTokens, snapshot: dict[str, Any]) -> str:
    """Render static borderless DFT Shipping Signal + Repository Constellation SVG."""
    w, h = SIGNAL_W, SIGNAL_H
    pfx = f"sig2-{theme.name}"

    prof = snapshot.get("profile", {})
    oss = snapshot.get("open_source", {})
    up = snapshot.get("upstream_spotlight", {})
    cadence = snapshot.get("activity_cadence", {})

    months: list[str] = list(cadence.get("months") or [])
    counts: list[int] = [int(c) for c in (cadence.get("counts") or [])]
    owned_n = int(prof.get("owned_original_repos", 0))
    public_n = int(prof.get("public_repos", 0))
    merged_prs = int(oss.get("total_merged_external_prs", 0))
    open_prs = int(oss.get("total_open_external_prs", 0))
    up_stars = int(up.get("stars", 0))

    defs = (
        "<defs>"
        f'<clipPath id="{pfx}-clip"><rect x="0" y="0" width="{w}" height="{h}"/></clipPath>'
        f'<linearGradient id="{pfx}-dft-fill" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{theme.ribbon_ice}" stop-opacity="{"0.24" if theme.name == "dark" else "0.20"}"/>'
        f'<stop offset="100%" stop-color="{theme.ribbon_violet}" stop-opacity="0"/>'
        "</linearGradient>"
        f'<linearGradient id="{pfx}-dft-stroke" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{theme.accent_ice}"/>'
        f'<stop offset="100%" stop-color="{theme.accent_violet}"/>'
        "</linearGradient>"
        f'<radialGradient id="{pfx}-orb" cx="82%" cy="54%" r="24%">'
        f'<stop offset="0%" stop-color="{theme.ribbon_violet}" stop-opacity="{"0.16" if theme.name == "dark" else "0.12"}"/>'
        f'<stop offset="100%" stop-color="{theme.ribbon_ice}" stop-opacity="0"/>'
        "</radialGradient>"
        "</defs>"
    )

    # Open editorial framing (top/bottom delicate rules + center vertical divider — no closed box!)
    frame = (
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{pfx}-orb)"/>'
        f'<line x1="18" y1="1" x2="{w - 18}" y2="1" stroke="{theme.hairline}" stroke-opacity="0.45" stroke-width="0.8"/>'
        f'<line x1="510" y1="18" x2="510" y2="{h - 18}" stroke="{theme.hairline}" stroke-opacity="0.45" stroke-width="0.8" stroke-dasharray="2 4"/>'
        f'<line x1="18" y1="{h - 1}" x2="{w - 18}" y2="{h - 1}" stroke="{theme.hairline}" stroke-opacity="0.45" stroke-width="0.8"/>'
    )

    # LEFT ZONE (x: 18..490): Discrete Monthly Stems (primary) + DFT Harmonic Envelope (secondary)
    gx0, gx1 = 28.0, 482.0
    gy_base, gy_top = 148.0, 62.0
    gh = gy_base - gy_top

    left_parts = [
        f'<text x="18" y="28" font-family="{FONT_SANS}" font-size="15.5" font-weight="700" '
        f'fill="{theme.ink_primary}">Public Shipping Signal</text>',
        f'<text x="490" y="27.5" text-anchor="end" font-family="{FONT_MONO}" font-size="11.5" '
        f'fill="{theme.ink_muted}">Discrete stems + DFT(k≤4) envelope</text>',
        # Subtle baseline & mid reference grid
        f'<line x1="{gx0:.1f}" y1="{gy_base:.1f}" x2="{gx1:.1f}" y2="{gy_base:.1f}" '
        f'stroke="{theme.hairline}" stroke-opacity="0.72" stroke-width="1"/>',
        f'<line x1="{gx0:.1f}" y1="{gy_base - gh * 0.5:.1f}" x2="{gx1:.1f}" y2="{gy_base - gh * 0.5:.1f}" '
        f'stroke="{theme.hairline}" stroke-opacity="0.32" stroke-width="0.8" stroke-dasharray="3 4"/>',
    ]

    if counts and len(counts) == 12:
        # Gentle power compression solely for display readability while preserving exact value labels
        max_v = max(counts) or 1
        norm = [(c / max_v) ** 0.65 if c > 0 else 0.0 for c in counts]
        dft_pts = _dft_lowpass_curve(norm, max_k=4, out_steps=72)

        def to_xy(t_idx: float, norm_y: float) -> tuple[float, float]:
            px = gx0 + (t_idx / 11.0) * (gx1 - gx0)
            py = gy_base - min(1.04, max(0.0, norm_y)) * gh
            return px, py

        # Secondary translucent DFT harmonic ribbon
        poly_pts = [to_xy(t, y) for t, y in dft_pts]
        line_d = "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in poly_pts)
        area_d = f"{line_d} L{gx1:.1f},{gy_base:.1f} L{gx0:.1f},{gy_base:.1f} Z"
        left_parts.append(f'<path d="{area_d}" fill="url(#{pfx}-dft-fill)"/>')
        left_parts.append(
            f'<path d="{line_d}" fill="none" stroke="url(#{pfx}-dft-stroke)" '
            f'stroke-width="1.4" stroke-opacity="0.46"/>'
        )

        # Primary high-contrast discrete monthly data stems & nodes
        for i, val in enumerate(counts):
            px, py = to_xy(float(i), norm[i])
            c_node = theme.accent_ice if i < 9 else theme.accent_violet
            if val > 0:
                left_parts.append(
                    f'<line x1="{px:.1f}" y1="{gy_base:.1f}" x2="{px:.1f}" y2="{py:.1f}" '
                    f'stroke="{c_node}" stroke-width="2.1" stroke-linecap="round"/>'
                )
                left_parts.append(
                    f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.2" fill="{theme.github_canvas}" '
                    f'stroke="{c_node}" stroke-width="2"/>'
                )
                # Explicit numeric callouts on significant peaks (truth-first)
                if val >= 20 or i == 11:
                    left_parts.append(
                        f'<text x="{px:.1f}" y="{py - 9:.1f}" text-anchor="middle" '
                        f'font-family="{FONT_MONO}" font-size="11" font-weight="700" '
                        f'fill="{c_node}">{val}</text>'
                    )
            else:
                left_parts.append(
                    f'<circle cx="{px:.1f}" cy="{gy_base:.1f}" r="2.2" fill="{theme.hairline}" opacity="0.7"/>'
                )

        # Clean month axis ticks
        for idx in (0, 6, 11):
            px, _ = to_xy(float(idx), 0.0)
            anchor = "start" if idx == 0 else ("end" if idx == 11 else "middle")
            left_parts.append(
                f'<text x="{px:.1f}" y="168" text-anchor="{anchor}" '
                f'font-family="{FONT_MONO}" font-size="11" fill="{theme.ink_muted}">{esc(months[idx])}</text>'
            )

    # RIGHT ZONE (x: 530..814): Polar Repository & Upstream Constellation (generous right margin)
    rcx, rcy = 652.0, 108.0
    right_parts = [
        f'<text x="530" y="28" font-family="{FONT_SANS}" font-size="15.5" font-weight="700" '
        f'fill="{theme.ink_primary}">Constellation</text>',
        f'<text x="814" y="27.5" text-anchor="end" font-family="{FONT_MONO}" font-size="11.5" '
        f'fill="{theme.ink_muted}">{owned_n} owned · {public_n} pub</text>',
        # Concentric polar orbits (inner = owned repos, outer dashed = upstream OSS)
        f'<circle cx="{rcx:.0f}" cy="{rcy:.0f}" r="36" fill="none" stroke="{theme.accent_ice}" '
        f'stroke-opacity="0.34" stroke-width="1"/>',
        f'<circle cx="{rcx:.0f}" cy="{rcy:.0f}" r="58" fill="none" stroke="{theme.accent_violet}" '
        f'stroke-opacity="0.42" stroke-width="1" stroke-dasharray="4 4"/>',
        # Radial spokes
        f'<line x1="{rcx:.0f}" y1="{rcy:.0f}" x2="{rcx - 32:.0f}" y2="{rcy - 16:.0f}" stroke="{theme.accent_ice}" stroke-opacity="0.35" stroke-width="1"/>',
        f'<line x1="{rcx:.0f}" y1="{rcy:.0f}" x2="{rcx - 30:.0f}" y2="{rcy + 20:.0f}" stroke="{theme.accent_ice}" stroke-opacity="0.35" stroke-width="1"/>',
        f'<line x1="{rcx:.0f}" y1="{rcy:.0f}" x2="{rcx + 50:.0f}" y2="{rcy - 30:.0f}" stroke="{theme.accent_violet}" stroke-opacity="0.45" stroke-width="1"/>',
        # Core node: Koooki3
        f'<circle cx="{rcx:.0f}" cy="{rcy:.0f}" r="15" fill="{theme.pill_ice_bg}" fill-opacity="{theme.pill_ice_opacity}" '
        f'stroke="{theme.accent_ice}" stroke-width="1.4"/>',
        f'<text x="{rcx:.0f}" y="{rcy + 4.5:.0f}" text-anchor="middle" font-family="{FONT_MONO}" '
        f'font-size="12" font-weight="700" fill="{theme.accent_ice}">{owned_n}</text>',
        # Owned satellite 1: LEVI
        f'<circle cx="{rcx - 32:.0f}" cy="{rcy - 16:.0f}" r="5" fill="{theme.accent_ice}"/>',
        f'<text x="{rcx - 42:.0f}" y="{rcy - 12:.0f}" text-anchor="end" font-family="{FONT_MONO}" '
        f'font-size="11.5" font-weight="600" fill="{theme.ink_primary}">LEVI</text>',
        # Owned satellite 2: Agent Ecosystem (3 repos)
        f'<circle cx="{rcx - 30:.0f}" cy="{rcy + 20:.0f}" r="4.8" fill="{theme.accent_ice}" opacity="0.85"/>',
        f'<text x="{rcx - 40:.0f}" y="{rcy + 24:.0f}" text-anchor="end" font-family="{FONT_MONO}" '
        f'font-size="11.5" font-weight="600" fill="{theme.ink_secondary}">Agents (3)</text>',
        # Outer Upstream Satellite: BrimDeck (distinct violet ring, clearly marked Upstream!)
        f'<circle cx="{rcx + 50:.0f}" cy="{rcy - 30:.0f}" r="7" fill="{theme.pill_violet_bg}" '
        f'stroke="{theme.accent_violet}" stroke-width="1.6"/>',
        f'<circle cx="{rcx + 50:.0f}" cy="{rcy - 30:.0f}" r="2.8" fill="{theme.accent_violet}"/>',
        f'<text x="{rcx + 62:.0f}" y="{rcy - 33:.0f}" font-family="{FONT_MONO}" font-size="11.5" '
        f'font-weight="700" fill="{theme.accent_violet}">BrimDeck</text>',
        f'<text x="{rcx + 62:.0f}" y="{rcy - 19:.0f}" font-family="{FONT_MONO}" font-size="10.2" '
        f'fill="{theme.ink_muted}">{merged_prs} PRs · ★{format_count(up_stars)}</text>',
        # Bottom live open PRs summary
        f'<text x="{rcx + 62:.0f}" y="{rcy + 44:.0f}" font-family="{FONT_MONO}" font-size="10.5" '
        f'fill="{theme.ink_muted}">{open_prs} open PRs</text>',
    ]

    return (
        svg_open_v2(
            w,
            h,
            "Public Shipping Signal and Repository Constellation",
            f"12-month discrete public shipping stems with DFT low-pass envelope, plus constellation of {owned_n} owned repos and {merged_prs} merged upstream PRs.",
        )
        + defs
        + f'<g clip-path="url(#{pfx}-clip)">'
        + frame
        + "".join(left_parts)
        + "".join(right_parts)
        + "</g></svg>"
    )
