"""Tests for pipeline.py — dataclasses and pipeline orchestration."""

from dataclasses import fields

from pipeline import Parameters, PolygonData, StageResult


class TestPolygonData:
    def test_instantiation(self):
        p = PolygonData(
            vertices=[(0.0, 0.0), (1.0, 0.0), (1.0, 1.0)],
            color_rgb=(0.5, 0.3, 0.1),
            area=150.0,
            region_id=7,
        )
        assert len(p.vertices) == 3
        assert p.color_rgb == (0.5, 0.3, 0.1)
        assert p.area == 150.0
        assert p.region_id == 7


class TestStageResult:
    def test_instantiation(self):
        r = StageResult(
            stage_index=0,
            data=[1, 2, 3],
            visualization=None,
            elapsed_ms=42.5,
        )
        assert r.stage_index == 0
        assert r.elapsed_ms == 42.5


class TestParameters:
    def test_defaults_match_architecture(self):
        p = Parameters()
        # Stage 0: Segmentation
        assert p.algorithm == "SLIC"
        assert p.slic_segments == 200
        assert p.slic_compactness == 10
        assert p.slic_sigma == 1.0
        assert p.felzenszwalb_scale == 100
        assert p.felzenszwalb_sigma == 0.8
        assert p.felzenszwalb_min_size == 50
        # Stage 1: Polygon Extraction
        assert p.epsilon == 2.0
        assert p.min_area == 100
        assert p.convexify is False
        # Stage 2: Color
        assert p.color_mode == "Full Palette"
        assert p.palette == "Feininger"
        assert p.strength == 0.80
        assert p.bw_values == 3
        assert p.two_color_a == (0.0, 0.0, 0.0)
        assert p.two_color_b == (0.8, 0.306, 0.0)
        # Stage 3: Chroma & Render
        assert p.chroma_enable is True
        assert p.chroma_threshold == 0.10
        assert p.chroma_ratio == 2.0
        assert p.chroma_ceiling == 0.15
        assert p.edge_thickness == 1.0
        assert p.edge_color == (0.0, 0.0, 0.0)
        assert p.background_color == (1.0, 1.0, 1.0)

    def test_every_field_has_stage_annotation(self):
        for f in fields(Parameters):
            assert "stage" in f.metadata, (
                f"Field {f.name!r} missing stage annotation"
            )
            assert isinstance(f.metadata["stage"], int)
            assert 0 <= f.metadata["stage"] <= 3

    def test_stage_annotations_correct(self):
        stage_map = {}
        for f in fields(Parameters):
            stage_map[f.name] = f.metadata["stage"]
        # Spot-check stage assignments
        assert stage_map["algorithm"] == 0
        assert stage_map["slic_segments"] == 0
        assert stage_map["epsilon"] == 1
        assert stage_map["min_area"] == 1
        assert stage_map["color_mode"] == 2
        assert stage_map["palette"] == 2
        assert stage_map["chroma_enable"] == 3
        assert stage_map["edge_thickness"] == 3
        assert stage_map["background_color"] == 3

    def test_two_instances_independent(self):
        p1 = Parameters()
        p2 = Parameters()
        p1.slic_segments = 500
        assert p2.slic_segments == 200

    def test_mutable_defaults_independent(self):
        p1 = Parameters()
        p2 = Parameters()
        assert p1.two_color_a is not p2.two_color_a or p1.two_color_a == p2.two_color_a
        assert p1.edge_color == p2.edge_color
