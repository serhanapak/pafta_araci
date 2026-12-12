"""Synthetic regression coverage for CAD text rendering in the Qt viewer."""

import os
import math
import time

# Set before importing Qt so this test also runs in headless test environments.
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import ezdxf
import pytest
from ezdxf.enums import TextEntityAlignment
from PySide6.QtCore import QPoint, QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QImage, QPainter, QPainterPath, QWheelEvent, QPalette
from PySide6.QtWidgets import QApplication, QStyleOptionGraphicsItem, QToolBar
from PySide6.QtTest import QTest

from gui.app import LayerBatch, LayerTree, MainWindow, ScaleCalibrationDialog, _polygon_path
from PySide6.QtWidgets import QTreeWidgetItem


HEIGHTS = (0.002, 0.003, 0.5, 5.0, 12.5)


@pytest.fixture(autouse=True)
def isolated_window_preferences(tmp_path, monkeypatch):
    # Closing a window saves its geometry. Sharing an INI across tests makes
    # later fit scales and text LOD depend on which window was closed first.
    monkeypatch.setenv("SCA_AYAR_DOSYASI", str(tmp_path / "gui-settings.ini"))


def test_layer_visibility_cell_click_toggles_once(qapp):
    tree = LayerTree()
    tree.setHeaderLabels(["On", "Layer"])
    item = QTreeWidgetItem(["", "STRUCTURAL"])
    item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
    item.setCheckState(0, Qt.CheckState.Checked)
    tree.addTopLevelItem(item)
    tree.resize(300, 100)
    tree.setColumnWidth(0, 60)
    tree.show()
    qapp.processEvents()
    rect = tree.visualItemRect(item)
    point = QPoint(55, rect.center().y())
    QTest.mouseClick(tree.viewport(), Qt.MouseButton.LeftButton, pos=point)
    assert item.checkState(0) == Qt.CheckState.Unchecked
    QTest.mouseClick(tree.viewport(), Qt.MouseButton.LeftButton, pos=point)
    assert item.checkState(0) == Qt.CheckState.Checked
    tree.close()


def test_layer_names_keep_contrast_when_platform_text_palette_is_light(qapp):
    window = MainWindow()
    palette = window.layer_tree.palette()
    palette.setColor(QPalette.ColorRole.Base, QColor("white"))
    palette.setColor(QPalette.ColorRole.Text, QColor("white"))
    window.layer_tree.setPalette(palette)
    drawing = ezdxf.new()
    drawing.layers.new("STRUCTURAL")
    window._layer_counts["STRUCTURAL"] = 2
    window._populate_layers(drawing)
    item = window.layer_tree.topLevelItem(0)
    assert item.foreground(2).color().value() < 80
    window.close()


def test_toolbar_icons_use_contrasting_color_with_light_toolbar_palette(qapp):
    original = qapp.palette()
    palette = QPalette(original)
    for role in (QPalette.ColorRole.Window, QPalette.ColorRole.Button,
                 QPalette.ColorRole.Base, QPalette.ColorRole.Text):
        palette.setColor(role, QColor("white"))
    qapp.setPalette(palette)
    window = MainWindow()
    try:
        toolbar = window.findChild(QToolBar, "viewToolbar")
        icon = toolbar.actions()[0].icon()
        pixmap = icon.pixmap(18, 18)
        colors = [pixmap.toImage().pixelColor(x, y) for x in range(18) for y in range(18)]
        visible = [color for color in colors if color.alpha() > 0]
        assert visible and min(color.value() for color in visible) < 100
    finally:
        window.close()
        qapp.setPalette(original)


def test_restored_window_is_repositioned_inside_available_screen(qapp):
    window = MainWindow()
    screen = qapp.primaryScreen()
    if screen is None:
        pytest.skip("No screen is available in this Qt platform")
    bounds = screen.availableGeometry()
    window.resize(min(640, bounds.width()), min(480, bounds.height()))
    window.move(bounds.right() + 100, bounds.bottom() + 100)
    window._keep_window_on_screen()
    frame = window.frameGeometry()
    assert frame.left() >= bounds.left()
    assert frame.top() >= bounds.top()
    assert frame.right() <= bounds.right()
    assert frame.bottom() <= bounds.bottom()
    window.close()
TEXT_ALIGNMENTS = (
    TextEntityAlignment.LEFT,
    TextEntityAlignment.CENTER,
    TextEntityAlignment.RIGHT,
    TextEntityAlignment.MIDDLE_CENTER,
    TextEntityAlignment.TOP_CENTER,
)


