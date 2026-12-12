"""Arcs under a composite map that is not a similarity (B399-425).

An inner reference rotated by +/-45 degrees inside an outer one scaled 2 x 1:
the images of the block axes have equal length (sqrt(2.5)) but are not
perpendicular (dot product -1.5), so a half circle of radius 40 becomes half
an ellipse with semi-axes 80 and 40. Before, ezdxf's length test kept it a
circular arc of radius sqrt(4000) = 63.25.
"""
import math

import ezdxf
import pytest

from pafta.blok_gezgini import Yaprak, blok_yapraklari


def _yapraklar(tur, aci):
    doc = ezdxf.new()
    ic, dis = doc.blocks.new("I"), doc.blocks.new("DIS")
    v = [(40, 0, 1), (-40, 0, 0)]
    if tur == "LW":
        ic.add_lwpolyline(v, format="xyb", close=True)
    else:
        ic.add_hatch().paths.add_polyline_path(v, is_closed=True)
    dis.add_blockref("I", (0, 0), dxfattribs={"rotation": aci, "layer": "ALT"})
    ust = doc.modelspace().add_blockref("DIS", (50, 80), dxfattribs={"xscale": 2, "yscale": 1, "layer": "UST"})
    return [o for o in blok_yapraklari(ust) if isinstance(o, Yaprak)]


@pytest.mark.parametrize("aci", [0, 45, -45, 60])
def test_yayli_cizgi_elips_olur(aci):
    elipsler = [o.nesne for o in _yapraklar("LW", aci) if o.tur == "ELLIPSE"]
    assert len(elipsler) == 1
    e = elipsler[0]
    assert sorted([e.dxf.major_axis.magnitude, e.dxf.major_axis.magnitude * e.dxf.ratio]) == pytest.approx([40, 80])


@pytest.mark.parametrize("aci", [0, 45, -45, 60])
def test_tarama_yayi_elips_kenari_olur(aci):
    (tarama,) = [o.nesne for o in _yapraklar("HATCH", aci)]
    kenarlar = [type(k).__name__ for p in tarama.paths for k in getattr(p, "edges", ())]
    assert "EllipseEdge" in kenarlar and "ArcEdge" not in kenarlar
