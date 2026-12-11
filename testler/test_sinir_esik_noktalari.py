"""Verified flip points of decision thresholds that work as documented (docs/esik_haritasi.md).

Each case draws the same physical situation in mm, cm and m, near the origin,
far from it, rotated and mirrored (``tools.esik_kesfi``), and pins the side of
the threshold the engine decides on just below and just above the flip point
found by bisection. The values are the code's own: an inclusive limit with a
float allowance (beam width), a relative band of 1e-4 (cap stagger, axis
extension) or of -1e-3 (prescreen limit). They are engineering thresholds
chosen on purpose; these tests notice a change, they do not call them right.
Synthetic drawings only.
"""
import math

import pytest
from ezdxf.math import Matrix44

from pafta.donusum import COZUNURLUK_BIT, GECERLI, donusum_durumu
from tools import esik_kesfi as ek

V = ek.Varyant
VARYANTLAR = [V("cm"), V("mm"), V("m"), V("cm", 1e6, 30.0), V("mm", 1e6, 89.9), V("m", 1e4, 45.0, True)]
IDS = [v.ad() for v in VARYANTLAR]

ESLESTI = (1, 0, 0)
ESLESMEDI = (0, 2, 2)


@pytest.mark.parametrize("v", VARYANTLAR, ids=IDS)
def test_kiris_genisligi_10_ve_80_cm_dahil(v):
    # inclusive limits with max(16 ULP, 1e-9 x limit) allowance (geometri.genislik_sinirlari)
    assert ek.kiris_genisligi(10.0, v) == ESLESTI
    assert ek.kiris_genisligi(80.0, v) == ESLESTI
    assert ek.kiris_genisligi(10.0 * (1 - 1e-6), v) == ESLESMEDI
    assert ek.kiris_genisligi(80.0 * (1 + 1e-6), v) == ESLESMEDI


@pytest.mark.parametrize("v", VARYANTLAR, ids=IDS)
def test_kap_kaymasi_genislik_arti_on_binde_bir(v):
    # cap_limit = max(width, 2 tol) (1 + 1e-4) + 64 ULP: 50 cm beam -> 50.005 cm
    assert ek.kiris_kap_kaymasi(50.0049, v) == ESLESTI
    assert ek.kiris_kap_kaymasi(50.0051, v) == ESLESMEDI


@pytest.mark.parametrize("v", VARYANTLAR, ids=IDS)
def test_eksen_uzatma_yanal_ve_boyuna_bant(v):
    # eksen_uzat: tol_dik 10 cm and yuz_max 60 cm, each + 1e-4 of itself + 64 ULP
    assert ek.kiris_kolon_yanal(10.0009, v) == -30.0
    assert ek.kiris_kolon_yanal(10.0011, v) == 0.0
    assert ek.kiris_kolon_boyuna(60.0059, v) == -60.006
    assert ek.kiris_kolon_boyuna(60.0061, v) == 0.0


@pytest.mark.parametrize("v", VARYANTLAR, ids=IDS)
def test_kolon_on_tarama_esigi_binde_bir_asagida(v):
    # kural.tbdy_on_kontrol -> geometri.esik_altinda: finding only below 30 x (1 - 1e-3)
    assert ek.kolon_min_kesit(30.0, v) == 0
    assert ek.kolon_min_kesit(29.9701, v) == 0
    assert ek.kolon_min_kesit(29.9699, v) == 1


@pytest.mark.parametrize("v", VARYANTLAR[:3], ids=IDS[:3])
def test_bantsiz_esiklerin_kirilma_noktasi_birimle_olceklenir(v):
    # No band: the flip is at the nominal value up to float noise. Pinned a
    # little away from it; the exact value is the subject of test_sinir_tutarsizliklar.
    assert ek.kiris_ortusme(39.99, v) == ESLESTI and ek.kiris_ortusme(40.01, v) == ESLESMEDI
    assert ek.kiris_bosluk(0.99, v)[0] == 1 and ek.kiris_bosluk(1.01, v)[0] == 0
    assert ek.kiris_cakisik(0.099, v) == 1 and ek.kiris_cakisik(0.101, v) == 0
    assert ek.kiris_kisa_cizgi(0.99, v) == 1 and ek.kiris_kisa_cizgi(1.01, v) == 0
    assert ek.kiris_kolon_yakalama(0.99, v) == 1 and ek.kiris_kolon_yakalama(1.01, v) == 0
    assert ek.birim_kisa_kenar(15.01, v) == v.birim and ek.birim_kisa_kenar(14.99, v) is None
    assert ek.birim_kisa_kenar(119.99, v) == v.birim and ek.birim_kisa_kenar(120.01, v) is None


@pytest.mark.parametrize("v", VARYANTLAR[:3], ids=IDS[:3])
def test_paralellik_orijin_yakininda(v):
    # 500 cm faces: the 1 cm end spread decides first (asin(1/500) = 0.11459 deg);
    # 100 cm faces: the 0.25 deg angle limit decides first.
    assert ek.kiris_aci(0.1145, v) == ESLESTI and ek.kiris_aci(0.1147, v) == ESLESMEDI
    assert ek.kiris_aci_kisa(0.2499, v) == ESLESTI and ek.kiris_aci_kisa(0.2501, v) == ESLESMEDI


def test_kiris_kenarlari_ayni_dogrultuda_iken_konum_onemsiz():
    # Exactly parallel faces are paired at any position: the broad phase finding
    # (test_sinir_tutarsizliklar) needs a direction difference.
    for v in (V("cm", 1e7), V("m", 1e7, 30.0), V("mm", 1e7, 45.0, True)):
        assert ek.kiris_genisligi(30.0, v) == ESLESTI


@pytest.mark.parametrize("konum", [0.0, 1e3, 1e6, 1e7])
@pytest.mark.parametrize("aci", [0.0, 30.0, 90.0])
def test_blok_donusumu_2_uzeri_12_ulp_kurali(konum, aci):
    # donusum: content 100 units wide survives iff 100 k > 2^12 ULP(image magnitude).
    # Intended to depend on position (float precision), not on unit or rotation.
    def gecerli(k):
        m = Matrix44.scale(k, k, 1.0) @ Matrix44.z_rotate(math.radians(aci)) @ Matrix44.translate(konum, konum, 0)
        return donusum_durumu(m, (0.0, 0.0, 100.0, 100.0)) == GECERLI
    if konum == 0.0:
        assert gecerli(1e-200)          # no lower bound on a scale by itself
        return
    sonuc = ek.kirilma_noktasi(gecerli, 1e-15, 1.0)
    assert sonuc is not None
    flip = sonuc[0]
    beklenen = math.ldexp(math.ulp(konum), COZUNURLUK_BIT) / 100.0
    assert beklenen * (1 - 1e-12) <= flip <= beklenen * (1 + 1e-12)
