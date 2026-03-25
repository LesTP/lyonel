---
module: workbench
phase: complete
phase_title: null
step: null
mode: null
blocked: null
regime: null
review_done: null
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
- Qt `isVisible()` returns False for widgets not shown on screen. Use `isHidden()` for off-screen visibility assertions in tests.
- Slider `setValue()` below minimum silently clamps. If already at minimum, no `valueChanged` signal fires — tests must use in-range values.
- Bulk widget updates: use `blockSignals(True)` on the parent before setting child values, then `blockSignals(False)` + single `emit()` to avoid signal storms (~20+ redundant signals).
- When wiring UI to pipeline, sync panel params to pipeline before `process()` — otherwise the pipeline runs with stale defaults, not current widget values.

## Current Status

**Module complete.** All 3 phases delivered. 175 tests passing.

---

## Completed Phases

**Phase 1 — Color Science & Palettes Foundation:** Complete. `color_science.py` (7 functions), `palettes.py` (2 functions), 41 tests. See DEVLOG Phase 1.

**Phase 2 — Pipeline:** Complete. `pipeline.py` (Pipeline class, 4 stages, Parameters/PolygonData/StageResult dataclasses), `conftest.py`, 45 tests. See DEVLOG Phase 2.

**Phase 3 — UI:** Complete. `widgets.py` (6 widget classes), `main.py` (MainWindow + AppState + file I/O), `test_ui.py`, 89 tests. See DEVLOG Phase 3.
- End-to-end: load image → adjust parameters → verify output updates across tabs
- Edge cases: very small images, no polygons (high min_area), algorithm switching mid-session
- Visual spot-check with a real image
- Tests: full workflow exercised programmatically
