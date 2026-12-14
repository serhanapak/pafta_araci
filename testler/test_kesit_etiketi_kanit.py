"""Section labels against drawn sections: when is an element named? (pafta/tutarlilik.py, 2)

Which label belongs to which element is known from position only. The rule asks the
drawing, code family by code family, whether position works: a family with at least three
labels that agree with their sections has its disagreements reported, however many they
are; a family that never agrees is counted, and no element is named. These tests fix
both directions (a real mismatch is not hidden; a neighbour's label is not an alarm) on
drawings whose answer is known by construction. They say nothing about real sheets.
"""
import math
import random

import ezdxf
import pytest

from pafta.kat import KatPaftasi
from pafta.tutarlilik import (
    DESTEK_CARPAN_EN_AZ, ETIKET_AILE_EN_AZ, _desteklenen_carpanlar, kesit_etiketi_coz, kesit_etiketi_denetimi,
)


def eleman(x, y, kisa=40.0, uzun=40.0, handle="", sinif="KOLON", sekil="DIKDORTGEN", guven="KESIN"):
    return {"merkez": [x, y], "kisa_kenar": kisa, "uzun_kenar": uzun, "handle": handle,
            "geometrik_sekil": sekil, "olcu_guveni": guven, "sinif": sinif}


def cizim(yazilar, kenarlar=None, adim=500.0, siniflar=None):
    elemanlar, etiketler = [], []
    for i, yazi in enumerate(yazilar):
        kisa, uzun = kenarlar[i] if kenarlar else (40.0, 40.0)
        elemanlar.append(eleman(i * adim, 0.0, kisa, uzun, f"e{i}", siniflar[i] if siniflar else "KOLON"))
        if yazi:
            etiketler.append((i * adim + 25.0, 25.0, yazi, f"t{i}"))
    return elemanlar, etiketler


def adlar(sonuc):
    return [u["handle"] for u in sonuc["uyusmazliklar"]]


# ---- a mismatch is not hidden by other mismatches ------------------------------------------------

@pytest.mark.parametrize("cm", [None, 1.0])
@pytest.mark.parametrize("toplam", [4, 5, 6, 9, 10, 20])
def test_tek_yanlis_etiket_her_etiket_sayisinda_bildirilir(toplam, cm):
    """Astra's sequence: one 30/60 on a square among n labels was named with six labels
    and not with five. It is named from four labels on (three agree)."""
    yazilar = [f"S{i} 40/40" for i in range(toplam)]
    yazilar[1] = "S1 30/60"
    assert adlar(kesit_etiketi_denetimi(*cizim(yazilar), cm)) == ["e1"]


@pytest.mark.parametrize("yanlis", range(0, 8))
def test_yanlis_etiket_eklemek_var_olan_bildirimi_kaldirmaz(yanlis):
    """Ten labels, the first ``yanlis`` of them wrong: every wrong one is named as long as
    three labels agree; the set only grows."""
    yazilar = [f"S{i} 40/40" for i in range(10)]
    for i in range(yanlis):
        yazilar[i] = f"S{i} 30/{60 + 5 * i}"
    sonuc = kesit_etiketi_denetimi(*cizim(yazilar), 1.0)
    assert adlar(sonuc) == [f"e{i}" for i in range(yanlis)]
    assert sonuc["bildirilmeyen_aday"] == 0


def test_uyan_etiket_ucten_azsa_eleman_adlandirilmaz_ama_sayilir():
    assert ETIKET_AILE_EN_AZ == 3
    yazilar = ["S0 40/40", "S1 40/40", "S2 30/60", "S3 30/70"]
    sonuc = kesit_etiketi_denetimi(*cizim(yazilar), 1.0)
    assert adlar(sonuc) == [] and sonuc["bildirilmeyen_aday"] == 2
    assert sonuc["aileler"] == [{"aile": "S", "eslesen": 4, "uyumlu": 2, "aday": 2, "adlandirildi": False}]


