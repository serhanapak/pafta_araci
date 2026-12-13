"""Result-level consistency checks (pafta/tutarlilik.py).

The pure functions are tested on plain numbers; the end-to-end tests draw a
sheet and read the findings. Every scenario states the engineering result it
protects: no element is ever removed, a real second building is not called a
detail, and a label is compared only when its element is unambiguous.
"""
import math
import random

import ezdxf
import pytest

from pafta.kat import KatPaftasi
from pafta.tutarlilik import (
    ayrik_kumeler, dikey_kume_denetimi, kesit_etiketi_coz, kesit_etiketi_denetimi, kume_iliskisi,
)


def _eleman(x, y, kisa=40.0, uzun=40.0, handle=""):
    return {"merkez": [x, y], "kisa_kenar": kisa, "uzun_kenar": uzun, "handle": handle,
            "geometrik_sekil": "DIKDORTGEN", "olcu_guveni": "KESIN"}


def _plan(ox=0.0, oy=0.0, s=1.0, aci=0.0, ayna=False, adim=500.0, n=3, kisa=40.0, uzun=40.0, on_ek="p"):
    c, si = math.cos(math.radians(aci)), math.sin(math.radians(aci))
    sonuc = []
    for i in range(n):
        for j in range(n):
            x, y = i * adim * s, j * adim * 0.8 * s
            if ayna:
                x = -x
            sonuc.append(_eleman(ox + x * c - y * si, oy + x * si + y * c, kisa * s, uzun * s, f"{on_ek}{i}{j}"))
    return sonuc


def _ozet(elemanlar):
    d = dikey_kume_denetimi(elemanlar)
    return (sorted(k["eleman_adedi"] for k in d["kumeler"]),
            sorted((i["tur"], round(max(i["olcek_b_bolu_a"], 1 / i["olcek_b_bolu_a"]), 6)) for i in d["iliskiler"]))


# ---- groups -------------------------------------------------------------

def test_tek_plan_tek_kumedir():
    assert _ozet(_plan()) == ([], [])


def test_duzensiz_acikliklar_kume_ayirmaz():
    """A corridor between column rows (2 m beside 7 m spans) is one plan."""
    xs, ys = (0, 700, 900, 1600, 2300), (0, 200, 900, 1100)
    assert _ozet([_eleman(x, y) for x in xs for y in ys]) == ([], [])


def test_tek_basina_uzak_olmayan_kolon_ayrilmaz():
    """An entrance column one span away from the building stays in the plan."""
    assert _ozet(_plan() + [_eleman(1500.0, 400.0)]) == ([], [])


@pytest.mark.parametrize("olcek", [2.0, 0.5, 2.5, 4.0, 0.2])
def test_plan_ve_olcekli_detay(olcek):
    elemanlar = _plan() + _plan(ox=9000.0, s=olcek, on_ek="d")
    assert _ozet(elemanlar) == ([9, 9], [("OLCEKLI_KOPYA", max(olcek, 1 / olcek))])


@pytest.mark.parametrize("aci,ayna", [(0, False), (90, False), (37.5, False), (0, True), (211, True)])
def test_dondurulmus_ve_aynalanmis_detay(aci, ayna):
    elemanlar = _plan() + _plan(ox=9000.0, oy=300.0, s=2.0, aci=aci, ayna=ayna, on_ek="d")
    assert _ozet(elemanlar) == ([9, 9], [("OLCEKLI_KOPYA", 2.0)])


def test_iki_kat_plani_tekrar_olarak_bildirilir_kopya_olarak_degil():
    assert _ozet(_plan() + _plan(ox=6000.0, on_ek="k")) == ([9, 9], [("DUZEN_TEKRARI", 1.0)])


def test_ust_katta_kuculen_kesitler_yine_ayni_duzen():
    """Sections may shrink floor by floor; the layout is what repeats."""
    assert _ozet(_plan() + _plan(ox=6000.0, kisa=30.0, uzun=30.0, on_ek="k")) == ([9, 9], [("DUZEN_TEKRARI", 1.0)])


