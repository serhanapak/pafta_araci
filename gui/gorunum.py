"""Drawing viewer: entity paths, colours, layer tiles and the CAD view widget.

Split out of gui/app.py; gui.app re-exports these names.
"""

from __future__ import annotations

# Shared import header of the GUI modules.
import argparse
import json
import bisect
import gc
import math
import os
import re
import shutil
import sys
import tempfile
import time
import threading
from collections import Counter, defaultdict
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any

try:
    import resource
except ImportError:  # Windows does not provide the Unix resource module.
    resource = None

import ezdxf
from ezdxf import colors
from ezdxf.path import make_path
from gui import dil as arayuz_dili
from gui import gunluk as hata_gunlugu
from gui import kontrol as kontrol_deposu
from gui.dil import _t, _tf
from gui import donanim
from gui.calibration import CalibrationStore, block_dimension_count, dimension_suggestions, source_sha256
from pafta.olcu_ipucu import exploded_dimension_evidence
from PySide6.QtCore import QEvent, QPoint, QPointF, QRect, QRectF, QSize, Qt, QThread, QTimer, Signal, QStandardPaths
from PySide6.QtGui import QAction, QActionGroup, QBrush, QColor, QFont, QIcon, QInputDevice, QPainter, QPainterPath, QPen, QPixmap, QTransform
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QCheckBox,
    QDialog,
    QDialogButtonBox,
    QDockWidget,
    QFileDialog,
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QGroupBox,
    QGraphicsEllipseItem,
    QGraphicsPathItem,
    QGraphicsItem,
    QGraphicsRectItem,
    QGraphicsScene,
    QGraphicsSimpleTextItem,
    QGraphicsView,
    QLineEdit,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QWidget,
    QStatusBar,
    QStyle,
    QStyledItemDelegate,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QToolBar,
    QTreeWidget,
    QTreeWidgetItem,
)





def _rss_bytes() -> int | None:
    """Return process peak RSS when exposed by the platform."""
    if resource is None:
        return None
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return int(peak if sys.platform == "darwin" else peak * 1024)


def _rss_delta_bytes(before: int | None, after: int | None) -> int | None:
    return None if before is None or after is None else max(0, after - before)


def _rss_mib(value: int | None) -> str:
    if value is None:
        return _t("unavailable")
    text = f"{value / 1048576:.1f}"
    return text if arayuz_dili.DIL == "en" else text.replace(".", ",")


# SCA_PERF_LOG=<file>: append one line per viewport paint (time, ms, scale)
# so slow frames can be measured on the user's real screen.
_PERF_LOG = open(os.environ["SCA_PERF_LOG"], "a", encoding="utf-8") if os.environ.get("SCA_PERF_LOG") else None


def _contrast_ratio(a: QColor, b: QColor) -> float:
    def luminance(color: QColor) -> float:
        channels = [color.redF(), color.greenF(), color.blueF()]
        linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in channels]
        return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

    first, second = sorted((luminance(a), luminance(b)), reverse=True)
    return (first + 0.05) / (second + 0.05)


def _rgb_for_layer(doc: Any, layer_name: str, dark_background: bool = True) -> QColor:
    try:
        layer = doc.layers.get(layer_name)
        if layer.dxf.hasattr("true_color"):
            rgb = colors.int2rgb(layer.dxf.true_color)
        else:
            rgb = colors.aci2rgb(abs(int(layer.dxf.color)))
        color = QColor(rgb.r, rgb.g, rgb.b)
    except Exception:
        color = QColor(225, 230, 235) if dark_background else QColor(45, 52, 59)
    return _readable_on_background(color, dark_background)


def _entity_color_spec(entity: Any, inherited: Any = None):
    """Colour an entity asks for: None = BYLAYER, else ('aci', n), ('rgb', v)
    or ('layer', name). BYBLOCK takes the enclosing INSERT's colour."""
    try:
        dxf = entity.dxf
        if dxf.hasattr("true_color"):
            return ("rgb", int(dxf.true_color))
        aci = int(dxf.get("color", 256))
    except Exception:
        return None
    if aci == 256:
        return None
    if aci == 0:
        return inherited
    return ("aci", abs(aci))


def _rgb_for_spec(doc: Any, layer_name: str, spec: Any, dark_background: bool = True) -> QColor:
    if spec is None:
        return _rgb_for_layer(doc, layer_name, dark_background)
    kind, value = spec
    if kind == "layer":
        return _rgb_for_layer(doc, value, dark_background)
    try:
        rgb = colors.int2rgb(value) if kind == "rgb" else colors.aci2rgb(value)
        color = QColor(rgb.r, rgb.g, rgb.b)
    except Exception:
        return _rgb_for_layer(doc, layer_name, dark_background)
    return _readable_on_background(color, dark_background)