# ---- a neighbour's label is not an alarm ---------------------------------------------------------

def test_hic_uymayan_aile_adlandirilmaz_uyan_ailenin_yanlisi_adlandirilir():
    """Columns with their own S labels; beside other columns the PB labels of walls that
    were not detected. The PB family never agrees: counted, not named. The single wrong S
    label is still reported: the PB noise does not hide it."""
    yazilar = [f"S{i} 40/40" for i in range(6)] + [f"PB{i} 25/{260 + 15 * i}" for i in range(12)]
    yazilar[2] = "S2 40/70"
    kenarlar = [(40.0, 40.0)] * 6 + [(25.0, 150.0)] * 12
    siniflar = ["KOLON"] * 6 + ["PERDE_ADAYI"] * 12
    sonuc = kesit_etiketi_denetimi(*cizim(yazilar, kenarlar, siniflar=siniflar), 1.0)
    assert adlar(sonuc) == ["e2"]
    assert sonuc["bildirilmeyen_aday"] == 12
    assert {a["aile"]: a["adlandirildi"] for a in sonuc["aileler"]} == {"PB": False, "S": True}
    (u,) = sonuc["uyusmazliklar"]
    assert u["tur"] == "KENAR_ORANI" and u["guven"] == "YUKSEK"
    assert u["gerekce"] == ["AILE_UYUMLU:5/6", "BIR_KENAR_UYUMLU"]


def test_tek_kenari_tutan_ama_ailesi_hic_uymayan_etiket_adlandirilmaz():
    """25 is both a common wall thickness and a common column width: one equal side is
    not enough to say that the label belongs to this element."""
    yazilar = [f"PB{i} 25/{300 + 10 * i}" for i in range(8)]
    sonuc = kesit_etiketi_denetimi(*cizim(yazilar, [(25.0, 150.0)] * 8, siniflar=["PERDE_ADAYI"] * 8), 1.0)
    assert adlar(sonuc) == [] and sonuc["bildirilmeyen_aday"] == 8


def test_olculemeyen_elemana_daha_yakin_etiket_komsu_dikdortgene_baglanmaz():
    """The label of a round column sits between it and a rectangular one, nearer to the
    round one. It used to be given to the rectangle (the circle was not a candidate)."""
    yazilar = [f"S{i} 40/40" for i in range(5)]
    elemanlar, etiketler = cizim(yazilar)
    elemanlar.append(eleman(2590.0, 0.0, None, None, "daire", sekil="DAIRE"))
    elemanlar.append(eleman(2680.0, 0.0, 40.0, 40.0, "komsu"))
    etiketler.append((2625.0, 0.0, "S9 60/60", "t9"))          # 35 from the circle, 55 from the rectangle
    sonuc = kesit_etiketi_denetimi(elemanlar, etiketler, 1.0)
    assert adlar(sonuc) == [] and sonuc["eslesen"] == 5
    # Without the circle the same label does belong to the rectangle, and is wrong.
    assert adlar(kesit_etiketi_denetimi([e for e in elemanlar if e["handle"] != "daire"], etiketler, 1.0)) == ["komsu"]


# ---- several scales on one sheet ------------------------------------------------------------------

def test_plan_ve_iki_kat_buyuk_detay_iki_olcek_olarak_kabul_edilir():
    """Six sections of the plan and four of a detail drawn twice as large, all labelled
    with the real size: two scales of the drawing, no mismatch."""
    yazilar = [f"S{i} 40/40" for i in range(10)]
    kenarlar = [(40.0, 40.0)] * 6 + [(80.0, 80.0)] * 4
    sonuc = kesit_etiketi_denetimi(*cizim(yazilar, kenarlar), None)
    assert adlar(sonuc) == []
    assert [(round(d["carpan"], 6), d["etiket_adedi"]) for d in sonuc["desteklenen_carpanlar"]] == [(0.5, 4), (1.0, 6)]


