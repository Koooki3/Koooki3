"""Pure-SVG Liquid Glass primitives, Genga registration marks, vector icons, and width-safe text."""

from __future__ import annotations

from xml.sax.saxutils import escape as xml_escape

from .tokens import CARD_RADIUS, FONT_MONO, FONT_SANS, PILL_RADIUS, ThemeTokens

# Conservative worst-case character advance table (DejaVu Sans / Segoe UI upper bound)
_NARROW = set("ilIjtf1!|.,:;'` ")
_WIDE = set("WMm@%&QGOD#")


def esc(text: str) -> str:
    """XML-escape text for safe embedding inside SVG elements and attributes."""
    return xml_escape(str(text), {'"': "&quot;", "'": "&apos;"})


def estimate_text_width(text: str, font_size: float, weight: int = 400, mono: bool = False) -> float:
    """Estimate rendered text width conservatively with +15% cross-platform safety buffer."""
    if not text:
        return 0.0
    if mono:
        return len(text) * font_size * 0.64 * 1.12
    units = 0.0
    for ch in text:
        if ch in _NARROW:
            units += 0.34
        elif ch in _WIDE:
            units += 0.88
        elif ch.isupper():
            units += 0.72
        elif ch.isdigit():
            units += 0.62
        else:
            units += 0.56
    weight_factor = 1.08 if weight >= 600 else 1.0
    return units * font_size * weight_factor * 1.15


def fit_text(text: str, max_width: float, font_size: float, weight: int = 400, mono: bool = False) -> str:
    """Truncate text cleanly with ellipsis if its conservative width exceeds max_width."""
    if estimate_text_width(text, font_size, weight=weight, mono=mono) <= max_width:
        return text
    ellipsis = "…"
    lo, hi = 0, len(text)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        candidate = text[:mid].rstrip() + ellipsis
        if estimate_text_width(candidate, font_size, weight=weight, mono=mono) <= max_width:
            lo = mid
        else:
            hi = mid - 1
    return text[:lo].rstrip() + ellipsis


def svg_open(
    width: int,
    height: int,
    title: str,
    desc: str,
    extra_css: str = "",
) -> str:
    """Open an accessible, deterministic, zero-script SVG root element."""
    reduced_motion = (
        "@media (prefers-reduced-motion: reduce) { "
        "*, *::before, *::after { animation: none !important; transition: none !important; } "
        "}"
    )
    style_block = f"<style>{extra_css} {reduced_motion}</style>" if extra_css else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{esc(title)}">'
        f"<title>{esc(title)}</title>"
        f"<desc>{esc(desc)}</desc>"
        f"{style_block}"
    )


def glass_card_defs(
    prefix: str,
    theme: ThemeTokens,
    width: int,
    height: int,
    orb1: tuple[float, float, float] = (0.14, 0.12, 0.52),
    orb2: tuple[float, float, float] = (0.88, 0.85, 0.50),
    radius: int = CARD_RADIUS,
) -> str:
    """Build pure-gradient Liquid Glass defs (zero feGaussianBlur for Safari stability)."""
    o1x, o1y, o1r = orb1
    o2x, o2y, o2r = orb2
    return (
        "<defs>"
        f'<clipPath id="{prefix}-clip">'
        f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="{radius}" ry="{radius}"/>'
        "</clipPath>"
        f'<clipPath id="{prefix}-content-clip">'
        f'<rect x="16" y="12" width="{width - 32}" height="{height - 24}" rx="6" ry="6"/>'
        "</clipPath>"
        f'<linearGradient id="{prefix}-bg" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{theme.glass_top}" stop-opacity="{theme.glass_top_opacity}"/>'
        f'<stop offset="100%" stop-color="{theme.glass_bottom}" stop-opacity="{theme.glass_bottom_opacity}"/>'
        "</linearGradient>"
        f'<linearGradient id="{prefix}-sheen" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{theme.glass_sheen}" stop-opacity="{theme.glass_sheen_opacity}"/>'
        f'<stop offset="38%" stop-color="{theme.glass_sheen}" stop-opacity="0"/>'
        "</linearGradient>"
        f'<linearGradient id="{prefix}-rim" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{theme.specular_top}" stop-opacity="0"/>'
        f'<stop offset="18%" stop-color="{theme.specular_top}" stop-opacity="{theme.specular_top_opacity}"/>'
        f'<stop offset="82%" stop-color="{theme.specular_top}" stop-opacity="{theme.specular_top_opacity}"/>'
        f'<stop offset="100%" stop-color="{theme.specular_top}" stop-opacity="0"/>'
        "</linearGradient>"
        f'<radialGradient id="{prefix}-orb-blue" cx="{o1x * 100:.1f}%" cy="{o1y * 100:.1f}%" r="{o1r * 100:.1f}%">'
        f'<stop offset="0%" stop-color="{theme.accent_wash_blue}" stop-opacity="{theme.accent_wash_blue_opacity}"/>'
        f'<stop offset="100%" stop-color="{theme.accent_wash_blue}" stop-opacity="0"/>'
        "</radialGradient>"
        f'<radialGradient id="{prefix}-orb-violet" cx="{o2x * 100:.1f}%" cy="{o2y * 100:.1f}%" r="{o2r * 100:.1f}%">'
        f'<stop offset="0%" stop-color="{theme.accent_wash_violet}" stop-opacity="{theme.accent_wash_violet_opacity}"/>'
        f'<stop offset="100%" stop-color="{theme.accent_wash_violet}" stop-opacity="0"/>'
        "</radialGradient>"
        f'<linearGradient id="{prefix}-accent-line" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{theme.accent_blue}"/>'
        f'<stop offset="100%" stop-color="{theme.accent_violet}"/>'
        "</linearGradient>"
        "</defs>"
    )


