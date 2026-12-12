"""Interface defects from the Windows field test (2026-12-13).

Each test reproduces one reported defect on synthetic input.
"""
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtWidgets import QApplication


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def window(qapp):
    from gui.app import MainWindow
    win = MainWindow()
    yield win
    win.close()


def test_iptal_eski_birim_durmasini_ekranda_birakmaz(window):
    window._unit_code = 4
    window._set_unit_status("UNIT AMBIGUOUS — automatic analysis stopped; no unit was inferred", warning=True)
    window._analysis_cancelled()
    text = window.unit_warning_label.text()
    assert "AMBIGUOUS" not in text
    assert text.startswith("UNIT UNVERIFIED") and "$INSUNITS=4" in text
    assert "AMBIGUOUS" not in window.unit_status_statusbar.text()
