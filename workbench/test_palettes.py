"""Tests for palettes.py — palette definitions and API."""

import pytest

from palettes import get_palette, list_palettes


class TestListPalettes:
    def test_returns_exactly_five(self):
        names = list_palettes()
        assert len(names) == 5

    def test_expected_names_present(self):
        names = list_palettes()
        for expected in ["Feininger", "Picasso Blue", "Midcentury", "Van Gogh", "Rothko"]:
            assert expected in names, f"{expected!r} missing from palette list"

    def test_returns_list_of_strings(self):
        names = list_palettes()
        assert isinstance(names, list)
        assert all(isinstance(n, str) for n in names)


class TestGetPalette:
    def test_feininger_returns_rgb_tuples(self):
        palette = get_palette("Feininger")
        assert isinstance(palette, list)
        assert len(palette) >= 3
        for color in palette:
            assert isinstance(color, tuple)
            assert len(color) == 3

    def test_unknown_raises_keyerror(self):
        with pytest.raises(KeyError):
            get_palette("nonexistent")

    def test_every_palette_has_at_least_three_colors(self):
        for name in list_palettes():
            palette = get_palette(name)
            assert len(palette) >= 3, f"Palette {name!r} has only {len(palette)} colors"

    def test_all_values_in_zero_one_range(self):
        for name in list_palettes():
            palette = get_palette(name)
            for i, color in enumerate(palette):
                for j, component in enumerate(color):
                    assert isinstance(component, float), (
                        f"{name}[{i}][{j}] is {type(component).__name__}, expected float"
                    )
                    assert 0.0 <= component <= 1.0, (
                        f"{name}[{i}][{j}] = {component}, out of [0,1] range"
                    )

    def test_returns_copy_not_reference(self):
        p1 = get_palette("Feininger")
        p2 = get_palette("Feininger")
        assert p1 == p2
        assert p1 is not p2