def glass_card_shell(
    prefix: str,
    theme: ThemeTokens,
    width: int,
    height: int,
    radius: int = CARD_RADIUS,
    genga_marks: bool = False,
    frame_label: str = "",
) -> str:
    """Render layered optical Liquid Glass frame with optional Genga registration accents."""
    parts = [
        f'<g clip-path="url(#{prefix}-clip)">',
        f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="{radius}" fill="url(#{prefix}-bg)"/>',
        f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="{radius}" fill="url(#{prefix}-orb-blue)"/>',
        f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="{radius}" fill="url(#{prefix}-orb-violet)"/>',
        f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="{radius}" fill="url(#{prefix}-sheen)"/>',
    ]
    if genga_marks:
        # Subtle anime key-animation (genga) drafting registration marks at corners
        gl = theme.genga_line
        go = theme.genga_line_opacity
        parts.append(
            f'<g stroke="{gl}" stroke-opacity="{go}" stroke-width="0.9" fill="none">'
            f'<path d="M 14 10 L 14 18 M 10 14 L 18 14"/>'
            f'<path d="M {width - 14} {height - 18} L {width - 14} {height - 10} '
            f'M {width - 18} {height - 14} L {width - 10} {height - 14}"/>'
            f'<line x1="26" y1="14" x2="54" y2="14" stroke-dasharray="2 3"/>'
            "</g>"
        )
        if frame_label:
            parts.append(
                f'<text x="{width - 22}" y="20" text-anchor="end" '
                f'font-family="{FONT_MONO}" font-size="9.5" font-weight="500" '
                f'letter-spacing="0.8" fill="{theme.ink_muted}" opacity="0.85">{esc(frame_label)}</text>'
            )
    parts.append("</g>")
    # Crisp outer glass rim + inner top specular refraction hairline
    parts.append(
        f'<rect x="0.75" y="0.75" width="{width - 1.5}" height="{height - 1.5}" rx="{radius}" '
        f'fill="none" stroke="{theme.card_border}" stroke-opacity="{theme.card_border_opacity}" stroke-width="1"/>'
    )
    parts.append(
        f'<line x1="{radius}" y1="1.5" x2="{width - radius}" y2="1.5" '
        f'stroke="url(#{prefix}-rim)" stroke-width="1.2" stroke-linecap="round"/>'
    )
    return "".join(parts)


