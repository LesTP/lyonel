"""Custom widgets for the geometric abstraction workbench.

ImageViewer — tabbed stage viewer (5 tabs).
CollapsibleGroup — expandable/collapsible parameter section.
ParameterPanel — scrollable panel with stage parameter groups.
"""

from PySide6.QtWidgets import (
    QTabWidget, QLabel, QVBoxLayout, QHBoxLayout, QWidget, QSlider,
    QComboBox, QCheckBox, QGroupBox, QScrollArea, QFrame,
)
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtCore import Qt, Signal

TAB_NAMES = ["Original", "Segmentation", "Polygons", "Color", "Output"]


class ImageViewer(QTabWidget):
    """Tabbed image viewer with 5 stage tabs."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._labels: list[QLabel] = []
        for name in TAB_NAMES:
            label = QLabel()
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.addTab(label, name)
            self._labels.append(label)

    def set_image(self, tab_index: int, image: QImage) -> None:
        """Display a QImage in the specified tab."""
        if not 0 <= tab_index < len(self._labels):
            raise IndexError(f"Tab index {tab_index} out of range (0–{len(self._labels) - 1})")
        pixmap = QPixmap.fromImage(image)
        self._labels[tab_index].setPixmap(pixmap)

    def get_image(self, tab_index: int) -> QImage | None:
        """Return the QImage currently displayed in the specified tab, or None."""
        if not 0 <= tab_index < len(self._labels):
            raise IndexError(f"Tab index {tab_index} out of range (0–{len(self._labels) - 1})")
        pixmap = self._labels[tab_index].pixmap()
        if pixmap is None or pixmap.isNull():
            return None
        return pixmap.toImage()


# --- Labeled slider helpers ---

class LabeledSlider(QWidget):
    """Horizontal slider with label and value display. Integer range."""

    valueChanged = Signal(int)

    def __init__(self, label: str, min_val: int, max_val: int,
                 default: int, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._label_text = label
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self._label = QLabel(label)
        self._label.setMinimumWidth(100)
        layout.addWidget(self._label)

        self._slider = QSlider(Qt.Orientation.Horizontal)
        self._slider.setRange(min_val, max_val)
        self._slider.setValue(default)
        layout.addWidget(self._slider, 1)

        self._value_label = QLabel(str(default))
        self._value_label.setMinimumWidth(40)
        self._value_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        layout.addWidget(self._value_label)

        self._slider.valueChanged.connect(self._on_changed)

    def _on_changed(self, val: int) -> None:
        self._value_label.setText(str(val))
        self.valueChanged.emit(val)

    def value(self) -> int:
        return self._slider.value()

    def setValue(self, val: int) -> None:
        self._slider.setValue(val)


class FloatSlider(QWidget):
    """Horizontal slider mapped to a float range with configurable precision."""

    valueChanged = Signal(float)

    def __init__(self, label: str, min_val: float, max_val: float,
                 default: float, step: float = 0.1,
                 parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._label_text = label
        self._step = step
        self._min_val = min_val
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self._label = QLabel(label)
        self._label.setMinimumWidth(100)
        layout.addWidget(self._label)

        self._slider = QSlider(Qt.Orientation.Horizontal)
        self._slider.setRange(0, round((max_val - min_val) / step))
        self._slider.setValue(round((default - min_val) / step))
        layout.addWidget(self._slider, 1)

        self._value_label = QLabel(f"{default:.2f}")
        self._value_label.setMinimumWidth(40)
        self._value_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        layout.addWidget(self._value_label)

        self._slider.valueChanged.connect(self._on_changed)

    def _on_changed(self, int_val: int) -> None:
        fval = self._min_val + int_val * self._step
        self._value_label.setText(f"{fval:.2f}")
        self.valueChanged.emit(fval)

    def value(self) -> float:
        return self._min_val + self._slider.value() * self._step

    def setValue(self, val: float) -> None:
        self._slider.setValue(round((val - self._min_val) / self._step))


# --- Collapsible group ---

class CollapsibleGroup(QWidget):
    """A collapsible section with a clickable title bar."""

    def __init__(self, title: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self._toggle_btn = QCheckBox(f"▼ {title}")
        self._toggle_btn.setChecked(True)
        self._toggle_btn.setStyleSheet("font-weight: bold; padding: 4px;")
        self._toggle_btn.toggled.connect(self._on_toggled)
        layout.addWidget(self._toggle_btn)

        self._content = QWidget()
        self._content_layout = QVBoxLayout(self._content)
        self._content_layout.setContentsMargins(8, 4, 0, 4)
        layout.addWidget(self._content)

        self._title = title

    def content_layout(self) -> QVBoxLayout:
        return self._content_layout

    def _on_toggled(self, checked: bool) -> None:
        self._content.setVisible(checked)
        prefix = "▼" if checked else "▶"
        self._toggle_btn.setText(f"{prefix} {self._title}")

    def is_expanded(self) -> bool:
        return self._toggle_btn.isChecked()

    def set_expanded(self, expanded: bool) -> None:
        self._toggle_btn.setChecked(expanded)


# --- Parameter panel ---

class ParameterPanel(QWidget):
    """Scrollable parameter panel with collapsible stage groups.

    Steps 2–3 build out the stage groups incrementally.
    This step covers Stages 0 and 1.
    """

    parameters_changed = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        outer.addWidget(scroll)

        container = QWidget()
        self._layout = QVBoxLayout(container)
        self._layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        scroll.setWidget(container)

        self._build_stage0()
        self._build_stage1()

        # Placeholder groups for Stages 2–3 (populated in Step 3)
        self._group_color = CollapsibleGroup("Color")
        self._layout.addWidget(self._group_color)
        self._group_render = CollapsibleGroup("Chroma && Render")
        self._layout.addWidget(self._group_render)

    # --- Stage 0: Segmentation ---

    def _build_stage0(self) -> None:
        group = CollapsibleGroup("Segmentation")
        self._group_seg = group
        lay = group.content_layout()

        # Algorithm combo
        row = QHBoxLayout()
        row.addWidget(QLabel("Algorithm"))
        self.algo_combo = QComboBox()
        self.algo_combo.addItems(["SLIC", "Felzenszwalb"])
        row.addWidget(self.algo_combo, 1)
        lay.addLayout(row)

        # SLIC params
        self.slic_segments = LabeledSlider("Segments", 20, 1000, 200)
        lay.addWidget(self.slic_segments)
        self.slic_compactness = LabeledSlider("Compactness", 1, 100, 10)
        lay.addWidget(self.slic_compactness)
        self.slic_sigma = FloatSlider("Sigma", 0.0, 5.0, 1.0)
        lay.addWidget(self.slic_sigma)

        # Felzenszwalb params
        self.felz_scale = LabeledSlider("Scale", 1, 1000, 100)
        lay.addWidget(self.felz_scale)
        self.felz_sigma = FloatSlider("Sigma", 0.0, 5.0, 0.8)
        lay.addWidget(self.felz_sigma)
        self.felz_min_size = LabeledSlider("Min size", 10, 2000, 50)
        lay.addWidget(self.felz_min_size)

        self.algo_combo.currentTextChanged.connect(self._on_algorithm_changed)
        self._on_algorithm_changed(self.algo_combo.currentText())

        # Connect signals
        self.slic_segments.valueChanged.connect(lambda _: self.parameters_changed.emit())
        self.slic_compactness.valueChanged.connect(lambda _: self.parameters_changed.emit())
        self.slic_sigma.valueChanged.connect(lambda _: self.parameters_changed.emit())
        self.felz_scale.valueChanged.connect(lambda _: self.parameters_changed.emit())
        self.felz_sigma.valueChanged.connect(lambda _: self.parameters_changed.emit())
        self.felz_min_size.valueChanged.connect(lambda _: self.parameters_changed.emit())
        self.algo_combo.currentTextChanged.connect(lambda _: self.parameters_changed.emit())

        self._layout.addWidget(group)

    def _on_algorithm_changed(self, algo: str) -> None:
        is_slic = algo == "SLIC"
        self.slic_segments.setVisible(is_slic)
        self.slic_compactness.setVisible(is_slic)
        self.slic_sigma.setVisible(is_slic)
        self.felz_scale.setVisible(not is_slic)
        self.felz_sigma.setVisible(not is_slic)
        self.felz_min_size.setVisible(not is_slic)

    # --- Stage 1: Polygon Extraction ---

    def _build_stage1(self) -> None:
        group = CollapsibleGroup("Polygon Extraction")
        self._group_poly = group
        lay = group.content_layout()

        self.epsilon = FloatSlider("Epsilon", 0.5, 20.0, 2.0, step=0.5)
        lay.addWidget(self.epsilon)
        self.min_area = LabeledSlider("Min area", 10, 5000, 100)
        lay.addWidget(self.min_area)
        self.convexify = QCheckBox("Convexify")
        lay.addWidget(self.convexify)

        self.epsilon.valueChanged.connect(lambda _: self.parameters_changed.emit())
        self.min_area.valueChanged.connect(lambda _: self.parameters_changed.emit())
        self.convexify.toggled.connect(lambda _: self.parameters_changed.emit())

        self._layout.addWidget(group)
