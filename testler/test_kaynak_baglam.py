import math

import ezdxf
import pytest

from pafta.aks import kaynak_akslari_oku
from pafta.baglam import (
    dimension_scale_contexts, rebar_circle_detail_evidence,
    section_direction_marker_evidence, source_text_context,
)
from pafta.birim import Ayar
from pafta.kat import (
    _aks_baglam_bolgesi, _dikey_siniflandir, _geometrik_perde_semantik_bagla,
    _perde_semantigini_dikeylere_aktar,
)
from pafta.kolon import KolonBilgi, KolonOlcuDurumu, kolonlari_isle
from pafta.perde import perdeleri_isle
from pafta.profil import (
    _entity_layer_name, build_region_profile, link_hatch_and_carrier_evidence,
)
from pafta.rapor import AnalizRaporu


def _detail_doc(with_heading=True):
    doc = ezdxf.new()
    doc.layers.add("COLUMN")
    doc.layers.add("DETAIL")
    msp = doc.modelspace()
    x0, x1, y0, y1 = 2.5, 21.5, 2.5, 15.5
    for a, b in (
        ((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)),
        ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0)),
    ):
        msp.add_line(a, b, dxfattribs={"layer": "COLUMN"})
    circles = []
    for x in (3.0, 9.0, 15.0, 21.0):
        for y in (3.0, 9.0, 15.0):
            circles.append(msp.add_circle((x, y), 0.5, dxfattribs={"layer": "COLUMN"}))
    heading = None
    if with_heading:
        heading = msp.add_text(
            "SPECIAL REINFORCEMENT STIRRUP DETAIL",
            dxfattribs={"layer": "DETAIL", "height": 1.0},
        )
        heading.dxf.insert = (0.0, 22.0)
    return doc, circles, heading


def test_rebar_grid_requires_enclosure_and_explicit_detail_context():
    doc, circles, heading = _detail_doc()
    evidence = rebar_circle_detail_evidence(
        doc, circles[0].dxf.center, circles[0].dxf.radius, "COLUMN"
    )
    assert evidence is not None
    assert evidence["durum"] == "DONATI_DETAYI_GEOMETRI_ADAYI"
    assert len(evidence["circle_handles"]) == 12
    assert len(evidence["outline_line_handles"]) == 4
    assert evidence["detail_heading_evidence"][0]["handle"] == heading.dxf.handle


def test_regular_circle_grid_alone_does_not_remove_possible_column():
    doc, circles, _ = _detail_doc(with_heading=False)
    assert rebar_circle_detail_evidence(
        doc, circles[0].dxf.center, circles[0].dxf.radius, "COLUMN"
    ) is None


def test_context_parser_separates_rebar_stair_and_section_annotations():
    assert source_text_context("ÖZEL DEPREM ETRİYELERİ VE ÇİROZLARI") == "DONATI_DETAYI"
    assert source_text_context("BAK. MERDİVEN DETAYI 1") == "MERDIVEN"
    assert source_text_context("A-A KESİTİ") == "KESIT_VEYA_DETAY"
    assert source_text_context("KALIP PLANI") == "KAT_PLANI_NOTU"


def test_section_direction_marker_uses_letter_arrow_and_direction_line_not_hexagon():
    doc = ezdxf.new()
    doc.layers.add("STRUCTURAL")
    msp = doc.modelspace()
    first = msp.add_line((0.0, 0.0), (0.30, 0.30), dxfattribs={"layer": "STRUCTURAL"})
    second = msp.add_line((0.0, 0.0), (-0.30, 0.30), dxfattribs={"layer": "STRUCTURAL"})
    shaft = msp.add_line((-0.305, 0.305), (-1.8, 0.305), dxfattribs={"layer": "STRUCTURAL"})
    label = msp.add_text(
        "A", dxfattribs={"layer": "STRUCTURAL", "height": 0.05}
    )
    label.dxf.insert = (0.0, 0.18)

    candidates = section_direction_marker_evidence(
        doc, (-2.0, -1.0, 1.0, 1.0), ["STRUCTURAL"]
    )

    assert len(candidates) == 1
    item = candidates[0]
    assert item["status"] == "SECTION_DIRECTION_MARKER_CANDIDATE"
    assert item["label_handle"] == label.dxf.handle
    assert set(item["arrowhead_handles"]) == {first.dxf.handle, second.dxf.handle}
    assert shaft.dxf.handle in item["direction_line_handles"]
    assert item["hexagonal_bubble_required"] is False
    assert item["source_axis"] is False
    assert item["source_geometry_removed"] is False


def test_section_direction_marker_on_selected_axis_layer_is_review_candidate_not_source_axis():
    doc = ezdxf.new()
    doc.layers.add("AXIS")
    msp = doc.modelspace()
    first = msp.add_line((0.0, 0.0), (0.30, 0.30), dxfattribs={"layer": "AXIS"})
    second = msp.add_line((0.0, 0.0), (-0.30, 0.30), dxfattribs={"layer": "AXIS"})
    shaft = msp.add_line((-0.305, 0.305), (-1.8, 0.305), dxfattribs={"layer": "AXIS"})
    label = msp.add_text("A", dxfattribs={"layer": "AXIS", "height": 0.05})
    label.dxf.insert = (0.0, 0.18)

    result = kaynak_akslari_oku(
        doc, msp, ["AXIS"], Ayar.olustur("mm"), bolge=(-2.0, -1.0, 1.0, 1.0)
    )

    assert result is not None
    assert result.kaynak_akslar == []
    marker_records = [
        item for item in result.kaynak_aks_adaylari
        if item["durum"] == "KESIT_YONU_SEMBOLU_ADAYI"
    ]
    assert {item["kaynak_handle"] for item in marker_records} == {
        first.dxf.handle, second.dxf.handle, shaft.dxf.handle, label.dxf.handle
    }
    assert all(item["kaynak_aksi_degil"] for item in marker_records)
    assert all(item["geometri_kaynakta_korundu"] for item in marker_records)


