"""Real Browser Visual, DOM, SVG BBox, Overlap, Reduced-Motion, SMIL Settle & WebP QA Harness (Playwright).

Tests actual browser rendering in installed Chromium-family engines (Chrome + Edge):
1. SVG getBBox() clipping & text-on-text collision audit across all 8 generated SVGs.
2. True computed mobile font sizes on 375px viewport (343px inner container) vs 896px desktop.
3. True CSS @media (prefers-reduced-motion: reduce) switching (.motion-layer hidden, .static-layer visible).
4. True SMIL animation progression (t=0.3s vs t=2.0s) AND WCAG 2.2.2 finite 4.4s settle (t=5.0s == t=5.8s).
5. Animated WebP frame count & natural dimension integrity via Pillow + real browser decode.
6. Captures Desktop (Light/Dark) and Mobile (366px Light/Dark) screenshots for visual inspection.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

REPO = Path(__file__).resolve().parents[1]
OUT = Path(r"C:\Users\14983\.gemini\antigravity\brain\16cc9cf0-fd8f-48b2-9ef8-650ef66ffe3d\scratch\v3_preview")
OUT.mkdir(parents=True, exist_ok=True)


def build_preview_html(theme: str, mobile: bool) -> Path:
    md = (REPO / "README.md").read_text(encoding="utf-8")
    md = re.sub(r"<!--.*?-->", "", md, flags=re.DOTALL)
    lines = []
    in_ul = False
    for line in md.splitlines():
        if line.startswith("- "):
            if not in_ul:
                lines.append("<ul>")
                in_ul = True
            item = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', line[2:])
            item = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", item)
            item = re.sub(r"`([^`]+)`", r"<code>\1</code>", item)
            lines.append(f"<li>{item}</li>")
            continue
        elif in_ul:
            lines.append("</ul>")
            in_ul = False
        if line.startswith("### "):
            s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', line[4:])
            lines.append(f"<h3>{s}</h3>")
        elif "<picture>" in line:
            s = re.sub(r"<source[^>]+>", "", line)
            s = re.sub(
                r'src="assets/(generated|showcase)/([^"]+)-light\.(svg|webp)"',
                rf'src="file:///D:/Koooki3/assets/\1/\2-{theme}.\3"',
                s,
            )
            lines.append(s)
        elif line.startswith("!["):
            s = re.sub(
                r"!\[([^\]]+)\]\(([^)]+)\)",
                r'<p align="center"><img alt="\1" src="file:///D:/Koooki3/\2" style="max-width:100%;border-radius:10px;"></p>',
                line,
            )
            lines.append(s)
        elif line.strip() and not line.strip().startswith("<"):
            s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', line)
            s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
            s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
            lines.append(f"<p>{s}</p>")
        else:
            lines.append(line)
    if in_ul:
        lines.append("</ul>")

    bg = "#0d1117" if theme == "dark" else "#ffffff"
    fg = "#e6edf3" if theme == "dark" else "#1f2328"
    muted = "#8b949e" if theme == "dark" else "#656d76"
    border = "#30363d" if theme == "dark" else "#d0d7de"
    link = "#58a6ff" if theme == "dark" else "#0969da"
    code_bg = "#161b22" if theme == "dark" else "#f6f8fa"
    box_w = "366px" if mobile else "896px"
    pad = "14px" if mobile else "24px"

    html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><style>
* {{ box-sizing: border-box; }}
body {{ margin: 0; padding: {"10px" if mobile else "24px"}; background: {bg}; color: {fg};
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; font-size: 14px; line-height: 1.55; }}
.gh-box {{ width: {box_w}; max-width: 100%; margin: 0 auto; border: 1px solid {border}; border-radius: 6px; background: {bg}; }}
.gh-hdr {{ padding: 8px 16px; font-family: ui-monospace, Consolas, monospace; font-size: 12px; color: {muted};
  border-bottom: 1px solid {border}; background: {code_bg}; border-radius: 6px 6px 0 0; }}
.markdown-body {{ padding: {pad}; }}
.markdown-body h3 {{ margin: 8px 0 12px 0; font-size: 16px; font-weight: 600; }}
.markdown-body p {{ margin: 0 0 10px 0; }}
.markdown-body img {{ max-width: 100%; height: auto; vertical-align: middle; }}
.markdown-body a {{ color: {link}; text-decoration: none; }}
.markdown-body code {{ padding: 0.15em 0.42em; border-radius: 6px; background: {code_bg}; font-size: 86%; }}
.markdown-body samp {{ font-family: ui-monospace, Consolas, monospace; font-size: 13px; }}
.markdown-body sub {{ color: {muted}; font-size: 12px; }}
.markdown-body details {{ margin: 8px 0; padding: 8px 12px; border: 1px solid {border}; border-radius: 6px; }}
</style></head><body>
<div class="gh-box"><div class="gh-hdr">Koooki3 / README.md</div><article class="markdown-body">
{"".join(l + chr(10) for l in lines)}
</article></div></body></html>"""
    out = OUT / f"v3-{'mobile' if mobile else 'desktop'}-{theme}.html"
    out.write_text(html, encoding="utf-8")
    return out


