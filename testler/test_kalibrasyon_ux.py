"""Synthetic regression coverage for the calibration workflow and local store."""

import os
import math
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import ezdxf
import pytest
from PySide6.QtCore import QPointF
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication
from PySide6.QtTest import QTest

from gui.app import MainWindow, ScaleCalibrationDialog
from gui.calibration import CalibrationStore, dimension_suggestions, source_sha256
from pafta.olcu_ipucu import exploded_dimension_evidence
from pafta.kalibrasyon import KalibrasyonReferansi
from pafta.kalibrasyon import kalibrasyon_hesapla


@pytest.fixture(scope="module")
def qapp():
    app = QApplication.instance() or QApplication([])
    app.setQuitOnLastWindowClosed(False)
    yield app


def _dimension(doc, start, length, dimlfac, *, text=None, handle_marker=None):
    name = f"STYLE_{handle_marker or len(doc.dimstyles)}"
    style = doc.dimstyles.new(name, dxfattribs={"dimtxt": 1.0, "dimlfac": dimlfac})
    result = doc.modelspace().add_linear_dim(
        base=(start[0], start[1] + 2),
        p1=start,
        p2=(start[0] + length, start[1]),
        dimstyle=style.dxf.name,
    ).render()
    if text is not None:
        result.dimension.dxf.text = text
    return result.dimension


def _type_spin_value(spin, value, qapp):
    spin.window().advanced_group.setChecked(True)
    spin.window().show()
    qapp.processEvents()
    spin.setFocus()
    spin.lineEdit().selectAll()
    QTest.keyClicks(spin.lineEdit(), str(value))
    QTest.keyClick(spin.lineEdit(), Qt.Key.Key_Tab)
    qapp.processEvents()


def test_dimension_proposals_keep_consistent_and_conflicting_groups_visible():
    doc = ezdxf.new("R2018")
    first = _dimension(doc, (0, 0), 10, 2, handle_marker="A")
    second = _dimension(doc, (30, 0), 20, 2, handle_marker="B", text="OVERRIDE")
    third = _dimension(doc, (70, 0), 10, 4, handle_marker="C")
    suggestions = dimension_suggestions(doc)

    by_handle = {item.handle: item for item in suggestions}
    assert set(by_handle) == {first.dxf.handle, second.dxf.handle, third.dxf.handle}
    assert by_handle[first.dxf.handle].candidate_distance == pytest.approx(20)
    assert by_handle[first.dxf.handle].candidate_scale == pytest.approx(0.5)
    assert by_handle[first.dxf.handle].group == by_handle[second.dxf.handle].group
    assert by_handle[third.dxf.handle].group != by_handle[first.dxf.handle].group
    assert by_handle[second.dxf.handle].status == "OVERRIDE_REVIEW"
    assert "DIMLFAC=2" in by_handle[second.dxf.handle].source


def test_region_scoped_dimension_bulk_add_ignores_other_plan_context(qapp):
    doc = ezdxf.new("R2018")
    local_a = _dimension(doc, (0, 0), 10, 2, handle_marker="LOCAL_A")
    local_b = _dimension(doc, (20, 0), 20, 2, handle_marker="LOCAL_B")
    remote = _dimension(doc, (100, 0), 30, 2, handle_marker="DETAIL")
    region = (-1, -1, 45, 5)
    suggestions = dimension_suggestions(doc, region=region)
    by_handle = {item.handle: item for item in suggestions}
    assert by_handle[local_a.dxf.handle].region_scope == "IN_SCOPE"
    assert by_handle[local_b.dxf.handle].region_scope == "IN_SCOPE"
    assert by_handle[remote.dxf.handle].region_scope == "OUT_OF_SCOPE"

    dialog = ScaleCalibrationDialog(
        initial_unit="cm", dimension_rows=suggestions, analysis_region=region,
    )
    try:
        dialog._add_largest_group()
        assert {ref.kaynak.split(";")[0] for ref in dialog.references} == {
            f"DIMENSION {local_a.dxf.handle}", f"DIMENSION {local_b.dxf.handle}"
        }
        assert all(ref.kaynak_turu == "CIZIM_ICI_DIMENSION" for ref in dialog.references)
        assert len(dialog.references) == 2
    finally:
        dialog.close()