def test_enclosed_rebar_circle_group_is_reported_as_context_not_columns():
    doc, circles, heading = _detail_doc()
    result = kolonlari_isle(doc, doc.modelspace(), ["COLUMN"], Ayar.olustur("cm"), duzelt=False)
    assert not result.kolonlar
    finding = next(item for item in result.bulgular if item.kod == "KOLON_DONATI_DETAYI_BELIRSIZ")
    assert heading.dxf.handle == finding.detay["detail_heading_evidence"][0]["handle"]
    assert set(circle.dxf.handle for circle in circles).issubset(finding.detay["circle_handles"])


def test_single_small_circle_without_detail_topology_remains_a_column_candidate():
    doc = ezdxf.new()
    doc.layers.add("COLUMN")
    circle = doc.modelspace().add_circle((0, 0), 0.5, dxfattribs={"layer": "COLUMN"})
    result = kolonlari_isle(doc, doc.modelspace(), ["COLUMN"], Ayar.olustur("cm"), duzelt=False)
    assert len(result.kolonlar) == 1
    assert result.kolonlar[0].handle == circle.dxf.handle


def test_hatch_contour_label_and_beam_topology_raise_carrier_confidence_without_physical_class():
    doc = ezdxf.new()
    doc.layers.add("COLUMN")
    points = [(0, 0), (0, 6), (2, 6), (2, 2), (6, 2), (6, 0)]
    outline = doc.modelspace().add_lwpolyline(points, close=True, dxfattribs={"layer": "COLUMN"})
    hatch = doc.modelspace().add_hatch(dxfattribs={"layer": "0"})
    hatch.set_pattern_fill("ANSI33", scale=0.25, angle=0)
    hatch.paths.add_polyline_path(points, is_closed=True)
    item = {
        "handle": outline.dxf.handle, "kaynak_handle": outline.dxf.handle,
        "katman": "COLUMN", "geometrik_sekil": "L", "geometri_noktalari": points,
        "sinif": "BELIRSIZ", "tasiyici_baglanti_kanitlari": [{"handle": "beam-1"}, {"handle": "beam-2"}],
        "kaynak_semantik_kaniti": {"plan_etiketi": {"text": "SZ19"}, "detay_basliklari": [{"text": "WALL DETAIL"}]},
    }
    report = AnalizRaporu(
        katmanlar={"KOLON": ["COLUMN"], "KIRIS": [], "PERDE": [], "AKS": []},
        dikey_elemanlar=[item],
    )
    profile = link_hatch_and_carrier_evidence(
        doc, report.dikey_elemanlar, [], [], {"KOLON": ["COLUMN"]}
    )
    assert item["sinif"] == "BELIRSIZ"
    assert item["hatch_boundary_evidence"][0]["handle"] == hatch.dxf.handle
    assert item["dikey_tasiyici_kaniti"]["guven"] == "YUKSEK_PAFTA_ICI_TASIYICI_KANITI"
    assert item["dikey_tasiyici_kaniti"]["user_verified"] is False
    assert profile["physical_type_inferred_from_hatch_pattern"] is False


def test_region_profile_reports_visible_but_unmatched_selected_layer_geometry():
    doc = ezdxf.new()
    doc.layers.add("COLUMN")
    doc.layers.add("BEAMS")
    doc.layers.add("OTHER")
    poly = doc.modelspace().add_lwpolyline([(0, 0), (2, 0), (2, 4), (0, 4)], close=True,
                                           dxfattribs={"layer": "COLUMN"})
    ellipse = doc.modelspace().add_ellipse((10, 10), major_axis=(2, 0), ratio=0.5,
                                           dxfattribs={"layer": "COLUMN"})
    outside = doc.modelspace().add_line((40, 40), (41, 40), dxfattribs={"layer": "COLUMN"})
    crossing = doc.modelspace().add_line((24, 5), (26, 5), dxfattribs={"layer": "COLUMN"})
    unselected = doc.modelspace().add_line((10, 12), (12, 12), dxfattribs={"layer": "OTHER"})
    beam_hatch = doc.modelspace().add_hatch(dxfattribs={"layer": "BEAMS"})
    beam_hatch.paths.add_polyline_path([(20, 20), (22, 20), (22, 21), (20, 21)], is_closed=True)
    beam_line = doc.modelspace().add_line((3, 3), (8, 3), dxfattribs={"layer": "BEAMS"})
    report = AnalizRaporu(
        katmanlar={"KOLON": ["COLUMN"], "KIRIS": ["BEAMS"], "PERDE": [], "AKS": []},
        dikey_elemanlar=[{"handle": poly.dxf.handle, "kaynak_handle": poly.dxf.handle}],
        kiris_adaylari=[{"kaynak_handle": [beam_line.dxf.handle], "geometri": ((3, 3), (8, 3)), "guven": "GEOMETRIK"}],
    )
    profile = build_region_profile(
        doc, (-1, -1, 25, 25), report, {"KOLON": ["COLUMN"], "KIRIS": ["BEAMS"]}
    )
    queue = profile["unmatched_source_geometry_review_queue"]
    assert any(item["source_handle"] == ellipse.dxf.handle and
               item["stage_hypothesis"] == "SECILI_ROLDE_DESTEKLENMEYEN_ENTITY_TURU" for item in queue)
    assert any(item["source_handle"] == beam_hatch.dxf.handle and
               item["analysis_scope"] == "YALNIZ_INCELEME" for item in queue)
    assert any(item["source_handle"] == crossing.dxf.handle and
               item["stage_hypothesis"] == "TAM_ICERME_BOLGE_FILTRESI" for item in queue)
    assert all(item["source_handle"] != outside.dxf.handle for item in queue)
    assert profile["out_of_region_role_entity_type_counts"]["KOLON:COLUMN"]["LINE"] == 1
    assert profile["role_coverage"]["KOLON"]["selection_source"] == "KULLANICI_SECIMI"
    assert profile["role_coverage"]["KOLON"]["selection_is_supporting_context_not_physical_truth"] is True
    unselected_profile = profile["in_region_source_not_selected_for_analysis"]
    assert unselected_profile["entity_type_counts_by_layer"]["OTHER"]["LINE"] == 1
    assert any(item["source_handle"] == unselected.dxf.handle and
               item["analysis_stage"] == "ANALIZ_KATMAN_ROLUNE_SECILMEDI"
               for item in unselected_profile["records"])
    role_evidence = report.kiris_adaylari[0]["role_selection_evidence"]
    assert role_evidence["selection_source"] == "KULLANICI_SECIMI"
    assert role_evidence["supports_selected_analysis_role"] is True
    assert role_evidence["selection_is_physical_member_truth"] is False
    assert profile["automatic_predictions_marked_verified"] is False
    review = report.manuel_inceleme_kuyrugu["records"]
    assert report.manuel_inceleme_kuyrugu["human_reference_records"] == 0
    assert all(item["human_verified_member_type"] is None and item["review_status"] == "INCELENMEDI"
               for item in review)