@pytest.fixture(scope="module")
def qapp():
    app = QApplication.instance() or QApplication([])
    app.setQuitOnLastWindowClosed(False)
    yield app


def _wait_for_drawing_load(qapp, window, expected_path, timeout=5.0):
    deadline = time.monotonic() + timeout
    expected_path = str(expected_path.resolve())
    while time.monotonic() < deadline:
        qapp.processEvents()
        if (window._file_path == expected_path and window._load_worker is None
                and window._layer_items):
            return
        QTest.qWait(10)
    pytest.fail(f"Drawing load did not finish for {expected_path}")


def _type_spin_value(spin, value, qapp):
    spin.window().advanced_group.setChecked(True)
    spin.window().show()
    qapp.processEvents()
    spin.setFocus()
    spin.lineEdit().selectAll()
    QTest.keyClicks(spin.lineEdit(), str(value))
    QTest.keyClick(spin.lineEdit(), Qt.Key.Key_Tab)
    qapp.processEvents()


def test_synthetic_text_and_dimension_mtext_keep_cad_scale_and_anchors(qapp, tmp_path):
    """Small DXF text stays proportional and aligned at sub-unit and normal heights."""
    doc = ezdxf.new("R2018")
    msp = doc.modelspace()
    doc.layers.add("TEXT_SCALE")
    doc.layers.add("DIM_SCALE")
    dimension_handles = {}

    for index, height in enumerate(HEIGHTS):
        x = index * 30.0
        text = msp.add_text(f"T{index}", dxfattribs={"layer": "TEXT_SCALE", "height": height})
        text.set_placement((x, 0.0), align=TEXT_ALIGNMENTS[index])

        style_name = f"DIM_TEXT_{index}"
        doc.dimstyles.new(style_name, dxfattribs={"dimtxt": height, "dimscale": 1.0, "dimlfac": 1.0})
        dimension = msp.add_linear_dim(
            base=(x, 10.0),
            p1=(x, 0.0),
            p2=(x + 20.0, 0.0),
            dimstyle=style_name,
            dxfattribs={"layer": "DIM_SCALE"},
        )
        dimension.render()
        dimension_handles[dimension.dimension.dxf.handle] = height

    dxf_path = tmp_path / "synthetic_text_scale.dxf"
    doc.saveas(dxf_path)

    window = MainWindow(str(dxf_path))
    try:
        _wait_for_drawing_load(qapp, window, dxf_path)
        text_items = window._text_items_by_layer["TEXT_SCALE"]
        dimension_items = window._text_items_by_layer["DIM_SCALE"]
        assert len(text_items) == len(dimension_items) == len(HEIGHTS)

        source_doc = ezdxf.readfile(dxf_path)
        source_msp = source_doc.modelspace()
        expected_dimensions = {}
        for dimension in source_msp.query("DIMENSION"):
            virtual_mtext = [
                entity for entity in dimension.virtual_entities()
                if entity.dxftype() == "MTEXT"
            ]
            assert len(virtual_mtext) == 1
            expected_dimensions[dimension.dxf.handle] = virtual_mtext[0]

        text_by_handle = {item.data(0)["source_handle"]: item for item in text_items}
        source_texts = {entity.dxf.handle: entity for entity in source_msp.query("TEXT[layer==\"TEXT_SCALE\"]")}
        for source_handle, source_text in source_texts.items():
            item = text_by_handle[source_handle]
            height = float(source_text.dxf.height)
            bounds = item.sceneBoundingRect()
            assert item.data(0)["text_height_raw"] == pytest.approx(height)
            assert bounds.height() == pytest.approx(height, rel=1e-9, abs=1e-10)
            alignment_name = TEXT_ALIGNMENTS[HEIGHTS.index(height)].name
            assert item.data(0)["alignment"] == alignment_name

            _, placement, _ = source_text.get_placement()
            source_anchor = source_text.ocs().to_wcs(placement)
            assert item.pos().x() == pytest.approx(source_anchor.x)
            assert item.pos().y() == pytest.approx(-source_anchor.y)
            if alignment_name in {"LEFT", "CENTER", "RIGHT"}:
                assert bounds.bottom() == pytest.approx(-source_anchor.y, abs=1e-10)
            if alignment_name in {"CENTER", "MIDDLE_CENTER", "TOP_CENTER"}:
                assert bounds.center().x() == pytest.approx(source_anchor.x, abs=1e-9)
            if alignment_name == "RIGHT":
                assert bounds.right() == pytest.approx(source_anchor.x, abs=1e-9)
            if alignment_name == "MIDDLE_CENTER":
                assert bounds.center().y() == pytest.approx(-source_anchor.y, abs=1e-9)
            if alignment_name == "TOP_CENTER":
                assert bounds.top() == pytest.approx(-source_anchor.y, abs=1e-9)

        dimension_by_handle = {item.data(0)["source_handle"]: item for item in dimension_items}
        assert set(dimension_by_handle) == set(dimension_handles)
        for source_handle, height in dimension_handles.items():
            item = dimension_by_handle[source_handle]
            virtual_mtext = expected_dimensions[source_handle]
            anchor = virtual_mtext.ocs().to_wcs(virtual_mtext.dxf.insert)
            bounds = item.sceneBoundingRect()
            assert item.data(0)["entity_type"] == "MTEXT"
            assert item.data(0)["text_height_raw"] == pytest.approx(height)
            assert item.data(0)["alignment"] == "ATTACHMENT_5"
            assert bounds.height() == pytest.approx(height, rel=1e-9, abs=1e-10)
            assert item.pos().x() == pytest.approx(anchor.x)
            assert item.pos().y() == pytest.approx(-anchor.y)
            # MTEXT attachment 5 is middle-center, so its visual bounds center on its anchor.
            assert bounds.center().x() == pytest.approx(anchor.x, abs=1e-9)
            assert bounds.center().y() == pytest.approx(-anchor.y, abs=1e-9)
    finally:
        window.close()


