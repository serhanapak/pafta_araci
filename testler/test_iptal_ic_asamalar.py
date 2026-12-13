"""Cancellation inside the long inner stages of an analysis.

The stage boundaries were already polled; these tests pin the polls inside
the stages that ran for seconds without one on a large sheet: the beam
label association (three passes), the shared-axis candidates and, through a
whole analysis, the largest gap between two polls in poll counts.
"""
import ezdxf
import pytest

from pafta.birim import Ayar, OlcekModeli
from pafta.hata import AnalizIptalEdildi
from pafta.kat import KatPaftasi
from pafta.kiris import _kaynak_etiket_eslesmeleri, _ortak_aks_siniri_adaylari


def _etiketli_kirisler(adet):
    doc = ezdxf.new()
    msp = doc.modelspace()
    adaylar = []
    for i in range(adet):
        y = i * 400.0
        cizgiler = [msp.add_line((0, y + d), (1000, y + d), dxfattribs={"layer": "BEAM"}) for d in (0.0, 30.0)]
        adaylar.append({"guven": "GEOMETRIK", "kaynak_handle": [c.dxf.handle for c in cizgiler],
                        "geometri": ((0, y + 15.0), (1000, y + 15.0)), "kanitlar": {"kaynak_etiket": {}}})
        msp.add_text(f"K{i + 1} (30/60)", dxfattribs={"insert": (500, y + 10), "height": 5, "layer": "BEAM"})
    return doc, adaylar


def _eslestir(doc, adaylar, iptal):
    _kaynak_etiket_eslesmeleri(adaylar, doc, ["BEAM"], (-100, -100, 3000, 400.0 * len(adaylar)), analysis_unit="cm",
                               olcek_modeli=OlcekModeli("cm"), geometric_tolerance=0.01, iptal_kontrol=iptal)


def test_etiket_eslestirme_her_adayda_yoklar():
    doc, adaylar = _etiketli_kirisler(6)
    yoklama = []
    _eslestir(doc, adaylar, lambda: yoklama.append(1) and False)
    assert len(yoklama) >= 3 * 6  # two candidate passes and one label pass


@pytest.mark.parametrize("kacinci", [1, 4, 8, 14])
def test_etiket_eslestirme_her_gecisinde_iptal_edilebilir(kacinci):
    doc, adaylar = _etiketli_kirisler(6)
    yoklama = []

    def iptal():
        yoklama.append(1)
        return len(yoklama) >= kacinci

    with pytest.raises(AnalizIptalEdildi):
        _eslestir(doc, adaylar, iptal)
    assert len(yoklama) == kacinci


def test_iptalsiz_eslestirme_ayni_sonucu_verir():
    doc, adaylar = _etiketli_kirisler(5)
    doc2, adaylar2 = _etiketli_kirisler(5)
    _eslestir(doc, adaylar, None)
    _eslestir(doc2, adaylar2, lambda: False)
    assert adaylar == adaylar2


def test_ortak_aks_adaylari_iptali_yoklar():
    doc = ezdxf.new()
    msp = doc.modelspace()
    kiris = msp.add_line((0, 0), (600, 0), dxfattribs={"layer": "BEAMS"})
    eski = {"geometri": ((0, 0), (600, 0)), "kaynak_handle": [kiris.dxf.handle], "guven": "BELIRSIZ"}
    with pytest.raises(AnalizIptalEdildi):
        _ortak_aks_siniri_adaylari([eski], [], doc, {"BEAMS"}, {"GRIDS"}, (-2000, -2000, 2000, 2000),
                                    Ayar.olustur("cm", OlcekModeli("cm")), [object()], iptal_kontrol=lambda: True)


def _plan(tmp_path):
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 5
    msp = doc.modelspace()
    for i in range(4):
        for j in range(3):
            x, y = i * 500.0, j * 400.0
            msp.add_lwpolyline([(x - 20, y - 20), (x + 20, y - 20), (x + 20, y + 20), (x - 20, y + 20)],
                               close=True, dxfattribs={"layer": "KOLON"})
    for j in range(3):
        for i in range(3):
            x0, x1, y = i * 500.0 + 20, (i + 1) * 500.0 - 20, j * 400.0
            for d in (-12.5, 12.5):
                msp.add_line((x0, y + d), (x1, y + d), dxfattribs={"layer": "KIRIS"})
            msp.add_text(f"K{j * 3 + i + 1} (25/50)", dxfattribs={"insert": ((x0 + x1) / 2, y + 15), "height": 8,
                                                                 "layer": "KIRIS"})
    yol = tmp_path / "plan.dxf"
    doc.saveas(yol)
    return yol


def test_tam_analizde_her_yoklama_noktasinda_iptal_edilebilir(tmp_path):
    """Cancel at the n-th poll for every n: the analysis must stop there, with
    the cancellation exception and nothing else, and leave the source as is."""
    yol = _plan(tmp_path)
    once = yol.read_bytes()
    sayac = []
    with KatPaftasi(str(yol), birim_zorla="cm", kapsam_onayli=True,
                    iptal_kontrol=lambda: sayac.append(1) and False) as pafta:
        rapor = pafta.temizle(tmp_path / "tam.dxf")
    toplam = len(sayac)
    assert rapor.kolon_sayisi == 12 and toplam >= 20
    adim = max(1, toplam // 40)
    for hedef in range(1, toplam + 1, adim):
        gorulen = []

        def iptal():
            gorulen.append(1)
            return len(gorulen) >= hedef

        with pytest.raises(AnalizIptalEdildi):
            with KatPaftasi(str(yol), birim_zorla="cm", kapsam_onayli=True, iptal_kontrol=iptal) as pafta:
                pafta.temizle(tmp_path / f"iptal_{hedef}.dxf")
        assert len(gorulen) == hedef
        assert not (tmp_path / f"iptal_{hedef}.dxf").exists()
    assert yol.read_bytes() == once
