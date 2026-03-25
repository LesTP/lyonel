"""4-stage cached pipeline: segmentation → polygons → color → render.

Processes static images through geometric abstraction with per-parameter
cache invalidation. No UI code — this module is reusable independently.
"""

from __future__ import annotations

from dataclasses import dataclass, field, fields
from typing import Any

import numpy as np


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
    color_assignment: str = _stage_default(2, "By content")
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


# --- Pipeline ---

NUM_STAGES = 4


class Pipeline:
    """4-stage cached pipeline for geometric image abstraction.

    Stages: 0=segmentation, 1=polygon extraction, 2=color remapping, 3=render.
    Each stage caches its output. Changing a parameter invalidates only the
    affected stage and all downstream stages.
    """

    def __init__(self) -> None:
        self._image: np.ndarray | None = None
        self._params: Parameters = Parameters()
        self._cache: list[StageResult | None] = [None] * NUM_STAGES

    def set_image(self, image: np.ndarray) -> None:
        """Set source image (H×W×3 uint8 RGB). Clears all cached stages."""
        self._image = image
        self._invalidate_from(0)

    def set_parameters(self, params: Parameters) -> int:
        """Update parameters. Returns index of first invalidated stage (0–3),
        or -1 if no parameter actually changed."""
        first_invalidated = -1
        for f in fields(Parameters):
            old_val = getattr(self._params, f.name)
            new_val = getattr(params, f.name)
            if old_val != new_val:
                stage = f.metadata["stage"]
                if first_invalidated == -1 or stage < first_invalidated:
                    first_invalidated = stage
        self._params = params
        if first_invalidated >= 0:
            self._invalidate_from(first_invalidated)
        return first_invalidated

    def get_visualization(self, stage: int) -> Any:
        """Return cached visualization for the given stage tab,
        or None if not yet computed."""
        if 0 <= stage < NUM_STAGES and self._cache[stage] is not None:
            return self._cache[stage].visualization
        return None

    def _invalidate_from(self, stage: int) -> None:
        """Clear cache for the given stage and all downstream stages."""
        for i in range(stage, NUM_STAGES):
            self._cache[i] = None

    def process(self, from_stage: int = 0) -> list[StageResult]:
        """Run pipeline from the given stage forward. Uses cached results
        for earlier stages. Returns list of StageResult for computed stages.
        Raises ValueError if no image is set."""
        if self._image is None:
            raise ValueError("No image set — call set_image() first")

        # Auto-run missing prerequisite stages
        if from_stage > 0:
            for i in range(from_stage):
                if self._cache[i] is None:
                    result = self._run_stage(i)
                    self._cache[i] = result

        results = []
        for stage in range(from_stage, NUM_STAGES):
            if self._cache[stage] is not None:
                continue
            try:
                result = self._run_stage(stage)
            except NotImplementedError:
                break
            self._cache[stage] = result
            results.append(result)
        return results

    def _run_stage(self, stage: int) -> StageResult:
        """Dispatch to the appropriate stage implementation."""
        import time
        t0 = time.perf_counter()

        if stage == 0:
            data, viz = self._stage0_segmentation()
        elif stage == 1:
            data, viz = self._stage1_polygon_extraction()
        elif stage == 2:
            data, viz = self._stage2_color_remapping()
        elif stage == 3:
            data, viz = self._stage3_render()
        else:
            raise NotImplementedError(f"Stage {stage} not yet implemented")

        elapsed = (time.perf_counter() - t0) * 1000.0
        return StageResult(stage_index=stage, data=data, visualization=viz,
                           elapsed_ms=elapsed)

    # --- Stage 0: Segmentation ---

    def _stage0_segmentation(self) -> tuple[np.ndarray, Any]:
        """Run SLIC or Felzenszwalb segmentation. Returns (label_map, viz)."""
        from skimage.segmentation import slic, felzenszwalb

        p = self._params
        img = self._image
        img_float = img.astype(np.float64) / 255.0

        if p.algorithm == "Felzenszwalb":
            labels = felzenszwalb(
                img_float,
                scale=p.felzenszwalb_scale,
                sigma=p.felzenszwalb_sigma,
                min_size=p.felzenszwalb_min_size,
            )
        else:
            labels = slic(
                img_float,
                n_segments=p.slic_segments,
                compactness=p.slic_compactness,
                sigma=p.slic_sigma,
                start_label=0,
            )

        labels = labels.astype(np.int32)
        viz = self._viz_segmentation(img_float, labels)
        return labels, viz

    def _viz_segmentation(self, img_float: np.ndarray,
                          labels: np.ndarray) -> Any:
        """Render segment boundaries overlaid on the original image."""
        from skimage.segmentation import mark_boundaries
        from PySide6.QtGui import QImage

        marked = mark_boundaries(img_float, labels, color=(1, 0, 0))
        marked_uint8 = (np.clip(marked, 0.0, 1.0) * 255).astype(np.uint8)
        h, w, _ = marked_uint8.shape
        marked_rgb = np.ascontiguousarray(marked_uint8)
        return QImage(marked_rgb.data, w, h, 3 * w,
                      QImage.Format.Format_RGB888).copy()

    # --- Stage 1: Polygon Extraction ---

    def _stage1_polygon_extraction(self) -> tuple[list[PolygonData], Any]:
        """Extract polygons from label map via OpenCV contours + Douglas-Peucker."""
        import cv2

        p = self._params
        label_map = self._cache[0].data
        img_float = self._image.astype(np.float64) / 255.0

        polygons: list[PolygonData] = []
        region_ids = np.unique(label_map)

        for rid in region_ids:
            mask = (label_map == rid).astype(np.uint8) * 255
            contours, _ = cv2.findContours(
                mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
            )
            if not contours:
                continue

            contour = max(contours, key=cv2.contourArea)
            area = cv2.contourArea(contour)
            if area < p.min_area:
                continue

            simplified = cv2.approxPolyDP(contour, p.epsilon, closed=True)
            if len(simplified) < 3:
                continue

            if p.convexify:
                simplified = cv2.convexHull(simplified)

            vertices = [(float(pt[0][0]), float(pt[0][1]))
                        for pt in simplified]

            region_mask = label_map == rid
            region_pixels = img_float[region_mask]
            avg_color = tuple(float(c) for c in region_pixels.mean(axis=0))

            polygons.append(PolygonData(
                vertices=vertices,
                color_rgb=avg_color,
                area=float(area),
                region_id=int(rid),
            ))

        viz = self._viz_polygons(polygons)
        return polygons, viz

    def _viz_polygons(self, polygons: list[PolygonData]) -> Any:
        """Render polygon wireframes on white background."""
        from PySide6.QtGui import QImage, QPainter, QPen, QPolygonF
        from PySide6.QtCore import QPointF, Qt

        h, w = self._image.shape[:2]
        img = QImage(w, h, QImage.Format.Format_RGB888)
        img.fill(Qt.GlobalColor.white)

        painter = QPainter(img)
        pen = QPen(Qt.GlobalColor.black)
        pen.setWidthF(1.0)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)

        for poly in polygons:
            points = QPolygonF([QPointF(x, y) for x, y in poly.vertices])
            painter.drawPolygon(points)

        painter.end()
        return img

    # --- Stage 2: Color Remapping ---

    def _stage2_color_remapping(self) -> tuple[list[PolygonData], Any]:
        """Remap polygon colors according to the selected color mode."""
        from color_science import srgb_to_oklab, oklab_to_srgb, remap_colors
        from palettes import get_palette

        p = self._params
        polygons_in: list[PolygonData] = self._cache[1].data

        if not polygons_in:
            viz = self._viz_filled_polygons(polygons_in)
            return polygons_in, viz

        colors = np.array([poly.color_rgb for poly in polygons_in])

        if p.color_mode == "Full Palette":
            palette_rgb = np.array(get_palette(p.palette))
            remapped = remap_colors(colors, palette_rgb, p.strength)
        elif p.color_mode == "Two-Color":
            remapped = self._remap_two_color(colors, p)
        elif p.color_mode == "Three-Color":
            remapped = self._remap_three_color(colors, p)
        elif p.color_mode == "B&W Values":
            remapped = self._remap_bw(colors, p)
        else:
            remapped = colors

        polygons_out = [
            PolygonData(
                vertices=poly.vertices,
                color_rgb=tuple(float(c) for c in remapped[i]),
                area=poly.area,
                region_id=poly.region_id,
            )
            for i, poly in enumerate(polygons_in)
        ]

        viz = self._viz_filled_polygons(polygons_out)
        return polygons_out, viz

    def _blend_colors(self, original: np.ndarray, target: np.ndarray,
                      strength: float) -> np.ndarray:
        """Blend original→target in OKLCH space at given strength."""
        from color_science import (srgb_to_oklab, oklab_to_srgb,
                                   oklab_to_oklch, oklch_to_oklab,
                                   _shortest_hue_delta)
        if strength == 0.0:
            return original.copy()
        if strength == 1.0:
            return target.copy()

        orig_lch = oklab_to_oklch(srgb_to_oklab(original))
        tgt_lch = oklab_to_oklch(srgb_to_oklab(target))

        L = orig_lch[:, 0] + strength * (tgt_lch[:, 0] - orig_lch[:, 0])
        C = orig_lch[:, 1] + strength * (tgt_lch[:, 1] - orig_lch[:, 1])
        H = orig_lch[:, 2] + strength * _shortest_hue_delta(
            orig_lch[:, 2], tgt_lch[:, 2])

        blended_lch = np.stack([L, C, H], axis=-1)
        return oklab_to_srgb(oklch_to_oklab(blended_lch))

    def _remap_two_color(self, colors: np.ndarray,
                         p: Parameters) -> np.ndarray:
        """Assign each polygon to one of 2 colors based on OKLAB lightness."""
        from color_science import srgb_to_oklab
        L = srgb_to_oklab(colors)[:, 0]
        median_L = np.median(L)
        color_a = np.array(p.two_color_a)
        color_b = np.array(p.two_color_b)
        target = np.where(
            (L < median_L)[:, np.newaxis],
            color_a[np.newaxis, :],
            color_b[np.newaxis, :],
        )
        return self._blend_colors(colors, target, p.strength)

    def _remap_three_color(self, colors: np.ndarray,
                           p: Parameters) -> np.ndarray:
        """Assign each polygon to nearest of 3 colors by OKLAB distance."""
        from color_science import srgb_to_oklab
        palette = np.array([p.three_color_a, p.three_color_b, p.three_color_c])
        colors_lab = srgb_to_oklab(colors)
        palette_lab = srgb_to_oklab(palette)
        diff = colors_lab[:, np.newaxis, :] - palette_lab[np.newaxis, :, :]
        dist = np.sqrt(np.sum(diff ** 2, axis=2))
        nearest_idx = np.argmin(dist, axis=1)
        target = palette[nearest_idx]
        return self._blend_colors(colors, target, p.strength)

    def _remap_bw(self, colors: np.ndarray, p: Parameters) -> np.ndarray:
        """Quantize to N discrete grey levels based on OKLAB lightness."""
        from color_science import srgb_to_oklab, oklab_to_srgb
        L = srgb_to_oklab(colors)[:, 0]
        n = p.bw_values
        levels = np.linspace(0.0, 1.0, n)
        indices = np.argmin(np.abs(L[:, np.newaxis] - levels[np.newaxis, :]),
                            axis=1)
        quantized_L = levels[indices]
        zeros = np.zeros_like(quantized_L)
        target_lab = np.stack([quantized_L, zeros, zeros], axis=-1)
        target = oklab_to_srgb(target_lab)
        return self._blend_colors(colors, target, p.strength)

    def _viz_filled_polygons(self, polygons: list[PolygonData]) -> Any:
        """Render filled polygons without edges."""
        from PySide6.QtGui import QImage, QPainter, QColor, QPolygonF
        from PySide6.QtCore import QPointF, Qt

        h, w = self._image.shape[:2]
        img = QImage(w, h, QImage.Format.Format_RGB888)
        img.fill(Qt.GlobalColor.white)

        painter = QPainter(img)
        painter.setPen(Qt.PenStyle.NoPen)

        for poly in polygons:
            r, g, b = poly.color_rgb
            painter.setBrush(QColor.fromRgbF(r, g, b))
            points = QPolygonF([QPointF(x, y) for x, y in poly.vertices])
            painter.drawPolygon(points)

        painter.end()
        return img

    # --- Stage 3: Chroma Compression + Render ---

    def _stage3_render(self) -> tuple[Any, Any]:
        """Apply optional chroma compression, then render final output."""
        from color_science import (srgb_to_oklab, oklab_to_srgb,
                                   oklab_to_oklch, oklch_to_oklab,
                                   compress_chroma)
        from PySide6.QtGui import QImage, QPainter, QColor, QPen, QPolygonF
        from PySide6.QtCore import QPointF, Qt

        p = self._params
        polygons: list[PolygonData] = self._cache[2].data

        if p.chroma_enable and polygons:
            colors = np.array([poly.color_rgb for poly in polygons])
            lch = oklab_to_oklch(srgb_to_oklab(colors))
            lch_compressed = compress_chroma(
                lch, p.chroma_threshold, p.chroma_ratio, p.chroma_ceiling)
            compressed_rgb = oklab_to_srgb(oklch_to_oklab(lch_compressed))
            polygons = [
                PolygonData(
                    vertices=poly.vertices,
                    color_rgb=tuple(float(c) for c in compressed_rgb[i]),
                    area=poly.area,
                    region_id=poly.region_id,
                )
                for i, poly in enumerate(polygons)
            ]

        h, w = self._image.shape[:2]
        img = QImage(w, h, QImage.Format.Format_RGB888)
        bg = p.background_color
        img.fill(QColor.fromRgbF(bg[0], bg[1], bg[2]))

        painter = QPainter(img)

        has_edges = p.edge_thickness > 0.0
        if has_edges:
            er, eg, eb = p.edge_color
            pen = QPen(QColor.fromRgbF(er, eg, eb))
            pen.setWidthF(p.edge_thickness)
            painter.setPen(pen)
        else:
            painter.setPen(Qt.PenStyle.NoPen)

        for poly in polygons:
            r, g, b = poly.color_rgb
            painter.setBrush(QColor.fromRgbF(r, g, b))
            points = QPolygonF([QPointF(x, y) for x, y in poly.vertices])
            painter.drawPolygon(points)

        painter.end()
        return img, img.copy()