def test_region_profile_links_nearest_plan_or_detail_heading_without_reclassifying():
    doc = ezdxf.new()
    doc.layers.add("COLUMN")
    doc.layers.add("ANNOTATION")
    msp = doc.modelspace()
    section_title = msp.add_text(
        "A-A KESITI", dxfattribs={"layer": "ANNOTATION", "height": 0.2}
    )
    section_title.dxf.insert = (0.0, 1.5)
    plan_title = msp.add_text(
        "STRUCTURAL FLOOR PLAN", dxfattribs={"layer": "ANNOTATION", "height": 0.2}
    )
    plan_title.dxf.insert = (8.0, 8.0)
    circle = msp.add_circle((1, 1), 0.2, dxfattribs={"layer": "COLUMN"})
    item = {
        "handle": circle.dxf.handle, "kaynak_handle": circle.dxf.handle,
        "merkez": [1.0, 1.0], "sinif": "KOLON",
    }
    report = AnalizRaporu(
        katmanlar={"KOLON": ["COLUMN"], "KIRIS": [], "PERDE": [], "AKS": []},
        dikey_elemanlar=[item],
    )

    profile = build_region_profile(
        doc, (-1, -1, 10, 10), report, {"KOLON": ["COLUMN"]}
    )

    observation = item["drawing_context_observation"]
    assert observation["context_hint"] == "KESIT_VEYA_DETAY"
    assert observation["annotation_handle"] == section_title.dxf.handle
    assert observation["drawing_region_membership_verified"] is False
    assert observation["element_decision_changed"] is False
    assert item["sinif"] == "KOLON"
    assert profile["selected_region_contains_plan_and_secondary_context_hints"] is True
    assert profile["automatic_plan_detail_partition_applied"] is False
    warning = next(b for b in report.bulgular if b.kod == "BOLGE_KARISIK_CIZIM_BAGLAMI")
    assert warning.detay["automatic_partition_applied"] is False


def test_region_profile_proposes_spatially_separate_plan_and_section_without_applying_partition():
    doc = ezdxf.new()
    doc.layers.add("STRUCTURAL")
    doc.layers.add("ANNOTATION")
    msp = doc.modelspace()
    for x0 in (0.0, 100.0):
        x1, y0, y1 = x0 + 4.0, 0.0, 4.0
        for start, end in (
            ((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)),
            ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0)),
        ):
            msp.add_line(start, end, dxfattribs={"layer": "STRUCTURAL"})
    # A sheet-spanning annotation/section line is recorded as bridge evidence,
    # but must not fuse the two drawing groups through its midpoint.
    bridge = msp.add_line((4.0, 2.0), (100.0, 2.0), dxfattribs={"layer": "STRUCTURAL"})
    plan = msp.add_text("KALIP PLANI", dxfattribs={"layer": "ANNOTATION", "height": 0.4})
    plan.dxf.insert = (1.0, -2.0)
    for text, point in (("S1", (0.5, 2.0)), ("S2", (3.5, 2.0)),
                        ("K101 (25/60)", (2.0, 3.0)), ("K102 (25/60)", (2.0, 0.5))):
        label = msp.add_text(text, dxfattribs={"layer": "ANNOTATION", "height": 0.3})
        label.dxf.insert = point
    section = msp.add_text("A-A KESITI", dxfattribs={"layer": "ANNOTATION", "height": 0.4})
    section.dxf.insert = (101.0, -2.0)
    plan_column = msp.add_circle((1.0, 1.0), 0.2, dxfattribs={"layer": "STRUCTURAL"})
    section_column = msp.add_circle((101.0, 1.0), 0.2, dxfattribs={"layer": "STRUCTURAL"})
    plan_candidate = {"handle": plan_column.dxf.handle, "merkez": [1.0, 1.0], "sinif": "KOLON"}
    section_candidate = {"handle": section_column.dxf.handle, "merkez": [101.0, 1.0], "sinif": "KOLON"}
    report = AnalizRaporu(
        katmanlar={"KOLON": ["STRUCTURAL"], "KIRIS": [], "PERDE": [], "AKS": []},
        dikey_elemanlar=[plan_candidate, section_candidate],
    )

    profile = build_region_profile(doc, (-5, -5, 10, 10), report, {"KOLON": ["STRUCTURAL"]})
    proposals = profile["automatic_drawing_region_proposals"]

    assert proposals["proposal_count"] == 2
    assert len(proposals["coarse_parent_groups"]) == 2
    assert all(len(item["child_proposal_ids"]) == 1
               for item in proposals["coarse_parent_groups"])
    assert proposals["automatic_partition_applied"] is False
    assert proposals["analysis_membership_changed"] is False
    assert proposals["physical_scale_inferred"] is False
    by_context = {item["suggested_context"]: item for item in proposals["proposals"]}
    assert by_context["KAT_PLANI_NOTU"]["region_membership_verified"] is False
    assert by_context["KESIT_VEYA_DETAY"]["region_membership_verified"] is False
    assert by_context["KAT_PLANI_NOTU"]["structural_label_family_counts"] == {
        "BEAM": 2, "VERTICAL": 2,
    }
    assert by_context["KAT_PLANI_NOTU"]["region_type_hypotheses"]["membership_verified"] is False
    assert all(item["classification_is_suggestion_only"] for item in proposals["proposals"])
    assert plan_candidate["spatial_region_observation"]["suggested_contexts"] == ["KAT_PLANI_NOTU"]
    assert section_candidate["spatial_region_observation"]["suggested_contexts"] == ["KESIT_VEYA_DETAY"]
    assert all(item["spatial_region_observation"]["element_decision_changed"] is False
               for item in (plan_candidate, section_candidate))
    review = by_context["KAT_PLANI_NOTU"]["manual_review"]
    assert by_context["KAT_PLANI_NOTU"]["source_handles_sample"][0] in review["autocad_select_sample_command"]
    assert "_.ZOOM" in review["autocad_zoom_window_command"]
    assert review["source_drawing_modified"] is False
    assert any(
        bridge.dxf.handle == item["source_handle"]
        and item["shared_by_multiple_components"]
        for proposal in proposals["proposals"]
        for item in proposal["long_geometry_bridge_observations"]
    )


