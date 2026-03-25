---
module: workbench
phase: 3
phase_title: UI
step: 1 of 7
mode: Build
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
- On small test images (64×64), use `slic_segments=10` and `min_area=10` — default 200 segments produces ~20 pixels/segment, all below the default `min_area=100`.
- QPainter/QImage tests require a QApplication instance. Use the `conftest.py` session-scoped `qapp` fixture.

## Current Status

**Phase:** 3 — UI
**Step:** 1 of 7 — complete, ready to begin Step 2
**Focus:** Parameter panel framework + Stages 0–1
**Blocked/Broken:** Nothing

---

## Completed Phases

**Phase 1 — Color Science & Palettes Foundation:** Complete. `color_science.py` (7 functions), `palettes.py` (2 functions), 41 tests. See DEVLOG Phase 1.

**Phase 2 — Pipeline:** Complete. `pipeline.py` (Pipeline class, 4 stages, Parameters/PolygonData/StageResult dataclasses), `conftest.py`, 45 tests. See DEVLOG Phase 2.

---

## Phase 3 — UI

**Regime:** Build
**Files:** `widgets.py`, `main.py`
**Ref:** `wireframe.md` for layout diagrams

### Step 1 — Main window skeleton + image viewer
- `main.py`: QMainWindow with QToolBar (4 buttons), QSplitter (viewer | params), QStatusBar
- `widgets.py`: ImageViewer — QTabWidget with 5 tabs (Original, Segmentation, Polygons, Color, Output), `set_image(tab_index, QImage)`, `get_image(tab_index)`
- Stub ParameterPanel (empty QWidget placeholder on right side of splitter)
- Tests: window structure exists, 5 tabs created, programmatic image set/get works

### Step 2 — Parameter panel framework + Stages 0–1
- CollapsibleGroup widget (expandable/collapsible section with title)
- ParameterPanel with scrollable layout holding 4 CollapsibleGroups
- Stage 0 (Segmentation): Algorithm combo, SLIC params, Felzenszwalb params, algorithm-dependent show/hide
- Stage 1 (Polygon Extraction): Epsilon slider, Min area slider, Convexify checkbox
- `parameters_changed` signal emitted on any widget change
- Tests: widget creation, value get/set, algorithm switching hides/shows correct fields, signal emission

### Step 3 — Parameter panel Stages 2–3
- Stage 2 (Color): Mode combo, Palette combo, Color assignment combo, Strength slider, B&W values slider, Two-color/Three-color pickers — mode-dependent show/hide
- Stage 3 (Chroma & Render): Chroma enable checkbox, threshold/ratio/ceiling sliders, edge thickness slider, edge color picker, background color picker
- Complete `get_parameters()` → full `Parameters` dataclass, `set_parameters(Parameters)` for load
- Tests: mode switching visibility, color picker values, full Parameters round-trip

### Step 4 — Toolbar + file I/O
- Open Image: file dialog (PNG/JPG/BMP), drag-and-drop on viewer area
- Resolution cap: scale to 1024px on longest edge if larger
- Save Output: save Output tab QImage as PNG via file dialog
- Save/Load Params: JSON serialization of Parameters dataclass
- Tests: image load + resize logic, params JSON round-trip, drag-drop acceptance

### Step 5 — Pipeline wiring + debounce
- Parameter change → 250ms QTimer debounce → `pipeline.set_parameters()` + `pipeline.process(from_stage)` → update viewer tabs with stage visualizations
- Image load → `pipeline.set_image()` + `pipeline.process(0)` → populate all tabs including Original
- Tab switching shows cached `pipeline.get_visualization(stage)`
- Tests: debounce timer fires once for rapid changes, pipeline integration produces StageResults, tabs update

### Step 6 — UI states + status bar
- Three states: Empty (controls disabled, viewer prompt), Processing (overlay, controls enabled for queuing), Ready (all tabs populated)
- State transitions: Empty→Processing on image load, Processing→Ready on pipeline complete, Ready→Processing on parameter change
- Status bar: image dimensions, polygon count, per-stage timing (S0/S1/S2/S3), total time
- Tests: state transitions, controls enable/disable, status bar content updates

### Step 7 — Integration test + polish
- End-to-end: load image → adjust parameters → verify output updates across tabs
- Edge cases: very small images, no polygons (high min_area), algorithm switching mid-session
- Visual spot-check with a real image
- Tests: full workflow exercised programmatically
