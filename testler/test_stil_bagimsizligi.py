"""Style independence: the same synthetic building drawn with another style.

Presentation-only changes (colour, drawing order, removed labels, foreign
layer names) must not change what is detected for any element type.
Found dependences are strict xfails: when a fix lands the mark breaks.
Measured 2026-12-15 on 8 seeds (tools/stil_bagimsizligi.py)."""
import pytest

from testler.dogruluk import eslestirici as es
from testler.dogruluk import uretici as ur
from tools import stil_bagimsizligi as sb

TOHUMLAR = (0, 5)
GECEN = ("renk", "karistir", "etiketsiz", "katman_en", "katman_fr", "katman_it")
BULGULAR = {
    "tek_katman": "every element on one layer: unit stop, then no column/wall/beam and false axes (geometry-first gap)",
    "tek_katman_etiketsiz": "same as tek_katman without labels",
    "katman_de": "wall layer has no geometric fallback; unit evidence needs a column layer known by name",
    "katman_sv": "wall layer BETONGVAGG recognised only in the EN profile; no geometric fallback",
}


def _sayac(ad, seed, tmp_path):
    secenek, islem = sb.varyantlar()[ad]
    _t, _r, s = sb.calistir(ur.plan_kur(seed, duzenli=False), secenek, islem, tmp_path, ad, seed)
    return {t: (s["sayac"][t]["TP"], s["sayac"][t]["FP"], s["sayac"][t]["FN"]) for t in es.TURLER}


@pytest.mark.parametrize("seed", TOHUMLAR)
@pytest.mark.parametrize("ad", GECEN)
def test_stil_degisikligi_tespiti_degistirmez(ad, seed, tmp_path):
    taban = _sayac("taban", seed, tmp_path / "t")
    assert all(fp == 0 and fn == 0 for _tp, fp, fn in taban.values())
    assert _sayac(ad, seed, tmp_path / "v") == taban


@pytest.mark.parametrize("ad", sorted(BULGULAR))
def test_bilinen_stil_bagimliligi(ad, tmp_path):
    taban = _sayac("taban", 0, tmp_path / "t")
    v = _sayac(ad, 0, tmp_path / "v")
    if v != taban:
        pytest.xfail(BULGULAR[ad])
    pytest.fail("dependence no longer reproduces: remove it from BULGULAR (" + ad + ")")