def test_exploded_measurement_rows_are_review_only_and_highlight_source_span(qapp):
    doc = ezdxf.new()
    msp = doc.modelspace()
    msp.add_line((0, 0), (0, 20), dxfattribs={"layer": "DIM_EXT"})
    msp.add_line((100, 0), (100, 20), dxfattribs={"layer": "DIM_EXT"})
    msp.add_line((0, 10), (45, 10), dxfattribs={"layer": "DIM_LINE"})
    msp.add_line((55, 10), (100, 10), dxfattribs={"layer": "DIM_LINE"})
    msp.add_text("100 cm", dxfattribs={"insert": (50, 10), "height": 2, "layer": "DIM_TEXT"})
    result = exploded_dimension_evidence(doc)
    assert result["candidate_count"] == 1

    highlighted = []
    dialog = ScaleCalibrationDialog(
        initial_unit="cm", exploded_rows=result["evidence"],
        exploded_scale_groups=result["scale_hypothesis_groups"],
        highlight_callback=lambda a, b, label: highlighted.append((a, b, label)),
    )
    try:
        assert dialog.exploded_table.rowCount() == 1
        dialog.exploded_table.setCurrentCell(0, 0)
        assert highlighted
        assert "exploded:" in highlighted[-1][2]
        assert dialog.references == []
        assert dialog.apply_button.isEnabled() is False
        assert result["physical_scale_verified"] is False
    finally:
        dialog.close()


def test_region_scoped_dimension_bulk_add_refuses_remote_only_references(qapp):
    doc = ezdxf.new("R2018")
    _dimension(doc, (100, 0), 10, 2)
    dialog = ScaleCalibrationDialog(
        initial_unit="cm", dimension_rows=dimension_suggestions(doc, region=(-1, -1, 30, 10)),
        analysis_region=(-1, -1, 30, 10),
    )
    try:
        dialog._add_largest_group()
        assert dialog.references == []
        assert "No usable DIMENSION reference lies inside" in dialog.status_label.text()
    finally:
        dialog.close()


def test_region_with_multiple_dimension_scales_does_not_auto_choose_largest(qapp):
    doc = ezdxf.new("R2018")
    _dimension(doc, (0, 0), 10, 2, handle_marker="SCALE_A")
    _dimension(doc, (20, 0), 10, 4, handle_marker="SCALE_B")
    region = (-1, -1, 45, 5)
    dialog = ScaleCalibrationDialog(
        initial_unit="cm", dimension_rows=dimension_suggestions(doc, region=region),
        analysis_region=region,
    )
    try:
        assert len(dialog._local_proposal_groups) == 2
        assert not dialog.add_consistent_group_button.isEnabled()
        dialog._add_largest_group()
        assert dialog.references == []
        assert "Multiple DIMENSION scale groups" in dialog.status_label.text()
    finally:
        dialog.close()


def test_unresolvable_dimension_is_visible_instead_of_silently_discarded():
    doc = ezdxf.new("R2018")
    valid = _dimension(doc, (0, 0), 10, 2)
    invalid = _dimension(doc, (20, 0), 5, 1)
    invalid.dxf.defpoint2 = (0, 0, 0)
    invalid.dxf.defpoint3 = (0, 0, 0)

    suggestions = {item.handle: item for item in dimension_suggestions(doc)}
    assert valid.dxf.handle in suggestions
    assert invalid.dxf.handle in suggestions
    assert suggestions[invalid.dxf.handle].status.startswith("UNRESOLVED:")
    assert suggestions[invalid.dxf.handle].candidate_distance is None


def test_largest_consistent_group_is_bulk_added_but_not_applied(qapp):
    doc = ezdxf.new("R2018")
    _dimension(doc, (0, 0), 10, 2)
    _dimension(doc, (30, 0), 20, 2)
    _dimension(doc, (70, 0), 10, 4)
    suggestions = dimension_suggestions(doc)
    dialog = ScaleCalibrationDialog(initial_unit="cm", dimension_rows=suggestions)
    try:
        dialog._add_largest_group()
        assert len(dialog.references) == 2
        assert dialog.result is not None
        assert dialog.result.olcek_modeli is not None
        assert dialog.result.durum == "COKLU_REFERANS_TUTARLI"
        assert dialog.result.olcek_modeli.ham_birim_per_birim == pytest.approx(0.5)
        assert dialog.result.olcek_modeli is not None  # proposal only until Apply is clicked
    finally:
        dialog.close()


