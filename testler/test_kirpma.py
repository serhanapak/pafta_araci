"""XCLIP: certainly inside / certainly outside / crossing / unresolved (docs section 84.2)."""
import random

import ezdxf
import pytest
from ezdxf.xclip import XClip

from pafta import kirpma
from pafta.kat import KatPaftasi


def _kare(layout, x, y, s, layer="KOLON"):
    return layout.add_lwpolyline([(x, y), (x + s, y), (x + s, y + s), (x, y + s)], close=True,
                                 dxfattribs={"layer": layer})


def test_kutu_durumu_dikdortgen_sinirda_tam_hesapla_ayni():
    """Against an axis-aligned rectangle the three classes follow from interval arithmetic alone."""
    rng = random.Random(841211)
    sinir = [(0.0, 0.0), (100.0, 0.0), (100.0, 60.0), (0.0, 60.0)]
    for _ in range(5000):
        x0, y0 = rng.uniform(-80, 160), rng.uniform(-60, 110)
        x1, y1 = x0 + rng.uniform(0.5, 60), y0 + rng.uniform(0.5, 60)
        if x0 > 0 and y0 > 0 and x1 < 100 and y1 < 60:
            beklenen = kirpma.ICERIDE
        elif x1 < 0 or x0 > 100 or y1 < 0 or y0 > 60:
            beklenen = kirpma.DISARIDA
        else:
            beklenen = kirpma.KISMEN
        assert kirpma.kutu_durumu((x0, y0, x1, y1), sinir) == beklenen


def test_kutu_durumu_icbukey_sinir_ve_degme():
    # L-shaped boundary: the notch (x>50, y>50) is outside
    L = [(0, 0), (100, 0), (100, 50), (50, 50), (50, 100), (0, 100)]
    assert kirpma.kutu_durumu((10, 10, 20, 20), L) == kirpma.ICERIDE
    assert kirpma.kutu_durumu((60, 60, 90, 90), L) == kirpma.DISARIDA      # inside the bbox of L, outside L
    assert kirpma.kutu_durumu((40, 40, 60, 60), L) == kirpma.KISMEN        # holds the inner corner
    assert kirpma.kutu_durumu((0, 10, 10, 20), L) == kirpma.KISMEN         # touches the boundary
    assert kirpma.kutu_durumu((100, 10, 110, 20), L) == kirpma.KISMEN      # touches from outside
    assert kirpma.kutu_durumu((-50, -50, 150, 150), L) == kirpma.KISMEN    # box contains the boundary
    assert kirpma.kutu_durumu((float("nan"), 0, 1, 1), L) == kirpma.COZULEMEDI


def test_kirpma_siniri_durumlari():
    doc = ezdxf.new()
    _kare(doc.blocks.new("B", base_point=(5, 0)), 0, 0, 10)
    msp = doc.modelspace()
    duz = msp.add_blockref("B", (100, 50), dxfattribs={"rotation": 90, "xscale": 2, "yscale": 2})
    assert kirpma.kirpma_siniri(duz) == (kirpma.KIRPMA_YOK, None)
    XClip(duz).set_block_clipping_path([(-10, -10), (100, 100)])
    durum, cokgen = kirpma.kirpma_siniri(duz)
    # block (-10,-10): minus base (5,0), times 2, rotated 90 deg, plus (100, 50)
    assert durum == "SINIR" and min(cokgen) == pytest.approx((-100.0, 20.0)) and max(cokgen) == pytest.approx((120.0, 240.0))
    XClip(duz).disable_clipping()
    assert kirpma.kirpma_siniri(duz)[0] == kirpma.KIRPMA_YOK                # XCLIP OFF shows everything
    XClip(duz).enable_clipping()
    XClip(duz).invert_clipping_path(ignore_acad_compatibility=True)
    assert kirpma.kirpma_siniri(duz)[0] == kirpma.COZULEMEDI
    coklu = msp.add_blockref("B", (0, 0), dxfattribs={"column_count": 2, "column_spacing": 50, "row_count": 1})
    XClip(coklu).set_block_clipping_path([(-10, -10), (100, 100)])
    assert kirpma.kirpma_siniri(coklu)[0] == kirpma.COZULEMEDI
    assert kirpma.eleman_durumu(coklu, [(0, 0), (1, 1)]) == kirpma.COZULEMEDI


