# Perpetual Transformer — Concept Document

**Autonomous video transformation and generative visual system**

*v0.5 — companion idea to the Geometric Image Abstraction Filter spec*

---

## What This Is

A set of modular building blocks for transforming visual material — video, camera feed, still images — through geometric abstraction and autonomous aesthetic drift. The blocks can be wired together into several distinct applications, but the transformation and processing core is common to all of them.

The unifying aesthetic: real-world visual material — something happening somewhere — decomposed into geometric shapes, remapped through art-historically-informed color palettes, and driven by a parameter system that can be controlled manually, driven by sound, or left to drift on its own. The transformation is sufficiently abstract that the source is never the point; the relationship between source energy and transformed output is.

The primary experience is temporal. These are not filters you apply and move on from. They are things you leave running.

---

## Relationship to the Camera Filter Spec

The Geometric Image Abstraction Filter spec (v0.2) describes a mobile camera app: a user actively captures photos or video through a geometric abstraction filter, with deliberate control over parameters. The user is present. The tool serves them.

This is a different object. The operator sets it up and it runs. The transformation is partially autonomous. The experience is ambient rather than active. The primary aesthetic unit is time — what it looks like after ten minutes, not after ten seconds.

The two projects share a substantial technical core:

- The geometric decomposition pipeline (superpixel segmentation → polygon extraction → GPU render)
- The art-historically-informed palette system (Feininger, Soviet Poster, Midcentury Modern, etc.)
- The OKLCH chroma compression pass (FR-4 in the spec)
- The post-processing shader passes for texture and grain (spec section A5)
- The print-mode limited-color aesthetics (FR-3)

The camera filter spec describes one specific wiring of the shared modules: device camera as source, manual parameter control, Android deployment, capture as output. The applications described here wire the same modules differently. The module architecture is the common ground.

---

## The Module Architecture

The system decomposes into six independent modules. Each module has a defined interface; the applications below are different wirings of these modules.

### Source module
Produces frames of visual material on a continuous basis. Implementations:
- **Camera** — device camera via Camera2 API (Android) or `getUserMedia` (browser)
- **File** — local video file or image sequence
- **Stream** — HLS/DASH stream, with or without proxy depending on CORS
- **Audio-reactive generator** — produces synthetic visual frames driven by audio analysis rather than real-world video; see the music player application below
- **Programmatic** — any function that returns a pixel buffer per frame

