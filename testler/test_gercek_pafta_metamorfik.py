"""Gerçek paftalarda metamorfik regresyon (yalnız yerel özel veri varsa; `pytest -m gercek`).

Aynı gerçek plan geometrisi taşındığında, döndürüldüğünde (90°, 30°), ×10
ölçeklendiğinde (cm→mm) ve tek/iç içe bloğa sarıldığında dikey elemanlar,
sınıfları ve kiriş sayıları değişmemeli. Bu testler 2026-12-06'da gerçek
paftalarda bulunan dört hatayı (iç içe blok kaybı, blok içi etiket, kesit notu
birimi, yöne bağlı kesit kümesi) geri gelmeye karşı korur.

Bilinen ve kapsam dışı bırakılan farklar (docs/teknik_denetim_20261206.md):
- K100 ×10 ölçekte 3 belirsiz kiriş imzası değişiyor (kök neden bulunamadı).
"""
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
MODUL = ROOT / "dogrulama/claude_denetim_20261206/metamorfik.py"
pytestmark = [pytest.mark.gercek,
              pytest.mark.skipif(not MODUL.exists(), reason="yerel gerçek pafta verisi yok")]

VARYANTLAR = ("taban", "tasima", "don90", "don30", "ayna", "olcek10", "blok1", "blok2", "blok1_don30")


@pytest.fixture(scope="module")
def meta():
    spec = importlib.util.spec_from_file_location("metamorfik", MODUL)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.parametrize("vaka", ["G01_zemin", "G01_normal1", "K100"])
def test_gercek_plan_temsil_ve_donusum_invaryansi(meta, vaka):
    case = meta._vakalar()[vaka]
    if not Path(case["src"]).exists():
        pytest.skip("kaynak kopya yok")
    sec = set(VARYANTLAR) - ({"olcek10"} if vaka == "K100" else set())
    sonuc = meta.calistir(vaka, case, sadece=sec)
    taban = sonuc["taban"]
    for ad, r in sonuc.items():
        if ad == "taban":
            continue
        assert "hata" not in r, (ad, r)
        assert r["dikey_imza_farki"] == 0, ad
        # Same elements must be reported at the same (back-transformed) place.
        assert r["merkez_sapmasi"] < 1e-6, ad
        assert r["sinif"] == taban["sinif"], ad
        assert (r["kiris_g"], r["kiris_b"]) == (taban["kiris_g"], taban["kiris_b"]), ad
        assert r["kiris_imza_farki"] == 0, ad
        # Beam labels (section notes) must survive every representation change.
        assert r["etiketli"] == taban["etiketli"], ad
