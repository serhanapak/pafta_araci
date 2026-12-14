"""Separate drawing groups among vertical elements (pafta/tutarlilik.py, section 1).

The rule compares a gap with the typical spacing of the two groups it separates. These
tests state what must hold for drawings whose answer is known by construction, and that
the answer does not depend on where the drawing is, how it is turned, mirrored or scaled,
or in which order its elements are listed. They say nothing about real sheets.
"""
import math
import random

import ezdxf
import pytest

from pafta.kat import KatPaftasi
from pafta.tutarlilik import (
    BOSLUK_ARALIK_ORANI, EN_AZ_GRUP, dikey_kume_denetimi, kume_ayrimi, kume_iliski_kaydi,
)


def izgara(nx, ny, adim_x, adim_y=None, ox=0.0, oy=0.0):
    adim_y = adim_x if adim_y is None else adim_y
    return [(ox + i * adim_x, oy + j * adim_y) for i in range(nx) for j in range(ny)]


def boylar(noktalar, uzun=0.4):
    return sorted((len(g) for g in kume_ayrimi(noktalar, [uzun] * len(noktalar))["kumeler"]), reverse=True)


def donustur(noktalar, aci=0.0, olcek=1.0, ayna=False, kayma=(0.0, 0.0)):
    c, s = math.cos(math.radians(aci)), math.sin(math.radians(aci))
    cikti = []
    for x, y in noktalar:
        if ayna:
            x = -x
        cikti.append((kayma[0] + olcek * (x * c - y * s), kayma[1] + olcek * (x * s + y * c)))
    return cikti


DONUSUMLER = [dict(aci=a) for a in (0.0, 17.0, 30.0, 45.0, 90.0, 123.456, 211.0, 333.3)] + [
    dict(aci=41.0, ayna=True), dict(olcek=0.01), dict(olcek=1000.0, aci=7.0), dict(kayma=(3.7e6, -8.1e7)),
    dict(aci=59.0, olcek=2.5, ayna=True, kayma=(-4.4e5, 9.9e5))]


# ---- the gap against the spacing of both sides ------------------------------------------------

@pytest.mark.parametrize("bosluk, beklenen", [(1200.0, [30, 30]), (1001.0, [30, 30]), (999.0, [60]), (500.0, [60])])
def test_iki_plan_arasindaki_bosluk_tipik_araligin_iki_katiyla_karsilastirilir(bosluk, beklenen):
    noktalar = izgara(6, 5, 500.0) + izgara(6, 5, 500.0, ox=2500.0 + bosluk)
    for d in DONUSUMLER:
        assert boylar(donustur(noktalar, **d)) == beklenen, d


def test_tam_esikteki_bosluk_her_donuste_ayni_karari_verir_ve_bildirilir():
    """The gap is exactly twice the spacing: no orientation may read it as a gap and
    another as a link. The link is made and the case is listed."""
    noktalar = izgara(6, 5, 500.0) + izgara(6, 5, 500.0, ox=2500.0 + 1000.0)
    for d in DONUSUMLER:
        sonuc = kume_ayrimi(donustur(noktalar, **d), [0.4] * 60)
        assert [len(g) for g in sonuc["kumeler"]] == [60], d
        assert sonuc["esikte"], d
        olcek = d.get("olcek", 1.0)
        assert all(math.isclose(b["bosluk"], 1000.0 * olcek, rel_tol=1e-9) and len(b["ayrilan"]) == 30
                   for b in sonuc["esikte"]), d


def test_farkli_olcekli_cizimler_kendi_araliklariyla_degerlendirilir():
    """A plan, a dense key plan with far more elements and a detail on one sheet: no single
    spacing describes the sheet. The sparse plan is not broken into single elements and
    the dense drawings are not swallowed by it."""
    plan = izgara(6, 5, 500.0)
    anahtar = izgara(15, 14, 20.0, ox=6000.0, oy=0.0)            # 210 elements, 25 times denser
    detay = izgara(3, 3, 60.0, ox=0.0, oy=5000.0)
    noktalar = plan + anahtar + detay
    for d in DONUSUMLER:
        assert boylar(donustur(noktalar, **d)) == [210, 30, 9], d


def test_yogun_cizime_yakin_seyrek_plan_parcalanmaz():
    plan = izgara(5, 4, 500.0)
    yogun = izgara(20, 20, 10.0, ox=2000.0 + 800.0)             # 800 from the plan: less than two plan bays
    assert boylar(plan + yogun) == [420]
    yogun_uzak = izgara(20, 20, 10.0, ox=2000.0 + 1100.0)
    assert boylar(plan + yogun_uzak) == [400, 20]