def test_conflicting_dimension_groups_are_visible_and_block_scale_application(qapp):
    doc = ezdxf.new("R2018")
    _dimension(doc, (0, 0), 10, 2)
    _dimension(doc, (30, 0), 10, 4)
    suggestions = dimension_suggestions(doc)
    dialog = ScaleCalibrationDialog(initial_unit="cm", dimension_rows=suggestions)
    try:
        assert len({item.group for item in suggestions}) == 2
        assert dialog.dimension_table.rowCount() == 2
        for row in range(2):
            dialog.dimension_table.item(row, 0).setCheckState(Qt.CheckState.Checked)
        dialog._add_checked_suggestions()
        assert dialog.result.durum == "CELISKILI_REFERANS"
        assert dialog.result.olcek_modeli is None
        assert not dialog.apply_button.isEnabled()
    finally:
        dialog.close()


def test_viewport_point_pick_fills_wcs_fields_and_keeps_manual_mode_advanced(qapp):
    picked = []
    dialog = ScaleCalibrationDialog(
        initial_unit="cm", pick_callback=picked.append,
    )
    try:
        assert not dialog.coordinate_panel.isVisible()
        dialog._pick_point(0)
        assert picked == [0]
        dialog.set_picked_point(0, (12.25, -9.5), "endpoint snap · H1 · BEAM")
        assert dialog.point_spins[0][0].value() == pytest.approx(12.25)
        assert dialog.point_spins[0][1].value() == pytest.approx(-9.5)
        assert "endpoint snap" in dialog.point_labels[0].text()
    finally:
        dialog.close()


def test_manual_reference_requires_both_points_and_accepts_explicit_zero_coordinate(qapp):
    dialog = ScaleCalibrationDialog(initial_unit="cm")
    try:
        dialog.source_edit.setText("synthetic known span")
        dialog.distance_spin.setValue(10)
        _type_spin_value(dialog.point_spins[0][0], "5", qapp)
        _type_spin_value(dialog.point_spins[0][1], "0", qapp)
        dialog._add_reference()
        assert dialog.references == []
        assert "both WCS points" in dialog.status_label.text()

        # Explicitly editing an unchanged zero coordinate still marks a point
        # as supplied, then the distinct endpoint can be added safely.
        _type_spin_value(dialog.point_spins[1][0], "15", qapp)
        _type_spin_value(dialog.point_spins[1][1], "0", qapp)
        dialog._add_reference()
        assert len(dialog.references) == 1
        assert dialog.references[0].nokta_a == (5.0, 0.0)
        assert dialog.references[0].nokta_b == (15.0, 0.0)
    finally:
        dialog.close()


def test_focus_and_tab_without_editing_does_not_select_default_coordinates(qapp):
    dialog = ScaleCalibrationDialog(initial_unit="cm")
    try:
        dialog.advanced_group.setChecked(True)
        dialog.show()
        qapp.processEvents()
        dialog.source_edit.setText("untouched defaults")
        dialog.distance_spin.setValue(10)
        for point in dialog.point_spins:
            for spin in point:
                spin.setFocus()
                QTest.keyClick(spin.lineEdit(), Qt.Key.Key_Tab)
        qapp.processEvents()
        assert dialog._point_chosen == [False, False]
        dialog._add_reference()
        assert dialog.references == []
        assert "both WCS points" in dialog.status_label.text()
    finally:
        dialog.close()


def test_endpoint_and_midpoint_snap_index_selects_only_near_screen_points(qapp):
    window = MainWindow()
    window.show()
    qapp.processEvents()
    try:
        window._calibration_snap_points = [
            (5.0, -6.0, "endpoint", "A1", "BEAM"),
            (5.5, -6.0, "midpoint", "A2", "BEAM"),
        ]
        window._calibration_snap_x = [5.0, 5.5]
        endpoint = window._nearest_calibration_snap(QPointF(5.0, -6.0))
        midpoint = window._nearest_calibration_snap(QPointF(5.5, -6.0))
        assert endpoint is not None and endpoint[1:4] == ("endpoint", "A1", "BEAM")
        assert midpoint is not None and midpoint[1:4] == ("midpoint", "A2", "BEAM")
        assert window._nearest_calibration_snap(QPointF(1e6, 1e6)) is None
    finally:
        window.close()


