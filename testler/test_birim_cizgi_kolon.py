"""Columns drawn as four separate LINEs (CYPECAD): explain, never pick a unit (docs §34)."""
import ezdxf

from pafta.birim import birim_tahmin


def _cizgi_kare(msp, x, a, katman="PILAR_RECT"):
    pts = [(x, 0), (x + a, 0), (x + a, a), (x, a)]
    for i in range(4):
        msp.add_line(pts[i], pts[(i + 1) % 4], dxfattribs={"layer": katman})


def test_yalniz_cizgi_kolonlari_birim_secmez_ve_olcuyu_soyler():
    doc = ezdxf.new(); doc.header["$INSUNITS"] = 4; doc.layers.add("PILAR_RECT")
    for i in range(8):
        _cizgi_kare(doc.modelspace(), i * 5.0, 0.3)           # 30 cm columns drawn in metres
    sonuc = birim_tahmin(doc, ["PILAR_RECT"])
    assert sonuc.birim is None and sonuc.geometrik_birim_adayi is None
    hata = [b for b in sonuc.bulgular if b.siddet == "HATA"][0]
    assert hata.kod == "BIRIM_YALNIZ_CIZGI_KOLON"
    assert "m ise 30 cm" in hata.mesaj and "hepsi aynı ölçüde" in hata.mesaj
    assert sonuc.adet == 8


def test_polyline_kanit_varken_cizgi_dikdortgenleri_karismaz():
    doc = ezdxf.new(); doc.header["$INSUNITS"] = 5; doc.layers.add("KOLON")
    msp = doc.modelspace()
    for i in range(6):
        x = i * 500.0
        msp.add_lwpolyline([(x, 0), (x + 30, 0), (x + 30, 60), (x, 60)], close=True, dxfattribs={"layer": "KOLON"})
    _cizgi_kare(msp, 5000.0, 3.0, "KOLON")                   # a 3-unit label box on the column layer
    once = birim_tahmin(doc, ["KOLON"])
    assert once.birim == "cm" and once.adet == 6             # the box is not evidence


def test_kolon_katmani_bilinmezken_cizgiler_taranmaz():
    doc = ezdxf.new(); doc.layers.add("PILAR_RECT")
    for i in range(8):
        _cizgi_kare(doc.modelspace(), i * 5.0, 0.3)
    hata = [b for b in birim_tahmin(doc, None).bulgular if b.siddet == "HATA"][0]
    assert hata.kod == "BIRIM_BELIRSIZ"