def test_region_observation_uses_source_objects_not_overlapping_envelopes():
    from pafta.profil import _attach_region_proposal_observations

    proposals = {"proposals": [
        {"proposal_id": "a", "wcs_extent_raw": [0, 0, 10, 10],
         "source_handles": ["A"], "suggested_context": "PLAN"},
        {"proposal_id": "b", "wcs_extent_raw": [0, 0, 10, 10],
         "source_handles": ["B"], "suggested_context": "DETAIL"},
    ]}
    records = [{"handle": "A", "merkez": [5, 5]},
               {"handle": "C", "merkez": [5, 5]},
               {"kaynak_handleleri": ["A", "B"], "merkez": [5, 5]}]
    _attach_region_proposal_observations(records, proposals)
    assert records[0]["spatial_region_observation"]["candidate_region_ids"] == ["a"]
    assert records[1]["spatial_region_observation"]["candidate_region_ids"] == []
    assert records[2]["spatial_region_observation"]["candidate_region_ids"] == ["a", "b"]


def test_shared_layer_line_loop_recovers_compound_contour_and_matches_hatch_provenance():
    doc = ezdxf.new()
    doc.layers.add("COLUMN")
    points = [(0, 0), (0, 6), (2, 6), (2, 2), (6, 2), (6, 0)]
    line_handles = []
    for start, end in zip(points, points[1:] + points[:1]):
        line = doc.modelspace().add_line(start, end, dxfattribs={"layer": "COLUMN"})
        line_handles.append(line.dxf.handle)
    # A connected, non-boundary branch at one corner must not destroy the loop.
    branch = doc.modelspace().add_line((0, 0), (-4, 0), dxfattribs={"layer": "COLUMN"})
    hatch = doc.modelspace().add_hatch(dxfattribs={"layer": "0"})
    hatch.set_pattern_fill("ANSI33", scale=0.5, angle=0)
    hatch.paths.add_polyline_path(points, is_closed=True)

    result = perdeleri_isle(
        doc, doc.modelspace(), [], Ayar.olustur("cm"), duzelt=False,
        ortak_katmanlar=["COLUMN"],
    )
    assert len(result.geometrik_adaylar) == 1
    candidate = result.geometrik_adaylar[0]
    assert candidate["geometrik_sinif"] == "L"
    assert set(candidate["kaynak_handleleri"]) == set(line_handles)
    assert branch.dxf.handle not in candidate["kaynak_handleleri"]
    assert any(item["kaynak_handle"] == hatch.dxf.handle
               for item in candidate["kaynak_iliskileri"])
    assert candidate["algorithm_prediction_is_ground_truth"] is False


def test_mixed_layer_line_loop_requires_selected_role_support_and_keeps_all_provenance():
    doc = ezdxf.new()
    doc.layers.add("COLUMN")
    doc.layers.add("OUTLINE")
    points = [(0, 0), (0, 6), (2, 6), (2, 2), (6, 2), (6, 0)]
    line_handles = []
    for index, (start, end) in enumerate(zip(points, points[1:] + points[:1])):
        layer = "COLUMN" if index in {0, 2, 4} else "OUTLINE"
        line = doc.modelspace().add_line(start, end, dxfattribs={"layer": layer})
        line_handles.append(line.dxf.handle)
    hatch = doc.modelspace().add_hatch(dxfattribs={"layer": "OUTLINE"})
    hatch.set_pattern_fill("ANSI33", scale=0.5, angle=0)
    hatch.paths.add_polyline_path(points, is_closed=True)

    result = perdeleri_isle(
        doc, doc.modelspace(), [], Ayar.olustur("cm"), duzelt=False,
        ortak_katmanlar=["COLUMN"],
    )

    assert len(result.geometrik_adaylar) == 1
    candidate = result.geometrik_adaylar[0]
    assert candidate["geometrik_sinif"] == "L"
    assert candidate["selected_role_edge_count"] == 3
    assert candidate["source_edge_count"] == 6
    assert candidate["selected_role_edge_ratio"] == pytest.approx(0.5)
    assert set(candidate["kaynak_handleleri"]) == set(line_handles)
    assert {item["katman"] for item in candidate["kaynak_iliskileri"]} >= {"COLUMN", "OUTLINE"}
    assert any(item["kaynak_handle"] == hatch.dxf.handle
               for item in candidate["kaynak_iliskileri"])


def test_role_evidence_tolerates_non_graphical_and_layerless_entitydb_records():
    class LayerlessGeometry:
        pass

    class InvalidLayerNamespace:
        def get(self, _key, _default=None):
            raise ValueError("entity has no layer attribute")

    class NonGraphicalRecord:
        dxf = InvalidLayerNamespace()

    assert _entity_layer_name(LayerlessGeometry()) is None
    assert _entity_layer_name(NonGraphicalRecord()) is None


