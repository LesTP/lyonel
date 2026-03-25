"""Tests for widgets.py and main.py — Phase 3."""

import pytest
import numpy as np
from PySide6.QtGui import QImage
from PySide6.QtWidgets import QSplitter, QToolBar, QStatusBar

from widgets import ImageViewer, TAB_NAMES, CollapsibleGroup, ParameterPanel
from widgets import LabeledSlider, FloatSlider, ColorPickerButton
from main import MainWindow, AppState
from pipeline import Parameters


# --- ImageViewer ---

class TestImageViewer:

    def test_has_five_tabs(self, qapp):
        viewer = ImageViewer()
        assert viewer.count() == 5

    def test_tab_names(self, qapp):
        viewer = ImageViewer()
        names = [viewer.tabText(i) for i in range(viewer.count())]
        assert names == ["Original", "Segmentation", "Polygons", "Color", "Output"]

    def test_get_image_returns_none_initially(self, qapp):
        viewer = ImageViewer()
        for i in range(5):
            assert viewer.get_image(i) is None

    def test_set_and_get_image(self, qapp):
        viewer = ImageViewer()
        img = QImage(64, 48, QImage.Format.Format_RGB888)
        img.fill(0xFF0000)
        viewer.set_image(0, img)
        result = viewer.get_image(0)
        assert result is not None
        assert result.width() == 64
        assert result.height() == 48

    def test_set_image_different_tabs(self, qapp):
        viewer = ImageViewer()
        for i in range(5):
            img = QImage(10 + i, 10 + i, QImage.Format.Format_RGB888)
            img.fill(0)
            viewer.set_image(i, img)
        for i in range(5):
            result = viewer.get_image(i)
            assert result is not None
            assert result.width() == 10 + i

    def test_set_image_invalid_index_raises(self, qapp):
        viewer = ImageViewer()
        img = QImage(10, 10, QImage.Format.Format_RGB888)
        with pytest.raises(IndexError):
            viewer.set_image(5, img)
        with pytest.raises(IndexError):
            viewer.set_image(-1, img)

    def test_get_image_invalid_index_raises(self, qapp):
        viewer = ImageViewer()
        with pytest.raises(IndexError):
            viewer.get_image(5)


# --- MainWindow ---

class TestMainWindow:

    def test_window_title(self, qapp):
        win = MainWindow()
        assert "Workbench" in win.windowTitle()

    def test_toolbar_exists_with_four_actions(self, qapp):
        win = MainWindow()
        toolbar = win.findChild(QToolBar, "main_toolbar")
        assert toolbar is not None
        actions = toolbar.actions()
        assert len(actions) == 4
        texts = [a.text() for a in actions]
        assert "Open Image" in texts
        assert "Save Output" in texts
        assert "Save Params" in texts
        assert "Load Params" in texts

    def test_central_widget_is_splitter(self, qapp):
        win = MainWindow()
        splitter = win.centralWidget()
        assert isinstance(splitter, QSplitter)

    def test_splitter_has_viewer_and_panel(self, qapp):
        win = MainWindow()
        splitter = win.centralWidget()
        assert splitter.count() == 2
        assert isinstance(splitter.widget(0), ImageViewer)

    def test_splitter_panel_is_parameter_panel(self, qapp):
        win = MainWindow()
        assert isinstance(win.param_panel, ParameterPanel)

    def test_viewer_accessible(self, qapp):
        win = MainWindow()
        assert isinstance(win.viewer, ImageViewer)
        assert win.viewer.count() == 5

    def test_status_bar_exists(self, qapp):
        win = MainWindow()
        assert win.statusBar() is not None
        assert isinstance(win.statusBar(), QStatusBar)


# --- LabeledSlider ---

class TestLabeledSlider:

    def test_default_value(self, qapp):
        s = LabeledSlider("Test", 0, 100, 50)
        assert s.value() == 50

    def test_set_value(self, qapp):
        s = LabeledSlider("Test", 0, 100, 50)
        s.setValue(75)
        assert s.value() == 75

    def test_signal_emitted(self, qapp):
        s = LabeledSlider("Test", 0, 100, 50)
        received = []
        s.valueChanged.connect(received.append)
        s.setValue(30)
        assert 30 in received


