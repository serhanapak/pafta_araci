"""Round columns off the column layer, found by the beams that frame into them (2026-12-15).

A Sta4CAD plan drew its round columns as plain circles on another pen layer
than the hatched rectangular columns. Geometry only: no layer name, no label.
"""
import math
from types import SimpleNamespace

import ezdxf
import pytest

from pafta.kolon import kiris_dayanakli_daireler

AYAR = SimpleNamespace(tol_uc=1.0, kiris_en_min=10.0, kiris_en_max=80.0)


def _sahne(r=20.0, kiris_ucu=True, genislik=25.0, tek_cizgi=False, katman="PEN4", aci=0.0):
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    msp.add_circle((0, 0), r, dxfattribs={"layer": katman})
    if kiris_ucu:
        # A beam pair leaving the circle at angle aci, its faces ending on the circumference.
        u = (math.cos(math.radians(aci)), math.sin(math.radians(aci)))
        n = (-u[1], u[0])
        for s in ((-1, 1) if not tek_cizgi else (0,)):
            o = s * genislik / 2
            t = math.sqrt(max(r * r - o * o, 0.0))
            a = (u[0] * t + n[0] * o, u[1] * t + n[1] * o)
            b = (a[0] + 400 * u[0], a[1] + 400 * u[1])
            msp.add_line(a, b, dxfattribs={"layer": "PEN3"})
    return msp


@pytest.mark.parametrize("aci", [0.0, 37.0, 90.0, 215.0])
def test_a_circle_a_beam_pair_frames_into_is_a_round_column(aci):
    assert len(kiris_dayanakli_daireler(_sahne(aci=aci), ["TER"], ["PEN3"], AYAR)) == 1


@pytest.mark.parametrize("ek", [
    {"kiris_ucu": False},                 # nothing frames into it
    {"tek_cizgi": True},                  # one line: an axis bubble
    {"r": 3.0, "genislik": 5.0},          # a rebar bar
    {"r": 100.0},                         # larger than any column the beam range allows
    {"genislik": 5.0},                    # two lines closer than a beam is wide
])
def test_circles_without_a_beam_pair_of_beam_width_are_not_columns(ek):
    assert kiris_dayanakli_daireler(_sahne(**ek), ["TER"], ["PEN3"], AYAR) == []


def test_circles_on_the_column_layer_are_left_to_the_column_engine():
    assert kiris_dayanakli_daireler(_sahne(katman="TER"), ["TER"], ["PEN3"], AYAR) == []


def test_no_beam_layer_no_round_column_evidence():
    assert kiris_dayanakli_daireler(_sahne(), ["TER"], [], AYAR) == []


def test_the_engine_counts_the_round_column(tmp_path):
    from pafta.kat import KatPaftasi
    from testler.dogruluk import uretici as ur
    doc, _ = ur.cizim_yaz(ur.plan_kur(0))
    msp = doc.modelspace()
    kirislar = [e for e in msp if e.dxf.layer == "KIRIS" and e.dxftype() == "LINE"]
    assert kirislar
    doc.saveas(tmp_path / "t.dxf")
    with KatPaftasi(str(tmp_path / "t.dxf"), kapsam_onayli=True, birim_zorla="cm") as p:
        taban = p.temizle(str(tmp_path / "t_o.dxf"))
    # A free beam pair 2 m beyond the plan, ending at a 40 cm circle on its own layer.
    x0, y0 = max(e.dxf.end.x for e in kirislar) + 3000, 0.0
    for o in (-12.5, 12.5):
        t = math.sqrt(400 - o * o)
        msp.add_line((x0 + t, y0 + o), (x0 + t + 500, y0 + o), dxfattribs={"layer": "KIRIS"})
    msp.add_circle((x0, y0), 20.0, dxfattribs={"layer": "YUVARLAK"})
    doc.saveas(tmp_path / "v.dxf")
    with KatPaftasi(str(tmp_path / "v.dxf"), kapsam_onayli=True, birim_zorla="cm") as p:
        r = p.temizle(str(tmp_path / "v_o.dxf"))
    assert r.kolon_sayisi == taban.kolon_sayisi + 1
    assert "KOLON_KIRIS_DAYANAKLI_DAIRE" in {b.kod for b in r.bulgular}
