"""Wall layer chosen from wall tags when no layer is named for walls (P054, §39)."""
import ezdxf

from pafta.kat import KatPaftasi


def _plan(yol, *, perde_etiketi="PB{0} (30/300)", katman="XYZ"):
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 5
    msp = doc.modelspace()
    for i in range(4):
        for j in range(3):
            x, y = i * 700, j * 600
            msp.add_lwpolyline([(x, y), (x + 30, y), (x + 30, y + 60), (x, y + 60)],
                               close=True, dxfattribs={"layer": "KOLON"})
    for n in range(6):
        x0, y0 = 100 + n * 400, 2000
        msp.add_line((x0, y0), (x0 + 300, y0), dxfattribs={"layer": katman})
        msp.add_line((x0, y0 + 30), (x0 + 300, y0 + 30), dxfattribs={"layer": katman})
        msp.add_text(perde_etiketi.format(n + 1), dxfattribs={"layer": "YAZI", "height": 10, "insert": (x0 + 50, y0 + 40)})
    doc.saveas(yol)


def _kos(yol, cikis):
    with KatPaftasi(yol, kapsam_onayli=True, birim_zorla="cm") as pafta:
        return pafta.temizle(cikis).to_dict()


def test_wall_tags_name_the_wall_layer(tmp_path):
    yol = tmp_path / "p.dxf"
    _plan(yol)
    rapor = _kos(yol, tmp_path / "o.dxf")
    assert rapor["perde_katmani_onerisi"]["durum"] == "ONERI"
    assert rapor["perde_katmani_onerisi"]["katman"] == "XYZ"
    assert sum(1 for e in rapor["dikey_elemanlar"] if e.get("sinif") == "PERDE_ADAYI") == 6


def test_column_like_tags_do_not_choose_a_wall_layer(tmp_path):
    # "P1 30x30" is a pilar (column) in Spanish sheets: ratio below 4, no vote.
    yol = tmp_path / "p.dxf"
    _plan(yol, perde_etiketi="P{0} (30/30)")
    rapor = _kos(yol, tmp_path / "o.dxf")
    assert rapor["perde_katmani_onerisi"]["durum"] == "YETERSIZ"
    assert not any(e.get("sinif") == "PERDE_ADAYI" for e in rapor["dikey_elemanlar"])


def test_a_few_tags_out_of_many_do_not_choose_a_layer(tmp_path):
    # 6 tags vote, but 20 more wall tags elsewhere have no face pair (G06).
    yol = tmp_path / "p.dxf"
    _plan(yol)
    doc = ezdxf.readfile(yol)
    for n in range(20):
        doc.modelspace().add_text(f"P{n + 50} (25/250)", dxfattribs={"layer": "YAZI", "height": 10,
                                                                    "insert": (n * 150, -500)})
    doc.saveas(yol)
    rapor = _kos(yol, tmp_path / "o.dxf")
    assert rapor["perde_katmani_onerisi"]["durum"] == "YETERSIZ"
