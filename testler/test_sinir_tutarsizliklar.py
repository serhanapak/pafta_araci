"""Same physical drawing, different decision: unit, position or rotation decides (docs/esik_haritasi.md).

Every case here is a strict ``xfail`` (only ``AssertionError``): the assertion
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
XF = pytest.mark.xfail(strict=True, raises=AssertionError)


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


# 2. Rectangle check (geometri.ortogonal_poligon_ozellikleri, also
#    kiris._kapali_dikdortgen_poliline_ekseni): the allowance is
#    DIKDORTGEN_BAGIL_TOLERANSI x the AXIS-ALIGNED extent, documented as "of
#    its size". Rotating the outline changes the axis-aligned extent (300 x 30
#    at 45 deg: 233 instead of 300), so the same skewed outline is a
#    rectangle at 0/30/60/90 deg and not at 45 deg.

@XF
def test_dikdortgen_toleransi_donuse_bagli():
    def cevre(e, a):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        return [(x * c - y * s, x * s + y * c) for x, y in [(0, 0), (300, 0), (300, 30 + e), (0, 30)]]
    sekiller = [(ortogonal_poligon_ozellikleri(cevre(0.09, a)) or {}).get("sekil") for a in (0, 30, 45, 60, 90)]
    assert len(set(sekiller)) == 1, sekiller


@XF
def test_kiris_dikdortgen_cevresi_donuse_bagli():
    assert ek.dikdortgen_carpikligi(0.09, V("cm")) == ek.dikdortgen_carpikligi(0.09, V("cm", 0.0, 45.0))


# 3. Limits compared with no float allowance: a value drawn exactly on the
#    limit is decided by the rounding of its coordinates, so the unit, the
#    rotation or the position picks the side. Each pair below is the same
#    physical drawing; the first variant decides one way, the second the
#    other. (Beam width, cap stagger and axis extension carry an allowance
#    and are consistent: test_sinir_esik_noktalari.)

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


def _sonuc(ad, deger, v):
    r = getattr(ek, ad)(deger, v)
    return r if ad != "birim_kisa_kenar" else (r is not None)


@XF
@pytest.mark.parametrize("ad,deger,a,b", ESIT_DEGER, ids=[f"{c[0]}={c[1]:g}" for c in ESIT_DEGER])
def test_bantsiz_esik_tam_degerde_yuvarlamaya_kalir(ad, deger, a, b):
    assert _sonuc(ad, deger, a) == _sonuc(ad, deger, b)
