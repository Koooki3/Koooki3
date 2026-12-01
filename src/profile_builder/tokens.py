"""V2 Design System Tokens — Genga Signal Atelier (Open Editorial Canvas + Optical Accents)."""

from __future__ import annotations

from dataclasses import dataclass

# Exact GitHub Profile README .Box-body desktop width budget (<= 846px)
CANVAS_WIDTH = 832

FONT_DISPLAY = "'Inter', 'SF Pro Display', 'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
FONT_SANS = "'Inter', 'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', 'Cascadia Code', 'SFMono-Regular', Consolas, 'Liberation Mono', monospace"


@dataclass(frozen=True)
class ThemeTokens:
    name: str
    github_canvas: str          # Actual GitHub page background for WCAG alpha-compositing
    surface_soft: str           # Subtle translucent editorial plane (never heavy box)
    surface_soft_opacity: float
    surface_mat: str            # Gallery mat studio tone (used by screenshot plates & nodes)
    hairline: str               # Architectural / genga precision rule
    hairline_opacity: float
    ink_primary: str            # Display & primary headings (WCAG AAA >= 7:1)
    ink_secondary: str          # Supporting labels & nodes (WCAG AA >= 4.5:1)
    ink_muted: str              # Specs, coordinates, axes (WCAG AA >= 4.5:1)
    accent_ice: str             # Glacier ice-blue primary optical accent (WCAG AA >= 4.5:1)
    accent_violet: str          # Iris lavender secondary optical accent (WCAG AA >= 4.5:1)
    ribbon_ice: str             # Luminous optical gradient highlight (non-text art)
    ribbon_violet: str          # Luminous optical gradient tail (non-text art)
    ribbon_white: str           # Specular crystal core highlight (non-text art)
    signal_mint: str            # Genga registration micro-accent (avatar homage)
    pill_ice_bg: str
    pill_ice_opacity: float
    pill_violet_bg: str
    pill_violet_opacity: float


LIGHT_THEME = ThemeTokens(
    name="light",
    github_canvas="#FFFFFF",
    surface_soft="#F4F7FC",
    surface_soft_opacity=0.92,
    surface_mat="#F3F6FB",
    hairline="#C5D4E8",
    hairline_opacity=0.82,
    ink_primary="#0F172A",
    ink_secondary="#334155",
    ink_muted="#4B5B73",
    accent_ice="#1D5BD6",
    accent_violet="#6342E8",
    ribbon_ice="#3898FF",
    ribbon_violet="#8B6BFF",
    ribbon_white="#FFFFFF",
    signal_mint="#15803D",
    pill_ice_bg="#E1EEFF",
    pill_ice_opacity=0.90,
    pill_violet_bg="#ECE5FF",
    pill_violet_opacity=0.90,
)

DARK_THEME = ThemeTokens(
    name="dark",
    github_canvas="#0D1117",
    surface_soft="#141C2B",
    surface_soft_opacity=0.88,
    surface_mat="#131B2A",
    hairline="#7AA2D6",
    hairline_opacity=0.28,
    ink_primary="#F1F6FE",
    ink_secondary="#B8C7DE",
    ink_muted="#8CA0BF",
    accent_ice="#7EC8FF",
    accent_violet="#C8AEFF",
    ribbon_ice="#63C0FF",
    ribbon_violet="#B794FF",
    ribbon_white="#F0F7FF",
    signal_mint="#4ADE80",
    pill_ice_bg="#1B3558",
    pill_ice_opacity=0.84,
    pill_violet_bg="#2B2252",
    pill_violet_opacity=0.84,
)

THEMES: dict[str, ThemeTokens] = {
    "light": LIGHT_THEME,
    "dark": DARK_THEME,
}
