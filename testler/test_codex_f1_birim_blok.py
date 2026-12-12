"""F1 (independent Codex audit): sections inside block references must reach the unit counter-evidence.

Five 34 x 53 helper rectangles vote for cm. One real section that is ten times
larger (340 x 530, i.e. 34 x 53 cm if the drawing were mm) supports another
unit; whatever CAD representation draws it, the automatic choice must stop.
Block copies only ever stop a choice: they never become positive votes.
"""
import ezdxf
import pytest

from pafta.birim import birim_tahmin

KUCUK = [(0, 0), (34, 0), (34, 53), (0, 53)]
BUYUK = [(0, 2000), (340, 2000), (340, 2530), (0, 2530)]
A = {"layer": "KOLON"}


def _belge():
    doc = ezdxf.new()
    doc.header["$INSUNITS"] = 0
    msp = doc.modelspace()
    for j in range(5):
        msp.add_lwpolyline([(x + 1600 * j, y) for x, y in KUCUK], close=True, dxfattribs=A)
    return doc, msp


def _ciz(hedef, tur, pts):
    if tur == "LW":
        hedef.add_lwpolyline(pts, close=True, dxfattribs=A)
    elif tur == "POLYLINE":
        hedef.add_polyline2d(pts, close=True, dxfattribs=A)
    elif tur == "HATCH":
        hedef.add_hatch(dxfattribs=A).paths.add_polyline_path(pts, is_closed=True)
    elif tur == "LINE4":
        for u, v in zip(pts, pts[1:] + pts[:1]):
            hedef.add_line(u, v, dxfattribs=A)
    elif tur == "LINE5":
        pts = [pts[0], (95, pts[0][1]), *pts[1:]]
        for u, v in zip(pts, pts[1:] + pts[:1]):
            hedef.add_line(u, v, dxfattribs=A)


def _durdu(doc):
    b = birim_tahmin(doc, ["KOLON"])
    return b.birim is None and "BIRIM_GEO_TUTARSIZ" in [x.kod for x in b.bulgular]


@pytest.mark.parametrize("tur", ["LW", "POLYLINE", "HATCH", "LINE4", "LINE5"])
def test_tekil_blok_kesiti_otomatik_birimi_durdurur(tur):
    doc, msp = _belge()
    _ciz(doc.blocks.new("S"), tur, BUYUK)
    msp.add_blockref("S", (0, 0), dxfattribs=A)
    assert _durdu(doc)


def test_model_bes_cizgili_kesit_otomatik_birimi_durdurur():
    doc, msp = _belge()
    _ciz(msp, "LINE5", BUYUK)
    assert _durdu(doc)


def test_ic_ice_blok_kesiti_durdurur():
    doc, msp = _belge()
    _ciz(doc.blocks.new("IC"), "LW", BUYUK)
    doc.blocks.new("DIS").add_blockref("IC", (0, 0))           # layer 0: inherits KOLON from the outer reference
    msp.add_blockref("DIS", (0, 0), dxfattribs=A)
    assert _durdu(doc)


@pytest.mark.parametrize("donusum", [
    {"xscale": -1},                                            # mirrored
    {"rotation": 37.0},
    {"xscale": -1, "rotation": 120.0},
])
def test_aynali_ve_donuk_blok_kesiti_durdurur(donusum):
    doc, msp = _belge()
    _ciz(doc.blocks.new("S"), "LW", BUYUK)
    msp.add_blockref("S", (5000, 0), dxfattribs={**A, **donusum})
    assert _durdu(doc)


def test_olcekli_blokta_kucuk_tanim_buyuk_cizilir_ve_durdurur():
    """A 34 x 53 definition inserted at scale 10 is a 340 x 530 section in the drawing."""
    doc, msp = _belge()
    _ciz(doc.blocks.new("S"), "LW", KUCUK)
    msp.add_blockref("S", (0, 3000), dxfattribs={**A, "xscale": 10, "yscale": 10})
    assert _durdu(doc)


def test_baslik_cm_olsa_da_blok_kesiti_veto_eder():
    doc, msp = _belge()
    doc.header["$INSUNITS"] = 5
    _ciz(doc.blocks.new("S"), "LW", BUYUK)
    msp.add_blockref("S", (0, 0), dxfattribs=A)
    assert _durdu(doc)


def test_ayni_birimdeki_blok_kopyalari_secimi_durdurmaz_ve_oy_sayilmaz():
    doc, msp = _belge()
    _ciz(doc.blocks.new("S"), "LW", KUCUK)
    for j in range(8):
        msp.add_blockref("S", (j * 400, 5000), dxfattribs=A)
    b = birim_tahmin(doc, ["KOLON"])
    assert b.birim == "cm" and b.adet == 5


def test_baska_katmandaki_blok_kesiti_karismaz():
    doc, msp = _belge()
    _ciz(doc.blocks.new("S"), "LW", BUYUK)
    for e in doc.blocks.get("S"):
        e.dxf.layer = "MOBILYA"
    msp.add_blockref("S", (0, 0), dxfattribs={"layer": "MOBILYA"})
    assert birim_tahmin(doc, ["KOLON"]).birim == "cm"


def test_bes_gecerli_kesit_tek_basina_durmaz():
    doc, _ = _belge()
    assert birim_tahmin(doc, ["KOLON"]).birim == "cm"


def test_dallanan_cizgi_bileseni_tahmin_edilmez():
    """A branch (leader touching the ring) makes the component ineligible: no guessed outline."""
    doc, msp = _belge()
    _ciz(msp, "LINE5", BUYUK)
    msp.add_line((95, 2000), (95, 1900), dxfattribs=A)
    assert birim_tahmin(doc, ["KOLON"]).birim == "cm"
