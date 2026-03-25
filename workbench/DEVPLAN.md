---
module: workbench
phase: 3
phase_title: UI
step: 0 of 0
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
- On small test images (64×64), use `slic_segments=10` and `min_area=10` — default 200 segments produces ~20 pixels/segment, all below the default `min_area=100`.
- QPainter/QImage tests require a QApplication instance. Use the `conftest.py` session-scoped `qapp` fixture.

## Current Status

**Phase:** 3 — UI (not yet planned)
**Focus:** Awaiting `/phase-plan` for Phase 3
**Blocked/Broken:** Nothing

---

## Completed Phases

**Phase 1 — Color Science & Palettes Foundation:** Complete. `color_science.py` (7 functions), `palettes.py` (2 functions), 41 tests. See DEVLOG Phase 1.

**Phase 2 — Pipeline:** Complete. `pipeline.py` (Pipeline class, 4 stages, Parameters/PolygonData/StageResult dataclasses), `conftest.py`, 45 tests. See DEVLOG Phase 2.
