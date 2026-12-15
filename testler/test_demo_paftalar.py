"""Demo plans (ornek_pafta/demo): the engine finds the known elements.

The plans are generated, so this is a consistency/regression check across
four drafting conventions (TR, IT, ES, SV), not an accuracy measurement.
"""
import importlib.util
from pathlib import Path

import pytest

KOK = Path(__file__).resolve().parents[1]


def _uretici():
    spec = importlib.util.spec_from_file_location("demo_uret", KOK / "ornek_pafta" / "demo" / "uret.py")
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


def _analiz(yol, yonetmelik, tmp_path):
    from pafta.kat import KatPaftasi

    with KatPaftasi(str(yol), kapsam_onayli=True, yonetmelik=yonetmelik) as p:
        rapor = p.temizle(str(tmp_path / "o.dxf"))
    return rapor


@pytest.mark.parametrize("kod", ["TR", "IT", "ES", "SV"])
def test_demo_columns_and_beams_in_every_convention(kod, tmp_path):
    uret = _uretici()
    gt = uret.pafta(kod, tmp_path)
    rapor = _analiz(tmp_path / gt["dosya"], "TBDY2018" if kod == "TR" else "EN1998-1", tmp_path)
    sinif = rapor.dikey_sinif_sayilari
    assert rapor.birim_secim_kaynagi == "OTOMATIK_GEOMETRI"
    assert sinif["KOLON"] == gt["kolon"]
    assert sinif.get("BELIRSIZ", 0) == 0
    assert rapor.guvenilir_kiris_sayisi == gt["kiris"]
    assert rapor.belirsiz_kiris_sayisi == 0


@pytest.mark.parametrize("kod", ["TR", "IT", "ES", "SV"])
def test_demo_walls(kod, tmp_path):
    uret = _uretici()
    gt = uret.pafta(kod, tmp_path)
    rapor = _analiz(tmp_path / gt["dosya"], "TBDY2018" if kod == "TR" else "EN1998-1", tmp_path)
    assert rapor.dikey_sinif_sayilari.get("PERDE_ADAYI", 0) == gt["perde"]


_UYUM = {"SAYISAL_TAM_UYUM", "YAZIM_HASSASIYETINDE_BELIRSIZ"}


@pytest.mark.parametrize("kod", ["TR", "IT", "ES", "SV"])
def test_demo_beam_labels_and_section_notes_match(kod, tmp_path):
    """Every beam label is tied to its beam and its section note agrees.

    IT/ES/SV families (T, V, B) are read under the EN 1998-1 profile only;
    Swedish notes are in millimetres ("300x600").
    """
    uret = _uretici()
    gt = uret.pafta(kod, tmp_path)
    rapor = _analiz(tmp_path / gt["dosya"], "TBDY2018" if kod == "TR" else "EN1998-1", tmp_path)
    adaylar = rapor.kiris_adaylari
    assert len(adaylar) == gt["kiris"]
    assert all(a["kanitlar"]["kaynak_etiket"]["durum"] == "KAYNAKTA_ESLESTI" for a in adaylar)
    assert all(a["kanitlar"]["kesit_notu"]["durum"] in _UYUM for a in adaylar)


@pytest.mark.parametrize("kod", ["IT", "ES", "SV"])
def test_european_label_families_stay_off_under_tbdy(kod, tmp_path):
    """The default Turkish profile does not read T/V/B labels (results unchanged)."""
    uret = _uretici()
    gt = uret.pafta(kod, tmp_path)
    rapor = _analiz(tmp_path / gt["dosya"], "TBDY2018", tmp_path)
    assert all(a["kanitlar"]["kaynak_etiket"]["durum"] != "KAYNAKTA_ESLESTI" for a in rapor.kiris_adaylari)


def test_section_note_unit_rule():
    from pafta import yonetmelik
    from pafta.kiris import _kesit_notu_birimi

    assert _kesit_notu_birimi("K101 300/600") == "cm"          # TBDY: always cm
    with yonetmelik.etkin("EN1998-1"):
        assert _kesit_notu_birimi("B101 300x600") == "mm"
        assert _kesit_notu_birimi("T101 30x60") == "cm"
        assert _kesit_notu_birimi("B101") == "cm"


@pytest.mark.parametrize("kod", ["ES", "SV"])
def test_european_wall_layers_do_not_depend_on_the_code_profile(kod, tmp_path):
    """'MUROS-HA' / 'K-BETONGVAGG' are words of the drawing language: the
    regulation profile must not decide whether the walls are found
    (owner decision 2026-12-15; before, TBDY found no wall at all)."""
    gt = _uretici().pafta(kod, tmp_path)
    tbdy = _analiz(tmp_path / gt["dosya"], "TBDY2018", tmp_path / "t")
    en = _analiz(tmp_path / gt["dosya"], "EN1998-1", tmp_path / "e")
    assert en.dikey_sinif_sayilari.get("PERDE_ADAYI", 0) > 0
    assert tbdy.perde_sayisi == en.perde_sayisi


def test_european_wall_layer_names_are_concrete_walls_only():
    from pafta import yonetmelik
    from pafta.katman import _siniflandir
    with yonetmelik.etkin("EN1998-1"):
        assert "PERDE" in _siniflandir("MUROS-HA")
        assert "PERDE" in _siniflandir("K-BETONGVÄGG")
        # Any wall ("muro", "vägg") is not a structural wall layer.
        assert "PERDE" not in _siniflandir("MUROS")
        assert "PERDE" not in _siniflandir("A-VÄGG")
        assert "PERDE" not in _siniflandir("HA-EKSEN-MURO")
    # Independent of the profile (2026-12-15), German included.
    for ad in ("MUROS-HA", "K-BETONGVÄGG", "STB-WÄNDE", "STB-WAENDE", "STAHLBETONWAND"):
        assert "PERDE" in _siniflandir(ad), ad
    for ad in ("MUROS", "A-VÄGG", "WAND", "A-WAENDE", "STB-DECKE"):
        assert "PERDE" not in _siniflandir(ad), ad


@pytest.mark.parametrize("kod", ["TR", "IT", "ES", "SV"])
def test_demo_axes_are_read_from_the_source_layer(kod, tmp_path):
    from pafta.kat import KatPaftasi

    gt = _uretici().pafta(kod, tmp_path)
    with KatPaftasi(str(tmp_path / gt["dosya"]), kapsam_onayli=True,
                    yonetmelik="TBDY2018" if kod == "TR" else "EN1998-1") as pafta:
        aks = pafta.aks_uret(str(tmp_path / "a.dxf"))
    assert aks.aks_kaynagi == "kaynak"
    assert (aks.dusey_aks_sayisi, aks.yatay_aks_sayisi) == (5, 4)


def test_german_names_written_with_ue_are_known():
    from pafta.katman import _siniflandir
    assert _siniflandir("STUETZEN") == ["KOLON"]
    assert _siniflandir("S-STUETZE") == ["KOLON"]
    assert _siniflandir("UNTERZUEGE") == ["KIRIS"]
