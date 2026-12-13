"""V3 Signal Processing Data Visualization — Split into two mobile-legible 400x216 static panels.

Panel A (signal-commits-{light,dark}.svg, 400x216):
- Layer 1 (Observed Data — Primary): 100% LINEAR scale discrete monthly stems & nodes for real
  12-month public default-branch commits (excluding Koooki3/Koooki3). Zero nonlinear distortion.
- Layer 2 (Statistical Trend — Secondary): Lanczos-tapered symmetric Type-II DCT (k <= 3) low-pass
  envelope (mirror-extended -> ZERO periodic boundary wraparound artifact!).
- Hard minimum font-size >= 13px so on 375px mobile (scale 0.858x) every label stays >= 11.1px!

Panel B (signal-map-{light,dark}.svg, 400x216):
- Honestly titled 'Curated Ecosystem' (not pretending to be an auto-graph of all 28 repos).
- Strictly separates BrimDeck-specific merged PRs (metrics.brimdeck_merged_prs) from total external
  PRs and owned repository counts.
"""

from __future__ import annotations

import math
from typing import Any

from .svg_primitives import esc, format_count, svg_open_v2
from .tokens import FONT_MONO, FONT_SANS, ThemeTokens

PANEL_W = 400
PANEL_H = 216


def dct2_symmetric_trend(samples: list[float], max_k: int = 3, out_steps: int = 66) -> list[tuple[float, float]]:
    """Compute Lanczos-tapered Type-II DCT (mirror-symmetric extension -> zero periodic wraparound)."""
    n = len(samples)
    if n == 0:
        return []
    # Exact Type-II DCT coefficients C[k]
    coeffs: list[float] = []
    for k in range(max_k + 1):
        s = sum(samples[i] * math.cos(math.pi * k * (i + 0.5) / n) for i in range(n))
        scale = (1.0 / n) if k == 0 else (2.0 / n)
        # Gentle raised-cosine Lanczos sigma taper on higher modes to suppress Gibbs ringing
        sigma = 1.0 if k == 0 else math.sin(math.pi * k / (max_k + 1)) / (math.pi * k / (max_k + 1))
        coeffs.append(s * scale * sigma)

    # Reconstruct continuous smooth trend across [0, n-1]
    pts: list[tuple[float, float]] = []
    for step in range(out_steps + 1):
        t = (n - 1) * (step / out_steps)
        val = coeffs[0]
        for k in range(1, max_k + 1):
            val += coeffs[k] * math.cos(math.pi * k * (t + 0.5) / n)
        pts.append((t, max(0.0, val)))
    return pts


def _nice_ceiling(val: int) -> int:
    if val <= 10:
        return max(10, val)
    if val <= 50:
        return int(math.ceil(val / 10) * 10)
    if val <= 200:
        return int(math.ceil(val / 50) * 50)
    return int(math.ceil(val / 100) * 100)


