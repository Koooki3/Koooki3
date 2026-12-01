"""Original SVG renderers for the Crystal Genga // Liquid Glass GitHub Profile."""

from __future__ import annotations

from typing import Any

from .config import (
    ABOUT_SUMMARY,
    AFFILIATION,
    CURATED_TECH_STACK,
    DISPLAY_NAME,
    EDUCATION,
    FEATURED_OWNED_PROJECTS,
    HANDLE,
    INTERESTS,
    LOCATION,
    TAGLINE,
    UPSTREAM_SPOTLIGHT,
    ProjectSpec,
)
from .svg_primitives import (
    esc,
    estimate_text_width,
    fit_text,
    format_count,
    glass_card_defs,
    glass_card_shell,
    pill,
    svg_open,
    vector_icon,
)
from .tokens import (
    FONT_MONO,
    FONT_SANS,
    FULL_WIDTH,
    HALF_WIDTH,
    LANG_COLORS,
    ThemeTokens,
)

# Card dimensions (strictly budgeted: 832px full, 410px paired so 410+12+410 = 832 <= 846px)
CARD_DIMENSIONS: dict[str, tuple[int, int]] = {
    "hero": (FULL_WIDTH, 204),
    "about-education": (HALF_WIDTH, 184),
    "interests": (HALF_WIDTH, 184),
    "project-levi": (FULL_WIDTH, 148),
    "project-engineering-infra": (HALF_WIDTH, 138),
    "project-skill-loom": (HALF_WIDTH, 138),
    "project-agent-profile": (HALF_WIDTH, 138),
    "project-device-insight": (HALF_WIDTH, 138),
    "oss-brimdeck": (FULL_WIDTH, 162),
    "stack": (HALF_WIDTH, 194),
    "signal": (HALF_WIDTH, 194),
}


