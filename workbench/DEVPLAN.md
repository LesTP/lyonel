---
module: workbench
phase: 2
phase_title: Pipeline
step: 0 of 7
mode: Discuss
blocked: null
regime: Build
review_done: false
---

# Geometric Abstraction Workbench — DEVPLAN

## Cold Start Summary

**What this is:** Interactive PySide6 workbench for tuning a geometric image abstraction pipeline (segmentation → polygons → color remap → render) with live parameter controls and tabbed stage viewer.

**Key constraints:**
- Python 3.10+, PySide6, scikit-image, opencv-python-headless, numpy
- Custom OKLAB/OKLCH (pure numpy, ~60 lines) — no colour-science library (D-1)
- QPainter rendering only, no OpenGL (D-2)
- Windows 11, PowerShell

**Gotchas:**
- `pip` is not on PATH. Use `python -m pip` instead. First session required `python -m ensurepip --default-pip` to bootstrap pip on fb-python312.
- `pytest` is not on PATH either. Run tests with `python -m pytest`.

## Current Status

**Phase:** 2 — Pipeline
**Focus:** `pipeline.py` — 4-stage cached pipeline with dataclasses, segmentation, polygon extraction, color remapping, QPainter render
**Blocked/Broken:** Nothing

---

## Phase 2: Pipeline

**Regime:** Build
**Scope:** Implement `pipeline.py` — the central processing orchestrator. Depends on Phase 1 (`color_science.py`, `palettes.py`). Introduces scikit-image segmentation, OpenCV polygon extraction, QPainter rendering, and per-parameter cache invalidation. No UI code.

**Exit criteria:** All unit tests pass. `Pipeline.process()` takes a test image through all 4 stages and produces a valid `QImage`. Stage caching correctly invalidates downstream stages on parameter changes.

### Step 1: `Parameters` + `PolygonData` + `StageResult` dataclasses

Define all parameter fields per ARCHITECTURE.md tables (Segmentation, Polygon Extraction, Color, Chroma & Render). Each field annotated with `stage: int` metadata for cache invalidation. Implement `PolygonData` and `StageResult` dataclasses per ARCHITECTURE.md Core Objects.

**Tests:**
- Default `Parameters()` has expected values matching ARCHITECTURE.md defaults
- Stage annotations exist on every field
- `PolygonData` and `StageResult` can be instantiated

### Step 2: `Pipeline` skeleton — `set_image()`, `set_parameters()`, cache invalidation

`Pipeline.__init__()` — 4-slot cache (one per stage), current parameters. `set_image()` — stores image, clears all caches. `set_parameters()` — compares field-by-field against current, returns index of first invalidated stage (using stage annotations), invalidates that stage + downstream. No stage processing yet.

**Tests:**
- `set_image()` clears caches
- `set_parameters()` returns -1 when nothing changed
- `set_parameters()` returns correct stage index when a stage-0 param changes
- `set_parameters()` returns correct stage index when a stage-2 param changes (stages 0–1 remain cached)
- Downstream invalidation: changing stage 1 param invalidates stages 1, 2, 3

### Step 3: Stage 0 — Segmentation (SLIC + Felzenszwalb)

Implement Stage 0 in `Pipeline.process()`: calls `skimage.segmentation.slic()` or `skimage.segmentation.felzenszwalb()` based on parameters. Output: `LabelMap` (H×W int32). Visualization: original image with segment boundaries overlaid.

**Tests:**
- SLIC produces a label map with correct shape
- Label map has ≤ requested number of segments (SLIC)
- Felzenszwalb produces valid label map
- Visualization is a QImage with correct dimensions

### Step 4: Stage 1 — Polygon extraction (OpenCV contours + Douglas-Peucker)

For each region in the label map: extract contour via `cv2.findContours()`, simplify with `cv2.approxPolyDP()` (epsilon parameter), compute area, compute average color from source image. Filter: drop polygons below `min_area`. Optional: convex hull via `cv2.convexHull()` if `convexify` is on. Output: `list[PolygonData]`. Visualization: polygon wireframes on white background.

**Tests:**
- Produces a list of `PolygonData`
- Each polygon has vertices, color_rgb, area, region_id
- Polygons below min_area are excluded
- Convexify produces convex hulls
- Polygon count decreases when epsilon increases

### Step 5: Stage 2 — Color remapping (4 modes)

Full Palette: `remap_colors()` from `color_science.py` with palette from `palettes.py`. Two-Color: quantize each polygon's luminance to one of 2 user-specified colors. Three-Color: quantize to 3 user-specified colors. B&W Values: quantize luminance to N discrete grey levels. Strength parameter blends between original and remapped. Output: updated `list[PolygonData]` with remapped `color_rgb`. Visualization: filled polygons with remapped colors, no edges.

**Tests:**
- Full Palette mode changes polygon colors
- Strength=0.0 preserves original colors
- B&W mode produces only grey values
- Two-Color mode produces only 2 distinct colors
- Polygon count and vertices unchanged (only colors change)

### Step 6: Stage 3 — Chroma compression + QPainter render

Apply `compress_chroma()` from `color_science.py` (if enabled). Render: QPainter fills polygons, draws edges, fills background. Output: final `QImage`. Visualization: the output itself (same image).

**Tests:**
- Output is a QImage with correct dimensions
- Chroma enable=False skips compression
- Edge thickness=0 produces no visible edges (pixel sampling test)
- Full `process()` end-to-end: image in → QImage out
- Cached stage reuse: changing stage 3 param doesn't re-run stages 0–2

### Step 7: Integration test + `get_visualization()`

`get_visualization(stage)` returns cached visualization QImage or None. End-to-end integration test: load a test image, process all stages, verify all 4 stage results and visualizations.

**Tests:**
- `get_visualization()` returns None before processing
- `get_visualization()` returns QImage after processing
- Full pipeline roundtrip with parameter changes and cache verification
- `process()` raises ValueError if no image set

---

## Completed Phases

**Phase 1 — Color Science & Palettes Foundation:** Complete. `color_science.py` (7 functions), `palettes.py` (2 functions), 41 tests. See DEVLOG Phase 1.
