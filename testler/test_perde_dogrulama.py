"""Wall engine verification on synthetic drawings (docs §60).

Expected records come from the parameters the drawing was made with
(``tools.perde_audit``). Tests named "bugünkü davranış" pin an open finding:
they record today's output, not the wanted one.
"""
import math
import random

import ezdxf
import pytest

from pafta import perde
from pafta.birim import Ayar
from pafta.perde import (
    _ayni_geometri_arama_hucreleri,
    _geometri_ayni,
    _nokta_hucreleri,
    perdeleri_isle,
)
from pafta.perde_etiket import perde_katmani_onerisi
from tools.perde_audit import FAMILIES, canonical, check, run, scenario

ORACLE_FAMILIES = sorted(set(FAMILIES) - {"crowd"})


@pytest.mark.parametrize("aile", ORACLE_FAMILIES)
@pytest.mark.parametrize("tekrar", range(10))
def test_perde_kayitlari_cizim_parametreleriyle_uyusur(aile, tekrar):
    doc, _params, beklenen = scenario(610000 + 1000 * ORACLE_FAMILIES.index(aile) + tekrar, aile)
    assert check(run(doc, beklenen), beklenen) == []


def _acik_cift(aci, oteleme, ters=False):
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    c, s = math.cos(math.radians(aci)), math.sin(math.radians(aci))
    nokta = lambda x, y: (c * x - s * y + oteleme[0], s * x + c * y + oteleme[1])
    for sira, y in enumerate((0, 30)):
        a, b = nokta(0, y), nokta(300, y)
        if ters and sira:
            a, b = b, a
        msp.add_line(a, b, dxfattribs={"layer": "PERDE"})
    msp.add_text("PB1 30/300", dxfattribs={"layer": "YAZI", "height": 10, "insert": nokta(100, 10)})
    return perdeleri_isle(doc, msp, ["PERDE"], Ayar.olustur("cm"), duzelt=False)


@pytest.mark.parametrize("aci", [45.0, 135.0, 225.0, 315.0])
@pytest.mark.parametrize("ters", [False, True])
def test_kosegen_acik_cift_otelemeden_bagimsiz_bulunur(aci, ters):
    """On a diagonal rounding decides each face's orientation; the pair must not depend on it."""
    rng = random.Random(int(aci) + ters)
    for _ in range(40):
        sonuc = _acik_cift(aci, (rng.uniform(-1e6, 1e6), rng.uniform(-1e6, 1e6)), ters)
        assert [p.tur for p in sonuc.perdeler] == ["LINE_PAIR"]
        assert sonuc.perdeler[0].kalinlik == pytest.approx(30, abs=1e-6)
        assert sonuc.perdeler[0].uzunluk == pytest.approx(300, abs=1e-6)


@pytest.mark.parametrize("alt_yuz_ucu, ust_yuz_ucu", [
    (0.0, math.nextafter(30.0, 0.0)),
    (math.nextafter(0.0, -1.0), 30.0),
    (-1e-13, 30.0),
])
def test_yataya_bir_adim_uzak_yuz_esini_bulur(alt_yuz_ucu, ust_yuz_ucu):
    """A direction a hair below zero degrees is in the same bin as zero."""
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    msp.add_line((0, 0), (300, alt_yuz_ucu), dxfattribs={"layer": "PERDE"})
    msp.add_line((0, 30), (300, ust_yuz_ucu), dxfattribs={"layer": "PERDE"})
    msp.add_text("PB1 30/300", dxfattribs={"layer": "YAZI", "height": 10, "insert": (100, 10)})
    sonuc = perdeleri_isle(doc, msp, ["PERDE"], Ayar.olustur("cm"), duzelt=False)
    assert [p.tur for p in sonuc.perdeler] == ["LINE_PAIR"]


