"""Tests for widgets.py and main.py — Phase 3."""

import pytest
import numpy as np
from PySide6.QtGui import QImage
from PySide6.QtWidgets import QSplitter, QToolBar, QStatusBar

from widgets import ImageViewer, TAB_NAMES, CollapsibleGroup, ParameterPanel
from widgets import LabeledSlider, FloatSlider
from main import MainWindow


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
