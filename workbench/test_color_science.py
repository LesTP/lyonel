"""Tests for color_science.py — sRGB ↔ OKLAB ↔ OKLCH conversions."""

import numpy as np
import pytest

from color_science import (
    srgb_to_oklab, oklab_to_srgb, oklab_to_oklch, oklch_to_oklab,
    compress_chroma,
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
