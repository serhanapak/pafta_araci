import ezdxf
import pytest

from pafta.kat import KatPaftasi
from pafta.olcu_ipucu import _axis_label_sequence_context, exploded_dimension_evidence


def _exploded_dimension(text="100 cm", *, scale=1.0, offset=(0.0, 0.0)):
    doc = ezdxf.new()
    msp = doc.modelspace()
    ox, oy = offset
    x0, x1 = ox, ox + 100.0 * scale
    y_base = oy + 10.0 * scale
    y_ext = oy + 20.0 * scale
    msp.add_line((x0, oy), (x0, y_ext), dxfattribs={"layer": "DIM_EXT"})
    msp.add_line((x1, oy), (x1, y_ext), dxfattribs={"layer": "DIM_EXT"})
    # Exploded dimensions commonly leave a gap under their annotation.
    gap0, gap1 = ox + 45.0 * scale, ox + 55.0 * scale
    msp.add_line((x0, y_base), (gap0, y_base), dxfattribs={"layer": "DIM_LINE"})
    msp.add_line((gap1, y_base), (x1, y_base), dxfattribs={"layer": "DIM_LINE"})
    msp.add_text(text, dxfattribs={
        "insert": ((x0 + x1) / 2, y_base), "height": 2.0 * scale,
        "layer": "DIM_TEXT",
    })
    return doc


def test_exploded_dimension_projects_extension_spacing_and_keeps_units_as_hypotheses():
    result = exploded_dimension_evidence(_exploded_dimension())

    assert result["candidate_count"] >= 1
    candidate = next(item for item in result["evidence"] if item["raw_text"] == "100 cm")
    assert candidate["raw_projected_distance"] == pytest.approx(100.0)
    assert candidate["unit_scale_hypotheses_raw_per_cm"]["cm"] == pytest.approx(1.0)
    assert set(candidate["involved_layers"]) == {"DIM_EXT", "DIM_LINE"}
    assert candidate["physical_scale_verified"] is False
    assert result["physical_scale_inferred"] is False
    assert result["unit_selection"] is None


def test_unitless_exploded_dimension_reports_separate_unit_interpretations():
    result = exploded_dimension_evidence(_exploded_dimension("330"))
    candidate = next(item for item in result["evidence"] if item["raw_text"] == "330")

    assert candidate["displayed_unit"] is None
    assert set(candidate["unit_scale_hypotheses_raw_per_cm"]) == {"mm", "cm", "m", "inch"}
    assert candidate["unit_scale_hypotheses_raw_per_cm"]["mm"] == pytest.approx(100 / 33)
    assert candidate["unit_scale_hypotheses_raw_per_cm"]["cm"] == pytest.approx(100 / 330)


@pytest.mark.parametrize(
    ("raw_per_cm", "expected_status"),
    [
        (1.0 / 2.54, "CANDIDATE_COMPATIBLE_WITH_HEADER"),
        (1.0, "CANDIDATE_CONFLICTS_WITH_HEADER"),
    ],
)
def test_insunits_inch_is_compared_to_local_geometry_without_being_accepted(
    raw_per_cm, expected_status
):
    doc = _exploded_dimension("100 cm", scale=raw_per_cm)
    doc.header["$INSUNITS"] = 1

    result = exploded_dimension_evidence(doc)

    candidate = next(item for item in result["evidence"] if item["raw_text"] == "100 cm")
    comparison = next(
        item for item in result["insunits_interpretation"]["candidate_comparisons"]
        if item["text_handle"] == candidate["text_handle"]
        and item["assumed_annotation_unit"] == "cm"
    )
    assert comparison["status"] == expected_status
    assert result["insunits_interpretation"]["physical_scale_inferred"] is False
    assert result["physical_scale_inferred"] is False


