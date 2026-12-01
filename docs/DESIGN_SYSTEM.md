# Design System V2 — Genga Signal Atelier

## Evolution from V1 to V2 (ADR)

V1 established reliable data automation and theme tokens, but relied on 11 uniform rounded-rectangle SVG boxes (~420 visible words, zero real product visuals, basic opacity breathing). Following benchmark analysis (`antfu`, `sindresorhus`, `anuraghazra`, `DenverCoder1`, `braydoncoyer`, `lowlighter`, `Platane`, `jh3y`, `egoist`, `charliegerard`) and adversarial evaluation of three V2 concepts:

- **Rejected — Kinetic Ink Specimen (Raster APNG/GIF + Table Layout)**: High payload, no native `prefers-reduced-motion` pause, broken mobile stacking.
- **Rejected — Ultra-Minimal Mono Monograph**: Buries verifiable product proof (`LEVI`, `BrimDeck`) inside collapsed drawers.
- **Selected — Genga Signal Atelier**: Open borderless editorial canvas combining mathematical generative art, real studio-matted product media, one unified animated architecture topology, and a static DFT signal visualization, cutting initial visible prose by **>65%**.

## Visual Architecture

1. **Hero (`832×228`, Borderless Animated SVG, ~35 KB)**: Open editorial typography paired with an exact 3D perspective-projected `(3,5)` parametric torus knot + conjugate `(2,3)` *genga* wire morphing seamlessly via SMIL `<animate attributeName="d">` + inline `<animateMotion>` orbital tracers.
2. **Product Showcase Gallery Plates (`832×416` LEVI, `832×306` BrimDeck, WebP)**: Genuine UI screenshots composited onto matching Light (`#F3F6FB`) and Dark (`#131B2A`) studio mats with specular bezels — zero fabricated UI. `BrimDeck` is visually tiered below flagship `LEVI` with explicit upstream ownership attribution (`@MoFeng2223/BrimDeck`).
3. **Unified Agent Engineering Ecosystem (`832×198`, Animated SVG, ~17 KB)**: Consolidates `agent-profile` → `Engineering-Infrastructure` (`Inspect → Verify → Deliver`) → `skill-loom` into one flowing diagram.
4. **Engineering Signal & Constellation (`832×188`, Static SVG, ~9 KB)**: Real 12-month monthly data stems as primary layer, subtle real Discrete Fourier Transform (`k ≤ 4`) low-pass envelope as secondary layer, and a polar repository/upstream constellation.
5. **Progressive Disclosure**: Native `<details><summary>` drawer holds `DeviceInsightPro` (honestly text-linked without fabricated screenshots), `UC-VLA`, `WSArena`, `EasyLatex`, `GeoEveryTP`, and stack index.

## Motion & Accessibility Contract

- **Max 2 animated SVGs** on the page (`hero` + `agent-ecosystem`); `signal` and product plates are 100% static.
- **Zero `<feGaussianBlur>`, zero `<foreignObject>`, zero `<mpath>`** (prevents Safari/GitHub Camo glitches).
- **True `prefers-reduced-motion` for SMIL**: Each animated SVG embeds both `<g class="motion-layer">` and `<g class="static-layer">` toggled internally via `@media (prefers-reduced-motion: reduce)` inside `<style>`, avoiding compound `<picture><source>` queries stripped by GitHub's sanitizer.
- **WCAG AA/AAA**: Verified via sRGB alpha-compositing over `#FFFFFF` and `#0D1117` in `tests/test_tokens_and_wcag.py`.
