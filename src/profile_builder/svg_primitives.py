"""V2 Lightweight SVG utilities (strictly XML-safe, zero script, zero feGaussianBlur)."""

from __future__ import annotations

from xml.sax.saxutils import escape as xml_escape


def esc(text: str) -> str:
    """XML-escape text for safe embedding inside SVG elements and attributes."""
    return xml_escape(str(text), {'"': "&quot;", "'": "&apos;"})


def svg_open_v2(
    width: int,
    height: int,
    title: str,
    desc: str,
    extra_css: str = "",
) -> str:
    """Open an accessible, deterministic, zero-script SVG root element."""
    style_block = f"<style>{extra_css}</style>" if extra_css else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{esc(title)}">'
        f"<title>{esc(title)}</title>"
        f"<desc>{esc(desc)}</desc>"
        f"{style_block}"
    )


def format_count(n: int) -> str:
    if n >= 1000:
        return f"{n / 1000:.1f}k"
    return str(n)
