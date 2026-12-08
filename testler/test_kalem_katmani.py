"""Sta4CAD pen-layer sheets (docs §37): columns as four LINEs, marker dots on the column layer."""
import ezdxf

from pafta.birim import Ayar
from pafta.etiket_olcek import etiket_olcek_onerisi
from pafta.kolon import kolonlari_isle

OLCEK = 5000.0  # 1/50 in paper metres


def _cizgi_dikdortgen(msp, x, y, w, h, katman):
    pts = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    for a, b in zip(pts, pts[1:] + pts[:1]):
        msp.add_line(a, b, dxfattribs={"layer": katman})


def test_dort_cizgili_kolonlar_etiket_olcegi_verir():
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 1
    msp = doc.modelspace()
    for i in range(8):
        x, y = i * 500 / OLCEK, (i % 3) * 400 / OLCEK
        w, h = 30 / OLCEK, 70 / OLCEK
        _cizgi_dikdortgen(msp, x, y, w, h, "PENC4")
        msp.add_text(f"S1{i:02d} (30/70)", height=0.002, dxfattribs={"layer": "PENC3", "insert": (x + w * 1.5, y + h / 2)})
    oneri = etiket_olcek_onerisi(doc)
    assert oneri.durum == "ONERI"
    assert oneri.kolon_katmani == "PENC4"
    assert oneri.cm_per_birim == OLCEK
    assert {e.tur for e in oneri.eslesmeler} == {"line"}


def test_polyline_onerisi_varken_cizgi_dikdortgenleri_karismaz():
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    for i in range(6):
        x = i * 500 / OLCEK
        w, h = 30 / OLCEK, 70 / OLCEK
        msp.add_lwpolyline([(x, 0), (x + w, 0), (x + w, h), (x, h)], close=True, dxfattribs={"layer": "TER"})
        msp.add_text(f"S{i} (30/70)", height=0.002, dxfattribs={"insert": (x + w * 1.5, h / 2)})
        # The same label next to a 1/25 detail drawn with LINEs must not create a conflict.
        _cizgi_dikdortgen(msp, x, 1.0, 2 * w, 2 * h, "PENC3")
        msp.add_text(f"S{i} (30/70)", height=0.002, dxfattribs={"insert": (x + 3 * w, 1.0 + h)})
    oneri = etiket_olcek_onerisi(doc)
    assert oneri.durum == "ONERI" and oneri.kolon_katmani == "TER"


def test_kucuk_isaret_daireleri_kolon_sayilmaz_gercek_dairesel_kolon_sayilir():
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    for i in range(4):
        msp.add_lwpolyline([(i * 500, 0), (i * 500 + 30, 0), (i * 500 + 30, 70), (i * 500, 70)], close=True,
                           dxfattribs={"layer": "KOLON"})
        msp.add_circle((i * 500 + 250, 300), 1.5, dxfattribs={"layer": "KOLON"})  # 3 cm marker dot
    msp.add_circle((2500, 0), 20, dxfattribs={"layer": "KOLON"})  # 40 cm circular column
    sonuc = kolonlari_isle(doc, msp, ["KOLON"], Ayar.olustur("cm"), duzelt=False)
    turler = sorted(k.tur for k in sonuc.kolonlar)
    assert turler.count("CIRCLE") == 1 and len(turler) == 5
    assert any(b.kod == "KOLON_KUCUK_DAIRE" for b in sonuc.bulgular)
    assert len(list(msp.query("CIRCLE"))) == 5  # source untouched


def _kirisli_pafta(etiket_sayisi=6, etiket_genislik=25):
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    g = 25 / OLCEK
    for i in range(etiket_sayisi):
        y = i * 600 / OLCEK
        msp.add_line((0, y), (0.1, y), dxfattribs={"layer": "PENC3"})
        msp.add_line((0, y + g), (0.1, y + g), dxfattribs={"layer": "PENC3"})
        msp.add_line((0, y + 0.3 * g), (0.1, y + 0.3 * g), dxfattribs={"layer": "OLCU"})
        msp.add_text(f"K{301 + i}  ({etiket_genislik}/50)", height=0.002,
                     dxfattribs={"layer": "PENC3", "insert": (0.04, y + 0.3 * g)})
    return doc


def test_kiris_katmani_etiket_genisligindeki_cift_cizgiden_onerilir():
    from pafta.kiris_etiket import kiris_katmani_onerisi
    oneri = kiris_katmani_onerisi(_kirisli_pafta(), OLCEK)
    assert oneri.durum == "ONERI" and oneri.katman == "PENC3" and oneri.oy == 6


def test_kiris_katmani_yanlis_olcekte_ya_da_az_etikette_onerilmez():
    from pafta.kiris_etiket import kiris_katmani_onerisi
    assert kiris_katmani_onerisi(_kirisli_pafta(), 2500.0).durum == "YETERSIZ"
    assert kiris_katmani_onerisi(_kirisli_pafta(etiket_sayisi=3), OLCEK).durum == "YETERSIZ"
    # Label width 30 does not match the 25 cm spacing.
    assert kiris_katmani_onerisi(_kirisli_pafta(etiket_genislik=30), OLCEK).durum == "YETERSIZ"
