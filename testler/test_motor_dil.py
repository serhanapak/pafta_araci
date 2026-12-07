"""Engine message language: catalogue completeness, placeholders, terminology.

The engine's Turkish text is canonical; ``pafta/dil_en.py`` must translate
every wrapped message with the same placeholders and the fixed technical
terms of ``docs/terim_sozlugu.md``.
"""
import ast
import os
import re
import string
import subprocess
import sys
from pathlib import Path

import pytest

from pafta import dil
from pafta.dil_en import EN

KOK = Path(__file__).resolve().parents[1]

# Turkish term in the source text -> required English term in its translation.
TERIMLER = {
    r"\bkolon": "column",
    r"\bperde": "wall",
    r"\bkiri[şs]": "beam",
    r"\baks\b|\baks[ıi]|\baks[ln]": "grid",
    r"\betiket": "label",
    r"\bkatman": "layer",
    r"\bölçe[kğ]": "scale",
    r"\bkalibrasyon": "calibration",
    r"\bbirim": "unit",
    r"\bkesit": "section",
}
# Code identifiers kept verbatim inside messages.
TANIMLAYICILAR = ("KalibrasyonReferansi", "KalibrasyonSonucu", "kalibrasyon_sonucu")


def _sarili_metinler():
    metinler = set()
    for yol in sorted((KOK / "pafta").glob("*.py")):
        if yol.name in ("dil.py", "dil_en.py"):
            continue
        for node in ast.walk(ast.parse(yol.read_text(encoding="utf-8"))):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                    and node.func.id in ("_m", "_mf") and node.args):
                ilk = node.args[0]
                assert isinstance(ilk, ast.Constant) and isinstance(ilk.value, str), (
                    f"{yol.name}:{node.lineno}: _m/_mf needs a literal message")
                metinler.add(ilk.value)
    return metinler


def _yer_tutucular(metin):
    return sorted((ad, donusum, bicim) for _, ad, bicim, donusum
                  in string.Formatter().parse(metin) if ad is not None)


def test_every_wrapped_engine_message_has_an_english_entry():
    metinler = _sarili_metinler()
    assert len(metinler) > 300
    assert sorted(metinler - set(EN)) == []
    assert sorted(set(EN) - metinler) == [], "stale catalogue entries"


@pytest.mark.parametrize("kaynak", sorted(EN))
def test_translation_keeps_placeholders(kaynak):
    assert _yer_tutucular(EN[kaynak]) == _yer_tutucular(kaynak)


def test_fixed_technical_terms_are_used():
    eksik = []
    for kaynak, ceviri in EN.items():
        temiz = kaynak
        for ad in TANIMLAYICILAR:
            temiz = temiz.replace(ad, "")
        for desen, terim in TERIMLER.items():
            if re.search(desen, temiz, re.I) and terim not in ceviri.lower():
                eksik.append((terim, kaynak))
    assert eksik == []


def test_english_text_has_no_untranslated_turkish():
    kalan = [c for c in EN.values()
             if re.search(r"[çğıöşüÇĞİÖŞÜ]", c.replace("(hatıl)", ""))]
    assert kalan == []


def test_default_engine_language_is_turkish():
    assert dil.MOTOR_DILI == "tr"
    kaynak = "{0} kiriş ucu kolon merkezine bağlanmadı"
    assert kaynak in EN and dil._m(kaynak) == kaynak


def test_switching_language_translates_and_fills_templates():
    try:
        dil.dil_ayarla("en")
        assert dil._mf("{0} kiriş ucu kolon merkezine bağlanmadı", 3) == (
            "3 beam ends were not connected to a column centre")
        assert dil._m("henüz çevrilmemiş bir ileti") == "henüz çevrilmemiş bir ileti"
    finally:
        dil.dil_ayarla("tr")
    with pytest.raises(ValueError):
        dil.dil_ayarla("xx")


def test_environment_selects_english_before_import():
    kod = ("from pafta.perde import tam_alti_gerekcesi; print(tam_alti_gerekcesi())")
    env = dict(os.environ, SCA_MOTOR_DILI="en", PYTHONDONTWRITEBYTECODE="1")
    cikti = subprocess.run([sys.executable, "-c", kod], cwd=KOK, env=env,
                           capture_output=True, text=True, check=True).stdout
    assert "at least six" in cikti and "TBDY 2018 7.6.1.2" in cikti


