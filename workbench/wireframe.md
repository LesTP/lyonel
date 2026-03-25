# Phase 3 — UI Wireframe

## Main Window Layout

```
┌─────────────────────────────────────────────────────────────────────────────┐
│  [Open Image]  [Save Output]  [Save Params]  [Load Params]     TOOLBAR    │
├───────────────────────────────────────────────┬─────────────────────────────┤
│                                               │ ▼ Segmentation             │
│  ┌─Original─┬─Segments─┬─Polygons─┬─Color─┬──┤   Algorithm   [SLIC     ▾] │
│  │          │          │          │       │ O│   Segments    [===●===] 200 │
│  │          │          │          │       │ u│   Compactness [=●=====]  10 │
│  │          │          │          │       │ t│   Sigma       [=●=====] 1.0 │
│  │          │          │          │       │ p│                              │
│  │          │          │          │       │ u│ ▼ Polygon Extraction         │
│  │          │          │          │       │ t│   Epsilon      [==●====] 2.0│
│  │                                       │  │   Min area     [=●=====] 100│
│  │          (selected tab shows           │  │   ☐ Convexify               │
│  │           QImage from pipeline         │  │                              │
│  │           stage visualization)         │  │ ▼ Color                      │
│  │                                        │  │   Mode     [Full Palette  ▾] │
│  │                                        │  │   Palette  [Feininger     ▾] │
│  │                                        │  │   Assign   [By content    ▾] │
│  │                                        │  │   Strength [=======●==] 80% │
│  │                                        │  │                              │
│  │                                        │  │ ▼ Chroma & Render           │
│  │                                        │  │   ☑ Chroma enable           │
│  │                                        │  │   Threshold [=●=====] 0.10  │
│  │                                        │  │   Ratio     [==●====]  2.0  │
│  │                                        │  │   Ceiling   [=●=====] 0.15  │
│  │                                        │  │   Edge thick [=●=====] 1.0  │
│  │                                        │  │   Edge color [■]  #000000   │
│  │                                        │  │   Bg color   [□]  #FFFFFF   │
│  │                                        │  │                              │
├────────────────────────────────────────────┴──┴─────────────────────────────┤
│  1024×768 │ 142 polygons │ S0: 185ms  S1: 42ms  S2: 8ms  S3: 12ms │ 247ms │
└─────────────────────────────────────────────────────────────────────────────┘
```

## UI States

```
┌─ EMPTY ──────────────────────────────┐
│                                      │
│  All controls disabled / greyed out  │
│  Viewer shows "Open an image to      │
│  begin" prompt                       │
│                                      │
└──────────────────────────────────────┘

┌─ PROCESSING ─────────────────────────┐
│                                      │
│  Controls enabled (can queue changes)│
│  Viewer shows semi-transparent       │
│  "Processing..." overlay on current  │
│  content                             │
│                                      │
└──────────────────────────────────────┘

┌─ READY ──────────────────────────────┐
│                                      │
│  Controls enabled                    │
│  All tabs populated with results     │
│  Status bar shows timing + stats     │
│                                      │
└──────────────────────────────────────┘
```

## Conditional Visibility (Color Panel)

```
Mode = "Full Palette"          Mode = "Two-Color"
┌──────────────────────┐       ┌──────────────────────┐
│ Mode [Full Palette ▾]│       │ Mode [Two-Color    ▾]│
│ Palette [Feininger ▾]│       │ Color A [■] #000000  │
│ Assign [By content ▾]│       │ Color B [■] #CC4E00  │
│ Strength [=====●=] 80│       │ Assign [By content ▾]│
└──────────────────────┘       │ Strength [=====●=] 80│
                               └──────────────────────┘

Mode = "Three-Color"           Mode = "B&W Values"
┌──────────────────────┐       ┌──────────────────────┐
│ Mode [Three-Color  ▾]│       │ Mode [B&W Values   ▾]│
│ Color A [■] #000000  │       │ Values   [==●===]  3 │
│ Color B [□] #FFFFFF  │       │ Assign [By content ▾]│
│ Color C [■] #CC4E00  │       │ Strength [=====●=] 80│
│ Assign [By content ▾]│       └──────────────────────┘
│ Strength [=====●=] 80│
└──────────────────────┘
```

## Segmentation Algorithm Switching

```
Algorithm = "SLIC"             Algorithm = "Felzenszwalb"
┌──────────────────────┐       ┌──────────────────────┐
│ Algo   [SLIC       ▾]│       │ Algo [Felzenszwalb ▾]│
│ Segments  [●===] 200 │       │ Scale    [=●====] 100│
│ Compactness [●==]  10│       │ Sigma    [=●====] 0.8│
│ Sigma     [=●==] 1.0 │       │ Min size [●=====]  50│
└──────────────────────┘       └──────────────────────┘
```

## Splitter Layout (QSplitter)

```
QMainWindow
├── QToolBar (top)
├── QSplitter (horizontal) ─── central widget
│   ├── ImageViewer (QTabWidget) ─── stretch=3
│   └── QScrollArea ─── stretch=1
│       └── ParameterPanel (QVBoxLayout)
│           ├── CollapsibleGroup "Segmentation"
│           ├── CollapsibleGroup "Polygon Extraction"
│           ├── CollapsibleGroup "Color"
│           └── CollapsibleGroup "Chroma & Render"
└── QStatusBar (bottom)
```