def test_tek_basina_iki_kat_buyuk_cizilmis_kesit_olcu_farki_olarak_bildirilir():
    yazilar = [f"S{i} 40/40" for i in range(7)]
    kenarlar = [(40.0, 40.0)] * 6 + [(80.0, 80.0)]
    sonuc = kesit_etiketi_denetimi(*cizim(yazilar, kenarlar), None)
    (u,) = sonuc["uyusmazliklar"]
    assert (u["handle"], u["tur"], u["guven"]) == ("e6", "OLCU", "ORTA")
    assert math.isclose(u["desteklenen_carpanlar"][0] / u["carpan"], 2.0)


def test_desteklenen_carpanlar_siradan_bagimsizdir():
    assert DESTEK_CARPAN_EN_AZ == 3
    rng = random.Random(2)
    degerler = [1.0, 1.001, 0.999, 1.0, 2.5, 2.5, 2.51, 7.0, 7.0, 3.3]
    beklenen = _desteklenen_carpanlar(degerler)
    assert [(round(c, 3), n) for c, n in beklenen] == [(1.0, 4), (2.503, 3)]
    for _ in range(20):
        rng.shuffle(degerler)
        assert _desteklenen_carpanlar(degerler) == beklenen


# ---- reading the label ----------------------------------------------------------------------------

@pytest.mark.parametrize("metin, beklenen", [
    ("CMK 120/250", None), ("CMK120/250", None), ("S1230/60", None), ("S12 30/60", ("S12", 60.0, 30.0)),
    ("S12(30/60)", ("S12", 60.0, 30.0)), ("SZ01 (70/70)", ("SZ01", 70.0, 70.0)), ("P-3  25x300", ("P3", 300.0, 25.0)),
])
def test_kod_numarasi_ile_ilk_olcu_bitisik_okunmaz(metin, beklenen):
    """"CMK 120/250" was read as the element CMK1 with the section 20/250."""
    assert kesit_etiketi_coz(metin) == beklenen


# ---- invariance -----------------------------------------------------------------------------------

def test_oteleme_donme_ayna_olcek_ve_sira_sonucu_degistirmez():
    rng = random.Random(8)
    yazilar = [f"S{i} 40/40" for i in range(9)] + [f"PB{i} 25/{250 + 20 * i}" for i in range(5)]
    yazilar[3], yazilar[7] = "S3 40/65", "S7 55/55"
    kenarlar = [(40.0, 40.0)] * 9 + [(25.0, 150.0)] * 5
    siniflar = ["KOLON"] * 9 + ["PERDE_ADAYI"] * 5
    elemanlar, etiketler = cizim(yazilar, kenarlar, siniflar=siniflar)
    referans = kesit_etiketi_denetimi(elemanlar, etiketler, None)
    assert sorted(adlar(referans)) == ["e3", "e7"] and referans["bildirilmeyen_aday"] == 5
    for _ in range(12):
        aci, olcek, ayna = rng.uniform(0, 360), 10 ** rng.uniform(-2, 2), rng.random() < 0.5
        kx, ky = rng.uniform(-1e6, 1e6), rng.uniform(-1e6, 1e6)
        c, s = math.cos(math.radians(aci)), math.sin(math.radians(aci))

        def d(x, y):
            x = -x if ayna else x
            return kx + olcek * (x * c - y * s), ky + olcek * (x * s + y * c)
        yeni_e = [{**e, "merkez": list(d(*e["merkez"])), "kisa_kenar": e["kisa_kenar"] * olcek,
                   "uzun_kenar": e["uzun_kenar"] * olcek} for e in elemanlar]
        yeni_t = [(*d(x, y), yazi, h) for x, y, yazi, h in etiketler]
        rng.shuffle(yeni_e)
        rng.shuffle(yeni_t)
        sonuc = kesit_etiketi_denetimi(yeni_e, yeni_t, None)
        assert sorted(adlar(sonuc)) == ["e3", "e7"] and sonuc["bildirilmeyen_aday"] == 5
        assert sorted((u["handle"], u["tur"], u["guven"]) for u in sonuc["uyusmazliklar"]) == sorted(
            (u["handle"], u["tur"], u["guven"]) for u in referans["uyusmazliklar"])