def test_viewport_pick_and_escape_are_cooperative(qapp):
    window = MainWindow()
    window.resize(500, 400)
    window.show()
    qapp.processEvents()
    picks = []
    cancelled = []
    window.view.calibration_pick_callback = lambda slot, point: picks.append((slot, point))
    window.view.calibration_cancel_callback = lambda: cancelled.append(True)
    try:
        window.view.set_calibration_pick_slot(1)
        QTest.mouseClick(window.view.viewport(), Qt.MouseButton.LeftButton,
                         pos=window.view.viewport().rect().center())
        assert len(picks) == 1 and picks[0][0] == 1
        window.view.set_calibration_pick_slot(0)
        window.view.setFocus(Qt.FocusReason.OtherFocusReason)
        QTest.keyClick(window.view.viewport(), Qt.Key.Key_Escape)
        qapp.processEvents()
        assert cancelled == [True]
    finally:
        window.close()


def test_hidden_calibration_dialog_is_reused_and_cancel_restores_active_calibration(qapp, tmp_path):
    from gui.calibration import CalibrationStore

    window = MainWindow(calibration_store=CalibrationStore(tmp_path / "calibration.json"))
    doc = ezdxf.new("R2018")
    window._file_path = str(tmp_path / "drawing.dxf")
    window._source_sha256 = "a" * 64
    window._doc_for_color = doc
    window._calibration_result = kalibrasyon_hesapla(
        [KalibrasyonReferansi((0, 0), (10, 0), 5, "cm", "old active calibration")], "cm"
    )
    window._restore_active_calibration_overlay()
    assert window._calibration_overlay_items
    window._open_calibration_dialog()
    dialog = window._calibration_dialog
    assert dialog is not None
    dialog.hide()  # Point picking temporarily hides this same dialog.
    window._open_calibration_dialog()
    qapp.processEvents()
    assert window._calibration_dialog is dialog
    assert dialog.isVisible()
    dialog.reject()
    qapp.processEvents()
    assert window._calibration_dialog is None
    assert window._calibration_result is not None
    assert window._calibration_overlay_items
    window.close()


def test_clear_active_calibration_removes_stale_results_but_keeps_saved_store(qapp, tmp_path):
    window = MainWindow()
    window._calibration_result = object()
    window.reset_calibration_action.setEnabled(True)
    window._last_report = object()
    window._last_axis_report = object()
    window.results_table.setRowCount(1)
    window._clear_active_calibration()
    assert window._calibration_result is None
    assert window.unit_combo.isEnabled()
    assert window.reset_calibration_action.isEnabled() is False
    assert window._last_report is None
    assert window._last_axis_report is None
    assert window.results_table.rowCount() == 0
    window.close()


def test_saved_calibration_requires_same_path_and_content_hash(tmp_path):
    source = tmp_path / "drawing.dxf"
    source.write_bytes(b"synthetic drawing revision one")
    store = CalibrationStore(tmp_path / "app-data" / "calibrations.json")
    digest = source_sha256(source)
    reference = KalibrasyonReferansi(
        (0, 0), (10, 0), 5, "cm", "synthetic ruler", 0.1, "ref-1",
    )
    store.save(source, digest, "cm", [reference])
    assert store.matching(source, digest)["references"][0]["reference_id"] == "ref-1"
    assert store.matching(source, "0" * 64) is None
    assert store.has_stale_record(source, "0" * 64)

    source.write_bytes(b"synthetic drawing revision two")
    changed_digest = source_sha256(source)
    assert changed_digest != digest
    assert store.matching(source, changed_digest) is None
    assert store.has_stale_record(source, changed_digest)


def test_saved_calibrations_are_isolated_by_wcs_region(tmp_path):
    source = tmp_path / "regional.dxf"
    source.write_bytes(b"synthetic regional plan")
    digest = source_sha256(source)
    store = CalibrationStore(tmp_path / "regional-calibrations.json")
    first_region = [0.0, 0.0, 10.0, 10.0]
    second_region = [20.0, 0.0, 30.0, 10.0]
    first = KalibrasyonReferansi((1, 1), (2, 1), 5, "cm", "region A")
    second = KalibrasyonReferansi((21, 1), (22, 1), 10, "cm", "region B")
    store.save(source, digest, "cm", [first], region=first_region)
    store.save(source, digest, "cm", [second], region=second_region)
    assert store.matching(source, digest, region=first_region)["references"][0]["source"] == "region A"
    assert store.matching(source, digest, region=second_region)["references"][0]["source"] == "region B"
    assert store.matching(source, digest) is None
    assert store.has_stale_record(source, digest, region=[40, 40, 50, 50]) is False
    assert store.has_other_region_record(source, digest, region=[40, 40, 50, 50]) is True


