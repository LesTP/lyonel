"""Shared pytest fixtures for pipeline tests."""

import pytest


@pytest.fixture(scope="session")
def qapp():
    """Ensure a QApplication exists for QImage tests."""
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app
