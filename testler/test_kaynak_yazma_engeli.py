"""Analysis APIs must reject every alias of the source before writing."""
import hashlib
import os

import ezdxf
import pytest

from pafta.kat import KatPaftasi


@pytest.mark.parametrize("islem", ["temizle", "aks_uret", "hatalari_isaretle"])
@pytest.mark.parametrize("kapsam", ["tam", "bolge", "blok"])
@pytest.mark.parametrize("takma_ad", ["ayni", "symlink", "hardlink", "buyuk_harf"])
def test_kaynak_ve_takma_adlari_yazilmaz(tmp_path, islem, kapsam, takma_ad):
    kaynak = tmp_path / "source.dxf"
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 5
    hedef = doc.blocks.new("PLAN") if kapsam == "blok" else doc.modelspace()
    for x in (0, 500):
        for y in (0, 500):
            hedef.add_lwpolyline([(x, y), (x + 30, y), (x + 30, y + 60), (x, y + 60)],
                                close=True, dxfattribs={"layer": "KOLON"})
    if kapsam == "blok":
        doc.modelspace().add_blockref("PLAN", (0, 0))
    doc.saveas(kaynak)
    cikis = kaynak
    if takma_ad in ("symlink", "hardlink"):
        cikis = tmp_path / "alias.dxf"
        try:
            if takma_ad == "symlink":
                cikis.symlink_to(kaynak)
            else:
                os.link(kaynak, cikis)
        except OSError as exc:
            pytest.skip(f"File links unavailable: {exc}")
    elif takma_ad == "buyuk_harf":
        cikis = kaynak.with_name("SOURCE.DXF")
        if not cikis.exists() or not os.path.samefile(kaynak, cikis):
            pytest.skip("Case-sensitive filesystem: this is a separate path")

    once = hashlib.sha256(kaynak.read_bytes()).digest()
    secenekler = {"birim_zorla": "cm"}
    if kapsam == "bolge":
        secenekler["analiz_bolgesi"] = (-10, -10, 600, 600)
    with KatPaftasi(kaynak, **secenekler) as pafta:
        if kapsam == "blok":
            assert pafta.tasiyici_duzlestirildi
        with pytest.raises(ValueError, match="kaynak|Kaynak"):
            getattr(pafta, islem)(cikis)

    assert hashlib.sha256(kaynak.read_bytes()).digest() == once
    assert os.path.samefile(kaynak, cikis)
    assert not list(tmp_path.glob("*.bak*"))
    assert not list(tmp_path.glob(".tmp_pafta_*"))
