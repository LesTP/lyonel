"""4-stage cached pipeline: segmentation → polygons → color → render.

Processes static images through geometric abstraction with per-parameter
cache invalidation. No UI code — this module is reusable independently.
"""

from __future__ import annotations

from dataclasses import dataclass, field, fields
from typing import Any


# --- Core data objects ---

@dataclass
class PolygonData:
    """A single polygon region extracted from segmentation."""
    vertices: list[tuple[float, float]]
    color_rgb: tuple[float, float, float]  # [0,1] range
    area: float
    region_id: int


@dataclass
class StageResult:
    """Output of one pipeline stage."""
    stage_index: int
    data: Any               # LabelMap, list[PolygonData], QImage
    visualization: Any      # QImage (Any to avoid import when not rendering)
    elapsed_ms: float


# --- Parameters ---

def _stage(n: int) -> dict:
    """Shorthand for stage metadata annotation."""
    return field(metadata={"stage": n})


def _stage_default(n: int, default):
    """Stage annotation with a default value."""
    return field(default=default, metadata={"stage": n})


def _stage_factory(n: int, factory):
    """Stage annotation with a default_factory."""
    return field(default_factory=factory, metadata={"stage": n})


@dataclass
class Parameters:
    """All pipeline parameters with stage annotations for cache invalidation.

    Each field carries metadata={"stage": N} identifying which pipeline stage
    it affects. Changing a field invalidates stage N and all downstream stages.
    """

    # --- Stage 0: Segmentation ---
    algorithm: str = _stage_default(0, "SLIC")
    slic_segments: int = _stage_default(0, 200)
    slic_compactness: int = _stage_default(0, 10)
    slic_sigma: float = _stage_default(0, 1.0)
    felzenszwalb_scale: int = _stage_default(0, 100)
    felzenszwalb_sigma: float = _stage_default(0, 0.8)
    felzenszwalb_min_size: int = _stage_default(0, 50)

    # --- Stage 1: Polygon Extraction ---
    epsilon: float = _stage_default(1, 2.0)
    min_area: int = _stage_default(1, 100)
    convexify: bool = _stage_default(1, False)

    # --- Stage 2: Color ---
    color_mode: str = _stage_default(2, "Full Palette")
    palette: str = _stage_default(2, "Feininger")
    strength: float = _stage_default(2, 0.80)
    bw_values: int = _stage_default(2, 3)
    two_color_a: tuple[float, float, float] = _stage_factory(
        2, lambda: (0.0, 0.0, 0.0)
    )
    two_color_b: tuple[float, float, float] = _stage_factory(
        2, lambda: (0.8, 0.306, 0.0)  # #CC4E00
    )
    three_color_a: tuple[float, float, float] = _stage_factory(
        2, lambda: (0.0, 0.0, 0.0)
    )
    three_color_b: tuple[float, float, float] = _stage_factory(
        2, lambda: (1.0, 1.0, 1.0)
    )
    three_color_c: tuple[float, float, float] = _stage_factory(
        2, lambda: (0.8, 0.306, 0.0)
    )

    # --- Stage 3: Chroma & Render ---
    chroma_enable: bool = _stage_default(3, True)
    chroma_threshold: float = _stage_default(3, 0.10)
    chroma_ratio: float = _stage_default(3, 2.0)
    chroma_ceiling: float = _stage_default(3, 0.15)
    edge_thickness: float = _stage_default(3, 1.0)
    edge_color: tuple[float, float, float] = _stage_factory(
        3, lambda: (0.0, 0.0, 0.0)
    )
    background_color: tuple[float, float, float] = _stage_factory(
        3, lambda: (1.0, 1.0, 1.0)
    )
