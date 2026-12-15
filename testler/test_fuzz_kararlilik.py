"""Regression tests for crash defects found by the Beta 3 fuzz campaign.

Every drawing is synthetic and tiny. Values that ezdxf would correct when set
through its API (zero extrusion, inf/nan coordinates) are written as unique
sentinel numbers and patched into the saved DXF text.
"""
import math
from pathlib import Path

import ezdxf
import pytest

from pafta.kat import KatPaftasi


class _Ham:
    """Sentinel numbers that are replaced by raw DXF values after saving."""

    def __init__(self):
        self.esleme = {}

    def __call__(self, ham: str) -> float:
        v = 98765400.0 + len(self.esleme) + 1
        self.esleme[str(v)] = ham
        return v

    def kaydet(self, doc, yol: Path) -> Path:
        doc.saveas(yol)
        metin = yol.read_text(encoding="utf-8")
        for s, ham in self.esleme.items():
            assert f"\n{s}\n" in metin
            metin = metin.replace(f"\n{s}\n", f"\n{ham}\n")
        yol.write_text(metin, encoding="utf-8")
        return yol


def _yeni():
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 5
    for ad in ("KOLON", "KIRIS", "YUVARLAK", "YAZI", "TARAMA"):
        doc.layers.add(ad)
    return doc


def _kiris_cifti_daireye(msp, cx, cy, r, w=25.0, boy=500.0):
    for o in (-w / 2, w / 2):
        t = math.sqrt(r * r - o * o)
        msp.add_line((cx + t, cy + o), (cx + t + boy, cy + o), dxfattribs={"layer": "KIRIS"})


def _analiz(yol: Path, tmp_path: Path):
    with KatPaftasi(yol, birim_zorla="cm", kapsam_onayli=True) as pafta:
        rapor = pafta.temizle(tmp_path / "cikti.dxf")
    rapor.to_json()
    return rapor


def test_d1_cakisik_yuvarlak_kolon_dairesi_cokmez(tmp_path):
    """D1: a duplicate round-column circle off the column layer is deleted
    during the column pass; the finding must not read the destroyed entity."""
    doc = _yeni()
    msp = doc.modelspace()
    msp.add_circle((0, 0), 20.0, dxfattribs={"layer": "YUVARLAK"})
    msp.add_circle((0, 0), 20.0, dxfattribs={"layer": "YUVARLAK"})
    _kiris_cifti_daireye(msp, 0, 0, 20.0)
    yol = tmp_path / "girdi.dxf"
    doc.saveas(yol)
    rapor = _analiz(yol, tmp_path)
    kodlar = {b.kod for b in rapor.bulgular}
    assert "KOLON_KIRIS_DAYANAKLI_DAIRE" in kodlar
    assert "KOLON_CAKISIK" in kodlar


def _sifir_ekstruzyon(entity, ham):
    entity.dxf.extrusion = (ham("0.0"), ham("0.0"), ham("0.0"))


@pytest.mark.parametrize("tur", ["TEXT", "LWPOLYLINE", "HATCH"])
def test_d2_sifir_uzunluklu_ekstruzyon_cokmez(tmp_path, tur):
    """D2: a (0, 0, 0) extrusion made every OCS conversion raise
    ZeroDivisionError (label position, column outline, hatch index)."""
    ham = _Ham()
    doc = _yeni()
    msp = doc.modelspace()
    msp.add_line((0, 0), (500, 0), dxfattribs={"layer": "KIRIS"})
    msp.add_line((0, 30), (500, 30), dxfattribs={"layer": "KIRIS"})
    if tur == "TEXT":
        e = msp.add_text("A", height=10, dxfattribs={"layer": "YAZI", "insert": (0, 100)})
    elif tur == "LWPOLYLINE":
        e = msp.add_lwpolyline([(0, 0), (40, 0), (40, 40), (0, 40)], close=True,
                               dxfattribs={"layer": "KOLON"})
    else:
        e = msp.add_hatch(color=1, dxfattribs={"layer": "TARAMA"})
        e.paths.add_polyline_path([(1000, 0), (1040, 0), (1040, 40), (1000, 40)], is_closed=True)
    _sifir_ekstruzyon(e, ham)
    yol = ham.kaydet(doc, tmp_path / "girdi.dxf")
    once = yol.read_bytes()
    rapor = _analiz(yol, tmp_path)
    assert yol.read_bytes() == once
    bulgu = [b for b in rapor.bulgular if b.kod == "GECERSIZ_EKSTRUZYON_ONARILDI"]
    assert len(bulgu) == 1 and bulgu[0].detay["handle"] == [e.dxf.handle]


