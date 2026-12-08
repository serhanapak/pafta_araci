"""Ribbed-slab beam: one boundary is the row of pocket ends (40 cm + 10 cm rib gaps).

The section label may be far from most gaps; the continuous opposite rail and
a single section identity bridge them (P001 bodrum, audit §39).
"""
import ezdxf

from pafta.kat import KatPaftasi


def _plan(yol, etiketler):
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 5
    m = doc.modelspace()
    for x in (0, 600):
        m.add_lwpolyline([(x, 0), (x + 50, 0), (x + 50, 50), (x, 50)], close=True, dxfattribs={"layer": "KOLON"})
        m.add_text("S1 50/50", dxfattribs={"layer": "KOLON", "height": 10, "insert": (x, 60)})
    m.add_line((50, 50), (600, 50), dxfattribs={"layer": "KIRIS"})
    x = 50
    while x < 600:
        m.add_line((x, 0), (min(x + 40, 600), 0), dxfattribs={"layer": "KIRIS"})
        if x > 50:
            m.add_line((x, 0), (x, -200), dxfattribs={"layer": "KIRIS"})
        x += 50
    for metin, nokta in etiketler:
        m.add_text(metin, dxfattribs={"layer": "KIRIS", "height": 10, "insert": nokta})
    doc.saveas(yol)


def _yatay_kirisler(yol, cikis):
    with KatPaftasi(yol, kapsam_onayli=True, birim_zorla="cm") as pafta:
        rapor = pafta.temizle(cikis).to_dict()
    return [k for k in rapor["kiris_adaylari"]
            if k["guven"] == "GEOMETRIK" and abs(k["geometri"][0][1] - k["geometri"][-1][1]) < 1e-6]


def test_label_far_from_the_rib_gaps_still_joins_the_whole_beam(tmp_path):
    yol = tmp_path / "p.dxf"
    _plan(yol, [("K1 50/32", (70, 20))])
    kirisler = _yatay_kirisler(yol, tmp_path / "o.dxf")
    assert len(kirisler) == 1
    xs = sorted(pt[0] for pt in kirisler[0]["geometri"])
    assert xs[0] <= 30 and xs[-1] >= 620


def test_two_labelled_beams_on_one_rail_are_not_joined(tmp_path):
    yol = tmp_path / "p.dxf"
    _plan(yol, [("K1 50/32", (70, 20)), ("K2 50/32", (520, 20))])
    for kiris in _yatay_kirisler(yol, tmp_path / "o.dxf"):
        xs = sorted(pt[0] for pt in kiris["geometri"])
        assert xs[-1] - xs[0] < 500


def test_every_pocket_end_joins_one_boundary(tmp_path):
    # Both faces are rows of pocket ends, 8 cm ribs below the 10 cm minimum
    # width on both sides: the T-joint
    # rule used to join every second end, leaving an interleaved second chain
    # that paired with the beam again (P001 KB11, §40).
    yol = tmp_path / "p.dxf"
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 5
    m = doc.modelspace()
    for x in (0, 600):
        m.add_lwpolyline([(x, 0), (x + 50, 0), (x + 50, 50), (x, 50)], close=True, dxfattribs={"layer": "KOLON"})
        m.add_text("S1 50/50", dxfattribs={"layer": "KOLON", "height": 10, "insert": (x, 60)})
    for y, yon in ((0, -1), (50, 1)):
        x = 50
        while x < 600:
            m.add_line((x, y), (min(x + 40, 600), y), dxfattribs={"layer": "KIRIS"})
            if x > 50:
                m.add_line((x, y), (x, y + yon * 200), dxfattribs={"layer": "KIRIS"})
                m.add_line((x - 8, y), (x - 8, y + yon * 200), dxfattribs={"layer": "KIRIS"})
            x += 48
    m.add_text("K1 50/32", dxfattribs={"layer": "KIRIS", "height": 10, "insert": (270, 20)})
    doc.saveas(yol)
    kirisler = _yatay_kirisler(yol, tmp_path / "o.dxf")
    assert len(kirisler) == 1
    xs = sorted(pt[0] for pt in kirisler[0]["geometri"])
    assert xs[0] <= 60 and xs[-1] >= 590