# ---- through the engine ---------------------------------------------------------------------------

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


def _kolon(msp, x, y, en, boy):
    msp.add_lwpolyline([(x - en / 2, y - boy / 2), (x + en / 2, y - boy / 2), (x + en / 2, y + boy / 2),
                        (x - en / 2, y + boy / 2)], close=True, dxfattribs={"layer": "KOLON"})


def test_motor_uyan_ailenin_yanlisini_adlandirir_uymayan_aileyi_bilgi_olarak_verir(tmp_path):
    def ciz(msp):
        for i in range(6):
            for j in range(2):
                x, y = i * 500.0, j * 450.0
                _kolon(msp, x, y, 40.0, 40.0)
                yazi = "S7 40/75" if (i, j) == (3, 1) else f"S{i}{j} 40/40"
                msp.add_text(yazi, dxfattribs={"height": 12.0, "insert": (x + 30.0, y + 30.0)})
    rapor, kodlar = _analiz(tmp_path, ciz)
    (bulgu,) = kodlar["KESIT_ETIKETI_UYUSMUYOR"]
    assert bulgu.siddet == "UYARI" and bulgu.detay["guven"] == "YUKSEK" and bulgu.detay["etiket_kodu"] == "S7"
    assert "KESIT_ETIKETI_DOGRULANAMADI" not in kodlar

    def ciz_komsu(msp):
        for i in range(6):
            _kolon(msp, i * 500.0, 0.0, 40.0, 40.0)
            msp.add_text(f"SB{i} 25/{260 + 10 * i}", dxfattribs={"height": 12.0, "insert": (i * 500.0 + 30.0, 30.0)})
    (tmp_path / "b").mkdir()
    rapor, kodlar = _analiz(tmp_path / "b", ciz_komsu)
    assert "KESIT_ETIKETI_UYUSMUYOR" not in kodlar
    (bilgi,) = kodlar["KESIT_ETIKETI_DOGRULANAMADI"]
    assert bilgi.siddet == "BILGI" and bilgi.detay["bildirilmeyen_aday"] == 6 and "SB" in bilgi.mesaj
    assert rapor.kolon_sayisi == 6


def test_baska_rolun_yazisi_gercek_uyusmazligi_gizlemez():
    """Astra B02: a wall label written on a column neither pairs with the column nor
    hides the column's own (mismatching) label; adding it changes nothing."""
    from pafta.tutarlilik import kesit_etiketi_denetimi

    def kos(yanlis_rol):
        e = [dict(merkez=[i * 500, 0], kisa_kenar=40, uzun_kenar=40, handle=str(i), sinif="KOLON",
                  geometrik_sekil="DIKDORTGEN", olcu_guveni="KESIN") for i in range(8)]
        l = [(500 * i + 20, 0, "S%d " % (i + 1) + ("30/60" if not i else "40/40"), str(i)) for i in range(8)]
        if yanlis_rol:
            l.append((0, 0, "P07 30/240", "wall"))
        z = kesit_etiketi_denetimi(e, l, 1)
        return z["eslesen"], [(u["handle"], u["etiket_handle"]) for u in z["uyusmazliklar"]]

    assert kos(False) == (8, [("0", "0")])
    assert kos(True) == kos(False)


def test_rolu_bilinmeyen_eleman_her_etiketle_eslesebilir():
    from pafta.tutarlilik import _eslestir
    assert _eslestir([(0, 0, 40)], [(5, 0), (50, 0)], None, [None], ["PERDE", "KOLON"]) == [(0, 0)]
    assert _eslestir([(0, 0, 40)], [(5, 0), (50, 0)], None, ["KOLON"], ["PERDE", "KOLON"]) == [(0, 1)]
