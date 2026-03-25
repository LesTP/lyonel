"""Custom widgets for the geometric abstraction workbench.

ImageViewer — tabbed stage viewer (5 tabs).
CollapsibleGroup — expandable/collapsible parameter section.
ParameterPanel — scrollable panel with stage parameter groups.
"""

from PySide6.QtWidgets import (
    QTabWidget, QLabel, QVBoxLayout, QHBoxLayout, QWidget, QSlider,
    QComboBox, QCheckBox, QGroupBox, QScrollArea, QFrame, QPushButton,
    QColorDialog,
)
from PySide6.QtGui import QImage, QPixmap, QColor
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


# --- Color picker ---

class ColorPickerButton(QWidget):
    """Button showing a color swatch that opens QColorDialog on click."""

    colorChanged = Signal(tuple)

    def __init__(self, label: str, default_rgb: tuple[float, float, float],
                 parent: QWidget | None = None) -> None:
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self._label = QLabel(label)
        self._label.setMinimumWidth(100)
        layout.addWidget(self._label)

        self._button = QPushButton()
        self._button.setFixedSize(28, 28)
        self._button.clicked.connect(self._pick_color)
        layout.addWidget(self._button)

        self._hex_label = QLabel()
        layout.addWidget(self._hex_label)
        layout.addStretch()

        self._color_rgb = default_rgb
        self._update_swatch()

    def _update_swatch(self) -> None:
        r, g, b = self._color_rgb
        hex_str = f"#{int(r*255):02X}{int(g*255):02X}{int(b*255):02X}"
        self._button.setStyleSheet(
            f"background-color: {hex_str}; border: 1px solid #888;")
        self._hex_label.setText(hex_str)

    def _pick_color(self) -> None:
        r, g, b = self._color_rgb
        initial = QColor.fromRgbF(r, g, b)
        color = QColorDialog.getColor(initial, self)
        if color.isValid():
            self._color_rgb = (color.redF(), color.greenF(), color.blueF())
            self._update_swatch()
            self.colorChanged.emit(self._color_rgb)

    def color(self) -> tuple[float, float, float]:
        return self._color_rgb

    def setColor(self, rgb: tuple[float, float, float]) -> None:
        self._color_rgb = rgb
        self._update_swatch()


# --- Parameter panel ---

