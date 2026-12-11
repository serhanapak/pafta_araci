"""Metamorphic end-to-end tests on synthetic plans with a ground truth.

Each variant draws the same building differently (``testler/dogruluk/
metamorfik.py`` lists, before any run, what must stay equal, what must
transform and what may change, with reasons). Per truth element id the
variant must agree with the base drawing on: matched or not, detected
class, label code, supports met by each beam, source-handle correctness,
beam confidence, and - mapped back by the variant's own known map - centre,
sides, direction and beam axis ends within ``metamorfik.tolerans_cm``. The
unit decision must be the drawing's own unit or a stop. Synthetic only.
"""
import pytest

from testler.dogruluk import metamorfik as mm
from testler.dogruluk import uretici as ur

KARMA_TOHUMLAR = (3, 7)
DUZENLI_TOHUM = 4


@pytest.fixture(scope="module")
def kosu_dizini(tmp_path_factory):
    return tmp_path_factory.mktemp("dogruluk_metamorfik")


_REF = {}


def _referans(seed, duzenli, dizin):
    key = (seed, duzenli)
    if key not in _REF:
        plan = ur.plan_kur(seed, duzenli=duzenli)
        truth, _, s = mm.varyant_calistir(plan, {}, dizin / f"{seed}{duzenli}", "taban")
        assert s["birim"] == truth["birim"]
        _REF[key] = (plan, mm.imza(s, truth), s)
    return _REF[key]


def _kontrol(seed, duzenli, ad, secenek, atla, dizin):
    plan, ref, ref_sonuc = _referans(seed, duzenli, dizin)
    truth, rapor, s = mm.varyant_calistir(plan, secenek, dizin / f"{seed}{duzenli}", ad)
    farklar = mm.farklar(ref, mm.imza(s, truth), atla)
    assert not farklar, farklar[:10]
    for tur, m in s["metrik"].items():
        if tur in atla:
            continue
        r = ref_sonuc["metrik"][tur]
        assert (m["TP"], m["FP"], m["FN"]) == (r["TP"], r["FP"], r["FN"]), tur
    return truth, rapor, s


@pytest.mark.parametrize("seed", KARMA_TOHUMLAR)
@pytest.mark.parametrize("ad", [a for a in mm.VARYANTLAR if a != "taban"])
def test_karma_plan_varyanti_ayni_bina(ad, seed, kosu_dizini):
    secenek, atla = mm.VARYANTLAR[ad]
    _kontrol(seed, False, ad, secenek, atla, kosu_dizini)


@pytest.mark.parametrize("ad", [a for a in mm.DUZENLI_VARYANTLAR if a != "taban"])
def test_duzenli_plan_temsil_varyanti_ayni_bina(ad, kosu_dizini):
    secenek, atla = mm.DUZENLI_VARYANTLAR[ad]
    _kontrol(DUZENLI_TOHUM, True, ad, secenek, atla, kosu_dizini)


def test_egik_aks_kapsam_disi_beyan_edilir(kosu_dizini):
    """The one invariant skipped for rotated drawings is stated by the engine
    itself: inclined grid lines are reported as unsupported, not dropped."""
    plan = ur.plan_kur(KARMA_TOHUMLAR[0])
    truth, rapor, s = mm.varyant_calistir(plan, {"aci": 37.0}, kosu_dizini / "egik", "don37")
    assert "AKS_EGIK_GEOMETRI_DESTEKLENMIYOR" in {b.kod for b in rapor.bulgular}
    assert s["metrik"]["AKS"]["TP"] == 0 and s["metrik"]["AKS"]["FP"] == 0
