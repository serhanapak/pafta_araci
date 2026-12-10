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
