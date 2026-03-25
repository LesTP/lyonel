# Geometric Abstraction Workbench

## Spark
> Parameter tuning is the most time-consuming and human-dependent part of building a geometric image abstraction pipeline. I need to experiment with segmentation, polygon extraction, color remapping, and chroma compression parameters interactively — seeing results immediately — before building production pipelines.

## What This Is

A PySide6 desktop application that processes static images through a geometric abstraction pipeline — superpixel segmentation, polygon extraction, OKLAB/OKLCH color remapping, and chroma compression — with every parameter exposed as an interactive control. A tabbed stage viewer shows intermediate results at each pipeline step, enabling the user to isolate which stage needs tuning. Parameter configurations can be saved and loaded as JSON files.

## Audience

The developer/artist experimenting with geometric abstraction aesthetics. The problem: finding parameter combinations that produce good-looking results requires trying hundreds of variations across multiple pipeline stages — segmentation density, polygon simplification aggressiveness, palette mapping strength, chroma compression curves. Without a dedicated tool, this means editing config values, re-running a script, and comparing output images manually.

## Scope

### Core
- Load a static image and process it through the full pipeline (segmentation → polygon extraction → color remapping → chroma compression → render)
- Expose all pipeline parameters as interactive controls (sliders, dropdowns, checkboxes, color pickers)
- Tabbed stage viewer: Original → Segmentation boundaries → Polygon wireframes → Color mapped → Final output
- Real-time parameter adjustment with immediate visual feedback (~300ms update after slider change)
- Five curated palettes: Feininger, Picasso Blue Period, Midcentury Modern, Van Gogh Starry Night, Rothko
- Four color modes: Full Palette, Two-Color, Three-Color, B&W Values
- Chroma compressor with threshold/ratio/ceiling controls in OKLCH space

### Flexible
- [in] Parameter save/load as JSON
- [in] Processing time display per stage in status bar
- [in] Drag-and-drop image loading
- [deferred] Zoom/pan on image viewer
- [deferred] Hover info (polygon details, OKLCH values under cursor)
- [deferred] A/B toggle (compare current output to original)
- [deferred] Keyboard shortcuts for stage tabs
- [deferred] Recent files list
- [deferred, post-MVP] Palette runtime API — register, modify, delete palettes at runtime; color-science-aware transformations (gamut-bounded, perceptually uniform in OKLCH). Reference: [meodai/skill.color-expert](https://github.com/meodai/skill.color-expert) for color science guidance.
- [deferred, post-MVP] Palette editor panel — full UI for creating/editing palettes with color pickers, persistence to palette library file

### Exclusions
- No video or webcam input — static images only
- No temporal coherence — single-frame processing
- No GPU/OpenGL rendering — QPainter only
- No Android or mobile considerations
- No drift/autonomous parameter modes
- No preset library browsing or community features
- No export to formats other than PNG/JPG

## Constraints
- Python 3.10+, PySide6 for UI
- scikit-image for SLIC and Felzenszwalb segmentation
- OpenCV for contour extraction and Douglas-Peucker simplification
- Custom OKLAB/OKLCH implementation (pure numpy — avoids 100MB+ colour-science dependency; the math is ~60 lines)
- Windows 11, PowerShell

## Prior Art
This workbench validates the shared segmentation and color pipeline for the broader Perpetual Transformer project (see `../perpetual-transformer.md`). The pipeline, color science, and palette modules are designed for reuse across streaming, web, audio-reactive, and text-driven applications described there.

## Success Criteria
- A user can load any photograph and see it processed into geometric abstraction within 2 seconds
- A user can adjust any parameter and see the result update within ~300ms (at 1024px processing resolution)
- A user can switch between five stage tabs to see exactly what each pipeline stage produces
- A user can switch between SLIC and Felzenszwalb segmentation and see the difference immediately
- A user can try all four color modes (Full Palette, Two-Color, Three-Color, B&W) and all five palettes
- A user can adjust chroma compression (threshold/ratio/ceiling) and see colors mute or saturate in response
- A user can save a good parameter configuration and reload it later

## Risks and Open Questions
- [implementation] Processing speed — SLIC at 500 superpixels on a 1024px image may exceed 200ms. May need lower resolution or more aggressive debouncing.
- [implementation] Polygon extraction quality — Douglas-Peucker epsilon range and minimum polygon area thresholds are unknown. The workbench exists precisely to find these values.
- [implementation] QPainter rendering performance with 500+ filled polygons. If slow, may need to cache the rendered QImage and only redraw on render-stage parameter changes.
- [watch] OKLAB/OKLCH edge cases — cube root of negative values, hue wrapping at 0°/360°, out-of-gamut colors after OKLCH manipulation.
- [watch] Felzenszwalb may be significantly slower than SLIC, making interactive use uncomfortable. May need to warn user or auto-reduce resolution.

## Extension Points
- Video/webcam source input — the pipeline is frame-based; adding a source requires a capture loop, not pipeline changes
- GPU rendering (QOpenGLWidget) may replace QPainter for shader pass prototyping
- Additional palettes (Soviet Poster, Woodcut are planned in the broader project) and color modes will be added
- Alternative rendering primitives (circles, Voronoi, hex grid) and fill styles — all are Stage 3 changes that don't touch segmentation or color stages
- Batch processing (apply saved parameters to a directory of images)
- MIDI parameter mapping for VJ use — the workbench is the discovery environment for which parameters are performable and how they should be mapped to hardware controls
- The pipeline code should be separable from the UI — it will be reused in the Perpetual Transformer applications (streaming, web, audio-reactive, VJ, text-driven)

## Size Estimate
Single-module — the pipeline stages are tightly coupled (shared data structures, sequential processing) and there are no internal boundaries that would benefit from separate module contracts.

---

## Change History
| Date | What Changed | Why |
|------|-------------|-----|
| 2026-03-24 | Initial creation | — |
| 2026-03-24 | Phase 1 complete: `color_science.py`, `palettes.py` | 7 color science functions + 2 palette functions, 41 tests. Added palette runtime API + editor panel to Flexible scope (deferred post-MVP). |
| 2026-03-25 | Extension Points expanded | Added temporal persistence, rendering primitives/fill styles, MIDI/VJ use as anticipated growth directions following VJ tool design conversation. |