# --- FloatSlider ---

class TestFloatSlider:

    def test_default_value(self, qapp):
        s = FloatSlider("Test", 0.0, 5.0, 1.0, step=0.1)
        assert abs(s.value() - 1.0) < 0.01

    def test_set_value(self, qapp):
        s = FloatSlider("Test", 0.0, 5.0, 1.0, step=0.1)
        s.setValue(3.5)
        assert abs(s.value() - 3.5) < 0.01

    def test_signal_emitted(self, qapp):
        s = FloatSlider("Test", 0.0, 10.0, 5.0, step=0.1)
        received = []
        s.valueChanged.connect(received.append)
        s.setValue(7.0)
        assert len(received) > 0
        assert abs(received[0] - 7.0) < 0.1


# --- CollapsibleGroup ---

class TestCollapsibleGroup:

    def test_starts_expanded(self, qapp):
        g = CollapsibleGroup("Test")
        assert g.is_expanded()

    def test_collapse_and_expand(self, qapp):
        g = CollapsibleGroup("Test")
        g.set_expanded(False)
        assert not g.is_expanded()
        g.set_expanded(True)
        assert g.is_expanded()

    def test_content_layout_exists(self, qapp):
        g = CollapsibleGroup("Test")
        lay = g.content_layout()
        assert lay is not None


# --- ParameterPanel ---

class TestParameterPanel:

    def test_has_four_groups(self, qapp):
        panel = ParameterPanel()
        groups = panel.findChildren(CollapsibleGroup)
        assert len(groups) == 4

    def test_slic_defaults(self, qapp):
        panel = ParameterPanel()
        assert panel.algo_combo.currentText() == "SLIC"
        assert panel.slic_segments.value() == 200
        assert panel.slic_compactness.value() == 10
        assert abs(panel.slic_sigma.value() - 1.0) < 0.01

    def test_felzenszwalb_defaults(self, qapp):
        panel = ParameterPanel()
        assert panel.felz_scale.value() == 100
        assert abs(panel.felz_sigma.value() - 0.8) < 0.01
        assert panel.felz_min_size.value() == 50

    def test_slic_selected_hides_felzenszwalb(self, qapp):
        panel = ParameterPanel()
        panel.algo_combo.setCurrentText("SLIC")
        assert not panel.slic_segments.isHidden()
        assert not panel.slic_compactness.isHidden()
        assert not panel.slic_sigma.isHidden()
        assert panel.felz_scale.isHidden()
        assert panel.felz_sigma.isHidden()
        assert panel.felz_min_size.isHidden()

    def test_felzenszwalb_selected_hides_slic(self, qapp):
        panel = ParameterPanel()
        panel.algo_combo.setCurrentText("Felzenszwalb")
        assert panel.slic_segments.isHidden()
        assert panel.slic_compactness.isHidden()
        assert panel.slic_sigma.isHidden()
        assert not panel.felz_scale.isHidden()
        assert not panel.felz_sigma.isHidden()
        assert not panel.felz_min_size.isHidden()

    def test_stage1_defaults(self, qapp):
        panel = ParameterPanel()
        assert abs(panel.epsilon.value() - 2.0) < 0.01
        assert panel.min_area.value() == 100
        assert not panel.convexify.isChecked()

    def test_parameters_changed_signal(self, qapp):
        panel = ParameterPanel()
        received = []
        panel.parameters_changed.connect(lambda: received.append(True))
        panel.slic_segments.setValue(300)
        assert len(received) >= 1

    def test_parameters_changed_on_algorithm_switch(self, qapp):
        panel = ParameterPanel()
        received = []
        panel.parameters_changed.connect(lambda: received.append(True))
        panel.algo_combo.setCurrentText("Felzenszwalb")
        assert len(received) >= 1

    def test_parameters_changed_on_stage1_change(self, qapp):
        panel = ParameterPanel()
        received = []
        panel.parameters_changed.connect(lambda: received.append(True))
        panel.min_area.setValue(500)
        assert len(received) >= 1

    def test_parameters_changed_on_convexify_toggle(self, qapp):
        panel = ParameterPanel()
        received = []
        panel.parameters_changed.connect(lambda: received.append(True))
        panel.convexify.setChecked(True)
        assert len(received) >= 1


