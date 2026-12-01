"""Single source of truth for the Crystal Genga // Liquid Glass design system.

Palette harmonized directly with Koooki3's anime key-animation (genga) avatar:
- Snow paper canvas (#F7F9FC), cool periwinkle-silver washes (#C8D0E0 / #B8D0E0)
- Glacier ice-blue rim highlights (#2563EB / #7CC8FF)
- Iris lavender optical accents (#6D4AFF / #C4A7FF)
- Genga signal mint micro-accent (#15803D / #4ADE80)
"""

from __future__ import annotations

from dataclasses import dataclass

# Exact GitHub Profile README container math (validated against .Box-body.p-4 <= 846px)
FULL_WIDTH = 832
HALF_WIDTH = 410
PAIR_GAP = 12  # 410 + 12 + 410 = 832 <= 846px

CARD_RADIUS = 16
WELL_RADIUS = 10
PILL_RADIUS = 999

FONT_SANS = "'Inter', 'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', 'Cascadia Code', 'SFMono-Regular', Consolas, 'Liberation Mono', monospace"

# Language dot colors (harmonized with GitHub Linguist while keeping WCAG legibility)
LANG_COLORS = {
    "Python": "#3572A5",
    "TypeScript": "#3178C6",
    "Kotlin": "#8F6BFF",
    "C#": "#6E4FE8",
    "C++": "#F34B7D",
    "JavaScript": "#D4A72C",
    "Shell": "#48A868",
    "Verilog": "#5B8FB9",
    "TeX": "#3D6117",
}


@dataclass(frozen=True)
class ThemeTokens:
    name: str
    github_canvas: str          # Underlying GitHub page background for WCAG alpha-compositing
    glass_top: str              # Primary glass card gradient top stop
    glass_top_opacity: float
    glass_bottom: str           # Primary glass card gradient bottom stop
    glass_bottom_opacity: float
    glass_sheen: str            # Soft diagonal optical wash
    glass_sheen_opacity: float
    well_fill: str              # Inner inset glass surface
    well_opacity: float
    well_border: str
    well_border_opacity: float
    card_border: str            # Outer hairline border
    card_border_opacity: float
    specular_top: str           # Liquid Glass top-edge refractive specular highlight
    specular_top_opacity: float
    accent_wash_blue: str       # Soft glacier-blue ambient orb gradient
    accent_wash_blue_opacity: float
    accent_wash_violet: str     # Soft iris-lavender ambient orb gradient
    accent_wash_violet_opacity: float
    ink_primary: str            # Primary headings & values (WCAG AAA)
    ink_secondary: str          # Body copy & subtitles (WCAG AA+)
    ink_muted: str              # Metadata, specs & captions (WCAG AA >= 4.5:1)
    accent_blue: str            # Primary interactive/data accent (WCAG AA >= 4.5:1)
    accent_violet: str          # Secondary optical/data accent (WCAG AA >= 4.5:1)
    accent_blue_soft: str       # Pill fill / bar tint
    accent_blue_soft_opacity: float
    accent_violet_soft: str     # Secondary pill fill / badge tint
    accent_violet_soft_opacity: float
    signal_dot: str             # Genga mint live micro-accent
    signal_ring: str
    genga_line: str             # Hairline architectural/genga registration marks
    genga_line_opacity: float
    chart_track: str
    chart_track_opacity: float


LIGHT_THEME = ThemeTokens(
    name="light",
    github_canvas="#FFFFFF",
    glass_top="#F8FBFF",
    glass_top_opacity=0.96,
    glass_bottom="#EEF3FB",
    glass_bottom_opacity=0.94,
    glass_sheen="#FFFFFF",
    glass_sheen_opacity=0.72,
    well_fill="#FFFFFF",
    well_opacity=0.76,
    well_border="#C7D6EC",
    well_border_opacity=0.78,
    card_border="#C4D4EB",
    card_border_opacity=0.90,
    specular_top="#FFFFFF",
    specular_top_opacity=0.98,
    accent_wash_blue="#89CAFF",
    accent_wash_blue_opacity=0.26,
    accent_wash_violet="#C7B2FF",
    accent_wash_violet_opacity=0.22,
    ink_primary="#111A2C",
    ink_secondary="#3B4B64",
    ink_muted="#51617A",
    accent_blue="#1D5FD6",
    accent_violet="#6344E8",
    accent_blue_soft="#DCEBFF",
    accent_blue_soft_opacity=0.88,
    accent_violet_soft="#EAE3FF",
    accent_violet_soft_opacity=0.88,
    signal_dot="#15803D",
    signal_ring="#22C55E",
    genga_line="#8FA8CC",
    genga_line_opacity=0.45,
    chart_track="#DCE6F5",
    chart_track_opacity=0.90,
)

DARK_THEME = ThemeTokens(
    name="dark",
    github_canvas="#0D1117",
    glass_top="#162033",
    glass_top_opacity=0.92,
    glass_bottom="#101726",
    glass_bottom_opacity=0.94,
    glass_sheen="#B9D8FF",
    glass_sheen_opacity=0.07,
    well_fill="#1A263D",
    well_opacity=0.62,
    well_border="#9BC0ED",
    well_border_opacity=0.20,
    card_border="#8BB4E6",
    card_border_opacity=0.26,
    specular_top="#E8F3FF",
    specular_top_opacity=0.34,
    accent_wash_blue="#4DA8FF",
    accent_wash_blue_opacity=0.20,
    accent_wash_violet="#A78BFA",
    accent_wash_violet_opacity=0.18,
    ink_primary="#F0F5FD",
    ink_secondary="#B8C7DF",
    ink_muted="#8FA3C2",
    accent_blue="#80CAFF",
    accent_violet="#C9B0FF",
    accent_blue_soft="#1D3A5F",
    accent_blue_soft_opacity=0.82,
    accent_violet_soft="#2E2559",
    accent_violet_soft_opacity=0.82,
    signal_dot="#4ADE80",
    signal_ring="#4ADE80",
    genga_line="#7CA2D4",
    genga_line_opacity=0.34,
    chart_track="#1F2E49",
    chart_track_opacity=0.90,
)

THEMES: dict[str, ThemeTokens] = {
    "light": LIGHT_THEME,
    "dark": DARK_THEME,
}
