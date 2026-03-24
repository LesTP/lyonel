"""sRGB ↔ OKLAB ↔ OKLCH conversions, chroma compression, palette matching.

Pure numpy implementation (~60 lines of math). Reference:
Björn Ottosson, "A perceptual color space for image processing"
https://bottosson.github.io/posts/oklab/
"""

import numpy as np

# --- Linear sRGB transfer ---

def _srgb_to_linear(c: np.ndarray) -> np.ndarray:
    """sRGB [0,1] → linear RGB [0,1]."""
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def _linear_to_srgb(c: np.ndarray) -> np.ndarray:
    """Linear RGB [0,1] → sRGB [0,1]."""
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * np.power(np.maximum(c, 0.0), 1.0 / 2.4) - 0.055)


# --- Matrices ---

# Linear RGB → LMS
_M1 = np.array([
    [0.4122214708, 0.5363325363, 0.0514459929],
    [0.2119034982, 0.6806995451, 0.1073969566],
    [0.0883024619, 0.2817188376, 0.6299787005],
])

# Cube-root LMS → OKLAB
_M2 = np.array([
    [0.2104542553, 0.7936177850, -0.0040720468],
    [1.9779984951, -2.4285922050,  0.4505937099],
    [0.0259040371, 0.7827717662, -0.8086757660],
])

_M1_inv = np.linalg.inv(_M1)
_M2_inv = np.linalg.inv(_M2)


# --- sRGB ↔ OKLAB ---

def srgb_to_oklab(rgb: np.ndarray) -> np.ndarray:
    """(N×3) or (H×W×3) float64 [0,1] → OKLAB (L, a, b)."""
    rgb = np.asarray(rgb, dtype=np.float64)
    shape = rgb.shape
    flat = rgb.reshape(-1, 3)

    linear = _srgb_to_linear(flat)
    lms = linear @ _M1.T
    lms_cr = np.cbrt(lms)
    lab = lms_cr @ _M2.T

    return lab.reshape(shape)


def oklab_to_srgb(lab: np.ndarray) -> np.ndarray:
    """OKLAB → sRGB [0,1], clamped."""
    lab = np.asarray(lab, dtype=np.float64)
    shape = lab.shape
    flat = lab.reshape(-1, 3)

    lms_cr = flat @ _M2_inv.T
    lms = lms_cr ** 3
    linear = lms @ _M1_inv.T
    srgb = _linear_to_srgb(linear)

    return np.clip(srgb, 0.0, 1.0).reshape(shape)


# --- OKLAB ↔ OKLCH ---

def oklab_to_oklch(lab: np.ndarray) -> np.ndarray:
    """OKLAB → OKLCH (L, C, H) where H is in radians."""
    lab = np.asarray(lab, dtype=np.float64)
    shape = lab.shape
    flat = lab.reshape(-1, 3)

    L = flat[:, 0]
    a = flat[:, 1]
    b = flat[:, 2]
    C = np.sqrt(a ** 2 + b ** 2)
    H = np.arctan2(b, a)

    lch = np.stack([L, C, H], axis=-1)
    return lch.reshape(shape)


def oklch_to_oklab(lch: np.ndarray) -> np.ndarray:
    """OKLCH → OKLAB."""
    lch = np.asarray(lch, dtype=np.float64)
    shape = lch.shape
    flat = lch.reshape(-1, 3)

    L = flat[:, 0]
    C = flat[:, 1]
    H = flat[:, 2]
    a = C * np.cos(H)
    b = C * np.sin(H)

    lab = np.stack([L, a, b], axis=-1)
    return lab.reshape(shape)


# --- Chroma compression ---

def compress_chroma(
    lch: np.ndarray, threshold: float, ratio: float, ceiling: float
) -> np.ndarray:
    """Apply chroma compression in OKLCH space. Returns modified OKLCH.

    Colors with chroma below threshold pass through unchanged.
    Above threshold, excess chroma is divided by ratio.
    Final chroma is clamped to ceiling.
    """
    lch = np.asarray(lch, dtype=np.float64)
    shape = lch.shape
    flat = lch.reshape(-1, 3)

    L = flat[:, 0]
    C = flat[:, 1]
    H = flat[:, 2]

    excess = np.maximum(C - threshold, 0.0)
    C_out = np.where(C <= threshold, C, threshold + excess / ratio)
    C_out = np.minimum(C_out, ceiling)

    result = np.stack([L, C_out, H], axis=-1)
    return result.reshape(shape)
