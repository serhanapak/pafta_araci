"""Design-code profiles: TBDY 2018 (default) and EN 1998-1:2004 (experimental).

Thresholds come from the published clause texts:
TBDY 2018 7.6.1.2 (wall: long side at least six times the thickness),
7.3.1.1 (high ductility column: 300 mm, circular 350 mm);
EN 1998-1:2004 5.1.2 (wall: length to thickness ratio greater than 4),
5.5.1.2.2(1)P (DCH primary seismic column: not less than 250 mm).
"""
import threading

import ezdxf
import pytest

from pafta import yonetmelik
from pafta.birim import Ayar
from pafta.kat import KatPaftasi
from pafta.perde import perde_orani_sinifla, perde_orani_tam_alti


def test_profil_secimi_ve_hatali_kod():
    assert yonetmelik.profil_al(None) is yonetmelik.TBDY_2018
    assert yonetmelik.profil_al("en1998-1") is yonetmelik.EN_1998_1
    assert yonetmelik.profil_al(" TBDY2018 ") is yonetmelik.TBDY_2018
    with pytest.raises(ValueError):
        yonetmelik.profil_al("ACI318")
    with pytest.raises(ValueError):
        KatPaftasi("yok.dxf", yonetmelik="ACI318")


@pytest.mark.parametrize(("kisa", "uzun", "tbdy", "ec8"), [
    (25, 150, "PERDE_ADAYI", "PERDE_ADAYI"),   # 6: TBDY "en az altı"
    (25, 149.9, None, "PERDE_ADAYI"),          # 5.996
    (25, 125, None, "PERDE_ADAYI"),            # 5
    (25, 100.1, None, "PERDE_ADAYI"),          # 4.004 > 4 + band
    (25, 100.02, None, None),                  # 4.0008: rounding of exactly 4
    (25, 100, None, None),                     # 4: EN "greater than 4"
    (30, 100, None, None),                     # 3.33
])
def test_perde_tanimi_profile_gore(kisa, uzun, tbdy, ec8):
    assert perde_orani_sinifla(kisa, uzun) == tbdy
    with yonetmelik.etkin("EN1998-1"):
        assert perde_orani_sinifla(kisa, uzun) == ec8
        assert perde_orani_tam_alti(kisa, uzun) is False
    assert yonetmelik.aktif() is yonetmelik.TBDY_2018


def test_profil_baska_is_parcacigina_sizmaz():
    gorulen = []
    with yonetmelik.etkin("EN1998-1"):
        t = threading.Thread(target=lambda: gorulen.append(yonetmelik.aktif().kod))
        t.start(); t.join()
    assert gorulen == ["TBDY2018"]


def test_ayar_esikleri_profilden_gelir():
    tbdy = Ayar.olustur("cm")
    ec8 = Ayar.olustur("cm", yonetmelik="EN1998-1")
    assert (tbdy.kolon_min_dikdortgen, tbdy.kolon_min_dairesel, tbdy.perde_min_oran) == (30.0, 35.0, 6.0)
    assert (ec8.kolon_min_dikdortgen, ec8.kolon_min_dairesel, ec8.perde_min_oran) == (25.0, 25.0, 4.0)
    assert ec8.yonetmelik is yonetmelik.EN_1998_1
    mm = Ayar.olustur("mm", yonetmelik="EN1998-1")
    assert mm.kolon_min_dikdortgen == pytest.approx(250.0)


def _bilinen_cm_kalibrasyonu():
    # Physical prescreens need an explicitly known scale (as in
    # test_perde_ve_kurallar.py), not a unit forced on three columns.
    from pafta.kalibrasyon import KalibrasyonReferansi, kalibrasyon_hesapla
    return kalibrasyon_hesapla([
        KalibrasyonReferansi((0, 0), (600, 0), 600, "cm", "synthetic horizontal reference",
                             kaynak_turu="BAGIMSIZ_FIZIKSEL", fiziksel_olarak_dogrulandigi_beyan_edildi=True),
        KalibrasyonReferansi((0, 0), (0, 400), 400, "cm", "synthetic vertical reference",
                             kaynak_turu="BAGIMSIZ_FIZIKSEL", fiziksel_olarak_dogrulandigi_beyan_edildi=True),
    ], "cm")