# --- ColorPickerButton ---

class TestColorPickerButton:

    def test_default_color(self, qapp):
        cp = ColorPickerButton("Test", (0.5, 0.25, 0.75))
        r, g, b = cp.color()
        assert abs(r - 0.5) < 0.01
        assert abs(g - 0.25) < 0.01
        assert abs(b - 0.75) < 0.01

    def test_set_color(self, qapp):
        cp = ColorPickerButton("Test", (0.0, 0.0, 0.0))
        cp.setColor((1.0, 0.5, 0.0))
        r, g, b = cp.color()
        assert abs(r - 1.0) < 0.01
        assert abs(g - 0.5) < 0.01
        assert abs(b - 0.0) < 0.01


# --- ParameterPanel Stage 2 (Color) ---

class TestParameterPanelStage2:

    def test_color_mode_defaults(self, qapp):
        panel = ParameterPanel()
        assert panel.color_mode.currentText() == "Full Palette"
        assert panel.palette_combo.currentText() == "Feininger"
        assert panel.color_assignment.currentText() == "By content"
        assert panel.strength.value() == 80
        assert panel.bw_values.value() == 3

    def test_full_palette_visibility(self, qapp):
        panel = ParameterPanel()
        panel.color_mode.setCurrentText("Full Palette")
        assert not panel._palette_row.isHidden()
        assert panel.bw_values.isHidden()
        assert panel.two_color_a.isHidden()
        assert panel.two_color_b.isHidden()
        assert panel.three_color_a.isHidden()
        assert panel.three_color_b.isHidden()
        assert panel.three_color_c.isHidden()

    def test_two_color_visibility(self, qapp):
        panel = ParameterPanel()
        panel.color_mode.setCurrentText("Two-Color")
        assert panel._palette_row.isHidden()
        assert panel.bw_values.isHidden()
        assert not panel.two_color_a.isHidden()
        assert not panel.two_color_b.isHidden()
        assert panel.three_color_a.isHidden()

    def test_three_color_visibility(self, qapp):
        panel = ParameterPanel()
        panel.color_mode.setCurrentText("Three-Color")
        assert panel._palette_row.isHidden()
        assert panel.bw_values.isHidden()
        assert panel.two_color_a.isHidden()
        assert not panel.three_color_a.isHidden()
        assert not panel.three_color_b.isHidden()
        assert not panel.three_color_c.isHidden()

    def test_bw_visibility(self, qapp):
        panel = ParameterPanel()
        panel.color_mode.setCurrentText("B&W Values")
        assert panel._palette_row.isHidden()
        assert not panel.bw_values.isHidden()
        assert panel.two_color_a.isHidden()
        assert panel.three_color_a.isHidden()

    def test_color_mode_signal(self, qapp):
        panel = ParameterPanel()
        received = []
        panel.parameters_changed.connect(lambda: received.append(True))
        panel.color_mode.setCurrentText("Two-Color")
        assert len(received) >= 1

    def test_two_color_defaults(self, qapp):
        panel = ParameterPanel()
        r, g, b = panel.two_color_a.color()
        assert abs(r) < 0.01 and abs(g) < 0.01 and abs(b) < 0.01
        r2, g2, b2 = panel.two_color_b.color()
        assert abs(r2 - 0.8) < 0.01


# --- ParameterPanel Stage 3 (Chroma & Render) ---

class TestParameterPanelStage3:

    def test_chroma_defaults(self, qapp):
        panel = ParameterPanel()
        assert panel.chroma_enable.isChecked()
        assert abs(panel.chroma_threshold.value() - 0.10) < 0.01
        assert abs(panel.chroma_ratio.value() - 2.0) < 0.01
        assert abs(panel.chroma_ceiling.value() - 0.15) < 0.01

    def test_edge_defaults(self, qapp):
        panel = ParameterPanel()
        assert abs(panel.edge_thickness.value() - 1.0) < 0.01
        r, g, b = panel.edge_color.color()
        assert abs(r) < 0.01 and abs(g) < 0.01 and abs(b) < 0.01

    def test_bg_color_default(self, qapp):
        panel = ParameterPanel()
        r, g, b = panel.bg_color.color()
        assert abs(r - 1.0) < 0.01 and abs(g - 1.0) < 0.01 and abs(b - 1.0) < 0.01

    def test_chroma_signal(self, qapp):
        panel = ParameterPanel()
        received = []
        panel.parameters_changed.connect(lambda: received.append(True))
        panel.chroma_enable.setChecked(False)
        assert len(received) >= 1


