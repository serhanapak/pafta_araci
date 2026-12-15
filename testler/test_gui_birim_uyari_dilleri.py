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
