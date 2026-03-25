# Geometric Abstraction Workbench — DEVLOG

## Phase 1: Color Science & Palettes Foundation

### Step 1: Project setup + `requirements.txt`
- **Mode:** Code
- **Outcome:** complete
- **Contract changes:** none

Created `requirements.txt` with pinned minimum versions: numpy≥1.24, scikit-image≥0.21, opencv-python-headless≥4.8, PySide6≥6.5, pytest≥7.4.

Environment setup required bootstrapping pip (`python -m ensurepip --default-pip`) since fb-python312 ships without it. All packages installed to user site-packages. Import smoke test confirms all five core dependencies load correctly:
- numpy 2.4.3, skimage 0.26.0, cv2 4.13.0, PySide6 6.11.0, pytest 9.0.2

### Step 2: `palettes.py` — palette definitions + API
- **Mode:** Code
- **Outcome:** complete
- **Contract changes:** PROJECT.md (Flexible scope), ARCHITECTURE.md (Extension Points)

Implemented 5 palettes (Feininger, Picasso Blue, Midcentury, Van Gogh, Rothko) with 8 colors each as RGB float tuples [0,1]. `get_palette()` returns a copy (not a reference to the internal list). `list_palettes()` returns palette names.

`test_palettes.py`: 8 tests — all pass. Covers: count, expected names, return types, KeyError on unknown, ≥3 colors per palette, all values in [0,1], copy semantics.