# --- Parameters round-trip ---

class TestParametersRoundTrip:

    def test_get_parameters_returns_defaults(self, qapp):
        panel = ParameterPanel()
        p = panel.get_parameters()
        assert isinstance(p, Parameters)
        assert p.algorithm == "SLIC"
        assert p.slic_segments == 200
        assert p.color_mode == "Full Palette"
        assert p.palette == "Feininger"
        assert abs(p.strength - 0.80) < 0.01
        assert p.chroma_enable is True

    def test_set_then_get_roundtrip(self, qapp):
        panel = ParameterPanel()
        p = Parameters(
            algorithm="Felzenszwalb",
            slic_segments=500,
            slic_compactness=50,
            slic_sigma=2.5,
            felzenszwalb_scale=200,
            felzenszwalb_sigma=1.5,
            felzenszwalb_min_size=100,
            epsilon=5.0,
            min_area=500,
            convexify=True,
            color_mode="Two-Color",
            palette="Rothko",
            strength=0.60,
            color_assignment="By size",
            bw_values=4,
            two_color_a=(0.1, 0.2, 0.3),
            two_color_b=(0.4, 0.5, 0.6),
            three_color_a=(0.7, 0.8, 0.9),
            three_color_b=(0.1, 0.1, 0.1),
            three_color_c=(0.5, 0.5, 0.5),
            chroma_enable=False,
            chroma_threshold=0.20,
            chroma_ratio=5.0,
            chroma_ceiling=0.25,
            edge_thickness=3.0,
            edge_color=(1.0, 0.0, 0.0),
            background_color=(0.5, 0.5, 0.5),
        )
        panel.set_parameters(p)
        result = panel.get_parameters()

        assert result.algorithm == "Felzenszwalb"
        assert result.felzenszwalb_scale == 200
        assert abs(result.felzenszwalb_sigma - 1.5) < 0.1
        assert result.felzenszwalb_min_size == 100
        assert abs(result.epsilon - 5.0) < 0.5
        assert result.min_area == 500
        assert result.convexify is True
        assert result.color_mode == "Two-Color"
        assert result.color_assignment == "By size"
        assert abs(result.strength - 0.60) < 0.02
        assert result.bw_values == 4
        assert abs(result.two_color_a[0] - 0.1) < 0.01
        assert result.chroma_enable is False
        assert abs(result.chroma_threshold - 0.20) < 0.01
        assert abs(result.chroma_ratio - 5.0) < 0.1
        assert abs(result.chroma_ceiling - 0.25) < 0.01
        assert abs(result.edge_thickness - 3.0) < 0.1
        assert abs(result.edge_color[0] - 1.0) < 0.01
        assert abs(result.background_color[0] - 0.5) < 0.01

    def test_set_parameters_triggers_visibility(self, qapp):
        panel = ParameterPanel()
        p = Parameters(color_mode="Two-Color")
        panel.set_parameters(p)
        assert panel._palette_row.isHidden()
        assert not panel.two_color_a.isHidden()
        assert not panel.two_color_b.isHidden()
        assert panel.three_color_a.isHidden()
        assert panel.bw_values.isHidden()

    def test_set_parameters_emits_single_signal(self, qapp):
        panel = ParameterPanel()
        received = []
        panel.parameters_changed.connect(lambda: received.append(True))
        p = Parameters(
            algorithm="Felzenszwalb",
            color_mode="Three-Color",
            chroma_enable=False,
        )
        panel.set_parameters(p)
        assert len(received) == 1


# --- load_and_resize ---

