# Geometric Abstraction Workbench — Spec

## Overview

A PySide6 desktop application for interactive parameter exploration of a geometric image abstraction pipeline. Processes static images through four cached stages (segmentation → polygon extraction → color remapping → render), exposing all parameters as controls with a tabbed stage viewer for diagnostic visibility. CPU rendering via QPainter. Single-module: 5 Python files, no internal boundaries.

## Core Objects

- **SourceImage** — `np.ndarray` (H×W×3, uint8, RGB). The loaded photograph. Replaced on new image load; clears all caches.

- **LabelMap** — `np.ndarray` (H×W, int32). Each pixel value is a region ID from segmentation.

- **PolygonData** — dataclass:
  ```python
  @dataclass
  class PolygonData:
      vertices: list[tuple[float, float]]  # simplified contour points
      color_rgb: tuple[float, float, float] # [0,1] range
      area: float                           # pixel count
      region_id: int
  ```

- **StageResult** — dataclass:
  ```python
  @dataclass
  class StageResult:
      stage_index: int
      data: Any               # stage-specific: LabelMap, list[PolygonData], QImage
      visualization: QImage   # rendered view for the stage tab
      elapsed_ms: float
  ```

- **Parameters** — dataclass holding all pipeline parameters with defaults. Each field annotated with `stage: int` metadata to identify which pipeline stage it affects (for cache invalidation).

## Interaction Model

### User Actions
- Load image (file dialog or drag-and-drop)
- Adjust parameters via sliders, dropdowns, checkboxes, color pickers
- Switch stage tabs to view intermediate results
- Save/load parameter configurations as JSON

### UI States
- **Empty** — no image loaded. Controls disabled. Prompt to open an image.
- **Processing** — image loaded, pipeline running. Controls enabled, output shows "Processing..." overlay.
- **Ready** — pipeline complete. All tabs populated. Parameter changes trigger re-processing.

### Layout Zones
- **Toolbar** (top) — Open Image, Save Output, Save Params, Load Params buttons.
- **Image Viewer** (center) — `QTabWidget` with 5 tabs: Original, Segmentation, Polygons, Color, Output. Each displays a `QImage`.
- **Parameter Panel** (right) — scrollable area with 4 collapsible groups matching pipeline stages.
- **Status Bar** (bottom) — per-stage timing, total time, polygon count, image dimensions.

### Parameter Controls

**Segmentation** (Stage 0)
| Parameter | Widget | Range | Default | Notes |
|-----------|--------|-------|---------|-------|
| Algorithm | QComboBox | SLIC, Felzenszwalb | SLIC | Shows/hides algorithm-specific params |
| SLIC segments | Slider | 20–1000 | 200 | |
| SLIC compactness | Slider | 1–100 | 10 | |
| SLIC sigma | Float slider | 0.0–5.0 | 1.0 | |
| Felzenszwalb scale | Slider | 1–1000 | 100 | Hidden when SLIC selected |
| Felzenszwalb sigma | Float slider | 0.0–5.0 | 0.8 | Hidden when SLIC selected |
| Felzenszwalb min_size | Slider | 10–2000 | 50 | Hidden when SLIC selected |

**Polygon Extraction** (Stage 1)
| Parameter | Widget | Range | Default | Notes |
|-----------|--------|-------|---------|-------|
| Epsilon | Float slider | 0.5–20.0 | 2.0 | Douglas-Peucker tolerance |
| Min area | Slider | 10–5000 | 100 | Polygons below this are dropped |
| Convexify | Checkbox | — | Off | Convex hull of each polygon |

**Color** (Stage 2)
| Parameter | Widget | Range | Default | Notes |
|-----------|--------|-------|---------|-------|
| Mode | QComboBox | Full Palette, Two-Color, Three-Color, B&W Values | Full Palette | Shows/hides mode-specific params |
| Palette | QComboBox | Feininger, Picasso Blue, Midcentury, Van Gogh, Rothko | Feininger | Hidden in Two/Three-Color and B&W |
| Strength | Slider | 0–100% | 80 | Blend between original and remapped |
| B&W values | Slider | 2–5 | 3 | Visible only in B&W mode |
| Two-color A | Color picker | — | #000000 | Visible only in Two-Color mode |
| Two-color B | Color picker | — | #CC4E00 | Visible only in Two-Color mode |
| Three-color A/B/C | Color pickers | — | — | Visible only in Three-Color mode |