def test_cift_kolon_orgusu_tek_cizimdir():
    """Column pairs 40 apart on a 600 lattice: as many long links as short ones."""
    noktalar = [(x + dx, y) for x, y in izgara(6, 5, 600.0) for dx in (0.0, 40.0)]
    assert boylar(noktalar) == [60]


def test_ust_uste_cizilmis_kopyalar_araligi_bozmaz():
    """A whole plan drawn four times on itself: the zero distances are not a spacing."""
    rng = random.Random(4)
    plan = [(i * 500.0 + rng.uniform(-90, 90), j * 500.0 + rng.uniform(-90, 90)) for i in range(5) for j in range(4)]
    noktalar = plan * 4 + [(x + 6000.0, y) for x, y in plan]
    sonuc = kume_ayrimi(noktalar, [0.4] * len(noktalar))
    assert sorted(len(g) for g in sonuc["kumeler"]) == [20, 80]
    (karar,) = sonuc["kararlar"]
    assert sorted((karar["yer_a"], karar["yer_b"])) == [20, 20] and karar["aralik_a"] > 300.0 < karar["aralik_b"]


def test_plan_icindeki_sik_eleman_obegi_plandan_ayrilmaz():
    """A knot of closely spaced elements inside a bay (a core): while the knot is being
    built the plan around it does not exist yet, so its distance to the nearest column
    looks like a gap. Looked at again with the finished plan, it is not."""
    noktalar = izgara(6, 5, 500.0) + izgara(3, 3, 100.0, ox=650.0, oy=650.0)
    for d in DONUSUMLER:
        assert boylar(donustur(noktalar, **d)) == [39], d


def test_uzaktaki_tek_eleman_ayri_listelenir_ve_plani_degistirmez():
    plan = izgara(5, 4, 500.0)
    sonuc = kume_ayrimi(plan + [(9000.0, 7000.0)], [0.4] * 21)
    assert sonuc["kumeler"] == [list(range(20)), [20]]
    (karar,) = sonuc["kararlar"]
    assert karar["yer_a"] + karar["yer_b"] == 21 and karar["oran"] > BOSLUK_ARALIK_ORANI


def test_bir_aciklik_otedeki_eleman_plana_aittir():
    assert boylar(izgara(5, 4, 500.0) + [(2900.0, 700.0)]) == [21]


def test_iki_kucuk_detay_birbirinden_uzaksa_iki_gruptur():
    kare = [(0.0, 0.0), (100.0, 0.0), (100.0, 100.0), (0.0, 100.0)]
    assert boylar(kare + [(x + 5000.0, y) for x, y in kare]) == [4, 4]


def test_alti_yerden_az_eleman_bolunmez():
    assert EN_AZ_GRUP == 6
    assert boylar([(0.0, 0.0), (10.0, 0.0), (5000.0, 0.0), (5010.0, 0.0), (9000.0, 50.0)]) == [5]


@pytest.mark.parametrize("sira_boyu", [3, 4, 5, 8])
def test_genis_aralikli_kisa_ve_uzun_siralar_tek_cercevedir(sira_boyu):
    """Rows whose elements are 400 apart, the rows 900, 950 and 1000 apart: across the rows
    the only spacing is the distance between the rows."""
    noktalar = [(i * 400.0, y) for y in (0.0, 900.0, 1850.0, 2850.0) for i in range(sira_boyu)]
    for d in DONUSUMLER[:6]:
        assert boylar(donustur(noktalar, **d), uzun=40.0) == [4 * sira_boyu], d


def test_eksik_aks_cizgisi_plani_bolmez():
    """One grid line left out: a bay exactly twice the spacing is not a gap."""
    noktalar = [(x, y) for x in (0.0, 500.0, 1000.0, 2000.0, 2500.0, 3000.0) for y in (0.0, 500.0, 1000.0, 1500.0)]
    for d in DONUSUMLER:
        assert boylar(donustur(noktalar, **d)) == [24], d


def test_simetrik_yapinin_genis_orta_acikligi_iki_kattan_azsa_bolunmez():
    sol = izgara(4, 5, 500.0)
    assert boylar(sol + [(x + 1500.0 + 900.0, y) for x, y in sol]) == [40]


