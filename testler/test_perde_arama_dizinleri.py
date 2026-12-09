"""The wall engine's search indexes return what the full comparisons returned (docs §63).

Four searches used to compare everything with everything: the partners of an
open face, the lines between two faces, the labels beside a pair and the
boundaries already kept on the shared column/wall layer. Each now asks a grid
or a sorted list for a superset of the possible matches and applies the
unchanged test to them. These tests switch the indexes off and require the
same output, and state the superset property on its own where it can be.
Synthetic drawings only.
"""
import math
import random
import types

import ezdxf
import pytest

from pafta import perde
from pafta.birim import Ayar, OlcekModeli
from pafta.perde import (
    _acik_cizgi_ciftleri,
    _hucre_araligi,
    _nokta_izgarasi,
    _simplify_boundary_vertices,
    _sinir_ayni,
    _SinirDizini,
    perdeleri_isle,
)
from tools.perde_audit import canonical

AYARLAR = {"cm": Ayar.olustur("cm", OlcekModeli("cm", 1.0)), "m": Ayar.olustur("m"),
           "mm": Ayar.olustur("mm")}
CARPAN = {"cm": 1.0, "m": 0.01, "mm": 10.0}


def _dizinleri_kapat(monkeypatch):
    """Every search compares with everything again, as before the indexes."""
    monkeypatch.setattr(perde, "_hucre_araligi", lambda *args, **kwargs: None)
    monkeypatch.setattr(_SinirDizini, "adaylar", lambda self, sade: range(len(self.sade)))


def _cizgi_kumesi(rng):
    """(unit, lines): faces at the width, length, angle and alignment limits."""
    birim = rng.choice(("cm", "cm", "m", "mm"))
    k = CARPAN[birim]
    tol, lo, hi = 1.0, 10.0, 80.0
    aci = rng.choice((0.0, math.pi / 2, math.pi / 4, 3 * math.pi / 4, math.radians(0.25),
                      math.radians(179.75), rng.uniform(0, math.pi), rng.uniform(0, math.pi)))
    ox = rng.choice((0.0, 0.0, 1e3, 1e5, 1e7, -3e6)) * rng.uniform(0.5, 1.0)
    oy = rng.choice((0.0, 0.0, 1e3, 1e5, 1e7, -3e6)) * rng.uniform(0.5, 1.0)
    c, s = math.cos(aci), math.sin(aci)
    nokta = lambda x, y: ((ox + c * x - s * y) * k, (oy + s * x + c * y) * k)
    sapma = lambda: rng.choice((0.0, 0.0, 1e-9, -1e-9, 0.5, -0.5, 0.999, -0.999, 1.001, -1.001))
    cizgiler, x0 = [], 0.0
    for _ in range(rng.randint(1, 10)):
        t = rng.choice((lo, hi, 25.0, 30.0, 40.0, lo - 1e-9, hi + 1e-9, 79.0, 81.0, 9.0))
        boy = rng.choice((90.0, 250.0, 300.0, 1200.0, rng.uniform(81, 2000), 3e5, 2e6))
        y0 = rng.choice((0.0, 0.0, rng.uniform(-200, 200)))
        yuzler = [((x0 + sapma(), y0), (x0 + boy + sapma(), y0)),
                  ((x0 + sapma(), y0 + t), (x0 + boy + sapma(), y0 + t))]
        tur = rng.random()
        if tur < 0.2:      # an L corner: one face longer by about one thickness
            yuzler[1] = ((x0, y0 + t), (x0 + boy + t + rng.choice((0.0, tol, tol + 1e-6, -0.5)), y0 + t))
        elif tur < 0.3:    # one start out of line
            yuzler[1] = ((x0 + rng.choice((tol, tol + 1e-6, t + tol, t + tol + 1e-6)), y0 + t),
                         (x0 + boy, y0 + t))
        elif tur < 0.4:    # one face at the 0.25 degree limit
            d = boy * math.tan(math.radians(rng.choice((0.2, 0.249, 0.251, 0.3))))
            yuzler[1] = ((x0, y0 + t), (x0 + boy, y0 + t + d))
        for a, b in yuzler:
            if rng.random() < 0.5:
                a, b = b, a
            cizgiler.append((nokta(*a), nokta(*b)))
        r = rng.random()
        if r < 0.3:        # a line between the faces, at a limit, outside, or coming from far away
            ya = y0 + rng.choice((t / 2, tol, tol + 1e-6, t - tol, t - tol - 1e-6, -5.0, t + 5.0))
            xa = rng.choice((x0 - 500.0, x0 + tol, x0 + boy / 2, x0 + boy - tol - 1e-6, x0 + boy + 5.0))
            xb = xa + rng.choice((85.0, 300.0, boy, 5 * boy))
            d = (xb - xa) * math.tan(math.radians(rng.choice((0.0, 0.0, 0.1, -0.2, 0.24))))
            cizgiler.append((nokta(xa, ya), nokta(xb, ya + d)))
        elif r < 0.45:     # a third face: more than one partner
            y3 = y0 + t + rng.choice((lo, 20.0, hi, t))
            cizgiler.append((nokta(x0, y3), nokta(x0 + boy, y3)))
        elif r < 0.5:      # the same line twice
            cizgiler.append(cizgiler[-1])
        x0 += rng.choice((0.0, boy + 5.0, boy + 200.0, boy / 2))
    for _ in range(rng.randint(0, 5)):
        a = (rng.uniform(-500, 3000), rng.uniform(-500, 500))
        g, boy = rng.uniform(0, math.pi), rng.uniform(50, 800)
        cizgiler.append((nokta(*a), nokta(a[0] + boy * math.cos(g), a[1] + boy * math.sin(g))))
    rng.shuffle(cizgiler)
    return birim, cizgiler