def render_hero(theme: ThemeTokens, snapshot: dict[str, Any]) -> str:
    """Signature Hero Banner with bespoke Crystal Genga Prism vector emblem."""
    w, h = CARD_DIMENSIONS["hero"]
    prefix = f"hero-{theme.name}"
    # Tasteful, Safari-safe CSS motion (opacity + stroke-dashoffset only, zero child transforms)
    css = (
        "@keyframes crystalBreath { 0%, 100% { opacity: 0.42; } 50% { opacity: 0.88; } } "
        "@keyframes orbitTrace { 0% { stroke-dashoffset: 0; } 100% { stroke-dashoffset: -120; } } "
        "@keyframes prismPulse { 0%, 100% { opacity: 0.72; } 50% { opacity: 1.0; } } "
        ".crystal-breath { animation: crystalBreath 8s ease-in-out infinite; } "
        ".orbit-trace { animation: orbitTrace 16s linear infinite; } "
        ".prism-pulse { animation: prismPulse 6s ease-in-out infinite; }"
    )

    handle_pill, _ = pill(202, 43, HANDLE, theme, tone="blue", font_size=11, height=23, mono=True)
    owned_n = int(snapshot.get("profile", {}).get("owned_original_repos", 0))
    merged_n = int(snapshot.get("open_source", {}).get("total_merged_external_prs", 0))

    meta_pill_1, w1 = pill(32, 148, f"{LOCATION} · NTU M.Sc.", theme, tone="neutral", font_size=10.5, height=24)
    meta_pill_2, w2 = pill(32 + w1 + 8, 148, f"{owned_n} Original Repos", theme, tone="blue", font_size=10.5, height=24)
    meta_pill_3, _ = pill(
        32 + w1 + 8 + w2 + 8,
        148,
        f"{merged_n} Upstream PRs Merged",
        theme,
        tone="violet",
        font_size=10.5,
        height=24,
    )

    # Right-side bespoke Crystal Genga Prism artwork (x: 560..808, y: 24..182)
    cx, cy = 696, 104
    emblem = (
        f'<g clip-path="url(#{prefix}-clip)">'
        # Subtle genga coordinate axes
        f'<line x1="572" y1="{cy}" x2="804" y2="{cy}" stroke="{theme.genga_line}" stroke-opacity="0.28" stroke-width="0.8" stroke-dasharray="3 4"/>'
        f'<line x1="{cx}" y1="24" x2="{cx}" y2="184" stroke="{theme.genga_line}" stroke-opacity="0.28" stroke-width="0.8" stroke-dasharray="3 4"/>'
        # Outer crystal halo rings
        f'<circle cx="{cx}" cy="{cy}" r="70" fill="none" stroke="{theme.accent_blue}" stroke-opacity="0.22" stroke-width="1"/>'
        f'<circle cx="{cx}" cy="{cy}" r="58" fill="none" stroke="{theme.accent_violet}" stroke-opacity="0.34" '
        f'stroke-width="1.1" stroke-dasharray="14 10 4 10" class="orbit-trace"/>'
        f'<circle cx="{cx}" cy="{cy}" r="42" fill="none" stroke="{theme.specular_top}" stroke-opacity="0.32" stroke-width="0.9"/>'
        # Layered Liquid Glass prism planes (anime key-frame diamond facets)
        f'<polygon points="{cx},46 {cx + 50},{cy} {cx},162 {cx - 50},{cy}" '
        f'fill="{theme.accent_blue_soft}" fill-opacity="0.45" stroke="{theme.accent_blue}" stroke-opacity="0.58" stroke-width="1.15" class="prism-pulse"/>'
        f'<polygon points="{cx},46 {cx + 50},{cy} {cx},{cy}" '
        f'fill="{theme.specular_top}" fill-opacity="0.22"/>'
        f'<polygon points="{cx},162 {cx - 50},{cy} {cx},{cy}" '
        f'fill="{theme.accent_violet}" fill-opacity="0.16"/>'
        # Inner tilted crystal facet
        f'<polygon points="{cx + 12},66 {cx + 38},{cy + 6} {cx - 10},142 {cx - 34},{cy - 8}" '
        f'fill="{theme.well_fill}" fill-opacity="0.48" stroke="{theme.accent_violet}" stroke-opacity="0.55" stroke-width="1"/>'
        # Core crystalline aperture
        f'<circle cx="{cx}" cy="{cy}" r="9.5" fill="{theme.glass_top}" fill-opacity="0.92" '
        f'stroke="url(#{prefix}-accent-line)" stroke-width="1.8"/>'
        f'<circle cx="{cx}" cy="{cy}" r="3.4" fill="{theme.accent_blue}" class="crystal-breath"/>'
        # Genga timing ticks (subtle homage to avatar's animation cel drafting marks)
        f'<circle cx="{cx + 50}" cy="{cy}" r="2.6" fill="{theme.accent_blue}"/>'
        f'<circle cx="{cx - 50}" cy="{cy}" r="2.6" fill="{theme.accent_violet}"/>'
        f'<circle cx="{cx}" cy="46" r="2.6" fill="{theme.signal_dot}" class="crystal-breath"/>'
        f'<text x="580" y="176" font-family="{FONT_MONO}" font-size="9" fill="{theme.ink_muted}" opacity="0.72">'
        f'GENGA // GLASS</text>'
        "</g>"
    )

    body = (
        f'<g clip-path="url(#{prefix}-content-clip)">'
        # Top subtle architectural rule + identity line
        f'<circle cx="37" cy="27" r="3.2" fill="{theme.signal_dot}"/>'
        f'<text x="48" y="30.5" font-family="{FONT_MONO}" font-size="10.5" font-weight="500" '
        f'letter-spacing="0.4" fill="{theme.ink_muted}">{esc(AFFILIATION)} · {esc(LOCATION)}</text>'
        # Main display name + handle pill
        f'<text x="32" y="67" font-family="{FONT_SANS}" font-size="29" font-weight="700" '
        f'letter-spacing="-0.6" fill="{theme.ink_primary}">{esc(DISPLAY_NAME)}</text>'
        f"{handle_pill}"
        # Precision accent divider bar
        f'<rect x="32" y="81" width="52" height="2.4" rx="1.2" fill="url(#{prefix}-accent-line)"/>'
        # Concise positioning tagline
        f'<text x="32" y="106" font-family="{FONT_SANS}" font-size="13.5" font-weight="600" '
        f'fill="{theme.ink_secondary}">{esc(fit_text(TAGLINE, 520, 13.5, 600))}</text>'
        # Grounded summary line
        f'<text x="32" y="129" font-family="{FONT_SANS}" font-size="12" font-weight="400" '
        f'fill="{theme.ink_muted}">{esc(fit_text("Researching ML & robot data workflows; shipping agent and native tools.", 530, 12))}</text>'
        f"{meta_pill_1}{meta_pill_2}{meta_pill_3}"
        "</g>"
        f"{emblem}"
    )

    return (
        svg_open(
            w,
            h,
            f"{DISPLAY_NAME} ({HANDLE}) — {TAGLINE}",
            f"Personal engineering portfolio hero for {DISPLAY_NAME} at {AFFILIATION}, {LOCATION}.",
            extra_css=css,
        )
        + glass_card_defs(prefix, theme, w, h, orb1=(0.10, 0.14, 0.48), orb2=(0.86, 0.45, 0.44))
        + glass_card_shell(prefix, theme, w, h, genga_marks=True, frame_label="FRAME 01 // PROFILE")
        + body
        + "</svg>"
    )


