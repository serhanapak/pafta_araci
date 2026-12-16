"""The unit banner colour does not depend on the interface language (Beta 3 language audit).

The engine's clean-result sentence "Ölçek çelişkisi saptanmadı; ..." names a conflict only to
deny it. In English ("conflict") and Spanish ("conflicto") its words turned a clean result
orange; in the five other languages they did not. Every engine translation is now removed
before the word test, and a real conflict still warns."""
import importlib

import pytest

from gui.bicim import _UNIT_WARNING_TOKENS, _unit_text_folded

TEMIZ = "Ölçek çelişkisi saptanmadı; boyut bulguları koşullu ön taramadır, fiziksel eleman sınıfı veya yönetmelik uygunluğu doğrulamaz."


def _ceviri(dil):
    if dil == "tr":
        return TEMIZ
    modul = importlib.import_module(f"pafta.dil_{dil}")
    return getattr(modul, dil.upper())[TEMIZ]


def _uyari_mi(metin):
    return any(token in _unit_text_folded(metin) for token in _UNIT_WARNING_TOKENS)


@pytest.mark.parametrize("dil", ["tr", "en", "de", "fr", "it", "es", "sv"])
def test_temiz_sonuc_cumlesi_hicbir_dilde_uyari_degil(dil):
    metin = f"UNIT: cm · OTOMATIK · DXF $INSUNITS=5 (cm); physical prescreen: x ({_ceviri(dil)})"
    assert not _uyari_mi(metin), dil


@pytest.mark.parametrize("metin", [
    "UNIT: cm · user choice · conflict · DXF $INSUNITS=4 (mm)",
    "BİRİM: cm · Kullanıcı seçimi · başlık ile çelişiyor",
    "UNIT AMBIGUOUS · automatic unit selection stopped",
])
def test_gercek_celiski_hala_uyari(metin):
    assert _uyari_mi(metin)


def test_cumle_kaldirilinca_ayni_metindeki_gercek_celiski_kalir():
    metin = f"{_ceviri('en')} The selected analysis unit conflicts with the DXF header."
    assert _uyari_mi(metin)


@pytest.mark.parametrize("dil, beklenen", [("en", "9,990"), ("tr", "9 990"), ("de", "9 990"),
                                           ("fr", "12 345 678"), ("sv", "1 000")])
def test_sayi_gruplari_dilin_ondalik_isaretiyle_karismaz(monkeypatch, dil, beklenen):
    """"9,990" reads as nine point nine nine in Turkish: counts group with a no-break space."""
    from gui import dil as arayuz_dili
    from gui.bicim import _format_count
    monkeypatch.setattr(arayuz_dili, "DIL", dil)
    deger = {"9,990": 9990, "9 990": 9990, "12 345 678": 12345678, "1 000": 1000}[beklenen]
    assert _format_count(deger) == beklenen


def test_katalog_sablonlarinda_binlik_virgul_bicimi_kalmadi():
    from pathlib import Path
    kok = Path(__file__).resolve().parents[1] / "gui"
    # Only gui.bicim._format_count groups digits; the catalogs and the window must not.
    for yol in [*kok.glob("dil*.py"), kok / "app.py"]:
        assert ":,}" not in yol.read_text(encoding="utf-8"), yol.name
