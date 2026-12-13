"""Plan overlap of vertical elements through the engine (Astra A01).

The column engine dropped only bit-identical copies: a copy shifted by 0.001 cm was a
second column without a word. These tests drive the column engine and the whole sheet
pipeline; the geometry itself is tested against exact references in ``test_ortusme.py``.

What must hold everywhere: nothing is deleted or merged, the counts keep meaning
"candidates", and an overlap deeper than the drawing tolerance is said out loud together
with the interval of separate elements the candidates can stand for.
"""
import json
import math

import ezdxf
import pytest

from pafta.birim import Ayar
from pafta.hata import AnalizIptalEdildi
from pafta.kat import KatPaftasi
from pafta.kolon import kolonlari_isle

ORTUSME_KODLARI = {"DIKEY_KONTUR_TEKRARI", "DIKEY_KONTUR_ORTUSUYOR", "DIKEY_SAYIM_ARALIGI",
                   "DIKEY_ORTUSME_OLCULEMEDI"}
BIRIM = {"mm": (4, 10.0), "cm": (5, 1.0), "m": (6, 0.01)}     # $INSUNITS, raw units per cm


def dikdortgen(x, y, w, h):
    return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]


def don(noktalar, aci, merkez=(0.0, 0.0)):
    c, s = math.cos(math.radians(aci)), math.sin(math.radians(aci))
    return [(merkez[0] + (x - merkez[0]) * c - (y - merkez[1]) * s,
             merkez[1] + (x - merkez[0]) * s + (y - merkez[1]) * c) for x, y in noktalar]


def kapali(msp, noktalar, katman="KOLON", donusum=None):
    if donusum is not None:
        noktalar = [donusum(p) for p in noktalar]
    return msp.add_lwpolyline(noktalar, close=True, dxfattribs={"layer": katman})


def analiz(tmp_path, ciz, birim="cm", **secenekler):
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = BIRIM[birim][0]
    ciz(doc, doc.modelspace())
    kaynak = tmp_path / "kaynak.dxf"
    doc.saveas(kaynak)
    once = kaynak.read_bytes()
    with KatPaftasi(str(kaynak), birim_zorla=birim, kapsam_onayli=True, **secenekler) as pafta:
        rapor = pafta.temizle(tmp_path / "cikti.dxf")
    assert kaynak.read_bytes() == once, "the source drawing was written to"
    kodlar = {}
    for bulgu in rapor.bulgular:
        kodlar.setdefault(bulgu.kod, []).append(bulgu)
    return rapor, kodlar


def siniflar(rapor):
    return {k: v for k, v in rapor.dikey_ortusme_denetimi["sinif_sayilari"].items() if v}


def aralik(rapor):
    sayim = rapor.dikey_ortusme_denetimi["sayim"]
    return sayim["en_az"], sayim["en_cok"]


def iki_kolon(kayma, olcek=1.0, oteleme=(0.0, 0.0)):
    def ciz(doc, msp):
        for x in (0.0, kayma):
            kapali(msp, [(oteleme[0] + px * olcek, oteleme[1] + py * olcek)
                         for px, py in dikdortgen(x, 0.0, 40.0, 40.0)])
    return ciz


# --- Astra's series ------------------------------------------------------------------------------

# shift in cm -> (columns, class, finding code, separate elements at least)
ASTRA_SERISI = [
    (0.0, 1, None, None, 1),
    (0.001, 2, "AYNI_KONTUR", "DIKEY_KONTUR_TEKRARI", 1),
    (0.1, 2, "AYNI_KONTUR", "DIKEY_KONTUR_TEKRARI", 1),
    (1.0, 2, "AYNI_KONTUR", "DIKEY_KONTUR_TEKRARI", 1),
    (5.0, 2, "KAYMIS_KOPYA", "DIKEY_KONTUR_ORTUSUYOR", 1),
    (20.0, 2, "KAYMIS_KOPYA", "DIKEY_KONTUR_ORTUSUYOR", 1),
    (38.5, 2, "KAYMIS_KOPYA", "DIKEY_KONTUR_ORTUSUYOR", 1),
    (39.0, 2, None, None, 2),       # 1 cm deep: exactly the tolerance, a contact
    (39.5, 2, None, None, 2),
    (40.0, 2, None, None, 2),       # edge to edge: no common area at all
    (45.0, 2, None, None, 2),
]


