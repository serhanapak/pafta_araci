"""Entity colours and solid fills as AutoCAD shows them.

On real sheets 48-94 % of entities carry an explicit colour (private
benchmark, docs §19); the viewer used to paint everything in layer colour.
"""
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import ezdxf
import pytest
from PySide6.QtCore import QRectF
from PySide6.QtGui import QColor, QImage, QPainter
from PySide6.QtWidgets import QApplication

from gui.app import MainWindow
from testler.test_gui_text_scale import _wait_for_drawing_load


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def _render(window, rect):
    img = QImage(400, 400, QImage.Format.Format_RGB32)
    img.fill(QColor("#212830"))
    painter = QPainter(img)
    window.scene.render(painter, QRectF(img.rect()), rect)
    painter.end()
    return img


def _has(img, rgb, tol=40):
    for x in range(img.width()):
        for y in range(img.height()):
            c = img.pixelColor(x, y)
            if abs(c.red() - rgb[0]) + abs(c.green() - rgb[1]) + abs(c.blue() - rgb[2]) <= tol:
                return True
    return False


def test_entity_colour_byblock_and_solid_fill(qapp, tmp_path):
    doc = ezdxf.new("R2010")
    doc.layers.add("CIZGI", color=7)  # white layer
    msp = doc.modelspace()
    msp.add_line((0, 0), (100, 0), dxfattribs={"layer": "CIZGI", "color": 1})  # red line
    blk = doc.blocks.new("B")
    blk.add_line((0, 0), (0, 100), dxfattribs={"color": 0})  # BYBLOCK
    msp.add_blockref("B", (200, 0), dxfattribs={"layer": "CIZGI", "color": 3})  # green insert
    hatch = msp.add_hatch(color=5, dxfattribs={"layer": "CIZGI"})  # solid blue
    hatch.paths.add_polyline_path([(300, 0), (400, 0), (400, 100), (300, 100)], is_closed=True)
    msp.add_text("ABC", height=20, dxfattribs={"layer": "CIZGI", "color": 6, "insert": (0, 200)})
    path = tmp_path / "renk.dxf"
    doc.saveas(path)

    window = MainWindow(str(path))
    try:
        _wait_for_drawing_load(qapp, window, path)
        assert _has(_render(window, QRectF(-10, -10, 120, 20)), (255, 0, 0))     # red, not white
        assert not _has(_render(window, QRectF(-10, -10, 120, 20)), (255, 255, 255), tol=30)
        assert _has(_render(window, QRectF(190, -110, 20, 120)), (0, 255, 0))    # BYBLOCK -> green
        fill = _render(window, QRectF(320, -80, 60, 60))                          # inside the hatch
        # Pure blue is lifted for contrast on the dark background: (100, 100, 255).
        assert fill.pixelColor(200, 200).blue() > 200 and fill.pixelColor(200, 200).red() < 150
        text = window._text_items_by_layer["CIZGI"][0]
        assert text.brush().color().red() > 200 and text.brush().color().blue() > 200  # magenta
        window._set_white_background(True)
        assert text.brush().color().green() < 120  # still magenta-ish, contrast-adjusted
    finally:
        window.close()