def test_long_rectangular_column_uses_unique_plan_tag_plus_beam_connection():
    doc = ezdxf.new()
    doc.layers.add("COLUMN")
    doc.layers.add("ANNOTATION")
    contour = doc.modelspace().add_lwpolyline(
        [(0, 0), (25, 0), (25, 120), (0, 120)], close=True,
        dxfattribs={"layer": "COLUMN"},
    )
    label = doc.modelspace().add_text("S9", dxfattribs={"layer": "ANNOTATION", "height": 2})
    label.dxf.insert = (-2, 60)
    plan_note = doc.modelspace().add_text(
        "STRUCTURAL FLOOR PLAN", dxfattribs={"layer": "ANNOTATION", "height": 1}
    )
    plan_note.dxf.insert = (0, 125)
    column = KolonBilgi(
        merkez=(12.5, 60), alan=3000, kutu=(0, 0, 25, 120),
        tur="POLYLINE", entity=contour, handle=contour.dxf.handle,
        katman="COLUMN", kose_sayisi=4, kisa_kenar=25, uzun_kenar=120,
        olcu_durumu=KolonOlcuDurumu.KESIN,
        geometri_noktalari=((0, 0), (25, 0), (25, 120), (0, 120)),
    )
    beam = {"geometri": ((-10, 60), (35, 60)), "kaynak_handle": ["B1", "B2"],
            "kanitlar": {"geometri": {"durum": "GEOMETRIK_CIFT"}}}
    result = _dikey_siniflandir(
        doc, [column], [], "cm", True, ["COLUMN"],
        source_doc=doc, analiz_bolgesi=(-10, -10, 140, 140),
        kiris_adaylari=[beam],
    )[0]
    assert result["sinif"] == "KOLON"
    assert result["sinif_guveni"] == "KAYNAK_BAGLAMI_ADAYI"
    assert result["olcu_guveni"] == "KESIN"
    assert result["yonetmelik_uygunlugu"] == "DEGERLENDIRILMEDI"
    assert result["kaynak_semantik_kaniti"]["etiket_handle"] == label.dxf.handle
    assert result["tasiyici_baglanti_kanitlari"][0]["kaynak_handleleri"] == ["B1", "B2"]
    assert result["kaynak_baglam_kanitlari"][0]["handle"] == plan_note.dxf.handle
    assert result["kaynak_baglam_kanitlari"][0]["context"] == "KAT_PLANI_NOTU"


def test_long_rectangle_without_unique_tag_or_beam_connection_stays_uncertain():
    doc = ezdxf.new()
    doc.layers.add("COLUMN")
    contour = doc.modelspace().add_lwpolyline(
        [(0, 0), (25, 0), (25, 120), (0, 120)], close=True,
        dxfattribs={"layer": "COLUMN"},
    )
    column = KolonBilgi(
        merkez=(12.5, 60), alan=3000, kutu=(0, 0, 25, 120),
        tur="POLYLINE", entity=contour, handle=contour.dxf.handle,
        katman="COLUMN", kose_sayisi=4, kisa_kenar=25, uzun_kenar=120,
        olcu_durumu=KolonOlcuDurumu.KESIN,
        geometri_noktalari=((0, 0), (25, 0), (25, 120), (0, 120)),
    )
    result = _dikey_siniflandir(
        doc, [column], [], "cm", True, ["COLUMN"], source_doc=doc,
        analiz_bolgesi=(-10, -10, 140, 140), kiris_adaylari=[],
    )[0]
    assert result["sinif"] == "BELIRSIZ"


def test_eccentric_beam_section_envelope_links_to_true_outline_without_claiming_support():
    from pafta.kat import _dikey_kiris_baglantilari

    outline = ((0.0, 0.0), (0.02, 0.0), (0.02, 0.10), (0.0, 0.10))
    column = KolonBilgi(
        merkez=(0.01, 0.05), alan=0.002, kutu=(0.0, 0.0, 0.02, 0.10),
        tur="LINE_LOOP", handle="C", katman="COLUMN", kisa_kenar=0.02,
        uzun_kenar=0.10, geometri_noktalari=outline,
    )
    eccentric_beam = {
        "geometri": ((0.021, 0.07), (0.10, 0.07)),
        "kaynak_handle": ["B1", "B2"],
        "kanitlar": {
            "geometri": {"durum": "GEOMETRIK_CIFT"},
            "kesit_notu": {"geometrik_genislik_ham": 0.004},
        },
    }
    too_far = {
        **eccentric_beam,
        "geometri": ((0.0241, 0.03), (0.10, 0.03)),
        "kaynak_handle": ["F1", "F2"],
    }

    links = _dikey_kiris_baglantilari(column, [eccentric_beam, too_far])

    assert [item["kaynak_handleleri"] for item in links] == [["B1", "B2"]]
    assert links[0]["relation"] == "MEASURED_WIDTH_ENVELOPE_NEAR_SOURCE_OUTLINE"
    assert math.isclose(links[0]["outline_gap_raw"], 0.001)
    assert links[0]["physical_support_verified"] is False


def test_axis_context_halo_is_derived_from_measured_section_and_bounded():
    column = KolonBilgi(
        merkez=(0.5, 0.5), alan=0.01, kutu=(0.45, 0.45, 0.55, 0.55),
        tur="POLYLINE", entity=None, handle="C1", katman="COLUMN",
        kose_sayisi=4, kisa_kenar=0.1, uzun_kenar=0.1,
        olcu_durumu=KolonOlcuDurumu.KESIN,
    )
    region = (0.0, 0.0, 1.0, 1.0)
    assert _aks_baglam_bolgesi(region, [column]) == (-0.1, -0.1, 1.1, 1.1)
    assert _aks_baglam_bolgesi(region, []) is None