@pytest.mark.parametrize("birim", sorted(BIRIM))
@pytest.mark.parametrize("kayma, kolon, sinif, kod, en_az", ASTRA_SERISI)
def test_kaydirilmis_kopya_pafta_duzeyinde_sessiz_kalmaz(tmp_path, birim, kayma, kolon, sinif, kod, en_az):
    rapor, kodlar = analiz(tmp_path, iki_kolon(kayma, BIRIM[birim][1]), birim)
    assert rapor.kolon_sayisi == kolon and len(rapor.dikey_elemanlar) == kolon
    assert rapor.cakisik_kolon_silinen == (1 if kayma == 0.0 else 0)
    assert ("KOLON_CAKISIK" in kodlar) == (kayma == 0.0)
    assert siniflar(rapor) == ({sinif: 1} if sinif else {})
    assert aralik(rapor) == (en_az, kolon)
    assert rapor.dikey_ortusme_denetimi["tolerans_ham"] == pytest.approx(BIRIM[birim][1])
    if kod is None:
        assert not ORTUSME_KODLARI & set(kodlar)
        assert rapor.dikey_ortusme_denetimi["tolerans_ici_temas"] == (1 if kayma in (39.0, 39.5) else 0)
        assert all("ortusme_grubu" not in e for e in rapor.dikey_elemanlar)
        return
    assert {k for k in kodlar if k in ORTUSME_KODLARI} == {kod, "DIKEY_SAYIM_ARALIGI"}
    (grup,), (sayim,) = kodlar[kod], kodlar["DIKEY_SAYIM_ARALIGI"]
    assert grup.siddet == sayim.siddet == "UYARI"
    assert grup.detay["eleman_adedi"] == 2 and grup.detay["sinif_sayilari"] == {sinif: 1}
    assert grup.handle in {e["handle"] for e in rapor.dikey_elemanlar}
    assert sayim.detay["aday"] == 2 and sayim.detay["en_az"] == 1 and sayim.detay["en_cok"] == 2
    assert [e["ortusme_grubu"] for e in rapor.dikey_elemanlar] == [1, 1]
    (cift,) = rapor.dikey_ortusme_denetimi["ciftler"]
    assert cift["sinif"] == sinif and cift["ayni_katman"] and cift["grup"] == 1
    assert cift["kayma"] == pytest.approx(kayma * BIRIM[birim][1], rel=1e-6)
    assert cift["sekil_farki"] == pytest.approx(0.0, abs=1e-9 * BIRIM[birim][1])


@pytest.mark.parametrize("kayma, sinif", [(0.0, None), (0.001, "AYNI_KONTUR"), (0.1, "AYNI_KONTUR"),
                                          (1.0, "AYNI_KONTUR"), (5.0, "KAYMIS_KOPYA"), (20.0, "KAYMIS_KOPYA"),
                                          (45.0, None)])
def test_kolon_motoru_kendi_ciktisinda_da_bildirir(kayma, sinif):
    """Astra's probe called the column engine directly: it must speak there as well."""
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    iki_kolon(kayma)(doc, msp)
    sonuc = kolonlari_isle(doc, msp, ["KOLON"], Ayar.olustur("cm"), duzelt=False)
    kodlar = [b.kod for b in sonuc.bulgular]
    assert len(sonuc.kolonlar) == (1 if kayma == 0.0 else 2)
    if sinif is None:
        assert not ORTUSME_KODLARI & set(kodlar)
        assert sonuc.ortusme_denetimi["ciftler"] == []
    else:
        beklenen = "DIKEY_KONTUR_TEKRARI" if sinif == "AYNI_KONTUR" else "DIKEY_KONTUR_ORTUSUYOR"
        assert [k for k in kodlar if k in ORTUSME_KODLARI] == [beklenen, "DIKEY_SAYIM_ARALIGI"]
        assert sonuc.ortusme_denetimi["sayim"]["en_az"] == 1
    # The sheet pipeline checks columns and walls together and switches this pass off.
    kapali_sonuc = kolonlari_isle(doc, msp, ["KOLON"], Ayar.olustur("cm"), duzelt=False, ortusme_denetimi=False)
    assert kapali_sonuc.ortusme_denetimi == {} and not ORTUSME_KODLARI & {b.kod for b in kapali_sonuc.bulgular}


def test_pafta_duzeyinde_bulgular_bir_kez_uretilir_ve_hicbir_sey_silinmez(tmp_path):
    rapor, kodlar = analiz(tmp_path, iki_kolon(0.1))
    assert len(kodlar["DIKEY_KONTUR_TEKRARI"]) == 1 and len(kodlar["DIKEY_SAYIM_ARALIGI"]) == 1
    cikti = ezdxf.readfile(tmp_path / "cikti.dxf")
    assert len(cikti.modelspace().query('LWPOLYLINE[layer=="KOLON"]')) == 2
    assert rapor.cakisik_kolon_silinen == 0 and rapor.gecersiz_kolon_silinen == 0
    # The report stays valid JSON (no NaN or infinity) and the console report names the finding.
    kayit = json.loads(rapor.to_json())
    assert kayit["dikey_ortusme_denetimi"]["sayim"] == {"aday": 2, "en_az": 1, "en_az_ust": 1, "en_az_kesin": True,
                                                        "en_cok": 2, "ortusen_eleman": 2, "grup": 1}
    assert kayit["dikey_elemanlar"][0]["ortusme_grubu"] == 1
    metin = rapor.konsol_raporu()
    assert "DIKEY_KONTUR_TEKRARI" in metin and "DIKEY_SAYIM_ARALIGI" in metin


