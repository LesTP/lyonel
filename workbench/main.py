"""Geometric Abstraction Workbench — main window."""

import enum
import json
import sys
from dataclasses import asdict, fields
from pathlib import Path

import numpy as np
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QSplitter, QToolBar, QStatusBar,
    QFileDialog, QMessageBox,
)
from PySide6.QtGui import QImage
from PySide6.QtCore import Qt, QTimer

from pipeline import Pipeline, Parameters
from widgets import ImageViewer, ParameterPanel


class AppState(enum.Enum):
    """Application UI states."""
    EMPTY = "empty"
    PROCESSING = "processing"
    READY = "ready"

MAX_RESOLUTION = 1024
IMAGE_FILTERS = "Images (*.png *.jpg *.jpeg *.bmp);;All Files (*)"
DEBOUNCE_MS = 250


def load_and_resize(path: str) -> np.ndarray:
    """Load image from path, convert to RGB uint8, cap at MAX_RESOLUTION."""
    from PySide6.QtGui import QImage
    qimg = QImage(path)
    if qimg.isNull():
        raise ValueError(f"Could not load image: {path}")

    qimg = qimg.convertToFormat(QImage.Format.Format_RGB888)
    w, h = qimg.width(), qimg.height()

    longest = max(w, h)
    if longest > MAX_RESOLUTION:
        scale = MAX_RESOLUTION / longest
        new_w = round(w * scale)
        new_h = round(h * scale)
        qimg = qimg.scaled(new_w, new_h, Qt.AspectRatioMode.KeepAspectRatio,
                           Qt.TransformationMode.SmoothTransformation)

    w, h = qimg.width(), qimg.height()
    ptr = qimg.constBits()
    arr = np.frombuffer(ptr, dtype=np.uint8).reshape(h, w, 3).copy()
    return arr


def params_to_json(params: Parameters) -> str:
    """Serialize Parameters to JSON string."""
    d = asdict(params)
    return json.dumps(d, indent=2)


def params_from_json(json_str: str) -> Parameters:
    """Deserialize Parameters from JSON string."""
    d = json.loads(json_str)
    # Convert lists back to tuples for color fields
    for f in fields(Parameters):
        if f.name in d and f.type == "tuple[float, float, float]":
            d[f.name] = tuple(d[f.name])
    return Parameters(**d)