def test_region_scoped_store_rejects_outside_reference_without_replacing_current_record(tmp_path):
    source = tmp_path / "region-boundary.dxf"
    source.write_bytes(b"synthetic regional drawing")
    digest = source_sha256(source)
    region = [0.0, 0.0, 10.0, 10.0]
    store = CalibrationStore(tmp_path / "regional-calibrations.json")
    valid = KalibrasyonReferansi((1, 1), (4, 1), 3, "cm", "inside")
    outside = KalibrasyonReferansi((11, 1), (14, 1), 3, "cm", "outside")
    store.save(source, digest, "cm", [valid], region=region)

    with pytest.raises(ValueError, match="endpoints must lie inside"):
        store.save(source, digest, "cm", [outside], region=region)

    saved = store.matching(source, digest, region=region)
    assert saved is not None
    assert [item["source"] for item in saved["references"]] == ["inside"]


def test_current_calibration_suppresses_stale_warning_and_preserves_typed_evidence(tmp_path):
    source = tmp_path / "revisioned.dxf"
    source.write_bytes(b"source")
    store = CalibrationStore(tmp_path / "records.json")
    digest = source_sha256(source)
    references = [KalibrasyonReferansi(
        (0, 0), (10, 0), 5, "cm", "external plan measurement", None, "ref-A",
        "BAGIMSIZ_FIZIKSEL", True,
    )]
    store.save(source, digest, "cm", references)
    store.save(source, "b" * 64, "cm", references)

    current = store.matching(source, digest)
    assert current["references"][0]["source_type"] == "BAGIMSIZ_FIZIKSEL"
    assert current["references"][0]["physical_verification_attested"] is True
    assert store.has_stale_record(source, digest) is False
    assert store.has_stale_record(source, "c" * 64) is True


def test_malformed_calibration_record_fails_visibly_without_partial_matching(tmp_path):
    path = tmp_path / "broken.json"
    path.write_text(
        '{"version":1,"records":[{"source_path":"/drawing.dxf","sha256":"' + "a" * 64
        + '","unit":"cm","references":[]},null]}', encoding="utf-8"
    )
    store = CalibrationStore(path)
    with pytest.raises(ValueError, match="non-object record"):
        store.matching("/drawing.dxf", "a" * 64)


def test_rotated_linear_dimension_uses_projected_span_for_calibration(qapp):
    doc = ezdxf.new("R2018")
    style = doc.dimstyles.new("ROTATED", dxfattribs={"dimlfac": 2500})
    dim = doc.modelspace().add_linear_dim(
        base=(0, 5), p1=(0, 0), p2=(10, 10), angle=0, dimstyle=style.dxf.name,
    ).render().dimension
    suggestion = next(item for item in dimension_suggestions(doc) if item.handle == dim.dxf.handle)

    # Measurement is the X projection (10), while source endpoints are 14.14 apart.
    assert suggestion.dimtype == 0
    assert suggestion.raw_distance == pytest.approx(10)
    assert suggestion.measured_distance == pytest.approx(10)
    assert suggestion.geometry_matches_measurement is True
    assert math.dist(suggestion.point_a, suggestion.point_b) == pytest.approx(math.sqrt(200))
    assert math.dist(suggestion.calibration_point_a, suggestion.calibration_point_b) == pytest.approx(10)
    assert suggestion.candidate_scale == pytest.approx(1 / 2500)
    assert suggestion.source_point_a == pytest.approx((0, 0, 0))
    assert suggestion.source_point_b == pytest.approx((10, 10, 0))