def render_about_education(theme: ThemeTokens, _snapshot: dict[str, Any]) -> str:
    """Bento Card: About Me & Education timeline (NTU & WHU)."""
    w, h = CARD_DIMENSIONS["about-education"]
    prefix = f"edu-{theme.name}"

    rows = []
    # Vertical connecting rail between NTU and WHU nodes
    rows.append(
        f'<line x1="29" y1="62" x2="29" y2="106" stroke="{theme.card_border}" '
        f'stroke-opacity="{theme.card_border_opacity}" stroke-width="1.2"/>'
    )
    y_positions = (57, 102)
    for item, y in zip(EDUCATION, y_positions):
        dot_color = theme.accent_blue if item["active"] else theme.accent_violet
        ring = (
            f'<circle cx="29" cy="{y}" r="6.2" fill="{theme.accent_blue_soft}" fill-opacity="0.75"/>'
            if item["active"]
            else ""
        )
        rows.append(
            f"{ring}"
            f'<circle cx="29" cy="{y}" r="3.4" fill="{dot_color}"/>'
            f'<text x="44" y="{y + 3}" font-family="{FONT_SANS}" font-size="12.5" font-weight="600" '
            f'fill="{theme.ink_primary}">{esc(fit_text(item["institution"], 344, 12.5, 600))}</text>'
            f'<text x="44" y="{y + 20}" font-family="{FONT_SANS}" font-size="11" font-weight="400" '
            f'fill="{theme.ink_secondary}">{esc(fit_text(item["degree"], 344, 11))}</text>'
        )

    body = (
        f'<g clip-path="url(#{prefix}-content-clip)">'
        f'<text x="22" y="32" font-family="{FONT_SANS}" font-size="13.5" font-weight="700" '
        f'fill="{theme.ink_primary}">About &amp; Education</text>'
        f'<line x1="22" y1="41" x2="{w - 22}" y2="41" stroke="{theme.well_border}" stroke-opacity="0.55" stroke-width="0.9"/>'
        f"{''.join(rows)}"
        # Bottom concise ethos well
        f'<rect x="22" y="135" width="{w - 44}" height="36" rx="8" fill="{theme.well_fill}" '
        f'fill-opacity="{theme.well_opacity}" stroke="{theme.well_border}" stroke-opacity="{theme.well_border_opacity}" stroke-width="0.8"/>'
        f'<text x="31" y="150" font-family="{FONT_SANS}" font-size="10.5" fill="{theme.ink_secondary}">'
        f'{esc(fit_text(ABOUT_SUMMARY[0], 348, 10.5))}</text>'
        f'<text x="31" y="164" font-family="{FONT_SANS}" font-size="10.5" fill="{theme.ink_secondary}">'
        f'{esc(fit_text(ABOUT_SUMMARY[1], 348, 10.5))}</text>'
        "</g>"
    )

    return (
        svg_open(
            w,
            h,
            "About Zihao Wang and Education",
            "M.Sc. Candidate in Signal Processing and Machine Learning at NTU; B.Eng. in Electronic Information Engineering at WHU.",
        )
        + glass_card_defs(prefix, theme, w, h, orb1=(0.12, 0.16, 0.52), orb2=(0.90, 0.88, 0.45))
        + glass_card_shell(prefix, theme, w, h)
        + body
        + "</svg>"
    )


def render_interests(theme: ThemeTokens, _snapshot: dict[str, Any]) -> str:
    """Bento Card: Research & Engineering Interests (4 pillars with crisp vector icons)."""
    w, h = CARD_DIMENSIONS["interests"]
    prefix = f"int-{theme.name}"

    items_svg = []
    start_y = 51
    row_h = 31.5
    for idx, item in enumerate(INTERESTS):
        y = start_y + idx * row_h
        icon_color = theme.accent_blue if idx % 2 == 0 else theme.accent_violet
        icon_bg = theme.accent_blue_soft if idx % 2 == 0 else theme.accent_violet_soft
        icon_op = theme.accent_blue_soft_opacity if idx % 2 == 0 else theme.accent_violet_soft_opacity
        items_svg.append(
            f'<rect x="22" y="{y}" width="22" height="22" rx="6" fill="{icon_bg}" fill-opacity="{icon_op}"/>'
            f'{vector_icon(item["icon"], 26, y + 4, icon_color, size=14)}'
            f'<text x="53" y="{y + 10.5}" font-family="{FONT_SANS}" font-size="11.8" font-weight="600" '
            f'fill="{theme.ink_primary}">{esc(fit_text(item["title"], 332, 11.8, 600))}</text>'
            f'<text x="53" y="{y + 23}" font-family="{FONT_SANS}" font-size="10.2" font-weight="400" '
            f'fill="{theme.ink_muted}">{esc(fit_text(item["detail"], 332, 10.2))}</text>'
        )

    body = (
        f'<g clip-path="url(#{prefix}-content-clip)">'
        f'<text x="22" y="32" font-family="{FONT_SANS}" font-size="13.5" font-weight="700" '
        f'fill="{theme.ink_primary}">Research &amp; Engineering Focus</text>'
        f'<line x1="22" y1="41" x2="{w - 22}" y2="41" stroke="{theme.well_border}" stroke-opacity="0.55" stroke-width="0.9"/>'
        f"{''.join(items_svg)}"
        "</g>"
    )

    return (
        svg_open(
            w,
            h,
            "Research and Engineering Focus",
            "Robot learning and data systems, coding agent infrastructure, signal processing and ML, and native UI systems craft.",
        )
        + glass_card_defs(prefix, theme, w, h, orb1=(0.86, 0.16, 0.50), orb2=(0.14, 0.88, 0.45))
        + glass_card_shell(prefix, theme, w, h)
        + body
        + "</svg>"
    )


