"""Codex X3 (second audit, beta condition): the beam end-contact list searches only the carriers of
the column role. The report must say so in a stable code and in the explanation text, so that a
wall missing from the list is not read as "the beam does not touch a wall". The list itself is not
widened: wall-role outlines are reported in the separate field ``perde_kontur_temas_adaylari``
(roadmap X3 option b; testler/test_kiris_tasiyici_iki_yon.py)."""
import pytest

from pafta import dil
from testler.test_dogruluk_bulgular import _kiris_adayi, _perde, _tek_perde


def test_uc_kontur_listesi_kolon_kapsamini_bildirir(tmp_path):
    rapor, hs, yatay = _tek_perde(tmp_path, "lwpoly")
    duvar = _perde(rapor)
    destek = _kiris_adayi(rapor, yatay)["kanitlar"]["uc_destegi"]
    assert destek["kontur_temas_kapsami"] == "KOLON_ROLU"
    listede = {h for t in destek["kontur_temas_adaylari"] for h in t["carrier_source_handles"]}
    assert not set(hs) & listede                       # the wall end is not listed (scope, not "no contact")
    assert set(map(str, yatay)) in [set(map(str, b["kaynak_handleleri"])) for b in duvar["tasiyici_baglanti_kanitlari"]]
    metin = destek["kontur_temas_semantigi"]
    assert "yalnız kolon rolüne" in metin and "perdeye değmediği anlamına gelmez" in metin


@pytest.mark.parametrize("kod, parca", [("en", "does not mean that the beam end does not touch a wall"),
                                        ("de", "nicht, dass das Balkenende keine Wand berührt"),
                                        ("fr", "ne touche pas un voile"), ("it", "non tocchi una parete"),
                                        ("es", "no toque un muro"), ("sv", "inte når en vägg")])
def test_kapsam_metni_yedi_dilde(kod, parca):
    anahtar = next(k for k in dil.katalog(kod) if "perdeye değmediği anlamına gelmez" in k)
    assert parca in dil.katalog(kod)[anahtar] and "Kaynak kapalı" in anahtar
