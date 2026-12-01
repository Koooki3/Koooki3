"""V2 WCAG AA/AAA contrast tests via true sRGB alpha-compositing over GitHub Light/Dark canvases."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from profile_builder.tokens import DARK_THEME, LIGHT_THEME, ThemeTokens


def hex_to_rgb(hex_color: str) -> tuple[float, float, float]:
    h = hex_color.lstrip("#")
    return tuple(int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))


def alpha_composite(fg_hex: str, alpha: float, bg_rgb: tuple[float, float, float]) -> tuple[float, float, float]:
    fg = hex_to_rgb(fg_hex)
    return tuple(fg[i] * alpha + bg_rgb[i] * (1.0 - alpha) for i in range(3))


def relative_luminance(rgb: tuple[float, float, float]) -> float:
    def lin(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = (lin(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(c1: tuple[float, float, float], c2: tuple[float, float, float]) -> float:
    l1, l2 = relative_luminance(c1), relative_luminance(c2)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


class TestTokensWCAGV2(unittest.TestCase):
    def _assert_theme_wcag(self, theme: ThemeTokens) -> None:
        canvas = hex_to_rgb(theme.github_canvas)
        soft = alpha_composite(theme.surface_soft, theme.surface_soft_opacity, canvas)
        pill_ice = alpha_composite(theme.pill_ice_bg, theme.pill_ice_opacity, canvas)
        pill_violet = alpha_composite(theme.pill_violet_bg, theme.pill_violet_opacity, canvas)

        for s_name, bg in (("github_canvas", canvas), ("surface_soft", soft)):
            for ink_name, ink_hex, min_ratio in (
                ("ink_primary", theme.ink_primary, 7.0),
                ("ink_secondary", theme.ink_secondary, 4.5),
                ("ink_muted", theme.ink_muted, 4.5),
                ("accent_ice", theme.accent_ice, 4.5),
                ("accent_violet", theme.accent_violet, 4.5),
            ):
                ratio = contrast_ratio(hex_to_rgb(ink_hex), bg)
                self.assertGreaterEqual(
                    ratio,
                    min_ratio,
                    f"{theme.name}: {ink_name} ({ink_hex}) on {s_name} contrast={ratio:.2f} < {min_ratio}",
                )

        self.assertGreaterEqual(contrast_ratio(hex_to_rgb(theme.accent_ice), pill_ice), 4.5)
        self.assertGreaterEqual(contrast_ratio(hex_to_rgb(theme.accent_violet), pill_violet), 4.5)

    def test_light_theme_wcag_aa(self) -> None:
        self._assert_theme_wcag(LIGHT_THEME)

    def test_dark_theme_wcag_aa(self) -> None:
        self._assert_theme_wcag(DARK_THEME)


if __name__ == "__main__":
    unittest.main()