def _readable_on_background(color: QColor, dark_background: bool) -> QColor:
    background = QColor("#212830") if dark_background else QColor("#ffffff")
    target = QColor("#ffffff") if dark_background else QColor("#111820")
    # Preserve the CAD hue where possible; lift/darken only colors that would
    # otherwise disappear against the selected work-area background.
    for _ in range(12):
        if _contrast_ratio(color, background) >= 3.0:
            break
        color = QColor(round(color.red() * 0.78 + target.red() * 0.22),
                       round(color.green() * 0.78 + target.green() * 0.22),
                       round(color.blue() * 0.78 + target.blue() * 0.22))
    return color


def _technical_icon(kind: str, color: QColor) -> QIcon:
    pixmap = QPixmap(20, 20)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    pen = QPen(color, 1.5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.SquareCap, Qt.PenJoinStyle.MiterJoin)
    painter.setPen(pen)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    if kind == "open":
        painter.drawLine(3, 6, 8, 6); painter.drawLine(8, 6, 10, 8)
        painter.drawLine(3, 6, 3, 15); painter.drawLine(3, 15, 17, 15)
        painter.drawLine(17, 15, 17, 8); painter.drawLine(8, 8, 17, 8)
    elif kind == "fit":
        for x, y, sx, sy in ((3, 3, 1, 1), (17, 3, -1, 1), (3, 17, 1, -1), (17, 17, -1, -1)):
            painter.drawLine(x, y, x + sx * 4, y); painter.drawLine(x, y, x, y + sy * 4)
    elif kind in {"zoom_in", "zoom_out"}:
        painter.drawEllipse(3, 3, 10, 10); painter.drawLine(12, 12, 18, 18)
        painter.drawLine(6, 8, 10, 8)
        if kind == "zoom_in": painter.drawLine(8, 6, 8, 10)
    elif kind == "background":
        painter.drawRect(3, 3, 14, 14); painter.drawLine(3, 10, 17, 10)
        painter.drawLine(10, 3, 10, 17)
    elif kind == "region":
        painter.drawRect(3, 4, 13, 11)
        painter.drawLine(6, 7, 6, 12); painter.drawLine(6, 12, 13, 12)
    elif kind == "analyze":
        painter.drawRect(3, 3, 11, 14)
        painter.drawLine(6, 7, 11, 7); painter.drawLine(6, 10, 10, 10)
        painter.drawLine(11, 14, 14, 17); painter.drawLine(11, 14, 14, 11)
    elif kind == "scale":
        painter.drawLine(3, 15, 15, 3)
        painter.drawLine(3, 15, 6, 18); painter.drawLine(15, 3, 18, 6)
        painter.drawLine(7, 11, 9, 13); painter.drawLine(10, 8, 12, 10)
    elif kind == "export":
        # Tray with an arrow leaving it: "write a result file".
        painter.drawLine(3, 12, 3, 17); painter.drawLine(3, 17, 17, 17); painter.drawLine(17, 17, 17, 12)
        painter.drawLine(10, 3, 10, 13); painter.drawLine(10, 3, 6, 7); painter.drawLine(10, 3, 14, 7)
    painter.end()
    return QIcon(pixmap)


_LABEL_FONT: QFont | None = None



# Calibration snap kinds as shown to the user (translated at display time).
_SNAP_NAMES = {"endpoint": lambda: _t("Endpoint"), "midpoint": lambda: _t("Midpoint")}

# Main windows kept alive after a language change replaced the first one.
_OPEN_WINDOWS: list = []


def _message_box(icon, parent, title, text, buttons=None, default=None):
    """QMessageBox drawn by Qt instead of the native macOS NSAlert.

    On macOS 27 with Qt 6.12 every native NSAlert raised an AppKit exception
    during layout and terminated the process (crash reports 2026-12-07:
    _crashOnException <- NSAlert runModal <- QMessageBox.information), e.g.
    on changing the language or opening Help. Same arguments as the static
    QMessageBox functions; returns the clicked standard button.
    """
    if buttons is None:
        buttons = QMessageBox.StandardButton.Ok
    box = QMessageBox(icon, title, text, buttons, parent)
    box.setOption(QMessageBox.Option.DontUseNativeDialog, True)
    if default is not None:
        box.setDefaultButton(default)
    return QMessageBox.StandardButton(box.exec())

def _label_font() -> QFont:
    global _LABEL_FONT
    if _LABEL_FONT is None:
        _LABEL_FONT = QFont("Helvetica")
        _LABEL_FONT.setPixelSize(100)
    return _LABEL_FONT


