# Geometric Image Abstraction Filter

**Development Plan & Technical Discussion**

*v0.3 — includes architectural review notes, color science references, shader resource cross-references*

**Companion document:** [shader-resources.md](shader-resources.md) — catalogues 18 shader/graphics resources with spec cross-references and a post-processing pass inventory.

# Architectural Review & Discussion Notes

This section documents an architectural review conducted after the initial spec draft. It covers three areas: where GPU shaders fit into the pipeline (and where they don't), open problems that need resolution before or during Phase 2, and creative extensions that shaders could enable beyond the current scope.

## A. Where Shaders Fit in the Pipeline

The processing pipeline as currently specced is:

Camera → Segmentation → Polygon extraction → Color analysis → Color remapping → GPU render → Display

Shaders (GLSL fragment programs running on the GPU) are relevant to two steps in this pipeline: GPU render and Color remapping. Everything upstream — segmentation (SLIC/Felzenszwalb), polygon extraction, contour simplification, temporal coherence via optical flow — is CPU-side classical CV work. GLSL cannot run those algorithms; the shader execution model does not support the data structures they require (graphs, queues, spatial indices). This is correct and appropriate; the spec's architecture of OpenCV for segmentation and OpenGL ES for rendering reflects the right split.

### A1. Polygon Rendering (confirmed shader territory)

Drawing filled polygons batched by color is trivially handled by the GPU and is the easiest part of the stack. No changes needed here.

**Drawing primitive as a configurable parameter (Phase 4+):** The segmentation pipeline produces regions with centroids, areas, bounding boxes, and principal axes — not polygons specifically. The polygon is a *rendering choice* applied to that region data, not something the segmentation step knows about. This means the render step can be extended to support other drawing primitives without touching the segmentation pipeline at all. Each primitive receives the same region data and draws differently:

- **Circles** — radius derived from region area; no boundary extraction needed; gaps between shapes produce a pointillist or halftone feel depending on size
- **Ellipses** — major/minor axes and orientation derived from the region's covariance matrix; naturally align with image structure (horizontal band → horizontal ellipses); more gestural than polygons
- **Rectangles** — axis-aligned (Mondrian-ish grid) or rotated along the region's principal axis (brushstroke/Cubist planes)
- **Voronoi cells** — place seeds at region centroids, render Voronoi diagram; guarantees complete coverage with no gaps; straight-edge stained-glass aesthetic
- **Hex grid** — ignore segmentation, tile uniformly with fixed hexagons sampled at cell centers; mosaic/tile aesthetic; different pipeline (no boundary work)

**Shape morphing as a drift parameter:** Representing shape as a continuous parameter from 0 (circle) to 1 (polygon) allows smooth interpolation of vertex positions — at 0 the vertices are arranged in a circle, at 1 they snap to the contour boundary. Intermediate values produce rounded polygons crystallizing from blobs, or softening back into circles. This fits naturally into the parameter drift engine in the Perpetual Transformer applications.

### A2. Chroma Compression as a Shader Pass

The OKLCH chroma compressor (FR-4) is currently described as part of the color remapping pipeline. This is a natural fit for a GPU fragment shader post-processing pass: convert RGB → OKLAB → OKLCH per pixel, apply threshold/ratio/ceiling compression, convert back. The math is simple per-pixel arithmetic with no data dependencies between pixels — exactly what fragment shaders are built for. Running this on the GPU rather than CPU avoids per-polygon CPU work and would be faster and more flexible.

> Recommendation
> Implement chroma compression as a fragment shader post-processing pass applied to the rendered polygon image, rather than as a CPU-side per-polygon color adjustment. This enables real-time parameter tweaking (threshold/ratio/ceiling sliders update instantly) and costs minimal GPU budget. GLSL OKLAB/OKLCH implementation provided in [shader-resources.md #18](shader-resources.md#18-oklaboklch-in-glsl).

### A3. Edge Rendering

The edge thickness control (FR-5: Thin/Med/Bold) is a GPU rendering concern. Two viable approaches: (1) draw edges as geometry (GL_LINES with configurable width), or (2) run a fragment shader edge-detection pass on the rendered polygon image. The geometry approach is simpler to implement; the shader approach gives more stylistic control (soft edges, tapered strokes). For Phase 2, the geometry approach is sufficient. The shader edge pass is worth revisiting in Phase 4 polish.

### A4. Dithering in Limited Color Modes

The probabilistic dithering described in three-color mode (FR-3) maps naturally to a fragment shader: given a polygon's assigned color, apply ordered dithering or noise-based dithering per pixel within each polygon. This is more efficient than a CPU-side per-pixel pass and allows dithering parameters to update in real-time.

### A5. Visual Character Enhancement — the Underutilized Opportunity

> Key Insight
> The current spec produces flat-filled vector polygons with optional outlines. This looks digital. Shaders can make it look printed — without touching the segmentation pipeline at all.

A fragment shader post-processing pass running over the rendered polygon image could add:
- Paper/canvas texture within each polygon using noise functions — creates the surface variation of actual painted or printed media
- Slight color variation within a polygon simulating brushstroke or ink variation, breaking the flat digital look
- Soft/feathered edges between polygons rather than hard vector outlines
- Screenprint halftone dot patterns within polygons for the print modes (FR-3)
- Film grain or paper grain over the full image as a final pass
- Subtle vignetting for a photographic/printed feel

These effects are all achievable as fragment shader passes that receive the rendered polygon image as a texture (iChannel0 in Shadertoy terms, or a sampler2D uniform in OpenGL ES). They require no changes to the segmentation or polygon pipeline. The woodcut and lithograph B&W modes (FR-3) would benefit most — flat white and black polygons read as vector art; textured ones read as actual prints.

Reference implementations for each pass are catalogued in the [Post-Processing Pass Inventory](shader-resources.md#post-processing-pass-inventory) in shader-resources.md.

## B. Open Problems to Resolve

These are the issues most likely to determine whether the app ships and what quality it achieves. They are not blockers for Phase 1 (Python PoC) but must be resolved before or during Phase 2.

### B1. Temporal Coherence — the Hard Problem

> Priority: High
> Temporal coherence is the most technically difficult problem in the spec and currently the most underspecified. How polygons are stabilized across frames will determine whether the live video mode feels professional or unusable.

The spec (FR-1, FR-5) acknowledges the trade-off between responsiveness and stability, and mentions optical flow tracking. This needs to be developed into a concrete algorithm before Phase 2 implementation. Questions that need answers:
- Which optical flow implementation? Dense (Farneback) is more accurate but expensive; sparse (Lucas-Kanade on polygon centroids) is faster but may lose track of regions.
- How is polygon identity maintained across frames when segmentation produces different polygon counts or boundaries?
- How does blending work when a polygon in frame N has no clear correspondence in frame N+1 (e.g., scene cut, fast motion)?
- What is the minimum temporal smoothing that still looks acceptable? This needs empirical testing.

Recommended approach for Phase 2 exploration: implement naive (no temporal smoothing) first to understand the baseline flicker problem, then prototype a simple centroid-tracking approach before committing to full optical flow. Optical flow may be overkill if simpler methods produce acceptable results.

Shader-side temporal references: libretro/glsl-shaders `motionblur/` for frame blending ([shader-resources.md #7](shader-resources.md#7-libretro--glsl-shaders)), CShade `cFlow` for GPU optical flow ([shader-resources.md #12](shader-resources.md#12-reshade-shaders)).

#### B1.1 Decision Tree — Temporal Coherence Strategy

This framework defines how to select a temporal coherence approach based on two axes: **device performance budget** (measured during Phase 2 benchmarking) and **scene motion characteristics** (detected at runtime or set by user). The tree is evaluated once at startup/settings-change, not per-frame.

**Axis 1: Performance budget**

Measured during Phase 2 Android benchmarking (see B2). The key number is **remaining frame budget after segmentation + polygon extraction + rendering** — i.e., how many milliseconds per frame are available for temporal coherence work.

| Budget | Classification | Typical scenario |
|--------|---------------|------------------|
| < 2ms remaining | **Tight** | 500 polygons on mid-range device, or 200 polygons on older device |
| 2–6ms remaining | **Moderate** | 200 polygons on mid-range device, or 100 polygons on modern device |
| > 6ms remaining | **Comfortable** | Low polygon count on modern device |

**Axis 2: Scene motion**

Can be inferred at runtime (compare frame-to-frame pixel difference or segmentation centroid drift) or exposed as a user setting ("Static / Handheld / Active" toggle in advanced settings).

| Motion level | Signal | Examples |
|-------------|--------|----------|
| **Static** | < 5% of centroids shift > 10px between frames | Tripod, architecture, still life |
| **Slow** | 5–30% of centroids shift moderately | Handheld, slow pan, seated portrait |
| **Fast** | > 30% of centroids shift, or polygon count changes > 20% | Walking, action, scene cuts |

**Decision tree:**

```
┌─ Performance budget?
│
├─ TIGHT (< 2ms)
│   │
│   ├─ Use: GPU frame blending (cheapest option)
│   │   Blend previous rendered frame with current at configurable alpha.
│   │   No CPU cost — runs as fragment shader post-process.
│   │   Smooths flicker visually without stabilizing polygon geometry.
│   │
│   │   Implementation: ping-pong FBO, mix(prevFrame, currFrame, alpha)
│   │   Shader ref: libretro/glsl-shaders motionblur/ (shader-resources #7)
│   │   User control: temporal smoothing slider maps to alpha (0.3–0.8)
│   │
│   └─ Fallback: If even frame blending is too expensive (unlikely),
│       reduce processing resolution or polygon count instead.
│
├─ MODERATE (2–6ms)
│   │
│   ├─ Scene motion?
│   │
│   ├─ STATIC or SLOW motion
│   │   │
│   │   └─ Use: Centroid tracking + color smoothing
│   │       Between frames, match each new polygon to nearest previous
│   │       polygon by centroid distance (Hungarian algorithm or greedy
│   │       nearest-neighbor). For matched pairs, blend:
│   │         - Color: lerp(prev_color, new_color, 0.3) per frame
│   │         - Centroid: lerp(prev_centroid, new_centroid, 0.3)
│   │         - Vertices: optionally lerp simplified vertices
│   │       Unmatched polygons (new regions): appear immediately.
│   │       Lost polygons (regions that disappeared): fade out over 2–3 frames.
│   │
│   │       Cost: O(N²) matching where N = polygon count.
│   │       At 200 polygons: ~40K distance comparisons, well under 2ms.
│   │       At 500 polygons: ~250K comparisons, may need greedy (not Hungarian).
│   │
│   │       User control: smoothing slider maps to lerp factor (0.1–0.5)
│   │
│   └─ FAST motion
│       │
│       └─ Use: GPU frame blending (same as Tight budget)
│           Centroid tracking breaks down under fast motion — too many
│           unmatched polygons, matching becomes noisy. Frame blending
│           degrades gracefully (slight ghosting, which reads as motion
│           blur rather than error). Accept flicker in exchange for
│           responsiveness.
│
└─ COMFORTABLE (> 6ms)
    │
    ├─ Scene motion?
    │
    ├─ STATIC or SLOW motion
    │   │
    │   └─ Use: Centroid tracking + color smoothing (same as Moderate/Static)
    │       With extra budget, can afford Hungarian matching instead of greedy,
    │       and vertex interpolation for smoother shape transitions.
    │
    └─ FAST motion
        │
        └─ Use: Sparse optical flow on centroids (Lucas-Kanade)
            Track polygon centroids across frames using Lucas-Kanade.
            Flow vectors predict where each polygon moves, improving
            matching accuracy when centroids shift significantly.

            Steps:
            1. Extract centroids from frame N segmentation
            2. Run Lucas-Kanade on centroid points: predict positions in frame N+1
            3. Run segmentation on frame N+1
            4. Match predicted positions to actual N+1 centroids (nearest-neighbor)
            5. Blend matched polygon colors/positions as in centroid tracking

            Cost: Lucas-Kanade on 200–500 points is ~2–4ms on modern Android
            (OpenCV calcOpticalFlowPyrLK). Total with matching: ~3–6ms.

            Shader ref: CShade cFlow for GPU optical flow alternative
            (shader-resources #12) — evaluate if CPU LK is too slow.

            User control: smoothing slider maps to lerp factor
```

**Dense optical flow (Farneback) — when to consider:**

Not included in the main tree because it's expensive (~10–20ms on 480p) and unlikely to fit within frame budget alongside segmentation. Reserve for:
- Capture-only mode (apply temporal coherence to a short burst of frames at capture time, not live)
- Future phase where GPU compute shaders can run Farneback in parallel with CPU segmentation
- Devices with dedicated neural processing units that could accelerate flow estimation

**Scene cut detection:**

All approaches need a scene cut detector to avoid blending across unrelated frames. Simple heuristic: if > 60% of polygon centroids have no match within a threshold distance, declare a scene cut and reset temporal state (no blending for 1 frame). This prevents ghosting artifacts on hard cuts.

**Evaluation criteria for Phase 2 prototyping:**

Test each approach against three reference sequences:
1. **Static architecture** — tripod shot of building. Success = zero visible flicker at 200 polygons.
2. **Handheld portrait** — slow movement, face in frame. Success = stable face polygons, smooth background drift.
3. **Walking street scene** — fast motion, changing subjects. Success = no distracting artifacts; some flicker acceptable.

Rate each on a 1–5 scale for: flicker suppression, responsiveness to movement, ghosting artifacts, CPU cost. Pick the approach with the best flicker/cost ratio for the default setting; offer the simpler fallback as a "performance mode."

#### B1.2 Adaptive Runtime Selection

The decision tree above can also run adaptively at runtime rather than being a one-time setting:

1. Monitor frame times over a rolling 30-frame window
2. If average remaining budget drops below 2ms, downgrade from centroid tracking to frame blending
3. If budget recovers (e.g., user reduced polygon count), upgrade back
4. Monitor centroid drift rate to detect motion level changes
5. **Monitor polygon count delta rate** — if polygon count is changing (e.g., via parameter drift in the [Perpetual Transformer](perpetual-transformer.md)), bias toward frame blending regardless of budget, since centroid tracking degrades when many polygons appear/disappear simultaneously
6. Log transitions for debugging: "Frame 1204: switched to frame blending (budget: 1.3ms)"

This adaptive behavior should be **off by default** in Phase 2 (use fixed selection per the user's temporal smoothing slider setting). Enable as an opt-in "auto" mode in Phase 4 polish, once the individual approaches are stable.

> Cross-reference: The [Perpetual Transformer](perpetual-transformer.md) concept document identifies polygon count drift as a specific challenge for temporal coherence — see its "Temporal coherence under parameter drift" open question. The camera filter assumes fixed polygon count per session; autonomous drift applications do not. The B1 framework's unmatched-polygon rules (fade over 2–3 frames) need extension for intentional density changes: fading polygons should merge into neighbors rather than simply disappearing.

### B2. Real-Time Segmentation Performance — Validate Early

> Priority: High
> The Python Phase 1 PoC will not predict Android Phase 2 performance. SLIC at 200-500 superpixels on 480p live video is feasible on modern Android, but tight. Felzenszwalb at real-time may not be achievable on mid-range devices. This should be benchmarked on target hardware before significant Phase 2 investment.

Specific risks:
- SLIC convergence time scales with polygon count and image resolution. At 500 polygons on 480p, benchmark against the 33ms frame budget (30fps).
- Felzenszwalb is significantly slower than SLIC and may be preview-only (apply only on capture, not live). The spec should clarify whether both algorithms are expected to run in real-time or whether Felzenszwalb is a high-quality capture-only option.
- The CPU→GPU data transfer of polygon vertex data every frame has a per-frame budget cost. With 200-500 polygons changing shape each frame, quantify this before architecture is locked.

Recommendation: build a minimal Android benchmark (not the full app) that runs SLIC at target polygon counts on the camera feed and measures frame times. Do this before writing any UI code.

### B3. Polygon Extraction Quality — Underspecified

The step converting superpixel regions to simplified polygons is currently described as 'find boundaries, convert to simplified geometric shape, store vertices + average color.' This step has enormous impact on visual quality and is more complex than the description suggests. Key decisions not yet made:
- Contour tracing algorithm: raster boundary tracing vs. direct region boundary extraction.
- Simplification method: Douglas-Peucker simplification with what epsilon value? Too aggressive loses shape character; too conservative produces too many vertices.
- Small region handling: what happens to superpixels with fewer than N pixels? Merge with neighbor? Drop? The spec should define minimum polygon size.
- Concavity handling: superpixels can be non-convex. Does the polygon extraction preserve concavity or convexify? Convex polygons are faster to render and look more 'geometric'; non-convex polygons better preserve shape.

This is where the 'feels like cubist abstraction' vs 'feels like a noisy blob' distinction will be made. Recommend prioritizing Phase 1 experimentation specifically on this step with diverse test images (high contrast architecture, portraits, low contrast scenes) before settling on parameters.

### B4. Color Remapping — OKLAB Distance vs. OKLCH Interpolation

The spec correctly distinguishes OKLAB (for distance calculations) from OKLCH (for interpolation and manipulation). One implementation detail worth explicitly resolving:
- Nearest-palette-color lookup: use OKLAB ΔE (Euclidean distance in L/a/b space). This is correct.
- Palette strength blending: interpolate between original color and target palette color in OKLCH space, not RGB. RGB interpolation produces desaturated midpoints. OKLCH interpolation maintains perceptual saturation through the blend.
- Edge case: OKLCH hue interpolation across the 0°/360° boundary (near-red hues) requires explicit shortest-path handling. Without this, blending from 350° to 10° goes the long way around (via 180°) instead of the short way (through 0°).

### B5. Face Priority — Implementation Approach

FR-6 specifies higher polygon density around detected faces. The implementation path is not trivial:
- Non-uniform superpixel density is not directly supported by standard SLIC. The most practical approach is to run SLIC on the full image, then subdivide superpixels that overlap with the face bounding box. This is simpler than a full adaptive SLIC implementation.
- Android's ML Kit face detection API is the obvious choice for detection — it's on-device, fast, and free. But it adds a dependency and must be confirmed compatible with the Camera2 pipeline.
- The 'depth-of-field effect' described in the spec (lower density in background) requires background detection, not just face detection. This is a harder problem. Consider scoping Phase 4 to face-only density increase rather than full foreground/background differentiation.

## C. Shader-Enabled Creative Extensions

Beyond the core pipeline, shaders open up aesthetic possibilities that aren't currently in scope but are worth keeping on the design horizon as the project matures. These are Phase 4/5 considerations, not blockers.

| Effect | Description & Relevance |
| --- | --- |
| Halftone simulation | A fragment shader pass that replaces solid polygon fills with halftone dot patterns — dot size proportional to polygon lightness. Directly evokes screenprint and offset lithography aesthetics. Highly relevant to the print modes (FR-3). Mentioned in Phase 5 as a future mode; achievable as a shader pass without pipeline changes. |
| Noise-based ink texture | Simplex or Perlin noise applied within each polygon's fill, modulated by the polygon's color value. Creates the surface texture of woodblock or lithograph printing. The B&W value mode (FR-3) would be transformed by this — pure black/white polygons become woodcut prints. |
| Edge bleed / ink spread | A fragment shader that softens polygon edges and bleeds color slightly across boundaries, simulating the ink absorption of screenprinting on textured paper. Creates a warmer, more analog feel vs. hard vector edges. |
| Audio-reactive parameters | If the app ever adds a 'performance mode' (live streaming, VJing), shader uniforms for polygon distortion, color animation, or texture intensity could be driven by microphone FFT data — the same technique used in music visualizers. The chroma compression parameters are a natural mapping target: bass drives threshold, mids drive ratio. |
| Temporal glitch / echo | A fragment shader that blends the current frame with a delayed previous frame, weighted by motion, creates a motion-trail ghost effect. Aesthetically adjacent to cubist decomposition of movement (Duchamp's Nude Descending a Staircase). Out of current scope but thematically coherent. |
| Configurable drawing primitive | Replace polygon fills with circles, ellipses, rectangles, or Voronoi cells — all using the same segmentation output. The segmentation produces region data (centroid, area, bounding box, principal axis); the polygon is a rendering choice, not a segmentation artifact. Circles produce pointillist/halftone feel; ellipses follow image structure; Voronoi cells produce stained-glass coverage; hex grid replaces segmentation entirely with a uniform tile. Shape morphing (circle ↔ polygon as a continuous parameter) fits naturally into the drift engine. See A1 for full discussion. |

## D. Items to Resolve Before Phase 2

Summary of decisions that should be made before writing Phase 2 Android code:

| Item | Decision Required |
| --- | --- |
| Temporal coherence algorithm | Framework defined in B1.1. Prototype three approaches during Phase 2: (1) GPU frame blending, (2) centroid tracking + color smoothing, (3) sparse optical flow (Lucas-Kanade). Evaluate against three reference sequences (static architecture, handheld portrait, walking street). Select default based on flicker/cost ratio. |
| Felzenszwalb scope | Decide: real-time only, capture-only, or optional quality mode. This changes the implementation architecture. |
| Polygon simplification parameters | Determine Douglas-Peucker epsilon and minimum polygon size through Phase 1 experimentation. These should be fixed before Phase 2 begins. |
| CPU→GPU transfer budget | Benchmark: how many polygons can be uploaded per frame at 30fps on a 2020 mid-range Android device? |
| Chroma compression: CPU vs GPU | Decide whether to implement as CPU per-polygon math or GPU post-processing pass. GPU pass recommended but requires OpenGL ES framebuffer setup. |
| Edge rendering approach | Decide: GL_LINES geometry vs. fragment shader edge pass. Geometry approach for Phase 2, shader approach for Phase 4 is a reasonable deferral. |
| Face priority scope | Clarify whether Phase 4 face priority means face-only density increase or full foreground/background differentiation. |

# Product Vision

## Problem Statement

Mobile photography filters fall into two categories: realistic (minor color/contrast adjustments) or AI-generated 'styles' (unpredictable, black-box transformations). There's no middle ground for users who want controlled geometric abstraction — the aesthetic of cubist art, constructivist posters, or mid-century design applied to their photos in real-time.

Existing solutions either require desktop software (Illustrator's Image Trace), produce inconsistent results (neural style transfer), or lack artistic control (generic 'polygon art' apps). Users interested in geometric abstraction, limited color palettes, or print-inspired aesthetics have no good mobile tool.

## Solution

A real-time camera filter app that transforms live video into geometric abstractions using classical computer vision (no AI/ML). The app decomposes images into adjustable polygons and remaps colors to user-selected palettes or limited color sets, producing aesthetics ranging from Feininger's crystalline cubism to Soviet poster art to traditional woodcut prints.

Key differentiators:
- Predictable, controllable — adjustable parameters with immediate visual feedback
- Art historically informed — curated palettes referencing specific movements/artists
- Multiple aesthetic modes — full color palettes, 2-3 color prints, B&W value reduction
- Real-time — works as live camera filter, not just post-processing
- Non-AI — pure geometry and color theory, no neural networks

## Target User

### Primary: Creative Experimenter

- Photographers interested in abstraction and graphic design
- Artists exploring geometric styles without learning complex software
- Design students studying color theory and composition
- Instagram/social media users wanting distinctive aesthetic

### Secondary: Music/Art Enthusiast

- Architecture photographer wanting cubist aesthetic
- Portrait photographer experimenting with faceted styles
- Anyone drawn to Bauhaus, constructivism, mid-century design

# Requirements

## Functional Requirements

### FR-1: Real-Time Geometric Decomposition

- App segments live camera feed into distinct regions (polygons)
- User adjusts polygon count via slider (sparse: 50 polygons → detailed: 500 polygons)
- Polygons update in real-time as user moves camera or adjusts settings
- System maintains temporal coherence (polygons don't flicker between frames)

### FR-2: Color Palette System

- Preset palettes: Feininger, Picasso Blue Period, Midcentury Modern, Van Gogh Starry Night, Rothko, plus 2-3 color print presets
- Custom palette builder: user selects 2-5 color points on color wheel/picker, sets attraction strength per point
- Palette strength control: 0% (original colors) → 100% (full stylization)
- Colors remap using perceptually uniform color space (OKLAB/OKLCH) for natural transitions

**Alternative UI approach for custom palette builder (from Perpetual Transformer design work):** Rather than a color wheel with individual color swatches, expose four cosine palette parameters directly (Quilez technique: `palette(t) = a + b·cos(2π·(c·t + d))`). User controls map to character axes: "brightness" adjusts `b` amplitude (chroma range), "temperature" shifts `d` phase (hue bias toward warm/cool), "contrast" adjusts `c` frequency (lightness variation), "depth" adjusts `a` offset (base lightness). This produces inherently harmonious palettes by construction and is more expressive than swatch picking. Worth prototyping alongside the color wheel approach.


### FR-3: Print-Inspired Limited Color Modes

Two-color print mode:
- User selects two colors (e.g., black + red, teal + orange)
- Assignment methods: Luminance / Hue distance / Saturation
- Presets: Soviet Poster, Risograph, Nautical, Constructivist, Bauhaus

Three-color print mode:
- Polygons assigned to nearest color (perceptual distance in OKLAB)
- Optional dithering (probabilistic color choice for texture)
- Presets: CMY, RGB, Triadic harmonies

B&W value reduction:
- Quantize to 2-5 discrete gray values (user selectable)
- 2 values: pure black & white (woodcut aesthetic)
- 3-4 values: lithograph/ink wash aesthetic
- Optional warm/cool tint, contrast boost control

### FR-4: Chroma Limiter/Compressor

- Audio-compressor-style control for OKLCH chroma (not HSL saturation)
- Threshold: chroma level where compression begins (0-100%)
- Ratio: compression strength (1:1 gentle → 10:1 aggressive)
- Ceiling: maximum chroma allowed (hard limiter)
- Operates in OKLCH space for perceptual uniformity

### FR-5: Polygon Style Controls

- Edge thickness: Thin / Medium / Bold outlines between polygons
- Polygon generation method (advanced): SLIC (fast, organic) or Felzenszwalb (precise, edge-aware)
- Temporal smoothing: how much polygons 'stick' between frames

### FR-6: Face Priority (Optional)

- Detect faces using device's built-in face detection (ML Kit recommended)
- Apply higher polygon density around detected faces
- Toggle on/off

### FR-7: Capture and Share

- Capture still photos with applied filter
- Optional: record video (if performance allows)
- Save to device gallery, share to social media
- Export high-resolution versions

### FR-8: Preset Management

- Save/load custom configurations (all settings)
- Export/import presets as files
- Browse curated preset library

## Non-Functional Requirements

### NFR-1: Performance

- Real-time preview at 15-30fps (target 30fps on modern devices)
- Acceptable on devices from 2020+ (mid-range Android)
- Graceful degradation: reduce resolution or framerate under load rather than crash
- Process at lower resolution (480p) if needed, upscale for display
- Battery-conscious: monitor thermal state, throttle if overheating

### NFR-2: Usability

- Primary controls accessible without menus
- Visual feedback: parameter changes reflect immediately
- Preset thumbnails show visual examples
- Brief onboarding tutorial on first launch

### NFR-3: Aesthetic Quality

- Results should evoke intended art historical references
- Color harmonies should feel intentional, not random
- Geometric decomposition should feel structured, not chaotic
- Limited color modes should feel graphic and bold, not low-quality

### NFR-4: Reliability

- No crashes during normal operation
- Graceful handling of edge cases (very bright/dark scenes, low contrast)
- Settings persist between sessions

### NFR-5: Accessibility

- Color picker accessible to colorblind users (show hex values, named colors)
- Controls use touch targets ≥44pt
- Support portrait and landscape orientation

# Technical Architecture

## Processing Pipeline

Camera feed → Image segmentation → Polygon extraction → Color analysis → Color remapping → [Chroma compression pass] → GPU render → [Post-processing passes] → Display/Capture

Note: bracketed steps are GPU fragment shader passes, as discussed in the Architectural Review section.

## Key Technical Concepts

### Image Segmentation

- SLIC: fast, organic, regular shapes — primary real-time algorithm
- Felzenszwalb: slower, respects actual edges — high-quality capture mode (see B2 in review)

### Color Remapping

- Full color mode: nearest palette color via OKLAB ΔE, blend to target in OKLCH space
- Two/three-color mode: nearest color via OKLAB ΔE (hard threshold or soft)
- B&W values mode: extract OKLCH lightness (L channel), quantize to N discrete values
- OKLAB preferred over CIELAB: better hue linearity, especially in blues — critical for Feininger palettes
- **Mobile optimization:** palette mapping can be prebaked into a 3D LUT texture — single `texture()` lookup per pixel instead of runtime OKLAB ΔE. LUT regenerated only when palette changes. See [shader-resources.md LUT note](shader-resources.md#lut-optimization-note) and resource #14.

### Chroma Compression

- Inspired by audio dynamics compression, applied to OKLCH chroma (C channel)
- Colors above chroma threshold get chroma reduced by ratio
- Hard ceiling prevents any color exceeding maximum chroma
- Recommended implementation: GPU fragment shader post-processing pass (see A2 in review, GLSL code in [shader-resources.md #18](shader-resources.md#18-oklaboklch-in-glsl))

### Temporal Coherence

- Track polygons across frames — algorithm TBD (see B1 in review)
- Blend previous frame's segmentation with new frame
- Trade-off: responsiveness vs stability (user adjustable)

## Platform

- Camera2 API for camera access
- OpenCV Android SDK for segmentation algorithms
- OpenGL ES for polygon rendering and post-processing shader passes
- ML Kit for face detection (FR-6)

# Development Phases

## Phase 1: Proof of Concept (Non-real-time)

Goal: Validate aesthetic quality with static image processing.

Deliverables:
- Python/desktop script processing static images
- Implements segmentation, polygon extraction, color remapping
- Tests all color modes (full palette, 2-color, 3-color, B&W)
- Generates example outputs to validate aesthetics
- Shader prototyping with [glslViewer](shader-resources.md#9-glslviewer): test chroma compression, dithering, and grain passes against static images before Android implementation

Success criteria:
- Feininger preset produces recognizable cubist aesthetic
- Two-color presets look like screenprints/posters
- B&W modes look like woodcuts/lithographs
- Chroma compression creates harmonious muted colors

> Phase 1 Focus Area (from review)
> Prioritize experimentation specifically on polygon extraction quality (contour tracing, Douglas-Peucker epsilon, minimum polygon size) across diverse test images. This is where the aesthetic is won or lost. Parameters settled here will carry into Phase 2.
> Also use Phase 1 to validate OKLAB ΔE nearest-palette-color quality vs. simple RGB distance. The improvement should be visible on blue-heavy palettes (Feininger) vs. skin-tone-heavy images.

## Phase 2: Android Camera App — Core Modes

Goal: Real-time camera filter with essential features.

Deliverables:
- Live camera preview with geometric filter
- Full color mode with 5+ curated palettes
- Two-color print mode with presets
- B&W values mode (2-4 values)
- Polygon count slider, photo capture and save
- Basic UI (mode selector, sliders, capture button)

> Before Phase 2 begins
> Resolve all items in Section D (Items to Resolve). In particular: run the Android SLIC benchmark, choose a temporal coherence approach, and decide on the Felzenszwalb scope. These decisions change the architecture; changing them mid-Phase 2 is expensive.

## Phase 3: Advanced Color Controls

Goal: Custom palettes and chroma controls.
- Custom palette builder (color wheel with 2-5 points)
- Chroma compressor controls (threshold/ratio/ceiling)
- Three-color print mode
- Palette strength slider, save/load custom presets

## Phase 4: Polish and Advanced Features

Goal: Refinement for public release.
- Face priority (higher polygon density on faces)
- Temporal smoothing control
- Advanced segmentation options (Felzenszwalb if scoped for quality-capture mode)
- Shader edge rendering pass (upgrade from GL_LINES — see [shader-resources.md #14](shader-resources.md#14-3d-game-shaders-for-beginners) Outlining section)
- Texture/grain post-processing passes (paper texture, ink variation — see [shader-resources.md A5 passes](shader-resources.md#post-processing-pass-inventory))
- **Configurable drawing primitive** — circles, ellipses, rectangles as alternatives to polygons; shape morphing as a continuous parameter; see A1 and section C for full design notes
- Video recording if performance allows
- Preset import/export, onboarding tutorial, UI polish

## Phase 5: Community and Expansion

- Expanded preset library
- Halftone simulation mode (fragment shader pass — see [shader-resources.md #12](shader-resources.md#12-reshade-shaders) `Halftone.fx`)
- Batch processing on existing photos
- Social features (share presets, gallery)
- iOS version consideration — shader resources for iOS: [gl-react (#1)](shader-resources.md#1-gl-react), [Inferno (#8)](shader-resources.md#8-inferno-twostraws), [Slang (#13)](shader-resources.md#13-slang)

# Design Decisions and Rationale

## Decision 1: Non-ML Approach

Use classical computer vision algorithms rather than neural style transfer.

Rationale: predictability, performance (classical CV faster than ML inference on device), no model weights to bundle, artistic control, unique market positioning.
Trade-offs: may not capture artistic decisions as well as a trained model; requires more manual parameter tuning; some scenes may not segment well.

## Decision 2: Multiple Color Modes

Offer distinct modes (full color palette, 2-3 color print, B&W values) rather than one approach.
Rationale: versatility across use cases, art historical specificity of print modes, accessibility of simpler modes, performance advantage of limited color modes.

## Decision 3: Curated Presets + Custom Builder

Provide both art-historically-informed presets AND custom palette creation.
Rationale: beginner accessibility via presets, expert power via custom builder, implicit art history education through naming, shareability of custom presets.

## Decision 4: Real-Time Preview

Filter works as live camera preview, not just post-processing.
Rationale: composition aid (frame shot seeing geometric result), immediate feedback on adjustments, enables future video mode, unique value vs. post-processing-only competitors.

## Decision 5: Chroma Compressor (Audio-Style, OKLCH)

Model chroma limiting on audio dynamics compression, in OKLCH color space.
Rationale: sophisticated threshold/ratio/ceiling control, predictable muting behavior, art-historical accuracy for Feininger/Picasso palettes, perceptual correctness of OKLCH chroma vs. HSL saturation, cross-domain educational value.
Revisit if: user testing shows confusion; simplify to single 'mute colors' slider with hidden parameters.

## Decision 6: OKLAB/OKLCH Over CIELAB

Use Björn Ottosson's OKLAB for color distance, OKLCH for manipulation.
Rationale: better hue linearity (blues stay blue, not purple), more uniform ΔE across gamut, native support in Culori (JS) and colour-science (Python), lightweight matrix transform (no lookup tables — important for real-time mobile).
Source: Björn Ottosson, 'A perceptual color space for image processing' (2020); corroborated by meodai/skill.color-expert reference collection.

# Appendix: Color Science References

## Primary Reference

meodai/skill.color-expert — 120 markdown files (~286K words) covering color spaces, accessibility, palette generation, pigment mixing, and historical color theory. Authored by David Aerne (@meodai), creator of color-names and related tooling.

Key positions adopted from this reference:
- OKLCH/OKLAB over HSL for any perceptual work
- Chroma ≠ saturation — HSL saturation is a model artifact, OKLCH chroma tracks perceived colorfulness
- Color temperature is not hue — it's a systematic shift of both hue AND saturation
- Hue-first harmony is a weak heuristic — character (pale/muted/vivid/deep/dark) is more predictive than hue angle

## Recommended Libraries

### Phase 1 (Python PoC)

- colour-science — full OKLAB/OKLCH support, color difference metrics, gamut mapping
- scikit-image — SLIC superpixels, Felzenszwalb segmentation
- opencv-python — image I/O, contour extraction, polygon simplification

### Phase 2+ (Android)

- Custom OKLAB implementation (single matrix transform, no library needed — lightweight for mobile)
- OpenCV Android SDK — segmentation algorithms
- OpenGL ES — polygon rendering and shader post-processing passes

### Phase 5+ (Potential JS/Web)

- Culori — 30 color spaces, 10 distance metrics, OKLAB native
- Color.js — by CSS spec editors, comprehensive color manipulation
- @texel/color — 5-125x faster than alternatives for batch operations

## Color Palette Design Principles

Derived from skill.color-expert references:
- Define palettes by character first, hue second. A 'Feininger' palette is muted/atmospheric (low chroma, mid lightness) — it happens to be blue-heavy, but its identity is the mutedness.
- Validate palettes in OKLCH space. Plot L vs C for each color; palettes that cluster in a narrow L/C band feel cohesive.
- Test palette remapping on diverse subjects. A palette that works on architecture may fail on skin tones.
- Two-color mode should threshold on OKLCH lightness (L), not raw luminance or HSL lightness.
- Custom palette builder should show chroma/lightness feedback, not just a hue wheel.

## Preset Palette Reference

Hex values and OKLCH character profiles for Phase 1 implementation. Character profile describes the palette's identity in perceptual terms — this is what the chroma compressor (FR-4) and palette remapping (FR-2) should preserve.

### Feininger (Crystalline Cubist)

| Color | Hex | Role |
|-------|-----|------|
| Sky blue | `#7BA6D4` | Atmospheric sky, light planes |
| Atmospheric gray | `#A5B0B8` | Neutral mid-tones, shadows |
| Warm ochre | `#D4A574` | Warm accents, sunlit surfaces |
| Deep blue-black | `#2C3E50` | Dark planes, structural edges |
| Pale cream | `#E8DCC8` | Highlights, light sources |

**Character (OKLCH):** Mid-lightness, low-to-moderate chroma. No high-chroma colors. Identity comes from muted atmospheric quality, not hue. L range: ~0.45–0.85, C range: ~0.02–0.10.

### Picasso Blue Period

| Color | Hex | Role |
|-------|-----|------|
| Deep blue | `#2E4A6B` | Primary shadow |
| Prussian blue | `#1B3A52` | Darkest tones |
| Gray-blue | `#5C7A94` | Mid-tone |
| Pale blue | `#94A8B8` | Highlights |
| Dark brown-black | `#1A1A1A` | Accents, outlines |

**Character (OKLCH):** Low-to-mid lightness, low chroma, narrow hue range (~240°). Identity = "deep muted" — defined by darkness and desaturation, not by being "blue."

### Midcentury Modern

| Color | Hex | Role |
|-------|-----|------|
| Burnt orange | `#D66E3A` | Primary accent |
| Mustard yellow | `#D4A938` | Secondary warm |
| Chocolate brown | `#5C4033` | Dark anchor |
| Olive green | `#7A8450` | Muted complement |
| Cream | `#E8D5B7` | Light background |

**Character (OKLCH):** Mid-lightness, moderate chroma, warm hue cluster (~50–90°). Identity = "warm muted" — earth tones with restrained vibrancy.

### Van Gogh Starry Night

| Color | Hex | Role |
|-------|-----|------|
| Deep ultramarine | `#2C4F7C` | Night sky |
| Yellow ochre | `#E6B84D` | Stars, light sources |
| Pale yellow | `#F4E8A8` | Highlights, halos |
| Dark blue-green | `#1E3A47` | Deepest darks |
| White-blue | `#C8D8E8` | Atmospheric glow |

**Character (OKLCH):** High lightness contrast (dark blues vs bright yellows), moderate chroma. Identity = "luminous contrast" — palette power comes from value range, not saturation.

### Rothko

| Color | Hex | Role |
|-------|-----|------|
| Deep red | `#8B2500` | Primary field |
| Orange-red | `#CC4E00` | Secondary field |
| Maroon | `#4A1520` | Dark anchor |
| Warm black | `#1A1210` | Border/ground |
| Ochre | `#C8963E` | Accent field |

**Character (OKLCH):** Low-to-mid lightness, moderate chroma, narrow warm hue range (~25–45°). Identity = "deep warm" — weight and gravity from darkness, not vibrancy.

### Named palette character profiles

Each named preset occupies a position in a four-axis OKLCH character space. This table defines the relationships between palettes perceptually — useful for interpolation ordering and for mapping inputs (text, audio, image) to palette selection:

| Palette | Lightness (L) | Chroma (C) | Contrast | Temperature |
|---|---|---|---|---|
| Feininger | mid | low | low | cool |
| Picasso Blue | mid-dark | low-mid | low | cool |
| Midcentury Modern | mid | mid | mid | warm |
| Van Gogh Starry Night | mid | high | mid-high | cool-warm mix |
| Rothko | deep | mid | low | warm |
| Soviet Poster | mixed | high | high | warm + neutral |
| Woodcut | extremes | zero | maximum | none (B&W) |

Palettes that are adjacent in this table (similar L/C profile) produce coherent-feeling transitions. Distant palettes (e.g. Woodcut → Midcentury Modern) produce more dramatic shifts and should be treated as punctuation events in the drift engine rather than smooth transitions.

### Cosine palette representation

Named presets can also be represented as fixed `(a, b, c, d)` vectors in cosine palette parameter space (see Perpetual Transformer doc, Generative Palette section). This representation enables smooth, non-banding interpolation between palettes by drifting through parameter space rather than lerping between discrete color stop lists. Each intermediate state in a Feininger → Rothko transition is a valid harmonious palette — never a muddy or incoherent intermediate. The cosine parameter space is the preferred implementation for palette drift in the Transformer applications and worth evaluating as the implementation layer for palette transitions in this app's video mode (Phase 4+).

# Fractal Integration

**Companion document:** [fractal-resources.md](fractal-resources.md) — catalogues 7 fractal implementation references with applicability analysis, ordered by relevance. Covers escape-time (Mandelbrot/Julia), IFS (Iterated Function Systems), Color Stealing, 3D ray-marched fractals, and dynamical systems.

**Primary reference implementation:** [joweich/fractals](https://github.com/joweich/fractals) — a Go-based Mandelbrot set renderer with goroutine parallelism, smooth coloring (normalized iteration count), random-sample anti-aliasing, linear sRGB color mixing, and 63 curated zoom locations. Local clone at `../fractals-ref/`.

The fractal renderer and the geometric abstraction pipeline connect at three levels — as a source, as a fill style, and as a standalone renderer improved by the project's color science. All three share a common foundation: a Python/numpy Mandelbrot implementation with OKLCH palette coloring.

## F1. Fractal Source for the Perpetual Transformer

The Perpetual Transformer's Source module interface is "any function that returns a pixel buffer per frame." A Mandelbrot renderer that slowly navigates the complex plane is a natural **programmatic source** — it generates infinitely varied, self-similar, high-contrast imagery that the segmentation → palette → render pipeline transforms.

**Drift-controlled parameters:**

| Parameter | Drift behavior | Visual effect |
|-----------|---------------|---------------|
| `x_center`, `y_center` | Slow pan through the complex plane | Source material shifts between boundary regions and interior |
| `zoom` | Continuous zoom in (the classic Mandelbrot zoom video) | Self-similar structure at every scale; polygon decomposition interacts differently with fine vs. coarse fractal detail |
| `max_iter` | Increase with zoom (required for detail at deep zooms) | Finer boundary structure, more color bands |
| `hue_offset` | Rotate the palette mapping | Color character shifts independently of structure |
| `c` (Julia set) | Drift through Julia parameter space | Radically different fractal shapes from a single algorithm; some `c` values produce connected sets, others produce dust |

**Why this is interesting as source material:** The fractal's self-similar structure creates a distinctive interaction with superpixel segmentation. At low polygon counts, the segmentation captures the large-scale spiral/filament structure. At high polygon counts, it begins to resolve the boundary detail. The polygon decomposition adds a second layer of geometric structure over the fractal's own geometry — each is geometric, but from different mathematical families. The result is unpredictable in a way that real-world video sources are not.

**Julia sets as a second source:** The same escape-time algorithm with a fixed `c` parameter instead of iterating from `z₀ = 0` produces Julia sets. The `c` parameter is a 2D value (real + imaginary); drifting through Julia parameter space produces a continuous family of fractal shapes. Some regions of `c`-space produce connected sets (organic, flowing), others produce Cantor-dust disconnected sets (scattered, pointillist). The drift engine could navigate `c`-space as a two-dimensional drift, producing source material that changes character — connected ↔ disconnected — over time.

**Implementation path:** Python/numpy port of the escape-time algorithm (vectorized over the full pixel grid, not per-pixel iteration). The Go reference uses goroutines for parallelism; the numpy version uses vectorized array operations instead. At 480p with 500 max iterations, a numpy Mandelbrot is ~50–200ms per frame depending on the region — feasible as a non-real-time source for the streaming channel, but likely too slow for 30fps live use without GPU compute (see below).

**GPU acceleration path (future):** The escape-time algorithm is embarrassingly parallel and maps trivially to a fragment shader — each pixel is independent. A GLSL implementation would run at real-time framerates at any resolution. This is a Phase 4+ consideration; the CPU numpy version is sufficient for prototyping and for the streaming channel (which doesn't require real-time).

## F2. Fractal Fill Style in the Workbench

The workbench's ARCHITECTURE.md lists planned fill styles: flat color, gradient, noise-textured (Perlin), stipple, hatching. A **fractal fill** adds a mathematically rich option: each polygon is filled with a slice of a Mandelbrot or Julia set, sampled from the region of the complex plane corresponding to the polygon's bounding box.

**How it works:**
1. Pipeline Stages 0–2 run as normal (segmentation → polygon extraction → color remapping)
2. Stage 3 receives polygons with assigned palette colors
3. For each polygon, map its bounding box to a region of the complex plane
4. Run the escape-time algorithm within that region
5. Map iteration counts through the polygon's assigned palette color (the fractal takes on the palette's character)
6. Clip to the polygon boundary

**Design parameters:**
- `fractal_zoom` — how much fractal detail is visible within each polygon (low = large-scale structure, high = fine boundary detail)
- `fractal_type` — Mandelbrot vs. Julia (with `c` parameter)
- `fractal_contrast` — how much the fractal fill varies from the polygon's base color (0 = flat color, 1 = full fractal)
- `fractal_alignment` — whether all polygons share the same complex-plane region (coherent fractal visible across the full image) or each polygon gets an independent region (mosaic of fractal fragments)

**Aesthetic character:** At low fractal contrast, this produces subtle texture within each polygon — like the noise-textured Perlin fill but with self-similar structure instead of stochastic noise. At high contrast with coherent alignment, the fractal structure reads through the polygon grid, producing a layered effect: geometric abstraction on top, fractal underneath. At high contrast with independent alignment, each polygon becomes a window into a different fractal view — a mosaic of infinite detail.

**Interaction with palette system:** The fractal fill inherits the polygon's palette color assignment. The escape-time value modulates lightness within the polygon's OKLCH color — high iteration regions are lighter/darker, low iteration regions closer to the base color. This means a Feininger-palette image with fractal fill produces fractals in Feininger's muted blue-ochre character; a Rothko-palette image produces fractals in deep reds and maroons. The palette constrains the fractal's color; the fractal provides the texture.

## F3. OKLCH Palette Fractal Renderer

The `joweich/fractals` reference uses HSL for coloring — hue mapped from escape time, saturation fixed at 1.0, lightness at 0.5 (or lightness-only for grayscale). This produces the classic rainbow Mandelbrot. Replacing HSL with OKLCH and the project's named palette system produces **art-historically-informed fractals**.

**Coloring algorithm:**

The reference implementation maps normalized escape time `t ∈ [0, 1]` to HSL hue. The OKLCH replacement:

1. Compute smooth normalized iteration count `t` (same algorithm as reference: `t = (iterations + 1 - log(log(magnitude)) / log(2)) / max_iter`)
2. Map `t` through a named palette using one of:
   - **Cosine palette** — `palette(t) = a + b·cos(2π·(c·t + d))` with the preset's `(a, b, c, d)` vector, evaluated in OKLCH space. Produces smooth, non-banding gradients. This is the preferred method (see Perpetual Transformer doc, Generative Palette section).
   - **Discrete palette lookup** — sample the named palette's color list, using `t` as an index with OKLCH interpolation between adjacent colors. Simpler but can produce visible banding at low iteration counts.
3. Apply chroma compression (FR-4) to the result — the same threshold/ratio/ceiling controls work on fractal output

**Named palette character on fractals:**

| Palette | Fractal character |
|---------|------------------|
| Feininger | Muted atmospheric blues and ochres; fractal boundaries dissolve into fog |
| Picasso Blue | Deep monochromatic blues; fractal reads as deep-sea or nocturnal |
| Midcentury Modern | Warm earth tones; fractal feels like geological cross-section |
| Van Gogh | High-contrast luminous yellows against deep blues; fractal boundaries glow |
| Rothko | Deep reds and maroons; fractal becomes volcanic, dense, weighted |
| Soviet Poster (planned) | High-contrast warm/neutral; fractal reads as propaganda graphic |
| Woodcut (planned) | Pure B&W; fractal becomes high-contrast print, stark boundary detail |

**Inside-set coloring:** The reference paints the interior (points that never escape) as solid black. With the palette system, the interior can be the palette's darkest color, or the palette's characteristic "anchor" color (Rothko's warm black `#1A1210`, Feininger's deep blue-black `#2C3E50`). This is a small detail but it ties the fractal's aesthetic to the palette's identity.

**Implementation:** Python/numpy port of `runMandelbrot()` (vectorized), `getColorFromMandelbrot()` replaced with OKLCH palette mapping via existing `color_science.py` functions, anti-aliasing via multi-sample averaging in linear sRGB (same approach as reference's `linear.go`, already equivalent to the workbench's sRGB transfer function implementation).

## F4. Common Foundation — Python Mandelbrot Module

All three integration paths share a `mandelbrot.py` module:

```python
def mandelbrot(
    width: int, height: int,
    x_center: float, y_center: float, zoom: float,
    max_iter: int = 500,
    samples: int = 1,
) -> np.ndarray:
    """Compute escape-time array for a Mandelbrot region.
    Returns (H×W) float64 array of normalized iteration counts [0, 1].
    NaN for points inside the set (never escaped)."""

def julia(
    width: int, height: int,
    c: complex,
    x_center: float = 0.0, y_center: float = 0.0, zoom: float = 1.0,
    max_iter: int = 500,
    samples: int = 1,
) -> np.ndarray:
    """Compute escape-time array for a Julia set with parameter c.
    Same return format as mandelbrot()."""

def colorize(
    escape_times: np.ndarray,
    palette_rgb: np.ndarray,
    inside_color: tuple[float, float, float] = (0.0, 0.0, 0.0),
    method: str = "cosine",  # "cosine" | "discrete"
) -> np.ndarray:
    """Map escape-time array to RGB image using palette.
    Returns (H×W×3) float64 [0, 1] RGB array."""

# Curated locations from the reference (subset)
LOCATIONS: list[dict] = [
    {"x_center": -0.7463, "y_center": 0.1102, "zoom": 200},
    {"x_center": -0.7453, "y_center": 0.1127, "zoom": 1538.46},
    # ... selected interesting locations from fractals-ref/locations.json
]
```

**No UI dependencies.** Like `pipeline.py`, `color_science.py`, and `palettes.py`, this module is pure computation — usable standalone, in the workbench, and in the Perpetual Transformer applications.

**Reference cross-links:**
- Go escape-time implementation: `../fractals-ref/mandelbrot.go` — `runMandelbrot()` (40 lines)
- Go smooth coloring: `../fractals-ref/mandelbrot.go` — `getColorFromMandelbrot()` (normalized iteration count formula)
- Go anti-aliasing: `../fractals-ref/main.go` — `getColorForPixel()` (multi-sample averaging)
- Go linear sRGB mixing: `../fractals-ref/linear.go` — LUT-based sRGB↔linear conversion
- 63 curated zoom locations: `../fractals-ref/locations.json`
- OKLCH color science: `workbench/color_science.py` — `srgb_to_oklab()`, `oklab_to_oklch()`, `compress_chroma()`
- Named palettes: `workbench/palettes.py` — `get_palette()`
- Cosine palette technique: Inigo Quilez, documented in [perpetual-transformer.md](perpetual-transformer.md) Generative Palette section

# Glossary

| Term | Definition |
| --- | --- |
| Polygon | Geometric shape with straight sides. Building block of the abstracted image — each segmented region becomes one filled polygon. |
| Segmentation | CV process of dividing an image into distinct regions based on color/value similarity. Produces superpixels. |
| Superpixel | Group of adjacent pixels similar in color/brightness, treated as a single unit. |
| Palette | Collection of colors. Preset (curated) or custom (user-created). |
| Palette strength | How strongly original colors are pulled toward palette colors. 0% = no remapping, 100% = full stylization. |
| Chroma | Perceived colorfulness in OKLCH space (C channel). Perceptually uniform. Distinct from HSL saturation. |
| OKLAB/OKLCH | Perceptually uniform color spaces by Björn Ottosson (2020). OKLAB for distance; OKLCH for intuitive manipulation. |
| Temporal coherence | Consistency of polygons across video frames. High coherence = stable, less flicker. |
| Dithering | Intentional randomness in color assignment, creating texture in limited color modes. |
| Quantization | Reduction to discrete values. Color quantization = limiting continuous color to a finite palette. |
| Douglas-Peucker | Algorithm for simplifying polygon contours by removing vertices within a tolerance (epsilon). Controls polygon vertex count. |
| SLIC | Simple Linear Iterative Clustering — superpixel segmentation algorithm. Fast, organic, regular shapes. |
| Felzenszwalb | Graph-based image segmentation algorithm. Slower than SLIC, more edge-aware and content-sensitive. |
| Fragment shader | GPU program that runs once per pixel, outputting a color. Used for polygon rendering, chroma compression, and post-processing passes in this app. |
| Post-processing pass | A fragment shader applied to the already-rendered image as a final step. Used for chroma compression, texture/grain, edge effects. |