def render_project_levi(theme: ThemeTokens, snapshot: dict[str, Any]) -> str:
    """Flagship Full-Width Bento Card for Koooki3/LEVI with visual data pipeline diagram."""
    w, h = CARD_DIMENSIONS["project-levi"]
    spec = next(p for p in FEATURED_OWNED_PROJECTS if p.slug == "levi")
    prefix = f"proj-levi-{theme.name}"
    meta = snapshot.get("featured_repos", {}).get(spec.repo, {})
    stars = int(meta.get("stars", 0))
    lang = str(meta.get("language") or spec.default_lang)
    lic = str(meta.get("license") or spec.default_license)
    lang_color = LANG_COLORS.get(lang, theme.accent_blue)

    role_pill, _ = pill(102, 21, spec.role_tag, theme, tone="blue", font_size=10, height=21)

    # Stack tags along bottom-left
    tag_parts = []
    tx = 28.0
    for idx, tag in enumerate(spec.stack_tags):
        markup, tw = pill(tx, 108, tag, theme, tone="neutral" if idx > 1 else ("blue" if idx == 0 else "violet"), font_size=10, height=21, pad_x=8.5)
        tag_parts.append(markup)
        tx += tw + 6

    # Right-side mini visual workflow panel: Capture -> Convert -> Validate -> Annotate
    panel_x, panel_y, panel_w, panel_h = 528, 34, 276, 94
    steps_svg = []
    node_w, node_h = 114, 30
    coords = [
        (panel_x + 16, panel_y + 14),
        (panel_x + 146, panel_y + 14),
        (panel_x + 16, panel_y + 52),
        (panel_x + 146, panel_y + 52),
    ]
    # Connecting hairline arrows
    steps_svg.append(
        f'<g stroke="{theme.accent_blue}" stroke-opacity="0.65" stroke-width="1.15" fill="none">'
        f'<line x1="{coords[0][0] + node_w}" y1="{coords[0][1] + 15}" x2="{coords[1][0] - 2}" y2="{coords[1][1] + 15}"/>'
        f'<polyline points="{coords[1][0] - 6},{coords[1][1] + 11.5} {coords[1][0] - 1.5},{coords[1][1] + 15} {coords[1][0] - 6},{coords[1][1] + 18.5}"/>'
        f'<line x1="{coords[2][0] + node_w}" y1="{coords[2][1] + 15}" x2="{coords[3][0] - 2}" y2="{coords[3][1] + 15}"/>'
        f'<polyline points="{coords[3][0] - 6},{coords[3][1] + 11.5} {coords[3][0] - 1.5},{coords[3][1] + 15} {coords[3][0] - 6},{coords[3][1] + 18.5}"/>'
        "</g>"
    )
    for idx, (label, (nx, ny)) in enumerate(zip(spec.pipeline_steps, coords)):
        accent = theme.accent_blue if idx % 2 == 0 else theme.accent_violet
        steps_svg.append(
            f'<rect x="{nx}" y="{ny}" width="{node_w}" height="{node_h}" rx="7" '
            f'fill="{theme.glass_top}" fill-opacity="0.88" stroke="{theme.well_border}" stroke-opacity="0.85" stroke-width="0.9"/>'
            f'<circle cx="{nx + 13}" cy="{ny + 15}" r="3" fill="{accent}"/>'
            f'<text x="{nx + 23}" y="{ny + 19}" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" '
            f'fill="{theme.ink_primary}">{esc(label)}</text>'
        )

    body = (
        f'<g clip-path="url(#{prefix}-content-clip)">'
        # Title & flagship badge
        f'<text x="28" y="38" font-family="{FONT_SANS}" font-size="18.5" font-weight="700" '
        f'letter-spacing="-0.3" fill="{theme.ink_primary}">{esc(spec.title)}</text>'
        f"{role_pill}"
        f'<text x="28" y="57" font-family="{FONT_SANS}" font-size="11.8" font-weight="600" '
        f'fill="{theme.accent_blue}">{esc(spec.subtitle)} · {esc(spec.repo)}</text>'
        # Description lines
        f'<text x="28" y="77" font-family="{FONT_SANS}" font-size="11.5" fill="{theme.ink_secondary}">'
        f'{esc(fit_text(spec.summary_lines[0], 484, 11.5))}</text>'
        f'<text x="28" y="94" font-family="{FONT_SANS}" font-size="11.5" fill="{theme.ink_secondary}">'
        f'{esc(fit_text(spec.summary_lines[1], 484, 11.5))}</text>'
        f"{''.join(tag_parts)}"
        # Live repo metadata (right-aligned under workflow panel or top-right)
        f'<rect x="{panel_x}" y="{panel_y}" width="{panel_w}" height="{panel_h}" rx="11" '
        f'fill="{theme.well_fill}" fill-opacity="{theme.well_opacity}" stroke="{theme.well_border}" stroke-opacity="{theme.well_border_opacity}" stroke-width="0.9"/>'
        f"{''.join(steps_svg)}"
        # Compact metadata line top-right above panel
        f'<circle cx="632" cy="21" r="3.6" fill="{lang_color}"/>'
        f'<text x="641" y="24.5" font-family="{FONT_MONO}" font-size="10" fill="{theme.ink_muted}">'
        f'{esc(lang)} · {esc(lic)} · ★ {format_count(stars)}</text>'
        f'{vector_icon("arrow", w - 34, 14, theme.ink_muted, size=12)}'
        "</g>"
    )

    return (
        svg_open(
            w,
            h,
            f"Featured Project: {spec.repo} — {spec.subtitle}",
            f"{spec.summary_lines[0]} {spec.summary_lines[1]} Built with {', '.join(spec.stack_tags)}.",
        )
        + glass_card_defs(prefix, theme, w, h, orb1=(0.08, 0.20, 0.44), orb2=(0.90, 0.80, 0.46))
        + glass_card_shell(prefix, theme, w, h, genga_marks=True)
        + body
        + "</svg>"
    )


