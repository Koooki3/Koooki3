# Design System V3 — Genga Signal Atelier (Depth, Motion & Data Integrity)

## V2 -> V3 Refinements

Retaining V2's Editorial Portfolio & Living Digital Atelier direction, V3 resolves V2's artistic, data-integrity, motion-gallery, and mobile-legibility gaps without reverting to uniform dashboard cards:

1. **Depth-Aware 3D Hero (`832×228`, `~74 KB`, WCAG 2.2.2 `4.0s` finite 60fps settle)**:
   - Upgrades V2's flat single-path torus knot to 44 painter's-algorithm depth-sorted tubular segments with `stroke-linecap="butt"` occlusion casings (seamless front-over-back crossing), perspective-scaled thickness (`2.1px -> 5.8px`), depth-graded shading, Fresnel specular spines, and subtle cyan/violet edge dispersion on foreground crests.
   - Smooth 60fps ease-out sculptural settle (`dur="4.0s" repeatCount="1" fill="freeze"`, compliant with WCAG 2.2.2 `<= 5s`) + internal `@media (prefers-reduced-motion: reduce)` switching `.motion-layer` -> `.static-layer`.
   - Minimum typography inside Hero raised to `17px` (`48px` display name).
2. **Real Motion Gallery (Lazy-Loaded & Privacy-Audited)**:
   - **LEVI**: Preserves real Light/Dark Episode 0 viewer plate (`42.6 KB`) and adds an opt-in `<details>` synchronized SO-101 dual-camera dataset clip (`270.8 KB`, 52 frames @ 10fps, relative Markdown path for GitHub automatic `loading="lazy"`).
   - **BrimDeck**: Replaces V2's repetitive 3× quota collage with a focused 2-panel Monitor + Quotas plate (`34.4 KB`) and adds an opt-in `<details>` real PR #46 Dynamic Island expand/collapse recording (`195.2 KB`, 35 frames @ 12fps, cropped clean of debug captions & personal media titles, transparently labeled).
   - **DeviceInsightPro**: Retains honest native Markdown link in `Index · More Works & Stack` (no fabricated screenshots).
3. **Organic Agent Engineering Ecosystem (`832×214`, Static, `14.9 KB`)**:
   - Eliminates V2's 3 rectangular boxes and off-screen animation in favor of an open schematic rail explicitly encoding **Host Boundary** (`agent-profile`, dotted bracket), **Shared Runtime Kit** (`Engineering-Infrastructure`, solid bus `Inspect -> Verify -> Deliver`), and **Standalone CLI** (`skill-loom`, dashed orbital feedback).
4. **Honest Linear Signal Processing & Mobile-Safe Dual Panels (`400×216` × 2)**:
   - Splits V2's wide composite chart into two `400×216` paired cards (`806px` side-by-side on desktop, full-width stacked on `375px` mobile with `>= 13px` SVG typography -> `>= 10.9px` effective mobile rendering).
   - **Public Commits**: Strictly linear scale (no `^0.65` distortion) with Lanczos-tapered symmetric Type-II DCT (`k ≤ 3`) trend envelope (zero periodic wraparound artifact).
   - **Curated Ecosystem**: Honestly titled relationship map driven strictly by `BrimDeck`-specific merged PRs (`sources.brimdeck_prs`), isolated from total external PRs and owned repos.