_VISIBILITY_ICONS: dict[bool, QIcon] = {}


def _visibility_icon(checked: bool) -> QIcon:
    """A drawn check box: the native macOS style paints none in this tree."""
    icon = _VISIBILITY_ICONS.get(checked)
    if icon is not None:
        return icon
    pixmap = QPixmap(32, 32)  # drawn at 2x, shown at 16 px
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    if checked:
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#2f80ed"))
        painter.drawRoundedRect(QRectF(3, 3, 26, 26), 6, 6)
        pen = QPen(QColor("#ffffff"), 3.6, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap,
                   Qt.PenJoinStyle.RoundJoin)
        painter.setPen(pen)
        path = QPainterPath(QPointF(9, 16.5))
        path.lineTo(14, 21.5)
        path.lineTo(23, 11)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(path)
    else:
        painter.setPen(QPen(QColor("#8a949e"), 2.4))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(QRectF(4, 4, 24, 24), 6, 6)
    painter.end()
    pixmap.setDevicePixelRatio(2)
    icon = QIcon(pixmap)
    _VISIBILITY_ICONS[checked] = icon
    return icon


def _layer_swatch(color: QColor) -> QIcon:
    pixmap = QPixmap(12, 12)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setPen(QPen(QColor("#66717c"), 1))
    painter.setBrush(color)
    painter.drawRect(1, 1, 9, 9)
    painter.end()
    return QIcon(pixmap)


def _xy(value: Any) -> tuple[float, float]:
    return float(value[0]), float(value[1])


def _finite_bbox(path: QPainterPath) -> QRectF | None:
    box = path.boundingRect()
    left, top, width, height = box.getRect()
    # One isfinite on a combination: any inf/nan coordinate makes it non-finite.
    if not math.isfinite(left + top + width + height) or box.isNull():
        return None
    return box


@dataclass
class EntityRecord:
    entity: Any
    entity_type: str
    handle: str
    analysis_handle: str | None
    layer: str
    insert_chain: tuple[str, ...]
    placement_id: str | None
    bounds: QRectF


def _entity_path(entity: Any) -> QPainterPath:
    """Convert a supported DXF curve to a display path in scene Y-down space."""
    dxf_type = entity.dxftype()
    out = QPainterPath()
    if dxf_type == "LINE":
        start, end = entity.dxf.start, entity.dxf.end
        x1, y1 = _xy(start)
        x2, y2 = _xy(end)
        out.moveTo(x1, -y1)
        out.lineTo(x2, -y2)
        return out
    if dxf_type in {"TEXT", "MTEXT", "ATTRIB", "ATTDEF", "INSERT", "DIMENSION", "MULTILEADER"}:
        return out

    paths = []
    if dxf_type == "HATCH":
        # Display only boundary paths, never the hatch pattern as filled area.
        from ezdxf.path import from_hatch

        paths = list(from_hatch(entity))
    else:
        paths = [make_path(entity)]

    for source_path in paths:
        first = True
        # This is a viewport approximation, not a vector export. The absolute
        # flattening distance is chosen for screen rendering in raw CAD units.
        for vertex in source_path.flattening(distance=0.35, segments=12):
            x, y = _xy(vertex)
            if first:
                out.moveTo(x, -y)
                first = False
            else:
                out.lineTo(x, -y)
        if source_path.is_closed and not first:
            out.closeSubpath()
    return out