# Other engine languages: same coverage and placeholder rules as English.
# Core terms per language (lower-case stems; inflected forms allowed).
DIGER_TERIMLER = {
    "de": {r"\bkolon": ("stütze",), r"\bperde": ("wand", "wänd"),
           r"\bkiri[şs]": ("balken",), r"\bkatman": ("layer", "ebene")},
    "fr": {r"\bkolon": ("poteau",), r"\bperde": ("voile",),
           r"\bkiri[şs]": ("poutre",), r"\bkatman": ("calque",)},
    "it": {r"\bkolon": ("pilastr",), r"\bperde": ("paret",),
           r"\bkiri[şs]": ("trav",), r"\bkatman": ("layer",)},
    "es": {r"\bkolon": ("pilar",), r"\bperde": ("muro",),
           r"\bkiri[şs]": ("viga",), r"\bkatman": ("capa",)},
    "sv": {r"\bkolon": ("pelare", "pelar"), r"\bperde": ("vägg",),
           r"\bkiri[şs]": ("balk",), r"\bkatman": ("lager", "lagr")},
}


@pytest.mark.parametrize("kod", sorted(DIGER_TERIMLER))
def test_other_engine_catalogues_are_complete(kod):
    assert kod in dil.DILLER
    kat = dil.katalog(kod)
    assert set(kat) == set(EN)
    hatali = [k for k, v in kat.items()
              if _yer_tutucular(v) != _yer_tutucular(k)
              or v[:1].isspace() != k[:1].isspace()]
    assert hatali == []


@pytest.mark.parametrize("kod", sorted(DIGER_TERIMLER))
def test_other_engine_catalogues_use_fixed_terms(kod):
    eksik = []
    for kaynak, ceviri in dil.katalog(kod).items():
        temiz = kaynak
        for ad in TANIMLAYICILAR:
            temiz = temiz.replace(ad, "")
        for desen, terimler in DIGER_TERIMLER[kod].items():
            if re.search(desen, temiz, re.I) and not any(
                    t in ceviri.lower() for t in terimler):
                eksik.append((desen, kaynak))
    assert eksik == []


@pytest.mark.parametrize("kod", sorted(DIGER_TERIMLER))
def test_other_engine_catalogues_have_no_turkish_left(kod):
    kalan = [c for c in dil.katalog(kod).values()
             if re.search(r"[ğıışŞĞİ]", c.replace("(hatıl)", ""))]
    assert kalan == []


def test_switching_to_other_languages_translates():
    beklenen = {"de": "Balken", "fr": "poutre", "it": "trave",
                "es": "viga", "sv": "balk"}
    try:
        for kod, terim in beklenen.items():
            dil.dil_ayarla(kod)
            assert terim in dil._mf("{0} kiriş ucu kolon merkezine bağlanmadı", 3)
    finally:
        dil.dil_ayarla("tr")


def test_language_context_is_per_thread_and_restored():
    import threading

    from pafta.dil import _m, dil_baglami, etkin_dil

    kaynak = "Dosya işlenirken kritik hata oluştu."
    sonuc = {}

    def calis(dil):
        with dil_baglami(dil):
            sonuc[dil] = _m(kaynak)

    onceki = etkin_dil()
    isler = [threading.Thread(target=calis, args=(d,)) for d in ("en", "sv", "tr")]
    for i in isler:
        i.start()
    for i in isler:
        i.join()
    assert sonuc["tr"] == kaynak
    assert sonuc["en"] == EN[kaynak]
    assert sonuc["sv"] not in (kaynak, "") and sonuc["sv"] != sonuc["en"]
    assert etkin_dil() == onceki


def test_error_code_messages_follow_the_active_language():
    from pafta.dil import dil_baglami
    from pafta.hata import HataKodu

    with dil_baglami("en"):
        ingilizce = HataKodu.DOSYA_BASARISIZ[2]
    with dil_baglami("tr"):
        turkce = HataKodu.DOSYA_BASARISIZ[2]
    assert turkce == "Dosya işlenirken kritik hata oluştu."
    assert ingilizce == EN[turkce]


@pytest.mark.parametrize("dil,tbdy,eurocode", [
    ("tr", "TBDY", "EN 1998-1"),
    ("en", "Turkish Building Earthquake Code", "Eurocode 8"),
    ("sv", "Turkiets jordbävningsföreskrifter", "Eurokod 8"),
    ("it", "Normativa sismica turca", "Eurocodice 8"),
    ("es", "Reglamento sísmico turco", "Eurocódigo 8"),
])
def test_code_names_are_explained_in_each_language(dil, tbdy, eurocode):
    from pafta.dil import dil_baglami
    from pafta.yonetmelik import EN_1998_1, TBDY_2018

    with dil_baglami(dil):
        assert tbdy in TBDY_2018.gorunen_ad()
        assert eurocode in EN_1998_1.gorunen_ad()