# --- how the copy is drawn -----------------------------------------------------------------------

def test_cizim_sirasi_baslangic_kosesi_ve_yon_sonucu_degistirmez(tmp_path):
    taban = dikdortgen(0.0, 0.0, 40.0, 60.0)
    kopya = [(x + 0.3, y - 0.2) for x, y in taban]
    sunumlar = [kopya, kopya[2:] + kopya[:2], kopya[::-1], kopya[1:] + kopya[:1]]
    sonuclar = []
    for i, sunum in enumerate(sunumlar):
        for once_kopya in (False, True):
            def ciz(doc, msp, sunum=sunum, once_kopya=once_kopya):
                for halka in ((sunum, taban) if once_kopya else (taban, sunum)):
                    kapali(msp, halka)
            dizin = tmp_path / f"s{i}{int(once_kopya)}"
            dizin.mkdir()
            rapor, kodlar = analiz(dizin, ciz)
            (cift,) = rapor.dikey_ortusme_denetimi["ciftler"]
            sonuclar.append((siniflar(rapor), aralik(rapor), round(cift["alan"], 9), round(cift["derinlik"], 9),
                             round(cift["kayma"], 9), sorted(k for k in kodlar if k in ORTUSME_KODLARI)))
    assert sonuclar[0][0] == {"AYNI_KONTUR": 1} and sonuclar[0][1] == (1, 2)
    assert all(s == sonuclar[0] for s in sonuclar)


def test_acik_cizilmis_kopya_da_yakalanir(tmp_path):
    def ciz(doc, msp):
        kapali(msp, dikdortgen(0.0, 0.0, 40.0, 40.0))
        halka = [(x + 0.2, y + 0.2) for x, y in dikdortgen(0.0, 0.0, 40.0, 40.0)]
        msp.add_lwpolyline(halka + [halka[0]], close=False, dxfattribs={"layer": "KOLON"})
    rapor, kodlar = analiz(tmp_path, ciz)
    assert rapor.kolon_sayisi == 2 and siniflar(rapor) == {"AYNI_KONTUR": 1} and aralik(rapor) == (1, 2)


@pytest.mark.parametrize("aci", [7.0, 30.0, 45.0, 90.0])
def test_dondurulmus_kopya(tmp_path, aci):
    def ciz(doc, msp):
        taban = dikdortgen(0.0, 0.0, 40.0, 60.0)
        kapali(msp, taban)
        kapali(msp, don(taban, aci, (20.0, 30.0)))
    rapor, kodlar = analiz(tmp_path, ciz)
    assert rapor.kolon_sayisi == 2 and aralik(rapor) == (1, 2)
    assert siniflar(rapor) == {"KAYMIS_KOPYA": 1} and "DIKEY_KONTUR_ORTUSUYOR" in kodlar
    (cift,) = rapor.dikey_ortusme_denetimi["ciftler"]
    assert abs(cift["donme"]) == pytest.approx(aci, abs=1e-6) and cift["aynali"] is False
    assert cift["kayma"] == pytest.approx(0.0, abs=1e-9)


def test_aynalanmis_kopya(tmp_path):
    l_kesit = [(0.0, 0.0), (80.0, 0.0), (80.0, 25.0), (25.0, 25.0), (25.0, 60.0), (0.0, 60.0)]
    def ciz(doc, msp):
        kapali(msp, l_kesit)
        kapali(msp, [(70.0 - x, y) for x, y in l_kesit])      # mirror image, laid over the first
    rapor, kodlar = analiz(tmp_path, ciz)
    assert rapor.kolon_sayisi == 2 and siniflar(rapor) == {"KAYMIS_KOPYA": 1} and aralik(rapor) == (1, 2)
    (cift,) = rapor.dikey_ortusme_denetimi["ciftler"]
    assert cift["aynali"] is True and cift["sekil_farki"] == pytest.approx(0.0, abs=1e-9)