def render_project_card(spec: ProjectSpec, theme: ThemeTokens, snapshot: dict[str, Any]) -> str:
    """Paired Bento Card (410x138) for an owned personal repository."""
    w, h = CARD_DIMENSIONS[f"project-{spec.slug}"]
    prefix = f"proj-{spec.slug}-{theme.name}"
    meta = snapshot.get("featured_repos", {}).get(spec.repo, {})
    stars = int(meta.get("stars", 0))
    lang = str(meta.get("language") or spec.default_lang)
    lic = str(meta.get("license") or spec.default_license)
    lang_color = LANG_COLORS.get(lang, theme.accent_blue)

    role_tone = "violet" if spec.slug in ("skill-loom", "device-insight") else "blue"
    role_pill, _ = pill(w - 22, 18, spec.role_tag, theme, tone=role_tone, font_size=9.5, height=20, pad_x=8, align_right=True)

    # Bottom stack tags
    tag_parts = []
    tx = 22.0
    for tag in spec.stack_tags[:3]:
        markup, tw = pill(tx, 102, tag, theme, tone="neutral", font_size=9.5, height=20, pad_x=7.5)
        tag_parts.append(markup)
        tx += tw + 5.5

    body = (
        f'<g clip-path="url(#{prefix}-content-clip)">'
        # Title & role pill
        f'<text x="22" y="32" font-family="{FONT_SANS}" font-size="14.5" font-weight="700" '
        f'letter-spacing="-0.2" fill="{theme.ink_primary}">{esc(fit_text(spec.title, 250, 14.5, 700))}</text>'
        f"{role_pill}"
        f'<text x="22" y="48.5" font-family="{FONT_SANS}" font-size="11" font-weight="600" '
        f'fill="{theme.accent_blue if role_tone == "blue" else theme.accent_violet}">{esc(fit_text(spec.subtitle, 360, 11, 600))}</text>'
        # Two-line crisp description
        f'<text x="22" y="70" font-family="{FONT_SANS}" font-size="11.2" fill="{theme.ink_secondary}">'
        f'{esc(fit_text(spec.summary_lines[0], 366, 11.2))}</text>'
        f'<text x="22" y="86.5" font-family="{FONT_SANS}" font-size="11.2" fill="{theme.ink_secondary}">'
        f'{esc(fit_text(spec.summary_lines[1], 366, 11.2))}</text>'
        f"{''.join(tag_parts)}"
        # Right-aligned live metadata with dynamically placed language dot (zero overlap)
        f'<circle cx="{w - 22 - estimate_text_width(f"{lang} · ★ {format_count(stars)}", 9.8, mono=True) / 1.06 - 9:.1f}" cy="112" r="3.4" fill="{lang_color}"/>'
        f'<text x="{w - 22}" y="115.5" text-anchor="end" font-family="{FONT_MONO}" font-size="9.8" '
        f'fill="{theme.ink_muted}">{esc(lang)} · ★ {format_count(stars)}</text>'
        "</g>"
    )

    return (
        svg_open(
            w,
            h,
            f"Project: {spec.repo} — {spec.subtitle}",
            f"{spec.summary_lines[0]} {spec.summary_lines[1]} Primary language: {lang}, license: {lic}.",
        )
        + glass_card_defs(
            prefix,
            theme,
            w,
            h,
            orb1=(0.14 if role_tone == "blue" else 0.86, 0.16, 0.48),
            orb2=(0.86 if role_tone == "blue" else 0.14, 0.88, 0.44),
        )
        + glass_card_shell(prefix, theme, w, h)
        + body
        + "</svg>"
    )