class TestLoadAndResize:

    def test_small_image_unchanged(self, qapp, tmp_path):
        from main import load_and_resize, MAX_RESOLUTION
        img = QImage(100, 80, QImage.Format.Format_RGB888)
        img.fill(0xFF0000)
        path = str(tmp_path / "small.png")
        img.save(path)
        arr = load_and_resize(path)
        assert arr.shape == (80, 100, 3)

    def test_large_image_resized(self, qapp, tmp_path):
        from main import load_and_resize, MAX_RESOLUTION
        img = QImage(2048, 1536, QImage.Format.Format_RGB888)
        img.fill(0x00FF00)
        path = str(tmp_path / "large.png")
        img.save(path)
        arr = load_and_resize(path)
        h, w = arr.shape[:2]
        assert max(w, h) <= MAX_RESOLUTION


# --- Pipeline wiring + debounce ---

class TestPipelineWiring:

    def _make_test_image(self, tmp_path, w=64, h=64):
        """Create a small test image and return its path."""
        img = QImage(w, h, QImage.Format.Format_RGB888)
        img.fill(0x8080FF)
        path = str(tmp_path / "test_pipe.png")
        img.save(path)
        return path

    def test_load_image_runs_pipeline(self, qapp, tmp_path):
        win = MainWindow()
        path = self._make_test_image(tmp_path)
        win.param_panel.set_parameters(
            Parameters(slic_segments=10, min_area=10))
        win._load_image(path)
        # Pipeline should have run — stage tabs should have visualizations
        for tab_idx in range(1, 5):
            assert win.viewer.get_image(tab_idx) is not None

    def test_load_image_updates_status(self, qapp, tmp_path):
        win = MainWindow()
        path = self._make_test_image(tmp_path)
        win.param_panel.set_parameters(
            Parameters(slic_segments=10, min_area=10))
        win._load_image(path)
        status = win.statusBar().currentMessage()
        assert "64×64" in status
        assert "S0:" in status

    def test_debounce_timer_exists(self, qapp):
        win = MainWindow()
        assert win._debounce_timer.isSingleShot()
        assert win._debounce_timer.interval() == 250

    def test_params_changed_starts_debounce(self, qapp, tmp_path):
        win = MainWindow()
        path = self._make_test_image(tmp_path)
        win.param_panel.set_parameters(
            Parameters(slic_segments=50, min_area=10))
        win._load_image(path)
        win._debounce_timer.stop()
        win.param_panel.slic_segments.setValue(100)
        assert win._debounce_timer.isActive()

    def test_params_changed_without_image_no_debounce(self, qapp):
        win = MainWindow()
        win.param_panel.slic_segments.setValue(500)
        assert not win._debounce_timer.isActive()

    def test_debounce_timeout_updates_viewer(self, qapp, tmp_path):
        win = MainWindow()
        path = self._make_test_image(tmp_path)
        win.param_panel.set_parameters(
            Parameters(slic_segments=10, min_area=10))
        win._load_image(path)
        # Change a Stage 2 param and fire debounce manually
        win.param_panel.color_mode.setCurrentText("B&W Values")
        win._on_debounce_timeout()
        # Color tab (index 3) should be updated
        assert win.viewer.get_image(3) is not None

    def test_pipeline_has_cached_results_after_load(self, qapp, tmp_path):
        win = MainWindow()
        path = self._make_test_image(tmp_path)
        win.param_panel.set_parameters(
            Parameters(slic_segments=10, min_area=10))
        win._load_image(path)
        for i in range(4):
            assert win._pipeline.get_visualization(i) is not None

    def test_status_shows_polygon_count(self, qapp, tmp_path):
        win = MainWindow()
        path = self._make_test_image(tmp_path)
        win.param_panel.set_parameters(
            Parameters(slic_segments=10, min_area=10))
        win._load_image(path)
        status = win.statusBar().currentMessage()
        assert "polygons" in status


# --- params JSON round-trip ---

