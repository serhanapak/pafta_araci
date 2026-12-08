"""Walls drawn as two open LINE faces on the wall layer (P054 PANEL_DET3)."""
import ezdxf

from pafta.birim import Ayar
from pafta.perde import perdeleri_isle


def _isle(cizgiler, etiket=("PB1 30/300", (100, 10))):
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    for a, b in cizgiler:
        msp.add_line(a, b, dxfattribs={"layer": "PERDE"})
    if etiket:
        msp.add_text(etiket[0], dxfattribs={"layer": "YAZI", "height": 10, "insert": etiket[1]})
    return perdeleri_isle(doc, msp, ["PERDE"], Ayar.olustur("cm"), duzelt=False)


def test_equal_open_pair_becomes_one_wall_candidate():
    sonuc = _isle([((0, 0), (300, 0)), ((0, 30), (300, 30))])
    assert len(sonuc.perdeler) == 1
    perde = sonuc.perdeler[0]
    assert perde.tur == "LINE_PAIR" and perde.geometri_dogrulandi
    assert abs(perde.kalinlik - 30) < 1e-9 and abs(perde.uzunluk - 300) < 1e-9
    assert perde.sinif == "PERDE_ADAYI"


def test_short_pair_is_classified_by_its_ratio():
    sonuc = _isle([((0, 0), (120, 0)), ((0, 30), (120, 30))], ("P1 30/120", (40, 10)))
    assert [p.sinif for p in sonuc.perdeler] != ["PERDE_ADAYI"]
    assert sonuc.perdeler[0].tur == "LINE_PAIR"


def test_unequal_lengths_stay_single_lines():
    sonuc = _isle([((0, 0), (300, 0)), ((0, 30), (250, 30))])
    assert {p.tur for p in sonuc.perdeler} == {"LINE"}
    assert all(not p.geometri_dogrulandi for p in sonuc.perdeler)


def test_line_between_the_faces_blocks_the_pair():
    sonuc = _isle([((0, 0), (300, 0)), ((0, 30), (300, 30)), ((50, 15), (250, 15))])
    assert all(p.tur == "LINE" for p in sonuc.perdeler)


def test_two_possible_partners_are_ambiguous():
    sonuc = _isle([((0, 0), (300, 0)), ((0, 30), (300, 30)), ((0, -30), (300, -30))])
    assert all(p.tur == "LINE" for p in sonuc.perdeler)


def test_pair_without_a_matching_label_stays_two_lines():
    assert all(p.tur == "LINE" for p in _isle([((0, 0), (300, 0)), ((0, 30), (300, 30))], None).perdeler)
    # Label size does not match the 30 cm spacing.
    assert all(p.tur == "LINE" for p in _isle([((0, 0), (300, 0)), ((0, 30), (300, 30))],
                                              ("PB1 25/300", (100, 10))).perdeler)
    # Matching label far away from the strip.
    assert all(p.tur == "LINE" for p in _isle([((0, 0), (300, 0)), ((0, 30), (300, 30))],
                                              ("PB1 30/300", (100, 400))).perdeler)
    # Thickness matches but the length does not (label of another wall).
    assert all(p.tur == "LINE" for p in _isle([((0, 0), (300, 0)), ((0, 30), (300, 30))],
                                              ("PB1 30/450", (100, 10))).perdeler)


def test_label_written_beside_the_wall_supports_the_pair():
    sonuc = _isle([((0, 0), (300, 0)), ((0, 30), (300, 30))], ("PB1 (30/300)", (100, -40)))
    assert [p.tur for p in sonuc.perdeler] == ["LINE_PAIR"]


def test_near_vertical_faces_with_opposite_tiny_x_still_pair():
    sonuc = _isle([((0, 300), (1e-9, 0)), ((30, 0), (30 - 1e-9, 300))], ("PB1 30/300", (-40, 100)))
    assert [p.tur for p in sonuc.perdeler] == ["LINE_PAIR"]


def test_l_corner_outer_face_longer_by_one_thickness_pairs():
    # Outer face runs 30 cm on to the meeting wall; label states the inner length.
    sonuc = _isle([((0, 0), (330, 0)), ((0, 30), (300, 30))], ("PB1 (30/300)", (100, -40)))
    assert [p.tur for p in sonuc.perdeler] == ["LINE_PAIR"]
    assert abs(sonuc.perdeler[0].uzunluk - 300) < 1e-9


def test_faces_offset_at_both_ends_do_not_pair():
    sonuc = _isle([((0, 0), (300, 0)), ((20, 30), (320, 30))], ("PB1 (30/300)", (100, -40)))
    assert all(p.tur == "LINE" for p in sonuc.perdeler)


def test_face_longer_than_one_thickness_does_not_pair():
    sonuc = _isle([((0, 0), (380, 0)), ((0, 30), (300, 30))], ("PB1 (30/300)", (100, -40)))
    assert all(p.tur == "LINE" for p in sonuc.perdeler)
