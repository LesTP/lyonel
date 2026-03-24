"""Named palette definitions for geometric abstraction.

Five curated palettes inspired by artists and design movements.
Each palette is a list of RGB float tuples in [0, 1] range.
"""

_PALETTES: dict[str, list[tuple[float, float, float]]] = {
    "Feininger": [
        (0.12, 0.18, 0.33),  # deep navy
        (0.25, 0.45, 0.65),  # cerulean blue
        (0.55, 0.70, 0.82),  # pale blue
        (0.85, 0.78, 0.35),  # warm yellow
        (0.75, 0.62, 0.28),  # golden ochre
        (0.40, 0.45, 0.30),  # olive green
        (0.82, 0.72, 0.65),  # soft pink/tan
        (0.35, 0.30, 0.25),  # warm brown
    ],
    "Picasso Blue": [
        (0.08, 0.12, 0.28),  # dark navy
        (0.15, 0.25, 0.50),  # deep blue
        (0.22, 0.38, 0.58),  # medium blue
        (0.35, 0.52, 0.65),  # steel blue
        (0.50, 0.65, 0.72),  # pale blue-grey
        (0.18, 0.35, 0.40),  # teal
        (0.60, 0.52, 0.35),  # warm ochre accent
        (0.25, 0.22, 0.20),  # charcoal brown
    ],
    "Midcentury": [
        (0.85, 0.65, 0.13),  # mustard yellow
        (0.80, 0.35, 0.15),  # burnt orange
        (0.15, 0.50, 0.50),  # teal
        (0.40, 0.48, 0.28),  # olive green
        (0.90, 0.85, 0.75),  # cream
        (0.55, 0.50, 0.45),  # warm grey
        (0.22, 0.22, 0.22),  # charcoal
        (0.72, 0.28, 0.25),  # brick red
    ],
    "Van Gogh": [
        (0.10, 0.12, 0.35),  # deep night blue
        (0.18, 0.30, 0.60),  # cobalt blue
        (0.30, 0.50, 0.70),  # sky blue
        (0.95, 0.85, 0.30),  # bright yellow
        (0.90, 0.70, 0.20),  # warm amber
        (0.15, 0.30, 0.18),  # dark green
        (0.35, 0.55, 0.25),  # cypress green
        (0.92, 0.90, 0.82),  # warm white
    ],
    "Rothko": [
        (0.65, 0.10, 0.08),  # deep red
        (0.85, 0.30, 0.12),  # warm orange-red
        (0.90, 0.55, 0.15),  # orange
        (0.92, 0.80, 0.25),  # yellow
        (0.35, 0.08, 0.12),  # dark maroon
        (0.30, 0.12, 0.25),  # deep purple
        (0.08, 0.06, 0.06),  # near black
        (0.50, 0.15, 0.10),  # burnt sienna
    ],
}


def get_palette(name: str) -> list[tuple[float, float, float]]:
    """RGB tuples [0,1] for the named palette. Raises KeyError if not found."""
    try:
        return list(_PALETTES[name])
    except KeyError:
        raise KeyError(f"Unknown palette: {name!r}. Available: {list_palettes()}")


def list_palettes() -> list[str]:
    """Available palette names."""
    return list(_PALETTES.keys())
