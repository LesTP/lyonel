"""Custom widgets for the geometric abstraction workbench.

ImageViewer — tabbed stage viewer (5 tabs).
Stub ParameterPanel placeholder for Step 2+.
"""

from PySide6.QtWidgets import QTabWidget, QLabel, QVBoxLayout, QWidget
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtCore import Qt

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
