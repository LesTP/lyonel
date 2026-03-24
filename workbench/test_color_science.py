"""Tests for color_science.py — sRGB ↔ OKLAB ↔ OKLCH conversions."""

import numpy as np
import pytest

from color_science import (
    srgb_to_oklab, oklab_to_srgb, oklab_to_oklch, oklch_to_oklab,
    compress_chroma, nearest_palette_color, remap_colors,
)


# Reference values from Björn Ottosson's OKLAB specification
REFERENCE_SRGB_TO_OKLAB = [
    # (sRGB,                expected OKLAB (L, a, b))
    ((1.0, 1.0, 1.0),      (1.0000,  0.0000,  0.0000)),   # white
    ((0.0, 0.0, 0.0),      (0.0000,  0.0000,  0.0000)),   # black
    ((1.0, 0.0, 0.0),      (0.6280,  0.2249,  0.1258)),   # red
    ((0.0, 1.0, 0.0),      (0.8664, -0.2339,  0.1795)),   # green
    ((0.0, 0.0, 1.0),      (0.4520, -0.0325, -0.3115)),   # blue
]


class TestSrgbToOklab:
    @pytest.mark.parametrize("srgb, expected", REFERENCE_SRGB_TO_OKLAB)
    def test_reference_values(self, srgb, expected):
        result = srgb_to_oklab(np.array([srgb]))
        np.testing.assert_allclose(result[0], expected, atol=1e-3)

    def test_shape_1d_batch(self):
        rgb = np.random.rand(10, 3)
        lab = srgb_to_oklab(rgb)
        assert lab.shape == (10, 3)

    def test_shape_2d_image(self):
        rgb = np.random.rand(4, 4, 3)
        lab = srgb_to_oklab(rgb)
        assert lab.shape == (4, 4, 3)


class TestOklabToSrgb:
    def test_clamps_to_zero_one(self):
        lab = np.array([[1.5, 0.5, 0.5]])
        srgb = oklab_to_srgb(lab)
        assert srgb.min() >= 0.0
        assert srgb.max() <= 1.0

    def test_shape_preservation(self):
        lab = np.random.rand(4, 4, 3) * 0.5
        srgb = oklab_to_srgb(lab)
        assert srgb.shape == (4, 4, 3)


class TestRoundtrips:
    def test_srgb_oklab_roundtrip(self):
        rgb = np.random.rand(50, 3)
        recovered = oklab_to_srgb(srgb_to_oklab(rgb))
        np.testing.assert_allclose(recovered, rgb, atol=1e-5)

    def test_oklab_oklch_roundtrip(self):
        lab = np.array([
            [0.5, 0.1, 0.2],
            [0.8, -0.15, 0.1],
            [0.3, 0.0, -0.2],
            [0.6, 0.0, 0.0],   # zero chroma
        ])
        recovered = oklch_to_oklab(oklab_to_oklch(lab))
        np.testing.assert_allclose(recovered, lab, atol=1e-10)

    def test_full_roundtrip(self):
        rgb = np.random.rand(50, 3)
        lab = srgb_to_oklab(rgb)
        lch = oklab_to_oklch(lab)
        lab2 = oklch_to_oklab(lch)
        rgb2 = oklab_to_srgb(lab2)
        np.testing.assert_allclose(rgb2, rgb, atol=1e-4)

    def test_roundtrip_2d_image(self):
        rgb = np.random.rand(8, 8, 3)
        lab = srgb_to_oklab(rgb)
        lch = oklab_to_oklch(lab)
        lab2 = oklch_to_oklab(lch)
        rgb2 = oklab_to_srgb(lab2)
        np.testing.assert_allclose(rgb2, rgb, atol=1e-4)


class TestOklabOklch:
    def test_oklch_chroma_positive(self):
        lab = np.array([[0.5, -0.1, 0.2], [0.5, 0.1, -0.2]])
        lch = oklab_to_oklch(lab)
        assert (lch[:, 1] >= 0).all(), "Chroma should be non-negative"

    def test_oklch_hue_range(self):
        lab = np.array([[0.5, 0.1, 0.2], [0.5, -0.1, -0.2], [0.5, 0.1, -0.2]])
        lch = oklab_to_oklch(lab)
        assert (lch[:, 2] >= -np.pi).all()
        assert (lch[:, 2] <= np.pi).all()

    def test_zero_chroma_roundtrip(self):
        lab = np.array([[0.5, 0.0, 0.0]])
        lch = oklab_to_oklch(lab)
        assert lch[0, 1] == pytest.approx(0.0, abs=1e-15)
        recovered = oklch_to_oklab(lch)
        np.testing.assert_allclose(recovered, lab, atol=1e-15)