def test_farkli_katmandaki_kopya(tmp_path):
    """The real case found on a sheet: the same outlines on two column layers."""
    def ciz(doc, msp):
        for i in range(4):
            kapali(msp, dikdortgen(i * 500.0, 0.0, 40.0, 60.0), "KOLON")
            kapali(msp, [(x + 0.004, y) for x, y in dikdortgen(i * 500.0, 0.0, 40.0, 60.0)], "KOLON-YENI")
    rapor, kodlar = analiz(tmp_path, ciz, secimler={"KOLON": ["KOLON", "KOLON-YENI"]})
    assert rapor.kolon_sayisi == 8 and siniflar(rapor) == {"AYNI_KONTUR": 4} and aralik(rapor) == (4, 8)
    assert len(kodlar["DIKEY_KONTUR_TEKRARI"]) == 4 and len(kodlar["DIKEY_SAYIM_ARALIGI"]) == 1
    assert all(c["ayni_katman"] is False for c in rapor.dikey_ortusme_denetimi["ciftler"])
    assert sorted(e["ortusme_grubu"] for e in rapor.dikey_elemanlar) == [1, 1, 2, 2, 3, 3, 4, 4]


# --- sections of every kind ----------------------------------------------------------------------

def test_daire_kolonlar(tmp_path):
    def ciz(doc, msp):
        for i in range(4):          # four ordinary columns: the circles are columns, not marker dots
            kapali(msp, dikdortgen(-2000.0 - i * 500.0, 0.0, 40.0, 40.0))
        for x, kayma in ((0.0, 0.5), (500.0, 10.0), (1000.0, 49.5), (1500.0, 60.0)):
            msp.add_circle((x, 0.0), 25.0, dxfattribs={"layer": "KOLON"})
            msp.add_circle((x + kayma, 0.0), 25.0, dxfattribs={"layer": "KOLON"})
    rapor, kodlar = analiz(tmp_path, ciz)
    assert rapor.kolon_sayisi == 12
    # 0.5 apart: the same outline; 10 apart: the same section at another place; lens 0.5 deep:
    # a contact; 60 apart: nothing in common.
    assert siniflar(rapor) == {"AYNI_KONTUR": 1, "KAYMIS_KOPYA": 1}
    assert rapor.dikey_ortusme_denetimi["tolerans_ici_temas"] == 1 and aralik(rapor) == (10, 12)


def test_daire_ve_dikdortgen_ic_ice_ya_da_kismi(tmp_path):
    def ciz(doc, msp):
        for i in range(4):
            kapali(msp, dikdortgen(-2000.0 - i * 500.0, 0.0, 40.0, 40.0))
        kapali(msp, dikdortgen(-20.0, -30.0, 40.0, 60.0))
        msp.add_circle((0.0, 0.0), 24.0, dxfattribs={"layer": "KOLON"})       # sticks out 4 on both sides
        kapali(msp, dikdortgen(480.0, -30.0, 40.0, 60.0))
        msp.add_circle((500.0, 0.0), 15.0, dxfattribs={"layer": "KOLON"})     # wholly inside
    rapor, kodlar = analiz(tmp_path, ciz)
    assert rapor.kolon_sayisi == 8 and siniflar(rapor) == {"IC_ICE": 1, "KISMI_ORTUSME": 1}
    assert aralik(rapor) == (6, 8) and len(kodlar["DIKEY_KONTUR_ORTUSUYOR"]) == 2
    kismi = next(c for c in rapor.dikey_ortusme_denetimi["ciftler"] if c["sinif"] == "KISMI_ORTUSME")
    # Widest disc in rectangle ∩ circle: 40 across; the circle reaches 4 outside the rectangle,
    # the rectangle's corner hypot(20, 30) - 24 outside the circle.
    assert kismi["derinlik"] == pytest.approx(40.0, rel=1e-9)
    assert sorted((kismi["tasma_a"], kismi["tasma_b"])) == pytest.approx([4.0, math.hypot(20.0, 30.0) - 24.0], rel=1e-9)


def test_duzensiz_kesitler(tmp_path):
    l_kesit = [(0.0, 0.0), (90.0, 0.0), (90.0, 30.0), (30.0, 30.0), (30.0, 90.0), (0.0, 90.0)]
    def ciz(doc, msp):
        kapali(msp, l_kesit)
        kapali(msp, dikdortgen(20.0, 20.0, 40.0, 40.0))          # over the inner corner: 10 deep in each leg
        kapali(msp, [(x + 1000.0, y) for x, y in l_kesit])
        kapali(msp, dikdortgen(1030.5, 30.5, 40.0, 40.0))        # in the notch, clear of the L by 0.5
        kapali(msp, [(x + 2000.0, y) for x, y in l_kesit])
        kapali(msp, dikdortgen(2029.5, 29.5, 40.0, 40.0))        # 0.5 into both legs: a contact
    rapor, kodlar = analiz(tmp_path, ciz)
    assert rapor.kolon_sayisi == 6 and siniflar(rapor) == {"KISMI_ORTUSME": 1}
    assert rapor.dikey_ortusme_denetimi["tolerans_ici_temas"] == 1 and aralik(rapor) == (5, 6)
    (cift,) = rapor.dikey_ortusme_denetimi["ciftler"]
    # Square ∩ L is itself an L with 10-wide legs 40 long: area 700, widest disc 10(4 - 2√2) across.
    assert cift["alan"] == pytest.approx(700.0, rel=1e-12)
    assert cift["derinlik"] == pytest.approx(10.0 * (4.0 - 2.0 * math.sqrt(2.0)), rel=1e-9) and cift["derinlik_kesin"]


