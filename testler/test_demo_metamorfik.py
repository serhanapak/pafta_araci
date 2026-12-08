"""Metamorphic tests on the demo plans: moving the drawing must not change the answer.

Rotation, translation to survey-size coordinates and wrapping the whole plan
in a rotated block are the same building; the engine must find the same
columns, walls, beams and beam labels.
"""
import importlib.util
import math
from pathlib import Path

import ezdxf
import pytest
from ezdxf.math import Matrix44

KOK = Path(__file__).resolve().parents[1]


def _uretici():
    spec = importlib.util.spec_from_file_location("demo_uret", KOK / "ornek_pafta" / "demo" / "uret.py")
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


def _donustur(yol, varyant):
    doc = ezdxf.readfile(yol)
    msp = doc.modelspace()
    if varyant == "don37":
        for e in msp:
            e.transform(Matrix44.z_rotate(math.radians(37)))
    elif varyant == "tasi":
        for e in msp:
            e.transform(Matrix44.translate(3.7e5, -2.2e5, 0))
    elif varyant == "ayna":
        for e in msp:
            e.transform(Matrix44.scale(-1, 1, 1))
    elif varyant == "blok30":
        blok = doc.blocks.new("PLAN")
        for e in list(msp):
            msp.move_to_layout(e, blok)
        msp.add_blockref("PLAN", (500, 300), dxfattribs={"rotation": 30})
    doc.saveas(yol)


def _sonuc(kod, varyant, tmp_path):
    from pafta.kat import KatPaftasi

    gt = _uretici().pafta(kod, tmp_path)
    yol = tmp_path / gt["dosya"]
    _donustur(yol, varyant)
    with KatPaftasi(str(yol), kapsam_onayli=True,
                    yonetmelik="TBDY2018" if kod == "TR" else "EN1998-1") as p:
        rapor = p.temizle(str(tmp_path / "o.dxf"))
    etiket = sum(a["kanitlar"]["kaynak_etiket"]["durum"] == "KAYNAKTA_ESLESTI" for a in rapor.kiris_adaylari)
    return gt, rapor, etiket


@pytest.mark.parametrize("varyant", ["don37", "tasi", "blok30"])
@pytest.mark.parametrize("kod", ["TR", "SV"])
def test_demo_answer_survives_rigid_motion(kod, varyant, tmp_path):
    gt, rapor, etiket = _sonuc(kod, varyant, tmp_path)
    assert rapor.dikey_sinif_sayilari["KOLON"] == gt["kolon"]
    assert rapor.guvenilir_kiris_sayisi == gt["kiris"]
    assert rapor.belirsiz_kiris_sayisi == 0
    assert etiket == gt["kiris"]


@pytest.mark.xfail(strict=True, reason=(
    "Known (docs §43): the unit gate does not count mirrored (extrusion 0,0,-1) "
    "rectangles as evidence, so a fully mirrored plan stops at BIRIM_BELIRSIZ. "
    "With the unit given, the answer is correct. Fix needs user approval (unit algorithm)."))
def test_demo_answer_survives_mirroring(tmp_path):
    gt, rapor, _ = _sonuc("TR", "ayna", tmp_path)
    assert rapor.dikey_sinif_sayilari["KOLON"] == gt["kolon"]
