"""Same physical drawing, different decision: unit, position or rotation decides (docs/esik_haritasi.md).

Unresolved cases are marked with a strict ``xfail`` (only ``AssertionError``): the assertion
states the invariance the code documents for itself (geometri.genislik_sinirlari:
"a rotated or shifted copy of the same drawing then gave a different answer"
was a defect and got a float allowance). When a fix lands, the case passes,
strict xfail breaks, and the mark is removed. No threshold is changed here.
Synthetic drawings only (tools.esik_kesfi).
"""
import math

import pytest

from pafta.geometri import ortogonal_poligon_ozellikleri
from tools import esik_kesfi as ek

V = ek.Varyant


# 1. Beam pairing broad phase (kiris_eslestirme._eslestirme_candidate_group_pairs)
#    buckets each face by |offset of its line from the WCS ORIGIN| in steps of
#    kiris_en_max + 2 tol and looks two buckets either side. Two faces whose
#    directions differ by d radians at distance R from the origin have offsets
#    that differ by about R d, so beyond R d ~ 2-3 x 82 cm the pair is never
#    compared, although the exact test (end spread <= tol_uc) accepts it.
#    0.05 deg over 500 cm is a 0.44 cm end spread: paired at the origin, lost
#    at 1e6 cm (10 km; a UTM-placed metre drawing loses it at ~2e-5 deg).

# FIXED: each compared pair is now projected on one shared bin normal.
@pytest.mark.parametrize("v", [V("cm", 1e6), V("mm", 1e7), V("m", 1e4, 30.0)], ids=lambda v: v.ad())
def test_paralel_olmayan_kenar_cifti_orijinden_uzakta_kaybolur(v):
    assert ek.kiris_aci(0.05, V(v.birim)) == (1, 0, 0)
    assert ek.kiris_aci(0.05, v) == (1, 0, 0)


# 2. The world-axis box shrinks from 300 to about 233 cm at 45 degrees.
#    Using the local span keeps the same relative fit criterion.


def test_dikdortgen_toleransi_donuse_bagli():
    acilar = (0, 30, 45, 60, 90)
    for sapma, beklenen in ((0.09, "DIKDORTGEN"), (0.13, None)):
        for aci in acilar:
            v = V("cm", aci=aci)
            cevre = [v(x, y) for x, y in [(0, 0), (300, 0), (300, 30 + sapma), (0, 30)]]
            sonuc = ortogonal_poligon_ozellikleri(cevre)
            assert (sonuc or {}).get("sekil") == beklenen, (sapma, aci)


def test_kiris_dikdortgen_cevresi_donuse_bagli():
    assert ek.dikdortgen_carpikligi(0.09, V("cm")) == ek.dikdortgen_carpikligi(0.09, V("cm", 0.0, 45.0))


# 3. Each pair used to straddle an inclusive limit solely due to rounding.
#    Beam and unit-window comparisons account for their respective numerical error.

ESIT_DEGER = [
    # probe, physical value (cm), variant A, variant B
    ("kiris_bosluk", 1.0, V("mm"), V("mm", 1e6, 30.0)),                 # gap <= tol_uc: rail merged or not
    ("kiris_ortusme", 40.0, V("mm"), V("mm", 0.0, 30.0)),               # overlap ratio < 0.8
    ("kiris_cakisik", 0.1, V("mm"), V("mm", 0.0, 30.0)),                # duplicate: sum of end distances <= 0.2 tol_uc
    ("kiris_kolon_yakalama", 1.0, V("mm"), V("cm", 1e6, 30.0)),         # endpoint snap d <= tol_uc
    ("kiris_kisa_cizgi", 1.0, V("mm"), V("cm", 1e6, 30.0)),             # short-line warning L <= tol_uc
    ("birim_kisa_kenar", 15.0, V("cm"), V("cm", 0.0, 30.0)),            # unit window KISA_KENAR_CM[0]
    ("birim_kisa_kenar", 120.0, V("cm"), V("mm", 0.0, 30.0)),           # unit window KISA_KENAR_CM[1]
]


@pytest.mark.parametrize("ad,deger,a,b", [
    pytest.param(*c, id=f"{c[0]}={c[1]:g}") for c in ESIT_DEGER
])
def test_bantsiz_esik_tam_degerde_yuvarlamaya_kalir(ad, deger, a, b):
    sonuc = getattr(ek, ad)
    if ad == "birim_kisa_kenar":
        assert sonuc(deger, a) == a.birim
        assert sonuc(deger, b) == b.birim
    else:
        assert sonuc(deger, a) == sonuc(deger, b)


@pytest.mark.parametrize("sinir,dis_yon", [(15.0, -1), (120.0, 1)], ids=["alt", "ust"])
def test_birim_siniri_gercek_kenar_farkini_korur(sinir, dis_yon):
    # 10^-6 cm is small, but well resolved at these coordinates in every unit.
    fark = 1e-6 * dis_yon
    for birim in ("mm", "cm", "m"):
        olcek = V(birim).ham(1e6)
        for v in (V(birim, aci=30), V(birim, olcek, 45.0, True)):
            assert ek.birim_kisa_kenar(sinir + fark, v) is None
            assert ek.birim_kisa_kenar(sinir, v) == birim
            assert ek.birim_kisa_kenar(sinir - fark, v) == birim

    # At poor coordinate resolution do not use a large ULP as a design margin.
    assert ek.birim_kisa_kenar(sinir + math.ulp(2.0**48) * dis_yon, V("cm", 2.0**48)) is None
