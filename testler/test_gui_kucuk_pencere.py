"""Small-window layout: the side panels must not squeeze the drawing away."""
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("SCA_DIL", "en")

import pytest

pytest.importorskip("PySide6")
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication


@pytest.fixture
def pencere(tmp_path, monkeypatch):
    monkeypatch.setenv("SCA_AYAR_DOSYASI", str(tmp_path / "ayar.ini"))
    app = QApplication.instance() or QApplication([])
    from gui.app import MainWindow
    window = MainWindow()
    yield app, window
    window.close()
    app.processEvents()


def _yerles(app, window, width, height):
    window.resize(width, height)
    window.show()
    for _ in range(5):
        app.processEvents()


def test_small_window_keeps_room_for_the_drawing(pencere):
    app, window = pencere
    _yerles(app, window, 700, 500)
    assert window._docks_compacted
    assert window.props_dock in window.tabifiedDockWidgets(window.layer_dock)
    assert window.view.viewport().width() >= 300


def test_wide_window_restores_side_by_side_panels(pencere):
    app, window = pencere
    _yerles(app, window, 700, 500)
    _yerles(app, window, 1400, 900)
    assert not window._docks_compacted
    assert window.tabifiedDockWidgets(window.layer_dock) == []
    assert window.dockWidgetArea(window.props_dock) == Qt.DockWidgetArea.RightDockWidgetArea
    assert window.dockWidgetArea(window.layer_dock) == Qt.DockWidgetArea.LeftDockWidgetArea


def test_user_arrangement_is_not_overridden(pencere):
    app, window = pencere
    _yerles(app, window, 1400, 900)
    window.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, window.props_dock)
    _yerles(app, window, 700, 500)
    assert not window._docks_compacted
    _yerles(app, window, 1400, 900)
    assert window.dockWidgetArea(window.props_dock) == Qt.DockWidgetArea.LeftDockWidgetArea


def test_small_window_arrangement_is_not_saved_as_preference(pencere):
    app, window = pencere
    _yerles(app, window, 700, 500)
    window.close()
    app.processEvents()
    assert not window._docks_compacted
    assert window.dockWidgetArea(window.props_dock) == Qt.DockWidgetArea.RightDockWidgetArea
