"""The platform comparison separates representation noise from real differences."""
import math

from tools.platform_karsilastir import kars


def test_alan_turune_gore_siniflandirir():
    a = {"x": 1e7, "y": 2.0, "handle": "1A", "sinif": "KOLON", "adaylar": [1, 2]}
    b = {"x": 1e7 + 4 * math.ulp(1e7), "y": 2.0 * (1 + 2 ** -35), "handle": "1B", "sinif": "PERDE_ADAYI",
         "adaylar": [1, 2, 3]}
    s = kars(a, b)["sayim"]
    assert s["gosterim"] == 1                 # 4 ULP: last-bit libm difference
    assert s["sayisal_gurultu"] == 1          # 2^-35 relative: beyond 64 ULP, below 2^-30
    assert s["kimlik"] == 1 and s["siniflandirma"] == 1 and s["aday_sayisi"] == 1
    assert "fiziksel" not in s
    assert kars({"x": 1.0}, {"x": 1.001})["sayim"]["fiziksel"] == 1


def test_onaltilik_metin_kayan_nokta_olarak_karsilastirilir():
    x = 1234.5
    s = kars({"p": x.hex()}, {"p": (x + 2 * math.ulp(x)).hex()})["sayim"]
    assert s == {"gosterim": 1}


def test_ondalik_ve_numpy_metni_kayan_nokta_olarak_karsilastirilir():
    s = kars({"p": "2499.999999999998", "q": "np.float64(1.0)", "ad": "K1"},
             {"p": "2500.0", "q": "np.float64(1.0000000000000002)", "ad": "K1"})["sayim"]
    assert s == {"gosterim": 2}