def test_eleman_sirasi_ve_rastgele_benzerlik_donusumu_sonucu_degistirmez():
    rng = random.Random(11)
    for _ in range(25):
        gruplar = []
        x0 = 0.0
        for _g in range(rng.randint(2, 5)):
            nx, ny, adim = rng.randint(3, 6), rng.randint(2, 5), rng.choice([300.0, 450.0, 600.0])
            pts = [(x0 + i * adim + rng.uniform(-40, 40), j * adim + rng.uniform(-40, 40))
                   for i in range(nx) for j in range(ny)]
            gruplar.append(pts)
            x0 += nx * adim + rng.choice([0.6, 3.0, 5.0]) * adim
        noktalar = [p for g in gruplar for p in g]
        referans = boylar(noktalar)
        for _d in range(4):
            d = dict(aci=rng.uniform(0, 360), olcek=10 ** rng.uniform(-2, 3), ayna=rng.random() < 0.5,
                     kayma=(rng.uniform(-1e6, 1e6), rng.uniform(-1e6, 1e6)))
            karisik = donustur(noktalar, **d)
            rng.shuffle(karisik)
            assert boylar(karisik) == referans


def test_kararlar_bosluk_ve_iki_yanin_araligini_verir():
    noktalar = izgara(6, 5, 500.0) + izgara(4, 4, 100.0, ox=6000.0)
    sonuc = kume_ayrimi(noktalar, [0.4] * len(noktalar))
    (karar,) = sonuc["kararlar"]
    assert math.isclose(karar["bosluk"], 3500.0)
    assert sorted((karar["aralik_a"], karar["aralik_b"])) == [100.0, 500.0]
    assert sorted((karar["yer_a"], karar["yer_b"])) == [16, 30] and math.isclose(karar["oran"], 7.0)


# ---- relations between groups -------------------------------------------------------------------