def test_ic_ice_konturlar_bir_grup_olur(tmp_path):
    """A column, the plaster line around it and a jacket outline: three candidates, one place."""
    def ciz(doc, msp):
        kapali(msp, dikdortgen(0.0, 0.0, 30.0, 70.0))
        k = dikdortgen(-1.0, -1.0, 32.0, 72.0)
        for a, b in zip(k, k[1:] + k[:1]):
            msp.add_line(a, b, dxfattribs={"layer": "KOLON"})
        kapali(msp, dikdortgen(-15.0, -15.0, 60.0, 100.0))
        kapali(msp, dikdortgen(600.0, 0.0, 30.0, 70.0))
    rapor, kodlar = analiz(tmp_path, ciz)
    assert rapor.kolon_sayisi == 4
    # The line runs 1 outside the column on every side, so its corner is √2 from the column's:
    # more than the tolerance, hence nested and not "the same outline". Both lie in the jacket.
    assert siniflar(rapor) == {"IC_ICE": 3}
    ic = next(c for c in rapor.dikey_ortusme_denetimi["ciftler"]
              if {c["a"]["geometri_turu"], c["b"]["geometri_turu"]} == {"POLYLINE", "LINE_LOOP"}
              and min(c["a"]["alan"], c["b"]["alan"]) == pytest.approx(2100.0))
    assert sorted((ic["tasma_a"], ic["tasma_b"])) == pytest.approx([0.0, math.sqrt(2.0)], abs=1e-9)
    (grup,) = kodlar["DIKEY_KONTUR_ORTUSUYOR"]
    assert grup.detay["eleman_adedi"] == 3 and aralik(rapor) == (2, 4)
    assert sorted(e.get("ortusme_grubu", 0) for e in rapor.dikey_elemanlar) == [0, 1, 1, 1]


def test_perde_ve_kolon_birlikte_denetlenir(tmp_path):
    def ciz(doc, msp):
        kapali(msp, dikdortgen(0.0, 0.0, 300.0, 25.0), "PERDE")
        kapali(msp, dikdortgen(280.0, -7.5, 40.0, 40.0), "KOLON")       # 20 into the wall's end
        kapali(msp, dikdortgen(1000.0, 0.0, 300.0, 25.0), "PERDE")
        kapali(msp, dikdortgen(1300.0, -7.5, 40.0, 40.0), "KOLON")      # flush against the end
    rapor, kodlar = analiz(tmp_path, ciz)
    assert len(rapor.dikey_elemanlar) == 4
    assert siniflar(rapor) == {"KISMI_ORTUSME": 1} and aralik(rapor) == (3, 4)
    (cift,) = rapor.dikey_ortusme_denetimi["ciftler"]
    assert {cift["a"]["katman"], cift["b"]["katman"]} == {"PERDE", "KOLON"} and cift["ayni_katman"] is False
    assert cift["alan"] == pytest.approx(20.0 * 25.0) and cift["derinlik"] == pytest.approx(20.0)


def test_blok_icindeki_kolon_kopyasi(tmp_path):
    def ciz(doc, msp):
        blok = doc.blocks.new("KOL")
        blok.add_lwpolyline(dikdortgen(-20.0, -20.0, 40.0, 40.0), close=True, dxfattribs={"layer": "KOLON"})
        msp.add_blockref("KOL", (0.0, 0.0), dxfattribs={"layer": "KOLON"})
        msp.add_blockref("KOL", (0.4, 0.3), dxfattribs={"layer": "KOLON"})
        msp.add_blockref("KOL", (500.0, 0.0), dxfattribs={"layer": "KOLON"})
        msp.add_blockref("KOL", (512.0, 0.0), dxfattribs={"layer": "KOLON", "rotation": 30.0})
    rapor, kodlar = analiz(tmp_path, ciz)
    assert rapor.kolon_sayisi == 4 and rapor.blok_kolon_sayisi == 4
    assert siniflar(rapor) == {"AYNI_KONTUR": 1, "KAYMIS_KOPYA": 1} and aralik(rapor) == (2, 4)