class TestCompressChroma:
    def test_below_threshold_unchanged(self):
        lch = np.array([[0.5, 0.05, 1.0], [0.7, 0.08, 2.0]])
        result = compress_chroma(lch, threshold=0.10, ratio=2.0, ceiling=0.15)
        np.testing.assert_array_equal(result[:, 1], lch[:, 1])

    def test_above_threshold_compressed(self):
        lch = np.array([[0.5, 0.20, 1.0]])
        result = compress_chroma(lch, threshold=0.10, ratio=2.0, ceiling=0.30)
        # excess = 0.10, compressed excess = 0.05, result = 0.10 + 0.05 = 0.15
        assert result[0, 1] == pytest.approx(0.15)

    def test_ceiling_enforced(self):
        lch = np.array([
            [0.5, 0.25, 1.0],
            [0.6, 0.30, 2.0],
            [0.7, 0.05, 0.5],
        ])
        result = compress_chroma(lch, threshold=0.10, ratio=2.0, ceiling=0.15)
        assert (result[:, 1] <= 0.15).all()

    def test_l_and_h_untouched(self):
        lch = np.array([[0.5, 0.20, 1.5], [0.8, 0.05, -1.0]])
        result = compress_chroma(lch, threshold=0.10, ratio=2.0, ceiling=0.15)
        np.testing.assert_array_equal(result[:, 0], lch[:, 0])
        np.testing.assert_array_equal(result[:, 2], lch[:, 2])

    def test_zero_chroma_stays_zero(self):
        lch = np.array([[0.5, 0.0, 1.0]])
        result = compress_chroma(lch, threshold=0.10, ratio=2.0, ceiling=0.15)
        assert result[0, 1] == 0.0

    def test_threshold_zero_compresses_everything(self):
        lch = np.array([[0.5, 0.06, 1.0], [0.5, 0.12, 2.0]])
        result = compress_chroma(lch, threshold=0.0, ratio=3.0, ceiling=0.30)
        # All chroma > 0 gets compressed: C_out = 0 + C/3
        np.testing.assert_allclose(result[0, 1], 0.02)
        np.testing.assert_allclose(result[1, 1], 0.04)

    def test_shape_2d_preserved(self):
        lch = np.random.rand(4, 4, 3) * 0.2
        result = compress_chroma(lch, threshold=0.10, ratio=2.0, ceiling=0.15)
        assert result.shape == (4, 4, 3)


class TestNearestPaletteColor:
    def test_exact_match(self):
        palette_lab = srgb_to_oklab(np.array([
            [1.0, 0.0, 0.0],  # red
            [0.0, 1.0, 0.0],  # green
            [0.0, 0.0, 1.0],  # blue
        ]))
        red_lab = srgb_to_oklab(np.array([1.0, 0.0, 0.0]))
        assert nearest_palette_color(red_lab, palette_lab) == 0

    def test_nearest_intermediate(self):
        palette_lab = srgb_to_oklab(np.array([
            [1.0, 0.0, 0.0],  # red
            [0.0, 1.0, 0.0],  # green
            [0.0, 0.0, 1.0],  # blue
        ]))
        # Orange is closer to red than to green or blue
        orange_lab = srgb_to_oklab(np.array([1.0, 0.5, 0.0]))
        assert nearest_palette_color(orange_lab, palette_lab) == 0

    def test_returns_int(self):
        palette_lab = srgb_to_oklab(np.array([[0.5, 0.5, 0.5]]))
        color_lab = srgb_to_oklab(np.array([0.6, 0.6, 0.6]))
        result = nearest_palette_color(color_lab, palette_lab)
        assert isinstance(result, int)


class TestRemapColors:
    def test_strength_zero_returns_original(self):
        colors = np.array([[0.8, 0.2, 0.1], [0.1, 0.7, 0.3]])
        palette = np.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]])
        result = remap_colors(colors, palette, strength=0.0)
        np.testing.assert_array_equal(result, colors)

    def test_strength_one_returns_palette_colors(self):
        palette = np.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]])
        # Use exact palette colors as input — should map back to themselves
        colors = palette.copy()
        result = remap_colors(colors, palette, strength=1.0)
        np.testing.assert_allclose(result, colors, atol=1e-4)

    def test_strength_half_intermediate(self):
        colors = np.array([[0.8, 0.2, 0.1]])
        palette = np.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]])
        full = remap_colors(colors, palette, strength=1.0)
        half = remap_colors(colors, palette, strength=0.5)
        # Half-strength should be between original and full remap
        # Check L channel in OKLAB: should be intermediate
        orig_L = srgb_to_oklab(colors)[0, 0]
        full_L = srgb_to_oklab(full)[0, 0]
        half_L = srgb_to_oklab(half)[0, 0]
        if abs(full_L - orig_L) > 1e-6:
            assert min(orig_L, full_L) <= half_L + 1e-6 <= max(orig_L, full_L) + 1e-6

    def test_hue_shortest_path(self):
        # Create two colors near the hue wrap point (around ±π)
        # Color at hue ~350° and palette color at hue ~10°
        # Shortest path is 20°, not 340°
        from color_science import oklch_to_oklab, oklab_to_srgb
        lch_source = np.array([[0.6, 0.1, np.radians(350)]])
        lch_target = np.array([[0.6, 0.1, np.radians(10)]])
        source_rgb = oklab_to_srgb(oklch_to_oklab(lch_source))
        target_rgb = oklab_to_srgb(oklch_to_oklab(lch_target))

        result = remap_colors(source_rgb, target_rgb, strength=0.5)
        result_lab = srgb_to_oklab(result)
        result_lch = oklab_to_oklch(result_lab)
        result_hue_deg = np.degrees(result_lch[0, 2]) % 360
        # Midpoint should be near 0° (or 360°), not near 180°
        assert result_hue_deg < 30 or result_hue_deg > 330

    def test_output_clamped(self):
        colors = np.random.rand(20, 3)
        palette = np.random.rand(5, 3)
        result = remap_colors(colors, palette, strength=0.8)
        assert result.min() >= 0.0
        assert result.max() <= 1.0

    def test_shape_preserved(self):
        colors = np.random.rand(4, 4, 3)
        palette = np.random.rand(5, 3)
        result = remap_colors(colors, palette, strength=0.5)
        assert result.shape == (4, 4, 3)

    def test_integration_with_palettes(self):
        from palettes import get_palette
        palette_rgb = np.array(get_palette("Feininger"))
        colors = np.random.rand(10, 3)
        result = remap_colors(colors, palette_rgb, strength=0.7)
        assert result.shape == (10, 3)
        assert result.min() >= 0.0
        assert result.max() <= 1.0