def test_iki_bagimsiz_yapi_iliskisiz_iki_kumedir():
    diger = [_eleman(8000.0 + x, y, 30.0, 60.0) for x, y in ((0, 0), (640, 0), (0, 410), (640, 410), (1300, 205))]
    assert _ozet(_plan() + diger) == ([5, 9], [])


def test_merkezleri_olcekli_ama_kesitleri_ayni_olan_kume_kopya_sayilmaz():
    """A larger building with the same column size is not an enlarged detail."""
    buyuk = _plan(ox=9000.0, s=2.0, on_ek="b")
    for e in buyuk:
        e["kisa_kenar"] = e["uzun_kenar"] = 40.0
    assert _ozet(_plan() + buyuk) == ([9, 9], [])


def test_lejant_kutulari_ayri_kume_ama_iliski_yok():
    lejant = [_eleman(3000.0 + i * 100, -800.0) for i in range(3)]
    assert _ozet(_plan() + lejant) == ([3, 9], [])


@pytest.mark.parametrize("oteleme", [0.0, 4.0e6, -7.5e8])
def test_buyuk_koordinat_otelemesi_sonucu_degistirmez(oteleme):
    elemanlar = _plan(ox=oteleme, oy=oteleme) + _plan(ox=oteleme + 9000.0, oy=oteleme, s=2.0, on_ek="d")
    assert _ozet(elemanlar) == ([9, 9], [("OLCEKLI_KOPYA", 2.0)])


@pytest.mark.parametrize("birim_carpani", [0.01, 1.0, 10.0])
def test_cizim_birimi_sonucu_degistirmez(birim_carpani):
    elemanlar = _plan() + _plan(ox=9000.0, s=2.0, on_ek="d")
    for e in elemanlar:
        e["merkez"] = [v * birim_carpani for v in e["merkez"]]
        e["kisa_kenar"] *= birim_carpani
        e["uzun_kenar"] *= birim_carpani
    assert _ozet(elemanlar) == ([9, 9], [("OLCEKLI_KOPYA", 2.0)])


def test_eleman_sirasi_sonucu_degistirmez():
    elemanlar = _plan() + _plan(ox=9000.0, s=2.0, on_ek="d") + [_eleman(30000.0 + i * 90, 0.0) for i in range(4)]
    beklenen = dikey_kume_denetimi(elemanlar)
    for tohum in range(8):
        karisik = list(elemanlar)
        random.Random(tohum).shuffle(karisik)
        assert dikey_kume_denetimi(karisik) == beklenen


def test_olcusu_dogrulanmamis_eleman_yeriyle_denetime_girer_ve_liste_degismez():
    """Contract change (Astra A05): an element whose section is not measured still has a
    place. It used to be left out, so a group of unmeasured elements was invisible; now it
    takes part with its centre and is counted as unmeasured in its group."""
    elemanlar = _plan() + [{"merkez": [9e4, 9e4], "kisa_kenar": None, "uzun_kenar": None, "handle": "x"}]
    kopya = [dict(e) for e in elemanlar]
    assert _ozet(elemanlar) == ([1, 9], [])
    assert sorted(k["kesiti_olculmeyen_adedi"] for k in dikey_kume_denetimi(elemanlar)["kumeler"]) == [0, 1]
    assert elemanlar == kopya
    merkezsiz = _plan() + [{"merkez": None, "kisa_kenar": 40.0, "uzun_kenar": 40.0, "handle": "y"}]
    assert _ozet(merkezsiz) == ([], [])


def test_uc_elemandan_az_kume_iliski_kurmaz():
    noktalar = [(0, 0), (500, 0), (9000, 0), (10000, 0)]
    assert kume_iliskisi([0, 1], [2, 3], noktalar, [40] * 2 + [80] * 2, [40] * 2 + [80] * 2) is None


