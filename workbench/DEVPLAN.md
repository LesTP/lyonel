---
module: workbench
phase: 2
phase_title: Pipeline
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

## Current Status

**Phase:** 2 — Pipeline (not yet planned)
**Focus:** Awaiting `/phase-plan` for Phase 2
**Blocked/Broken:** Nothing

---

## Completed Phases

**Phase 1 — Color Science & Palettes Foundation:** Complete. `color_science.py` (7 functions), `palettes.py` (2 functions), 41 tests. See DEVLOG Phase 1.