# --- genuinely different elements are left alone -------------------------------------------------

def test_yakin_ama_ayri_elemanlar_bulgu_uretmez(tmp_path):
    def ciz(doc, msp):
        kapali(msp, dikdortgen(0.0, 0.0, 40.0, 40.0))
        kapali(msp, dikdortgen(40.5, 0.0, 40.0, 40.0))            # 0.5 clear
        kapali(msp, dikdortgen(81.0, 0.0, 40.0, 40.0))
        kapali(msp, dikdortgen(121.0, 0.0, 40.0, 40.0))           # edge to edge
        kapali(msp, dikdortgen(160.5, 0.0, 40.0, 40.0))           # 0.5 into its neighbour
        kapali(msp, don(dikdortgen(300.0, 0.0, 40.0, 40.0), 45.0, (300.0, 0.0)))
        kapali(msp, dikdortgen(300.0 + 0.2, -60.0, 40.0, 60.0 - 0.2))   # corner of the turned square just above
    rapor, kodlar = analiz(tmp_path, ciz)
    assert rapor.kolon_sayisi == 7 and len(rapor.dikey_elemanlar) == 7
    assert not ORTUSME_KODLARI & set(kodlar)
    assert siniflar(rapor) == {} and aralik(rapor) == (7, 7)
    assert rapor.dikey_ortusme_denetimi["tolerans_ici_temas"] == 1
    assert rapor.dikey_ortusme_denetimi["olculemeyen"] == []


def test_zincir_ve_ayri_gruplar_sayim_araligi(tmp_path):
    def ciz(doc, msp):
        for kayma in (0.0, 15.0, 30.0):                 # a chain: first and third are 10 deep in each other
            kapali(msp, dikdortgen(kayma, 0.0, 40.0, 40.0))
        for kayma in (0.0, 0.2):
            kapali(msp, dikdortgen(1000.0 + kayma, 0.0, 40.0, 40.0))
        for i in range(5):
            kapali(msp, dikdortgen(2000.0 + i * 400.0, 0.0, 40.0, 40.0))
    rapor, kodlar = analiz(tmp_path, ciz)
    sayim = rapor.dikey_ortusme_denetimi["sayim"]
    assert sayim == {"aday": 10, "en_az": 7, "en_az_ust": 7, "en_az_kesin": True, "en_cok": 10,
                     "ortusen_eleman": 5, "grup": 2}
    assert siniflar(rapor) == {"AYNI_KONTUR": 1, "KAYMIS_KOPYA": 3}
    (metin,) = [b.mesaj for b in kodlar["DIKEY_SAYIM_ARALIGI"]]
    assert all(str(n) in metin for n in (10, 5, 2, 7))
    assert len(kodlar["DIKEY_KONTUR_ORTUSUYOR"]) == 1 and len(kodlar["DIKEY_KONTUR_TEKRARI"]) == 1


def test_uclari_ortusmeyen_zincir_tek_eleman_sayilmaz(tmp_path):
    """Three columns in a row, each drawn into the next but the first and third apart: the
    first and third cannot be the same column, so three candidates are two elements at least."""
    def ciz(doc, msp):
        for kayma in (0.0, 25.0, 50.0):
            kapali(msp, dikdortgen(kayma, 0.0, 40.0, 40.0))
    rapor, kodlar = analiz(tmp_path, ciz)
    assert rapor.kolon_sayisi == 3 and siniflar(rapor) == {"KAYMIS_KOPYA": 2}
    assert aralik(rapor) == (2, 3)
    (grup,) = rapor.dikey_ortusme_denetimi["gruplar"]
    assert (grup["eleman_adedi"], grup["ayri_eleman_en_az"], grup["ayri_eleman_en_az_kesin"]) == (3, 2, True)
    (bulgu,) = kodlar["DIKEY_KONTUR_ORTUSUYOR"]
    assert bulgu.detay["eleman_adedi"] == 3 and bulgu.detay["ayri_eleman_en_az"] == 2
    (sayim,) = kodlar["DIKEY_SAYIM_ARALIGI"]
    assert sayim.detay["en_az"] == 2 and sayim.detay["en_az_kesin"] is True


