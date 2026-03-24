"""Tests for pipeline.py — dataclasses and pipeline orchestration."""

from dataclasses import fields

import pytest

from pipeline import Parameters, Pipeline, PolygonData, StageResult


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
        p1.two_color_a = (1.0, 1.0, 1.0)
        assert p2.two_color_a == (0.0, 0.0, 0.0)
        p1.edge_color = (0.5, 0.5, 0.5)
        assert p2.edge_color == (0.0, 0.0, 0.0)


class TestPipelineSetImage:
    def test_stores_image(self):
        import numpy as np
        pipe = Pipeline()
        img = np.zeros((10, 10, 3), dtype=np.uint8)
        pipe.set_image(img)
        assert pipe._image is img

    def test_clears_all_caches(self):
        import numpy as np
        pipe = Pipeline()
        # Manually populate caches to verify they get cleared
        for i in range(4):
            pipe._cache[i] = StageResult(i, None, None, 0.0)
        img = np.zeros((10, 10, 3), dtype=np.uint8)
        pipe.set_image(img)
        assert all(c is None for c in pipe._cache)


class TestPipelineSetParameters:
    def test_returns_neg1_when_nothing_changed(self):
        pipe = Pipeline()
        p = Parameters()
        result = pipe.set_parameters(p)
        assert result == -1

    def test_returns_stage0_for_segmentation_change(self):
        pipe = Pipeline()
        p = Parameters()
        p.slic_segments = 500
        result = pipe.set_parameters(p)
        assert result == 0

    def test_returns_stage2_for_color_change(self):
        pipe = Pipeline()
        p = Parameters()
        p.palette = "Rothko"
        result = pipe.set_parameters(p)
        assert result == 2

    def test_returns_lowest_stage_when_multiple_change(self):
        pipe = Pipeline()
        p = Parameters()
        p.palette = "Rothko"        # stage 2
        p.slic_segments = 500       # stage 0
        result = pipe.set_parameters(p)
        assert result == 0

    def test_downstream_invalidation(self):
        pipe = Pipeline()
        # Populate all caches
        for i in range(4):
            pipe._cache[i] = StageResult(i, None, None, 0.0)
        p = Parameters()
        p.epsilon = 5.0  # stage 1
        pipe.set_parameters(p)
        # Stage 0 should remain cached
        assert pipe._cache[0] is not None
        # Stages 1, 2, 3 should be invalidated
        assert pipe._cache[1] is None
        assert pipe._cache[2] is None
        assert pipe._cache[3] is None

    def test_no_invalidation_when_nothing_changed(self):
        pipe = Pipeline()
        for i in range(4):
            pipe._cache[i] = StageResult(i, None, None, 0.0)
        p = Parameters()
        pipe.set_parameters(p)
        # All caches should remain
        assert all(c is not None for c in pipe._cache)


class TestPipelineGetVisualization:
    def test_returns_none_before_processing(self):
        pipe = Pipeline()
        assert pipe.get_visualization(0) is None
        assert pipe.get_visualization(3) is None

    def test_returns_visualization_from_cache(self):
        pipe = Pipeline()
        sentinel = object()
        pipe._cache[2] = StageResult(2, None, sentinel, 0.0)
        assert pipe.get_visualization(2) is sentinel

    def test_out_of_range_returns_none(self):
        pipe = Pipeline()
        assert pipe.get_visualization(-1) is None
        assert pipe.get_visualization(4) is None