def test_custom_scale_dialog_accepts_explicit_reference_and_blocks_conflict(qapp):
    dialog = ScaleCalibrationDialog(initial_unit="cm")
    _type_spin_value(dialog.point_spins[0][0], "0", qapp)
    _type_spin_value(dialog.point_spins[0][1], "0", qapp)
    _type_spin_value(dialog.point_spins[1][0], "100", qapp)
    _type_spin_value(dialog.point_spins[1][1], "0", qapp)
    dialog.distance_spin.setValue(10)
    dialog.source_edit.setText("synthetic reference A")
    dialog.add_reference_button.click()

    assert dialog.result.durum == "TEK_REFERANS"
    assert dialog.apply_button.isEnabled()
    assert dialog.result.olcek_modeli.ham_birim_per_birim == pytest.approx(10)

    dialog.point_spins[0][0].setValue(0)
    dialog.point_spins[0][1].setValue(100)
    dialog.point_spins[1][0].setValue(100)
    dialog.point_spins[1][1].setValue(100)
    dialog.distance_spin.setValue(20)
    dialog.source_edit.setText("contradictory synthetic reference B")
    dialog.add_reference_button.click()

    assert dialog.result.durum == "CELISKILI_REFERANS"
    assert dialog.result.olcek_modeli is None
    assert not dialog.apply_button.isEnabled()
    dialog.close()
    qapp.processEvents()


def test_line_loop_column_overlay_uses_closed_rotated_source_vertices():
    """GUI path follows the exact rotated WCS contour, not a bounding box."""
    points = [(2.0, 3.0), (4.0, 4.0), (3.0, 6.0), (1.0, 5.0)]
    path = _polygon_path(points)
    assert path.elementCount() == 5  # four source corners plus the closing edge
    for index, (x, y) in enumerate(points):
        element = path.elementAt(index)
        assert element.x == pytest.approx(x)
        assert element.y == pytest.approx(-y)
    closing = path.elementAt(4)
    assert (closing.x, closing.y) == pytest.approx((points[0][0], -points[0][1]))
    assert path.contains(QPointF(2.5, -4.5))


