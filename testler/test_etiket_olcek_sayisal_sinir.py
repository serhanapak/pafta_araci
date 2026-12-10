"""Regression coverage for the 12:1 scale-evidence shape boundary."""
import math

import pytest
import ezdxf

from pafta.etiket_olcek import (
    _en_boy_siniri_asildi, _sekiller, etiket_olcek_onerisi,
    kalibrasyon_referanslari,
)
from tools.mixed_scale_audit import scenario_extended


@pytest.mark.parametrize("seed", [302428, 303391, 308534])
def test_extended_audit_exact_12_to_1_sections_survive_float_rounding(seed):
    doc, *_ = scenario_extended(seed)
    boundary_shapes = [
        shape for shape in _sekiller(doc.modelspace())
        if max(shape[6]) / min(shape[6]) > 12.0
    ]
    assert boundary_shapes, "seed must retain its over-limit floating-point observation"
    assert all(
        not _en_boy_siniri_asildi(shape[6], shape[2:6])
        for shape in boundary_shapes
    )


@pytest.mark.parametrize(
    "seed,expected",
    # 302428: the nonstandard group lies on a layer without any match at the
    # suggested scale and is no longer read as evidence (docs §67); 308534:
    # five positions against forty are reported with the suggestion.
    [(302428, "ONERI"), (303391, "YETERSIZ"), (308534, "ONERI")],
)
def test_product_scale_decision_keeps_the_three_boundary_regressions(seed, expected):
    doc, *_ = scenario_extended(seed)
    assert etiket_olcek_onerisi(doc).durum == expected


def test_same_physical_column_in_three_representations_is_one_reference():
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    scale = 5000.0
    for i in range(6):
        x = i * 1.0
        pts = [(x, 0), (x + 70 / scale, 0),
               (x + 70 / scale, 30 / scale), (x, 30 / scale)]
        msp.add_lwpolyline(pts, close=True, dxfattribs={"layer": "COLUMN"})
        msp.add_hatch(dxfattribs={"layer": "COLUMN"}).paths.add_polyline_path(
            pts, is_closed=True)
        for start, end in zip(pts, pts[1:] + pts[:1]):
            msp.add_line(start, end, dxfattribs={"layer": "COLUMN"})
        cx = sum(x0 for x0, _ in pts) / 4
        cy = sum(y0 for _, y0 in pts) / 4
        msp.add_text(f"S{i + 1} (70/30)", dxfattribs={"insert": (cx, cy)})

    result = etiket_olcek_onerisi(doc)
    assert result.durum == "ONERI"
    assert result.cm_per_birim == scale
    assert result.eslesme_adedi == 6
    assert len(result.eslesmeler) == 6
    assert len(kalibrasyon_referanslari(result)) == 6


@pytest.mark.parametrize(
    "origin,scale,angle",
    [
        ((0.0, 0.0), 1.0, 0.0),
        ((1234.5, -987.25), 2500.0, math.radians(33.0)),
        ((1e6, -1e6), 10000.0, math.radians(71.0)),
    ],
)
def test_12_to_1_boundary_uses_coordinate_precision_bound(
    origin, scale, angle
):
    short = 25.0 / scale
    c, s = math.cos(angle), math.sin(angle)
    def coordinates(ratio):
        pts = []
        for u, v in ((0, 0), (short * ratio, 0), (short * ratio, short), (0, short)):
            pts.append((origin[0] + u * c - v * s, origin[1] + u * s + v * c))
        return pts

    boundary = coordinates(12.0)
    bounds = (min(x for x, _ in boundary), min(y for _, y in boundary),
              max(x for x, _ in boundary), max(y for _, y in boundary))
    coordinate_ulp = max(math.ulp(value) for value in bounds)
    relative_error = 2 * math.sqrt(2) * coordinate_ulp / short + 4 * math.ulp(1.0)
    # The immediately adjacent test cases are placed one error interval on
    # either side. Values farther than that interval must be distinguished.
    ratio_step = 2 * 12.0 * relative_error
    for ratio, expected in ((12.0 - ratio_step, False), (12.0, False),
                            (12.0 + ratio_step, True)):
        pts = coordinates(ratio)
        bounds = (min(x for x, _ in pts), min(y for _, y in pts),
                  max(x for x, _ in pts), max(y for _, y in pts))
        assert _en_boy_siniri_asildi((short, short * ratio), bounds) is expected