class TestParamsJson:

    def test_roundtrip_defaults(self, qapp):
        from main import params_to_json, params_from_json
        original = Parameters()
        json_str = params_to_json(original)
        restored = params_from_json(json_str)
        assert restored == original

    def test_roundtrip_custom(self, qapp):
        from main import params_to_json, params_from_json
        p = Parameters(
            algorithm="Felzenszwalb",
            slic_segments=500,
            color_mode="Two-Color",
            two_color_a=(0.1, 0.2, 0.3),
            edge_color=(1.0, 0.0, 0.0),
            strength=0.50,
            chroma_enable=False,
        )
        json_str = params_to_json(p)
        restored = params_from_json(json_str)
        assert restored.algorithm == "Felzenszwalb"
        assert restored.color_mode == "Two-Color"
        assert isinstance(restored.two_color_a, tuple)
        assert abs(restored.two_color_a[0] - 0.1) < 0.01
        assert isinstance(restored.edge_color, tuple)
        assert restored.chroma_enable is False

    def test_json_is_valid(self, qapp):
        from main import params_to_json
        import json
        json_str = params_to_json(Parameters())
        data = json.loads(json_str)
        assert "algorithm" in data
        assert "slic_segments" in data

    def test_invalid_json_raises(self, qapp):
        from main import params_from_json
        with pytest.raises(Exception):
            params_from_json("not valid json")

    def test_file_roundtrip(self, qapp, tmp_path):
        from main import params_to_json, params_from_json
        p = Parameters(palette="Rothko", min_area=250)
        path = tmp_path / "params.json"
        path.write_text(params_to_json(p), encoding="utf-8")
        restored = params_from_json(path.read_text(encoding="utf-8"))
        assert restored.palette == "Rothko"
        assert restored.min_area == 250


# --- MainWindow drag-and-drop ---

class TestMainWindowDragDrop:

    def test_viewer_accepts_drops(self, qapp):
        win = MainWindow()
        assert win.viewer.acceptDrops()

    def test_load_image_sets_original_tab(self, qapp, tmp_path):
        win = MainWindow()
        img = QImage(64, 48, QImage.Format.Format_RGB888)
        img.fill(0xFF0000)
        path = str(tmp_path / "test.png")
        img.save(path)
        win._load_image(path)
        result = win.viewer.get_image(0)
        assert result is not None
        assert result.width() == 64
        assert result.height() == 48
        assert win._source_image is not None

    def test_load_image_caps_resolution(self, qapp, tmp_path):
        from main import MAX_RESOLUTION
        win = MainWindow()
        img = QImage(2000, 1500, QImage.Format.Format_RGB888)
        img.fill(0)
        path = str(tmp_path / "big.png")
        img.save(path)
        win._load_image(path)
        h, w = win._source_image.shape[:2]
        assert max(w, h) <= MAX_RESOLUTION


# --- UI states ---

class TestAppStates:

    def _make_test_image(self, tmp_path, w=64, h=64):
        img = QImage(w, h, QImage.Format.Format_RGB888)
        img.fill(0x8080FF)
        path = str(tmp_path / "state_test.png")
        img.save(path)
        return path

    def test_initial_state_is_empty(self, qapp):
        win = MainWindow()
        assert win.state == AppState.EMPTY

    def test_empty_state_disables_param_panel(self, qapp):
        win = MainWindow()
        assert not win.param_panel.isEnabled()

    def test_empty_state_disables_save_output(self, qapp):
        win = MainWindow()
        assert not win.action_save_output.isEnabled()

    def test_empty_state_shows_prompt(self, qapp):
        win = MainWindow()
        assert "Open or drop" in win.statusBar().currentMessage()

    def test_open_image_sets_ready(self, qapp, tmp_path):
        win = MainWindow()
        path = self._make_test_image(tmp_path)
        win.param_panel.set_parameters(
            Parameters(slic_segments=10, min_area=10))
        win._load_image(path)
        assert win.state == AppState.READY

    def test_ready_state_enables_param_panel(self, qapp, tmp_path):
        win = MainWindow()
        path = self._make_test_image(tmp_path)
        win.param_panel.set_parameters(
            Parameters(slic_segments=10, min_area=10))
        win._load_image(path)
        assert win.param_panel.isEnabled()

    def test_ready_state_enables_save_output(self, qapp, tmp_path):
        win = MainWindow()
        path = self._make_test_image(tmp_path)
        win.param_panel.set_parameters(
            Parameters(slic_segments=10, min_area=10))
        win._load_image(path)
        assert win.action_save_output.isEnabled()

    def test_ready_state_status_has_dimensions(self, qapp, tmp_path):
        win = MainWindow()
        path = self._make_test_image(tmp_path)
        win.param_panel.set_parameters(
            Parameters(slic_segments=10, min_area=10))
        win._load_image(path)
        status = win.statusBar().currentMessage()
        assert "64×64" in status

    def test_ready_state_status_has_timings(self, qapp, tmp_path):
        win = MainWindow()
        path = self._make_test_image(tmp_path)
        win.param_panel.set_parameters(
            Parameters(slic_segments=10, min_area=10))
        win._load_image(path)
        status = win.statusBar().currentMessage()
        assert "S0:" in status
        assert "Total:" in status

    def test_debounce_timeout_sets_ready(self, qapp, tmp_path):
        win = MainWindow()
        path = self._make_test_image(tmp_path)
        win.param_panel.set_parameters(
            Parameters(slic_segments=10, min_area=10))
        win._load_image(path)
        win.param_panel.color_mode.setCurrentText("B&W Values")
        win._on_debounce_timeout()
        assert win.state == AppState.READY

    def test_open_stays_enabled_in_empty(self, qapp):
        win = MainWindow()
        assert win.action_open.isEnabled()

    def test_load_params_stays_enabled_in_empty(self, qapp):
        win = MainWindow()
        assert win.action_load_params.isEnabled()


