# Shader / Graphics Resources — Project Reference

*Geometric Image Abstraction Filter · Living document*
*Cross-references: [spec.md](spec.md) sections FR-1–FR-8, A1–A5, B1–B5*

---

## Quick Reference

| # | Name | Type | Relevance | Spec Sections |
|---|------|------|-----------|---------------|
| 1 | [gl-react](#1-gl-react) | Library | Future / iOS | Phase 5 |
| 2 | [shader-school](#2-shader-school) | Learning | Background | — |
| 3 | [graphics-workshop (ekzhang)](#3-graphics-workshop-ekzhang) | Learning | Direct | FR-3, A5 |
| 4 | [UnityLibrary](#4-unitylibrary) | Reference | Inspiration | — |
| 5 | [The Book of Shaders](#5-the-book-of-shaders) | Learning | ⭐ Primary | FR-4, A5 |
| 6 | [libretro / common-shaders](#6-libretro--common-shaders) | Reference | Adapt math | FR-3, B1 |
| 7 | [libretro / glsl-shaders](#7-libretro--glsl-shaders) | Reference | ⭐ Direct | FR-3, FR-5, A5, B1 |
| 8 | [Inferno (twostraws)](#8-inferno-twostraws) | Library | Future / iOS | FR-3, FR-5 |
| 9 | [glslViewer](#9-glslviewer) | Tool | ⭐ Primary | Phase 1, A2, A5 |
| 10 | [godot-shaders](#10-godot-shaders) | Reference | Inspiration | FR-2 |
| 11 | [paper-design/shaders](#11-paper-designshaders) | Library | Inspiration | FR-2 |
| 12 | [reshade-shaders](#12-reshade-shaders) | Reference | ⭐ Ecosystem | FR-3, FR-4, B1 |
| 13 | [Slang](#13-slang) | Compiler | Future | Phase 5 |
| 14 | [3d-game-shaders-for-beginners](#14-3d-game-shaders-for-beginners) | Learning | ⭐ Direct | FR-2, FR-3, FR-5, A2, A5 |
| 15 | [Shadershop](#15-shadershop) | Design Ref | UX Inspiration | FR-4 |
| 16 | [Bonzomatic](#16-bonzomatic) | Tool | Niche | — |
| 17 | [SHADERed](#17-shadered) | Tool | ⭐ Primary | A2, debugging |
| 18 | [OKLAB/OKLCH in GLSL](#18-oklaboklch-in-glsl) | Reference | ⭐ Core | FR-2, FR-4, A2, B4 |

---

## Post-Processing Pass Inventory

Maps every GPU post-processing pass from [spec.md](spec.md) to resources with reference implementations.

| Pass | Spec Section | Phase | Reference Resources |
|------|-------------|-------|-------------------|
| **OKLAB/OKLCH conversion** | A2, B4 | 2 | **#18** (core), #5 Ch.6 |
| **Palette remapping** | FR-2 | 2 | **#14** LUT section (prebaked 3D texture), #18 |
| **Chroma compression** | FR-4, A2 | 3 | **#18** (OKLCH), #5 Ch.5 (`smoothstep`/`mix`), #15 |
| **Value quantization** | FR-3 | 2 | **#14** Posterization, #7 `cel/`, #12 `cQuantize` |
| **Dithering** | FR-3 | 2–3 | **#7** `dithering/` (Bayer), #6 `dithering/`, #8 `interlace` |
| **Edge rendering** | FR-5, A3 | 4 | **#14** Outlining + Sharpen, #7 `sharpen/`, #8 `emboss` |
| **Paper/canvas texture** | A5 | 4 | **#5** Ch.11 (noise), #7 `film/`, #14 Film Grain |
| **Ink/color variation** | A5 | 4 | #5 Ch.11, #3 noise chapter |
| **Halftone simulation** | Phase 5 | 5 | #12 `Halftone.fx`, #10 pointillism |
| **Film/paper grain** | A5 | 4 | **#7** `film/`, #14 Film Grain, #8 `white-noise` |
| **Vignetting** | A5 | 4 | #6 `misc/`, #14 adjacent techniques |

### LUT Optimization Note

For palette remapping (FR-2), the spec describes OKLAB ΔE nearest-color per pixel at runtime. A mobile-optimized alternative: **prebake the palette mapping into a 3D LUT texture** when the user selects a palette. At runtime, remapping becomes a single `texture()` lookup per pixel — fast enough for 60fps. The LUT regenerates only when the palette changes. See resource #14's LUT section. Referenced in [spec.md](spec.md) under Color Remapping.

---

## Learning Resources

### 1. gl-react

**URL:** https://github.com/gre/gl-react
**Relevance:** Future / iOS · **Spec:** Phase 5

- Wraps WebGL shaders as React components
- `gl-react-dom` (web), `gl-react-expo` / `gl-react-native` (mobile)
- `gl-react-headless` (Node.js — offline rendering / video export)

**Notes:** Last release 2022. Relevant if project pivots to React Native.

---

### 2. shader-school

**URL:** https://github.com/stackgl/shader-school
**Relevance:** Background

- Self-grading workshopper covering GLSL basics, textures, lighting
- Texture sampling chapter relevant to image filter work

**Notes:** Old (2014). Superseded by Book of Shaders (#5).

---

### 3. graphics-workshop (ekzhang)

**URL:** https://github.com/ekzhang/graphics-workshop
**Relevance:** Direct · **Spec:** FR-3, A5

- Stylised rendering project: cel shading / posterisation = B&W value mode math (FR-3)
- Noise chapter: foundation for grain / paper texture passes (A5)
- Rasterisation chapter: `texture()` sampling — core of filter pipeline

**Recommended order:** projects 1 → 2 → 4. Skip 3 & 5.

---

### 5. The Book of Shaders

**URL:** https://github.com/patriciogonzalezvivo/thebookofshaders
**Relevance:** ⭐ Primary · **Spec:** FR-4, A5

- Ch 5: `smoothstep`, `step`, `mix` — atoms of chroma compressor curve (FR-4)
- Ch 6: colour spaces in GLSL — supplement with OKLAB (#18)
- Ch 11: simplex/Perlin noise — paper texture, film grain (A5)
- Ch 12: Voronoi — related to superpixel output; potential GPU Voronoi (Phase 4)
- Image processing chapters: **listed but unfinished**

**Notes:** The canonical reference. Start here. Supplement with #3 and #7 for image processing.

---

### 14. 3d-game-shaders-for-beginners

**URL:** https://github.com/lettier/3d-game-shaders-for-beginners
**Relevance:** ⭐ Direct · **Spec:** FR-2, FR-3, FR-5, A2, A5

19.5k stars. Native GLSL `.vert`/`.frag` files.

- **Render To Texture:** FBO chaining — multi-pass pipeline
- **Cel Shading / Posterization:** B&W value reduction math (FR-3)
- **Motion Blur:** prev-frame blending — cheap temporal coherence (B1)
- **Outlining + Sharpen:** edge detection and enhancement (FR-5)
- **Film Grain:** A5 grain pass in GLSL
- **LUT:** bake colour transforms into 3D texture → single `texture()` per pixel — **mobile optimisation for FR-2** (see LUT note above)
- **Gamma Correction:** essential for correct OKLAB linear-light pipeline

**Notes:** Covers post-processing territory BoS leaves unfinished. LUT section is architecture-level important.

---

## Reference Libraries

### 4. UnityLibrary

**URL:** https://github.com/UnityCommunity/UnityLibrary
**Relevance:** Inspiration

- Unity ShaderLab/HLSL — math identical to GLSL, syntax differs
- Cel shading, outline effects, colour grading references

**Notes:** NOT directly usable. Adapt math manually.

---

### 6. libretro / common-shaders

**URL:** https://github.com/libretro/common-shaders
**Relevance:** Adapt math · **Spec:** FR-3, B1

- Written in Cg (deprecated) — read as pseudocode
- `dithering/`: Bayer matrix → FR-3
- `motionblur/`: `PREV` frame uniform → temporal coherence (B1)
- `.cgp` multi-pass docs: clearest FBO chaining explanation available

**Notes:** Superseded by #7 for code. Value is algorithms and multi-pass docs.

---

### 7. libretro / glsl-shaders

**URL:** https://github.com/libretro/glsl-shaders
**Relevance:** ⭐ Direct · **Spec:** FR-3, FR-5, A5, B1

Native GLSL (91.5%), converted from #6.

- `dithering/`: Bayer GLSL → FR-3
- `film/`: film grain → A5
- `cel/`: posterisation = B&W mode (FR-3)
- `motionblur/`: frame blending → temporal coherence (B1)
- `blurs/` + `sharpen/`: edge rendering (Phase 4)
- `presets/`: `.glslp` multi-pass FBO assembly

**Notes:** Primary shader code reference. Look here first.

---

### 8. Inferno (twostraws)

**URL:** https://github.com/twostraws/Inferno
**Relevance:** Future / iOS · **Spec:** FR-3, FR-5, Phase 5

Metal/MSL for SwiftUI — iOS 17+ only.

- **Best-commented shader code in this collection** — line-by-line English
- `infrared`: luminance→palette = 2-colour print (FR-3)
- `emboss`: kernel convolution → edge detection (FR-5)
- `recolor`: hue/sat replacement → palette remapping reference
- `white-noise` / `rainbow-noise`: grain pass implementations

**Notes:** Cannot run on Android. Primary iOS resource (Phase 5). Readable regardless.

---

### 10. godot-shaders

**URL:** https://github.com/gdquest-demos/godot-shaders
**Relevance:** Inspiration · **Spec:** FR-2

- Pointillism shader: visual cousin of polygon decomposition
- 2D palette swap: simplified colour remapping (FR-2)

**Notes:** Only pointillism and palette swap worth reading.

---

### 11. paper-design/shaders

**URL:** https://github.com/paper-design/shaders
**Relevance:** Inspiration · **Spec:** FR-2

- Mesh gradient: colour control points interpolated across surface → palette builder concept (FR-2)

**Notes:** **PolyForm Shield** license — NOT open source. Inspiration only.

---

### 12. reshade-shaders

**URL:** https://github.com/crosire/reshade-shaders
**Relevance:** ⭐ Ecosystem · **Spec:** FR-3, FR-4, B1

ReShade FX (HLSL-based). Key value is **third-party ecosystem packages:**

- **CShade** (papadanku):
  - `cFlow` — optical flow → **B1 temporal coherence** (most relevant implementation in this collection)
  - `cQuantize` — colour quantization → FR-3
  - `cChromaticity` → adjacent to FR-4
- **Insane-Shaders**:
  - `Halftone.fx` → Phase 5
  - `BilateralComic.fx` — bilateral + cel = stylized rendering

**Notes:** Fetch CShade and Insane-Shaders repos separately. `cFlow` is the single most relevant temporal coherence reference.

---

## Development Tools

### 9. glslViewer

**URL:** https://github.com/patriciogonzalezvivo/glslViewer
**Relevance:** ⭐ Primary · **Spec:** Phase 1, A2, A5

- Console GLSL sandbox with hot-reload on save
- **Live camera:** `glslViewer filter.frag /dev/video0`
- Image texture: `glslViewer filter.frag photo.jpg`
- Screenshot: `glslViewer filter.frag photo.jpg -E screenshot,out.png`
- Multi-pass: `uniform sampler2D u_buffer0` → auto FBO
- Ping-pong: `u_doubleBuffer0` → temporal effects
- OSC support for external parameter control

**Notes:** Prototype all post-processing passes against real photos before Android implementation. Referenced in [spec.md](spec.md) Phase 1 as shader prototyping tool.

---

### 13. Slang

**URL:** https://github.com/shader-slang/slang
**Relevance:** Future · **Spec:** Phase 5

- Write once → compile to GLSL, HLSL, SPIR-V, Metal MSL, WGSL, CUDA
- Auto-differentiation for palette/curve optimization
- In Vulkan SDK since 1.3.296

**Notes:** Not needed now (GLSL on Android). Relevant for multi-platform (Phase 5). Apache 2.0.

---

### 15. Shadershop

**URL:** https://github.com/cdglabs/Shadershop
**Relevance:** UX Inspiration · **Spec:** FR-4

- Visual direct-manipulation shader function editor (Toby Schachman / CDG Labs)
- Design reference for chroma compressor curve (FR-4 threshold/ratio/ceiling)
- Shows "making mathematical parameters tangible" as interaction model

**Notes:** Abandoned. Value is the interaction model, not the code. Unlicense.

---

### 16. Bonzomatic

**URL:** https://github.com/Gargaj/Bonzomatic
**Relevance:** Niche

- Demoscene live-coding tool
- **MIDI → uniform:** hardware knobs = live shader parameters
- NDI streaming, audio FFT texture

**Notes:** Different use case from glslViewer. Bonzomatic for live performance; glslViewer for development.

---

### 17. SHADERed

**URL:** https://github.com/dfranx/SHADERed
**Relevance:** ⭐ Primary · **Spec:** A2, debugging

- Full shader IDE: GLSL + HLSL, MIT, 4.7k stars
- **Shader debugger:** click pixel → step line-by-line, watches, breakpoints — **unique feature**
- Frame analyzer: undefined behavior, per-pixel variable visualisation
- Multi-pass FBO with GUI, slider-based uniforms
- VS Code extension for live sync

**Notes:** Pair with glslViewer: glslViewer for camera iteration, SHADERed for debugging. Per-pixel debugger is the killer feature — step through OKLAB chroma compression on a problem pixel.

---

### 18. OKLAB/OKLCH in GLSL

**Relevance:** ⭐ Core · **Spec:** FR-2, FR-4, A2, B4

**NEW — fills critical gap.** Chroma compression (A2/FR-4) and palette remapping require RGB↔OKLAB↔OKLCH per-pixel in fragment shaders.

**Source:** Björn Ottosson, ["A perceptual color space for image processing"](https://bottosson.github.io/posts/oklab/) (2020). Reference C maps directly to GLSL.

```glsl
vec3 srgb_to_oklab(vec3 c) {
    vec3 lin = pow(c, vec3(2.2));
    vec3 lms = mat3(
        0.4122214708, 0.5363325363, 0.0514459929,
        0.2119034982, 0.6806995451, 0.1073969566,
        0.0883024619, 0.2817188376, 0.6299787005
    ) * lin;
    lms = pow(lms, vec3(1.0/3.0));
    return mat3(
        0.2104542553, 0.7936177850, -0.0040720468,
        1.9779984951, -2.4285922050, 0.4505937099,
        0.0259040371, 0.7827717662, -0.8086757660
    ) * lms;
}

vec3 oklab_to_oklch(vec3 lab) {
    return vec3(lab.x, length(lab.yz), atan(lab.z, lab.y));
}

vec3 oklch_to_oklab(vec3 lch) {
    return vec3(lch.x, lch.y * cos(lch.z), lch.y * sin(lch.z));
}

vec3 compress_chroma(vec3 lch, float threshold, float ratio, float ceiling) {
    float c = lch.y;
    if (c > threshold) c = threshold + (c - threshold) / ratio;
    c = min(c, ceiling);
    return vec3(lch.x, c, lch.z);
}
```

**Hue interpolation caveat (spec B4):** OKLCH hue is angular. Blending near 0°/360° (reds) requires shortest-path handling:

```glsl
float shortest_hue_delta(float from, float to) {
    float d = mod(to - from + PI, TAU) - PI;
    return d;
}
```

Without this, blending 350° → 10° goes 340° the wrong way instead of 20° through red.

**OpenGL ES 3.0 note:** The `pow(x, 1.0/3.0)` cube root may produce `NaN` for negative inputs on some mobile GPUs. Use `sign(x) * pow(abs(x), 1.0/3.0)` as a safe alternative. The LMS values from sRGB should always be positive, but clamping guards against out-of-gamut inputs.

---

## Platform Constraints — OpenGL ES 3.0

Not a specific resource, but a cross-cutting concern: every shader resource above targets desktop OpenGL or WebGL. The Android target is **OpenGL ES 3.0** (realistic floor for 2020+ devices). Key differences:

- **No geometry shaders** — edge rendering must use fragment shader techniques or GL_LINES, not geometry shader expansion
- **Precision qualifiers required** — `mediump`/`highp` matter on mobile; OKLAB matrix math needs `highp float`
- **Limited framebuffer formats** — multi-pass FBO chains may need `GL_RGBA16F` for HDR intermediate buffers; check device support
- **Texture size limits** — 3D LUT textures (for palette remapping) must fit within `GL_MAX_3D_TEXTURE_SIZE` (typically 256³ on ES 3.0)
- **No `gl_FragDepth` writes in ES 2.0** — not relevant here but worth noting if any reference code uses it

When adapting shader code from resources above, validate against ES 3.0 spec before assuming portability.
