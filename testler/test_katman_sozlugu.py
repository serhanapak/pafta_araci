"""European structural layer vocabulary (docs/terim_sozlugu.md, "Katman adı sözlüğü")."""
import pytest

from pafta.katman import _katman_baglam, _siniflandir


@pytest.mark.parametrize(("ad", "beklenen"), [
    ("PILAR_RECT", ["KOLON"]),          # CYPECAD, Spain
    ("Pilares", ["KOLON"]),
    ("PILASTRI_CA", ["KOLON"]),
    ("Stützen", ["KOLON"]),
    ("POTEAUX", ["KOLON"]),
    ("VIGAS", ["KIRIS"]),
    ("TRAVI", ["KIRIS"]),
    ("Unterzüge", ["KIRIS"]),
    ("BALKEN", ["KIRIS"]),
    ("POUTRES", ["KIRIS"]),
    ("PANTALLAS", ["PERDE"]),
    ("SETTI", ["PERDE"]),
    ("VOILES", ["PERDE"]),
    ("Achsen", ["AKS"]),
    ("ASSI", ["AKS"]),
])
def test_avrupa_katman_adlari(ad, beklenen):
    assert _siniflandir(ad) == beklenen
    assert _katman_baglam(ad, beklenen) is None


@pytest.mark.parametrize("ad", ["MUROS", "AR-MUROS", "Wände", "PILARIN", "TRAVERTINO", "WANDERWEG", "ASSEMBLY", "BALKENDETAIL_X", "SETTORE"])
def test_parca_eslesmesi_yok(ad):
    # whole tokens only: no prefix matches
    assert _siniflandir(ad) == []


@pytest.mark.parametrize(("ad", "anahtar"), [
    ("PILASTRI SEZIONE", "SEZIONE"),
    ("Stützen Schnitt", "SCHNITT"),
    ("POTEAUX_COUPE", "COUPE"),
    ("VIGAS_ARMATURA", "ARMATURA"),
])
def test_gorunus_katmanlari_otomatik_secilmez(ad, anahtar):
    baglam = _katman_baglam(ad, _siniflandir(ad))
    assert baglam is not None and anahtar in baglam[1]
