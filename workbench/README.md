# Geometric Abstraction Workbench

Interactive PySide6 desktop application for exploring geometric image abstraction. Processes photographs through a 4-stage cached pipeline — segmentation → polygon extraction → color remapping → render — with live parameter controls and a tabbed stage viewer.

![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)

## Quick Start

```bash
pip install -r requirements.txt
python main.py
```

1. **Open an image** — toolbar button or drag-and-drop onto the viewer
2. **Adjust parameters** — sliders, dropdowns, and color pickers in the right panel
3. **View stages** — click tabs to see Original, Segmentation, Polygons, Color, Output
4. **Save** — export the output image as PNG, or save/load parameter presets as JSON

## Pipeline Stages

| Stage | What it does | Key parameters |
|-------|-------------|----------------|
| 0 — Segmentation | SLIC or Felzenszwalb superpixel segmentation | `algorithm`, `slic_segments`, `felzenszwalb_scale` |
| 1 — Polygons | OpenCV contour extraction + Douglas-Peucker simplification | `epsilon`, `min_area`, `convexify` |
| 2 — Color | Remap to palette, two-color, three-color, or B&W | `color_mode`, `palette`, `strength` |
| 3 — Render | Chroma compression in OKLCH + QPainter output | `chroma_enable`, `edge_thickness`, `background_color` |

Changing a parameter only re-runs its stage and downstream — upstream cached results are reused.

## Headless / Batch Usage

The pipeline has no UI dependencies and can be used standalone:

```python
import numpy as np
from PIL import Image
from pipeline import Pipeline, Parameters

# Load image as numpy array (H×W×3 uint8 RGB)
img = np.array(Image.open("photo.jpg").convert("RGB"))

# Configure and run
pipeline = Pipeline()
pipeline.set_image(img)
pipeline.set_parameters(Parameters(
    algorithm="SLIC",
    slic_segments=300,
    color_mode="Full Palette",
    palette="Feininger",
    strength=0.9,
    edge_thickness=1.5,
))

results = pipeline.process(0)
output_qimage = results[-1].visualization  # Stage 3 output is a QImage
output_qimage.save("output.png")
```

### Batch processing

```python
from pathlib import Path
from pipeline import Pipeline, Parameters

pipeline = Pipeline()
pipeline.set_parameters(Parameters(palette="Rothko", strength=0.8))

for path in Path("input/").glob("*.jpg"):
    img = np.array(Image.open(path).convert("RGB"))
    pipeline.set_image(img)
    results = pipeline.process(0)
    results[-1].visualization.save(f"output/{path.stem}.png")
```

### Parameter presets (JSON)

```python
from main import params_to_json, params_from_json
from pipeline import Parameters

# Save
params = Parameters(palette="Van Gogh", strength=0.7, edge_thickness=2.0)
Path("preset.json").write_text(params_to_json(params))

# Load
restored = params_from_json(Path("preset.json").read_text())
```

## Color Science

Custom OKLAB/OKLCH implementation (pure numpy, no external color library):

```python
from color_science import srgb_to_oklab, oklab_to_oklch, compress_chroma

import numpy as np

# Convert a batch of RGB colors to OKLAB
colors = np.array([[1.0, 0.0, 0.0], [0.0, 0.5, 1.0]])  # red, blue
lab = srgb_to_oklab(colors)     # → (N×3) OKLAB [L, a, b]
lch = oklab_to_oklch(lab)       # → (N×3) OKLCH [L, C, H]

# Compress chroma (reduce saturation)
compressed = compress_chroma(lch, threshold=0.10, ratio=2.0, ceiling=0.15)
```

### Palette remapping

```python
from color_science import remap_colors
from palettes import get_palette

palette = get_palette("Picasso Blue")  # list of (R, G, B) float tuples
palette_rgb = np.array(palette)

original_colors = np.array([[0.9, 0.3, 0.1], [0.2, 0.7, 0.4]])
remapped = remap_colors(original_colors, palette_rgb, strength=0.8)
```

## Project Structure

```
workbench/
├── main.py              # MainWindow, AppState, file I/O, entry point
├── pipeline.py          # Pipeline, Parameters, 4 cached stages
├── widgets.py           # ImageViewer, ParameterPanel, custom controls
├── color_science.py     # sRGB ↔ OKLAB ↔ OKLCH, chroma compression
├── palettes.py          # 5 named palettes (Feininger, Picasso Blue, ...)
├── conftest.py          # pytest QApplication fixture
├── test_pipeline.py     # 86 pipeline tests
├── test_ui.py           # 89 UI + integration tests
├── test_color_science.py
├── test_palettes.py
├── requirements.txt
├── wireframe.md         # ASCII UI layout diagrams
└── ARCHITECTURE.md      # Full specification
```

## Tests

```bash
python -m pytest              # all 175 tests
python -m pytest test_ui.py   # UI tests only
python -m pytest -k Integration  # integration tests only
```

## Available Palettes

| Name | Character |
|------|-----------|
| Feininger | Cool blues, warm yellows, olive greens |
| Picasso Blue | Blue period — deep blues, muted earth tones |
| Midcentury | Teal, coral, mustard, warm neutrals |
| Van Gogh | Intense yellows, cobalt blue, emerald green |
| Rothko | Deep reds, dark blues, earth tones |

## Color Modes

- **Full Palette** — remap each polygon to its nearest palette color (OKLAB distance), blend by strength
- **Two-Color** — split polygons by OKLAB lightness median into two user-chosen colors
- **Three-Color** — assign each polygon to its nearest of three user-chosen colors
- **B&W Values** — quantize lightness to N evenly-spaced grey levels (2–5)

## License

Private project — not for distribution.