def _halka(n, r, ox, bozma, tohum):
    """n centres on a ring with angular steps drawn from ``tohum``: same count, same radius,
    same section everywhere, yet a different layout for every seed."""
    rng = random.Random(tohum)
    acilar = sorted(i * 360.0 / n + rng.uniform(-bozma, bozma) for i in range(n))
    return [(ox + r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in acilar]


@pytest.mark.parametrize("n", [59, 60, 61, 62, 200])
def test_ayni_adet_ve_kesitli_ama_es_olmayan_iki_duzen_tekrar_degildir(n):
    """Astra's counterexample: two layouts with the same number of elements, the same
    sections and nearly the same shape are not copies of each other."""
    a, b = _halka(n, 3000.0, 0.0, 2.0, 1), _halka(n, 3000.0, 20000.0, 2.0, 2)
    noktalar = a + b
    kayit = kume_iliski_kaydi(list(range(n)), list(range(n, 2 * n)), noktalar, [40.0] * 2 * n, [40.0] * 2 * n)
    assert kayit is None
    # The same layout really copied (turned and mirrored) is found, with a residual at rounding level.
    kopya = donustur(a, aci=33.0, ayna=True, kayma=(20000.0, 500.0))
    kayit = kume_iliski_kaydi(list(range(n)), list(range(n, 2 * n)), a + kopya, [40.0] * 2 * n, [40.0] * 2 * n)
    assert kayit["tur"] == "DUZEN_TEKRARI" and kayit["aynali"] and kayit["sapma_orani"] < 1e-9


def test_olcekli_kopyada_kesitler_yer_degistirirse_kopya_sayilmaz():
    rng = random.Random(5)
    a = [(rng.uniform(0, 3000), rng.uniform(0, 2000)) for _ in range(12)]
    kisa = [30.0 + 5 * (i % 4) for i in range(12)]
    b = donustur(a, olcek=2.0, kayma=(20000.0, 0.0))
    dogru = kume_iliski_kaydi(list(range(12)), list(range(12, 24)), a + b, kisa + [2 * k for k in kisa],
                              kisa + [2 * k for k in kisa])
    assert dogru["tur"] == "OLCEKLI_KOPYA" and math.isclose(dogru["olcek_b_bolu_a"], 2.0, rel_tol=1e-9)
    karisik = [2 * k for k in kisa[1:] + kisa[:1]]
    assert kume_iliski_kaydi(list(range(12)), list(range(12, 24)), a + b, kisa + karisik, kisa + karisik) is None


def _eleman(x, y, kenar=40.0, handle=""):
    return {"merkez": [x, y], "kisa_kenar": kenar, "uzun_kenar": kenar, "handle": handle}


def test_ayni_planin_dort_kopyasi_tek_sinifta_toplanir():
    rng = random.Random(3)
    plan = [(rng.uniform(0, 3000), rng.uniform(0, 2000)) for _ in range(14)]
    elemanlar = [_eleman(x + k * 9000.0, y, handle=f"{k}-{i}") for k in range(4) for i, (x, y) in enumerate(plan)]
    elemanlar += [_eleman(x, y - 9000.0, handle=f"d{i}") for i, (x, y) in enumerate(izgara(4, 4, 500.0))]
    sonuc = dikey_kume_denetimi(elemanlar)
    assert sorted(k["eleman_adedi"] for k in sonuc["kumeler"]) == [14, 14, 14, 14, 16]
    assert len(sonuc["iliskiler"]) == 6
    (sinif,) = sonuc["tekrar_siniflari"]
    assert len(sinif["kumeler"]) == 4 and not sinif["aynali"] and not sinif["donmus"]
    assert sinif["en_buyuk_sapma_orani"] < 1e-9


# ---- through the engine -------------------------------------------------------------------------

def _analiz(tmp_path, ciz):
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 5
    ciz(doc.modelspace())
    kaynak = tmp_path / "kaynak.dxf"
    doc.saveas(kaynak)
    once = kaynak.read_bytes()
    with KatPaftasi(str(kaynak), birim_zorla="cm", kapsam_onayli=True) as pafta:
        rapor = pafta.temizle(tmp_path / "cikti.dxf")
    assert kaynak.read_bytes() == once
    kodlar = {}
    for bulgu in rapor.bulgular:
        kodlar.setdefault(bulgu.kod, []).append(bulgu)
    return rapor, kodlar


def _kolon(msp, x, y, k=40.0):
    msp.add_lwpolyline([(x, y), (x + k, y), (x + k, y + k), (x, y + k)], close=True, dxfattribs={"layer": "KOLON"})


def test_uc_kopya_plan_tek_tekrar_bulgusu_verir_ve_eleman_silinmez(tmp_path):
    rng = random.Random(9)
    plan = [(rng.uniform(0, 3000), rng.uniform(0, 2000)) for _ in range(12)]

    def ciz(msp):
        for k in range(3):
            for x, y in plan:
                _kolon(msp, x + k * 9000.0, y)
    rapor, kodlar = _analiz(tmp_path, ciz)
    assert rapor.kolon_sayisi == 36 and len(rapor.dikey_elemanlar) == 36
    (ayrik,) = kodlar["DIKEY_KUMELER_AYRIK"]
    (tekrar,) = kodlar["DIKEY_KUME_DUZEN_TEKRARI"]
    assert tekrar.detay["kumeler"] == [1, 2, 3] and "12" in tekrar.mesaj
    assert "DIKEY_KUME_OLCEKLI_KOPYA" not in kodlar and "DIKEY_KUME_AYRIMI_BELIRSIZ" not in kodlar
    assert len(rapor.dikey_kume_denetimi["iliskiler"]) == 3


def test_esikteki_ayrim_bulgu_olarak_bildirilir(tmp_path):
    def ciz(msp):
        for x, y in izgara(6, 5, 500.0) + izgara(6, 5, 500.0, ox=3500.0):
            _kolon(msp, x, y)
    rapor, kodlar = _analiz(tmp_path, ciz)
    assert "DIKEY_KUMELER_AYRIK" not in kodlar
    assert kodlar["DIKEY_KUME_AYRIMI_BELIRSIZ"]
    assert all(b.detay["eleman_adedi"] == 30 for b in kodlar["DIKEY_KUME_AYRIMI_BELIRSIZ"])


def test_homometrik_duzenler_tekrar_sayilmaz():
    """Astra B01: two arrangements with the same multiset of pairwise distances (24-gon,
    {0,1,4,6} and {0,1,3,7} plus their antipodes) are not congruent; only A/A repeats."""
    import math
    from itertools import combinations
    from pafta.tutarlilik import dikey_kume_denetimi

    a, b = ([i + j for j in (0, 12) for i in t] for t in ([0, 1, 4, 6], [0, 1, 3, 7]))
    kiris = lambda s: sorted(min(y - x, 24 - y + x) for x, y in combinations(s, 2))  # noqa: E731
    assert kiris(a) == kiris(b)

    def iliski(ikinci):
        dizi = []
        for k, s in enumerate([a, ikinci]):
            for i in s:
                z = i * math.pi / 12
                dizi.append(dict(merkez=[k * 7000 + 1000 * math.cos(z), 1000 * math.sin(z)],
                                 geometrik_sekil="DIKDORTGEN", kisa_kenar=40, uzun_kenar=40,
                                 handle=str(len(dizi)), olcu_guveni="KESIN"))
        return [r["tur"] for r in dikey_kume_denetimi(dizi)["iliskiler"]]

    assert iliski(a) == ["DUZEN_TEKRARI"]
    assert iliski(b) == []