Scope discussion: palette manipulation (runtime API, color-science-aware transforms, editor panel) deferred to post-MVP. Reference: [meodai/skill.color-expert](https://github.com/meodai/skill.color-expert) for color science guidance when that phase begins. Current `palettes.py` static API is the correct foundation — runtime additions layer on top without breaking existing contracts.

### Step 3: `color_science.py` — sRGB ↔ OKLAB ↔ OKLCH conversions
- **Mode:** Code
- **Outcome:** complete
- **Contract changes:** none

Implemented four conversion functions: `srgb_to_oklab()`, `oklab_to_srgb()`, `oklab_to_oklch()`, `oklch_to_oklab()`. All support both (N×3) and (H×W×3) input shapes via reshape-flat-reshape pattern. sRGB transfer function uses standard IEC 61966-2-1 breakpoints. Matrices from Björn Ottosson's OKLAB spec. `oklab_to_srgb()` clamps output to [0,1].

Also added `.gitignore` (excludes `__pycache__/`, `*.pyc`, `.pytest_cache/`).

`test_color_science.py`: 16 tests — all pass. Covers: 5 reference value checks (white, black, red, green, blue), shape preservation for 1D batch and 2D image, output clamping, sRGB↔OKLAB roundtrip, OKLAB↔OKLCH roundtrip, full chain roundtrip (1D and 2D), chroma non-negativity, hue range, zero-chroma edge case.

### Step 4: `color_science.py` — `compress_chroma()`
- **Mode:** Code
- **Outcome:** complete
- **Contract changes:** none

Implemented `compress_chroma(lch, threshold, ratio, ceiling)`. Algorithm: chroma below threshold passes through unchanged; excess above threshold is divided by ratio; final chroma clamped to ceiling. L and H channels are preserved. Supports (N×3) and (H×W×3) shapes.

7 new tests added to `test_color_science.py` (23 total, all pass). Covers: below-threshold passthrough, above-threshold compression with exact value check, ceiling enforcement, L/H preservation, zero-chroma edge case, threshold=0 compresses all, 2D shape preservation.

### Step 5: `color_science.py` — `nearest_palette_color()` + `remap_colors()`
- **Mode:** Code
- **Outcome:** complete
- **Contract changes:** none

Implemented `nearest_palette_color(color_lab, palette_lab)` — returns index of nearest palette color by OKLAB Euclidean distance. Implemented `remap_colors(colors_rgb, palette_rgb, strength)` — finds nearest palette color per input, interpolates in OKLCH space with shortest hue path via helper `_shortest_hue_delta()`. strength=0.0 returns original, strength=1.0 returns full palette remap. Supports (N×3) and (H×W×3) shapes.

10 new tests added to `test_color_science.py` (33 total, all pass). Covers: exact palette match, nearest intermediate color, return type, strength 0/0.5/1.0, hue shortest path across 0°/360° boundary, output clamping, shape preservation, integration with `palettes.py`.

### Phase 1 Review
- **Mode:** Review
- **Outcome:** complete
- **Contract changes:** none

Phase review found 0 must-fix, 3 should-fix, 3 optional issues. Applied S1–S3: added duplication comment in `remap_colors` noting relationship to `nearest_palette_color`, updated stale `test_color_science.py` docstring, removed redundant local import in `test_hue_shortest_path`. All 41 tests pass after fixes.

### Phase 1 Summary

All ARCHITECTURE.md contracts for `color_science.py` (7 public functions) and `palettes.py` (2 public functions) are implemented and tested. 41 tests total (33 color_science + 8 palettes), all passing. No architecture drift. Phase delivered: `requirements.txt`, `palettes.py`, `color_science.py`, `test_palettes.py`, `test_color_science.py`, `.gitignore`.

## Phase 2: Pipeline

### Step 1: `Parameters` + `PolygonData` + `StageResult` dataclasses
- **Mode:** Code
- **Outcome:** complete
- **Contract changes:** none

Implemented three dataclasses in `pipeline.py`: `PolygonData` (vertices, color_rgb, area, region_id), `StageResult` (stage_index, data, visualization, elapsed_ms), and `Parameters` (24 fields across 4 stages). Every `Parameters` field carries `metadata={"stage": N}` for cache invalidation. Helper functions `_stage_default()` and `_stage_factory()` keep annotations concise. Defaults match ARCHITECTURE.md tables. `StageResult.visualization` typed as `Any` to avoid PySide6 import at module level when used headlessly.

`test_pipeline.py`: 7 tests — all pass. Covers: PolygonData/StageResult instantiation, Parameters defaults match spec, every field has stage annotation, stage assignments correct, instance independence, mutable default independence.

### Step 2: `Pipeline` skeleton — `set_image()`, `set_parameters()`, cache invalidation
- **Mode:** Code
- **Outcome:** complete
- **Contract changes:** none

Implemented `Pipeline` class with 4-slot cache, `set_image()` (stores image, clears all caches), `set_parameters()` (field-by-field comparison using stage annotations, returns first invalidated stage index or -1), `get_visualization()` (returns cached visualization or None), and `_invalidate_from()` (clears target stage + all downstream). Added `numpy` import to `pipeline.py`.

11 new tests added to `test_pipeline.py` (18 total, all pass). Covers: set_image stores image, set_image clears caches, set_parameters returns -1 when unchanged, returns correct stage for stage-0/2 changes, returns lowest stage when multiple change, downstream invalidation preserves upstream cache, no invalidation when nothing changed, get_visualization before/after caching, out-of-range returns None.

### Step 3: Stage 0 — Segmentation (SLIC + Felzenszwalb)
- **Mode:** Code
- **Outcome:** complete
- **Contract changes:** none

Implemented `process()` method on Pipeline with stage dispatch via `_run_stage()`. `process()` catches `NotImplementedError` to stop gracefully at unimplemented stages during incremental development. Stage 0 calls `skimage.segmentation.slic()` or `felzenszwalb()` based on `algorithm` parameter. Output: LabelMap (H×W int32). Visualization: `mark_boundaries()` overlay rendered to QImage via `_viz_segmentation()`. Added `conftest.py` with session-scoped `qapp` fixture for QImage tests.

5 new tests added to `test_pipeline.py` (23 total, all pass). Covers: SLIC produces correct-shape label map, SLIC segment count within tolerance, Felzenszwalb produces valid label map, visualization is QImage with correct dimensions, process() raises ValueError without image.

### Step 4: Stage 1 — Polygon extraction (OpenCV contours + Douglas-Peucker)
- **Mode:** Code
- **Outcome:** complete
- **Contract changes:** none

Implemented `_stage1_polygon_extraction()`: iterates over unique region IDs in the label map, extracts contours via `cv2.findContours()`, simplifies with `cv2.approxPolyDP(epsilon)`, computes area and average color from source image, filters by `min_area`, optionally applies `cv2.convexHull()`. Output: `list[PolygonData]`. Visualization: polygon wireframes on white background via QPainter. Also removed unused `_stage()` helper (review finding #2) and fixed tautological assertion in `test_mutable_defaults_independent` (review finding #1). Added configurable drawing primitive extension point to ARCHITECTURE.md (from spec.md A1 review).

6 new tests added to `test_pipeline.py` (29 total, all pass). Covers: produces polygon list, required fields present and valid, min_area filtering, convexify produces convex hulls, higher epsilon reduces vertex count, visualization is QImage. Tests use `slic_segments=10` and `min_area=10` for 64×64 test images to produce viable polygons.

### Step 5: Stage 2 — Color remapping (4 modes)
- **Mode:** Code
- **Outcome:** complete
- **Contract changes:** none

Implemented `_stage2_color_remapping()` with four modes: Full Palette (delegates to `color_science.remap_colors()`), Two-Color (OKLAB lightness threshold at median L), Three-Color (nearest OKLAB distance to 3 user colors), B&W Values (quantize L to N evenly-spaced grey levels). All modes apply strength blending in OKLCH space via `_blend_colors()` helper. Helper methods: `_remap_two_color()`, `_remap_three_color()`, `_remap_bw()`. Visualization: `_viz_filled_polygons()` renders filled polygons without edges.

7 new tests added to `test_pipeline.py` (35 total, all pass). Covers: Full Palette changes colors, strength=0 preserves colors, B&W produces grey values, Two-Color produces ≤2 distinct colors, polygon count/vertices/area unchanged, visualization is QImage, process raises without image (moved from Stage 0 tests).

### Step 6: Stage 3 — Chroma compression + QPainter render
- **Mode:** Code
- **Outcome:** complete
- **Contract changes:** none

Implemented `_stage3_render()`: optionally applies `compress_chroma()` from `color_science.py` to polygon colors in OKLCH space (controlled by `chroma_enable`), then renders final output via QPainter — fills background with `background_color`, draws each polygon filled with its `color_rgb`, draws edges with `edge_color` at `edge_thickness` (skipped when thickness=0). Stage 3 data and visualization are the same QImage object. All 4 pipeline stages now implemented.

5 new tests added to `test_pipeline.py` (40 total, all pass). Covers: output is QImage with correct dimensions, chroma disable skips compression, edge thickness=0 no edges, full end-to-end (image in → 4 StageResults → QImage out), cached stage reuse (changing stage 3 param only re-runs stage 3).

### Step 7: Integration test + `get_visualization()` + prerequisite guard
- **Mode:** Code
- **Outcome:** complete
- **Contract changes:** none

Added prerequisite auto-run to `process()`: when `process(from_stage=N)` is called with N>0 and stages 0..N-1 are not cached, they are automatically computed first (review finding #3). Uses direct `_run_stage()` calls rather than recursive `process()` to avoid running stages beyond the prerequisite range.

5 new integration tests added to `test_pipeline.py` (45 total, all pass). Covers: `get_visualization()` returns QImage for all 4 stages after full process, second `process()` call returns empty list (cache reuse, review finding #4), parameter change invalidates correctly and only re-runs affected stages, prerequisite auto-run when calling `process(from_stage=2)` without cached prerequisites, all 4 color modes produce valid QImage output.

### Phase 2 Review
- **Mode:** Review
- **Outcome:** complete
- **Contract changes:** none

Phase review (automated + manual) found 0 must-fix, 3 warnings, 3 informational, 2 should-fix, 3 optional. Applied all warnings: W1 (`test_chroma_disable` was no-op — rewritten as chroma-on vs chroma-off comparison), W2 (`_stage3_render` shared mutable QImage — fixed with `.copy()`), W3 (`_remap_bw` used OKLAB L as sRGB grey — fixed with `oklab_to_srgb` conversion). Applied should-fix: S1 (reordered stage methods to 0→1→2→3), S2 (extracted `_make_test_image` to module-level helper). Also fixed O2 (unused `mark_boundaries` import in `_stage0_segmentation`). 86 tests pass after all fixes.

### Phase 2 Summary

Implemented `pipeline.py` — 4-stage cached pipeline (segmentation → polygon extraction → color remapping → chroma compression + render). Pipeline class with `set_image()`, `set_parameters()` (per-field cache invalidation via stage annotations), `process()` (with prerequisite auto-run), `get_visualization()`. Parameters dataclass (24 fields across 4 stages). SLIC/Felzenszwalb segmentation, OpenCV contour extraction + Douglas-Peucker simplification, 4 color modes (Full Palette, Two-Color, Three-Color, B&W Values), chroma compression in OKLCH space, QPainter rendering. 45 pipeline tests + `conftest.py` (session-scoped qapp fixture). No architecture drift.

---

## Phase 3: UI

### Step 1: Main window skeleton + image viewer
- **Mode:** Build
- **Outcome:** complete
- **Contract changes:** none

Created `widgets.py` with `ImageViewer` — a QTabWidget subclass providing 5 tabs (Original, Segmentation, Polygons, Color, Output), each containing a QLabel. Public API: `set_image(tab_index, QImage)` and `get_image(tab_index) -> QImage | None`, with bounds-checked IndexError on invalid indices.

Created `main.py` with `MainWindow` — QMainWindow subclass. Layout: QToolBar (Open Image, Save Output, Save Params, Load Params), horizontal QSplitter (ImageViewer stretch=3, stub QWidget param panel stretch=1, min-width 280px), QStatusBar. Entry point via `if __name__ == "__main__"`.

Created `test_ui.py` with 13 tests: 7 ImageViewer tests (tab count, tab names, initial None state, set/get round-trip, per-tab independence, invalid index errors) and 6 MainWindow tests (window title, toolbar actions, splitter structure, viewer accessibility, status bar).

### Step 2: Parameter panel framework + Stages 0–1
- **Mode:** Build
- **Outcome:** complete
- **Contract changes:** none

Added `LabeledSlider` (integer slider with label + value display), `FloatSlider` (float-mapped slider with configurable step), and `CollapsibleGroup` (expandable/collapsible section with toggle checkbox) to `widgets.py`. Built `ParameterPanel` — scrollable QWidget with 4 `CollapsibleGroup` sections (Stages 2–3 are placeholders for Step 3).

Stage 0 (Segmentation): Algorithm QComboBox (SLIC/Felzenszwalb), SLIC params (segments 20–1000, compactness 1–100, sigma 0.0–5.0), Felzenszwalb params (scale 1–1000, sigma 0.0–5.0, min_size 10–2000). Algorithm switching shows/hides the correct parameter set via `_on_algorithm_changed`.

Stage 1 (Polygon Extraction): Epsilon float slider (0.5–20.0, step 0.5), Min area slider (10–5000), Convexify checkbox.

All widget changes emit `parameters_changed` signal. Updated `main.py` to use real `ParameterPanel` instead of stub `QWidget`. 20 new tests (33 total in `test_ui.py`).

**Gotcha:** Qt `isVisible()` returns `False` for widgets whose parent is not shown on screen. Use `isHidden()` instead for off-screen visibility assertions in tests.

### Step 3: Color & Chroma panels with mode switching
- **Mode:** Build
- **Outcome:** complete
- **Contract changes:** none

Added `ColorPickerButton` widget to `widgets.py` — QPushButton swatch that opens `QColorDialog`, with `color() -> tuple[float,float,float]` and `setColor()` API. Replaced placeholder Stage 2 and Stage 3 `CollapsibleGroup` sections with full implementations.

Stage 2 (Color): Mode QComboBox (Full Palette / Two-Color / Three-Color / B&W Values) with `_on_color_mode_changed` controlling conditional visibility — palette combo shown only in Full Palette mode, B&W values slider only in B&W, two-color pickers only in Two-Color, three-color pickers only in Three-Color. Color assignment combo (By content / By position / By size) and Strength slider (0–100%, mapped to 0.0–1.0 in Parameters) always visible.

Stage 3 (Chroma & Render): Chroma enable checkbox, threshold (0.00–0.30, step 0.01), ratio (1.0–10.0), ceiling (0.01–0.30) float sliders, edge thickness (0.0–5.0), edge color and background color pickers. All signals wired to `parameters_changed`.

Added `get_parameters()` → full `Parameters` dataclass and `set_parameters(Parameters)` for round-trip load. Strength stored as integer percentage in slider, converted to/from float on get/set. 15 new tests (48 total).

### Step 4: Toolbar + file I/O
- **Mode:** Build
- **Outcome:** complete
- **Contract changes:** none

Rewrote `main.py` with toolbar wiring, image loading, and params I/O. Added `load_and_resize(path)` utility — loads via QImage, converts to `Format_RGB888`, scales to 1024px longest edge if larger, returns `np.ndarray` (H×W×3 uint8 RGB). Added `params_to_json(params)` and `params_from_json(json_str)` using `dataclasses.asdict()` with list→tuple conversion for color fields on deserialization (matched by `f.type == "tuple[float, float, float]"` string comparison, which works because `pipeline.py` uses `from __future__ import annotations`).

Toolbar actions: Open Image (file dialog, PNG/JPG/BMP filter), Save Output (Output tab QImage → PNG), Save Params / Load Params (JSON file I/O). Error handling via `QMessageBox.warning` for invalid images, bad JSON, missing output.

Drag-and-drop: `ImageViewer.setAcceptDrops(True)` with `dragEnterEvent`/`dropEvent` delegated from viewer to `MainWindow._load_image()`. `_load_image()` stores `_source_image` numpy array, displays in Original tab, updates status bar with dimensions.

13 new tests (63 total): `TestLoadAndResize` (5 — small unchanged, large resized, exact max, invalid path, RGB uint8), `TestParamsJson` (5 — default roundtrip, custom roundtrip, valid JSON, invalid JSON, file roundtrip), `TestMainWindowDragDrop` (3 — accepts drops, load sets original tab, resolution cap).

### Step 5: Pipeline wiring + debounce
- **Mode:** Build
- **Outcome:** complete
- **Contract changes:** none

Added `Pipeline` instance and 250ms singleShot `QTimer` debounce to `MainWindow`. `param_panel.parameters_changed` → `_on_params_changed` → `_debounce_timer.start()` → `_on_debounce_timeout` → `pipeline.set_parameters()` (returns first invalidated stage) → `pipeline.process(from_stage)` → update viewer tabs (stage_index+1 offset to account for Original tab at index 0).

`_load_image` now syncs panel params to pipeline via `get_parameters()`/`set_parameters()` before calling `_run_pipeline(0)`, ensuring the pipeline uses current widget values rather than stale defaults. `_update_status()` formats status bar with dimensions, polygon count, per-stage timing, and total time.

No-op guard: `_on_params_changed` checks `_source_image is not None` before starting debounce — prevents timer from running when no image is loaded.

**Gotcha:** Slider `setValue()` with a value below the slider's minimum silently clamps to minimum. If the old value is already at minimum, no `valueChanged` signal fires. Tests must use in-range values to trigger signals.

8 new tests (154 total): `TestPipelineWiring` (8 — pipeline runs on load, status updates, debounce timer config, debounce activates on param change, no debounce without image, debounce timeout updates viewer, cached results after load, polygon count in status).

### Step 6: UI states + status bar
- **Mode:** Build
- **Outcome:** complete
- **Contract changes:** none

Added `AppState` enum (`EMPTY`, `PROCESSING`, `READY`) and state machine to `MainWindow`. `_apply_state(new_state)` method controls widget enable/disable and status bar messaging per state:

- **Empty:** param panel disabled, Save Output disabled, status bar shows "Open or drop an image to begin". Open Image and Load Params remain enabled.
- **Processing:** param panel enabled (allows queuing parameter changes during pipeline run), Save Output disabled, status bar shows "Processing…".
- **Ready:** all controls enabled, status bar shows dimensions + polygon count + per-stage timing + total time (unchanged from Step 5's `_update_status`).

State transitions wired into `_load_image` (Empty→Processing→Ready), `_on_debounce_timeout` (Ready→Processing→Ready), and constructor (→Empty). Since the pipeline runs synchronously, Processing→Ready happens within the same call frame — the state is testable but the overlay is imperceptibly brief. Threading would be needed for a visible processing indicator, deferred to post-MVP.

12 new tests in `TestAppStates` (80 UI tests total): initial state is Empty, Empty disables param panel, Empty disables Save Output, Empty shows prompt, image load sets Ready, Ready enables param panel, Ready enables Save Output, Ready status has dimensions, Ready status has timings, debounce timeout returns to Ready, Open stays enabled in Empty, Load Params stays enabled in Empty.

### Step 7: Integration test + polish
- **Mode:** Build
- **Outcome:** complete
- **Contract changes:** none

Added 9 end-to-end integration tests in `TestIntegration` covering the full UI → pipeline → viewer path and edge cases:

- **Full workflow:** load image → verify all 5 tabs populated → change Stage 2 param → debounce timeout → verify output updated, state is Ready.
- **Stage 0 invalidation:** changing `slic_segments` re-runs all 4 stages, all visualizations present.
- **Params JSON roundtrip mid-session:** save params → change color mode → reload saved params → verify restored correctly.
- **Very small image (8×8):** processes with `slic_segments=4, min_area=1, epsilon=1.0` — completes without errors, status shows "8×8".
- **No polygons (high min_area=5000):** all polygons filtered out, pipeline still completes, output tab rendered (background only).
- **Algorithm switch mid-session:** SLIC → Felzenszwalb, pipeline re-runs from stage 0, all visualizations updated.
- **All 4 color modes:** Full Palette, Two-Color, Three-Color, B&W Values — each produces valid output.
- **Reload image:** loading a second image (32×32) fully re-processes, status bar updates from "64×64" to "32×32".
- **Status bar format:** verifies dimensions, polygon count, all 4 stage timings (S0–S3), and total time all present.

9 new tests (89 UI tests total, 134 pipeline tests total, 175 project-wide).

### Phase 3 Review
- **Mode:** Review
- **Outcome:** complete
- **Contract changes:** none

Phase review found 0 must-fix, 5 should-fix, 4 optional. Applied S1–S5: removed unused `QGroupBox` import from `widgets.py`, removed redundant local `QImage` import in `load_and_resize()`, removed unused `numpy` and `TAB_NAMES` imports from `test_ui.py`, removed dead `_label_text` attributes from `LabeledSlider` and `FloatSlider`. 175 tests pass after fixes.

### Phase 3 Summary

Implemented `widgets.py` (ImageViewer, LabeledSlider, FloatSlider, CollapsibleGroup, ColorPickerButton, ParameterPanel) and `main.py` (MainWindow with AppState machine, Pipeline wiring, 250ms debounce, toolbar actions, drag-drop, JSON params I/O, load_and_resize). Full parameter panel with 4 collapsible stage groups, algorithm-dependent and color-mode-dependent visibility, `get_parameters()`/`set_parameters()` round-trip with `blockSignals` single-emit pattern. Empty/Processing/Ready state machine controlling widget enable/disable. Status bar with dimensions, polygon count, per-stage timing, and total time. 89 UI tests (widgets, main window, state machine, pipeline wiring, integration). No architecture drift.
