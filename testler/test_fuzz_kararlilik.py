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