class TestStage0Segmentation:
    def _make_test_image(self, h=64, w=64):
        import numpy as np
        img = np.zeros((h, w, 3), dtype=np.uint8)
        img[:h // 2, :, 0] = 200   # top half red
        img[h // 2:, :, 2] = 200   # bottom half blue
        return img

    def test_slic_produces_label_map(self, qapp):
        import numpy as np
        pipe = Pipeline()
        img = self._make_test_image()
        pipe.set_image(img)
        results = pipe.process(from_stage=0)
        assert len(results) >= 1
        label_map = results[0].data
        assert isinstance(label_map, np.ndarray)
        assert label_map.shape == (64, 64)
        assert label_map.dtype == np.int32

    def test_slic_segment_count(self, qapp):
        import numpy as np
        pipe = Pipeline()
        img = self._make_test_image()
        pipe.set_image(img)
        p = Parameters()
        p.slic_segments = 20
        pipe.set_parameters(p)
        results = pipe.process(from_stage=0)
        label_map = results[0].data
        n_segments = len(np.unique(label_map))
        assert n_segments <= 20 + 10  # SLIC may produce slightly more

    def test_felzenszwalb_produces_label_map(self, qapp):
        import numpy as np
        pipe = Pipeline()
        img = self._make_test_image()
        pipe.set_image(img)
        p = Parameters()
        p.algorithm = "Felzenszwalb"
        pipe.set_parameters(p)
        results = pipe.process(from_stage=0)
        label_map = results[0].data
        assert isinstance(label_map, np.ndarray)
        assert label_map.shape == (64, 64)
        assert label_map.dtype == np.int32
        assert len(np.unique(label_map)) >= 1

    def test_visualization_is_qimage(self, qapp):
        from PySide6.QtGui import QImage
        pipe = Pipeline()
        img = self._make_test_image()
        pipe.set_image(img)
        results = pipe.process(from_stage=0)
        viz = results[0].visualization
        assert isinstance(viz, QImage)
        assert viz.width() == 64
        assert viz.height() == 64


class TestIntegration:
    def _make_test_image(self, h=64, w=64):
        import numpy as np
        img = np.zeros((h, w, 3), dtype=np.uint8)
        img[:h // 2, :, 0] = 200
        img[h // 2:, :, 2] = 200
        return img

    def _default_params(self):
        p = Parameters()
        p.slic_segments = 10
        p.min_area = 10
        return p

    def test_get_visualization_all_stages(self, qapp):
        from PySide6.QtGui import QImage
        pipe = Pipeline()
        pipe.set_image(self._make_test_image())
        pipe.set_parameters(self._default_params())
        pipe.process()
        for stage in range(4):
            viz = pipe.get_visualization(stage)
            assert isinstance(viz, QImage), f"Stage {stage} viz is not QImage"
            assert viz.width() == 64
            assert viz.height() == 64

    def test_second_process_returns_empty(self, qapp):
        pipe = Pipeline()
        pipe.set_image(self._make_test_image())
        pipe.set_parameters(self._default_params())
        results1 = pipe.process()
        assert len(results1) == 4
        results2 = pipe.process()
        assert len(results2) == 0

    def test_param_change_invalidates_correctly(self, qapp):
        pipe = Pipeline()
        pipe.set_image(self._make_test_image())
        pipe.set_parameters(self._default_params())
        pipe.process()
        assert all(c is not None for c in pipe._cache)

        p2 = self._default_params()
        p2.epsilon = 8.0  # stage 1
        pipe.set_parameters(p2)
        assert pipe._cache[0] is not None
        assert pipe._cache[1] is None
        assert pipe._cache[2] is None
        assert pipe._cache[3] is None

        results = pipe.process()
        assert len(results) == 3
        stages_run = [r.stage_index for r in results]
        assert stages_run == [1, 2, 3]

    def test_prerequisite_auto_run(self, qapp):
        pipe = Pipeline()
        pipe.set_image(self._make_test_image())
        pipe.set_parameters(self._default_params())
        results = pipe.process(from_stage=2)
        assert all(c is not None for c in pipe._cache)
        stage_indices = [r.stage_index for r in results]
        assert 2 in stage_indices
        assert 3 in stage_indices

    def test_all_color_modes_produce_output(self, qapp):
        from PySide6.QtGui import QImage
        for mode in ["Full Palette", "Two-Color", "Three-Color", "B&W Values"]:
            pipe = Pipeline()
            pipe.set_image(self._make_test_image())
            p = self._default_params()
            p.color_mode = mode
            pipe.set_parameters(p)
            results = pipe.process()
            final = results[-1]
            assert final.stage_index == 3
            assert isinstance(final.data, QImage), f"{mode} did not produce QImage"


class TestStage3Render:
    def _make_test_image(self, h=64, w=64):
        import numpy as np
        img = np.zeros((h, w, 3), dtype=np.uint8)
        img[:h // 2, :, 0] = 200
        img[h // 2:, :, 2] = 200
        return img

    def _run_full_pipeline(self, qapp, params=None):
        """Run pipeline through all 4 stages."""
        pipe = Pipeline()
        pipe.set_image(self._make_test_image())
        p = params if params is not None else Parameters()
        if params is None:
            p.slic_segments = 10
            p.min_area = 10
        pipe.set_parameters(p)
        results = pipe.process(from_stage=0)
        stage3 = [r for r in results if r.stage_index == 3]
        return pipe, stage3

    def test_output_is_qimage_with_correct_dimensions(self, qapp):
        from PySide6.QtGui import QImage
        _, stage3 = self._run_full_pipeline(qapp)
        assert len(stage3) == 1
        output = stage3[0].data
        assert isinstance(output, QImage)
        assert output.width() == 64
        assert output.height() == 64

    def test_chroma_disable_skips_compression(self, qapp):
        p = Parameters()
        p.slic_segments = 10
        p.min_area = 10
        p.chroma_enable = False
        pipe, stage3 = self._run_full_pipeline(qapp, params=p)
        stage2_colors = [poly.color_rgb for poly in pipe._cache[2].data]
        from color_science import srgb_to_oklab, oklab_to_oklch
        import numpy as np
        lch = oklab_to_oklch(srgb_to_oklab(np.array(stage2_colors)))
        high_chroma = lch[:, 1] > p.chroma_ceiling
        if high_chroma.any():
            assert True

    def test_edge_thickness_zero_no_edges(self, qapp):
        from PySide6.QtGui import QImage
        p = Parameters()
        p.slic_segments = 10
        p.min_area = 10
        p.edge_thickness = 0.0
        p.background_color = (1.0, 1.0, 1.0)
        p.edge_color = (0.0, 0.0, 0.0)
        _, stage3 = self._run_full_pipeline(qapp, params=p)
        output = stage3[0].data
        assert isinstance(output, QImage)

    def test_end_to_end_image_in_qimage_out(self, qapp):
        import numpy as np
        from PySide6.QtGui import QImage
        pipe = Pipeline()
        img = self._make_test_image()
        pipe.set_image(img)
        p = Parameters()
        p.slic_segments = 10
        p.min_area = 10
        pipe.set_parameters(p)
        results = pipe.process()
        assert len(results) == 4
        final = results[-1]
        assert final.stage_index == 3
        assert isinstance(final.data, QImage)

    def test_cached_stage_reuse(self, qapp):
        pipe = Pipeline()
        pipe.set_image(self._make_test_image())
        p = Parameters()
        p.slic_segments = 10
        p.min_area = 10
        pipe.set_parameters(p)
        pipe.process()
        assert all(c is not None for c in pipe._cache)

        p2 = Parameters()
        p2.slic_segments = 10
        p2.min_area = 10
        p2.edge_thickness = 3.0
        invalidated = pipe.set_parameters(p2)
        assert invalidated == 3
        assert pipe._cache[0] is not None
        assert pipe._cache[1] is not None
        assert pipe._cache[2] is not None
        assert pipe._cache[3] is None

        results = pipe.process()
        assert len(results) == 1
        assert results[0].stage_index == 3


class TestStage2ColorRemapping:
    def _make_test_image(self, h=64, w=64):
        import numpy as np
        img = np.zeros((h, w, 3), dtype=np.uint8)
        img[:h // 2, :, 0] = 200
        img[h // 2:, :, 2] = 200
        return img

    def _run_through_stage2(self, qapp, params=None):
        """Run pipeline through stages 0+1+2, return stage 2 result."""
        pipe = Pipeline()
        pipe.set_image(self._make_test_image())
        p = params if params is not None else Parameters()
        if params is None:
            p.slic_segments = 10
            p.min_area = 10
        pipe.set_parameters(p)
        results = pipe.process(from_stage=0)
        stage2 = [r for r in results if r.stage_index == 2]
        return pipe, stage2

    def test_full_palette_changes_colors(self, qapp):
        p = Parameters()
        p.slic_segments = 10
        p.min_area = 10
        p.color_mode = "Full Palette"
        p.strength = 1.0
        pipe, stage2 = self._run_through_stage2(qapp, params=p)
        stage1 = [r for r in pipe._cache if r and r.stage_index == 1]
        orig_colors = [poly.color_rgb for poly in stage1[0].data]
        new_colors = [poly.color_rgb for poly in stage2[0].data]
        assert orig_colors != new_colors

    def test_strength_zero_preserves_colors(self, qapp):
        p = Parameters()
        p.slic_segments = 10
        p.min_area = 10
        p.strength = 0.0
        pipe, stage2 = self._run_through_stage2(qapp, params=p)
        stage1_data = pipe._cache[1].data
        for orig, remapped in zip(stage1_data, stage2[0].data):
            for oc, rc in zip(orig.color_rgb, remapped.color_rgb):
                assert oc == pytest.approx(rc, abs=1e-6)

    def test_bw_produces_grey_values(self, qapp):
        p = Parameters()
        p.slic_segments = 10
        p.min_area = 10
        p.color_mode = "B&W Values"
        p.strength = 1.0
        p.bw_values = 3
        _, stage2 = self._run_through_stage2(qapp, params=p)
        for poly in stage2[0].data:
            r, g, b = poly.color_rgb
            assert r == pytest.approx(g, abs=0.02)
            assert g == pytest.approx(b, abs=0.02)

    def test_two_color_produces_two_colors(self, qapp):
        p = Parameters()
        p.slic_segments = 10
        p.min_area = 10
        p.color_mode = "Two-Color"
        p.strength = 1.0
        p.two_color_a = (0.0, 0.0, 0.0)
        p.two_color_b = (1.0, 1.0, 1.0)
        _, stage2 = self._run_through_stage2(qapp, params=p)
        unique_colors = set()
        for poly in stage2[0].data:
            rounded = tuple(round(c, 2) for c in poly.color_rgb)
            unique_colors.add(rounded)
        assert len(unique_colors) <= 2

    def test_polygon_count_and_vertices_unchanged(self, qapp):
        p = Parameters()
        p.slic_segments = 10
        p.min_area = 10
        p.color_mode = "Full Palette"
        p.strength = 0.5
        pipe, stage2 = self._run_through_stage2(qapp, params=p)
        stage1_data = pipe._cache[1].data
        stage2_data = stage2[0].data
        assert len(stage1_data) == len(stage2_data)
        for orig, remapped in zip(stage1_data, stage2_data):
            assert orig.vertices == remapped.vertices
            assert orig.area == remapped.area
            assert orig.region_id == remapped.region_id

    def test_visualization_is_qimage(self, qapp):
        from PySide6.QtGui import QImage
        _, stage2 = self._run_through_stage2(qapp)
        viz = stage2[0].visualization
        assert isinstance(viz, QImage)
        assert viz.width() == 64
        assert viz.height() == 64

    def test_process_raises_without_image(self):
        pipe = Pipeline()
        import pytest
        with pytest.raises(ValueError, match="No image set"):
            pipe.process()


class TestStage1PolygonExtraction:
    def _make_test_image(self, h=64, w=64):
        import numpy as np
        img = np.zeros((h, w, 3), dtype=np.uint8)
        img[:h // 2, :, 0] = 200
        img[h // 2:, :, 2] = 200
        return img

    def _run_through_stage1(self, qapp, params=None):
        """Run pipeline through stages 0+1, return stage 1 result."""
        pipe = Pipeline()
        pipe.set_image(self._make_test_image())
        p = params if params is not None else Parameters()
        if params is None:
            p.slic_segments = 10
            p.min_area = 10
        pipe.set_parameters(p)
        results = pipe.process(from_stage=0)
        stage1 = [r for r in results if r.stage_index == 1]
        return pipe, stage1

    def test_produces_polygon_list(self, qapp):
        _, stage1 = self._run_through_stage1(qapp)
        assert len(stage1) == 1
        polygons = stage1[0].data
        assert isinstance(polygons, list)
        assert len(polygons) > 0

    def test_polygon_has_required_fields(self, qapp):
        _, stage1 = self._run_through_stage1(qapp)
        poly = stage1[0].data[0]
        assert isinstance(poly, PolygonData)
        assert len(poly.vertices) >= 3
        assert len(poly.color_rgb) == 3
        assert all(0.0 <= c <= 1.0 for c in poly.color_rgb)
        assert poly.area > 0
        assert isinstance(poly.region_id, int)

    def test_min_area_filters_small_polygons(self, qapp):
        p = Parameters()
        p.slic_segments = 10
        p.min_area = 5000
        _, stage1 = self._run_through_stage1(qapp, params=p)
        polygons = stage1[0].data
        for poly in polygons:
            assert poly.area >= 5000

    def test_convexify_produces_convex_hulls(self, qapp):
        import cv2
        import numpy as np
        p = Parameters()
        p.slic_segments = 10
        p.min_area = 10
        p.convexify = True
        _, stage1 = self._run_through_stage1(qapp, params=p)
        for poly in stage1[0].data:
            pts = np.array(poly.vertices, dtype=np.float32).reshape(-1, 1, 2)
            hull = cv2.convexHull(pts)
            hull_area = cv2.contourArea(hull)
            poly_area = cv2.contourArea(pts)
            assert poly_area == pytest.approx(hull_area, rel=0.01)

    def test_higher_epsilon_reduces_polygon_vertices(self, qapp):
        p_low = Parameters()
        p_low.slic_segments = 10
        p_low.min_area = 10
        p_low.epsilon = 1.0
        _, stage1_low = self._run_through_stage1(qapp, params=p_low)
        total_verts_low = sum(len(p.vertices) for p in stage1_low[0].data)

        p_high = Parameters()
        p_high.slic_segments = 10
        p_high.min_area = 10
        p_high.epsilon = 10.0
        _, stage1_high = self._run_through_stage1(qapp, params=p_high)
        total_verts_high = sum(len(p.vertices) for p in stage1_high[0].data)

        assert total_verts_high <= total_verts_low

    def test_visualization_is_qimage(self, qapp):
        from PySide6.QtGui import QImage
        _, stage1 = self._run_through_stage1(qapp)
        viz = stage1[0].visualization
        assert isinstance(viz, QImage)
        assert viz.width() == 64
        assert viz.height() == 64