def test_ters_yonlu_yuzler_arasindaki_cizgi_cifti_yine_engeller():
    """The orientation fix does not relax the "no line between the faces" rule."""
    rng = random.Random(3)
    for _ in range(20):
        oteleme = (rng.uniform(-1e6, 1e6), rng.uniform(-1e6, 1e6))
        c = s = math.sqrt(0.5)
        nokta = lambda x, y: (-c * x - s * y + oteleme[0], s * x - c * y + oteleme[1])
        doc = ezdxf.new("R2010")
        msp = doc.modelspace()
        for a, b in (((0, 0), (300, 0)), ((300, 30), (0, 30)), ((50, 15), (250, 15))):
            msp.add_line(nokta(*a), nokta(*b), dxfattribs={"layer": "PERDE"})
        msp.add_text("PB1 30/300", dxfattribs={"layer": "YAZI", "height": 10, "insert": nokta(100, 10)})
        sonuc = perdeleri_isle(doc, msp, ["PERDE"], Ayar.olustur("cm"), duzelt=False)
        assert all(p.tur == "LINE" for p in sonuc.perdeler)


def _ortak_katman(kur):
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    kur(msp)
    sonuc = perdeleri_isle(doc, msp, [], Ayar.olustur("cm"), duzelt=False, ortak_katmanlar=["DUSEY"])
    assert len(sonuc.geometrik_adaylar) == 1
    return sorted(str(rel["entity_turu"]) for rel in sonuc.geometrik_adaylar[0]["kaynak_iliskileri"])


L_KESIT = [(0, 0), (300, 0), (300, 30), (30, 30), (30, 200), (0, 200)]


def test_ortak_katmanda_polyline_ve_hatch_ayni_sinirda_ikisi_de_raporlanir():
    def kur(msp):
        msp.add_lwpolyline(L_KESIT, close=True, dxfattribs={"layer": "DUSEY"})
        msp.add_hatch(dxfattribs={"layer": "DUSEY"}).paths.add_polyline_path(L_KESIT, is_closed=True)
    assert _ortak_katman(kur) == ["HATCH", "LWPOLYLINE"]


def test_ortak_katmanda_dikdortgen_perde_adayinin_hatch_kaynagi_raporlanir():
    def kur(msp):
        kose = [(0, 0), (240, 0), (240, 30), (0, 30)]
        msp.add_lwpolyline(kose, close=True, dxfattribs={"layer": "DUSEY"})
        msp.add_hatch(dxfattribs={"layer": "DUSEY"}).paths.add_polyline_path(kose, is_closed=True)
    assert _ortak_katman(kur) == ["HATCH", "LWPOLYLINE"]


def test_line_dongusune_baglanan_hatch_bir_kez_raporlanir():
    def kur(msp):
        for a, b in zip(L_KESIT, L_KESIT[1:] + L_KESIT[:1]):
            msp.add_line(a, b, dxfattribs={"layer": "DUSEY"})
        msp.add_hatch(dxfattribs={"layer": "0"}).paths.add_polyline_path(L_KESIT, is_closed=True)
    assert _ortak_katman(kur) == ["HATCH"] + ["LINE"] * 6


@pytest.mark.parametrize("tekrar", range(6))
def test_ayni_geometri_izgarasi_tam_taramayla_ayni_sonucu_verir(tekrar, monkeypatch):
    doc, _params, _beklenen = scenario(620000 + tekrar, "crowd")
    izgarali = canonical(run(doc))
    monkeypatch.setattr(perde, "_ayni_geometri_arama_hucreleri", lambda points, cell: None)
    assert canonical(run(doc)) == izgarali