def _pafta(tmp_path):
    doc = ezdxf.new(); doc.header["$INSUNITS"] = 5; doc.layers.add("KOLON")
    for x, w, h in [(0, 27, 27), (200, 22, 22), (400, 25, 125)]:
        doc.modelspace().add_lwpolyline([(x, 0), (x + w, 0), (x + w, h), (x, h)], close=True,
                                         dxfattribs={"layer": "KOLON"})
    path = tmp_path / "in.dxf"; doc.saveas(path)
    return path


def _sonuc(tmp_path, profil):
    rapor = KatPaftasi(_pafta(tmp_path), kalibrasyon_sonucu=_bilinen_cm_kalibrasyonu(), kapsam_onayli=True,
                       yonetmelik=profil).temizle(tmp_path / f"out_{profil}.dxf")
    siniflar = [e["sinif"] for e in rapor.dikey_elemanlar]
    min_kesit = sorted(round(b.konum[0]) for b in rapor.bulgular if b.kod == "KOLON_MIN_KESIT")
    atiflar = {b.detay["yonetmelik_referansi"] for b in rapor.bulgular if b.kod == "KOLON_MIN_KESIT"}
    return rapor, siniflar, min_kesit, atiflar


def test_uctan_uca_tbdy_varsayilan(tmp_path):
    rapor, siniflar, min_kesit, atiflar = _sonuc(tmp_path, None)
    assert rapor.yonetmelik_profili == "TBDY2018"
    assert siniflar == ["KOLON", "KOLON", "BELIRSIZ"]      # 25/125 = 5 < 6
    assert min_kesit == [14, 211, 412]                       # short sides 27, 22, 25 < 300 mm
    assert atiflar == {"TBDY 2018 7.3.1.1"}
    assert "yönetmelik profili" not in rapor.konsol_raporu()


def test_uctan_uca_en_1998_1(tmp_path):
    rapor, siniflar, min_kesit, atiflar = _sonuc(tmp_path, "EN1998-1")
    assert rapor.yonetmelik_profili == "EN1998-1"
    assert rapor.to_dict()["yonetmelik_profili"] == "EN1998-1"
    assert siniflar == ["KOLON", "KOLON", "PERDE_ADAYI"]   # 25/125 = 5 > 4
    perde = [e for e in rapor.dikey_elemanlar if e["sinif"] == "PERDE_ADAYI"][0]
    assert "4'ten büyük (EN 1998-1:2004 5.1.2)" in perde["gerekce"]
    assert min_kesit == [211]                                # only 22 < 250 mm (25 is not below)
    assert atiflar == {"EN 1998-1:2004 5.5.1.2.2"}
    assert "yönetmelik profili : EN1998-1 (deneysel" in rapor.konsol_raporu()
    assert yonetmelik.aktif() is yonetmelik.TBDY_2018


def test_arayuz_profil_secimi_kaydedilir_ve_analize_gecer(tmp_path, monkeypatch):
    import os
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    monkeypatch.setenv("SCA_AYAR_DOSYASI", str(tmp_path / "ayar.ini"))
    from PySide6.QtWidgets import QApplication
    from gui.app import AnalysisWorker, MainWindow
    app = QApplication.instance() or QApplication([])
    w = MainWindow(None)
    assert w._design_code == "TBDY2018"
    assert w.design_code_actions["TBDY2018"].isChecked()
    w._choose_design_code("EN1998-1")
    assert w.design_code_actions["EN1998-1"].isChecked()
    assert not w.design_code_actions["TBDY2018"].isChecked()
    w.close()
    yeni = MainWindow(None)            # remembered for the next session
    assert yeni._design_code == "EN1998-1"
    yeni.close()
    worker = AnalysisWorker("a.dxf", (0, 0, 1, 1), "cm", design_code="EN1998-1")
    assert worker.design_code == "EN1998-1"
    assert app is not None