**Chroma & Render** (Stage 3)
| Parameter | Widget | Range | Default | Notes |
|-----------|--------|-------|---------|-------|
| Chroma enable | Checkbox | — | On | |
| Threshold | Float slider | 0.00–0.30 | 0.10 | OKLCH chroma value |
| Ratio | Float slider | 1.0–10.0 | 2.0 | |
| Ceiling | Float slider | 0.01–0.30 | 0.15 | |
| Edge thickness | Float slider | 0.0–5.0 | 1.0 | |
| Edge color | Color picker | — | #000000 | |
| Background color | Color picker | — | #FFFFFF | |

## Public API / Interface

### Pipeline

```python
class Pipeline:
    def __init__(self) -> None: ...

    def set_image(self, image: np.ndarray) -> None:
        """Set source image (H×W×3 uint8 RGB). Clears all cached stages."""

    def set_parameters(self, params: Parameters) -> int:
        """Update parameters. Returns index of first invalidated stage (0–3),
        or -1 if no parameter actually changed."""

    def process(self, from_stage: int = 0) -> list[StageResult]:
        """Run pipeline from the given stage forward. Uses cached results
        for earlier stages. Returns list of StageResult for computed stages.
        Raises ValueError if no image is set."""

    def get_visualization(self, stage: int) -> QImage | None:
        """Return cached visualization for the given stage tab,
        or None if not yet computed."""
```

### Color Science

```python
def srgb_to_oklab(rgb: np.ndarray) -> np.ndarray:
    """(N×3) or (H×W×3) float64 [0,1] → OKLAB (L, a, b)"""

def oklab_to_oklch(lab: np.ndarray) -> np.ndarray:
    """OKLAB → OKLCH (L, C, H) where H is in radians"""

def oklch_to_oklab(lch: np.ndarray) -> np.ndarray:
    """OKLCH → OKLAB"""

def oklab_to_srgb(lab: np.ndarray) -> np.ndarray:
    """OKLAB → sRGB [0,1], clamped"""

def compress_chroma(
    lch: np.ndarray, threshold: float, ratio: float, ceiling: float
) -> np.ndarray:
    """Apply chroma compression in OKLCH space. Returns modified OKLCH."""

def nearest_palette_color(
    color_lab: np.ndarray, palette_lab: np.ndarray
) -> int:
    """Index of nearest palette color by OKLAB Euclidean distance."""

def remap_colors(
    colors_rgb: np.ndarray, palette_rgb: np.ndarray, strength: float
) -> np.ndarray:
    """Remap colors toward palette. strength 0.0=original, 1.0=full remap.
    Interpolation in OKLCH space (shortest hue path)."""
```

### Palettes

```python
def get_palette(name: str) -> list[tuple[float, float, float]]:
    """RGB tuples [0,1] for the named palette. Raises KeyError if not found."""

def list_palettes() -> list[str]:
    """Available palette names."""
```

## State

- **Pipeline cache** — in-memory. Each stage stores its output (LabelMap, list[PolygonData], etc.) until invalidated by a parameter change at that stage or upstream, or by a new image load.
- **Current parameters** — in-memory. Mutated by UI controls. Compared against previous values to determine invalidation.
- **Source image** — in-memory. Replaced on new image load (clears all caches).
- **No persistent state** beyond saved parameter JSON files.

## Key Decisions

D-1: Custom OKLAB/OKLCH over colour-science library
Date: 2026-03-24 | Status: Closed
Decision: Implement OKLAB/OKLCH as ~60 lines of numpy code.
Rationale: colour-science is 100MB+. The required math is two 3×3 matrix multiplications and a cube root. Custom code is transparent, lightweight, and matches the GLSL reference implementation from the shader resources.
Revisit if: Complex gamut mapping or color difference metrics beyond Euclidean ΔE are needed.