- **Fractal generator** — Mandelbrot or Julia set escape-time renderer producing frames as the view drifts through the complex plane. Drift-controlled `x_center`, `y_center`, `zoom`, `max_iter`, and Julia `c` parameter. Self-similar structure at every scale creates distinctive interactions with the segmentation module. See [spec.md Fractal Integration §F1](spec.md#f1-fractal-source-for-the-perpetual-transformer) for full design notes and [../fractals-ref/](https://github.com/joweich/fractals) for Go reference implementation.

The source module's output is always a pixel buffer at a defined resolution and framerate. Downstream modules are source-agnostic.

### Segmentation module
Takes a pixel buffer, returns polygon data: a list of regions each with a boundary and an average color. Implementations:
- **SLIC** — fast, organic, regular shapes; primary real-time implementation
- **Felzenszwalb** — slower, edge-aware; high-quality capture mode
- **GPU approximation** — k-means or similar color-region clustering on the GPU; cheaper, lower quality, suitable for high-framerate or low-power contexts
- **Pass-through** — no segmentation; downstream modules receive a single full-frame "polygon" (used when the source is already abstract or when segmentation is disabled)

### Palette / color module
Holds the named palette definitions and the OKLAB/OKLCH color manipulation logic:
- Named palette definitions (Feininger, Soviet Poster, etc.) with color profiles *and* semantic/character profiles
- OKLAB nearest-color matching for polygon color assignment
- OKLCH chroma compression (FR-4 in the spec): threshold, ratio, ceiling
- Two-color, three-color, and B&W value quantization modes (FR-3 in the spec)
- Palette interpolation for drift transitions

This module has no rendering code. It takes polygon data and returns colored polygon data.

In the simplest wiring, this module selects from fixed named presets. In the generative wiring, a **Palette Generator** sits upstream and produces palette definitions dynamically from an input (text, audio, or image character). The named presets then function as attractors — the generator either produces a novel palette or snaps toward the nearest named preset depending on how strongly the input matches a known character profile. See the Generative Palette section below.

### Render module
Takes colored polygon data and produces a rendered frame via GPU:
- Polygon fill pass
- Edge pass (geometry or shader-based)
- Post-processing passes: dithering, grain, paper texture, halftone (spec section A5)
- Output: pixel buffer or direct display

### Parameter module
Holds the current value of all transformation parameters and manages how they change over time. This is the module that differs most between applications:
- **Manual** — parameters set by UI sliders or MIDI CC values; used in the camera filter and VJ tool
- **Drift** — parameters move autonomously toward randomly selected targets at independent rates; used in the streaming and web tool applications
- **Audio-driven** — parameters respond to FFT analysis of an audio source; used in the music player plugin
- **Text-driven** — parameters respond to semantic analysis of a text feed; used in the news/feed-driven streaming application; see the Text as Driver section below
- **Hybrid** — any combination of the above; e.g. drift with human nudge override, or text-driven with audio modulation on top

The parameter module exposes the same interface regardless of driver. Downstream modules see only current parameter values, not how they were set.

### Output module
Consumes rendered frames and delivers them somewhere:
- **Display** — direct to screen (browser canvas, Android SurfaceView)
- **Encode** — ffmpeg pipeline to HLS/RTMP for streaming
- **Capture** — save still frame or video segment to disk or gallery
- **NDI** — network video output to OBS or broadcast tools

---

## Applications

### 1. Streaming channel (24/7 autonomous)

**Wiring:** Curated source list → Segmentation → Palette/color → Render → Encode output

A server runs headlessly. A rotating list of curated public-domain sources (archive footage, Creative Commons video, NASA feeds, museum streams) feeds the segmentation pipeline. The parameter module runs in full drift mode. Output encodes continuously to HLS or RTMP and publishes to a stream endpoint.

The result is a 24/7 channel that exists without human intervention. It has a URL. It is always different from the last time you looked. The curated source list is its own creative work — choosing material knowing that its rhythm, pacing, and energy will persist through transformation even when its content is unrecognizable.

### 2. Web tool (paste a URL)

**Wiring:** URL/file/webcam source → Segmentation → Palette/color → Render → Display, with drift parameter module and minimal UI

A single HTML page. Paste a video URL, or drop a file, or click to use your webcam. Goes full-screen. The parameter module runs in drift mode. A thin hidden overlay (revealed on mouse movement) shows the current palette and a nudge control.

The nudge is the key interaction design choice: pressing it pushes all parameters toward new random targets simultaneously, accelerating the drift without directing it. You can hurry it along but can't specify where it goes.

**What is deliberately absent:** no parameter sliders, no palette picker, no save/export. Those belong to the camera filter.

### 3. Music player plugin (foobar2000 / audio-reactive)

**Wiring:** Audio-reactive generator → Segmentation (or pass-through) → Palette/color → Render → Display

A visualization plugin for a music player — foobar2000, VLC, or similar — that produces continuously transforming imagery driven by the playing audio. The source module generates synthetic visual material from the audio rather than capturing real-world video: FFT frequency bands drive color fields, amplitude drives spatial distortion, beat detection triggers occasional discontinuities (the equivalent of the autonomous drift's snap events).

This application may use the segmentation module lightly or not at all — the source is already abstract, and polygon decomposition of a synthetically generated color field produces a different aesthetic than decomposition of video. The palette module and render module do their full work: the imagery still has the named palette character, the chroma compression, the grain and texture passes. It looks like the other applications; it just has no real-world video underneath.

Parameters are driven by audio features: bass energy → polygon density, mid-range presence → chroma compression ratio, high-frequency shimmer → grain amount, beat → occasional palette snap. The parameter module here is audio-driven rather than drifting, but the interface is identical — downstream modules see only current parameter values.

The foobar2000 integration specifically: foobar2000 exposes a visualization component API (foo_vis_*) that provides FFT data and playback information to plugins. The transformation pipeline renders into a component window. Cross-platform equivalents exist for VLC (visualizer plugin API) and as a standalone app that captures system audio via loopback.

### 4. Camera filter (the spec)

**Wiring:** Device camera → Segmentation → Palette/color → Render → Display + Capture output, with manual parameter module

This is the Geometric Image Abstraction Filter spec (v0.2) in module terms. The user is present, parameters are manual, output includes capture. The modules are the same; the wiring prioritizes user control and capture workflow over autonomy.

### 5. VJ tool

**Wiring:** Any source → Segmentation → Palette/color → Render → Display + NDI output, with MIDI-driven parameter module

A performance tool where parameter changes are human-driven in real time via MIDI controller or OSC. The parameter module maps MIDI CC values directly to transformation parameters. Output goes to display and optionally to NDI for routing through OBS to a stream or projector.

This wiring exists primarily for completeness — it's how Bonzomatic (from the resources document) works, and the module architecture makes it straightforward. It is not a primary development target but requires no novel module work.

### 6. Text-driven feed stream

**Wiring:** Curated visual source → Segmentation → Palette/color → Render → Display/Encode, with text-driven parameter module fed by a live text feed (news, RSS, social)

A streaming or ambient display application where transformation parameters are driven by the semantic content of a running text feed — news wire, RSS, Twitter/Mastodon, or any structured text source. The visual output becomes a continuous ambient rendering of the information environment: not news, but a translation of the mood, topic, and tempo of what is being said about what is happening.

The visual source (what is being transformed) is decoupled from the text source (what is driving the transformation). A feed of landscape footage could be driven by a news feed; the landscape transforms in response to the world without depicting it. Alternatively the visual source could itself be text-adjacent — stock footage of cities, crowds, infrastructure — producing a closer relationship between subject matter and aesthetic response.

See the Text as Driver section below for the mapping architecture.

---

## The Core Mechanic: Parameter Drift

The transformation state is a set of continuously valued parameters — the same parameters the camera filter spec exposes as sliders. Here they run themselves.

Each parameter has a current value and a target value. Periodically, each parameter selects a new target within its valid range. It drifts toward that target at its own speed, reaches it, rests briefly, picks a new one. Parameters drift at different rates so they're never in phase with each other.

```
state = {
  polygonDensity:   { value: 200, target: 150, speed: 0.3 },  // slow
  paletteMode:      { value: 0.2, target: 0.8, speed: 0.05 }, // very slow
  chromaCompression:{ value: 0.4, target: 0.7, speed: 0.8 },  // faster
  edgeThickness:    { value: 0.5, target: 0.3, speed: 0.6 },
  grainAmount:      { value: 0.1, target: 0.4, speed: 1.2 },  // fastest
  spatialDistortion:{ value: 0.0, target: 0.1, speed: 0.2 },
}

// Each frame:
for each param:
  param.value = lerp(param.value, param.target, param.speed * dt)
  if |param.value - param.target| < epsilon:
    param.target = randomInRange(param.min, param.max)
    // optionally: pause here before picking new target
```

The result: grain shifts in seconds, polygon density in minutes, palette over tens of minutes. The experience at the minute scale is of something alive but still. The experience at the hour scale is of something that has become completely different without you watching it change.

### Palette drift specifically

Rather than drifting between arbitrary colors, palette drift moves between the named aesthetic modes from the spec: Feininger, Picasso Blue, Midcentury Modern, Van Gogh Starry Night, Rothko, Soviet Poster, Woodcut, and so on. Each transition is a slow OKLCH interpolation, hue moving on a perceptual path rather than an RGB shortcut, taking several minutes to complete.

This gives the drift coherence — it always looks like *something*, never like a random intermediate state. The named palettes are attractors; the system spends time near them and moves slowly between them.

### Occasional discontinuities

Slow drift is interrupted rarely by a snap: a sudden palette shift, a jump in polygon density, an abrupt texture change. These happen infrequently enough to be surprising — once every 20-40 minutes. They function as punctuation, preventing the drift from becoming pure wallpaper. In the audio-driven application, beat detection triggers these discontinuities instead.

---

## Text as Driver

Text is a qualitatively different kind of driver from audio or manual control. Audio is continuous, real-time, and has direct physical correlates in the visual (rhythm, amplitude, frequency). Text is discrete, latent-semantic, and arrives in bursts. The mapping problem is different in character.

### Three levels of text analysis

**Sentiment / mood extraction** is the shallow version. A sentiment classifier extracts valence (positive/negative) and optionally arousal (calm/agitated) from each incoming text item. These two scalar values map to transformation parameters — warm or cool palette, tight or loose polygon count, high or low contrast. Achievable with lightweight models, low latency, legible relationship between text and image. The risk is crudeness: sentiment classification misses irony, domain context, and the difference between a cheerful story about something terrible and a genuinely cheerful story.

**Semantic content mapping** is more interesting. Topic modeling or embedding-based classification identifies what the text is *about* and uses that to weight or select aesthetic modes. Each named palette in the system carries a semantic profile alongside its color profile:

| Palette | Semantic profile |
|---|---|
| Feininger | atmospheric, structural, European modernist, light/space |
| Soviet Poster | urgency, collective action, simplified symbol, mass |
| Woodcut | stark, medieval, craft, physical labor, black/white moral clarity |
| Midcentury Modern | optimism, domestic, warm material, accessible |
| Rothko | contemplative, large emotion, color as field, post-war |

A story about urban infrastructure biases toward Feininger. A breaking political crisis biases toward Soviet Poster. A cultural or arts item biases toward Rothko or Midcentury. The semantic profile is a lookup key, not a deterministic rule — the text shifts probabilities, it doesn't snap states.

**Embedding-space navigation** is the most ambitious approach. Text items are encoded as embeddings; the aesthetic parameter space is also represented in embedding space. As the feed moves through semantic territory — politics to weather to sports to culture to technology — the visual state traces a path through parameter space that mirrors those movements. Adjacent topics produce adjacent aesthetics. This makes the visual a genuine map of the semantic, not just a mood reflection. Requires a richer model and more design work on the embedding alignment problem.

### Text as slow modulator, not fast controller

The most important design principle for text-driven parameters: **the text feed should reshape the landscape the drift is wandering through, not snap the state to a new position.**

Incoming text biases the probability distribution of where parameters drift next. Heavy geopolitical coverage makes high-contrast limited-color modes more likely. Cultural and arts content biases toward the painterly modes. A sustained period of a particular topic type gradually pulls the system toward a corresponding aesthetic region — but the drift continues operating, and the pull is probabilistic rather than deterministic.

This means the text feed produces a slow, coherent shift rather than a jerky response to individual items. Individual headlines do not produce visible changes. The accumulation of many items over minutes or hours reshapes the visual environment. The lag is a feature: the visual is tracking the information environment, not reacting to it in real time.

```
// Each new text item:
analysis = analyze(item)  // returns { valence, arousal, topics[] }

// Update aesthetic biases (slow exponential moving average)
biases.warmth    = lerp(biases.warmth,    analysis.valence,  0.05)
biases.intensity = lerp(biases.intensity, analysis.arousal,  0.05)
biases.palette   = lerp(biases.palette,   paletteScore(analysis.topics), 0.02)

// Drift engine uses biases to weight target selection
// rather than selecting uniformly at random
```

### The feed as narrative structure

This is where text-driven transformation has a quality none of the other drivers do: a text feed has *narrative structure*. It has rhythm (breaking news vs. slow news days), escalation (a developing story), distraction (entertainment items interrupting political coverage), and temporal texture across the day and week.

A breaking news moment — many items in rapid succession, high negative arousal — pushes the system into states it would not reach through slow autonomous drift alone. A quiet Sunday afternoon feed produces something different from a weekday morning. The visual becomes a kind of weather map of the information environment: not depicting events, but reflecting their collective emotional and semantic weight.

The streaming channel application with a news feed running against landscape footage produces something with a specific character: the world is happening; the landscape transforms in response without depicting it. The source material provides continuity and calm; the text feed provides the turbulence.

### Relation to the Phosphene project

The semantic analysis pipeline described here — reading feeds, extracting content and mood, maintaining a running model of the information environment — overlaps substantially with the architecture of the Phosphene personality engine (an autonomous agent that ingests content feeds and develops a personality-inflected response to them). Phosphene produces text outputs from feed inputs; this produces visual parameter states from feed inputs. The extraction and classification pipeline is the same in both cases; only the output module differs.

If both projects mature, a shared feed-analysis module would serve both: Phosphene uses it to inflect generated text; the transformer uses it to inflect visual parameters. The same news item that biases Phosphene's next output toward a particular register would simultaneously bias the transformer toward a corresponding aesthetic mode. A shared ambient model of the information environment, expressed two ways.

---

## Generative Palette

### The unifying idea

The whole project — camera filter, streaming transformer, text-driven parameters, audio-reactive visualization — is fundamentally about **expressing an input in visual terms**. Color and palette are one dimension of that expression space, and they have been treated so far as a selection problem: pick from a list of named presets. The generative palette extends this into a construction problem: derive a harmonious palette from the character of the input itself.

The key insight from the color science reference in the spec (meodai/skill.color-expert) is that palette harmony is primarily a function of **character** — the clustering of colors in OKLCH lightness (L) and chroma (C) space — rather than hue geometry. A palette feels cohesive not because its hues are complementary or triadic, but because its colors occupy a narrow band in L/C space. This means harmony can be guaranteed by construction: sample hues freely, constrain L and C, and the result will be harmonious regardless of which hues appear.

This separates the harmony problem (solved by L/C constraints) from the expression problem (solved by mapping input dimensions to L/C regions and hue biases). The two can be addressed independently.

### The character space

A palette's perceptual character can be described along four axes in OKLCH:

| Axis | Low end | High end |
|---|---|---|
| **Lightness (L)** | Deep / dark | Pale / luminous |
| **Chroma (C)** | Muted / atmospheric | Vivid / saturated |
| **Lightness contrast** | Tonal (narrow L range) | High contrast (wide L range) |
| **Hue temperature** | Cool (blues, blue-greens ~200–280°) | Warm (yellows, oranges, reds ~30–90°) |

Any point in this four-dimensional space corresponds to a coherent palette character. The named presets are specific points:

| Palette | L | C | Contrast | Temperature |
|---|---|---|---|---|
| Feininger | mid | low | low | cool |
| Soviet Poster | mixed | high | high | warm + neutral |
| Woodcut | extremes | zero | maximum | none (B&W) |
| Midcentury Modern | mid | mid | mid | warm |
| Rothko | deep | mid | low | warm |
| Picasso Blue | mid-dark | low-mid | low | cool |

The generative palette maps any input to a position in this space, samples colors from the corresponding OKLCH region, and produces a palette. If the mapped position is close to a named preset, the system can either use the generated palette as-is or snap to the preset — a design choice about how much novelty vs. legibility is desired.

### Input-to-palette paths

**From text / semantic input:**

Extract four scalar values from the text analysis pipeline (already present in the Text as Driver section) and map them to character axes:

```
valence      → hue temperature  (positive → warm, negative → cool)
arousal      → chroma           (calm → muted, agitated → vivid)
concreteness → lightness contrast (abstract → tonal, concrete → contrasty)
register     → lightness         (formal/serious → darker, light/casual → paler)
```

These are starting heuristics, not fixed rules — the mapping should be tuned empirically against the named palettes that existing text samples produce. A well-calibrated mapping should cause a geopolitical crisis piece to land near Soviet Poster without being told to.

**From audio:**

```
tonal brightness  → hue temperature  (bright/metallic → warm yellows; dark/bass → cool blues)
dynamic range     → lightness contrast (compressed → tonal; dynamic → contrasty)
overall amplitude → chroma            (quiet → muted; loud → vivid)
spectral complexity → lightness        (sparse → darker; dense/busy → paler)
```

For the music player application this produces a palette that responds to the sonic character of the playing track — different for a solo piano piece vs. a dense electronic arrangement vs. a string quartet.

**From image source:**

Extract the L/C character of the incoming video frame and use it as a starting point, then remap through an art-historical lens:

```
source_L, source_C = extract_character(frame)

// Remap: preserve the L/C relationship but shift toward palette-space
// e.g. a source that is muted and mid-L biases toward Feininger
// a source that is high-contrast and saturated biases toward Soviet Poster

target = nearest_preset(source_L, source_C)
generated = generate_palette(source_L, source_C, hue_bias=target.hue_temperature)
```

For `extract_character`, two practical approaches: **Color Thief** extracts dominant RGB colors (convert to OKLCH, compute mean L and C); **node-vibrant** provides a semantic vibrant/muted split that maps more directly to the chroma axis — a frame classified as "muted" by node-vibrant biases toward Feininger/Rothko territory; a "vibrant" frame biases toward Soviet Poster/Midcentury Modern. node-vibrant's output requires less post-processing to reach a usable character profile.

This means the transformer's palette is not entirely arbitrary with respect to the source — a muted grey-blue landscape naturally tends toward Feininger's atmospheric palette rather than Rothko's deep reds. The transformation is responsive to what it is transforming, not just to an independent drift signal.

### The harmony guarantee and cosine parameter space

Given a target character position, generating a harmonious palette is straightforward using the L/C clustering approach:

```python
def generate_palette(L_center, C_center, L_range, hue_bias, n_colors=5):
    colors = []
    for i in range(n_colors):
        L = L_center + random.uniform(-L_range/2, L_range/2)
        C = C_center + random.uniform(-C_center*0.2, C_center*0.2)  # ±20% chroma variation
        H = hue_bias + random.uniform(-30, 30)  # hues cluster around bias
        colors.append(oklch(L, C, H))
    return colors
```

The L/C clustering is the harmony mechanism. However for **transitions between palette states** — when the drift moves from one named attractor toward another — a more powerful approach is the cosine palette technique (Inigo Quilez, iquilezles.org/articles/palettes/):

```glsl
vec3 palette(float t, vec3 a, vec3 b, vec3 c, vec3 d) {
    return a + b * cos(6.28318 * (c * t + d));
}
```

Where `t` is position along the gradient (0–1) and the four `vec3` parameters control:

| Parameter | Role | OKLCH character axis |
|---|---|---|
| `a` | Color center / offset | Lightness center (L), hue bias |
| `b` | Amplitude of variation | Chroma range (C spread) |
| `c` | Frequency | Lightness contrast (how many cycles) |
| `d` | Phase offset | Hue temperature (which part of spectrum) |

Named palette presets are fixed `(a, b, c, d)` vectors in this space. Drifting between palettes means drifting between these vectors — the cosine function ensures that every intermediate state is a valid, smooth, non-banding gradient. There are no muddy midpoints because the path through parameter space is continuous and periodic.

The practical consequence: **the drift engine navigates cosine parameter space rather than lerping between discrete color stop lists**. Each named preset is an attractor defined by its `(a, b, c, d)` vector. When the drift targets Feininger, all four parameters slowly approach Feininger's vector. The current palette at any moment is whatever the cosine function produces from the current parameter values — which is always a coherent, smooth gradient regardless of where in the drift it sits.

This replaces the naive lerp described in the v0.4 section and resolves the palette consistency across frames problem partially: because the palette is generated continuously from four smoothly-changing parameters rather than selected from a discrete list, it has inherent temporal smoothness.

### Named presets as attractors

The generative palette and the named preset system are not competing approaches — they exist at different levels. Named presets are specific, culturally legible reference points with historical grounding (Feininger's actual color choices, Soviet poster conventions). The generative palette is a continuous space the system wanders through.

Each named preset is defined at two levels: its L/C character profile (for the character space table above) and its cosine parameter vector `(a, b, c, d)` (for drift interpolation). The character profile describes what kind of palette it is; the cosine vector is how the drift engine navigates toward it. A preset that looks muted and atmospheric in character space has a corresponding `(a, b, c, d)` that produces low-amplitude, cool-hued, low-contrast gradients.

The named presets function as attractors in cosine parameter space: when the drift is heading toward Feininger, the four parameters converge on Feininger's `(a, b, c, d)` vector. When the drift pulls away, they diverge. The system can label the current state with the name of the nearest preset attractor ("near Feininger, drifting toward Rothko") without the actual palette ever being a discrete named preset — it is always a point in the continuous cosine space.

The custom palette builder in the camera filter spec (FR-2) is the user-facing version of the same idea. Rather than picking individual color swatches, a user could manipulate the four cosine parameters directly — "brighter" moves `b` amplitude up, "cooler" shifts `d` phase toward blue hues, "more contrast" increases `c` frequency. This is more expressive than color-swatch picking and produces inherently harmonious results. Worth prototyping as an alternative to the color wheel approach in FR-2.

### Open question: palette consistency across frames

One issue specific to video transformation: if the generative palette is derived from each incoming frame, it will shift as the source material changes — a cut to a brighter scene shifts the palette toward more vivid colors. This might be desirable (the palette breathes with the source) or undesirable (the palette feels unstable). The solution space includes:

- **Temporal smoothing** — apply an exponential moving average to the character extraction, so the palette responds to sustained source character rather than individual frames
- **Drift precedence** — let the drift engine own the palette and use the source character only as a bias on drift targets, not as a direct control
- **Segmented update** — re-derive the palette only at scene cuts (detected via frame difference threshold), not continuously

This is an empirical question resolvable only through testing against real material.

---

## Video Source Handling

### What works in a browser

WebGL can sample video frames as textures when the video is accessible to the page. The practical constraint is CORS (Cross-Origin Resource Sharing): the video server must permit cross-origin access, or the video must originate from the same domain.

**Sources that work directly:**
- Local files (drag and drop, or `<input type="file">`)
- Device camera (`getUserMedia` — webcam, phone camera)
- Some HLS/DASH streams with CORS headers enabled
- Publicly accessible video files (direct `.mp4` / `.webm` URLs with appropriate headers)
- YouTube via embed iframe — limited: YouTube allows embedding but restricts frame-level access, so direct pixel sampling is blocked

**Sources requiring a proxy:**
- YouTube, Twitch, and most major platforms block direct pixel access due to DRM and CORS policy. A lightweight server-side proxy that fetches the stream and re-serves it with permissive CORS headers makes these work, at the cost of adding a backend dependency.

**The practical starting point:**
Build with local file and webcam input first — no backend required, full pixel access, works today. Add a proxy-based URL input as a later enhancement. This also sidesteps terms-of-service questions: the user supplies the source and the tool transforms it; the operator doesn't route or re-serve third-party content in the basic version.

### What makes a good source

The transformation works best on material with:
- **Bright or saturated colors** — the palette remapping and chroma compression have more to work with
- **Clear movement** — segmentation produces more interesting polygon boundaries around motion
- **Varied luminance** — high contrast gives the limited-color modes something to threshold against
- **Scale** — wide shots with spatial variety produce better polygon decomposition than tight close-ups

Surveillance feeds and CCTV tend to be muted and static — they work but produce less interesting output. Nature streams, cityscapes, abstract art videos, music performances, architectural footage, and physical performance (dance, poi, movement practice) tend to produce better results. The transformation is sufficiently abstract that content is largely irrelevant — a construction site at night can be as visually compelling as a rainforest at noon.

---

## Source Aesthetics and the Journey Mode

### The journey concept

One of the visual concepts explored in the Vidoe project was a **train window with gradually morphing landscapes** — the view outside shifting continuously across styles, eras, and degrees of abstraction as the train moves through them. Realist countryside becoming impressionist becoming cubist becoming flat color becoming pure geometry, over the duration of a piece of music.

That concept was identified as more technically viable than others (medieval manuscript illumination, kaleidoscope imagery) because the subject matter — landscape viewed through a frame — is inherently wide, spatially varied, and luminance-rich. The journey metaphor also provides a natural organizing logic for the drift: the transformation feels like travel, like passing through different visual climates.

The Vidoe project was attempting to produce this effect using GenAI tools (Midjourney for images, Runway Gen-3 for image-to-video), and hit a wall: current image-to-video tools struggle with stylized or illustrated source material, producing motion artifacts and style inconsistency. The problem of maintaining visual consistency across AI generations was identified as a core unsolved challenge for that production route.

The Perpetual Transformer resolves this differently. Rather than generating stylized imagery and trying to animate it, it takes real video and transforms it in real time. The style drift is in the shader parameters, not in the source material. The source can be ordinary footage — landscape, architecture, travel, performance — and the aesthetic evolution happens entirely in the transformation layer. Consistency is not a problem because the same pipeline processes every frame.

The journey concept is therefore a natural fit for the streaming channel application: **a curated feed of travel, landscape, and journey footage** (archive footage of trains, rivers, coastlines, long panning shots of cities) run through continuous palette and geometry drift. The source material provides rhythm and movement; the transformer provides the aesthetic evolution. Together they produce something that feels like a journey through visual time rather than just filtered video.

### Source categories with distinct transformer character

Different source types produce characteristically different output from the same transformer pipeline. Some patterns worth noting:

**Landscape and travel footage** — slow pans, wide shots, varied luminance across sky/ground/water. Produces the clearest polygon decomposition. Good for the journey mode. Public domain archive material is abundant (early 20th century travelogues, geological surveys, NASA footage).

**Architecture** — strong geometric structure in the source reinforces and occasionally fights the imposed polygon geometry. Interesting when they conflict. Urban footage tends toward high contrast, good for two-color print modes.

**Physical performance (poi, dance, movement practice)** — the moving body produces complex polygon boundary dynamics. The poi heads, being bright and distinct, may survive some palette remapping with color intact — an analogue of the selective color effect explored in the Act Development conversation (colored poi heads against desaturated everything else). This is a specific case where the source material's structure creates emergent behavior in the output that isn't fully predictable from the pipeline spec.

**Music performance footage** — instrument motion, performer gesture, audience energy. The transformer abstracts the image while the audio (if present in the source) carries the rhythm. The transformation and the music coexist without the transformer needing to be audio-reactive.

**Abstract and processed video** — video that is already partially abstract (light painting, slow-motion water, microscopy footage) produces output where the polygon geometry creates a second layer of structure over the first. Can become visually very dense; may work better at lower polygon counts.

### The GenAI production route as a complementary path

The Vidoe project approach — using Midjourney and Runway to generate stylized imagery that is then edited into a composed piece — is not superseded by the Perpetual Transformer. They are different objects with different goals.

The GenAI route produces a **finished artifact**: a specific video piece with deliberate timing, specific imagery, a composed relationship between visual and music. It has an author, a vision, an end state. The production challenges (style consistency, image-to-video quality with illustrated sources) are real but tractable as the tools improve.

The Perpetual Transformer produces a **running system**: no fixed end state, no composed relationship to a specific piece of music, no authorial control over any particular frame. It is a process, not a product.

The journey concept belongs naturally in both: as a composed piece using GenAI tools (landscape transforming over the duration of *Petite Camusette*), and as a curatorial mode for the streaming channel (public domain travel footage running continuously through aesthetic drift). The technical approach differs; the visual intuition is the same.

---

**Not a filter app.** There's no capture workflow, no save-to-gallery, no adjustment panel. Someone who wants to take a geometric-abstract photo uses the camera filter. Someone who wants to watch something transform opens this.

**Not a VJ tool by default.** The streaming and web tool applications have no performance interface. The VJ wiring exists as a module configuration but is not the primary development target.

**It is a form of generative art.** The parameter drift is a generative process. The work generates its own aesthetic evolution autonomously and the temporal dimension — what it has become over hours — is part of the piece. The distinction from purely mathematical generative art (Shadertoy-style work that conjures imagery from nothing) is that real-world video is the raw material: something happening somewhere feeds the transformation, and the original material's rhythm, pacing, and energy persist in the output even when its content is unrecognizable. The source is not incidental. But the transformation and its autonomous evolution are the work. It sits in the lineage of Eno's generative music — systems that produce an endless series of non-repeating states within a defined aesthetic space — applied to visual material with found video as input rather than synthesized tones.

---

## Open Questions

**Source legality at scale.** The single-user "paste your own URL" version has minimal legal exposure. The public streaming version curating third-party sources needs careful source selection — public domain archive footage, Creative Commons licensed material, feeds explicitly offered for public use. This is a creative constraint as much as a legal one.

**Drift calibration.** The right drift speeds are unknown without testing. The goal — imperceptible moment-to-moment, dramatic over time — requires empirical tuning against real content. Too slow and the system is static; too fast and it's restless. The relationship between drift speed and source material (a slow pan through architecture vs. a fast-cut music video) is also unresolved.

**The nudge UX.** Is a single nudge button the right amount of control? An alternative is giving the viewer influence over *which* parameters drift faster — something like three unlabeled sliders representing coarse dimensions of the aesthetic space, without naming what they control. This keeps the experience partially legible without fully exposing the parameter model.

**Segmentation cost in the browser.** SLIC at 200 superpixels on 720p at 30fps in JavaScript is likely too expensive. The streaming version may need to reduce resolution, reduce segmentation frequency (segment every 3-5 frames, interpolate between), or use a faster approximation. This is the same problem as spec section B2, just in a different runtime.

**Audio-reactive parameter mapping.** *[New.]* For the music player application, the mapping from audio features (FFT bands, amplitude, beat) to transformation parameters is a design problem as much as a technical one. The obvious mappings (bass → low-frequency visual energy, treble → fine detail) are a starting point, not a solution. Empirical tuning against a range of music genres — electronic, orchestral, jazz, ambient — is required. The mapping should feel like the visual is listening, not like it is metering.

---

## Relationship to the Broader Project

The most efficient development path builds the shared module library once and deploys it in multiple directions:

- **Phase 1 of the spec** (Python PoC, static image processing) validates the segmentation and palette pipeline — this work is directly reusable across all applications
- **Web prototype** (single HTML file, webcam input, drift parameter module) validates the autonomous drift mechanic and browser performance — low friction, achievable before the Android app reaches Phase 2
- **Music player plugin** (audio-reactive parameter module wired to existing render/palette modules) adds a novel input driver without requiring new shader work
- **Streaming channel** (headless server, curated source list, encode output) extends the web prototype with a different output module

The VJ tool and camera filter share the same module architecture with different parameter drivers and output modules. Neither requires novel module work once the core is built.

The web prototype is the lowest-friction proof of concept. It exercises the segmentation module (in a browser runtime), the full shader pipeline, and the drift parameter module. It produces something usable and interesting before the Android app reaches Phase 2 of the spec. It is the right first build.