def render_oss_brimdeck(theme: ThemeTokens, snapshot: dict[str, Any]) -> str:
    """Full-Width Upstream Open-Source Spotlight for MoFeng2223/BrimDeck."""
    w, h = CARD_DIMENSIONS["oss-brimdeck"]
    prefix = f"oss-brimdeck-{theme.name}"
    up = snapshot.get("upstream_spotlight", {})
    up_stars = int(up.get("stars", 0))
    merged_prs = int(up.get("merged_prs", 0))
    open_prs = int(up.get("open_prs", 0))
    lang = str(up.get("language") or "C#")
    lang_color = LANG_COLORS.get(lang, theme.accent_violet)

    role_pill, _ = pill(132, 20, UPSTREAM_SPOTLIGHT["role_badge"], theme, tone="violet", font_size=10, height=22)

    # Right KPI badges (Upstream stars vs Koooki3 merged PRs — explicitly distinct!)
    pr_pill, w_pr = pill(w - 26, 20, f"{merged_prs} Merged PRs", theme, tone="blue", font_size=10.2, height=22, mono=True, align_right=True)
    star_pill, _ = pill(w - 26 - w_pr - 8, 20, f"Upstream ★ {format_count(up_stars)}", theme, tone="neutral", font_size=10.2, height=22, mono=True, align_right=True)

    # 2x2 Glass Grid of Koooki3's verified contribution pillars
    grid_parts = []
    col_w = 382
    row_h = 34
    positions = [(28, 76), (422, 76), (28, 116), (422, 116)]
    for idx, ((title, detail), (gx, gy)) in enumerate(zip(UPSTREAM_SPOTLIGHT["contributions"], positions)):
        dot_c = theme.accent_blue if idx % 2 == 0 else theme.accent_violet
        grid_parts.append(
            f'<rect x="{gx}" y="{gy}" width="{col_w}" height="{row_h}" rx="8.5" '
            f'fill="{theme.well_fill}" fill-opacity="{theme.well_opacity}" '
            f'stroke="{theme.well_border}" stroke-opacity="{theme.well_border_opacity}" stroke-width="0.85"/>'
            f'<circle cx="{gx + 13}" cy="{gy + 17}" r="3.2" fill="{dot_c}"/>'
            f'<text x="{gx + 24}" y="{gy + 14.5}" font-family="{FONT_SANS}" font-size="11" font-weight="600" '
            f'fill="{theme.ink_primary}">{esc(title)}</text>'
            f'<text x="{gx + 24}" y="{gy + 27.5}" font-family="{FONT_SANS}" font-size="10" fill="{theme.ink_muted}">'
            f'{esc(fit_text(detail, col_w - 34, 10))}</text>'
        )

    open_note = f" · {open_prs} open" if open_prs > 0 else ""
    body = (
        f'<g clip-path="url(#{prefix}-content-clip)">'
        f'<text x="28" y="37" font-family="{FONT_SANS}" font-size="18" font-weight="700" '
        f'letter-spacing="-0.3" fill="{theme.ink_primary}">{esc(UPSTREAM_SPOTLIGHT["title"])}</text>'
        f"{role_pill}{star_pill}{pr_pill}"
        f'<circle cx="32" cy="57" r="3.4" fill="{lang_color}"/>'
        f'<text x="41" y="60.5" font-family="{FONT_SANS}" font-size="11.5" fill="{theme.ink_secondary}">'
        f'{esc(fit_text(UPSTREAM_SPOTLIGHT["summary"] + f" ({lang} / WPF{open_note})", 760, 11.5))}</text>'
        f"{''.join(grid_parts)}"
        "</g>"
    )

    return (
        svg_open(
            w,
            h,
            f"Open-Source Contributions: {UPSTREAM_SPOTLIGHT['repo']} ({merged_prs} merged PRs)",
            f"Major upstream contributor to {UPSTREAM_SPOTLIGHT['repo']} (owned by @{UPSTREAM_SPOTLIGHT['owner']}) with {merged_prs} merged pull requests.",
        )
        + glass_card_defs(prefix, theme, w, h, orb1=(0.86, 0.16, 0.44), orb2=(0.12, 0.84, 0.46))
        + glass_card_shell(prefix, theme, w, h, genga_marks=True)
        + body
        + "</svg>"
    )