class ParameterPanel(QWidget):
    """Scrollable parameter panel with collapsible stage groups."""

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
        self._build_stage2()
        self._build_stage3()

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

    # --- Stage 2: Color ---

    def _build_stage2(self) -> None:
        group = CollapsibleGroup("Color")
        self._group_color = group
        lay = group.content_layout()

        # Mode combo
        row = QHBoxLayout()
        row.addWidget(QLabel("Mode"))
        self.color_mode = QComboBox()
        self.color_mode.addItems(["Full Palette", "Two-Color", "Three-Color", "B&W Values"])
        row.addWidget(self.color_mode, 1)
        lay.addLayout(row)

        # Palette combo (hidden in Two/Three-Color and B&W)
        row2 = QHBoxLayout()
        row2.addWidget(QLabel("Palette"))
        self.palette_combo = QComboBox()
        self.palette_combo.addItems(
            ["Feininger", "Picasso Blue", "Midcentury", "Van Gogh", "Rothko"])
        row2.addWidget(self.palette_combo, 1)
        self._palette_row = QWidget()
        self._palette_row.setLayout(row2)
        lay.addWidget(self._palette_row)

        # Color assignment combo
        row3 = QHBoxLayout()
        row3.addWidget(QLabel("Assignment"))
        self.color_assignment = QComboBox()
        self.color_assignment.addItems(["By content", "By position", "By size"])
        row3.addWidget(self.color_assignment, 1)
        self._assignment_row = QWidget()
        self._assignment_row.setLayout(row3)
        lay.addWidget(self._assignment_row)

        # Strength slider (0–100%, stored as 0.0–1.0)
        self.strength = LabeledSlider("Strength %", 0, 100, 80)
        lay.addWidget(self.strength)

        # B&W values (visible only in B&W mode)
        self.bw_values = LabeledSlider("Values", 2, 5, 3)
        lay.addWidget(self.bw_values)

        # Two-color pickers
        self.two_color_a = ColorPickerButton("Color A", (0.0, 0.0, 0.0))
        lay.addWidget(self.two_color_a)
        self.two_color_b = ColorPickerButton("Color B", (0.8, 0.306, 0.0))
        lay.addWidget(self.two_color_b)

        # Three-color pickers
        self.three_color_a = ColorPickerButton("Color A", (0.0, 0.0, 0.0))
        lay.addWidget(self.three_color_a)
        self.three_color_b = ColorPickerButton("Color B", (1.0, 1.0, 1.0))
        lay.addWidget(self.three_color_b)
        self.three_color_c = ColorPickerButton("Color C", (0.8, 0.306, 0.0))
        lay.addWidget(self.three_color_c)

        self.color_mode.currentTextChanged.connect(self._on_color_mode_changed)
        self._on_color_mode_changed(self.color_mode.currentText())

        # Connect signals
        self.color_mode.currentTextChanged.connect(lambda _: self.parameters_changed.emit())
        self.palette_combo.currentTextChanged.connect(lambda _: self.parameters_changed.emit())
        self.color_assignment.currentTextChanged.connect(lambda _: self.parameters_changed.emit())
        self.strength.valueChanged.connect(lambda _: self.parameters_changed.emit())
        self.bw_values.valueChanged.connect(lambda _: self.parameters_changed.emit())
        self.two_color_a.colorChanged.connect(lambda _: self.parameters_changed.emit())
        self.two_color_b.colorChanged.connect(lambda _: self.parameters_changed.emit())
        self.three_color_a.colorChanged.connect(lambda _: self.parameters_changed.emit())
        self.three_color_b.colorChanged.connect(lambda _: self.parameters_changed.emit())
        self.three_color_c.colorChanged.connect(lambda _: self.parameters_changed.emit())

        self._layout.addWidget(group)

    def _on_color_mode_changed(self, mode: str) -> None:
        self._palette_row.setVisible(mode == "Full Palette")
        self.bw_values.setVisible(mode == "B&W Values")
        self.two_color_a.setVisible(mode == "Two-Color")
        self.two_color_b.setVisible(mode == "Two-Color")
        self.three_color_a.setVisible(mode == "Three-Color")
        self.three_color_b.setVisible(mode == "Three-Color")
        self.three_color_c.setVisible(mode == "Three-Color")

    # --- Stage 3: Chroma & Render ---

    def _build_stage3(self) -> None:
        group = CollapsibleGroup("Chroma && Render")
        self._group_render = group
        lay = group.content_layout()

        self.chroma_enable = QCheckBox("Chroma enable")
        self.chroma_enable.setChecked(True)
        lay.addWidget(self.chroma_enable)

        self.chroma_threshold = FloatSlider("Threshold", 0.00, 0.30, 0.10, step=0.01)
        lay.addWidget(self.chroma_threshold)
        self.chroma_ratio = FloatSlider("Ratio", 1.0, 10.0, 2.0, step=0.1)
        lay.addWidget(self.chroma_ratio)
        self.chroma_ceiling = FloatSlider("Ceiling", 0.01, 0.30, 0.15, step=0.01)
        lay.addWidget(self.chroma_ceiling)

        self.edge_thickness = FloatSlider("Edge thick", 0.0, 5.0, 1.0, step=0.1)
        lay.addWidget(self.edge_thickness)
        self.edge_color = ColorPickerButton("Edge color", (0.0, 0.0, 0.0))
        lay.addWidget(self.edge_color)
        self.bg_color = ColorPickerButton("Bg color", (1.0, 1.0, 1.0))
        lay.addWidget(self.bg_color)

        # Connect signals
        self.chroma_enable.toggled.connect(lambda _: self.parameters_changed.emit())
        self.chroma_threshold.valueChanged.connect(lambda _: self.parameters_changed.emit())
        self.chroma_ratio.valueChanged.connect(lambda _: self.parameters_changed.emit())
        self.chroma_ceiling.valueChanged.connect(lambda _: self.parameters_changed.emit())
        self.edge_thickness.valueChanged.connect(lambda _: self.parameters_changed.emit())
        self.edge_color.colorChanged.connect(lambda _: self.parameters_changed.emit())
        self.bg_color.colorChanged.connect(lambda _: self.parameters_changed.emit())

        self._layout.addWidget(group)

    # --- Parameters get/set ---

    def get_parameters(self):
        """Build a Parameters dataclass from current widget values."""
        from pipeline import Parameters
        return Parameters(
            algorithm=self.algo_combo.currentText(),
            slic_segments=self.slic_segments.value(),
            slic_compactness=self.slic_compactness.value(),
            slic_sigma=self.slic_sigma.value(),
            felzenszwalb_scale=self.felz_scale.value(),
            felzenszwalb_sigma=self.felz_sigma.value(),
            felzenszwalb_min_size=self.felz_min_size.value(),
            epsilon=self.epsilon.value(),
            min_area=self.min_area.value(),
            convexify=self.convexify.isChecked(),
            color_mode=self.color_mode.currentText(),
            palette=self.palette_combo.currentText(),
            strength=self.strength.value() / 100.0,
            color_assignment=self.color_assignment.currentText(),
            bw_values=self.bw_values.value(),
            two_color_a=self.two_color_a.color(),
            two_color_b=self.two_color_b.color(),
            three_color_a=self.three_color_a.color(),
            three_color_b=self.three_color_b.color(),
            three_color_c=self.three_color_c.color(),
            chroma_enable=self.chroma_enable.isChecked(),
            chroma_threshold=self.chroma_threshold.value(),
            chroma_ratio=self.chroma_ratio.value(),
            chroma_ceiling=self.chroma_ceiling.value(),
            edge_thickness=self.edge_thickness.value(),
            edge_color=self.edge_color.color(),
            background_color=self.bg_color.color(),
        )

    def set_parameters(self, params) -> None:
        """Set all widget values from a Parameters dataclass."""
        self.blockSignals(True)
        self.algo_combo.setCurrentText(params.algorithm)
        self.slic_segments.setValue(params.slic_segments)
        self.slic_compactness.setValue(params.slic_compactness)
        self.slic_sigma.setValue(params.slic_sigma)
        self.felz_scale.setValue(params.felzenszwalb_scale)
        self.felz_sigma.setValue(params.felzenszwalb_sigma)
        self.felz_min_size.setValue(params.felzenszwalb_min_size)
        self.epsilon.setValue(params.epsilon)
        self.min_area.setValue(params.min_area)
        self.convexify.setChecked(params.convexify)
        self.color_mode.setCurrentText(params.color_mode)
        self.palette_combo.setCurrentText(params.palette)
        self.strength.setValue(round(params.strength * 100))
        self.color_assignment.setCurrentText(params.color_assignment)
        self.bw_values.setValue(params.bw_values)
        self.two_color_a.setColor(params.two_color_a)
        self.two_color_b.setColor(params.two_color_b)
        self.three_color_a.setColor(params.three_color_a)
        self.three_color_b.setColor(params.three_color_b)
        self.three_color_c.setColor(params.three_color_c)
        self.chroma_enable.setChecked(params.chroma_enable)
        self.chroma_threshold.setValue(params.chroma_threshold)
        self.chroma_ratio.setValue(params.chroma_ratio)
        self.chroma_ceiling.setValue(params.chroma_ceiling)
        self.edge_thickness.setValue(params.edge_thickness)
        self.edge_color.setColor(params.edge_color)
        self.bg_color.setColor(params.background_color)
        self.blockSignals(False)
        self.parameters_changed.emit()