def _ciftler(birim, cizgiler):
    kayitlar = [types.SimpleNamespace(eksen=cizgi, no=no) for no, cizgi in enumerate(cizgiler)]
    return [(a.no, b.no, noktalar, kalinlik, boy, yuzler)
            for a, b, noktalar, kalinlik, boy, yuzler in _acik_cizgi_ciftleri(kayitlar, AYARLAR[birim])]


@pytest.mark.parametrize("parti", range(8))
def test_acik_cift_aramasi_izgarayla_ve_tam_taramayla_ayni(parti, monkeypatch):
    kumeler = [_cizgi_kumesi(random.Random(720000 + 1000 * parti + n)) for n in range(60)]
    izgarali = [_ciftler(birim, cizgiler) for birim, cizgiler in kumeler]
    assert sum(map(len, izgarali)) > 20          # the sets do contain pairs
    _dizinleri_kapat(monkeypatch)
    assert [_ciftler(birim, cizgiler) for birim, cizgiler in kumeler] == izgarali


def _baska_yazim(rng, noktalar):
    """The same closed boundary with another start, winding and a collinear vertex."""
    noktalar = list(noktalar)
    if rng.random() < 0.5:
        noktalar.reverse()
    k = rng.randrange(len(noktalar))
    noktalar = noktalar[k:] + noktalar[:k]
    if rng.random() < 0.3:
        i = rng.randrange(len(noktalar))
        a, b = noktalar[i], noktalar[(i + 1) % len(noktalar)]
        f = rng.uniform(0.2, 0.8)
        noktalar.insert(i + 1, (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
    return noktalar


def _karisik_cizim(rng):
    """Shared-layer boundaries in every representation, repeats, blocks and labelled pairs."""
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    ox, oy = rng.choice((0.0, 1e4, 1e7)), rng.choice((0.0, -2e4, 5e6))
    aci = rng.choice((0.0, 0.0, math.pi / 2, rng.uniform(0, math.pi)))
    c, s = math.cos(aci), math.sin(aci)
    don = lambda p: (ox + c * p[0] - s * p[1], oy + s * p[0] + c * p[1])
    blok = doc.blocks.new("B1")
    sekiller = []
    for _ in range(rng.randint(2, 12)):
        x, y = rng.choice((0, 1, 2, 3)) * 600.0, rng.choice((0, 1, 2)) * 600.0  # may coincide
        tur = rng.random()
        if tur < 0.55:
            w, h = rng.choice(((30, 200), (25, 300), (40, 40), (30, 70), (20, 119.9), (20, 120.0)))
            noktalar = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
        elif tur < 0.8:
            noktalar = [(x, y), (x + 200, y), (x + 200, y + 30), (x + 30, y + 30),
                        (x + 30, y + 150), (x, y + 150)]
        else:
            noktalar = [(x, y), (x + 120, y + 10), (x + 90, y + 80), (x + 10, y + 60)]
        sekiller.append(noktalar)
        katman = rng.choice(("KOLON", "KOLON", "KOLON", "PERDE", "0", "DIGER"))
        cizilen = [don(p) for p in _baska_yazim(rng, noktalar)]
        yazim = rng.random()
        if yazim < 0.4:
            msp.add_lwpolyline(cizilen, close=True, dxfattribs={"layer": katman})
        elif yazim < 0.65:
            msp.add_hatch(dxfattribs={"layer": katman}).paths.add_polyline_path(cizilen, is_closed=True)
        elif yazim < 0.8:
            for a, b in zip(cizilen, cizilen[1:] + cizilen[:1]):
                msp.add_line(a, b, dxfattribs={"layer": rng.choice(("KOLON", "KOLON", "PERDE"))})
        else:
            blok.add_lwpolyline(_baska_yazim(rng, noktalar), close=True,
                                dxfattribs={"layer": rng.choice(("KOLON", "0"))})
        if rng.random() < 0.5:                    # a second representation of a known boundary
            ikinci = [don(p) for p in _baska_yazim(rng, rng.choice(sekiller))]
            if rng.random() < 0.5:
                msp.add_hatch(dxfattribs={"layer": rng.choice(("0", "KOLON", "TARAMA"))}
                              ).paths.add_polyline_path(ikinci, is_closed=True)
            else:
                msp.add_lwpolyline(ikinci, close=True, dxfattribs={"layer": rng.choice(("KOLON", "PERDE"))})
    if len(blok):
        for _ in range(rng.randint(1, 3)):
            msp.add_blockref("B1", don((0, 0)), dxfattribs={
                "layer": rng.choice(("KOLON", "0")), "rotation": math.degrees(aci),
                "xscale": rng.choice((1.0, 1.0, -1.0))})
    for n in range(rng.randint(0, 8)):            # open pairs with labels around the window limits
        x, y = n * 700.0, 2500.0 + rng.choice((0.0, 400.0))
        t, boy = rng.choice((20.0, 25.0, 30.0)), rng.choice((250.0, 300.0))
        for yy in (y, y + t):
            msp.add_line(don((x, yy)), don((x + boy, yy)), dxfattribs={"layer": "PERDE"})
        for _ in range(rng.randint(0, 3)):
            tt, bb = rng.choice(((t, boy), (t, boy), (t + 5, boy), (t, boy + 50)))
            p = don((x + rng.choice((-t, 0, boy / 2, boy + t, boy + t + 1)),
                     y + rng.choice((-3 * t, -3 * t - 1, t / 2, 4 * t, 4 * t + 1, 5 * t))))
            msp.add_text(f"PB{rng.randint(1, 99)} ({int(tt)}/{int(bb)})", height=8,
                         dxfattribs={"insert": p})
    return doc


def _pafta(tohum):
    doc = _karisik_cizim(random.Random(tohum))
    return perdeleri_isle(doc, doc.modelspace(), ["PERDE"], AYARLAR["cm"], duzelt=False,
                          ortak_katmanlar=["KOLON"])


@pytest.mark.parametrize("parti", range(6))
def test_tam_perde_ciktisi_dizinlerle_ve_tam_taramayla_ayni(parti, monkeypatch):
    tohumlar = [730000 + 1000 * parti + n for n in range(25)]
    sonuclar = [_pafta(tohum) for tohum in tohumlar]
    dizinli = [canonical(sonuc) for sonuc in sonuclar]
    # The drawings do exercise merged sources and labelled pairs.
    assert any(len(aday["kaynak_iliskileri"]) > 1 for sonuc in sonuclar for aday in sonuc.geometrik_adaylar)
    assert any(perde_kaydi.tur == "LINE_PAIR" for sonuc in sonuclar for perde_kaydi in sonuc.perdeler)
    _dizinleri_kapat(monkeypatch)
    assert [canonical(_pafta(tohum)) for tohum in tohumlar] == dizinli


def test_ayni_sayilan_sinir_kose_dizininde_her_zaman_bulunur():
    """Superset property: whatever ``_sinir_ayni`` accepts, the index returns."""
    rng = random.Random(740000)
    esit = farkli = 0
    for _ in range(1500):
        olcek = rng.choice((0.01, 1.0, 30.0, 1e4))
        ox, oy = (rng.choice((0.0, 1e3, 1e7, -1e9)) for _ in range(2))
        w, h = rng.uniform(0.5, 20) * olcek, rng.uniform(0.5, 20) * olcek
        taban = [(ox, oy), (ox + w, oy), (ox + w, oy + h), (ox, oy + h)]
        if rng.random() < 0.4:
            taban = [(ox, oy), (ox + w, oy), (ox + w, oy + h / 3), (ox + w / 3, oy + h / 3),
                     (ox + w / 3, oy + h), (ox, oy + h)]
        dizin = _SinirDizini()
        konum = dizin.ekle(_simplify_boundary_vertices(taban))
        for _ in range(rng.randint(0, 5)):        # other boundaries around it
            dx, dy = rng.uniform(-3, 3) * w, rng.uniform(-3, 3) * h
            dizin.ekle(_simplify_boundary_vertices([(x + dx, y + dy) for x, y in taban]))
        boyut = max(w, h, 1.0)
        for sapma in (0.0, 2e-10 * boyut, 9e-10 * boyut, 1.1e-9 * boyut, 1e-7 * boyut, 1e-3 * boyut):
            diger = [(x + rng.uniform(-1, 1) * sapma, y + rng.uniform(-1, 1) * sapma)
                     for x, y in _baska_yazim(rng, taban)]
            if _sinir_ayni(taban, diger):
                esit += 1
                assert konum in dizin.adaylar(_simplify_boundary_vertices(diger))
            else:
                farkli += 1
    assert esit > 3000 and farkli > 1000


def test_kose_dizini_eklenme_sirasini_korur_ve_sayilamayani_hep_dondurur():
    dizin = _SinirDizini()
    kare = [(0.0, 0.0), (10.0, 0.0), (10.0, 10.0), (0.0, 10.0)]
    ilk = dizin.ekle(kare)
    bozuk = dizin.ekle([(math.nan, 0.0), (10.0, 0.0), (10.0, 10.0), (0.0, 10.0)])
    uzak = dizin.ekle([(500.0, 0.0), (510.0, 0.0), (510.0, 10.0), (500.0, 10.0)])
    ikinci = dizin.ekle(list(reversed(kare)))
    assert dizin.adaylar(kare) == [ilk, bozuk, ikinci]
    assert uzak not in dizin.adaylar(kare)
    # A boundary with unusable numbers is compared with everything.
    assert list(dizin.adaylar([(math.inf, 0.0), (1.0, 0.0), (1.0, 1.0)])) == [ilk, bozuk, uzak, ikinci]
    assert list(dizin.adaylar([])) == [ilk, bozuk, uzak, ikinci]


def test_sayilamayan_degerler_tam_taramaya_duser():
    assert _hucre_araligi(math.nan, 0.0, 1.0, 1.0, 10.0) is None
    assert _hucre_araligi(0.0, 0.0, math.inf, 1.0, 10.0) is None
    assert _hucre_araligi(0.0, 0.0, 1.0, 1.0, 0.0) is None
    assert _hucre_araligi(0.0, 0.0, 1e9, 1e9, 10.0) is None            # too many cells
    assert _hucre_araligi(-5.0, -5.0, 5.0, 5.0, 10.0) == [(-1, -1), (-1, 0), (0, -1), (0, 0)]
    assert _nokta_izgarasi([(0.0, 0.0), (math.inf, 1.0)], 10.0) is None
    assert _nokta_izgarasi([(0.0, 0.0)], math.nan) is None
    assert _nokta_izgarasi([(0.0, 0.0)], 0.0) is None
    assert _nokta_izgarasi([(1.0, 1.0), (25.0, -1.0), (2.0, 3.0)], 10.0) == {(0, 0): [0, 2], (2, -1): [1]}


def _duvar_ve_cizgi(ek_cizgi):
    kayitlar = [types.SimpleNamespace(eksen=eksen) for eksen in (
        ((0.0, 0.0), (300.0, 0.0)), ((0.0, 30.0), (300.0, 30.0)), ek_cizgi)]
    return _acik_cizgi_ciftleri(kayitlar, AYARLAR["cm"])


@pytest.mark.parametrize("ek_cizgi, engeller", [
    (((100.0, 15.0), (200.0, 15.0)), True),                 # inside the wall
    (((-5000.0, 15.0), (50.0, 15.0)), True),                # arrives from 50 m away
    (((-4e6, 15.0), (4e6, 15.0)), True),                    # longer than the grid samples
    # The rule reads the lateral position at the first end of the line (its
    # left end here). A 200 m line that starts inside the strip and has left
    # it by the time it reaches the wall still blocks; the mirror case does
    # not. The grid has to find the first and may not invent the second.
    (((-20000.0, 15.0), (150.0, 40.0)), True),
    (((-20000.0, 40.0), (150.0, 15.0)), False),
    (((-5000.0, 15.0), (-10.0, 15.0)), False),              # stops before the wall
    (((100.0, 45.0), (200.0, 45.0)), False),                # beside the wall
    (((100.0, 15.0), (100.0, 140.0)), False),               # crosses it
])
def test_yuzler_arasindaki_cizgi_uzaktan_gelse_de_cifti_engeller(ek_cizgi, engeller, monkeypatch):
    assert (len(_duvar_ve_cizgi(ek_cizgi)) == 0) is engeller
    _dizinleri_kapat(monkeypatch)
    assert (len(_duvar_ve_cizgi(ek_cizgi)) == 0) is engeller


def test_uzun_yuzun_ucundaki_es_bulunur():
    """An 80 m face pair: the far ends still line up within the tolerance."""
    kayitlar = [types.SimpleNamespace(eksen=eksen) for eksen in (
        ((0.0, 0.0), (8000.0, 0.0)), ((8000.0, 30.0), (0.0, 30.0)))]
    (_ilk, _ikinci, _noktalar, kalinlik, boy, _yuzler), = _acik_cizgi_ciftleri(kayitlar, AYARLAR["cm"])
    assert (kalinlik, boy) == (30.0, 8000.0)


def test_destekleyen_etiketlerden_cizimde_ilk_gelen_gerekceye_yazilir(monkeypatch):
    def kur():
        doc = ezdxf.new("R2010")
        msp = doc.modelspace()
        for n in range(40):                                  # labels far from the wall, before and after
            msp.add_text(f"PB{n + 50} (30/300)", height=8, dxfattribs={"insert": (5000.0 + 700 * n, 9000.0)})
        for y in (0.0, 30.0):
            msp.add_line((0.0, y), (300.0, y), dxfattribs={"layer": "PERDE"})
        msp.add_text("PB2 (30/300)", height=8, dxfattribs={"insert": (250.0, 100.0)})
        msp.add_text("PB1 (30/300)", height=8, dxfattribs={"insert": (20.0, 40.0)})
        return perdeleri_isle(doc, msp, ["PERDE"], AYARLAR["cm"], duzelt=False)

    dizinli = kur()
    cift, = [kayit for kayit in dizinli.perdeler if kayit.tur == "LINE_PAIR"]
    assert "PB2 (30/300)" in cift.sinif_gerekcesi and "PB1 (30/300)" not in cift.sinif_gerekcesi
    _dizinleri_kapat(monkeypatch)
    assert canonical(kur()) == canonical(dizinli)
