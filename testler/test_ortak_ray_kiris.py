"""Two beams in line share one face line; each has its own opposite face (§40).

P095 / P001: the shared rail can take only one partner in the ordinary
pairing, so the other beam was left unpaired. With one section label of
the gap width in each strip, both pair with their part of the rail.
"""
import ezdxf

from pafta.kat import KatPaftasi


def _plan(yol, etiketler, alt_yuzler=((50, 300), (350, 600))):
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 5
    m = doc.modelspace()
    for x in (0, 300, 600):
        m.add_lwpolyline([(x, 20), (x + 50, 20), (x + 50, 70), (x, 70)], close=True,
                         dxfattribs={"layer": "KOLON"})
        m.add_text("S1 50/50", dxfattribs={"layer": "KOLON", "height": 10, "insert": (x, 80)})
    m.add_line((50, 50), (600, 50), dxfattribs={"layer": "KIRIS"})
    for a, b in alt_yuzler:
        m.add_line((a, 20), (b, 20), dxfattribs={"layer": "KIRIS"})
    for metin, nokta in etiketler:
        m.add_text(metin, dxfattribs={"layer": "KIRIS", "height": 8, "insert": nokta})
    doc.saveas(yol)


def _yatay(yol, cikis):
    with KatPaftasi(yol, kapsam_onayli=True, birim_zorla="cm") as pafta:
        rapor = pafta.temizle(cikis).to_dict()
    return sorted(
        (sorted(pt[0] for pt in k["geometri"]) for k in rapor["kiris_adaylari"]
         if k["guven"] == "GEOMETRIK" and abs(k["geometri"][0][1] - k["geometri"][-1][1]) < 1e-6),
    )


def test_both_beams_pair_with_their_part_of_the_shared_rail(tmp_path):
    yol = tmp_path / "p.dxf"
    _plan(yol, [("K1 30/60", (150, 31)), ("K2 30/60", (450, 31))])
    kirisler = _yatay(yol, tmp_path / "o.dxf")
    assert len(kirisler) == 2
    (a0, a1), (b0, b1) = [(k[0], k[-1]) for k in kirisler]
    assert a0 <= 55 and 295 <= a1 <= 330
    assert 320 <= b0 <= 355 and b1 >= 595


def test_without_a_label_in_the_strip_nothing_is_added(tmp_path):
    yol = tmp_path / "p.dxf"
    _plan(yol, [("K1 30/60", (150, 31))])
    kirisler = _yatay(yol, tmp_path / "o.dxf")
    assert all(not (320 <= k[0] <= 355) for k in kirisler)


def test_label_width_must_match_the_gap(tmp_path):
    yol = tmp_path / "p.dxf"
    _plan(yol, [("K1 30/60", (150, 31)), ("K2 25/60", (450, 31))])
    kirisler = _yatay(yol, tmp_path / "o.dxf")
    assert all(not (320 <= k[0] <= 355) for k in kirisler)
