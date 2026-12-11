"""Axis reader: a cancellation raised while a nested block is read leaves the reader.

The reader records whatever goes wrong inside a nested reference as
``AKS_NESTED_INSERT_OKUNAMADI`` and reads on. Cancellation is not such an
error: it must end the read at once, on the walker path and on the reader's
own expansion alike. Every other exception keeps being recorded.
"""
import ezdxf
import pytest

from pafta import aks, blok_gezgini as bg
from pafta.aks import kaynak_akslari_oku
from pafta.birim import Ayar
from pafta.hata import AnalizIptalEdildi


class _KapaliGezgin:
    """``pafta.blok_gezgini`` with every walk refused: the reader's own expansion reads the references."""

    def __getattr__(self, ad):
        return getattr(bg, ad)

    def blok_yapraklari(self, *a, **k):
        raise RuntimeError("walker switched off")


def _cizim():
    """Three levels of blocks, every one with axis lines; more than one check interval of entities at the bottom."""
    doc = ezdxf.new("R2010")
    alt = doc.blocks.new("ALT")
    for i in range(140):
        alt.add_line((i * 500.0, 0), (i * 500.0, 3000), dxfattribs={"layer": "AKS"})
    orta = doc.blocks.new("ORTA")
    orta.add_line((-500, 0), (-500, 3000), dxfattribs={"layer": "AKS"})
    orta.add_blockref("ALT", (0, 0), dxfattribs={"layer": "AKS"})
    ust = doc.blocks.new("UST")
    ust.add_line((0, -500), (3000, -500), dxfattribs={"layer": "AKS"})
    ust.add_blockref("ORTA", (0, 0), dxfattribs={"layer": "AKS"})
    doc.modelspace().add_line((0, -900), (3000, -900), dxfattribs={"layer": "AKS"})
    doc.modelspace().add_blockref("UST", (0, 0), dxfattribs={"layer": "AKS"})
    return doc


def _oku(doc, iptal):
    return kaynak_akslari_oku(doc, doc.modelspace(), ["AKS"], Ayar.olustur("cm"), iptal_kontrol=iptal)


def _sayan(sayac):
    def iptal():
        sayac[0] += 1
        return False
    return iptal


def _iptal_eden(sira, bicim):
    """A cancel callback that asks for cancellation at its ``sira``-th call (by answer or by raising)."""
    kalan = [sira]

    def iptal():
        kalan[0] -= 1
        if kalan[0] != 0:
            return False
        if bicim == "yukseltir":
            raise AnalizIptalEdildi("cancelled by the caller")
        return True
    return iptal


@pytest.mark.parametrize("yol", ["gezgin", "kendi_acilimi"])
@pytest.mark.parametrize("bicim", ["yanit", "yukseltir"])
def test_iptal_her_denetim_noktasinda_okuyucudan_cikar(monkeypatch, yol, bicim):
    if yol == "kendi_acilimi":
        monkeypatch.setattr(aks, "_bg", _KapaliGezgin())
    doc = _cizim()
    sayac = [0]
    tam = _oku(doc, _sayan(sayac))
    assert tam.dusey_aks_sayisi == 141 and tam.yatay_aks_sayisi == 2
    assert not [b for b in tam.bulgular if b.kod == "AKS_NESTED_INSERT_OKUNAMADI"]
    # model space, the top-level loop and the blocks below it are all asked
    assert sayac[0] >= (5 if yol == "kendi_acilimi" else 4)
    for sira in range(1, sayac[0] + 1):
        with pytest.raises(AnalizIptalEdildi):
            _oku(doc, _iptal_eden(sira, bicim))


def test_ic_blok_okunurken_gelen_iptal_bulguya_donusmez(monkeypatch):
    """The reader's own expansion, cancel asked exactly when the nested block's first entity is reached."""
    monkeypatch.setattr(aks, "_bg", _KapaliGezgin())
    doc = _cizim()
    # calls: model space (1), top-level loop (2), UST (3), ORTA (4), ALT (5, 6)
    for sira in (4, 5, 6):
        with pytest.raises(AnalizIptalEdildi):
            _oku(doc, _iptal_eden(sira, "yanit"))


@pytest.mark.parametrize("yol", ["gezgin", "kendi_acilimi"])
def test_iptal_disindaki_hata_bulgu_olarak_kalir(monkeypatch, yol):
    """An unusable nested reference is still recorded and the rest is read."""
    if yol == "kendi_acilimi":
        monkeypatch.setattr(aks, "_bg", _KapaliGezgin())
    doc = _cizim()
    ic = next(e for e in doc.blocks.get("ORTA") if e.dxftype() == "INSERT")
    ic.dxf.__dict__["xscale"] = 1e-20
    sonuc = _oku(doc, lambda: False)
    assert [b.handle for b in sonuc.bulgular if b.kod == "AKS_NESTED_INSERT_OKUNAMADI"] == [ic.dxf.handle]
    assert sonuc.dusey_aks_sayisi == 1 and sonuc.yatay_aks_sayisi == 2


def test_iptal_denetiminin_kendi_hatasi_bugunku_gibi_kaydedilir(monkeypatch):
    """A callback failing with something that is not a cancellation, inside a nested block: recorded as before."""
    monkeypatch.setattr(aks, "_bg", _KapaliGezgin())
    doc = _cizim()
    kalan = [4]

    def bozuk():
        kalan[0] -= 1
        if kalan[0] == 0:
            raise RuntimeError("callback broke")
        return False

    sonuc = _oku(doc, bozuk)
    kayit = [b for b in sonuc.bulgular if b.kod == "AKS_NESTED_INSERT_OKUNAMADI"]
    assert len(kayit) == 1 and kayit[0].detay["hata_turu"] == "RuntimeError"