IC, KISMI, DIS = [(-10, -10), (100, 100)], [(30, -10), (100, 100)], [(200, 200), (300, 300)]


def _plan(sinirlar, ters=False, kapali=False):
    """Four model-space columns and three references of a one-column block (60x60 at the block origin).

    ``sinirlar``: per reference a clip boundary in block coordinates, or None.
    (One column per block: a block with several footprints is a container and
    takes the region path, where a clipped reference is excluded as a whole.)
    """
    doc = ezdxf.new()
    doc.header["$INSUNITS"] = 5
    for i in range(4):
        _kare(doc.modelspace(), i * 400, 2000, 40)
    cocuk = _kare(doc.blocks.new("B"), 0, 0, 60)
    refs = []
    for i, sinir in enumerate(sinirlar):
        ref = doc.modelspace().add_blockref("B", (i * 500, 0), dxfattribs={"layer": "KOLON"})
        if sinir is not None:
            XClip(ref).set_block_clipping_path(sinir)
            if ters:
                XClip(ref).invert_clipping_path(ignore_acad_compatibility=True)
            if kapali:
                XClip(ref).disable_clipping()
        refs.append(ref)
    return doc, refs, cocuk


def _analiz(doc, tmp_path):
    kaynak = tmp_path / "k.dxf"
    doc.saveas(kaynak)
    with KatPaftasi(kaynak, birim_zorla="cm") as kp:
        assert kp.kaynak_doc is kp.doc                   # the direct (no region copy) path
        return kp.temizle(tmp_path / "c.dxf")


def _kodlar(rapor):
    return sorted((b.kod, b.detay.get("ebeveyn_insert_handle")) for b in rapor.bulgular if b.kod.startswith("KOLON_XCLIP"))


def test_kirpmasiz_referanslarin_ucu_de_sayilir(tmp_path):
    doc, _refs, _c = _plan([None, None, None])
    rapor = _analiz(doc, tmp_path)
    assert rapor.kolon_sayisi == 7 and not _kodlar(rapor)


def test_tamamen_disarida_sayilmaz_kismen_belirsiz_iceride_sayilir(tmp_path):
    doc, (ic, kismi, dis), cocuk = _plan([IC, KISMI, DIS])
    rapor = _analiz(doc, tmp_path)
    assert rapor.kolon_sayisi == 5
    assert _kodlar(rapor) == sorted([("KOLON_XCLIP_DISINDA", dis.dxf.handle),
                                     ("KOLON_XCLIP_KISMEN_BELIRSIZ", kismi.dxf.handle)])
    b = next(x for x in rapor.bulgular if x.kod == "KOLON_XCLIP_DISINDA")
    assert b.detay["cocuk_handle"] == cocuk.dxf.handle and b.detay["kirpma_durumu"] == "DISARIDA"


def test_sinir_cozulemiyorsa_kesin_kolon_uretilmez(tmp_path):
    doc, refs, _c = _plan([IC, KISMI, DIS], ters=True)
    rapor = _analiz(doc, tmp_path)
    assert rapor.kolon_sayisi == 4
    assert _kodlar(rapor) == sorted(("KOLON_XCLIP_COZULEMEDI", r.dxf.handle) for r in refs)


def test_kirpma_kapaliysa_hepsi_sayilir(tmp_path):
    doc, _refs, _c = _plan([IC, KISMI, DIS], kapali=True)
    rapor = _analiz(doc, tmp_path)
    assert rapor.kolon_sayisi == 7 and not _kodlar(rapor)


# ---- the same rule in the other consumers (docs section 85.4) ------------------------------

def _tarama_blogu(sinir=None, ters=False, **ref):
    doc = ezdxf.new()
    h = doc.blocks.new("B").add_hatch(dxfattribs={"layer": "KOLON"})
    h.paths.add_polyline_path([(0, 0), (40, 0), (40, 60), (0, 60)], is_closed=True)
    r = doc.modelspace().add_blockref("B", (1000, 500), dxfattribs={"layer": "KOLON", **ref})
    if sinir is not None:
        XClip(r).set_block_clipping_path(sinir)
        if ters:
            XClip(r).invert_clipping_path(ignore_acad_compatibility=True)
    return doc