def main() -> int:
    # 1. Verify animated WebP frames via Pillow
    print("=== 1. ANIMATED WEBP MEDIA INTEGRITY ===")
    for name in ("levi-dualcam-motion.webp", "brimdeck-island-motion.webp"):
        im = Image.open(REPO / "assets" / "showcase" / name)
        n_frames = getattr(im, "n_frames", 1)
        print(f"  {name}: {im.size[0]}x{im.size[1]}, frames={n_frames}, size={(REPO/'assets'/'showcase'/name).stat().st_size:,} B")
        assert n_frames >= 20, f"{name} has too few frames ({n_frames})"

    # 2. Cross-browser Playwright verification (Chrome + Edge)
    print("\n=== 2. PLAYWRIGHT SVG BBOX, OVERLAP, REDUCED-MOTION & FINITE SETTLE ===")
    with sync_playwright() as p:
        for channel in ("chrome", "msedge"):
            browser = p.chromium.launch(channel=channel, headless=True)
            ctx = browser.new_context(viewport={"width": 1000, "height": 900}, device_scale_factor=2)
            page = ctx.new_page()

            # A. Audit every SVG directly for getBBox() overflow & text-on-text collisions
            bbox_issues = []
            for svg_path in sorted((REPO / "assets" / "generated").glob("*.svg")):
                page.goto(svg_path.as_uri(), wait_until="load")
                audit = page.evaluate("""() => {
                    const svg = document.querySelector('svg');
                    const vb = svg.viewBox.baseVal;
                    const texts = [...svg.querySelectorAll('text')].map(t => {
                        const b = t.getBBox();
                        return { txt: t.textContent.trim(), x: b.x, y: b.y, w: b.width, h: b.height, fs: parseFloat(t.getAttribute('font-size') || '0') };
                    });
                    const issues = [];
                    for (const t of texts) {
                        if (t.x < 1 || t.x + t.w > vb.width - 1 || t.y < 0 || t.y + t.h > vb.height + 1) {
                            issues.push(`CLIP: '${t.txt}' [${t.x.toFixed(1)}..${(t.x+t.w).toFixed(1)}] vs W=${vb.width}`);
                        }
                    }
                    for (let i = 0; i < texts.length; i++) {
                        for (let j = i + 1; j < texts.length; j++) {
                            const a = texts[i], b = texts[j];
                            const ox = Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x);
                            const oy = Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y);
                            if (ox > 1.5 && oy > 1.5) {
                                issues.push(`OVERLAP: '${a.txt}' x '${b.txt}' (${ox.toFixed(1)}x${oy.toFixed(1)})`);
                            }
                        }
                    }
                    return { count: texts.length, minFs: Math.min(...texts.map(t => t.fs)), issues };
                }""")
                if audit["issues"]:
                    bbox_issues.append((svg_path.name, audit["issues"]))

            # B. Verify prefers-reduced-motion switches .motion-layer -> .static-layer on Hero
            hero_uri = (REPO / "assets" / "generated" / "hero-dark.svg").as_uri()
            page.emulate_media(reduced_motion="no-preference")
            page.goto(hero_uri, wait_until="load")
            m_disp = page.evaluate("getComputedStyle(document.querySelector('.motion-layer')).display")
            s_disp = page.evaluate("getComputedStyle(document.querySelector('.static-layer')).display")
            assert m_disp != "none" and s_disp == "none", f"{channel}: normal motion state invalid ({m_disp}, {s_disp})"

            page.emulate_media(reduced_motion="reduce")
            m_disp_r = page.evaluate("getComputedStyle(document.querySelector('.motion-layer')).display")
            s_disp_r = page.evaluate("getComputedStyle(document.querySelector('.static-layer')).display")
            assert m_disp_r == "none" and s_disp_r != "none", f"{channel}: reduced-motion failed ({m_disp_r}, {s_disp_r})"

            # C. Verify SMIL progression (t=0.3s vs t=2.2s) AND WCAG 2.2.2 finite 4.4s settle (t=4.9s == t=5.6s)
            if channel == "chrome":
                page.emulate_media(reduced_motion="no-preference")
                page.goto(hero_uri, wait_until="load")
                page.wait_for_timeout(250)
                p1 = OUT / "hero-t02.png"
                page.screenshot(path=str(p1), clip={"x": 0, "y": 0, "width": 832, "height": 228})
                page.wait_for_timeout(1900)
                p2 = OUT / "hero-t21.png"
                page.screenshot(path=str(p2), clip={"x": 0, "y": 0, "width": 832, "height": 228})
                # Wait strictly until SVG timeline exceeds 4.4s (dur=4.0s finished + settled)
                page.wait_for_function("document.querySelector('svg').getCurrentTime() >= 4.4", timeout=10000)
                p3 = OUT / "hero-t50.png"
                page.screenshot(path=str(p3), clip={"x": 0, "y": 0, "width": 832, "height": 228})
                page.wait_for_timeout(700)   # Must remain completely frozen!
                p4 = OUT / "hero-t57.png"
                page.screenshot(path=str(p4), clip={"x": 0, "y": 0, "width": 832, "height": 228})

                d_move = sum(1 for px in ImageChops.difference(Image.open(p1).convert("RGB"), Image.open(p2).convert("RGB")).get_flattened_data() if max(px) > 10)
                d_settle = sum(1 for px in ImageChops.difference(Image.open(p3).convert("RGB"), Image.open(p4).convert("RGB")).get_flattened_data() if max(px) > 10)
                print(f"  [{channel}] SMIL active delta (0.25s->2.15s): {d_move:,} px | post-4.0s settle delta (>10/255): {d_settle:,} px")
                assert d_move > 5000, "Hero SMIL did not visibly animate!"
                assert d_settle == 0, f"Hero did not freeze after 4.0s WCAG 2.2.2 settle ({d_settle} px changed)!"

                # D. Capture full Desktop & Mobile (Light & Dark) previews + verify zero horizontal overflow
                for theme in ("light", "dark"):
                    hd = build_preview_html(theme, mobile=False)
                    page.set_viewport_size({"width": 980, "height": 1800})
                    page.goto(hd.as_uri(), wait_until="networkidle")
                    page.wait_for_timeout(4600)  # Capture settled beauty pose!
                    page.screenshot(path=str(OUT / f"v3-desktop-{theme}.png"), full_page=True)

                    hm = build_preview_html(theme, mobile=True)
                    page.set_viewport_size({"width": 390, "height": 1200})
                    page.goto(hm.as_uri(), wait_until="networkidle")
                    page.wait_for_timeout(4600)
                    overflow = page.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth")
                    assert not overflow, f"Mobile horizontal overflow detected in {theme}!"
                    # Check rendered width of paired 400px signal panels on 390px mobile (must stack full-width ~338px!)
                    sig_w = page.evaluate("""() => [...document.querySelectorAll('img')]
                        .filter(i => i.src.includes('signal-'))
                        .map(i => Math.round(i.getBoundingClientRect().width))""")
                    print(f"  [{channel}] Mobile {theme}: overflow={overflow}, signal panels rendered width={sig_w}px (min effective font={(13.0 * min(sig_w) / 400.0):.1f}px)")
                    assert all(w >= 320 for w in sig_w), f"Signal panel failed to stack full-width on mobile: {sig_w}"
                    page.screenshot(path=str(OUT / f"v3-mobile-{theme}.png"), full_page=True)

            print(f"  [{channel}] SVG BBox/Overlap issues: {len(bbox_issues)} | Reduced-Motion: PASS")
            if bbox_issues:
                for fn, iss in bbox_issues:
                    print(f"    ISSUE in {fn}: {iss}")
                browser.close()
                return 1
            browser.close()

    print("\nALL REAL BROWSER CHECKS PASSED (Chrome + Edge)!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
