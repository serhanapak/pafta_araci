"""Bölge/düzleştirme kopyasında üretilen bulguların handle'ı kaynak paftaya işaret etmeli.

Gerçek pafta G01 zemin (bölge analizi): analiz kopyasının handle'ları 1'den başladığı için
17 bulgu kaynak paftada BAŞKA bir nesneyi gösteriyordu (AutoCAD'de SELECT yanlış nesneyi seçer).
"""
import ezdxf

from pafta.bolge import TUM_PAFTA, bolge_belgesi_olustur, bulgu_handlelarini_kaynaga_cevir
from pafta.hata import Bulgu


def _kaynak():
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    for i in range(50):  # kaynakta düşük handle'lar dolsun
        msp.add_line((i, 0), (i, 1), dxfattribs={"layer": "DOLGU"})
    kolon = msp.add_lwpolyline([(0, 0), (40, 0), (40, 60), (0, 60)], close=True,
                               dxfattribs={"layer": "KOLON"})
    blok = doc.blocks.new("PLAN")
    ic = blok.add_lwpolyline([(100, 0), (140, 0), (140, 60), (100, 60)], close=True,
                             dxfattribs={"layer": "KOLON"})
    blok.add_lwpolyline([(300, 0), (340, 0), (340, 60), (300, 60)], close=True,
                        dxfattribs={"layer": "KOLON"})
    ref = msp.add_blockref("PLAN", (0, 0))
    return doc, kolon, ic, ref


def test_analiz_handle_kaynak_handle_ile_cakismaz():
    doc, *_ = _kaynak()
    target, _ = bolge_belgesi_olustur(doc, TUM_PAFTA, {"KOLON": ["KOLON"]})
    kaynak = set(doc.entitydb.keys())
    assert not (set(target._bolge_kaynak_handle) & kaynak)


def test_bulgu_handle_kaynaga_cevrilir_uretilen_icin_iddia_yok():
    doc, kolon, ic, ref = _kaynak()
    target, _ = bolge_belgesi_olustur(doc, TUM_PAFTA, {"KOLON": ["KOLON"]})
    ters = {v: k for k, v in target._bolge_kaynak_handle.items()}
    uretilen = target.modelspace().add_line((0, 0), (1, 1))
    bulgular = [
        Bulgu("A", handle=ters[kolon.dxf.handle]),
        Bulgu("B", handle=ters[ic.dxf.handle]),
        Bulgu("C", handle=uretilen.dxf.handle),
        Bulgu("D", handle=kolon.dxf.handle),  # zaten kaynak handle
    ]
    bulgu_handlelarini_kaynaga_cevir(bulgular, target)
    a, b, c, d = bulgular
    assert a.handle == kolon.dxf.handle and a.detay["analiz_handle"] == ters[kolon.dxf.handle]
    assert b.handle == ic.dxf.handle and b.detay["kaynak_insert_handle"] == ref.dxf.handle
    assert c.handle is None and c.detay["kaynak_handle_durumu"] == "ANALIZ_KOPYASINDA_URETILDI"
    assert d.handle == kolon.dxf.handle and "analiz_handle" not in d.detay