def test_dimension_context_keeps_style_and_entity_dimlfac_separate_and_non_authoritative():
    doc = ezdxf.new()
    doc.dimstyles.new("STA", dxfattribs={"dimlfac": 5000})
    msp = doc.modelspace()
    style_dim = msp.add_linear_dim(
        base=(0, 2), p1=(0, 0), p2=(20, 0), dimstyle="STA"
    )
    style_dim.render()
    override_dim = msp.add_linear_dim(
        base=(0, 6), p1=(0, 4), p2=(108, 4), dimstyle="STA",
        override={"dimlfac": 2000},
    )
    override_dim.render()
    plan_title = msp.add_text("GOGEBAKAN KALIP PLANI O:1/50", dxfattribs={"height": 1})
    plan_title.dxf.insert = (1, 2)
    detail_title = msp.add_text("MERDIVEN DETAYI O:1/20", dxfattribs={"height": 1})
    detail_title.dxf.insert = (108, 8)

    contexts = dimension_scale_contexts(doc, (-1, -1, 120, 10))

    assert {(item["effective_dimlfac"], item["dimension_count"], item["override_count"])
            for item in contexts} == {(5000.0, 1, 0), (2000.0, 1, 1)}
    assert all(item["physical_scale_inferred"] is False for item in contexts)
    assert all(item["status"] == "BOLGEDE_FARKLI_DIMLFAC_BAGLAMLARI" for item in contexts)
    assert {record["handle"] for item in contexts for record in item["dimensions"]} == {
        style_dim.dimension.dxf.handle, override_dim.dimension.dxf.handle,
    }
    contexts_by_factor = {item["effective_dimlfac"]: item for item in contexts}
    assert any(item["handle"] == plan_title.dxf.handle
               for item in contexts_by_factor[5000.0]["drawing_context_annotations"])
    assert any(item["handle"] == detail_title.dxf.handle
               for item in contexts_by_factor[2000.0]["drawing_context_annotations"])
    from pafta.profil import _drawing_region_proposals
    for x in range(0, 120, 4):
        msp.add_line((x, -1), (x + 4, -1), dxfattribs={"layer": "STRUCTURAL"})
        msp.add_line((x, 9), (x + 4, 9), dxfattribs={"layer": "STRUCTURAL"})
    for y in range(-1, 9, 2):
        msp.add_line((0, y), (0, y + 2), dxfattribs={"layer": "STRUCTURAL"})
        msp.add_line((120, y), (120, y + 2), dxfattribs={"layer": "STRUCTURAL"})
    proposals = _drawing_region_proposals(doc)["proposals"]
    assert len(proposals) == 1
    assert proposals[0]["local_dimension_scale_conflict"] is True
    assert proposals[0]["regional_calibration_status"] == (
        "CONFLICTING_LOCAL_DIMLFAC_REQUIRES_SUBREGION_OR_USER_SELECTION"
    )
    assert all(item["physical_scale_inferred"] is False
               for item in proposals[0]["local_dimension_scale_hypotheses"])


def test_dimension_scale_hints_keep_same_factor_layers_as_review_contexts():
    doc = ezdxf.new()
    doc.layers.add("PLAN_DIMS")
    doc.layers.add("DETAIL_DIMS")
    doc.dimstyles.new("STA", dxfattribs={"dimlfac": 2500})
    plan_dim = doc.modelspace().add_linear_dim(
        base=(0, 2), p1=(0, 0), p2=(20, 0), dimstyle="STA",
        dxfattribs={"layer": "PLAN_DIMS"},
    )
    plan_dim.render()
    detail_dim = doc.modelspace().add_linear_dim(
        base=(100, 4), p1=(100, 0), p2=(104, 0), dimstyle="STA",
        dxfattribs={"layer": "DETAIL_DIMS"},
    )
    detail_dim.render()

    contexts = dimension_scale_contexts(doc, (-10, -10, 120, 20))

    assert {(item["layer"], item["effective_dimlfac"], item["dimension_count"])
            for item in contexts} == {
                ("PLAN_DIMS", 2500.0, 1), ("DETAIL_DIMS", 2500.0, 1),
            }
    assert all(item["physical_scale_inferred"] is False for item in contexts)
    assert all(len(item["spatial_dimension_clusters"]) == 1 for item in contexts)
    cluster_handles = {
        handle for item in contexts for cluster in item["spatial_dimension_clusters"]
        for handle in cluster["source_dimension_handles"]
    }
    assert cluster_handles == {plan_dim.dimension.dxf.handle, detail_dim.dimension.dxf.handle}
    assert all(not cluster["membership_verified"]
               for item in contexts for cluster in item["spatial_dimension_clusters"])


def test_dimension_clusters_split_separated_local_annotations_without_losing_sources():
    doc = ezdxf.new("R2018")
    doc.layers.add("PLAN_DIMS")
    doc.dimstyles.new("STA", dxfattribs={"dimlfac": 2500})
    dimensions = []
    for x in (0, 20, 360, 380):
        dim = doc.modelspace().add_linear_dim(
            base=(x, 2), p1=(x, 0), p2=(x + 10, 0), dimstyle="STA",
            dxfattribs={"layer": "PLAN_DIMS"},
        )
        dim.render()
        dimensions.append(dim.dimension)

    contexts = dimension_scale_contexts(doc, (-10, -10, 400, 20))
    assert len(contexts) == 1
    clusters = contexts[0]["spatial_dimension_clusters"]
    assert sorted(item["dimension_count"] for item in clusters) == [2, 2]
    assert {handle for cluster in clusters for handle in cluster["source_dimension_handles"]} == {
        item.dxf.handle for item in dimensions
    }
    assert all(cluster["membership_verified"] is False for cluster in clusters)
    assert all(cluster["physical_scale_inferred"] is False for cluster in clusters)


def test_dimension_context_uses_rendered_wcs_extent_when_witness_points_span_region():
    doc = ezdxf.new()
    dim = doc.modelspace().add_linear_dim(
        base=(50, 2), p1=(0, 0), p2=(100, 0),
    )
    dim.render()

    contexts = dimension_scale_contexts(doc, (45, -1, 55, 4))

    assert len(contexts) == 1
    item = contexts[0]["dimensions"][0]
    assert item["handle"] == dim.dimension.dxf.handle
    assert item["wcs_extent_raw"][0] <= 45
    assert item["wcs_extent_raw"][2] >= 55
    assert contexts[0]["physical_scale_inferred"] is False


def test_dimension_definition_points_are_kept_in_wcs_without_second_ocs_transform():
    doc = ezdxf.new()
    dim = doc.modelspace().add_linear_dim(base=(0, 4), p1=(0, 0), p2=(20, 0))
    dim.render()
    dim.dimension.dxf.extrusion = (0, 1, 0)
    source = [dim.dimension.dxf.get(name) for name in ("defpoint", "defpoint2", "defpoint3")]
    expected = [
        [float(point.x), float(point.y)]
        for point in source if point is not None
    ]

    contexts = dimension_scale_contexts(doc, None)
    actual = contexts[0]["dimensions"][0]["definition_points_wcs_raw"]

    assert len(actual) == len(expected)
    assert all(point == pytest.approx(target) for point, target in zip(actual, expected))
    assert contexts[0]["dimensions"][0]["definition_points_raw"] == [
        [float(point.x), float(point.y)] for point in source if point is not None
    ]
    assert contexts[0]["physical_scale_inferred"] is False