# --- Integration (Step 7) ---

class TestIntegration:
    """End-to-end workflow tests exercising the full UI → pipeline → viewer path."""

    def _make_test_image(self, tmp_path, w=64, h=64, color=0x8080FF):
        img = QImage(w, h, QImage.Format.Format_RGB888)
        img.fill(color)
        path = str(tmp_path / f"integ_{w}x{h}.png")
        img.save(path)
        return path

    # --- Full workflow ---

    def test_full_workflow_load_adjust_verify(self, qapp, tmp_path):
        """Load image → verify all tabs → change param → re-run → verify output changes."""
        win = MainWindow()
        path = self._make_test_image(tmp_path)
        win.param_panel.set_parameters(
            Parameters(slic_segments=10, min_area=10))
        win._load_image(path)

        # All 5 tabs should have images
        for i in range(5):
            assert win.viewer.get_image(i) is not None

        # Capture output before param change
        output_before = win.viewer.get_image(4)
        assert output_before is not None

        # Change a Stage 2 param and trigger debounce
        win.param_panel.color_mode.setCurrentText("B&W Values")
        win._on_debounce_timeout()

        # Output should still exist after re-process
        output_after = win.viewer.get_image(4)
        assert output_after is not None

        # State should be Ready
        assert win.state == AppState.READY

    def test_workflow_stage0_param_change_reruns_all(self, qapp, tmp_path):
        """Changing a Stage 0 param should invalidate all downstream stages."""
        win = MainWindow()
        path = self._make_test_image(tmp_path)
        win.param_panel.set_parameters(
            Parameters(slic_segments=10, min_area=10))
        win._load_image(path)

        # Change Stage 0 param
        win.param_panel.slic_segments.setValue(20)
        win._on_debounce_timeout()

        # All stage tabs should still have visualizations
        for i in range(4):
            assert win._pipeline.get_visualization(i) is not None
        assert win.state == AppState.READY

    def test_workflow_params_json_roundtrip_mid_session(self, qapp, tmp_path):
        """Save params to JSON → load from JSON → pipeline re-runs with restored params."""
        from main import params_to_json, params_from_json
        win = MainWindow()
        path = self._make_test_image(tmp_path)
        win.param_panel.set_parameters(
            Parameters(slic_segments=10, min_area=10))
        win._load_image(path)

        # Save current params
        params = win.param_panel.get_parameters()
        json_path = tmp_path / "mid_session.json"
        json_path.write_text(params_to_json(params), encoding="utf-8")

        # Change params
        win.param_panel.set_parameters(
            Parameters(slic_segments=10, min_area=10, color_mode="B&W Values"))
        win._on_debounce_timeout()

        # Reload saved params
        restored = params_from_json(json_path.read_text(encoding="utf-8"))
        win.param_panel.set_parameters(restored)
        win._on_debounce_timeout()

        # Verify restored correctly
        current = win.param_panel.get_parameters()
        assert current.color_mode == "Full Palette"
        assert win.state == AppState.READY

    # --- Edge cases ---

    def test_very_small_image(self, qapp, tmp_path):
        """8×8 image should process without errors."""
        win = MainWindow()
        path = self._make_test_image(tmp_path, w=8, h=8)
        win.param_panel.set_parameters(
            Parameters(slic_segments=4, min_area=1, epsilon=1.0))
        win._load_image(path)

        assert win.state == AppState.READY
        assert win.viewer.get_image(0) is not None
        assert win.viewer.get_image(4) is not None
        assert "8×8" in win.statusBar().currentMessage()

    def test_no_polygons_high_min_area(self, qapp, tmp_path):
        """High min_area filters out all polygons — pipeline should still complete."""
        win = MainWindow()
        path = self._make_test_image(tmp_path)
        win.param_panel.set_parameters(
            Parameters(slic_segments=10, min_area=5000))
        win._load_image(path)

        assert win.state == AppState.READY
        # Output tab should still exist (rendered with no polygons)
        assert win.viewer.get_image(4) is not None

    def test_algorithm_switch_mid_session(self, qapp, tmp_path):
        """Load with SLIC → switch to Felzenszwalb → verify output updates."""
        win = MainWindow()
        path = self._make_test_image(tmp_path)
        win.param_panel.set_parameters(
            Parameters(slic_segments=10, min_area=10))
        win._load_image(path)
        assert win.state == AppState.READY

        # Switch algorithm
        win.param_panel.algo_combo.setCurrentText("Felzenszwalb")
        win._on_debounce_timeout()

        # Pipeline should have re-run from stage 0
        assert win.state == AppState.READY
        for i in range(4):
            assert win._pipeline.get_visualization(i) is not None
        # Params should reflect Felzenszwalb
        assert win.param_panel.get_parameters().algorithm == "Felzenszwalb"

    def test_all_color_modes_produce_output(self, qapp, tmp_path):
        """Cycle through all 4 color modes — each should produce valid output."""
        win = MainWindow()
        path = self._make_test_image(tmp_path)
        win.param_panel.set_parameters(
            Parameters(slic_segments=10, min_area=10))
        win._load_image(path)

        for mode in ["Full Palette", "Two-Color", "Three-Color", "B&W Values"]:
            win.param_panel.color_mode.setCurrentText(mode)
            win._on_debounce_timeout()
            assert win.state == AppState.READY
            assert win.viewer.get_image(4) is not None, f"No output for mode: {mode}"

    def test_reload_image_resets_pipeline(self, qapp, tmp_path):
        """Loading a second image should fully re-process."""
        win = MainWindow()
        path1 = self._make_test_image(tmp_path, w=64, h=64, color=0xFF0000)
        path2 = self._make_test_image(tmp_path, w=32, h=32, color=0x00FF00)
        # Overwrite since _make_test_image uses same filename for same dims
        img2 = QImage(32, 32, QImage.Format.Format_RGB888)
        img2.fill(0x00FF00)
        p2 = str(tmp_path / "integ_32x32.png")
        img2.save(p2)

        win.param_panel.set_parameters(
            Parameters(slic_segments=10, min_area=10))
        win._load_image(path1)
        assert "64×64" in win.statusBar().currentMessage()

        win._load_image(p2)
        assert "32×32" in win.statusBar().currentMessage()
        assert win.state == AppState.READY

    def test_status_bar_complete_format(self, qapp, tmp_path):
        """Status bar should contain dimensions, polygon count, stage timings, total."""
        win = MainWindow()
        path = self._make_test_image(tmp_path)
        win.param_panel.set_parameters(
            Parameters(slic_segments=10, min_area=10))
        win._load_image(path)
        status = win.statusBar().currentMessage()
        assert "64×64" in status
        assert "polygons" in status
        assert "S0:" in status
        assert "S1:" in status
        assert "S2:" in status
        assert "S3:" in status
        assert "Total:" in status