def test_separate_graphic_regions_keep_independent_hypotheses_without_averaging():
    doc = _exploded_dimension("100 cm")
    other = _exploded_dimension("100 cm", scale=2.0, offset=(1000, 0))
    for entity in other.modelspace():
        doc.modelspace().add_foreign_entity(entity.copy(), copy=False)

    all_result = exploded_dimension_evidence(doc)
    left_result = exploded_dimension_evidence(doc, (0, -5, 110, 30))
    right_result = exploded_dimension_evidence(doc, (990, -5, 1220, 50))

    left = [e for e in all_result["evidence"] if e["text_wcs"][0] < 500]
    right = [e for e in all_result["evidence"] if e["text_wcs"][0] > 500]
    assert left and right
    assert {e["unit_scale_hypotheses_raw_per_cm"]["cm"] for e in left} == {1.0}
    assert {e["unit_scale_hypotheses_raw_per_cm"]["cm"] for e in right} == {2.0}
    assert left_result["candidate_count"] >= 1
    assert right_result["candidate_count"] >= 1
    assert all_result["physical_scale_inferred"] is False


def test_nearby_text_without_extension_and_baseline_pattern_is_not_scale_evidence():
    doc = ezdxf.new()
    msp = doc.modelspace()
    msp.add_line((0, 0), (100, 0), dxfattribs={"layer": "BEAM"})
    msp.add_line((0, 10), (100, 10), dxfattribs={"layer": "BEAM"})
    msp.add_text("100", dxfattribs={"insert": (50, 5), "height": 2})

    result = exploded_dimension_evidence(doc)

    assert result["candidate_count"] == 0
    assert result["physical_scale_verified"] is False


def test_repeated_text_on_same_source_geometry_is_not_independent_scale_support():
    doc = _exploded_dimension("100 cm")
    doc.modelspace().add_text("100 cm", dxfattribs={
        "insert": (50, 10), "height": 2.0, "layer": "DIM_TEXT",
    })

    result = exploded_dimension_evidence(doc)

    assert result["candidate_count"] == 2
    assert all(item["review_classification"] == "AMBIGUOUS_SHARED_SOURCE_GEOMETRY"
               for item in result["evidence"])
    cm_groups = [group for group in result["scale_hypothesis_groups"]
                 if group["unit_assumption"] == "cm"]
    assert len(cm_groups) == 1
    assert cm_groups[0]["candidate_count"] == 2
    assert cm_groups[0]["independent_source_geometry_count"] == 1
    assert result["physical_scale_verified"] is False


def test_competing_source_geometry_is_retained_for_manual_review():
    doc = _exploded_dimension("100 cm")
    # Coincident graphics with different handles create a genuine competing
    # source explanation; the report must expose those alternatives.
    source = list(doc.modelspace())
    for entity in source:
        doc.modelspace().add_entity(entity.copy())

    result = exploded_dimension_evidence(doc)
    candidate = result["evidence"][0]

    assert candidate["alternative_match_count"] > 0
    assert candidate["alternative_matches"]
    assert candidate["alternative_matches"][0]["witness_segments_wcs"]
    assert candidate["alternative_matches"][0]["baseline_segments_wcs"]


def test_axis_sequence_is_flagged_without_auto_rejecting_the_numeric_candidate():
    doc = ezdxf.new()
    items = []
    for label, x in (("3", 0.0), ("4", 10.0), ("4'", 20.0), ("5", 30.0)):
        entity = doc.modelspace().add_text(label, dxfattribs={
            "insert": (x, 5), "height": 1.0, "layer": "AXIS_TEXT",
        })
        items.append((entity, label, float(label[0]), None, (x, 5.0), 1.0, 1.0,
                      (x, 5.0, 0.0), (x, 5.0, x + 1.0, 6.0)))

    context = _axis_label_sequence_context(items[1], items)

    assert {entity.dxf.handle for entity in doc.modelspace() if entity.dxf.handle in context} == set(context)
    assert len(context) == 4


def test_region_analysis_reports_exploded_scale_hypotheses_without_opening_gate(tmp_path):
    source = tmp_path / "exploded.dxf"
    doc = _exploded_dimension("100 cm")
    doc.header["$INSUNITS"] = 1
    doc.saveas(source)

    report = KatPaftasi(
        source, birim_zorla="cm", analiz_bolgesi=(-5, -5, 110, 30),
    ).temizle(tmp_path / "result.dxf")

    assert report.patlatilmis_olcu_kanitlari["candidate_count"] >= 1
    assert report.fiziksel_on_kontrol_durumu == "DEGERLENDIRILEMEDI"
    assert report.fiziksel_olcu_guveni == "DEGERLENDIRILEMEDI"
    assert report.to_dict()["patlatilmis_olcu_kanitlari"]["physical_scale_inferred"] is False