def test_opening_new_drawing_clears_stale_analysis_and_layer_mapping(qapp, tmp_path):
    first = ezdxf.new("R2018")
    first.layers.add("PENC4")
    first.modelspace().add_line((0, 0), (10, 0), dxfattribs={"layer": "PENC4"})
    first_path = tmp_path / "first.dxf"
    first.saveas(first_path)

    second = ezdxf.new("R2018")
    second.layers.add("COLUMNAS")
    second.modelspace().add_line((100, 100), (120, 100), dxfattribs={"layer": "COLUMNAS"})
    second_path = tmp_path / "second.dxf"
    second.saveas(second_path)

    window = MainWindow(str(first_path))
    try:
        _wait_for_drawing_load(qapp, window, first_path)
        window._last_report = object()
        window._last_axis_report = object()
        window._analysis_layer_selection = {"kolon": ["PENC4"]}
        window._region_selected((0, 0, 10, 10))
        window.open_drawing(str(second_path))
        _wait_for_drawing_load(qapp, window, second_path)

        assert window._file_path == str(second_path.resolve())
        assert window._last_report is None
        assert window._last_axis_report is None
        assert window._analysis_layer_selection == {}
        assert window._region_bounds is None
        assert all(selector.currentData() is None for selector in window._analysis_layer_selectors.values())
    finally:
        window.close()
        qapp.processEvents()


def test_viewport_zoom_anchor_pan_range_and_results_dock_geometry(qapp, tmp_path):
    """Navigation margins keep cursor anchoring and pan range at ordinary zoom levels."""
    drawing = ezdxf.new()
    model = drawing.modelspace()
    drawing.layers.new("BEAM")
    for index in range(12):
        model.add_line((index * 100.0, 0), (index * 100.0 + 80, 600),
                       dxfattribs={"layer": "BEAM"})
    model.add_text("Synthetic viewport", dxfattribs={"layer": "BEAM", "height": 18}).set_placement((0, 620))
    source = tmp_path / "viewport-navigation.dxf"
    drawing.saveas(source)

    window = MainWindow()
    window.show()
    window.open_drawing(str(source))
    _wait_for_drawing_load(qapp, window, source)
    view = window.view
    bounds = window._drawing_bounds
    scene_rect = window.scene.sceneRect()
    assert scene_rect.contains(bounds)
    assert scene_rect.width() >= bounds.width() * 8
    assert scene_rect.height() >= bounds.height() * 8

    position = QPointF(view.viewport().width() * 0.73, view.viewport().height() * 0.42)
    point = position.toPoint()
    QTest.mouseMove(view.viewport(), point)
    qapp.processEvents()
    before = view.mapToScene(point)
    global_point = view.viewport().mapToGlobal(point)
    text_items = [graphic for group in window._text_items_by_layer.values() for graphic in group]
    source_geometry_visibility = {
        layer: graphic.isVisible() for layer, graphic in window._layer_items.items()
    }
    assert text_items and all(graphic.isVisible() for graphic in text_items)
    for index in range(90):
        event = QWheelEvent(
            QPointF(point), QPointF(global_point), QPoint(0, 0), QPoint(0, -1),
            Qt.MouseButton.NoButton, Qt.KeyboardModifier.NoModifier,
            Qt.ScrollPhase.NoScrollPhase, False,
        )
        qapp.sendEvent(view.viewport(), event)
        qapp.processEvents()


        if index == 0:
            assert all(graphic.isVisible() for graphic in text_items)
            assert {
                layer: graphic.isVisible() for layer, graphic in window._layer_items.items()
            } == source_geometry_visibility
    after = view.mapToScene(point)
    current_scale = abs(view.transform().m11())
    drift = math.dist((before.x(), before.y()), (after.x(), after.y()))
    assert drift <= 1.5 / current_scale
    QTest.qWait(180)
    assert all(graphic.isVisible() for graphic in text_items)

    window.fit_drawing()
    qapp.processEvents()
    scroll_before = view.horizontalScrollBar().value()
    view._pan_by(QPointF(-80, 0))
    assert view.horizontalScrollBar().value() - scroll_before >= 70
    assert all(graphic.isVisible() for graphic in text_items)
    QTest.qWait(180)
    assert all(graphic.isVisible() for graphic in text_items)

    center_before = view.mapToScene(view.viewport().rect().center())
    window.results_dock.show()
    qapp.processEvents()
    center_after = view.mapToScene(view.viewport().rect().center())
    assert math.dist((center_before.x(), center_before.y()), (center_after.x(), center_after.y())) <= 3 / abs(view.transform().m11())
    screen = qapp.primaryScreen()
    if screen is not None:
        assert window.height() <= screen.availableGeometry().height()
        assert window.results_dock.height() <= window.results_dock.maximumHeight()

    window.close()
    qapp.processEvents()


