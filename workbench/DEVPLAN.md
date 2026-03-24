---
module: workbench
phase: 1
phase_title: Color Science & Palettes Foundation
step: 4 of 5
mode: Code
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

## Current Status

**Phase:** 1 — Color Science & Palettes Foundation
**Focus:** Step 4 complete — `compress_chroma()` implemented and tested. Next: Step 5 (nearest_palette_color + remap_colors)
**Blocked/Broken:** Nothing

---

## Phase 1: Color Science & Palettes Foundation

**Regime:** Build
**Scope:** Implement the two dependency-free modules (`color_science.py`, `palettes.py`) and `requirements.txt`. All functions from ARCHITECTURE.md API contracts for these files, fully unit-tested.

**Exit criteria:** All unit tests pass. Every public function in the ARCHITECTURE.md contracts for `color_science.py` and `palettes.py` is implemented and tested.

### Step 1: Project setup + `requirements.txt`

Create `requirements.txt` with all dependencies: numpy, scikit-image, opencv-python-headless, PySide6, pytest.

**Verify:** `pip install -r requirements.txt` succeeds.

### Step 2: `palettes.py` — palette definitions + API

Implement 5 palettes (Feininger, Picasso Blue, Midcentury, Van Gogh, Rothko) as RGB float tuples [0,1]. Implement `get_palette(name)` and `list_palettes()`.

**Tests (`test_palettes.py`):**
- `list_palettes()` returns exactly 5 names
- `get_palette("Feininger")` returns a list of RGB tuples, each component in [0,1]
- `get_palette("nonexistent")` raises `KeyError`
- Every palette has ≥3 colors
- All palette values are valid (3-tuples, floats, 0–1 range)

### Step 3: `color_science.py` — sRGB ↔ OKLAB ↔ OKLCH conversions

Implement `srgb_to_oklab()`, `oklab_to_srgb()`, `oklab_to_oklch()`, `oklch_to_oklab()`. Support both (N×3) and (H×W×3) input shapes.

**Tests (`test_color_science.py`):**
- Known sRGB→OKLAB reference values (white, black, pure red, pure green, pure blue) within tolerance 1e-4
- Roundtrip: sRGB → OKLAB → sRGB recovers original within 1e-5
- Roundtrip: OKLAB → OKLCH → OKLAB recovers original within 1e-6
- Full roundtrip: sRGB → OKLAB → OKLCH → OKLAB → sRGB within 1e-4
- Output clamping: `oklab_to_srgb()` clamps to [0,1]
- Shape preservation: (10×3) in → (10×3) out; (4×4×3) in → (4×4×3) out

### Step 4: `color_science.py` — `compress_chroma()`

Implement chroma compression in OKLCH space with threshold/ratio/ceiling parameters.

**Tests:**
- Colors below threshold pass through unchanged
- Colors above threshold are compressed (chroma reduced)
- No color exceeds ceiling after compression
- L and H channels are untouched
- Edge case: zero chroma stays zero
- Edge case: threshold=0 compresses everything

### Step 5: `color_science.py` — `nearest_palette_color()` + `remap_colors()`

Implement palette matching by OKLAB Euclidean distance. Implement color remapping with strength parameter (OKLCH interpolation, shortest hue path).

**Tests:**
- `nearest_palette_color()` returns correct index for exact palette color
- `nearest_palette_color()` returns nearest for intermediate color
- `remap_colors()` with strength=0.0 returns original colors
- `remap_colors()` with strength=1.0 returns pure palette colors
- `remap_colors()` with strength=0.5 returns intermediate values
- Hue interpolation takes the short path (350° → 10° goes through 0°, not through 180°)
- Integration: remapping using actual palette from `palettes.py`
