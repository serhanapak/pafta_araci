"""Spatial pre-filter of the beam-label association loop (2026-12-15).

Labels too far from a beam strip skip the costly checks; the bound must still
admit every association path. The hardest one is a long text whose insertion
point is far from the beam while its rendered body lies along the strip.
"""
import ezdxf

from pafta.birim import Ayar
from pafta.kiris import kirisleri_isle


def _analiz(text, insert, rotation, height):
    doc = ezdxf.new()
    msp = doc.modelspace()
    msp.add_line((0, 0), (600, 0), dxfattribs={"layer": "KIRIS"})
    msp.add_line((0, 25), (600, 25), dxfattribs={"layer": "KIRIS"})
    msp.add_text(text, dxfattribs={"layer": "KIRIS", "insert": insert, "rotation": rotation, "height": height})
    r = kirisleri_isle(doc, msp, ["KIRIS"], [], Ayar.olustur("cm"), duzelt=False,
                       kaynak_doc=doc, analiz_bolgesi=(-100, -200, 2000, 500))
    return [a for a in r.guvenilir_adaylar + r.belirsiz_adaylar if len(a.get("kaynak_handle", [])) == 2]


def test_a_long_label_far_from_its_insertion_point_still_reaches_the_beam():
    # Rotated 180 degrees: the text runs leftwards from x=700 over the beam and
    # its body sits just above the upper face; the insertion point is ~100 units
    # (four beam widths) from the strip.
    aday = _analiz("K12 (25/60) " + "X" * 40, (700, 36.5), 180, 10.0)
    assert len(aday) == 1
    kanit = aday[0]["kanitlar"]["kaynak_etiket"]
    assert kanit.get("etiket") == "K12", kanit


def test_a_label_far_from_every_beam_is_still_named_as_the_nearest():
    aday = _analiz("K12 (25/60)", (300, 400), 0, 10.0)
    assert len(aday) == 1
    kanit = aday[0]["kanitlar"]["kaynak_etiket"]
    assert kanit.get("durum") != "KAYNAKTA_ESLESTI"
    assert "K12" in str(kanit)