def render_tech_stack(theme: ThemeTokens, _snapshot: dict[str, Any]) -> str:
    """Paired Bento Card (410x194): Curated 4-layer Technology Stack."""
    w, h = CARD_DIMENSIONS["stack"]
    prefix = f"stack-{theme.name}"

    rows_svg = []
    start_y = 50
    row_step = 34
    tones = ("blue", "violet", "blue", "neutral")
    for row_idx, ((category, items), tone) in enumerate(zip(CURATED_TECH_STACK, tones)):
        y = start_y + row_idx * row_step
        rows_svg.append(
            f'<text x="22" y="{y + 14.5}" font-family="{FONT_MONO}" font-size="10" font-weight="600" '
            f'fill="{theme.ink_muted}">{esc(category)}</text>'
        )
        px = 114.0
        for item in items:
            markup, pw = pill(px, y, item, theme, tone=tone, font_size=10, height=21, pad_x=7.5)
            if px + pw <= w - 18:
                rows_svg.append(markup)
                px += pw + 5.5

    body = (
        f'<g clip-path="url(#{prefix}-content-clip)">'
        f'<text x="22" y="32" font-family="{FONT_SANS}" font-size="13.5" font-weight="700" '
        f'fill="{theme.ink_primary}">Technology Stack</text>'
        f'<text x="{w - 22}" y="31.5" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" '
        f'fill="{theme.ink_muted}">Evidenced by shipped repos</text>'
        f'<line x1="22" y1="41" x2="{w - 22}" y2="41" stroke="{theme.well_border}" stroke-opacity="0.55" stroke-width="0.9"/>'
        f"{''.join(rows_svg)}"
        "</g>"
    )

    return (
        svg_open(
            w,
            h,
            "Technology Stack",
            "Languages: Python, TypeScript, C#, Kotlin, C++. ML & Robotics: PyTorch, LeRobot, VLA/VLM, YOLO. Agent Systems and Native/Web UI.",
        )
        + glass_card_defs(prefix, theme, w, h, orb1=(0.14, 0.18, 0.50), orb2=(0.88, 0.82, 0.48))
        + glass_card_shell(prefix, theme, w, h)
        + body
        + "</svg>"
    )