class _BinLevel:
    """One uniform grid of clipped per-cell paths over the layer bounds."""

    def __init__(self, bounds: QRectF, nx: int, ny: int, entries):
        self.bounds = bounds
        self.nx, self.ny = nx, ny
        self.cell_w = max(bounds.width() / nx, 1e-12)
        self.cell_h = max(bounds.height() / ny, 1e-12)
        # Per cell, one path per display style (entity colour / solid fill).
        bins: dict[tuple[int, int], dict] = defaultdict(lambda: defaultdict(QPainterPath))
        self.global_entries: list[tuple[QPainterPath, QRectF, Any]] = []
        # Same arithmetic as cell_for, inlined: this loop runs once per path
        # per level (~800k times on a whole-project sheet).
        bx, by, cw, ch = bounds.left(), bounds.top(), self.cell_w, self.cell_h
        mx, my = nx - 1, ny - 1
        floor = math.floor
        for path, path_bounds, style in entries:
            left, top, width, height = path_bounds.getRect()
            ix0 = max(0, min(mx, int(floor((left - bx) / cw))))
            iy0 = max(0, min(my, int(floor((top - by) / ch))))
            ix1 = max(0, min(mx, int(floor((left + width - bx) / cw))))
            iy1 = max(0, min(my, int(floor((top + height - by) / ch))))
            if (ix1 - ix0 + 1) * (iy1 - iy0 + 1) > 128:
                self.global_entries.append((path, path_bounds, style))
                continue
            if ix0 == ix1 and iy0 == iy1:
                bins[(ix0, iy0)][style].addPath(path)
                continue
            for ix in range(ix0, ix1 + 1):
                for iy in range(iy0, iy1 + 1):
                    bins[(ix, iy)][style].addPath(path)
        self.bins = {key: tuple(groups.items()) for key, groups in bins.items()}
        self._last_key = None
        self._last_bins: tuple[tuple[int, int], ...] = ()

    def cell_for(self, x: float, y: float) -> tuple[int, int]:
        ix = int(math.floor((x - self.bounds.left()) / self.cell_w))
        iy = int(math.floor((y - self.bounds.top()) / self.cell_h))
        return max(0, min(self.nx - 1, ix)), max(0, min(self.ny - 1, iy))

    def visible_cells(self, exposed: QRectF) -> tuple[int, int, int, int]:
        ix0, iy0 = self.cell_for(exposed.left(), exposed.top())
        ix1, iy1 = self.cell_for(exposed.right(), exposed.bottom())
        return ix0, iy0, ix1, iy1

    def tile_rect(self, ix: int, iy: int) -> QRectF:
        return QRectF(self.bounds.left() + ix * self.cell_w,
                      self.bounds.top() + iy * self.cell_h,
                      self.cell_w, self.cell_h).intersected(self.bounds)

    def paint(self, painter, exposed: QRectF, key, apply_style):
        if key != self._last_key:
            ix0, iy0, ix1, iy1 = key
            self._last_bins = tuple((ix, iy) for ix in range(ix0, ix1 + 1)
                                    for iy in range(iy0, iy1 + 1) if (ix, iy) in self.bins)
            self._last_key = key
        for ix, iy in self._last_bins:
            cell = self.tile_rect(ix, iy).intersected(exposed)
            if cell.isEmpty():
                continue
            painter.save()
            painter.setClipRect(cell, Qt.ClipOperation.IntersectClip)
            for style, path in self.bins[(ix, iy)]:
                apply_style(painter, style)
                painter.drawPath(path)
            painter.restore()
        for path, path_bounds, style in self.global_entries:
            if path_bounds.intersects(exposed):
                apply_style(painter, style)
                painter.drawPath(path)


class LayerBatch(QGraphicsItem):
    """Static source geometry painted from a pyramid of spatial bins.

    One path per CAD layer made Qt revisit the whole sheet for a small
    repaint; one fine grid made wide views clip thousands of cells. Like map
    tiles, the layer keeps a few grid levels (finest = ``chunk_size``, then
    4x and 16x coarser) and each paint uses the finest level that leaves at
    most ``MAX_VISIBLE_BINS`` cells on screen. Paths crossing a cell are
    clipped while painting; source geometry is never modified.
    """

    MAX_VISIBLE_BINS = 24

    def __init__(self, layer: str, entries, color: QColor, bounds: QRectF,
                 chunk_size: tuple[float, float], resolve=None):
        super().__init__()
        self.layer_name = layer
        # Geometry on the outermost edge (a sheet frame) lies exactly on the
        # bounds; the half-open cell clip would cut it off. Pad by 0.5 %.
        pad = 0.005 * max(bounds.width(), bounds.height(), 1e-9)
        self._bounds = QRectF(bounds).adjusted(-pad, -pad, pad, pad)
        # Entries are (path, bounds) or (path, bounds, style); style is
        # (colour spec, solid fill) and None means layer colour, outline.
        valid = []
        for entry in entries:
            path, path_bounds = entry[0], entry[1]
            style = entry[2] if len(entry) > 2 else (None, False)
            if not path.isEmpty() and not path_bounds.isNull():
                valid.append((path, path_bounds, style))
        self.styles = sorted({style for _p, _b, style in valid}, key=repr)
        self.path_count = len(valid)
        nx = max(1, min(64, math.ceil(self._bounds.width() / max(chunk_size[0], 1e-12))))
        ny = max(1, min(64, math.ceil(self._bounds.height() / max(chunk_size[1], 1e-12))))
        self._levels: list[_BinLevel] = []
        while True:
            self._levels.append(_BinLevel(self._bounds, nx, ny, valid))
            # A 4x4 grid never exceeds MAX_VISIBLE_BINS; coarser copies only
            # cost memory.
            if nx * ny <= self.MAX_VISIBLE_BINS:
                break
            nx, ny = max(1, math.ceil(nx / 4)), max(1, math.ceil(ny / 4))
        self.tile_count = len(self._levels[0].bins)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemUsesExtendedStyleOption, True)
        self.setZValue(0)
        self.set_layer_color(color, resolve)

    def boundingRect(self) -> QRectF:
        return QRectF(self._bounds)

    def paint(self, painter, option, widget=None):
        exposed = option.exposedRect.intersected(self._bounds)
        if exposed.isEmpty():
            return
        for level in self._levels:
            key = level.visible_cells(exposed)
            ix0, iy0, ix1, iy1 = key
            if (ix1 - ix0 + 1) * (iy1 - iy0 + 1) <= self.MAX_VISIBLE_BINS or level is self._levels[-1]:
                break
        painter.save()
        level.paint(painter, exposed, key, self._apply_style)
        painter.restore()

    def _apply_style(self, painter, style):
        pen, brush = self._pens.get(style) or self._pens[(None, False)]
        painter.setPen(pen)
        painter.setBrush(brush)

    def set_layer_color(self, color: QColor, resolve=None):
        """Layer colour for BYLAYER paths; ``resolve(spec)`` for entity colours."""
        self._pens = {}
        for style in {*self.styles, (None, False)}:
            spec, filled = style
            pen_color = color if spec is None or resolve is None else resolve(spec)
            pen = QPen(pen_color)
            pen.setCosmetic(True)
            pen.setWidth(0)
            self._pens[style] = (pen, QBrush(pen_color) if filled else QBrush(Qt.BrushStyle.NoBrush))
        self.update()