def test_dimension_scale_context_reports_display_override_conflict_without_promoting_scale():
    doc = ezdxf.new()
    doc.dimstyles.new("STA", dxfattribs={"dimlfac": 2500, "dimdec": 0})
    dim = doc.modelspace().add_linear_dim(
        base=(0, 2), p1=(0, 0), p2=(20, 0), dimstyle="STA", text="25"
    )
    dim.render()

    contexts = dimension_scale_contexts(doc, None)

    item = contexts[0]["dimensions"][0]
    assert item["displayed_text"] == "25"
    assert item["displayed_numeric_value"] == 25
    assert item["display_value_from_dimlfac"] == 50000
    assert item["display_consistency_status"] == "GEOMETRI_DIMLFAC_GORUNEN_OLCU_CELISKILI"
    assert contexts[0]["display_conflict_count"] == 1
    assert contexts[0]["physical_scale_inferred"] is False


def test_invalid_dimlfac_is_retained_as_unusable_dimension_evidence():
    doc = ezdxf.new()
    dim = doc.modelspace().add_linear_dim(
        base=(0, 2), p1=(0, 0), p2=(20, 0), override={"dimlfac": 0}
    )
    dim.render()

    contexts = dimension_scale_contexts(doc, None)

    assert len(contexts) == 1
    item = contexts[0]["dimensions"][0]
    assert item["effective_dimlfac"] is None
    assert item["dimlfac_source"] == "GECERSIZ_DIMLFAC"
    assert item["display_value_from_dimlfac"] is None
    assert contexts[0]["physical_scale_inferred"] is False


def test_plan_region_membership_is_separate_from_dimension_scale_conflict():
    from pafta.profil import _drawing_region_proposals

    doc = ezdxf.new()
    doc.layers.add("STRUCTURAL")
    doc.layers.add("ANNOTATION")
    msp = doc.modelspace()
    for ix in range(10):
        for iy in range(10):
            x, y = ix * 0.15, iy * 0.15
            msp.add_line((x, y), (x + 0.1, y), dxfattribs={"layer": "STRUCTURAL"})
            msp.add_line((x + 0.1, y), (x + 0.1, y + 0.1), dxfattribs={"layer": "STRUCTURAL"})
            msp.add_line((x + 0.1, y + 0.1), (x, y + 0.1), dxfattribs={"layer": "STRUCTURAL"})
            msp.add_line((x, y + 0.1), (x, y), dxfattribs={"layer": "STRUCTURAL"})
    for text, point in (
        ("KALIP PLANI", (0.4, 1.6)), ("K101 (25/60)", (0.1, 0.9)),
        ("K102 (25/60)", (1.2, 0.9)), ("S1", (0.3, 0.3)), ("S2", (1.2, 1.2)),
    ):
        label = msp.add_text(text, dxfattribs={"layer": "ANNOTATION", "height": 0.2})
        label.dxf.insert = point
    for index, x in enumerate((0.2, 0.8)):
        dim = msp.add_linear_dim(
            base=(x, 0.5), p1=(x, 0.25), p2=(x + 0.5, 0.25),
            dxfattribs={"layer": "ANNOTATION"},
        )
        if index == 0:
            dim.dimension.dxf.text = "999"
        dim.render()

    proposals = _drawing_region_proposals(doc)
    eligible = [item for item in proposals["proposals"]
                if item["algorithmic_membership"]["status"] == "ALGORITHMIC_MAIN_PLAN_MEMBERSHIP_ASSIGNED"]
    assert len(eligible) == 1
    membership = eligible[0]["algorithmic_membership"]
    assert membership["status"] == "ALGORITHMIC_MAIN_PLAN_MEMBERSHIP_ASSIGNED"
    assert membership["region_type"] == "MAIN_PLAN"
    assert membership["is_human_verified"] is False
    assert membership["changes_analysis_membership"] is False
    assert len(membership["source_geometry_handles"]) >= 4
    assert eligible[0]["local_dimension_display_conflict"] is True
    assert eligible[0]["regional_calibration_status"] == (
        "CONFLICTING_DIMENSION_GEOMETRY_DIMLFAC_AND_DISPLAY_REQUIRES_REVIEW"
    )


def test_exact_same_type_contours_are_not_deduplicated_as_alternate_representations():
    from pafta.perde import _same_boundary_representation, _sinir_ayni

    rectangle = [(0, 0), (4, 0), (4, 2), (0, 2)]
    split = [(0, 0), (2, 0), (4, 0), (4, 2), (0, 2)]
    assert _sinir_ayni(rectangle, split)
    existing = {
        "geometri": {"koseler": rectangle},
        "kaynak_iliskileri": [{"kaynak_handle": "A", "entity_turu": "LWPOLYLINE"}],
        "record": {"entity_turu": "LWPOLYLINE"},
    }
    assert not _same_boundary_representation(
        existing, {"koseler": split},
        [{"kaynak_handle": "B", "entity_turu": "LWPOLYLINE"}],
    )
    assert _same_boundary_representation(
        existing, {"koseler": split},
        [{"kaynak_handle": "H", "entity_turu": "HATCH"}],
    )


def test_plan_labels_and_section_title_in_one_spatial_cluster_are_reported_as_conflict():
    from pafta.profil import _drawing_region_proposals

    doc = ezdxf.new()
    msp = doc.modelspace()
    for ix in range(30):
        for iy in range(30):
            x, y = ix * 0.005, iy * 0.005
            msp.add_line((x, y), (x + 0.003, y), dxfattribs={"layer": "STRUCTURAL"})
    for text, point in (
        ("K101", (0.01, 0.02)), ("K102", (0.03, 0.02)),
        ("S1", (0.01, 0.04)), ("S2", (0.03, 0.04)),
        ("A-A KESITI", (0.04, 0.10)),
    ):
        entity = msp.add_text(text, dxfattribs={"height": 0.2})
        entity.dxf.insert = point

    proposals = _drawing_region_proposals(doc)["proposals"]

    assert len(proposals) == 1
    proposal = proposals[0]
    assert proposal["suggested_context"] == "KARISIK_VEYA_CELISKILI_BAGLAM"
    assert proposal["region_type_hypotheses"]["classification_status"] == (
        "CONFLICTING_PLAN_AND_DETAIL_EVIDENCE"
    )
    assert proposal["region_membership_verified"] is False
    assert proposal["algorithmic_membership"]["status"] == "CONFLICTING_EVIDENCE_UNASSIGNED"