@pytest.mark.parametrize("sinir, ters, beklenen", [
    (None, False, 1), (IC, False, 1), (KISMI, False, 0), (DIS, False, 0), (IC, True, 0),
])
def test_birim_kaniti_yalniz_kesin_gorunen_blok_geometrisinden(sinir, ters, beklenen):
    from pafta import birim
    doc = _tarama_blogu(sinir, ters)
    assert len(birim._birim_kanitlari(doc.modelspace(), ["KOLON"])) == beklenen


def test_birim_kaniti_kirpilmis_dizide_uretilmez_kirpmasiz_dizide_uretilir():
    from pafta import birim
    dizi = {"column_count": 3, "column_spacing": 500, "row_count": 1}
    assert len(birim._birim_kanitlari(_tarama_blogu(None, **dizi).modelspace(), ["KOLON"])) == 3
    assert len(birim._birim_kanitlari(_tarama_blogu(IC, **dizi).modelspace(), ["KOLON"])) == 0


def test_birim_karari_kirpilip_gizlenen_kolonlardan_etkilenmez():
    """Six visible 40x60 cm columns decide the unit; twenty clipped-away 4x6 ones must not vote."""
    from pafta import birim

    def kur(gizli):
        doc = ezdxf.new()
        b = doc.blocks.new("B")
        b.add_hatch(dxfattribs={"layer": "KOLON"}).paths.add_polyline_path([(0, 0), (40, 0), (40, 60), (0, 60)], is_closed=True)
        k = doc.blocks.new("K")
        k.add_hatch(dxfattribs={"layer": "KOLON"}).paths.add_polyline_path([(0, 0), (4, 0), (4, 6), (0, 6)], is_closed=True)
        for i in range(6):
            doc.modelspace().add_blockref("B", (i * 500, 0), dxfattribs={"layer": "KOLON"})
        for i in range(20 if gizli else 0):
            XClip(doc.modelspace().add_blockref("K", (i * 50, 2000), dxfattribs={"layer": "KOLON"})).set_block_clipping_path(DIS)
        return [round(x.olcu, 6) for x in birim._birim_kanitlari(doc.modelspace(), ["KOLON"])]
    assert kur(True) == kur(False) and len(kur(True)) == 6


def test_kume_murekkebi_kirpma_disini_saymaz():
    from pafta import cizim_kume
    doc = ezdxf.new()
    b = doc.blocks.new("B")
    b.add_line((0, 0), (10, 0))
    b.add_line((5000, 0), (5010, 0))
    ref = doc.modelspace().add_blockref("B", (0, 0))
    tam = list(cizim_kume.cizim_parcalari(doc))
    XClip(ref).set_block_clipping_path([(-10, -10), (100, 100)])
    kirpik = list(cizim_kume.cizim_parcalari(doc))
    assert max(tam[0::4]) == 5000.0 and max(kirpik[0::4] + kirpik[2::4]) == 10.0
    XClip(ref).invert_clipping_path(ignore_acad_compatibility=True)
    assert list(cizim_kume.cizim_parcalari(doc)) == tam          # unresolved: nothing is dropped


def test_kume_murekkebi_ic_ice_kirpilmis_referansta_disarida_kalan_sayilmaz():
    """Nested clipped reference (was read whole): ink certainly outside the boundary is not on the sheet."""
    import ezdxf
    from ezdxf.xclip import XClip
    from pafta.cizim_kume import cizim_parcalari

    doc = ezdxf.new()
    b = doc.blocks.new("B")
    b.add_line((0, 0), (10, 0))
    b.add_line((90, 0), (110, 0))        # crosses the boundary: kept whole
    b.add_line((500, 0), (510, 0))       # outside
    dis = doc.blocks.new("DIS")
    XClip(dis.add_blockref("B", (0, 0))).set_block_clipping_path([(-10, -10), (100, 100)])
    doc.modelspace().add_blockref("DIS", (0, 1000), dxfattribs={"rotation": 90, "xscale": 2, "yscale": 2, "zscale": 2})
    duz = list(cizim_parcalari(doc))
    parcalar = sorted((round(duz[i]), round(duz[i + 1]), round(duz[i + 2]), round(duz[i + 3])) for i in range(0, len(duz), 4))
    assert parcalar == [(0, 1000, 0, 1020), (0, 1180, 0, 1220)]