def test_d2_gecerli_ekstruzyona_dokunulmaz(tmp_path):
    from pafta.dxf_onfiltre import dxf_oku
    doc = _yeni()
    msp = doc.modelspace()
    ayna = msp.add_circle((10, 10), 5, dxfattribs={"layer": "KOLON"})
    ayna.dxf.extrusion = (0, 0, -1)
    msp.add_line((0, 0), (1, 1))
    yol = tmp_path / "g.dxf"
    doc.saveas(yol)
    okunan = dxf_oku(yol)
    assert okunan._sca_onarilan_ekstruzyon == []
    assert tuple(okunan.entitydb[ayna.dxf.handle].dxf.extrusion) == (0, 0, -1)


@pytest.mark.parametrize("durum", ["kiris_ucu_eksi_sonsuz", "kiris_ucu_nan", "daire_merkezi_sonsuz"])
def test_d3_sonlu_olmayan_koordinat_yuvarlak_kolon_aramasini_cokertmez(tmp_path, durum):
    """D3: math.floor of an inf/nan coordinate in kiris_dayanakli_daireler.
    One non-finite LINE end makes the sheet extents non-finite, so no region
    builder drops it before the column pass."""
    ham = _Ham()
    doc = _yeni()
    msp = doc.modelspace()
    if durum == "daire_merkezi_sonsuz":
        msp.add_circle((ham("inf"), 0), 20.0, dxfattribs={"layer": "YUVARLAK"})
        msp.add_line((0, 0), (500, 0), dxfattribs={"layer": "KIRIS"})
        msp.add_line((0, ham("nan")), (100, 0), dxfattribs={"layer": "YAZI"})
    else:
        deger = "-inf" if durum == "kiris_ucu_eksi_sonsuz" else "nan"
        msp.add_circle((0, 0), 20.0, dxfattribs={"layer": "YUVARLAK"})
        msp.add_line((0, ham(deger)), (500, 0), dxfattribs={"layer": "KIRIS"})
    yol = ham.kaydet(doc, tmp_path / "girdi.dxf")
    rapor = _analiz(yol, tmp_path)
    assert "KOLON_KIRIS_DAYANAKLI_DAIRE" not in {b.kod for b in rapor.bulgular}



@pytest.mark.parametrize("icerik", [
    b"AutoCAD Binary DXF\r\n\x1a\x00" + bytes.fromhex("4f1b1873115a4c46450b"),
    b"AutoCAD Binary DXF\r\n\x1a\x00" + bytes(range(10)),
    b"  0\nSECTION\n  2\nHEADER\n  9\n$ACADVER\n  1\nAC1024\n",
], ids=["ikili_struct", "ikili_altbolum", "ascii_kesik_baslik"])
def test_d9_bozuk_dxf_denetimli_okuma_hatasi_verir(tmp_path, icerik):
    """D9: truncated/garbled DXF escaped as struct.error, StopIteration or a
    bare ValueError instead of the damaged-file error CLI and GUI handle."""
    yol = tmp_path / "bozuk.dxf"
    yol.write_bytes(icerik)
    with pytest.raises(ezdxf.DXFStructureError):
        with KatPaftasi(yol, birim_zorla="cm", kapsam_onayli=True):
            pass
    assert yol.read_bytes() == icerik