def test_compound_wall_candidate_links_local_plan_tag_to_matching_detail_title():
    doc = ezdxf.new()
    msp = doc.modelspace()
    label = msp.add_text("SZ19", dxfattribs={"layer": "ANNOTATION", "height": 3})
    label.dxf.insert = (12, 10)
    heading = msp.add_text("SZ19 PERDE DETAYI", dxfattribs={"layer": "DETAIL", "height": 3})
    heading.dxf.insert = (150, 10)
    candidate = {
        "kaynak_handle": "W1", "geometrik_sekil": "L",
        "koseler": [(0, 0), (30, 0), (30, 100), (10, 100), (10, 20), (0, 20)],
        "yerel_boyutlar": [20, 100],
    }

    _geometrik_perde_semantik_bagla(doc, [candidate], (-5, -5, 100, 120))

    evidence = candidate["kaynak_semantik_kaniti"]
    assert evidence["plan_etiketi"]["handle"] == label.dxf.handle
    assert evidence["detay_basliklari"][0]["handle"] == heading.dxf.handle
    assert evidence["kaynak_tur_adayi"] == "PERDE_ADAYI"
    assert evidence["physical_type_verified"] is False


def test_vertical_context_does_not_let_nearby_beam_ids_mask_a_vertical_tag():
    doc = ezdxf.new()
    msp = doc.modelspace()
    for text, point in (
        ("KZ17 (30/60)", (35, 50)),
        ("KZ22 (30/60)", (-5, 50)),
        ("SZ20", (15, 50)),
    ):
        msp.add_text(text, dxfattribs={"layer": "ANNOTATION", "height": 2}).dxf.insert = point
    candidate = {
        "kaynak_handle": "W2", "geometrik_sekil": "DIKDORTGEN",
        "koseler": [(0, 0), (30, 0), (30, 100), (0, 100)],
        "yerel_boyutlar": [30, 100],
    }
    _geometrik_perde_semantik_bagla(doc, [candidate], (-10, -10, 40, 110))
    evidence = candidate["kaynak_semantik_kaniti"]
    assert evidence["durum"] == "YAKIN_PLAN_ETIKETI"
    assert evidence["plan_etiketi"]["code"] == "SZ20"
    assert evidence["physical_type_verified"] is False


def test_hatil_note_has_separate_source_context_class():
    assert source_text_context("HATIL (20/60)") == "HATIL"
    assert source_text_context("K104 (25/60)") is None


def test_wall_source_evidence_is_retained_on_unified_vertical_record():
    evidence = {
        "durum": "PLAN_ETIKETI_VE_DETAY_BAGLAMI",
        "plan_etiketi": {"code": "SZ20", "handle": "T1"},
        "physical_type_verified": False,
    }
    verticals = [{"handle": "W1", "sinif": "PERDE_ADAYI"}]
    candidates = [{"kaynak_handle": "W1", "kaynak_semantik_kaniti": evidence}]

    _perde_semantigini_dikeylere_aktar(verticals, candidates)

    assert verticals[0]["sinif"] == "PERDE_ADAYI"
    assert verticals[0]["kaynak_semantik_kaniti"] is evidence
    assert verticals[0]["kaynak_semantik_kaniti"]["physical_type_verified"] is False


def test_axis_outside_analysis_region_is_context_candidate_not_source_axis():
    doc = ezdxf.new()
    doc.layers.add("AXIS")
    msp = doc.modelspace()
    line = msp.add_line((-0.04, 0.1), (-0.04, 0.9), dxfattribs={"layer": "AXIS"})
    msp.add_text("A", dxfattribs={"layer": "AXIS", "height": 0.02}).dxf.insert = (-0.02, 0.5)
    outside = msp.add_line((-0.25, 0.1), (-0.25, 0.9), dxfattribs={"layer": "AXIS"})
    result = kaynak_akslari_oku(
        doc, msp, ["AXIS"], Ayar.olustur("cm"),
        bolge=(0.0, 0.0, 1.0, 1.0),
        baglamsal_bolge=(-0.1, -0.1, 1.1, 1.1),
    )
    assert result is not None
    assert result.kaynak_akslar == []
    candidate = next(item for item in result.kaynak_aks_adaylari
                     if item["durum"] == "AKS_ANALIZ_BOLGESI_DISI_BAGLAM_ADAYI")
    assert candidate["kaynak_handle"] == line.dxf.handle
    assert candidate["sayim_durumu"] == "KAYNAK_AKS_SAYILMADI"
    assert candidate["etiket_adaylari"][0]["metin"] == "A"
    assert all(item.get("kaynak_handle") != outside.dxf.handle
               for item in result.kaynak_aks_adaylari)


def test_unselected_structural_layer_contributes_only_external_axis_context():
    doc = ezdxf.new()
    doc.layers.add("AXIS")
    doc.layers.add("COLUMN")
    msp = doc.modelspace()
    in_region = msp.add_line((0.2, 0.0), (0.2, 1.0), dxfattribs={"layer": "COLUMN"})
    outside = msp.add_line((-0.05, 0.0), (-0.05, 1.0), dxfattribs={"layer": "COLUMN"})
    result = kaynak_akslari_oku(
        doc, msp, ["AXIS"], Ayar.olustur("cm"),
        bolge=(0.0, 0.0, 1.0, 1.0),
        baglamsal_bolge=(-0.1, -0.1, 1.1, 1.1),
        baglamsal_katmanlar=["COLUMN"],
    )

    assert result is not None
    assert result.kaynak_akslar == []
    assert result.kaynak_aks_adaylari[0]["kaynak_handle"] == outside.dxf.handle
    assert result.kaynak_aks_adaylari[0]["sayim_durumu"] == "KAYNAK_AKS_SAYILMADI"
    assert all(item["kaynak_handle"] != in_region.dxf.handle
               for item in result.kaynak_aks_adaylari)
