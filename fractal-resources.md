# Fractal Resources

**Survey of fractal implementation references with applicability analysis for the Lyonel project**

*Companion document to [spec.md](spec.md) Fractal Integration section (§F1–F4) and [shader-resources.md](shader-resources.md)*

Local clones of all repositories are at `../fractals-ref/`, `../fractal-ref-bellini/`, etc.

---

## Resource Index (ordered by applicability)

| # | Repository | Fractal Family | Language | Key Value to Lyonel |
|---|-----------|---------------|----------|-------------------|
| 1 | [davidsvy/color-stealing](#1-color-stealing) | IFS + Color Stealing | Python/numpy | Color Stealing algorithm; best IFS sampling; mutation for drift |
| 2 | [joweich/fractals](#2-joweichfractals) | Mandelbrot (escape-time) | Go | Smooth coloring, linear sRGB AA, 63 curated locations |
| 3 | [HackerPoet/PySpace](#3-pyspace) | 3D distance-field fractals | Python→GLSL | Fold composition pattern; Python→GLSL codegen; 8 curated 3D fractals |
| 4 | [FractalDB](#4-fractaldb) | IFS (Iterated Function System) | Python | IFS renderer; 1,000 pre-computed fractal categories |
| 5 | [jonnyhyman/Chaos](#5-chaos) | Mandelbrot + bifurcation | Python/numba | 3D "triplebrot" connecting Mandelbrot to bifurcation diagram |
| 6 | [danilobellini/fractal](#6-danilobellinifractal) | Mandelbrot + Julia | Python | Clean Mandelbrot/Julia factoring; curated Julia `c` values |
| 7 | [gboeing/pynamical](#7-pynamical) | Dynamical systems / bifurcation | Python/numba | Chaotic dynamics as drift engine alternative |

---

<a id="1-color-stealing"></a>
## 1. davidsvy/color-stealing

**Repository:** [github.com/davidsvy/color-stealing](https://github.com/davidsvy/color-stealing) — MIT license
**Local clone:** `../colorstealing-ref/`
**What it is:** Python implementation of Michael Barnsley's Color Stealing algorithm (2003). Constructs IFS fractals and maps color patterns from a source photograph onto the fractal's structure. Also includes a simplified Fractal Flame renderer and 47 curated IFS templates.

### High Applicability

**Color Stealing algorithm — a new color mode for Lyonel.** This is the most directly relevant algorithm in the entire survey. Color Stealing runs two IFS systems in parallel using the same random function selection: IFS₁ determines *where* each point lands on the fractal, IFS₂ determines *where* to sample color from a source image. The fractal inherits the source's spatial color patterns, reorganized through self-similar geometry. This is structurally parallel to what Lyonel does — taking source material and remapping its colors through a geometric structure — but via fractal geometry instead of superpixel polygons.

Integration path: use a source photograph (or a named palette rendered as an OKLCH gradient image) as the color donor and an IFS fractal as the structural organizer. A Feininger palette gradient color-stolen onto a fern fractal produces a fern in muted blues and ochres. This would be a fifth color mode for the workbench alongside Full Palette, Two-Color, Three-Color, and B&W Values.

**IFS sampling via SVD decomposition — best-in-catalogue.** The `sample_ifs()` function constructs random IFS systems using `w = R_θ · Σ · R_φ · D` (rotation × singular values × rotation × sign-flip). This produces visually interesting, convergent fractals far more reliably than naive random parameter sampling. FractalDB (#4) solves this with brute-force search + filling-rate filtering; this solves it by construction. Should be adopted as the standard IFS generation method for Lyonel's planned `ifs.py` module.

**IFS mutation for drift.** `mutate_ifs()` applies small perturbations — either Gaussian noise on a subset of parameters, or a single parameter replacement. This is exactly the IFS drift mechanism the Perpetual Transformer needs: periodic small mutations produce smooth morphing between fractal shapes over time.

**Fractal Flame rendering.** Density-based coloring with log-density alpha and gamma correction. More sophisticated than raw point plotting — dense regions glow, sparse regions fade. Supersampling + downsampling anti-aliasing.

**Key files:**
- `src/ifs.py` — `sample_ifs()`, `mutate_ifs()`, IFS I/O
- `src/chaos_game.py` — `binary_fractal()`, `color_steal()`, `fractal_flame()`
- `templates/ifs/` — 47 curated IFS parameter sets + fern + triangle

---

<a id="2-joweichfractals"></a>
## 2. joweich/fractals

**Repository:** [github.com/joweich/fractals](https://github.com/joweich/fractals) — Go
**Local clone:** `../fractals-ref/`
**What it is:** Mandelbrot set renderer in Go with goroutine parallelism, smooth coloring (normalized iteration count), random-sample anti-aliasing, linear sRGB color mixing, and 63 curated zoom locations across the complex plane. Featured in Golang Weekly #464.

### High Applicability

**Smooth coloring algorithm.** The normalized iteration count formula `smooth = (iterations + 1 - log(log(magnitude)) / log(2)) / max_iter` eliminates the visible banding that integer iteration counts produce. This is essential for Lyonel's OKLCH palette mapping (spec §F3) — smooth `t ∈ [0, 1]` values map cleanly through cosine palettes without stairstepping. The Bellini reference (#6) lacks this; it returns raw integers.

**Linear sRGB color mixing for anti-aliasing.** `linear.go` provides LUT-based sRGB→linear and linear→sRGB conversion for correct multi-sample averaging. Averaging in sRGB space (the naive approach) produces incorrect, darker midpoints. Lyonel's `color_science.py` already implements the sRGB transfer function; the principle carries directly to any fractal anti-aliasing.

**63 curated zoom locations.** `locations.json` contains 63 (x_center, y_center, zoom) coordinates spanning zoom levels from 1 to 54 trillion. These are pre-scouted, visually interesting regions of the Mandelbrot set — a ready-made library for the drift engine to navigate between. Zoom levels above ~10⁶ require increasing `max_iter` to resolve boundary detail; the location list implicitly encodes this relationship.

**Row-based parallelism pattern.** One goroutine per CPU core, rows distributed via channel. Confirms that row-level work distribution is the natural split for escape-time computation — the same pattern applies to numpy vectorization (process all pixels in a row simultaneously) or numba parallelization (prange over rows).

**Key files:**
- `mandelbrot.go` — `runMandelbrot()`, `getColorFromMandelbrot()` (smooth coloring)
- `linear.go` — sRGB↔linear LUT conversion
- `locations.json` — 63 curated complex-plane coordinates
- `main.go` — anti-aliasing via multi-sample averaging, row parallelism

---

<a id="3-pyspace"></a>
## 3. HackerPoet/PySpace

**Repository:** [github.com/HackerPoet/PySpace](https://github.com/HackerPoet/PySpace) — Python + GLSL
**Local clone:** `../pyspace-ref/`
**What it is:** A 3D fractal ray marcher by CodeParade. Define fractals in Python by composing space-folding operations and distance estimator primitives; the system generates a GLSL fragment shader and renders in real-time via ray marching with Pygame/OpenGL. Includes 8 curated 3D fractal definitions and a full camera system with recording/playback.

### High Applicability

**Fold composition architecture — reusable design pattern.** Fractals are built by chaining operations on an `Object`: `FoldAbs`, `FoldMenger`, `FoldSierpinski`, `FoldBox`, `FoldSphere`, `FoldRotateX/Y/Z`, `FoldRepeatX/Y/Z`, `FoldScaleTranslate`, then terminated with a distance estimator primitive (`Sphere`, `Box`, `Tetrahedron`). Each operation has a Python `.fold()` method for CPU evaluation and a `.glsl()` method for GPU code generation. This compositional pattern is directly applicable to Lyonel's planned GPU rendering path — Python classes that emit GLSL code.

**3D fractal source material for the Perpetual Transformer.** A 3D ray-marched fractal fly-through produces lit, shadowed, perspective imagery that the segmentation→palette→render pipeline would transform. This is qualitatively richer than 2D Mandelbrot as source material. The drift engine controls camera position/orientation (automated fly-through) and the 6 real-time `keyvars` parameters (fold angles, scales, translations). The 8 curated fractals (Mandelbox, Menger sponge, Sierpinski tetrahedron, tree planet, etc.) are a ready-made library.

**Orbit trap coloring → OKLCH integration path.** Coloring uses orbit traps — as folds are applied, an orbit vector accumulates (`OrbitMin`, `OrbitMax`, `OrbitSum`) and becomes the surface RGB color. These orbit values could be remapped through Lyonel's OKLCH palette system instead of being used as raw RGB, giving 3D fractals the same art-historical palette character as the rest of the project.

**30+ camera parameters as drift targets.** Ambient occlusion strength, shadow darkness/sharpness, exposure, glow color, fog, vignette, specular highlights, depth of field, reflection level — all continuous values suitable for the drift engine. A 3D fractal source with drifting render parameters produces slowly evolving visual style alongside slowly evolving viewpoint and structure.

### Medium Applicability

**Video recording system.** Camera path recording (save to .npy) and playback (load + interpolate + render frames to PNG) with ffmpeg encoding. A reference for the Perpetual Transformer's output module (frame recording → video).

**Key files:**
- `pyspace/fold.py` — 14 fold operations, each with `.fold()` + `.glsl()`
- `pyspace/geo.py` — distance estimator primitives (Sphere, Box, Tetrahedron, etc.)
- `pyspace/object.py` — `Object.compiled()` generates complete GLSL distance estimator
- `pyspace/coloring.py` — orbit trap accumulators
- `pyspace/camera.py` — 30+ rendering parameters with documented ranges
- `pyspace/frag.glsl` — ray marching shader with lighting, shadows, AO, reflections
- `ray_marcher_demo.py` — 8 curated fractal definitions

---

<a id="4-fractaldb"></a>
## 4. hirokatsukataoka16/FractalDB-Pretrained-ResNet-PyTorch

**Repository:** [github.com/hirokatsukataoka16/FractalDB-Pretrained-ResNet-PyTorch](https://github.com/hirokatsukataoka16/FractalDB-Pretrained-ResNet-PyTorch)
**Local clone:** `../fractaldb-ref/`
**What it is:** Academic project (ACCV 2020 Best Paper Honorable Mention, IJCV 2022) that generates IFS fractal images for pre-training image classifiers without natural photographs. The fractal generation and rendering code is relevant; the CNN training pipeline is not.

### High Applicability

**IFS renderer with iteration-based point plotting.** `fractal_renderer/ifs_function.py` implements the standard IFS chaos game: iterate `x' = a·x + b·y + e`, `y' = c·x + d·y + f` with probabilistic function selection, 100K iterations, plot each point. Rendering modes: single-pixel points (gray or HSI-colored) and 3×3 random-mask patches (gray or colored). Simple and directly portable, though needs numpy vectorization for performance.

**1,000 pre-computed IFS parameter categories.** `data/csv_rate0.2_category1000/` contains 40 directories of CSV parameter sets, each defining an IFS with 2–7 affine transforms. Generated by random search with a 20% filling-rate threshold. These are ready-made, visually-validated fractal shapes — a large library for the Perpetual Transformer's source module or the workbench's fill style options.

**IFS parameter space diversity via weight perturbation.** 8 weight CSV files (`fractal_renderer/weights/`) scale the `a–f` parameters by factors from 0.0125 to 0.5, producing variations of each base fractal. This is a coarser drift mechanism than color-stealing's `mutate_ifs()` but demonstrates that small multiplicative perturbations produce coherent shape variations.

### Medium Applicability

**Random IFS category search.** `param_search/ifs_search.py` generates random IFS parameters and filters by filling rate — keeps fractals that fill ≥20% of the image, discards degenerate (empty or divergent) ones. A brute-force approach superseded by color-stealing's `sample_ifs()` SVD method, but useful as a validation reference.

**Key files:**
- `fractal_renderer/ifs_function.py` — IFS iteration + rendering (point and patch modes)
- `fractal_renderer/make_fractaldb.py` — batch generation with weight perturbation
- `param_search/ifs_search.py` — random IFS search with filling-rate filter
- `data/csv_rate0.2_category1000/` — 1,000 IFS parameter sets

---

<a id="5-chaos"></a>
## 5. jonnyhyman/Chaos

**Repository:** [github.com/jonnyhyman/Chaos](https://github.com/jonnyhyman/Chaos) — MIT license
**Local clone:** `../chaos-ref/`
**What it is:** The code behind [Veritasium's chaos theory video](https://www.youtube.com/watch?v=ovJcsL7vyrk) (195M views). Three Python scripts visualizing the connection between the logistic map, bifurcation diagrams, and the Mandelbrot set. The centerpiece is a 3D volumetric rendering showing they are the same mathematical object viewed from different angles.

### High Applicability

**The "triplebrot" — 3D Mandelbrot/bifurcation volume as source material.** `make_triplebrot()` generates a 3D dataset where X,Y = complex plane (Mandelbrot set) and Z = real part of z iterations (bifurcation diagram). Rotating the camera around this volume morphs continuously between two well-known fractal forms. As a Perpetual Transformer source with drift-controlled camera angle, this produces footage that looks like a Mandelbrot set gradually revealing that it's a bifurcation diagram, and back. No other source in the catalogue has this shape-shifting character. Generated at 1000³ voxels with 16× oversampling using numba parallel JIT.

**Numba-parallelized Mandelbrot as performance reference.** `make_mandelbrot()` uses `@njit(cache=True, parallel=True)` with `prange` — an alternative to numpy vectorization for the escape-time loop. Per-pixel numba JIT is faster than numpy vectorization for complex branching logic (the escape condition varies per pixel), at the cost of a numba dependency. Worth benchmarking against numpy for Lyonel's `mandelbrot.py`.

### Medium Applicability

**PyQt5 interactive explorer validates workbench architecture.** `logistic_interactive.py` is a Qt app with parameter sliders, multiple synchronized visualization panels, and animation timer — structurally similar to Lyonel's workbench. Uses the same `blockSignals(True/False)` pattern documented in Lyonel's DEVPLAN gotchas. Confirms the workbench's architectural choices.

**Vispy volume rendering with custom GLSL.** The triplebrot viewer overrides Vispy's translucent volume shader — a reference for Python-driven GLSL customization relevant to Lyonel's Phase 4 GPU path.

**Camera keyframe animation.** Smooth cosine-eased interpolation between camera keyframes — reusable for automated fly-throughs in the Perpetual Transformer.

**Key files:**
- `logistic_mandelbrot.py` — `make_triplebrot()`, `make_mandelbrot()`, Vispy volume renderer, camera animation
- `logistic_interactive.py` — PyQt5 interactive logistic map explorer

---

<a id="6-danilobellinifractal"></a>
## 6. danilobellini/fractal

**Repository:** [github.com/danilobellini/fractal](https://github.com/danilobellini/fractal) — MIT license
**Local clone:** `../fractal-ref-bellini/`
**What it is:** Pure Python Mandelbrot/Julia renderer with multiprocessing parallelism and matplotlib colormap output. Single-file implementation with test suite.

### High Applicability

**Clean Mandelbrot/Julia factoring.** The shared core `cqp(c) = lambda z: z² + c` is used by both models — Mandelbrot iterates `z₀ = 0` with `c = pixel`, Julia iterates `z₀ = pixel` with `c = constant`. `get_model()` dispatches cleanly. This factoring should be adopted in Lyonel's `mandelbrot.py`: one escape-time engine, two modes.

**Curated Julia `c` values.** The example images encode parameters in filenames, providing tested, visually-interesting Julia constants: `-0.644`, `-0.7 + 0.27015j` (classic spiral), `-0.7102 + 0.2698j`, `-0.77777 - 0.25j`, `-0.8 + 0.156j` (dendrite), `-1.037 + 0.17j`. These are starting points for the Julia source mode (spec §F1) and the Julia fill style (spec §F2).

### Medium Applicability

**Computation/coloring separation.** `generate_fractal()` returns a raw `(H×W)` array of integer iteration counts; coloring is delegated entirely to `pylab.imsave(cmap=...)`. This validates the architecture Lyonel's F4 module specifies — `mandelbrot()` returns raw escape times, `colorize()` applies OKLCH palettes separately.

**Image regression test pattern.** Tests regenerate each example image and compare pixel-by-pixel against stored references. Worth adopting for Lyonel's fractal module to validate correctness against known-good outputs.

**Key files:**
- `fractal.py` — `generate_fractal()`, `get_model()`, `cqp()`, `fractal_eta()`, multiprocessing
- `test_fractal.py` — pixel-exact image regression tests

---

<a id="7-pynamical"></a>
## 7. gboeing/pynamical

**Repository:** [github.com/gboeing/pynamical](https://github.com/gboeing/pynamical) — MIT license
**Local clone:** `../pynamical-ref/`
**What it is:** Python package for modeling discrete nonlinear dynamical systems — logistic map, cubic map, Singer map. Produces bifurcation diagrams, 2D/3D phase diagrams, and cobweb plots. Uses pandas, numpy, numba JIT, and matplotlib. Published in *Systems* journal (2016).

### Medium Applicability

**Chaotic dynamics as drift engine alternative.** The most interesting idea from this repo is *not* using it as a fractal renderer, but using chaotic maps to *drive* the Perpetual Transformer's parameter drift. Instead of simple random-target linear interpolation, drive parameter evolution with a logistic map at `r ≈ 3.8` (chaotic regime). This produces drift with periods of apparent stability (periodic orbits) punctuated by unpredictable transitions — more organic temporal character than the current drift design. The logistic map `x(t+1) = r·x·(1-x)` is a one-liner; the value is in the concept, not the code.

**Bifurcation diagrams and strange attractors as secondary source material.** `simulate()` sweeps a rate parameter and records system behavior — producing scatter-plot imagery with fractal structure. Less visually dense than Mandelbrot or IFS, but a third fractal family available for the Transformer's source module. The 3D phase diagrams (strange attractors) are more compelling — dense point-cloud shapes with complex internal structure.

**Key files:**
- `pynamical/pynamical.py` — `logistic_map()`, `cubic_map()`, `singer_map()`, `simulate()`, bifurcation/phase/cobweb plot functions

---

## Cross-Reference Summary

### By Lyonel integration path

**Spec §F1 — Fractal source for Perpetual Transformer:**
- Mandelbrot/Julia zoom: #2 (smooth coloring, locations), #6 (Julia `c` values)
- IFS point clouds: #1 (color stealing + mutation drift), #4 (1,000 categories)
- 3D ray-marched fractals: #3 (8 curated fold compositions)
- 3D Mandelbrot/bifurcation volume: #5 (triplebrot)
- Dynamical system attractors: #7 (bifurcation diagrams, phase plots)

**Spec §F2 — Fractal fill style in workbench:**
- Mandelbrot/Julia slice per polygon: #2 (smooth coloring), #6 (Julia `c` values)
- IFS point pattern per polygon: #1, #4
- Color-stolen fractal fill: #1 (source image colors mapped through fractal structure)

**Spec §F3 — OKLCH palette fractal renderer:**
- Escape-time → OKLCH mapping: #2 (smooth `t` values), #6 (Mandelbrot/Julia factoring)
- IFS → OKLCH mapping: #1 (color stealing from palette gradient images)
- Orbit trap → OKLCH mapping: #3 (3D fractal surface colors)

**Spec §F4 — Common `mandelbrot.py` / `ifs.py` modules:**
- Escape-time algorithm: #2 (smooth coloring reference), #6 (Mandelbrot/Julia factoring)
- IFS algorithm: #1 (`sample_ifs()` SVD method, `mutate_ifs()` drift), #4 (renderer, library)
- Anti-aliasing: #2 (linear sRGB multi-sample), #1 (Fractal Flame supersampling)

**Drift engine design:**
- IFS parameter morphing: #1 (`mutate_ifs()`), #4 (weight perturbation)
- Chaotic parameter dynamics: #7 (logistic map as drift driver)
- Camera/viewpoint drift: #3 (30+ driftable camera params), #5 (keyframe animation)

**GPU rendering path (Phase 4+):**
- Python→GLSL code generation: #3 (fold composition → shader)
- Volume rendering with custom GLSL: #5 (Vispy shader override)