D-2: QPainter rendering over OpenGL
Date: 2026-03-24 | Status: Closed
Decision: Render all visualizations with QPainter (CPU).
Rationale: Sufficient for static image processing at <500 polygons. No GPU setup complexity. Polygon fill + edge drawing with QPainter is straightforward.
Revisit if: Performance is unacceptable at high polygon counts, or shader pass prototyping becomes a priority.

D-3: Stage caching with invalidation
Date: 2026-03-24 | Status: Closed
Decision: Cache each pipeline stage's output. Changing a parameter invalidates only that stage and all downstream stages.
Rationale: Segmentation is the most expensive stage (~100–200ms). Color and render parameter changes should feel near-instant by reusing cached segmentation and polygon data.
Revisit if: Memory usage becomes a concern with very large images.

D-4: Single-module / 5 files
Date: 2026-03-24 | Status: Closed
Decision: No internal module boundaries. Five Python files: main, pipeline, color_science, palettes, widgets.
Rationale: Pipeline stages share data structures and are tightly coupled. Separate ARCH files would add ceremony without benefit. The pipeline code is still separable from the UI by file boundary.
Revisit if: The workbench grows to support video input or GPU rendering, warranting a second module.

## Implementation Sequence

| Phase | Files | Status |
|-------|-------|--------|
| 1 — Color Science & Palettes | `color_science.py`, `palettes.py` | **Phase 1 complete** |
| 2 — Pipeline | `pipeline.py` | **Phase 2 complete** |
| 3 — UI | `widgets.py`, `main.py` | Planned |

## Extension Points

- **Video source** — add a capture loop feeding frames to `Pipeline.process()`. The API is already frame-based.
- **GPU rendering** — replace QPainter in the render stage with QOpenGLWidget. Stages 0–2 unchanged.
- **Configurable drawing primitive** — the segmentation pipeline produces region data (centroid, area, bounding box, principal axis); the polygon is a rendering choice. Alternative primitives (circles, ellipses, rectangles, Voronoi cells, hex grid) can be added to the render stage without touching segmentation or color stages. Shape morphing (circle ↔ polygon as continuous parameter) fits the drift engine. `PolygonData` may extend with centroid/bbox/principal_axis fields. See spec.md A1.
- **New palettes** — add entries to palettes.py. No pipeline or API changes. Soviet Poster and Woodcut are planned in the broader Perpetual Transformer project.
- **Palette runtime API** — `palettes.py` is designed to accept runtime registration. Future phases add `register_palette()`, color-science-aware transforms (gamut-bounded in OKLCH), and a palette editor panel. The Perpetual Transformer project introduces a cosine palette technique (Inigo Quilez) for continuous palette generation and smooth drift interpolation, and palette character metadata (OKLCH L/C positioning, semantic profiles) — both would layer onto this API. See PROJECT.md Flexible scope (post-MVP).
- **Batch mode** — call `Pipeline.process()` in a loop over image files, saving output. No UI changes for core logic.
- **Pipeline reuse** — pipeline.py, color_science.py, and palettes.py have no UI imports and can be used independently. These modules are the shared core for the Perpetual Transformer applications (streaming, web, audio-reactive, VJ, text-driven — see `../perpetual-transformer.md`).

## Risks / Provisional Choices

- **Debounce timing** (250ms) is a starting estimate. Tune based on actual processing speeds during implementation.
- **Processing resolution cap** (1024px on longest edge) balances speed vs. quality. Should be exposed as a user-adjustable setting if 1024px proves too coarse.
- **Small polygon handling** — "drop polygons below min area" is the initial strategy. "Merge with nearest neighbor" produces better results but is more complex. Start with drop; revisit if output has gaps or missing detail.
- **Stage visualization rendering** adds overhead. If switching tabs is slow, render visualizations lazily (only when a tab is selected).
