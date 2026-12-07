"""Edge cases from the stress test (docs §42), kept small enough for every run.

Each case checks that the engine either finishes with the known answer or
stops with a controlled error, and never writes to the source drawing.
"""
from __future__ import annotations

import hashlib

import ezdxf
import pytest

from pafta.kat import KatPaftasi


def _kare(msp, x, y, a=40, katman="KOLON"):
    msp.add_lwpolyline([(x, y), (x + a, y), (x + a, y + a), (x, y + a)], close=True,
                       dxfattribs={"layer": katman})


def _analiz(yol, tmp_path):
    once = hashlib.sha256(yol.read_bytes()).hexdigest()
    try:
        with KatPaftasi(yol, kapsam_onayli=True, birim_zorla="cm") as pafta:
            return pafta.temizle(str(tmp_path / "cikti.dxf"))
    finally:
        assert hashlib.sha256(yol.read_bytes()).hexdigest() == once


def test_bos_cizim_sifir_eleman(tmp_path):
    yol = tmp_path / "bos.dxf"
    ezdxf.new().saveas(yol)
    rapor = _analiz(yol, tmp_path)
    assert rapor.dikey_sinif_sayilari["KOLON"] == 0
    assert rapor.guvenilir_kiris_sayisi == 0


def test_utm_buyuklugunde_koordinatlar(tmp_path):
    doc = ezdxf.new()
    msp = doc.modelspace()
    for i in range(5):
        for j in range(4):
            _kare(msp, 4.5e7 + i * 500, 4.4e6 + j * 500)
    yol = tmp_path / "utm.dxf"
    doc.saveas(yol)
    assert _analiz(yol, tmp_path).dikey_sinif_sayilari["KOLON"] == 20


def test_cok_kez_yerlestirilmis_blok(tmp_path):
    doc = ezdxf.new()
    blok = doc.blocks.new("K")
    _kare(blok, 0, 0)
    msp = doc.modelspace()
    for i in range(12):
        for j in range(10):
            msp.add_blockref("K", (i * 600, j * 600))
    yol = tmp_path / "insert.dxf"
    doc.saveas(yol)
    assert _analiz(yol, tmp_path).dikey_sinif_sayilari["KOLON"] == 120


def test_cok_uzun_yazi_analizi_durdurmaz(tmp_path):
    doc = ezdxf.new()
    msp = doc.modelspace()
    _kare(msp, 0, 0)
    msp.add_text("K" * 50_000, dxfattribs={"layer": "YAZI"})
    yol = tmp_path / "yazi.dxf"
    doc.saveas(yol)
    assert _analiz(yol, tmp_path).dikey_sinif_sayilari["KOLON"] == 1


@pytest.mark.parametrize("icerik", [bytes(range(256)) * 40, None])
def test_bozuk_dosya_kontrollu_durur(tmp_path, icerik):
    yol = tmp_path / "bozuk.dxf"
    if icerik is None:
        kaynak = tmp_path / "tam.dxf"
        doc = ezdxf.new()
        _kare(doc.modelspace(), 0, 0)
        doc.saveas(kaynak)
        veri = kaynak.read_bytes()
        icerik = veri[: len(veri) // 2]
    yol.write_bytes(icerik)
    with pytest.raises((OSError, ezdxf.DXFError)):
        _analiz(yol, tmp_path)