def test_ayrik_kumeler_esit_kenarlarda_belirlidir():
    noktalar = [(float(i % 4) * 100, float(i // 4) * 100) for i in range(16)]
    assert ayrik_kumeler(noktalar, [10.0] * 16) == [list(range(16))]


# ---- section labels -------------------------------------------------------

@pytest.mark.parametrize("metin,beklenen", [
    ("S12 30/60", ("S12", 60.0, 30.0)), ("SZ01 (70/70)", ("SZ01", 70.0, 70.0)),
    ("P3 25x300", ("P3", 300.0, 25.0)), ("C4 500×500", ("C4", 500.0, 500.0)),
    ("S-7 50X50", ("S7", 50.0, 50.0)), ("s1 40/40", ("S1", 40.0, 40.0)),
    ("K101 25/50", None), ("KZ12 (25/60)", None), ("D4 d=12", None), ("30/60", None),
    ("N3 10/32", None), ("S12", None), ("ZEMİN KAT 1/50", None),
])
def test_kesit_etiketi_coz(metin, beklenen):
    assert kesit_etiketi_coz(metin) == beklenen


def _etiketli(yazilar, kenarlar=None, adim=500.0):
    elemanlar, etiketler = [], []
    for i, yazi in enumerate(yazilar):
        kisa, uzun = (kenarlar[i] if kenarlar else (40.0, 40.0))
        elemanlar.append(_eleman(i * adim, 0.0, kisa, uzun, f"e{i}"))
        if yazi:
            etiketler.append((i * adim + 25.0, 25.0, yazi, f"t{i}"))
    return elemanlar, etiketler


def test_uyumlu_etiketler_bulgu_uretmez():
    elemanlar, etiketler = _etiketli([f"S{i} 40/40" for i in range(8)])
    sonuc = kesit_etiketi_denetimi(elemanlar, etiketler, 1.0)
    assert (sonuc["uyusmazliklar"], sonuc["ortak_carpan"], sonuc["eslesen"], sonuc["bildirilmeyen_aday"]) == (
        [], None, 8, 0)
    assert sonuc["aileler"] == [{"aile": "S", "eslesen": 8, "uyumlu": 8, "aday": 0, "adlandirildi": True}]


def test_milimetre_yazilan_etiket_uyumludur():
    elemanlar, etiketler = _etiketli([f"C{i} 400x400" for i in range(8)])
    sonuc = kesit_etiketi_denetimi(elemanlar, etiketler, 1.0)
    assert not sonuc["uyusmazliklar"] and sonuc["ortak_carpan"] is None


def test_tek_uyusmaz_etiket_eleman_duzeyinde_bildirilir():
    yazilar = [f"S{i} 40/40" for i in range(8)]
    yazilar[3] = "S3 50/50"
    elemanlar, etiketler = _etiketli(yazilar)
    sonuc = kesit_etiketi_denetimi(elemanlar, etiketler, 1.0)
    assert [(u["handle"], u["etiket_handle"], u["tur"]) for u in sonuc["uyusmazliklar"]] == [("e3", "t3", "OLCU")]
    assert sonuc["ortak_carpan"] is None


def test_kenar_orani_uyusmazligi_olcekten_bagimsizdir():
    """30/60 written on a square section is wrong whatever the unit is."""
    yazilar = [f"S{i} 40/40" for i in range(6)]
    yazilar[2] = "S2 30/60"
    elemanlar, etiketler = _etiketli(yazilar)
    for cm_per_birim in (None, 1.0, 100.0):
        sonuc = kesit_etiketi_denetimi(elemanlar, etiketler, cm_per_birim)
        assert [(u["handle"], u["tur"]) for u in sonuc["uyusmazliklar"]] == [("e2", "KENAR_ORANI")]


def test_butun_etiketler_ayni_carpanla_ayrisirsa_tek_cizim_bulgusu():
    elemanlar, etiketler = _etiketli([f"S{i} 50/50" for i in range(9)])
    sonuc = kesit_etiketi_denetimi(elemanlar, etiketler, 1.0)
    assert sonuc["uyusmazliklar"] == []
    assert sonuc["ortak_carpan"]["etiket_adedi"] == 9
    assert sonuc["ortak_carpan"]["carpan"] == pytest.approx(1.25)


def test_olcek_guvenilmezken_ortak_carpan_iddiasi_yok_ama_sapan_eleman_bildirilir():
    yazilar = [f"S{i} 50/50" for i in range(9)]
    yazilar[4] = "S4 80/80"
    elemanlar, etiketler = _etiketli(yazilar)
    sonuc = kesit_etiketi_denetimi(elemanlar, etiketler, None)
    assert sonuc["ortak_carpan"] is None
    assert [u["handle"] for u in sonuc["uyusmazliklar"]] == ["e4"]


def test_cogu_etiket_uyusmuyorsa_iliski_guvenilmezdir_eleman_adlandirilmaz():
    """Wall labels beside columns (the walls are open lines, not elements):
    every pair disagrees, so proximity is not trusted and nothing is claimed."""
    elemanlar, etiketler = _etiketli([f"S{i} 25/{260 + 10 * i}" for i in range(6)], kenarlar=[(35.0, 90.0)] * 6)
    sonuc = kesit_etiketi_denetimi(elemanlar, etiketler, 1.0)
    assert sonuc["uyusmazliklar"] == [] and sonuc["bildirilmeyen_aday"] == 6


def test_uyusmazliklarin_payi_artinca_bildirim_kaybolmaz():
    """Contract change (Astra A07): three wrong labels among eight used to be hidden
    because they were more than a fifth of the labels. The five that agree show that the
    S labels of this drawing sit next to their elements; all three are reported."""
    yazilar = [f"S{i} 40/40" for i in range(8)]
    yazilar[1], yazilar[4], yazilar[6] = "S1 30/60", "S4 30/70", "S6 25/80"
    elemanlar, etiketler = _etiketli(yazilar)
    sonuc = kesit_etiketi_denetimi(elemanlar, etiketler, 1.0)
    assert [u["handle"] for u in sonuc["uyusmazliklar"]] == ["e1", "e4", "e6"] and sonuc["bildirilmeyen_aday"] == 0


def test_perde_etiketi_kolon_sinifli_elemanla_karsilastirilmaz():
    yazilar = [f"S{i} 40/40" for i in range(8)]
    yazilar[3] = "PB3 25/260"
    elemanlar, etiketler = _etiketli(yazilar)
    for e in elemanlar:
        e["sinif"] = "KOLON"
    sonuc = kesit_etiketi_denetimi(elemanlar, etiketler, 1.0)
    assert sonuc["uyusmazliklar"] == [] and sonuc["bildirilmeyen_aday"] == 0


def test_dikdortgende_kenar_sirasi_onemsizdir():
    elemanlar, etiketler = _etiketli(["S1 60/30", "S2 30/60"], kenarlar=[(30.0, 60.0), (30.0, 60.0)])
    assert kesit_etiketi_denetimi(elemanlar, etiketler, 1.0)["uyusmazliklar"] == []


def test_yuvarlama_payi_icindeki_fark_uyusmazlik_degildir():
    elemanlar, etiketler = _etiketli(["S1 30/60"], kenarlar=[(29.6, 60.4)])
    assert kesit_etiketi_denetimi(elemanlar, etiketler, 1.0)["uyusmazliklar"] == []


def test_iki_elemanin_ortasindaki_etiket_hicbirine_baglanmaz():
    elemanlar = [_eleman(0.0, 0.0, handle="a"), _eleman(60.0, 0.0, handle="b")]
    sonuc = kesit_etiketi_denetimi(elemanlar, [(30.0, 5.0, "S1 90/90", "t")], 1.0)
    assert sonuc == {"uyusmazliklar": [], "ortak_carpan": None, "eslesen": 0, "bildirilmeyen_aday": 0,
                     "aileler": [], "desteklenen_carpanlar": []}


def test_bir_elemana_yakin_iki_etiket_belirsizdir():
    elemanlar = [_eleman(0.0, 0.0, handle="a")]
    etiketler = [(25.0, 25.0, "S1 90/90", "t1"), (25.0, -27.0, "S2 40/40", "t2")]
    assert kesit_etiketi_denetimi(elemanlar, etiketler, 1.0)["eslesen"] == 0


def test_uzaktaki_etiket_baglanmaz():
    elemanlar = [_eleman(0.0, 0.0, handle="a")]
    assert kesit_etiketi_denetimi(elemanlar, [(61.0, 0.0, "S1 90/90", "t")], 1.0)["eslesen"] == 0


def test_kiris_etiketi_kolonla_karsilastirilmaz():
    elemanlar, etiketler = _etiketli(["K101 25/50", "S2 40/40"])
    sonuc = kesit_etiketi_denetimi(elemanlar, etiketler, 1.0)
    assert sonuc["eslesen"] == 1 and not sonuc["uyusmazliklar"]


def test_dikdortgen_olmayan_ya_da_olcusu_belirsiz_eleman_karsilastirilmaz():
    daire = _eleman(0.0, 0.0, 50.0, 50.0, "d") | {"geometrik_sekil": "DAIRE"}
    belirsiz = _eleman(500.0, 0.0, handle="b") | {"olcu_guveni": "BELIRSIZ"}
    etiketler = [(25.0, 25.0, "S1 90/90", "t1"), (525.0, 25.0, "S2 90/90", "t2")]
    assert kesit_etiketi_denetimi([daire, belirsiz], etiketler, 1.0)["eslesen"] == 0


def test_etiket_denetimi_oteleme_dondurme_ve_siradan_bagimsizdir():
    yazilar = [f"S{i} 40/40" for i in range(8)]
    yazilar[5] = "S5 30/70"
    elemanlar, etiketler = _etiketli(yazilar)
    beklenen = {u["handle"] for u in kesit_etiketi_denetimi(elemanlar, etiketler, 1.0)["uyusmazliklar"]}
    assert beklenen == {"e5"}
    c, s = math.cos(1.1), math.sin(1.1)

    def don(x, y):
        return (x * c - y * s + 3.0e7, x * s + y * c - 8.0e6)

    d_eleman = [e | {"merkez": list(don(*e["merkez"]))} for e in elemanlar]
    d_etiket = [(*don(x, y), m, h) for x, y, m, h in etiketler]
    random.Random(3).shuffle(d_eleman)
    random.Random(4).shuffle(d_etiket)
    assert {u["handle"] for u in kesit_etiketi_denetimi(d_eleman, d_etiket, 1.0)["uyusmazliklar"]} == beklenen


# ---- end to end ---------------------------------------------------------

def _kare(msp, x, y, w, h, aci=0.0, katman="KOLON"):
    c, s = math.cos(math.radians(aci)), math.sin(math.radians(aci))
    koseler = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    return msp.add_lwpolyline([(x + a * c - b * s, y + a * s + b * c) for a, b in koseler],
                              close=True, dxfattribs={"layer": katman})


def _analiz(tmp_path, ciz, birim="cm"):
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = {"mm": 4, "cm": 5, "m": 6}[birim]
    ciz(doc, doc.modelspace())
    kaynak = tmp_path / "kaynak.dxf"
    doc.saveas(kaynak)
    once = kaynak.read_bytes()
    with KatPaftasi(str(kaynak), birim_zorla=birim, kapsam_onayli=True) as pafta:
        rapor = pafta.temizle(tmp_path / "cikti.dxf")
    assert kaynak.read_bytes() == once
    kodlar = {}
    for bulgu in rapor.bulgular:
        kodlar.setdefault(bulgu.kod, []).append(bulgu)
    return rapor, kodlar


def _izgara(msp, ox=0.0, s=1.0, aci=0.0):
    for i in range(3):
        for j in range(3):
            _kare(msp, ox + i * 500 * s, j * 400 * s, 40 * s, 40 * s, aci)


def test_tek_plan_ek_bulgu_uretmez(tmp_path):
    rapor, kodlar = _analiz(tmp_path, lambda d, m: _izgara(m))
    assert rapor.kolon_sayisi == 9
    assert not {"DIKEY_KUMELER_AYRIK", "DIKEY_KUME_OLCEKLI_KOPYA", "DIKEY_KUME_DUZEN_TEKRARI"} & set(kodlar)
    denetim = rapor.dikey_kume_denetimi
    assert (denetim["kumeler"], denetim["iliskiler"], denetim["tekrar_siniflari"], denetim["esikte"],
            denetim["kararlar"]) == ([], [], [], [], [])
    assert denetim["olcutler"] == {"bosluk_aralik_orani": 2.0, "aralik_ceyregi": 0.75, "en_az_grup": 6,
                                   "benzerlik_toleransi": 1e-3, "olcek_ayni_toleransi": 1e-3}


def test_plan_ve_buyutulmus_detay_uyarir_ve_eleman_silmez(tmp_path):
    def ciz(d, m):
        _izgara(m)
        _izgara(m, ox=6000.0, s=2.0)
    rapor, kodlar = _analiz(tmp_path, ciz)
    assert rapor.kolon_sayisi == 18 and len(rapor.dikey_elemanlar) == 18
    assert len(kodlar["DIKEY_KUMELER_AYRIK"]) == 1
    (kopya,) = kodlar["DIKEY_KUME_OLCEKLI_KOPYA"]
    assert kopya.siddet == "UYARI" and kopya.detay["olcek_b_bolu_a"] == pytest.approx(2.0, rel=1e-6)
    ornekler = {h for k in kodlar["DIKEY_KUMELER_AYRIK"][0].detay["kumeler"] for h in k["ornek_handlelar"]}
    assert ornekler <= {e["handle"] for e in rapor.dikey_elemanlar}


def test_iki_kat_plani_tekrar_olarak_uyarir(tmp_path):
    def ciz(d, m):
        _izgara(m)
        _izgara(m, ox=5000.0)
    rapor, kodlar = _analiz(tmp_path, ciz)
    assert rapor.kolon_sayisi == 18
    assert "DIKEY_KUME_DUZEN_TEKRARI" in kodlar and "DIKEY_KUME_OLCEKLI_KOPYA" not in kodlar


def test_ic_ice_blokta_olcekli_detay(tmp_path):
    def ciz(d, m):
        kolon = d.blocks.new("K")
        _kare(kolon, 0, 0, 40, 40)
        plan = d.blocks.new("PLAN")
        for i in range(3):
            for j in range(3):
                plan.add_blockref("K", (i * 500, j * 400))
        m.add_blockref("PLAN", (0, 0))
        m.add_blockref("PLAN", (7000, 100), dxfattribs={"xscale": 2.5, "yscale": 2.5, "rotation": 20})
    rapor, kodlar = _analiz(tmp_path, ciz)
    assert rapor.kolon_sayisi == 18
    assert kodlar["DIKEY_KUME_OLCEKLI_KOPYA"][0].detay["olcek_b_bolu_a"] == pytest.approx(2.5, rel=1e-6)


def test_etiket_carpani_cizim_duzeyinde_bildirilir(tmp_path):
    def ciz(d, m):
        _izgara(m)
        for i in range(3):
            for j in range(3):
                m.add_text(f"S{i * 3 + j + 1} 50/50", dxfattribs={"height": 10}).set_placement((i * 500 + 25, j * 400 + 25))
    rapor, kodlar = _analiz(tmp_path, ciz)
    assert rapor.kolon_sayisi == 9
    assert kodlar["KESIT_ETIKETLERI_ORTAK_CARPAN"][0].detay["etiket_adedi"] == 9
    assert "KESIT_ETIKETI_UYUSMUYOR" not in kodlar


def test_tek_etiket_uyusmazligi_kaynak_geometri_ve_metni_gosterir(tmp_path):
    kayit = {}

    def ciz(d, m):
        for i in range(3):
            for j in range(3):
                govde = _kare(m, i * 500, j * 400, 30, 60, aci=15)
                yazi = "S5 40/40" if (i, j) == (1, 1) else f"S{i * 3 + j + 1} 30/60"
                if (i, j) == (2, 0):
                    metin = m.add_mtext(yazi, dxfattribs={"char_height": 10, "insert": (i * 500 + 30, j * 400 + 40)})
                else:
                    metin = m.add_text(yazi, dxfattribs={"height": 10})
                    metin.set_placement((i * 500 + 30, j * 400 + 30))
                if (i, j) == (1, 1):
                    kayit.update(govde=govde.dxf.handle, metin=metin.dxf.handle)
    rapor, kodlar = _analiz(tmp_path, ciz)
    assert rapor.kolon_sayisi == 9
    (bulgu,) = kodlar["KESIT_ETIKETI_UYUSMUYOR"]
    assert bulgu.handle == kayit["govde"] and bulgu.detay["etiket_handle"] == kayit["metin"]
    assert bulgu.detay["tur"] == "KENAR_ORANI" and bulgu.detay["etiket_metni"] == "S5 40/40"
    eleman = next(e for e in rapor.dikey_elemanlar if e["handle"] == kayit["govde"])
    assert (eleman["kisa_kenar"], eleman["uzun_kenar"]) == pytest.approx((30.0, 60.0))
    assert rapor.kesit_etiketi_denetimi["eslesen"] == 9


def test_uyumlu_etiketli_plan_bulgu_uretmez(tmp_path):
    def ciz(d, m):
        _izgara(m)
        for i in range(3):
            for j in range(3):
                m.add_text(f"S{i * 3 + j + 1} 40/40", dxfattribs={"height": 10}).set_placement((i * 500 + 25, j * 400 + 25))
    rapor, kodlar = _analiz(tmp_path, ciz)
    assert rapor.kesit_etiketi_denetimi["eslesen"] == 9
    assert not {"KESIT_ETIKETI_UYUSMUYOR", "KESIT_ETIKETLERI_ORTAK_CARPAN"} & set(kodlar)


# ---- cases added after the mutation run (T04, T06, T07 survived) -----------

def test_ayni_yaricap_profili_ama_farkli_sekil_iliski_degildir():
    """Four elements on a circle: a square and a rectangle share every
    centroid distance; only the pairwise distances tell them apart."""
    def cember(ox, acilar, on_ek):
        return [_eleman(ox + 1000 * math.cos(math.radians(a)), 1000 * math.sin(math.radians(a)), handle=f"{on_ek}{a}")
                for a in acilar]
    assert _ozet(cember(0.0, (0, 90, 180, 270), "a") + cember(20000.0, (0, 60, 180, 240), "b")) == ([4, 4], [])
    assert _ozet(cember(0.0, (0, 90, 180, 270), "a") + cember(20000.0, (10, 100, 190, 280), "b")) == (
        [4, 4], [("DUZEN_TEKRARI", 1.0)])


def test_etiket_kendisine_daha_yakin_elemana_aittir():
    elemanlar = [_eleman(0.0, 0.0, handle="uzak"), _eleman(70.0, 0.0, 10.0, 10.0, handle="yakin")]
    sonuc = kesit_etiketi_denetimi(elemanlar, [(60.0, 0.0, "S1 10/10", "t")], 1.0)
    assert sonuc["eslesen"] == 1


def test_ortak_carpan_yoksa_tek_uyusmazlik_da_adlandirilmaz():
    """Labels that agree on no common factor do not show that proximity works
    on this drawing, even if only one of them contradicts its section."""
    yazilar = [f"S{i} {30 + 7 * i}/{30 + 7 * i}" for i in range(10)]
    yazilar[4] = "S4 30/90"
    elemanlar, etiketler = _etiketli(yazilar)
    sonuc = kesit_etiketi_denetimi(elemanlar, etiketler, 1.0)
    # Under a trusted scale every one of the ten differs from its section; none agrees,
    # so the family has not shown that its labels belong to these elements.
    assert sonuc["uyusmazliklar"] == [] and sonuc["bildirilmeyen_aday"] == 10
    assert kesit_etiketi_denetimi(elemanlar, etiketler, None)["bildirilmeyen_aday"] == 1