class AnalysisGraphic(QGraphicsPathItem):
    """Selectable overlay for geometry emitted by the existing analysis API."""
    # Pick width in scene (raw drawing) units. 10 suits a drawing in cm
    # (10 cm); the window passes the same physical width for other scales, so
    # a paper-scale drawing in metres (a column is 0.01 units) does not get a
    # 10-unit halo around every element (2026-12-14 audit: zoom-to-row 125 to
    # 2 649 times too wide, click test 0/63).
    DEFAULT_HIT_WIDTH = 10.0

    def __init__(self, path: QPainterPath, key: str, category: str, color: QColor, parent=None,
                 hit_width: float | None = None):
        super().__init__(path, parent)
        self._hit_width = (float(hit_width) if hit_width is not None and math.isfinite(hit_width) and hit_width > 0
                           else self.DEFAULT_HIT_WIDTH)
        self.key = key
        self.category = category
        self.setData(0, {"analysis_key": key, "category": category})
        self.setBrush(Qt.BrushStyle.NoBrush)
        self._base_color = QColor(color)
        self.setZValue(8)
        self.setFlag(QGraphicsPathItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.setAcceptedMouseButtons(Qt.MouseButton.LeftButton)
        self._set_pen(False)

    def _set_pen(self, selected: bool):
        pen = QPen(QColor("#ffffff") if selected else self._base_color,
                   3.0 if selected else 2.0,
                   Qt.PenStyle.DashDotLine if self.category in {"estimated_axes", "low_evidence_axes"}
                   else Qt.PenStyle.DashLine if self.category.endswith("uncertain")
                   else Qt.PenStyle.SolidLine,
                   Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
        pen.setCosmetic(True)
        self.setPen(pen)

    def itemChange(self, change, value):
        if change == QGraphicsPathItem.GraphicsItemChange.ItemSelectedHasChanged:
            self._set_pen(bool(value))
        return super().itemChange(change, value)

    def shape(self):
        from PySide6.QtGui import QPainterPathStroker
        stroker = QPainterPathStroker()
        stroker.setWidth(self._hit_width)
        path = self.path()
        shape = stroker.createStroke(path)
        # A closed contour (column, wall) is picked by its inside too: the
        # outline alone left a 30 cm column a ring a few centimetres wide.
        count = path.elementCount()
        if count >= 4:
            first, last = path.elementAt(0), path.elementAt(count - 1)
            if first.x == last.x and first.y == last.y:
                shape.setFillRule(Qt.FillRule.WindingFill)
                shape.addPath(path)
        return shape


class CadView(QGraphicsView):
    def __init__(self, scene: QGraphicsScene, parent=None):
        super().__init__(scene, parent)
        self.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.TextAntialiasing)
        self.setViewportUpdateMode(QGraphicsView.ViewportUpdateMode.MinimalViewportUpdate)
        self.setDragMode(QGraphicsView.DragMode.NoDrag)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        # Zoom anchoring is handled explicitly so scroll-bar rounding cannot
        # make the point under the pointer drift during repeated zoom steps.
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.NoAnchor)
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorViewCenter)
        self.setBackgroundBrush(QColor("#212830"))
        self.setFrameShape(QGraphicsView.Shape.NoFrame)
        self._pan = False
        self._pan_pos = QPointF()
        self._pan_remainder = QPointF()
        self._pending_pan = QPointF()
        self._pending_zoom_log = 0.0
        self._pending_zoom_position = QPointF()
        self._input_flush_timer = QTimer(self)
        self._input_flush_timer.setSingleShot(True)
        self._input_flush_timer.setInterval(8)
        self._input_flush_timer.timeout.connect(self._flush_navigation_input)
        self._fit_scale = 1.0
        self.scale_changed_callback = None
        self.cursor_callback = None
        self.select_callback = None
        self.first_paint_callback = None
        self.region_selection_mode = False
        self.region_callback = None
        self.calibration_pick_callback = None
        self.calibration_cancel_callback = None
        # Shown over the empty canvas until a drawing is loaded.
        self.empty_hint = ""
        self.file_drop_callback = None
        self.setAcceptDrops(True)
        self.calibration_hover_callback = None
        self._calibration_pick_slot: int | None = None
        self._region_start: QPointF | None = None
        self._region_preview: QGraphicsRectItem | None = None
        self.setMouseTracking(True)
        self.viewport().setMouseTracking(True)

    def _zoom_by(self, factor: float, position: QPoint | QPointF | None = None):
        if not math.isfinite(factor) or factor <= 0:
            return
        transform = self.transform()
        current_scale = math.hypot(transform.m11(), transform.m12())
        if not math.isfinite(current_scale) or current_scale <= 0:
            return
        if position is None:
            position = QPointF(self.viewport().rect().center())
        point = QPoint(round(position.x()), round(position.y()))
        base = self._fit_scale if math.isfinite(self._fit_scale) and self._fit_scale > 0 else current_scale
        ratio = current_scale / base
        target_ratio = max(1e-5, min(1e5, ratio * factor))
        factor = target_ratio / ratio
        if not math.isfinite(factor) or abs(factor - 1.0) < 1e-12:
            return

        scene_anchor = self.mapToScene(point)
        self.scale(factor, factor)
        mapped = self.viewportTransform().map(scene_anchor)
        correction = QPointF(point.x() - mapped.x(), point.y() - mapped.y())
        transform = self.transform()
        # Fractional translation preserves the pointer anchor without losing
        # sub-pixel corrections to the integer-valued scroll bars.
        transform.setMatrix(
            transform.m11(), transform.m12(), transform.m13(),
            transform.m21(), transform.m22(), transform.m23(),
            transform.dx() + correction.x(), transform.dy() + correction.y(),
            transform.m33(),
        )
        self.setTransform(transform)

    def _pan_by(self, delta: QPointF):
        if delta.x() == 0 and delta.y() == 0:
            return
        sx = -delta.x() + self._pan_remainder.x()
        sy = -delta.y() + self._pan_remainder.y()
        ix = round(sx)
        iy = round(sy)
        self._pan_remainder = QPointF(sx - ix, sy - iy)
        self.horizontalScrollBar().setValue(self.horizontalScrollBar().value() + ix)
        self.verticalScrollBar().setValue(self.verticalScrollBar().value() + iy)

    def _queue_pan(self, delta: QPointF):
        self._pending_pan += delta
        if not self._input_flush_timer.isActive():
            self._input_flush_timer.start()

    def _queue_zoom(self, factor: float, position: QPointF):
        if math.isfinite(factor) and factor > 0:
            self._pending_zoom_log += math.log(factor)
            self._pending_zoom_position = QPointF(position)
            if not self._input_flush_timer.isActive():
                self._input_flush_timer.start()

    def _flush_navigation_input(self):
        pan = self._pending_pan
        zoom_log = self._pending_zoom_log
        zoom_position = self._pending_zoom_position
        self._pending_pan = QPointF()
        self._pending_zoom_log = 0.0
        if pan.x() or pan.y():
            self._pan_by(pan)
        if zoom_log:
            self._zoom_by(math.exp(max(-20.0, min(20.0, zoom_log))), zoom_position)

    def set_region_selection_mode(self, enabled: bool):
        self.region_selection_mode = enabled
        self._region_start = None
        if self._region_preview is not None:
            self.scene().removeItem(self._region_preview)
            self._region_preview = None
        self.setCursor(Qt.CursorShape.CrossCursor if enabled else Qt.CursorShape.ArrowCursor)

    def set_calibration_pick_slot(self, slot: int | None):
        self._calibration_pick_slot = slot
        if slot is not None:
            self.setCursor(Qt.CursorShape.CrossCursor)
        elif not self.region_selection_mode and not self._pan:
            self.setCursor(Qt.CursorShape.ArrowCursor)

    PINCH_GAIN = 1.6

    def viewportEvent(self, event):
        if not _PERF_LOG:
            return super().viewportEvent(event)
        started = time.perf_counter()
        result = super().viewportEvent(event)
        elapsed = (time.perf_counter() - started) * 1000
        if elapsed >= 2.0 and event.type() != QEvent.Type.Paint:
            _PERF_LOG.write(f"{time.time():.3f}\tevent:{event.type().name}\t{elapsed:.2f}\n")
            _PERF_LOG.flush()
        return result

    @staticmethod
    def _dropped_cad_path(event):
        mime = event.mimeData()
        if mime is None or not mime.hasUrls():
            return None
        for url in mime.urls():
            path = url.toLocalFile()
            if path and Path(path).suffix.lower() in (".dxf", ".dwg"):
                return path
        return None

    def dragEnterEvent(self, event):
        if self.file_drop_callback is not None and self._dropped_cad_path(event):
            event.acceptProposedAction()
        else:
            super().dragEnterEvent(event)

    def dragMoveEvent(self, event):
        if self.file_drop_callback is not None and self._dropped_cad_path(event):
            event.acceptProposedAction()
        else:
            super().dragMoveEvent(event)

    def dropEvent(self, event):
        path = self._dropped_cad_path(event) if self.file_drop_callback is not None else None
        if path:
            event.acceptProposedAction()
            self.file_drop_callback(path)
        else:
            super().dropEvent(event)

    def drawForeground(self, painter, rect):
        super().drawForeground(painter, rect)
        if not self.empty_hint:
            return
        painter.save()
        painter.resetTransform()
        font = painter.font()
        font.setPointSizeF(max(font.pointSizeF(), 10.0) * 1.35)
        painter.setFont(font)
        painter.setPen(QColor("#9aa7b4"))
        area = self.viewport().rect()
        margin = max(4, min(40, area.width() // 10, area.height() // 10))
        painter.drawText(area.adjusted(margin, margin, -margin, -margin),
                         int(Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap), self.empty_hint)
        painter.restore()

    def paintEvent(self, event):
        # Level of detail for text: decided once per zoom level, before Qt
        # walks the scene, so sub-pixel labels never reach the painter.
        callback = self.scale_changed_callback
        if callback:
            transform = self.transform()
            callback(math.hypot(transform.m11(), transform.m12()))
        started = time.perf_counter() if _PERF_LOG else 0.0
        super().paintEvent(event)
        if _PERF_LOG:
            transform = self.transform()
            _PERF_LOG.write(f"{time.time():.3f}\tpaint\t{(time.perf_counter() - started) * 1000:.2f}\t"
                            f"{math.hypot(transform.m11(), transform.m12()):.6g}\n")
            _PERF_LOG.flush()
        callback = self.first_paint_callback
        if callback:
            self.first_paint_callback = None
            callback()

    def wheelEvent(self, event):
        pixels = event.pixelDelta()
        device = event.device()
        phase = event.phase()
        phased_scroll = phase in {
            Qt.ScrollPhase.ScrollBegin, Qt.ScrollPhase.ScrollUpdate,
            Qt.ScrollPhase.ScrollEnd, Qt.ScrollPhase.ScrollMomentum,
        }
        if (not pixels.isNull() and
                ((device is not None and device.type() == QInputDevice.DeviceType.TouchPad) or phased_scroll)):
            self._queue_pan(QPointF(pixels))
            event.accept()
            return
        angle = event.angleDelta().y()
        if angle:
            # One conventional wheel notch (120 units) gives a 1.2x step;
            # partial/high-resolution wheel events remain smooth.
            factor = math.pow(1.2, max(-20.0, min(20.0, angle / 120.0)))
            if phased_scroll:
                self._queue_zoom(factor, event.position())
            else:
                self._zoom_by(factor, event.position())
        else:
            if pixels.isNull():
                event.ignore()
                return
            # macOS two-finger scrolling produces pixel deltas. Keep it as pan;
            # pinch gestures are handled separately as native zoom gestures.
            self._queue_pan(QPointF(pixels))
        event.accept()

    def event(self, event):
        if event.type() == QEvent.Type.NativeGesture:
            gesture = event.gestureType()
            if gesture == Qt.NativeGestureType.ZoomNativeGesture:
                value = float(event.value())
                if math.isfinite(value):
                    # Native magnification is incremental on macOS. Applied
                    # in log space so pinching in and out are symmetric; the
                    # gain makes leaving a close-up of a large sheet take
                    # fewer pinches. Clamping limits one malformed event.
                    factor = max(0.5, min(2.0, math.exp(self.PINCH_GAIN * value)))
                    self._queue_zoom(factor, event.position())
                event.accept()
                return True
            if gesture == Qt.NativeGestureType.PanNativeGesture:
                delta = event.delta()
                self._queue_pan(QPointF(delta))
                event.accept()
                return True
            if gesture == Qt.NativeGestureType.SmartZoomNativeGesture:
                self.parent().fit_drawing()
                event.accept()
                return True
        return super().event(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.MiddleButton or (
            event.button() == Qt.MouseButton.LeftButton and QApplication.keyboardModifiers() & Qt.KeyboardModifier.ShiftModifier
        ):
            self._pan = True
            self._pan_pos = event.position()
            self._pan_remainder = QPointF()
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            event.accept()
            return
        if event.button() == Qt.MouseButton.LeftButton and self.region_selection_mode:
            self._region_start = self.mapToScene(event.position().toPoint())
            if self._region_preview is None:
                self._region_preview = QGraphicsRectItem()
                pen = QPen(QColor("#ff9d00"), 0, Qt.PenStyle.DashLine)
                pen.setCosmetic(True)
                self._region_preview.setPen(pen)
                self._region_preview.setBrush(Qt.BrushStyle.NoBrush)
                self._region_preview.setZValue(20)
                self.scene().addItem(self._region_preview)
            event.accept()
            return
        if event.button() == Qt.MouseButton.LeftButton and self._calibration_pick_slot is not None:
            scene_point = self.mapToScene(event.position().toPoint())
            slot = self._calibration_pick_slot
            self._calibration_pick_slot = None
            if self.calibration_pick_callback:
                self.calibration_pick_callback(slot, scene_point)
            event.accept()
            return
        if event.button() == Qt.MouseButton.LeftButton and self.select_callback:
            self.select_callback(self.mapToScene(event.position().toPoint()))
        if event.button() == Qt.MouseButton.LeftButton:
            # Overlays lie on one another (an axis along a column face, a beam
            # axis through a column). Qt would take the topmost; the smallest
            # one under the pointer is the one that was aimed at.
            under = [item for item in self.items(event.position().toPoint())
                     if isinstance(item, AnalysisGraphic) and item.isVisible()]
            if under:
                def size(item):
                    box = item.path().boundingRect()
                    return box.width() ** 2 + box.height() ** 2
                target = min(under, key=size)
                self.scene().clearSelection()
                target.setSelected(True)
                event.accept()
                return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._region_start is not None:
            current = self.mapToScene(event.position().toPoint())
            self._region_preview.setRect(QRectF(self._region_start, current).normalized())
            event.accept()
        elif self._pan:
            pos = event.position()
            delta = pos - self._pan_pos
            self._pan_pos = pos
            self._queue_pan(delta)
        else:
            if self.cursor_callback:
                self.cursor_callback(self.mapToScene(event.position().toPoint()))
            if self.calibration_hover_callback and self._calibration_pick_slot is not None:
                self.calibration_hover_callback(self.mapToScene(event.position().toPoint()))
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if self._region_start is not None and event.button() == Qt.MouseButton.LeftButton:
            end = self.mapToScene(event.position().toPoint())
            rect = QRectF(self._region_start, end).normalized()
            self._region_start = None
            if rect.width() > 0 and rect.height() > 0 and self.region_callback:
                self.region_callback((rect.left(), -rect.bottom(), rect.right(), -rect.top()))
            event.accept()
            return
        if self._pan and event.button() in (Qt.MouseButton.MiddleButton, Qt.MouseButton.LeftButton):
            self._input_flush_timer.stop()
            self._flush_navigation_input()
            self._pan = False
            self.setCursor(Qt.CursorShape.CrossCursor if self._calibration_pick_slot is not None
                           else Qt.CursorShape.ArrowCursor)
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.MiddleButton:
            self._pan = False
            self._pan_remainder = QPointF()
            self.setCursor(Qt.CursorShape.ArrowCursor)
            self.parent().fit_drawing()
            event.accept()
            return
        super().mouseDoubleClickEvent(event)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            if self._calibration_pick_slot is not None:
                self._calibration_pick_slot = None
                if self.calibration_cancel_callback:
                    self.calibration_cancel_callback()
                event.accept()
                return
            parent = self.parent()
            if parent is not None and hasattr(parent, "_cancel_active_interaction"):
                parent._cancel_active_interaction()
            event.accept()
            return
        if event.key() == Qt.Key.Key_F:
            self.parent().fit_drawing()
            return
        if event.key() in (Qt.Key.Key_Plus, Qt.Key.Key_Equal):
            self._zoom_by(1.2)
            return
        if event.key() == Qt.Key.Key_Minus:
            self._zoom_by(1 / 1.2)
            return
        super().keyPressEvent(event)