def test_layer_batch_paints_only_exposed_spatial_chunks(qapp):
    """A large source layer remains geometrically intact but paints viewport bins only."""
    bounds = QRectF(0, 0, 1000, 1000)
    local = QPainterPath()
    local.moveTo(410, 500)
    local.lineTo(490, 500)
    far = QPainterPath()
    far.moveTo(800, 800)
    far.lineTo(900, 900)
    item = LayerBatch("TEST", [(local, local.boundingRect()), (far, far.boundingRect())],
                      QColor("#ff0000"), bounds, (100, 100))
    assert item.path_count == 2
    assert item.tile_count > 1

    image = QImage(100, 100, QImage.Format.Format_ARGB32_Premultiplied)
    image.fill(QColor("#ffffff"))
    painter = QPainter(image)
    painter.translate(-400, -450)
    option = QStyleOptionGraphicsItem()
    option.exposedRect = QRectF(400, 450, 100, 100)
    item.paint(painter, option)
    painter.end()
    assert image.pixelColor(50, 50).red() > 200
    assert image.pixelColor(90, 90) == QColor("#ffffff")




def test_sub_pixel_text_is_skipped_until_zoomed_and_respects_layer_toggle(qapp, tmp_path):
    """Wide views of real sheets spent ~90 % of each frame on invisible labels."""
    path = tmp_path / "lod.dxf"
    doc = ezdxf.new("R2010")
    doc.layers.add("NOTES")
    doc.modelspace().add_line((0, 0), (10000, 10000))
    doc.modelspace().add_text("tiny", height=1.0, dxfattribs={"layer": "NOTES", "insert": (5000, 5000)})
    doc.saveas(path)
    window = MainWindow(str(path))
    window.resize(800, 600)
    window.show()
    _wait_for_drawing_load(qapp, window, path)
    window.view.fitInView(QRectF(0, -10000, 10000, 10000), Qt.AspectRatioMode.KeepAspectRatio)
    window.view.viewport().repaint()
    qapp.processEvents()
    (text,) = window._text_items_by_layer["NOTES"]
    assert not text.isVisible()  # 1 unit is ~0.06 px at this zoom
    window.view.scale(100, 100)
    window.view.viewport().repaint()
    assert text.isVisible()
    window._set_layer_source_visibility("NOTES", False)
    assert not text.isVisible()
    window.view.scale(0.01, 0.01)
    window.view.viewport().repaint()
    window.view.scale(100, 100)
    window.view.viewport().repaint()
    assert not text.isVisible()  # zooming must not resurrect a hidden layer
    window._set_layer_source_visibility("NOTES", True)
    assert text.isVisible()
    window.close()


def test_text_item_data_is_light_mapping_and_recolours_with_background(qapp, tmp_path):
    """Text items carry a read-only mapping (not a per-item QVariantMap copy)."""
    from collections.abc import Mapping
    doc = ezdxf.new()
    doc.layers.add("T", color=1)
    msp = doc.modelspace()
    msp.add_text("ABC", dxfattribs={"layer": "T", "height": 2.5, "color": 256})
    msp.add_text("RED", dxfattribs={"layer": "T", "height": 2.5, "color": 3})
    msp.add_line((0, 0), (10, 0), dxfattribs={"layer": "T"})   # the load helper waits for a layer batch
    path = tmp_path / "t.dxf"
    doc.saveas(path)
    window = MainWindow(str(path))
    try:
        _wait_for_drawing_load(qapp, window, path)
        items = window._text_items_by_layer["T"]
        data = [item.data(0) for item in items]
        assert all(isinstance(d, Mapping) for d in data)
        plain = dict(data[0])
        assert set(plain) >= {"text", "source_handle", "analysis_handle", "entity_type", "layer",
                              "text_height_raw", "alignment", "insert_chain", "placement_id"}
        assert sorted(d["text"] for d in data) == ["ABC", "RED"]
        assert plain["layer"] == "T" and plain["text_height_raw"] == pytest.approx(2.5)
        with pytest.raises(KeyError):
            data[0]["missing"]
        before = {d["text"]: item.brush().color().name() for d, item in zip(data, items)}
        window._set_white_background(not window._dark_background)
        after = {d["text"]: item.brush().color().name() for d, item in zip(data, items)}
        window._set_white_background(not window._dark_background)
        again = {d["text"]: item.brush().color().name() for d, item in zip(data, items)}
        assert again == before
        assert after["RED"] == before["RED"]                  # explicit ACI 3 does not invert
        assert after["ABC"] != before["ABC"] or before["ABC"] not in ("#ffffff", "#000000")
    finally:
        window.close()