def render_signal_commits_v3(theme: ThemeTokens, snapshot: dict[str, Any]) -> str:
    """Render Panel A (400x216, STATIC): Linear Observed Public Commits + Symmetric DCT-II Trend."""
    w, h = PANEL_W, PANEL_H
    pfx = f"sc3-{theme.name}"
    metrics = snapshot.get("metrics", {})
    months: list[str] = list(metrics.get("window_months") or [])
    counts: list[int] = [int(c) for c in (metrics.get("monthly_commits") or [])]
    total_12m = int(metrics.get("public_commits_12m", sum(counts)))

    defs = (
        "<defs>"
        f'<clipPath id="{pfx}-clip"><rect x="0" y="0" width="{w}" height="{h}" rx="14"/></clipPath>'
        f'<linearGradient id="{pfx}-trend-fill" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{theme.ribbon_ice}" stop-opacity="{"0.20" if theme.name == "dark" else "0.16"}"/>'
        f'<stop offset="100%" stop-color="{theme.ribbon_violet}" stop-opacity="0"/>'
        "</linearGradient>"
        f'<linearGradient id="{pfx}-trend-stroke" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{theme.accent_ice}"/>'
        f'<stop offset="100%" stop-color="{theme.accent_violet}"/>'
        "</linearGradient>"
        "</defs>"
    )

    frame = (
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14" '
        f'fill="{theme.surface_soft}" fill-opacity="{theme.surface_soft_opacity}" '
        f'stroke="{theme.hairline}" stroke-opacity="{theme.hairline_opacity}" stroke-width="1"/>'
    )

    # Header (>= 13px mobile-safe typography!)
    header = (
        f'<text x="18" y="30" font-family="{FONT_SANS}" font-size="16" font-weight="700" '
        f'fill="{theme.ink_primary}">Public Commits</text>'
        f'<text x="{w - 18}" y="30" text-anchor="end" font-family="{FONT_MONO}" font-size="13.5" font-weight="600" '
        f'fill="{theme.accent_ice}">{total_12m} / 12m</text>'
        f'<line x1="18" y1="42" x2="{w - 18}" y2="42" stroke="{theme.hairline}" stroke-opacity="0.45" stroke-width="0.8"/>'
    )

    # Plot bounds (strict linear scale with generous Y-tick breathing room!)
    gx0, gx1 = 56.0, float(w - 22)
    gy_base, gy_top = 172.0, 66.0
    gh = gy_base - gy_top

    parts: list[str] = []
    if counts and len(counts) == 12:
        trend_pts = dct2_symmetric_trend([float(c) for c in counts], max_k=3, out_steps=66)
        raw_max = max(max(counts), max((y for _, y in trend_pts), default=0.0))
        y_ceil = _nice_ceiling(int(math.ceil(raw_max * 1.04)))
        y_mid = y_ceil // 2

        # Linear Y-axis reference lines & >= 13px ticks
        for tick_val, ty in ((0, gy_base), (y_mid, gy_base - gh * 0.5), (y_ceil, gy_top)):
            dash = "" if tick_val == 0 else ' stroke-dasharray="3 4"'
            op = "0.75" if tick_val == 0 else "0.35"
            parts.append(
                f'<line x1="{gx0:.1f}" y1="{ty:.1f}" x2="{gx1:.1f}" y2="{ty:.1f}" '
                f'stroke="{theme.hairline}" stroke-opacity="{op}" stroke-width="0.9"{dash}/>'
                f'<text x="{gx0 - 7:.1f}" y="{ty + 4.5:.1f}" text-anchor="end" '
                f'font-family="{FONT_MONO}" font-size="13" fill="{theme.ink_muted}">{tick_val}</text>'
            )

        def to_xy(t_idx: float, val: float) -> tuple[float, float]:
            px = gx0 + (t_idx / 11.0) * (gx1 - gx0)
            py = gy_base - (max(0.0, min(float(y_ceil), val)) / y_ceil) * gh
            return px, py

        # Layer 2 (Secondary): Lanczos-tapered symmetric DCT-II trend envelope
        poly = [to_xy(t, y) for t, y in trend_pts]
        line_d = "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in poly)
        area_d = f"{line_d} L{gx1:.1f},{gy_base:.1f} L{gx0:.1f},{gy_base:.1f} Z"
        parts.append(f'<path d="{area_d}" fill="url(#{pfx}-trend-fill)"/>')
        parts.append(
            f'<path d="{line_d}" fill="none" stroke="url(#{pfx}-trend-stroke)" '
            f'stroke-width="1.6" stroke-opacity="0.48"/>'
        )

        # Layer 1 (Primary): Exact linear observed discrete monthly stems & nodes
        peak_val = max(counts)
        for i, val in enumerate(counts):
            px, py = to_xy(float(i), float(val))
            col = theme.accent_ice if i < 9 else theme.accent_violet
            if val > 0:
                parts.append(
                    f'<line x1="{px:.1f}" y1="{gy_base:.1f}" x2="{px:.1f}" y2="{py:.1f}" '
                    f'stroke="{col}" stroke-width="2.4" stroke-linecap="round"/>'
                )
                parts.append(
                    f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.0" fill="{theme.github_canvas}" '
                    f'stroke="{col}" stroke-width="2.1"/>'
                )
                # Label the highest peak clearly without colliding with right border
                if val == peak_val and val > 0:
                    tx = min(gx1 - 12, max(gx0 + 14, px))
                    parts.append(
                        f'<text x="{tx:.1f}" y="{max(58.0, py - 9):.1f}" text-anchor="middle" '
                        f'font-family="{FONT_MONO}" font-size="13" font-weight="700" fill="{col}">{val}</text>'
                    )
            else:
                # Visually distinct hollow dot for verified 0 months
                parts.append(
                    f'<circle cx="{px:.1f}" cy="{gy_base:.1f}" r="2.6" fill="{theme.surface_soft}" '
                    f'stroke="{theme.hairline}" stroke-width="1.2"/>'
                )

        # Clean start & end month labels (>= 13px)
        parts.append(
            f'<text x="{gx0:.1f}" y="198" text-anchor="start" font-family="{FONT_MONO}" '
            f'font-size="13" fill="{theme.ink_muted}">{esc(months[0])}</text>'
        )
        parts.append(
            f'<text x="{gx1:.1f}" y="198" text-anchor="end" font-family="{FONT_MONO}" '
            f'font-size="13" fill="{theme.ink_muted}">{esc(months[-1])}</text>'
        )

    return (
        svg_open_v2(
            w,
            h,
            f"Public Default-Branch Commits ({total_12m} over 12 months)",
            f"Linear discrete monthly stems for {total_12m} public default-branch commits with symmetric DCT-II trend envelope.",
        )
        + defs
        + f'<g clip-path="url(#{pfx}-clip)">'
        + frame
        + header
        + "".join(parts)
        + "</g></svg>"
    )


