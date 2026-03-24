# Shader & Colour Resources — Project Reference

*Geometric Image Abstraction Filter · Perpetual Transformer · Living document*

---

## Quick Reference

| # | Repository | Type | Category | Relevance |
|---|-----------|------|----------|-----------|
| 1 | [ekzhang/graphics-workshop](#ekzhang-graphics-workshop) | Learning / Tutorial | Learning | Direct Learning Path |
| 2 | [lettier/3d-game-shaders-for-beginners](#lettier-3d-game-shaders-for-beginners) | Learning / Tutorial | Learning | Direct Learning — post-processing focus |
| 3 | [patriciogonzalezvivo/thebookofshaders](#patriciogonzalezvivo-thebookofshaders) | Learning / Reference | Learning | Primary Learning Resource |
| 4 | [stackgl/shader-school](#stackgl-shader-school) | Learning / Tutorial | Learning | Background Learning |
| 5 | [UnityCommunity/UnityLibrary](#unitycommunity-unitylibrary) | Reference / Inspiration | Reference | Inspiration Only |
| 6 | [UnityTechnologies/ShaderGraph_ExampleLibrary](#unitytechnologies-shadergraph-examplelibrary) | Reference / Inspiration | Reference | Not Relevant |
| 7 | [cdglabs/Shadershop](#cdglabs-shadershop) | Design Reference | Reference | Design / UX Inspiration |
| 8 | [crosire/reshade-shaders](#crosire-reshade-shaders) | Code Library | Reference | Reference — read & adapt (ecosystem > base repo) |
| 9 | [fylz1125/ShaderDemos](#fylz1125-shaderdemos) | Reference / Inspiration | Reference | Not Relevant |
| 10 | [gdquest-demos/godot-shaders](#gdquest-demos-godot-shaders) | Reference / Inspiration | Reference | Inspiration Only |
| 11 | [libretro/common-shaders](#libretro-common-shaders) | Reference / Code Library | Reference | Reference — adapt math |
| 12 | [libretro/glsl-shaders](#libretro-glsl-shaders) | Code Library | Reference | Direct Reference — read & adapt |
| 13 | [gka/palettes](#gka-palettes) | Colour Interpolation Tool | Reference | Reference — perceptually correct interpolation math |
| 14 | [johnkorzhuk/grabient](#johnkorzhuk-grabient) | Cosine Gradient Tool | Reference | Reference — cosine palette technique (key algorithm) |
| 15 | [jxnblk/palx](#jxnblk-palx) | Colour Toolkit Generator | Reference | Reference — contrast case / instructive difference |
| 16 | [gre/gl-react](#gre-gl-react) | Library | Library | Future / iOS |
| 17 | [paper-design/shaders](#paper-design-shaders) | Library (Web/npm) | Library | Inspiration Only |
| 18 | [twostraws/Inferno](#twostraws-inferno) | Code Library | Library | Future / iOS — Read for algorithms |
| 19 | [99designs/colorific](#99designs-colorific) | Colour Extraction Library | Library | Direct Use — image character extraction (Python/server) |
| 20 | [akfish/node-vibrant](#akfish-node-vibrant) | Colour Extraction Library | Library | Alternative to Color Thief — semantic vibrant/muted classification |
| 21 | [lokesh/color-thief](#lokesh-color-thief) | Colour Extraction Library | Library | Direct Use — image character extraction (browser) |
| 22 | [Gargaj/Bonzomatic](#gargaj-bonzomatic) | Development Tool | Tool | Tool — live performance / MIDI / streaming |
| 23 | [dfranx/SHADERed](#dfranx-shadered) | Development Tool | Tool | Primary Dev Tool — debugging & GUI |
| 24 | [patriciogonzalezvivo/glslViewer](#patriciogonzalezvivo-glslviewer) | Development Tool | Tool | Primary Dev Tool — use now |
| 25 | [shader-slang/slang](#shader-slang-slang) | Shader Language / Compiler | Tool | Future — cross-platform write-once |

---

## Learning Resources

### ekzhang/graphics-workshop

**URL:** https://github.com/ekzhang/graphics-workshop  
**Type:** Learning / Tutorial · **Category:** Learning · **Relevance:** Direct Learning Path

- 5 projects: Quilt Patterns → Procedural Landscapes → Rasterization → Stylised Rendering → Ray Tracing
- Modern tooling (Vite), auto-deploys to GitHub Pages
- Stylised rendering project: cel shading / posterisation = same math as B&W value modes (FR-3)
- Noise chapter: foundation for grain / paper texture post-processing passes
- Rasterisation chapter: explains texture() sampling — core of image filter pipeline

**Notes:** Recommended order for this project: projects 1 → 2 → 4. Projects 3 & 5 are lower priority for image filter work.

---

### lettier/3d-game-shaders-for-beginners

**URL:** https://github.com/lettier/3d-game-shaders-for-beginners  
**Type:** Learning / Tutorial · **Category:** Learning · **Relevance:** Direct Learning — post-processing focus

- 19.5k stars — step-by-step written guide, native GLSL .vert/.frag files, Panda3D glue (ignorable)
- Render To Texture: FBO chaining — practical implementation of spec post-processing pipeline
- Cel Shading: value posterisation — math for B&W value reduction (FR-3)
- Motion Blur: prev-frame blending — cheap temporal coherence approach (spec B1)
- Outlining: edge detection from rendered image — FR-5 edge control, Phase 4 shader edge pass
- Posterization: own section — exact math for FR-3 value quantisation
- Film Grain: spec A5 grain pass in GLSL with explanation
- LUT (Lookup Table): bake colour transforms into 3D texture → single lookup/pixel — mobile optimisation for FR-2 palette remapping
- Sharpen: kernel sharpening for edge enhancement (FR-5)
- Gamma Correction: essential for correct OKLAB linear-light pipeline
- Dilation, Chromatic Aberration, Pixelization: adjacent techniques

**Notes:** Covers post-processing territory the Book of Shaders leaves unfinished. The LUT section introduces a mobile-optimised architecture for palette remapping worth reading early. Highest directly-relevant learning resource after BoS.

---

### patriciogonzalezvivo/thebookofshaders

**URL:** https://github.com/patriciogonzalezvivo/thebookofshaders  
**Type:** Learning / Reference · **Category:** Learning · **Relevance:** Primary Learning Resource

- Ch 5 (Shaping Functions): smoothstep, step, mix — atoms of chroma compressor curve (FR-4)
- Ch 6 (Colors): colour spaces, mixing in GLSL — supplement with OKLAB material
- Ch 7 (Shapes): SDF-based procedural geometry — context for ornamental shaders reviewed
- Ch 9 (Patterns): fract/mod tiling — how infinite surfaces work
- Ch 11 (Noise): simplex/Perlin noise — foundation for paper texture, film grain (spec A5)
- Ch 12 (Cellular / Voronoi): mathematically related to superpixel segmentation output
- Image processing chapters (textures, filters, kernel convolutions): LISTED but unfinished

**Notes:** The canonical reference. Start here before everything else. Image processing chapters are incomplete — supplement with ekzhang workshop and libretro glsl-shaders for practical filter implementations.

---

### stackgl/shader-school

**URL:** https://github.com/stackgl/shader-school  
**Type:** Learning / Tutorial · **Category:** Learning · **Relevance:** Background Learning

- Self-grading workshopper (npm install, runs in browser)
- Covers GLSL types, fragment shader basics, varyings, textures, lighting
- Texture sampling chapter directly relevant to image filter work

**Notes:** Old (2014-era), may have npm dependency issues on current Node. Superseded by Book of Shaders for most purposes. Try installing; if it fights, skip.

---

## Reference Libraries

### UnityCommunity/UnityLibrary

**URL:** https://github.com/UnityCommunity/UnityLibrary  
**Type:** Reference / Inspiration · **Category:** Reference · **Relevance:** Inspiration Only

- Collection of Unity (ShaderLab/HLSL) scripts and shaders
- Cel shading, outline effects, colour grading, texture effects
- Math is identical to GLSL; syntax differs (float4 vs vec4, etc.)
- Unity Shader Graph: node-based visual editor — good for experimenting without code
- URP post-processing stack: bloom, colour grading, film grain — good conceptual references

**Notes:** NOT directly usable — Unity/HLSL ecosystem only. Use as inspiration shelf; adapt math to GLSL manually. Full Unity adoption would be a detour from the Android stack.

---

### UnityTechnologies/ShaderGraph_ExampleLibrary

**URL:** https://github.com/UnityTechnologies/ShaderGraph_ExampleLibrary  
**Type:** Reference / Inspiration · **Category:** Reference · **Relevance:** Not Relevant

- Official Unity Shader Graph example library (Unity 2018.3 / Lightweight RP)
- Shaders stored as proprietary .shadergraph JSON node graphs — not readable as code
- Content: mesh renderers, particles, procedural animations, triplanar grass, sprite effects
- No image processing, no post-processing filters relevant to this project

**Notes:** Effectively inaccessible without Unity editor. Dated (2018.3). Content irrelevant to image filter work. Lower value than UnityLibrary which at least has readable ShaderLab code.

---

### cdglabs/Shadershop

**URL:** https://github.com/cdglabs/Shadershop  
**Type:** Design Reference · **Category:** Reference · **Relevance:** Design / UX Inspiration

- Research prototype by Toby Schachman (Bret Victor's CDG Labs)
- Visual direct-manipulation shader function editor — manipulate mathematical curves spatially, see shader update in real time
- Live demo at cdglabs.org/Shadershop — worth 10 minutes
- Design reference for: chroma compressor curve (FR-4 threshold/ratio/ceiling as piecewise function), palette colour attraction strengths (FR-2)
- Shows what 'making mathematical parameters tangible' looks like as an interaction model

**Notes:** Abandoned, CoffeeScript build toolchain. Not buildable-upon. Value is the interaction model for parameter control UI design, not the code. Public domain (Unlicense).

---

### crosire/reshade-shaders

**URL:** https://github.com/crosire/reshade-shaders  
**Type:** Code Library · **Category:** Reference · **Relevance:** Reference — read & adapt (ecosystem > base repo)

- ReShade FX language (HLSL-based) — not portable directly, but readable
- Base repo: anti-aliasing, colour grading, film grain, chromatic aberration, saturation correction
- KEY: third-party ecosystem (EffectPackages.ini) contains more relevant work:
- – CShade (papadanku): cFlow (optical flow — spec B1 temporal coherence), cQuantize (colour quantization — FR-3 B&W modes), cChromaticity (spec FR-4 adjacent), cMotionStabilization, cThreshold, cBlur
- – Insane-Shaders: Halftone.fx (spec Phase 5 mode), BilateralComic.fx (bilateral filter + cel = stylized rendering), Oilify.fx (oil paint aesthetic reference)
- Posterize effect on nvidia branch: exact math for B&W value quantization (FR-3)
- ReShade FX compiles to GLSL/HLSL/SPIR-V — GLSL output readable as reference

**Notes:** HLSL/ReShade FX — requires translation to GLSL. Primary value is the ecosystem packages (CShade, Insane-Shaders) which cover several spec open problems in shader form. Worth fetching those two repos separately.

---

### fylz1125/ShaderDemos

**URL:** https://github.com/fylz1125/ShaderDemos  
**Type:** Reference / Inspiration · **Category:** Reference · **Relevance:** Not Relevant

- GLSL shader demos for Cocos Creator 2.x (Chinese mobile game engine)
- 67.5% GLSL — closer to OpenGL ES than Unity's ShaderLab, slightly more portable
- Tightly coupled to Cocos Creator's material/node system — not standalone
- README in Chinese; effect list not visible without browsing assets folder
- Game engine visual effects (sprites, UI) — not image processing

**Notes:** Cocos Creator's GLSL is more OpenGL ES-adjacent than Unity/Godot, so code is marginally more readable. But content is game-engine-specific and effect list unclear. Not worth investigating further.

---

### gdquest-demos/godot-shaders

**URL:** https://github.com/gdquest-demos/godot-shaders  
**Type:** Reference / Inspiration · **Category:** Reference · **Relevance:** Inspiration Only

- Written in GDShader (Godot's GLSL dialect) — not directly portable
- Screen shaders: Gaussian blur, inverted colours, pointillism, screen distortion
- Pointillism shader: breaks image into discrete sampled dots — visual cousin of polygon decomposition, worth reading the algorithm
- 2D palette swap: simplified colour remapping pipeline — useful reference for FR-2 palette remapping logic
- 2D outline: edge detection approach — context for FR-5 edge thickness control
- Currently mid-migration Godot 3 → Godot 4 (some shaders broken)

**Notes:** Same shelf as UnityLibrary — requires Godot engine to run, GDShader not portable to OpenGL ES. Less image-processing content than libretro repos. Pointillism and palette swap are the only items worth reading for this project.

---

### libretro/common-shaders

**URL:** https://github.com/libretro/common-shaders  
**Type:** Reference / Code Library · **Category:** Reference · **Relevance:** Reference — adapt math

- Written in Cg (deprecated) — use cg2glsl script or read as pseudocode
- dithering/: Bayer matrix, ordered dithering — directly maps to FR-3 dithering option
- blurs/: Gaussian, box, bilateral filter — bilateral preserves edges (useful for soft polygon edges)
- motionblur/: PREV frame uniform → cheap temporal coherence via frame blending (spec B1)
- waterpaint/: watercolour effect — adjacent to organic aesthetic goals
- misc/: sepia, vignette, film grain, colour grading curves
- .cgp multi-pass pipeline docs: clearest practical FBO chaining explanation available

**Notes:** Cg is dead — cannot use directly. Read for algorithms; translate math to GLSL. Superseded by libretro/glsl-shaders for actual code use.

---

### libretro/glsl-shaders

**URL:** https://github.com/libretro/glsl-shaders  
**Type:** Code Library · **Category:** Reference · **Relevance:** Direct Reference — read & adapt

- Native GLSL (91.5%), hand-converted from common-shaders
- dithering/: working GLSL Bayer dithering — adapt directly for FR-3
- film/: film grain GLSL — adapt directly for spec A5 grain pass
- cel/: cel/toon shading — value posterisation math = B&W mode (FR-3)
- motionblur/: previous-frame blending — prototype for temporal coherence (spec B1)
- blurs/ + sharpen/: for edge rendering pass (spec Phase 4)
- presets/: .glslp files show multi-pass FBO pipeline assembly in practice
- NEW vs common-shaders: adds cel/, film/, vhs/, procedural/, deblur/ folders

**Notes:** The primary shader code reference library. When building post-processing passes, look here first before writing from scratch. .glslp preset format mirrors the spec's post-processing pipeline architecture.

---

### gka/palettes

**URL:** https://github.com/gka/palettes  
**Type:** Colour Interpolation Tool · **Category:** Reference · **Relevance:** Reference — perceptually correct interpolation math

- Web tool (not library), built on chroma.js and Svelte by Gregor Aisch (chroma.js author)
- Problem: interpolating between anchor colors naively in RGB/HSL produces perceptually muddy midpoints (e.g. blue→yellow through green produces a dark mid)
- Solution: CIELAB lightness correction during Bezier interpolation — path bent to maintain straight line in perceptual lightness space
- Live at vis4.net/palettes — try it
- Parent library chroma.js is more actionable as a direct dependency (has CIELAB scale() mode)
- OKLCH is preferable to CIELAB for this project but chroma.js is more battle-tested

**Notes:** Directly relevant to palette drift transitions in the transformer: when the drift moves from Feininger toward Soviet Poster, the interpolation should be perceptually correct. Naive RGB lerp produces muddy midpoints. CIELAB correction (or OKLCH equivalent) maintains coherent intermediate states. Read the source as a reference for implementing OKLCH-correct interpolation in the drift engine.

---

### johnkorzhuk/grabient

**URL:** https://github.com/johnkorzhuk/grabient  
**Type:** Cosine Gradient Tool · **Category:** Reference · **Relevance:** Reference — cosine palette technique (key algorithm)

- Cosine gradient generator & palette finder, live at grabient.com
- Based on Inigo Quilez's cosine palette technique: palette(t, a, b, c, d) = a + b·cos(2π·(c·t + d))
- Four vec3 parameters map intuitively to character space: a=color center (L/hue bias), b=amplitude (chroma range), c=frequency (cycle count), d=phase (starting point)
- Actively developed, TypeScript, Cloudflare Workers backend
- License: FSL-1.1-ALv2 — usable for non-competing purposes; becomes Apache 2.0 after 2 years
- Cites thi-ng/cgg as co-inspiration alongside Quilez

**Notes:** The cosine palette technique is the key takeaway, not the app itself. Primary reference: iquilezles.org/articles/palettes/ (Quilez's original article). Relevant to: (1) palette drift transitions — cosine interpolation between named palette attractors is inherently smooth and avoids muddy midpoints; (2) audio-reactive source module — FFT bands map to the four parameter vectors to drive color generation. The four parameters can be mapped to the OKLCH character axes in the generative palette spec.

---

### jxnblk/palx

**URL:** https://github.com/jxnblk/palx  
**Type:** Colour Toolkit Generator · **Category:** Reference · **Relevance:** Reference — contrast case / instructive difference

- JS, archived Jan 2023, MIT
- Takes one seed color → full UI palette: 12 hues spread across spectrum + 10 luminance steps each + gray ramp
- Approach: hue-geometry based — distributes hues at fixed intervals around the wheel
- Produces a comprehensive toolkit (120+ colors) optimized for UI design
- Does NOT consider: character (L/C clustering), semantic meaning, emotional coherence

**Notes:** Instructive contrast case. Palx is the 'obvious' approach to palette generation: spread hues, vary lightness, done. The OKLCH character-first approach in the generative palette section produces something fundamentally different: fewer colors, tighter L/C clustering, more mood coherence, less coverage. Understanding why Palx works for UI but not for this project clarifies the design goals.

---

## Libraries

### gre/gl-react

**URL:** https://github.com/gre/gl-react  
**Type:** Library · **Category:** Library · **Relevance:** Future / iOS

- Wraps WebGL shaders as React components
- gl-react-dom (web), gl-react-expo / gl-react-native (iOS + Android via Expo)
- gl-react-headless (Node.js — offline frame rendering / video export)
- Uniforms become React props → real-time parameter control
- Texture loader supports images, video, canvas as sampler2D inputs

**Notes:** Last release 2022 — may have Expo dependency drift. Relevant if project pivots to React Native. Headless mode useful for batch export pipeline.

---

### paper-design/shaders

**URL:** https://github.com/paper-design/shaders  
**Type:** Library (Web/npm) · **Category:** Library · **Relevance:** Inspiration Only

- Zero-dependency WebGL canvas shaders packaged as npm / React components
- Designed as animated website backgrounds/textures — generative, not image-processing
- Effect types: mesh gradients, dot patterns, noise fields — all procedural, no texture input
- Mesh gradient algorithm: colour control points interpolated across a surface — more sophisticated version of palette builder concept (FR-2); worth filing as future direction
- Visual designer at shaders.paper.design for no-code experimentation

**Notes:** LICENSE: PolyForm Shield — NOT standard open source. Cannot use in tools competing with Paper/Paper Shaders. Wrong use case for this project (generative backgrounds vs. image processing). Low relevance.

---

### twostraws/Inferno

**URL:** https://github.com/twostraws/Inferno  
**Type:** Code Library · **Category:** Library · **Relevance:** Future / iOS — Read for algorithms

- Metal/MSL shaders for SwiftUI — iOS 17+ / macOS 14+ only
- MSL ≈ GLSL: half4→vec4, sample()→texture(), concept-for-concept identical
- Every shader has line-by-line English transliteration + algorithm explanation
- infrared: luminance→palette mapping = same math as 2-colour print mode (FR-3)
- emboss: kernel convolution → context for edge detection / outline rendering (FR-5)
- recolor: hue/sat replacement preserving luminance → palette remapping reference
- interlace: coordinate-modulo threshold pattern → dithering logic
- white-noise / rainbow-noise: two noise implementations for grain pass
- Transitions (pixellate, wind, swirl): UV distortion — same as spec's spatial warp comments

**Notes:** Cannot run on Android. Use as the most readable shader algorithm reference available — better commented than any other repo here. Primary resource if project expands to iOS.

---

### 99designs/colorific

**URL:** https://github.com/99designs/colorific  
**Type:** Colour Extraction Library · **Category:** Library · **Relevance:** Direct Use — image character extraction (Python/server)

- Python, archived May 2023, ISC license
- Two behaviors Color Thief lacks: (1) auto-strips background colors (near-black, near-white); (2) merges perceptually similar colors — output is more curated
- Designed for streaming batch mode via Unix pipes: find . -name '*.jpg' | colorific
- Output: major colors + detected background color per image, as hex strings
- Parallel processing mode (-p N) for batch characterization of large archives

**Notes:** Companion to Color Thief — use in Python/server contexts. Background stripping is the key advantage: returns the scene's meaningful hues, not the near-blacks and near-whites that dominate pixel counts. Streaming interface suits batch classification of source footage library before feeding the streaming channel. Supersedes tj/palette for all Python use.

---

### akfish/node-vibrant

**URL:** https://github.com/akfish/node-vibrant  
**Type:** Colour Extraction Library · **Category:** Library · **Relevance:** Alternative to Color Thief — semantic vibrant/muted classification

- JS/Node, browser + server, actively maintained, TypeScript
- Surfaces via react-palette (leonardokl/react-palette) but is the actual extraction engine
- Different algorithm from Color Thief median cut — separate quantization producing vibrant/muted semantic categories: vibrant, darkVibrant, lightVibrant, muted, darkMuted, lightMuted
- Semantic classification is built-in (not just dominant colors) — relevant when you want to know if a source frame is 'vivid' vs 'muted' rather than just what colors are in it
- Better TypeScript support than Color Thief

**Notes:** Consider as alternative to Color Thief for the image-source path in the generative palette when semantic color category (vibrant vs muted) is needed rather than just dominant color extraction. The vibrant/muted split maps more directly to the chroma axis in the OKLCH character space. Color Thief is simpler and more widely used; node-vibrant has more sophisticated output. Either works; node-vibrant output requires less post-processing to extract L/C character.

---

### lokesh/color-thief

**URL:** https://github.com/lokesh/color-thief  
**Type:** Colour Extraction Library · **Category:** Library · **Relevance:** Direct Use — image character extraction (browser)

- Pure JS, browser + Node, MIT, actively maintained (Oct 2024), 13.6k stars
- getColor(image) → dominant RGB; getPalette(image, n) → n dominant RGB colors
- Works directly on <canvas> element — native to the WebGL pipeline
- Algorithm: median cut in RGB space
- Key limitation: works in RGB, not perceptual space — overweights visually loud colors (bright greens, saturated reds) vs. scene mood
- Fix: convert output to OKLCH before character extraction; quantization in RGB, analysis in OKLCH

**Notes:** The image-source path in the generative palette: sample a video frame, extract dominant colors, convert to OKLCH, derive L/C character, feed to palette generator. Browser-native, zero dependencies. Use Color Thief in browser; use Colorific server-side (Python). Upgrade path: culori for OKLCH-native quantization if RGB proves too crude.

---

## Development Tools

### Gargaj/Bonzomatic

**URL:** https://github.com/Gargaj/Bonzomatic  
**Type:** Development Tool · **Category:** Tool · **Relevance:** Tool — live performance / MIDI / streaming

- Demoscene live-coding tool — transparent code editor overlaid on running GLSL shader
- Native MIDI → uniform: any MIDI CC number → named shader uniform — DJ deck knobs/faders = live shader parameters out of the box
- NDI streaming: shader → NDI → OBS → YouTube/stream (low latency)
- Audio FFT texture: mic or line-in → FFT → sampler2D (audio-reactive shaders)
- fftSmoothFactor + fftAmplification config for FFT behaviour
- postExitCmd: auto-backup shader on exit (timestamped copy script provided)

**Notes:** Complements glslViewer — different use cases. glslViewer for development (camera input, multi-pass). Bonzomatic for live performance (MIDI, NDI, audio reactive). MIDI integration with DJ deck is most directly interesting. Last release 2023.

---

### dfranx/SHADERed

**URL:** https://github.com/dfranx/SHADERed  
**Type:** Development Tool · **Category:** Tool · **Relevance:** Primary Dev Tool — debugging & GUI

- Full shader IDE: cross-platform, GLSL + HLSL, MIT, 4.7k stars
- Shader debugger: pause → click pixel → step line-by-line, watches, breakpoints, variable inspection — unique feature among all tools reviewed
- Frame analyzer: undefined behavior detection, per-pixel variable visualisation, global conditional breakpoints
- Render textures / multi-pass FBO with GUI — visual pipeline assembly
- Variable system with GUI sliders — prototype parameter UI before building app
- Texture import: load photo → apply filter shader → see result
- Audio file import, image sequence export → video encoding
- VS Code extension: write in VS Code, SHADERed picks up changes live
- ShadertoyImporter + Slang plugins
- Scoop (Windows) / Flatpak (Linux) install available

**Notes:** Pair with glslViewer: glslViewer for fast iteration with camera input, SHADERed for debugging and GUI-driven development. Per-pixel debugger is the killer feature — step through OKLAB chroma compression on a specific problem pixel. Last release 2021 but still functional.

---

### patriciogonzalezvivo/glslViewer

**URL:** https://github.com/patriciogonzalezvivo/glslViewer  
**Type:** Development Tool · **Category:** Tool · **Relevance:** Primary Dev Tool — use now

- Console-based GLSL sandbox: native OpenGL, macOS/Linux/Windows/Raspberry Pi
- Hot-reload on file save — edit in VS Code, see result instantly
- Live camera input: glslViewer filter.frag /dev/video0 (test image filter on webcam NOW)
- Image/video texture input: glslViewer filter.frag photo.jpg
- Screenshot export: glslViewer filter.frag photo.jpg -E screenshot,out.png
- Multi-pass via naming convention: add uniform sampler2D u_buffer0 → auto FBO pass
- Ping-pong buffers: u_doubleBuffer0 → temporal effects without manual FBO setup
- OSC support: control uniforms live from TouchOSC, MIDI, any OSC app over WiFi
- Shadertoy compatibility mode (Doug Moen integration)
- Raspberry Pi: minimal always-on shader hardware for installations

**Notes:** The missing development tool. Use this to prototype all post-processing passes (chroma compression, grain, dithering) against real photos before implementing in Android OpenGL ES. The camera input makes it the fastest possible path to testing image filter concepts.

---

### shader-slang/slang

**URL:** https://github.com/shader-slang/slang  
**Type:** Shader Language / Compiler · **Category:** Tool · **Relevance:** Future — cross-platform write-once

- Shading language + compiler: write once, compile to GLSL, HLSL, SPIR-V, Metal MSL, WGSL, CUDA, CPU
- HLSL-flavoured syntax with generics, interfaces, module system
- Automatic differentiation — differentiable shaders, slangtorch → PyTorch integration
- Included in Vulkan SDK since 1.3.296 — becoming infrastructure-level
- GLSL output preserves identifier names — readable translation of HLSL/ReShade shaders
- Slang plugin available for SHADERed

**Notes:** Not needed for current phases (GLSL directly on Android OpenGL ES). Becomes relevant if project expands to iOS (Metal), web (WGSL), or multi-platform. Auto-diff interesting for future palette/curve optimisation. Apache 2.0.