def render_signal_activity(theme: ThemeTokens, snapshot: dict[str, Any]) -> str:
    """Paired Bento Card (410x194): Live Engineering Signal & 12-Month Shipping Cadence."""
    w, h = CARD_DIMENSIONS["signal"]
    prefix = f"sig-{theme.name}"
    css = (
        "@keyframes liveDot { 0%, 100% { opacity: 0.45; } 50% { opacity: 1.0; } } "
        ".live-dot { animation: liveDot 3.6s ease-in-out infinite; }"
    )

    prof = snapshot.get("profile", {})
    oss = snapshot.get("open_source", {})
    cadence = snapshot.get("activity_cadence", {})
    months: list[str] = list(cadence.get("months") or [])
    counts: list[int] = [int(c) for c in (cadence.get("counts") or [])]

    kpis = [
        ("Original Repos", str(int(prof.get("owned_original_repos", 0))), theme.accent_blue),
        ("Upstream PRs", str(int(oss.get("total_merged_external_prs", 0))), theme.accent_violet),
        ("Open PRs", str(int(oss.get("total_open_external_prs", 0))), theme.accent_blue),
        ("Public Repos", str(int(prof.get("public_repos", 0))), theme.ink_primary),
    ]

    kpi_svg = []
    box_w = 86.5
    gap = 6.5
    for idx, (label, val, color) in enumerate(kpis):
        kx = 22 + idx * (box_w + gap)
        kpi_svg.append(
            f'<rect x="{kx:.1f}" y="49" width="{box_w:.1f}" height="46" rx="9" '
            f'fill="{theme.well_fill}" fill-opacity="{theme.well_opacity}" '
            f'stroke="{theme.well_border}" stroke-opacity="{theme.well_border_opacity}" stroke-width="0.85"/>'
            f'<text x="{kx + box_w / 2:.1f}" y="71" text-anchor="middle" font-family="{FONT_MONO}" '
            f'font-size="16" font-weight="700" fill="{color}">{esc(val)}</text>'
            f'<text x="{kx + box_w / 2:.1f}" y="86.5" text-anchor="middle" font-family="{FONT_SANS}" '
            f'font-size="9.2" font-weight="500" fill="{theme.ink_muted}">{esc(label)}</text>'
        )

    # 12-Month Shipping Cadence Chart (x: 22..388, y: 105..178)
    chart_x, chart_y, chart_w, chart_h = 22, 105, w - 44, 73
    bars_svg = [
        f'<rect x="{chart_x}" y="{chart_y}" width="{chart_w}" height="{chart_h}" rx="10" '
        f'fill="{theme.well_fill}" fill-opacity="{theme.well_opacity}" '
        f'stroke="{theme.well_border}" stroke-opacity="{theme.well_border_opacity}" stroke-width="0.85"/>',
        f'<text x="{chart_x + 12}" y="{chart_y + 16}" font-family="{FONT_MONO}" font-size="9.3" '
        f'font-weight="600" fill="{theme.ink_muted}">12-Month Shipping Cadence (Repos &amp; Merged PRs)</text>',
    ]

    if counts and len(counts) == 12:
        max_c = max(counts) or 1
        bar_area_x = chart_x + 14
        bar_area_w = chart_w - 28
        bar_base_y = chart_y + 58
        bar_max_h = 33.0
        step = bar_area_w / 12.0
        bar_w = step * 0.56
        points = []
        for idx, val in enumerate(counts):
            bh = max(4.5, ((val / max_c) ** 0.58) * bar_max_h) if val > 0 else 2.5
            bx = bar_area_x + idx * step + (step - bar_w) / 2
            by = bar_base_y - bh
            # Gradient blend from glacier blue to iris violet across timeline
            fill_c = theme.accent_blue if idx < 7 else theme.accent_violet
            fill_op = 0.85 if val > 0 else 0.22
            bars_svg.append(
                f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" rx="2.5" '
                f'fill="{fill_c}" fill-opacity="{fill_op}"/>'
            )
            points.append(f"{bx + bar_w / 2:.1f},{by:.1f}")
        # Subtle mid guide line
        bars_svg.append(
            f'<line x1="{bar_area_x}" y1="{bar_base_y - bar_max_h * 0.5:.1f}" '
            f'x2="{bar_area_x + bar_area_w}" y2="{bar_base_y - bar_max_h * 0.5:.1f}" '
            f'stroke="{theme.genga_line}" stroke-opacity="0.22" stroke-width="0.7" stroke-dasharray="2 3"/>'
        )
        # Subtle connecting polyline along peaks
        bars_svg.append(
            f'<polyline points="{" ".join(points)}" fill="none" stroke="url(#{prefix}-accent-line)" '
            f'stroke-width="1.2" stroke-opacity="0.72" stroke-linecap="round" stroke-linejoin="round"/>'
        )
        # First, mid, last month labels
        for idx in (0, 6, 11):
            lx = bar_area_x + idx * step + step / 2
            anchor = "start" if idx == 0 else ("end" if idx == 11 else "middle")
            bars_svg.append(
                f'<text x="{lx:.1f}" y="{chart_y + 69}" text-anchor="{anchor}" '
                f'font-family="{FONT_MONO}" font-size="8.6" fill="{theme.ink_muted}">{esc(months[idx])}</text>'
            )

    body = (
        f'<g clip-path="url(#{prefix}-content-clip)">'
        f'<text x="22" y="32" font-family="{FONT_SANS}" font-size="13.5" font-weight="700" '
        f'fill="{theme.ink_primary}">Engineering Signal</text>'
        f'<circle cx="{w - 99}" cy="28" r="3.2" fill="{theme.signal_dot}" class="live-dot"/>'
        f'<text x="{w - 22}" y="31.5" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" '
        f'fill="{theme.ink_muted}">REST Synced</text>'
        f'<line x1="22" y1="41" x2="{w - 22}" y2="41" stroke="{theme.well_border}" stroke-opacity="0.55" stroke-width="0.9"/>'
        f"{''.join(kpi_svg)}"
        f"{''.join(bars_svg)}"
        "</g>"
    )

    return (
        svg_open(
            w,
            h,
            "Engineering Signal and 12-Month Shipping Cadence",
            f"Live GitHub REST metrics: {prof.get('owned_original_repos', 0)} original repositories, {oss.get('total_merged_external_prs', 0)} merged upstream pull requests.",
            extra_css=css,
        )
        + glass_card_defs(prefix, theme, w, h, orb1=(0.84, 0.16, 0.48), orb2=(0.14, 0.84, 0.48))
        + glass_card_shell(prefix, theme, w, h)
        + body
        + "</svg>"
    )


def render_all_svgs(theme: ThemeTokens, snapshot: dict[str, Any]) -> dict[str, str]:
    """Render all 10 profile SVG components for a single theme."""
    result: dict[str, str] = {
        f"hero-{theme.name}.svg": render_hero(theme, snapshot),
        f"about-education-{theme.name}.svg": render_about_education(theme, snapshot),
        f"interests-{theme.name}.svg": render_interests(theme, snapshot),
        f"project-levi-{theme.name}.svg": render_project_levi(theme, snapshot),
        f"oss-brimdeck-{theme.name}.svg": render_oss_brimdeck(theme, snapshot),
        f"stack-{theme.name}.svg": render_tech_stack(theme, snapshot),
        f"signal-{theme.name}.svg": render_signal_activity(theme, snapshot),
    }
    for spec in FEATURED_OWNED_PROJECTS:
        if not spec.flagship:
            result[f"project-{spec.slug}-{theme.name}.svg"] = render_project_card(spec, theme, snapshot)
    return result
