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


@pytest.mark.parametrize("kod", [
    "TR", "IT",
    pytest.param("ES", marks=pytest.mark.xfail(strict=True, reason=(
        "known gap: 'MUROS-HA' is not a wall layer (MURO also names architectural walls) "
        "and 'M1 25x300' is not a wall tag"))),
    pytest.param("SV", marks=pytest.mark.xfail(strict=True, reason=(
        "known gap: 'K-BETONGVAGG' is not a wall layer and 'V1 250x3000' is not a wall tag"))),
])
def test_demo_walls(kod, tmp_path):
    uret = _uretici()
    gt = uret.pafta(kod, tmp_path)
    rapor = _analiz(tmp_path / gt["dosya"], "TBDY2018" if kod == "TR" else "EN1998-1", tmp_path)
    assert rapor.dikey_sinif_sayilari.get("PERDE_ADAYI", 0) == gt["perde"]