def test_ayni_sayilan_sinirlar_her_zaman_arama_hucrelerinde_bulunur():
    """Every boundary ``_geometri_ayni`` accepts has a point in a searched cell."""
    rng = random.Random(11)
    denenen = 0
    for _ in range(3000):
        buyukluk = 10 ** rng.uniform(-3, 9)
        boy = 10 ** rng.uniform(-2, 4)
        merkez = (rng.uniform(-1, 1) * buyukluk, rng.uniform(-1, 1) * buyukluk)
        a = [(merkez[0] + rng.uniform(0, boy), merkez[1] + rng.uniform(0, boy)) for _ in range(4)]
        olcek = max(max(math.dist(a[0], p) for p in a), 1.0)
        sapma = olcek * 1e-9 * rng.choice((0.0, 0.5, 0.99, 1.5))
        aci = rng.uniform(0, 2 * math.pi)
        b = [(x + sapma * math.cos(aci), y + sapma * math.sin(aci)) for x, y in a]
        # Same boundary in another cyclic order (CD-14: a shuffled vertex set is another boundary).
        k = rng.randrange(len(b))
        b = b[k:] + b[:k]
        if rng.random() < 0.5:
            b = b[::-1]
        if not _geometri_ayni(a, b):
            continue
        denenen += 1
        hucre = 10 ** rng.uniform(-6, 3)
        aranan = _ayni_geometri_arama_hucreleri(a, hucre)
        assert aranan is None or set(aranan) & _nokta_hucreleri(b, hucre)
    assert denenen > 1500


def test_sayilamayan_noktalar_tam_taramaya_duser():
    assert _ayni_geometri_arama_hucreleri([(float("nan"), 0.0), (1.0, 1.0)], 64.0) is None
    assert _ayni_geometri_arama_hucreleri([(float("inf"), 0.0), (1.0, 1.0)], 64.0) is None
    assert _ayni_geometri_arama_hucreleri([(0.0, 0.0), (1e30, 0.0)], 64.0) is None
    assert _nokta_hucreleri([(float("nan"), 0.0)], 64.0) is None
    assert _ayni_geometri_arama_hucreleri([(10.0, 10.0), (310.0, 10.0)], 64.0) == [(0, 0)]


def _oranli_dikdortgen(oran):
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    msp.add_lwpolyline([(0, 0), (25 * oran, 0), (25 * oran, 25), (0, 25)], close=True,
                       dxfattribs={"layer": "PERDE"})
    sonuc = perdeleri_isle(doc, msp, ["PERDE"], Ayar.olustur("cm"), duzelt=False)
    return sonuc.perdeler[0].sinif, [b.kod for b in sonuc.bulgular]


def test_bugunku_davranis_oran_bandi_ile_bulgu_esigi_arasinda_gerekcesiz_belirsiz():
    """Open finding: 5.994 <= ratio < 5.999 is uncertain with no ratio finding."""
    assert _oranli_dikdortgen(5.99) == ("BELIRSIZ", ["PERDE_ORAN_YETERSIZ"])
    assert _oranli_dikdortgen(5.9985) == ("BELIRSIZ", [])
    assert _oranli_dikdortgen(5.9995) == ("PERDE_ADAYI", [])


def _etiketli_duvarlar(metin_ekle):
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 5
    msp = doc.modelspace()
    c, s = math.cos(math.radians(21)), math.sin(math.radians(21))
    nokta = lambda x, y: (c * x - s * y, s * x + c * y)
    for n in range(6):
        for y in (0, 30):
            msp.add_line(nokta(n * 500, y), nokta(n * 500 + 300, y), dxfattribs={"layer": "Panel"})
        metin_ekle(msp, f"PB{n + 1} (30/300)", nokta(n * 500 + 50, 40), (c, s))
    return perde_katmani_onerisi(doc, 1.0).durum


def test_perde_katmani_onerisi_metin_yonunu_yon_vektorunden_de_okur():
    """Was an open finding of docs §60; closed in §62 (more in test_etiket_metin_okuma)."""
    donuk = lambda msp, metin, p, yon: msp.add_mtext(metin, dxfattribs={
        "char_height": 10, "insert": p, "rotation": 21})
    yon_vektorlu = lambda msp, metin, p, yon: msp.add_mtext(metin, dxfattribs={
        "char_height": 10, "insert": p, "text_direction": (yon[0], yon[1], 0)})
    assert _etiketli_duvarlar(donuk) == "ONERI"
    assert _etiketli_duvarlar(yon_vektorlu) == "ONERI"
