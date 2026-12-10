"""Lifetime of the module-level caches (audit section 82.4). Synthetic; no detection rule involved."""
import gc
import weakref

import ezdxf
import pytest

import pafta.kat as kat_mod
import pafta.kiris as kiris_mod
import pafta.profil as profil_mod


def _kucuk_analiz(tmp_path):
    doc = ezdxf.new()
    doc.header["$INSUNITS"] = 5
    msp = doc.modelspace()
    for i in range(3):
        for j in range(2):
            x, y = i * 500, j * 500
            msp.add_lwpolyline([(x, y), (x + 40, y), (x + 40, y + 40), (x, y + 40)], close=True,
                               dxfattribs={"layer": "KOLON"})
    for j in range(2):
        for i in range(2):
            for dy in (5, 35):
                msp.add_line((i * 500 + 40, j * 500 + dy), ((i + 1) * 500, j * 500 + dy), dxfattribs={"layer": "KIRIS"})
    kaynak = tmp_path / "a.dxf"
    doc.saveas(kaynak)
    kp = kat_mod.KatPaftasi(kaynak, birim_zorla="cm")
    rapor = kp.temizle(tmp_path / "cikti.dxf")
    assert rapor.kolon_sayisi == 6 and rapor.kiris_sayisi == 4
    izler = [weakref.ref(kp.doc)]
    del rapor
    kp.close()
    return izler


def _onbellekleri_bosalt():
    kat_mod._KIRIS_KUTU_ONBELLEGI.clear()
    kiris_mod._TASIYICI_KONTUR_ONBELLEK.clear()
    kiris_mod._KAPAK_DIZI_ONBELLEGI.clear()
    profil_mod._BOLGE_ONERI_ONBELLEGI.clear()
    profil_mod._KIRIS_KUTU_ONBELLEGI[:] = [None, None]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="module caches keep the last analysis alive after close()")
def test_kapatilan_analizin_verisi_bellekte_kalmaz(tmp_path):
    _onbellekleri_bosalt()
    izler = _kucuk_analiz(tmp_path)
    gc.collect()
    assert all(iz() is None for iz in izler)


def test_kalan_veriyi_tutan_modul_onbellekleridir(tmp_path):
    """Attribution: emptying the five caches is enough to release the closed analysis."""
    _onbellekleri_bosalt()
    izler = _kucuk_analiz(tmp_path)
    gc.collect()
    assert any(iz() is not None for iz in izler)
    assert len(kat_mod._KIRIS_KUTU_ONBELLEGI) == 1 and kiris_mod._TASIYICI_KONTUR_ONBELLEK.get("hazir")
    _onbellekleri_bosalt()
    gc.collect()
    assert all(iz() is None for iz in izler)