def pill(
    x: float,
    y: float,
    text: str,
    theme: ThemeTokens,
    tone: str = "blue",
    font_size: float = 10.5,
    height: float = 22,
    pad_x: float = 9.5,
    mono: bool = False,
    align_right: bool = False,
) -> tuple[str, float]:
    """Render a frosted glass pill badge and return (svg_markup, rendered_width)."""
    text_w = estimate_text_width(text, font_size, weight=600, mono=mono) / 1.06
    w = max(36.0, round(text_w + pad_x * 2, 1))
    rx_x = round(x - w, 1) if align_right else round(x, 1)
    if tone == "violet":
        bg, bg_op, fg = theme.accent_violet_soft, theme.accent_violet_soft_opacity, theme.accent_violet
        bd, bd_op = theme.accent_violet, 0.24
    elif tone == "neutral":
        bg, bg_op, fg = theme.well_fill, theme.well_opacity, theme.ink_secondary
        bd, bd_op = theme.well_border, theme.well_border_opacity
    else:
        bg, bg_op, fg = theme.accent_blue_soft, theme.accent_blue_soft_opacity, theme.accent_blue
        bd, bd_op = theme.accent_blue, 0.24
    ff = FONT_MONO if mono else FONT_SANS
    ty = round(y + height * 0.67, 1)
    tx = round(rx_x + w / 2, 1)
    markup = (
        f'<g>'
        f'<rect x="{rx_x}" y="{y}" width="{w}" height="{height}" rx="{min(PILL_RADIUS, height / 2):.1f}" '
        f'fill="{bg}" fill-opacity="{bg_op}" stroke="{bd}" stroke-opacity="{bd_op}" stroke-width="0.9"/>'
        f'<text x="{tx}" y="{ty}" text-anchor="middle" font-family="{ff}" font-size="{font_size}" '
        f'font-weight="600" fill="{fg}">{esc(text)}</text>'
        f"</g>"
    )
    return markup, w


def vector_icon(name: str, x: float, y: float, color: str, size: float = 16) -> str:
    """Minimalist 16x16 stroke vector glyphs (zero emojis, consistent stroke weight)."""
    scale = size / 16.0
    paths = {
        "robotics": (
            '<rect x="3" y="4.5" width="10" height="7.5" rx="2"/>'
            '<line x1="8" y1="2" x2="8" y2="4.5"/>'
            '<circle cx="6.2" cy="8.2" r="0.9" fill="currentColor" stroke="none"/>'
            '<circle cx="9.8" cy="8.2" r="0.9" fill="currentColor" stroke="none"/>'
            '<line x1="5.5" y1="14" x2="10.5" y2="14"/>'
        ),
        "agent": (
            '<polygon points="8,1.8 13.5,5 13.5,11 8,14.2 2.5,11 2.5,5"/>'
            '<circle cx="8" cy="8" r="2"/>'
            '<line x1="8" y1="1.8" x2="8" y2="6"/>'
        ),
        "signal": (
            '<polyline points="1.8,9.5 4.5,9.5 6.2,4 8.5,12.2 10.6,6.8 12,9.5 14.2,9.5"/>'
        ),
        "native": (
            '<rect x="2" y="2.8" width="12" height="8.6" rx="1.6"/>'
            '<line x1="5.5" y1="13.5" x2="10.5" y2="13.5"/>'
            '<line x1="8" y1="11.4" x2="8" y2="13.5"/>'
        ),
        "star": (
            '<polygon points="8,1.6 9.9,5.6 14.3,6.2 11.1,9.3 11.9,13.7 8,11.6 4.1,13.7 4.9,9.3 1.7,6.2 6.1,5.6"/>'
        ),
        "pr": (
            '<circle cx="4.5" cy="4" r="1.7"/>'
            '<circle cx="4.5" cy="12" r="1.7"/>'
            '<circle cx="11.5" cy="12" r="1.7"/>'
            '<line x1="4.5" y1="5.7" x2="4.5" y2="10.3"/>'
            '<path d="M 11.5 10.3 L 11.5 6.5 C 11.5 4.8 10.2 4 8.4 4 L 7.2 4"/>'
        ),
        "arrow": (
            '<line x1="3.5" y1="12.5" x2="12.5" y2="3.5"/>'
            '<polyline points="6.5,3.5 12.5,3.5 12.5,9.5"/>'
        ),
    }
    inner = paths.get(name, paths["agent"]).replace("currentColor", color)
    return (
        f'<g transform="translate({x:.1f},{y:.1f}) scale({scale:.3f})" '
        f'fill="none" stroke="{color}" stroke-width="1.45" '
        f'stroke-linecap="round" stroke-linejoin="round">{inner}</g>'
    )


def format_count(n: int) -> str:
    """Format integer counts cleanly (e.g., 1104 -> 1.1k, 88 -> 88)."""
    if n >= 1000:
        return f"{n / 1000:.1f}k"
    return str(n)
