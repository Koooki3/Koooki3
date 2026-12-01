# Design System — Crystal Genga // Liquid Glass

## Visual Direction

This profile fuses six design pillars into one unified visual language derived directly from Koooki3's Japanese key-animation (*genga*) avatar:

- **Minimalism & Engineering Portfolio**: High information clarity, generous internal padding, zero decorative badge walls, strict separation of personal work and upstream open-source contributions.
- **Anime Aesthetic (*Genga* Drafting)**: Clean hairline registration marks (`+`) and subtle frame-index styling reserved strictly for the Hero, Flagship Project (`LEVI`), and Upstream Spotlight (`BrimDeck`).
- **Liquid Glass-Inspired Optics**: Layered translucent `<linearGradient>` / `<radialGradient>` glass washes, inset frost wells, and `1px` top-edge specular refraction highlights — implemented **without `<feGaussianBlur>`** for cross-browser Safari/Camo stability.
- **Futuristic Technology & Bento Grid**: Exact `832px` full-width and `410px` paired cards (`410 + 12 + 410 = 832px <= 846px` GitHub `.Box-body` desktop width) that wrap fluidly to a single full-width column on mobile.

## Color Tokens

All foreground/background pairs are verified via sRGB alpha-compositing over GitHub Light (`#FFFFFF`) and GitHub Dark (`#0D1117`) in `tests/test_tokens_and_wcag.py` (`>= 7.0:1` primary, `>= 4.5:1` secondary/muted/accent).

| Token | Light ("Frost Paper") | Dark ("Cryo Glass") | Role |
| :--- | :--- | :--- | :--- |
| `github_canvas` | `#FFFFFF` | `#0D1117` | Underlying GitHub theme canvas |
| `glass_top` / `glass_bottom` | `#F8FBFF` -> `#EEF3FB` | `#162033` -> `#101726` | Frosted card gradient |
| `well_fill` | `#FFFFFF` (0.76) | `#1A263D` (0.62) | Inset glass container |
| `card_border` | `#C4D4EB` (0.90) | `#8BB4E6` (0.26) | Hairline glass edge |
| `ink_primary` | `#111A2C` | `#F0F5FD` | Titles & primary metrics |
| `ink_secondary` | `#3B4B64` | `#B8C7DF` | Descriptions & subtitles |
| `ink_muted` | `#51617A` | `#8FA3C2` | Specs, metadata & axes |
| `accent_blue` | `#1D5FD6` | `#80CAFF` | Glacier ice-blue primary accent |
| `accent_violet` | `#6344E8` | `#C9B0FF` | Iris lavender secondary accent |
| `signal_dot` | `#15803D` | `#4ADE80` | Live signal micro-accent (avatar homage) |

## Typography, Layout & Motion Rules

- **Fonts**: Native system sans (`Inter / Segoe UI / SF Pro`) and monospace (`JetBrains Mono / Cascadia Code / Consolas`) stacks — no external `@import` fonts (blocked in `<img>`-context SVGs).
- **Text Safety**: Conservative width estimation with `+15%` cross-platform safety buffer (`DejaVu Sans` / `Segoe UI` upper bound) plus explicit `<clipPath>` bounds on every card.
- **Motion Discipline**: Only 2 cards animate (`hero` crystal breath & orbital trace; `signal` live indicator dot), using solely `opacity` and `stroke-dashoffset` (no child `transform` animations). Every animated SVG enforces `@media (prefers-reduced-motion: reduce)`.
