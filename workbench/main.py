"""Geometric Abstraction Workbench — main window."""

import sys

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QSplitter, QToolBar, QStatusBar, QWidget,
)
from PySide6.QtCore import Qt

from widgets import ImageViewer


class MainWindow(QMainWindow):
    """Main application window with toolbar, image viewer, parameter panel, and status bar."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Geometric Abstraction Workbench")
        self.resize(1200, 800)

        self._build_toolbar()
        self._build_central()
        self._build_status_bar()

    def _build_toolbar(self) -> None:
        toolbar = QToolBar("Main")
        toolbar.setObjectName("main_toolbar")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)

        self.action_open = toolbar.addAction("Open Image")
        self.action_save_output = toolbar.addAction("Save Output")
        self.action_save_params = toolbar.addAction("Save Params")
        self.action_load_params = toolbar.addAction("Load Params")

    def _build_central(self) -> None:
        self.viewer = ImageViewer()

        self.param_panel = QWidget()
        self.param_panel.setMinimumWidth(280)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setObjectName("main_splitter")
        splitter.addWidget(self.viewer)
        splitter.addWidget(self.param_panel)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 1)

        self.setCentralWidget(splitter)

    def _build_status_bar(self) -> None:
        self.setStatusBar(QStatusBar())


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