def render_signal_map_v3(theme: ThemeTokens, snapshot: dict[str, Any]) -> str:
    """Render Panel B (400x216, STATIC): Honestly Labeled Curated Ecosystem Map."""
    w, h = PANEL_W, PANEL_H
    pfx = f"sm3-{theme.name}"
    metrics = snapshot.get("metrics", {})

    owned_n = int(metrics.get("owned_original_repos", 0))
    public_n = int(metrics.get("public_repos", 0))
    # STRICT P0 FIX: BrimDeck node strictly uses brimdeck_merged_prs (never external_merged_prs!)
    brim_prs = int(metrics.get("brimdeck_merged_prs", 0))
    brim_stars = int(metrics.get("brimdeck_stars", 0))
    brim_open = int(metrics.get("brimdeck_open_prs", 0))

    defs = (
        "<defs>"
        f'<clipPath id="{pfx}-clip"><rect x="0" y="0" width="{w}" height="{h}" rx="14"/></clipPath>'
        f'<radialGradient id="{pfx}-orb" cx="50%" cy="58%" r="44%">'
        f'<stop offset="0%" stop-color="{theme.ribbon_violet}" stop-opacity="{"0.16" if theme.name == "dark" else "0.11"}"/>'
        f'<stop offset="100%" stop-color="{theme.ribbon_ice}" stop-opacity="0"/>'
        "</radialGradient>"
        "</defs>"
    )

    frame = (
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14" '
        f'fill="{theme.surface_soft}" fill-opacity="{theme.surface_soft_opacity}" '
        f'stroke="{theme.hairline}" stroke-opacity="{theme.hairline_opacity}" stroke-width="1"/>'
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14" fill="url(#{pfx}-orb)"/>'
    )

    cx, cy = 176.0, 124.0
    content = (
        f'<text x="18" y="30" font-family="{FONT_SANS}" font-size="16" font-weight="700" '
        f'fill="{theme.ink_primary}">Curated Ecosystem</text>'
        f'<text x="{w - 18}" y="30" text-anchor="end" font-family="{FONT_MONO}" font-size="13" '
        f'fill="{theme.ink_muted}">{owned_n} owned · {public_n} pub</text>'
        f'<line x1="18" y1="42" x2="{w - 18}" y2="42" stroke="{theme.hairline}" stroke-opacity="0.45" stroke-width="0.8"/>'
        # Concentric polar orbits: solid inner = owned projects, dashed outer = upstream contribution
        f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="42" fill="none" stroke="{theme.accent_ice}" stroke-opacity="0.38" stroke-width="1.1"/>'
        f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="70" fill="none" stroke="{theme.accent_violet}" stroke-opacity="0.46" stroke-width="1.1" stroke-dasharray="4 4"/>'
        # Spokes
        f'<line x1="{cx:.0f}" y1="{cy:.0f}" x2="{cx - 38:.0f}" y2="{cy - 18:.0f}" stroke="{theme.accent_ice}" stroke-opacity="0.4" stroke-width="1.2"/>'
        f'<line x1="{cx:.0f}" y1="{cy:.0f}" x2="{cx - 35:.0f}" y2="{cy + 24:.0f}" stroke="{theme.accent_ice}" stroke-opacity="0.4" stroke-width="1.2"/>'
        f'<line x1="{cx:.0f}" y1="{cy:.0f}" x2="{cx + 60:.0f}" y2="{cy - 34:.0f}" stroke="{theme.accent_violet}" stroke-opacity="0.52" stroke-width="1.2"/>'
        # Core node: Owned original repos
        f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="18" fill="{theme.pill_ice_bg}" fill-opacity="{theme.pill_ice_opacity}" '
        f'stroke="{theme.accent_ice}" stroke-width="1.5"/>'
        f'<text x="{cx:.0f}" y="{cy + 5:.0f}" text-anchor="middle" font-family="{FONT_MONO}" font-size="14" font-weight="700" '
        f'fill="{theme.accent_ice}">{owned_n}</text>'
        # Owned satellite 1: LEVI
        f'<circle cx="{cx - 38:.0f}" cy="{cy - 18:.0f}" r="6" fill="{theme.accent_ice}"/>'
        f'<text x="{cx - 50:.0f}" y="{cy - 13:.0f}" text-anchor="end" font-family="{FONT_MONO}" font-size="14" font-weight="700" '
        f'fill="{theme.ink_primary}">LEVI</text>'
        # Owned satellite 2: Infra (4) — Engineering-Infrastructure, Research-Infrastructure, agent-profile, skill-loom
        f'<circle cx="{cx - 35:.0f}" cy="{cy + 24:.0f}" r="5.5" fill="{theme.accent_ice}" opacity="0.88"/>'
        f'<text x="{cx - 47:.0f}" y="{cy + 29:.0f}" text-anchor="end" font-family="{FONT_MONO}" font-size="13.5" font-weight="600" '
        f'fill="{theme.ink_secondary}">Infra (4)</text>'
        # Outer Upstream node: BrimDeck (strictly BrimDeck-specific PRs!)
        f'<circle cx="{cx + 60:.0f}" cy="{cy - 34:.0f}" r="8" fill="{theme.pill_violet_bg}" '
        f'stroke="{theme.accent_violet}" stroke-width="1.7"/>'
        f'<circle cx="{cx + 60:.0f}" cy="{cy - 34:.0f}" r="3.2" fill="{theme.accent_violet}"/>'
        f'<text x="{cx + 74:.0f}" y="{cy - 38:.0f}" font-family="{FONT_MONO}" font-size="14.5" font-weight="700" '
        f'fill="{theme.accent_violet}">BrimDeck</text>'
        f'<text x="{cx + 74:.0f}" y="{cy - 19:.0f}" font-family="{FONT_MONO}" font-size="13" '
        f'fill="{theme.ink_secondary}">{brim_prs} PRs · ★{format_count(brim_stars)}</text>'
        f'<text x="{cx + 74:.0f}" y="{cy + 46:.0f}" font-family="{FONT_MONO}" font-size="13" '
        f'fill="{theme.ink_muted}">Upstream · {brim_open} open</text>'
    )

    return (
        svg_open_v2(
            w,
            h,
            "Curated Project Ecosystem Map",
            f"Curated relationship diagram showing {owned_n} owned repositories (LEVI, 3 Agent tools) and upstream contributions to MoFeng2223/BrimDeck ({brim_prs} merged PRs).",
        )
        + defs
        + f'<g clip-path="url(#{pfx}-clip)">'
        + frame
        + content
        + "</g></svg>"
    )