def test_icinde_iki_kolon_duran_kontur_sayimi_bire_indirmez(tmp_path):
    """One long outline with two columns drawn inside it: each column overlaps the long
    outline, the columns do not overlap each other. Whatever the long outline is, the two
    columns are two elements."""
    def ciz(doc, msp):
        kapali(msp, dikdortgen(0.0, 0.0, 400.0, 30.0))
        kapali(msp, dikdortgen(5.0, 5.0, 20.0, 20.0))
        kapali(msp, dikdortgen(375.0, 5.0, 20.0, 20.0))
        kapali(msp, dikdortgen(1000.0, 0.0, 40.0, 40.0))
    rapor, kodlar = analiz(tmp_path, ciz)
    assert len(rapor.dikey_elemanlar) == 4 and siniflar(rapor) == {"IC_ICE": 2}
    assert rapor.dikey_ortusme_denetimi["sayim"] == {"aday": 4, "en_az": 3, "en_az_ust": 3, "en_az_kesin": True,
                                                     "en_cok": 4, "ortusen_eleman": 3, "grup": 1}


# --- the same drawing somewhere else -------------------------------------------------------------

def karisik_cizim(donusum):
    def ciz(doc, msp):
        def k(noktalar, katman="KOLON"):
            kapali(msp, noktalar, katman, donusum)
        for i in range(5):
            k(dikdortgen(i * 600.0, 1500.0, 40.0, 60.0))
        k(dikdortgen(0.0, 0.0, 40.0, 60.0)); k(dikdortgen(0.4, 0.2, 40.0, 60.0))                # same outline
        k(dikdortgen(600.0, 0.0, 40.0, 60.0)); k(dikdortgen(612.0, 9.0, 40.0, 60.0))            # shifted copy
        k(dikdortgen(1200.0, 0.0, 40.0, 60.0)); k(don(dikdortgen(1200.0, 0.0, 40.0, 60.0), 25.0, (1220.0, 30.0)))
        k(dikdortgen(1800.0, 0.0, 30.0, 70.0)); k(dikdortgen(1785.0, -15.0, 60.0, 100.0))       # nested
        k(dikdortgen(2400.0, 0.0, 40.0, 40.0)); k(dikdortgen(2420.0, 25.0, 60.0, 30.0))         # partial
        k(dikdortgen(3000.0, 0.0, 40.0, 40.0)); k(dikdortgen(3039.0, 0.0, 40.0, 40.0))          # exactly the tolerance
        k(dikdortgen(3600.0, 0.0, 40.0, 40.0)); k(dikdortgen(3640.0, 0.0, 40.0, 40.0))          # edge to edge
        k(dikdortgen(0.0, 600.0, 300.0, 25.0), "PERDE"); k(dikdortgen(280.0, 592.5, 40.0, 40.0))
    return ciz


DONUSUMLER = {
    "oldugu_gibi": lambda p: p,
    "otelenmis": lambda p: (p[0] + 4.5e6, p[1] - 3.25e6),
    "buyuk_koordinat": lambda p: (p[0] + 4.5e8, p[1] + 5.0e7),
    "dondurulmus": lambda p: don([p], 37.0)[0],
    "dik_donmus": lambda p: (-p[1], p[0]),
    "aynali": lambda p: (-p[0], p[1]),
    "donmus_ve_otelenmis": lambda p: tuple(v + d for v, d in zip(don([p], -112.5)[0], (7.7e5, 1.3e6))),
}


@pytest.mark.parametrize("ad", sorted(DONUSUMLER))
def test_ayni_cizim_baska_yerde_ayni_kararlari_verir(tmp_path, ad):
    rapor, kodlar = analiz(tmp_path, karisik_cizim(DONUSUMLER[ad]))
    assert len(rapor.dikey_elemanlar) == 21
    assert siniflar(rapor) == {"AYNI_KONTUR": 1, "KAYMIS_KOPYA": 2, "IC_ICE": 1, "KISMI_ORTUSME": 2}
    assert rapor.dikey_ortusme_denetimi["tolerans_ici_temas"] == 1
    assert aralik(rapor) == (15, 21)
    assert rapor.dikey_ortusme_denetimi["olculemeyen"] == []
    assert len(kodlar["DIKEY_KONTUR_TEKRARI"]) == 1 and len(kodlar["DIKEY_KONTUR_ORTUSUYOR"]) == 5


@pytest.mark.parametrize("birim", sorted(BIRIM))
def test_birim_degisince_kararlar_degismez(tmp_path, birim):
    olcek = BIRIM[birim][1]
    rapor, kodlar = analiz(tmp_path, karisik_cizim(lambda p: (p[0] * olcek, p[1] * olcek)), birim)
    assert siniflar(rapor) == {"AYNI_KONTUR": 1, "KAYMIS_KOPYA": 2, "IC_ICE": 1, "KISMI_ORTUSME": 2}
    assert rapor.dikey_ortusme_denetimi["tolerans_ici_temas"] == 1 and aralik(rapor) == (15, 21)


