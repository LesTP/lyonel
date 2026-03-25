"""Tests for widgets.py and main.py — Phase 3 Step 1."""

import pytest
import numpy as np
from PySide6.QtGui import QImage
from PySide6.QtWidgets import QSplitter, QToolBar, QStatusBar

from widgets import ImageViewer, TAB_NAMES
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

    def test_viewer_accessible(self, qapp):
        win = MainWindow()
        assert isinstance(win.viewer, ImageViewer)
        assert win.viewer.count() == 5

    def test_status_bar_exists(self, qapp):
        win = MainWindow()
        assert win.statusBar() is not None
        assert isinstance(win.statusBar(), QStatusBar)