@pytest.mark.parametrize(
    "p1,p2,angle",
    [((0, 0), (0, 10), 90), ((10, 20), (0, 0), 30), ((-5, -8), (7, 4), 45)],
)
def test_linear_dimension_projection_handles_vertical_oblique_reversed_and_negative_points(qapp, p1, p2, angle):
    doc = ezdxf.new("R2018")
    style = doc.dimstyles.new(f"S{int(angle)}", dxfattribs={"dimlfac": 3})
    dim = doc.modelspace().add_linear_dim(
        base=(0, 50), p1=p1, p2=p2, angle=angle, dimstyle=style.dxf.name,
    ).render().dimension
    suggestion = next(item for item in dimension_suggestions(doc) if item.handle == dim.dxf.handle)

    assert suggestion.raw_distance == pytest.approx(dim.get_measurement())
    assert math.dist(suggestion.calibration_point_a, suggestion.calibration_point_b) == pytest.approx(
        dim.get_measurement()
    )
    assert suggestion.geometry_matches_measurement is True


def test_linear_dimension_non_world_ocs_projects_wcs_witnesses_without_transforming_twice(qapp):
    doc = ezdxf.new("R2018")
    dim = doc.modelspace().add_linear_dim(
        base=(0, 5), p1=(0, 0), p2=(10, 10), angle=0,
    ).render().dimension
    dim.dxf.extrusion = (0, 1, 0)
    dim.dxf.defpoint2 = (0, 0, 0)
    dim.dxf.defpoint3 = (10, 10, 0)
    suggestion = next(item for item in dimension_suggestions(doc) if item.handle == dim.dxf.handle)

    assert suggestion.source_coordinates == "WCS witness points projected along OCS dimension direction"
    assert suggestion.source_point_a == pytest.approx((0, 0, 0))
    assert suggestion.source_point_b == pytest.approx((10, 10, 0))
    assert suggestion.raw_distance == pytest.approx(dim.get_measurement())
    assert math.dist(suggestion.calibration_point_a, suggestion.calibration_point_b) == pytest.approx(
        dim.get_measurement()
    )


def test_aligned_dimension_uses_euclidean_span_and_object_dimlfac_override(qapp):
    doc = ezdxf.new("R2018")
    style = doc.dimstyles.new("ALIGNED", dxfattribs={"dimlfac": 2})
    dim = doc.modelspace().add_linear_dim(
        base=(0, 2), p1=(0, 0), p2=(3, 4), dimstyle=style.dxf.name,
    ).render().dimension
    dim.dxf.dimtype = 1
    override = dim.override()
    override["dimlfac"] = 5
    override.commit()
    suggestion = next(item for item in dimension_suggestions(doc) if item.handle == dim.dxf.handle)

    assert suggestion.dimtype == 1
    assert suggestion.raw_distance == pytest.approx(5)
    assert suggestion.measured_distance == pytest.approx(5)
    assert suggestion.dimlfac == pytest.approx(5)
    assert suggestion.candidate_distance == pytest.approx(25)
    assert suggestion.candidate_scale == pytest.approx(0.2)


def test_unsupported_dimension_types_are_visible_and_negative_dimlfac_uses_modelspace_rule(qapp):
    doc = ezdxf.new("R2018")
    style = doc.dimstyles.new("TYPE_CHECK", dxfattribs={"dimlfac": 1})
    unsupported = doc.modelspace().add_linear_dim(
        base=(0, 2), p1=(0, 0), p2=(10, 0), dimstyle=style.dxf.name,
    ).render().dimension
    unsupported.dxf.dimtype = 2
    negative = doc.modelspace().add_linear_dim(
        base=(0, 12), p1=(0, 10), p2=(10, 10), dimstyle=style.dxf.name,
    ).render().dimension
    override = negative.override()
    override["dimlfac"] = -2
    override.commit()
    by_handle = {item.handle: item for item in dimension_suggestions(doc)}

    assert by_handle[unsupported.dxf.handle].status == "UNSUPPORTED_DIMENSION_TYPE_2"
    assert by_handle[unsupported.dxf.handle].candidate_scale is None
    assert by_handle[negative.dxf.handle].status == "NEGATIVE_DIMLFAC_MODELSPACE_USES_1"
    assert by_handle[negative.dxf.handle].dimlfac == pytest.approx(-2)
    assert by_handle[negative.dxf.handle].dimlfac_effective == pytest.approx(1)
    assert by_handle[negative.dxf.handle].candidate_distance == pytest.approx(10)