# --- when the tolerance cannot tell ---------------------------------------------------------------

def test_yanlis_birimde_tolerans_elemandan_buyukse_karar_verilmez(tmp_path):
    """A drawing in metres read as centimetres: the 1-unit tolerance is larger than a 0.4-unit
    column, so "no deeper than the tolerance" would be said of a complete copy as well."""
    def ciz(doc, msp):
        for i in range(4):
            kapali(msp, dikdortgen(i * 5.0, 0.0, 0.4, 0.6))
        kapali(msp, dikdortgen(0.05, 0.0, 0.4, 0.6))
    rapor, kodlar = analiz(tmp_path, ciz, "cm")
    denetim = rapor.dikey_ortusme_denetimi
    if rapor.kolon_sayisi == 5:
        assert siniflar(rapor) == {} and denetim["tolerans_ici_temas"] == 0
        assert denetim["olculemeyen_nedenleri"]["TOLERANS_ELEMANI_AYIRT_ETMIYOR"] == 1
        (bulgu,) = kodlar["DIKEY_ORTUSME_OLCULEMEDI"]
        assert bulgu.detay["nedenler"]["TOLERANS_ELEMANI_AYIRT_ETMIYOR"] == 1
        assert aralik(rapor) == (5, 5)          # undecided pairs are not part of the interval
    else:
        pytest.fail(f"unexpected column count {rapor.kolon_sayisi}")


def test_iptal_ortusme_asamasinda_da_gecerlidir(monkeypatch):
    from pafta import ortusme
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    for i in range(150):
        kapali(msp, dikdortgen(i * 100.0, 0.0, 40.0, 40.0))
        kapali(msp, dikdortgen(i * 100.0 + 5.0, 0.0, 40.0, 40.0))
    durum = {"olculen": 0}
    asil = ortusme.ortusme_olc

    def sayan(*a, **k):
        durum["olculen"] += 1
        return asil(*a, **k)

    monkeypatch.setattr(ortusme, "ortusme_olc", sayan)
    with pytest.raises(AnalizIptalEdildi):
        kolonlari_isle(doc, msp, ["KOLON"], Ayar.olustur("cm"), duzelt=False,
                       iptal_kontrol=lambda: durum["olculen"] >= 1)
    assert 1 <= durum["olculen"] <= 64, "the stage must stop within one polling interval"


# --- every pair is on record ---------------------------------------------------------------------

def test_alan_paylasan_her_cift_uc_listeden_birindedir(tmp_path):
    rapor, _ = analiz(tmp_path, karisik_cizim(lambda p: p))
    denetim = rapor.dikey_ortusme_denetimi
    assert len(denetim["ciftler"]) == 6 and len(denetim["temaslar"]) == denetim["tolerans_ici_temas"] == 1
    (temas,) = denetim["temaslar"]
    # The pair drawn 39 apart: the common strip is 1 wide, exactly the tolerance.
    assert temas["derinlik"] == pytest.approx(1.0, rel=1e-12) and temas["alan"] == pytest.approx(40.0)
    assert temas["a"]["handle"] != temas["b"]["handle"]
    json.dumps(denetim, allow_nan=False)


def test_kararlar_iz_kaydina_duser(tmp_path):
    from pafta import iz

    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    for x in (0.0, 0.3, 39.4, 500.0):
        kapali(msp, dikdortgen(x, 0.0, 40.0, 40.0))
    with iz.izle(iz.Izleyici(motorlar=("ortusme",))) as izleyici:
        izli = kolonlari_isle(doc, msp, ["KOLON"], Ayar.olustur("cm"), duzelt=False)
    izsiz = kolonlari_isle(doc, msp, ["KOLON"], Ayar.olustur("cm"), duzelt=False)
    assert [b.kod for b in izli.bulgular] == [b.kod for b in izsiz.bulgular]      # tracing decides nothing
    assert izli.ortusme_denetimi["sinif_sayilari"] == izsiz.ortusme_denetimi["sinif_sayilari"]
    kararlar = sorted((k["karar"], k["neden"]) for k in izleyici.kayitlar)
    # 0 / 0.3: the same outline; 0 / 39.4 and 0.3 / 39.4: strips 0.6 and 0.9 wide, contacts.
    assert kararlar == [("bulgu", "AYNI_KONTUR"), ("temas", "TOLERANS_ICI_TEMAS"), ("temas", "TOLERANS_ICI_TEMAS")]
    kayit = next(k for k in izleyici.kayitlar if k["karar"] == "bulgu")
    assert kayit["esik"] == {"tolerans": 1.0} and kayit["olculen"]["derinlik"] == pytest.approx(39.7)
    assert len(kayit["handles"]) >= 2