class MainWindow(QMainWindow):
    """Main application window with toolbar, image viewer, parameter panel, and status bar."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Geometric Abstraction Workbench")
        self.resize(1200, 800)
        self._source_image: np.ndarray | None = None
        self._pipeline = Pipeline()
        self._state = AppState.EMPTY

        self._debounce_timer = QTimer()
        self._debounce_timer.setSingleShot(True)
        self._debounce_timer.setInterval(DEBOUNCE_MS)
        self._debounce_timer.timeout.connect(self._on_debounce_timeout)

        self._build_toolbar()
        self._build_central()
        self._build_status_bar()
        self._connect_actions()
        self._apply_state(AppState.EMPTY)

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
        self.viewer.setAcceptDrops(True)
        self.viewer.dragEnterEvent = self._drag_enter
        self.viewer.dropEvent = self._drop_event

        self.param_panel = ParameterPanel()

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setObjectName("main_splitter")
        splitter.addWidget(self.viewer)
        splitter.addWidget(self.param_panel)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 1)

        self.setCentralWidget(splitter)

    def _build_status_bar(self) -> None:
        self.setStatusBar(QStatusBar())

    def _connect_actions(self) -> None:
        self.action_open.triggered.connect(self._on_open_image)
        self.action_save_output.triggered.connect(self._on_save_output)
        self.action_save_params.triggered.connect(self._on_save_params)
        self.action_load_params.triggered.connect(self._on_load_params)
        self.param_panel.parameters_changed.connect(self._on_params_changed)

    # --- State machine ---

    @property
    def state(self) -> AppState:
        return self._state

    def _apply_state(self, new_state: AppState) -> None:
        self._state = new_state
        if new_state == AppState.EMPTY:
            self.param_panel.setEnabled(False)
            self.action_save_output.setEnabled(False)
            self.statusBar().showMessage("Open or drop an image to begin")
        elif new_state == AppState.PROCESSING:
            self.param_panel.setEnabled(True)
            self.action_save_output.setEnabled(False)
            self.statusBar().showMessage("Processing…")
        elif new_state == AppState.READY:
            self.param_panel.setEnabled(True)
            self.action_save_output.setEnabled(True)

    # --- Image loading ---

    def _on_open_image(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Open Image", "", IMAGE_FILTERS)
        if path:
            self._load_image(path)

    def _load_image(self, path: str) -> None:
        try:
            self._source_image = load_and_resize(path)
            h, w = self._source_image.shape[:2]
            qimg = QImage(self._source_image.data, w, h, 3 * w,
                          QImage.Format.Format_RGB888).copy()
            self.viewer.set_image(0, qimg)
            self._pipeline.set_image(self._source_image)
            params = self.param_panel.get_parameters()
            self._pipeline.set_parameters(params)
            self._apply_state(AppState.PROCESSING)
            self._run_pipeline(0)
        except ValueError as e:
            QMessageBox.warning(self, "Load Error", str(e))

    # --- Drag and drop ---

    def _drag_enter(self, event) -> None:
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def _drop_event(self, event) -> None:
        urls = event.mimeData().urls()
        if urls:
            path = urls[0].toLocalFile()
            if path:
                self._load_image(path)

    # --- Save output ---

    def _on_save_output(self) -> None:
        img = self.viewer.get_image(4)  # Output tab
        if img is None:
            QMessageBox.information(self, "Save Output", "No output to save.")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Save Output", "output.png", "PNG (*.png)")
        if path:
            img.save(path)

    # --- Params I/O ---

    def _on_save_params(self) -> None:
        path, _ = QFileDialog.getSaveFileName(
            self, "Save Parameters", "params.json", "JSON (*.json)")
        if path:
            params = self.param_panel.get_parameters()
            Path(path).write_text(params_to_json(params), encoding="utf-8")

    def _on_load_params(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "Load Parameters", "", "JSON (*.json);;All Files (*)")
        if path:
            try:
                text = Path(path).read_text(encoding="utf-8")
                params = params_from_json(text)
                self.param_panel.set_parameters(params)
            except (json.JSONDecodeError, TypeError, KeyError) as e:
                QMessageBox.warning(self, "Load Error", f"Invalid params file: {e}")

    # --- Pipeline wiring ---

    def _on_params_changed(self) -> None:
        if self._source_image is not None:
            self._debounce_timer.start()

    def _on_debounce_timeout(self) -> None:
        if self._source_image is None:
            return
        params = self.param_panel.get_parameters()
        from_stage = self._pipeline.set_parameters(params)
        if from_stage >= 0:
            self._apply_state(AppState.PROCESSING)
            self._run_pipeline(from_stage)

    def _run_pipeline(self, from_stage: int) -> None:
        results = self._pipeline.process(from_stage)
        for result in results:
            if result.visualization is not None:
                self.viewer.set_image(result.stage_index + 1, result.visualization)

        self._update_status(results)
        self._apply_state(AppState.READY)

    def _update_status(self, results) -> None:
        h, w = self._source_image.shape[:2]
        parts = [f"{w}×{h}"]

        stage2_cache = self._pipeline._cache[1]
        if stage2_cache is not None and isinstance(stage2_cache.data, list):
            parts.append(f"{len(stage2_cache.data)} polygons")

        timings = []
        for i in range(4):
            c = self._pipeline._cache[i]
            if c is not None:
                timings.append(f"S{i}: {c.elapsed_ms:.0f}ms")
        if timings:
            parts.append("  ".join(timings))
            total = sum(c.elapsed_ms for c in self._pipeline._cache if c is not None)
            parts.append(f"Total: {total:.0f}ms")

        self.statusBar().showMessage(" │ ".join(parts))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
