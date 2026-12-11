"""Property tests for the geometry layer (seeded random, stdlib only).

Each property states its mathematical justification. On failure the assertion
message carries the seed and parameters, so ``random.Random(seed)`` replays
the case. Seed ranges are given per test.
"""
from __future__ import annotations

import math
import random
from fractions import Fraction

import ezdxf
import pytest

from pafta import blok_gezgini as bg
from pafta import donusum, geometri, kirpma
from pafta.birim import CM_KARSILIGI, OlcekModeli
from testler.kahin.uretec import BOYUTLAR, U, buyukluk, ofset, yildiz

TOHUMLAR = range(0, 200)


def test_segment_poligon_mesafesi_negatif_degil_ve_sira_bagimsiz():
    """d(S, P) >= 0, and it does not depend on the direction of S nor on where/which way the
    ring of P is started: all describe the same point sets, and the distance between point
    sets is a set function. The float results may differ by the rounding of the projection
    formula only (bound 32u M + 4u d, test_kahin_duzlem); seeds 0..199."""
    for tohum in TOHUMLAR:
        rng = random.Random(tohum)
        ox, oy = ofset(rng)
        s = rng.choice(BOYUTLAR)
        p = yildiz(rng, rng.randint(3, 8), (ox, oy), 0.3 * s, s)
        a = (ox + rng.uniform(-3 * s, 3 * s), oy + rng.uniform(-3 * s, 3 * s))
        b = (ox + rng.uniform(-3 * s, 3 * s), oy + rng.uniform(-3 * s, 3 * s))
        d = geometri.segment_poligon_mesafesi((a, b), p)
        assert d is not None and d >= 0, (tohum, d)
        k = rng.randrange(len(p))
        sinir = 2 * (32 * U * buyukluk(a, b, *p) + 4 * U * d)
        for d2 in (geometri.segment_poligon_mesafesi((b, a), p),
                   geometri.segment_poligon_mesafesi((a, b), p[k:] + p[:k]),
                   geometri.segment_poligon_mesafesi((a, b), p[::-1])):
            assert abs(d2 - d) <= sinir, (tohum, a, b, p, d, d2)


def test_kutu_durumu_alt_kutuya_monoton():
    """If a box is wholly inside (outside) the clip, so is every box contained in it: inclusion
    of point sets. SCA must never call a sub-box less certain in the opposite direction:
    big ICERIDE => small not DISARIDA, big DISARIDA => small not ICERIDE. Seeds 0..199 x 10."""
    for tohum in TOHUMLAR:
        rng = random.Random(tohum)
        ox, oy = ofset(rng)
        s = rng.choice(BOYUTLAR)
        p = yildiz(rng, rng.randint(3, 9), (ox, oy), 0.3 * s, s)
        for _ in range(10):
            cx, cy = ox + rng.uniform(-1.5 * s, 1.5 * s), oy + rng.uniform(-1.5 * s, 1.5 * s)
            g, y = s * rng.uniform(0, 0.5), s * rng.uniform(0, 0.5)
            buyuk = (cx - g, cy - y, cx + g, cy + y)
            kucuk = (cx - g * rng.random(), cy - y * rng.random(), cx + g * rng.random(), cy + y * rng.random())
            sb, sk = kirpma.kutu_durumu(buyuk, p), kirpma.kutu_durumu(kucuk, p)
            if sb == kirpma.ICERIDE:
                assert sk != kirpma.DISARIDA, (tohum, buyuk, kucuk, p)
            if sb == kirpma.DISARIDA:
                assert sk != kirpma.ICERIDE, (tohum, buyuk, kucuk, p)


def _rastgele_cizim(rng, gorunmez_orani=0.0):
    """Nested blocks (depth <= 3) with LINE/CIRCLE/constant ATTDEF and random flags."""
    doc = ezdxf.new()
    adlar = []
    for i in range(3):
        ad = f"B{i}"
        blok = doc.blocks.new(ad, base_point=(rng.uniform(-5, 5), rng.uniform(-5, 5)))
        for _ in range(rng.randint(1, 4)):
            e = blok.add_line((rng.uniform(-50, 50), rng.uniform(-50, 50)), (rng.uniform(-50, 50), rng.uniform(-50, 50)))
            if rng.random() < gorunmez_orani:
                e.dxf.invisible = 1
        c = blok.add_circle((rng.uniform(-9, 9), rng.uniform(-9, 9)), rng.uniform(1, 4))
        if rng.random() < gorunmez_orani:
            c.dxf.invisible = 1
        if rng.random() < 0.5:
            sabit = blok.add_attdef("SABIT", (0, 0), dxfattribs={"flags": 2, "height": 2.5})
            sabit.dxf.text = "K1"
            if rng.random() < gorunmez_orani:
                sabit.dxf.flags = 2 | 1                      # constant and invisible
        if adlar:
            r = blok.add_blockref(rng.choice(adlar), (rng.uniform(-80, 80), rng.uniform(-80, 80)),
                                  dxfattribs={"rotation": rng.uniform(0, 360), "xscale": rng.choice((1, 2, -1)),
                                              "yscale": rng.choice((1, 2, -1))})
            if rng.random() < gorunmez_orani:
                r.dxf.invisible = 1
        adlar.append(ad)
    ust = doc.modelspace().add_blockref(adlar[-1], (rng.uniform(-1e6, 1e6), rng.uniform(-1e6, 1e6)),
                                        dxfattribs={"rotation": rng.uniform(0, 360)})
    return doc, ust


def test_ayni_donusum_zinciri_ayni_wcs_noktasi():
    """A deterministic function of the same inputs gives the same floats: walking the same
    reference twice, and walking an identically built second drawing, must give bit-identical
    leaves (types, handles, chains, coordinates). Seeds 0..199."""
    for tohum in TOHUMLAR:
        def yuru():
            doc, ust = _rastgele_cizim(random.Random(tohum))
            cikti = []
            for o in bg.blok_yapraklari(ust):
                if isinstance(o, bg.Yaprak):
                    d = o.nesne.dxf
                    ad = {"LINE": ("start", "end"), "ATTDEF": ("insert",)}.get(o.tur, ("center",))
                    geo = tuple(c for a in ad for c in d.get(a))
                    cikti.append((o.tur, o.kaynak_handle, o.zincir, o.yerlesim, geo))
                else:
                    cikti.append((o.tur, o.neden, o.kaynak_handle, o.zincir))
            return cikti, doc, ust
        bir, doc, ust = yuru()
        iki, _, _ = yuru()
        assert bir == iki, tohum
        uc = [(o.tur, o.kaynak_handle) for o in bg.blok_yapraklari(ust) if isinstance(o, bg.Yaprak)]
        assert uc == [(t[0], t[1]) for t in bir if len(t) == 5], tohum


def test_gecerli_donusum_kaynak_kimligini_korur_ve_kaynagi_degistirmez():
    """Every leaf names the DEFINITION entity it was copied from (it exists in a block of the
    drawing and has the leaf's type or is the circle/outline it came from), its chain lists the
    handles of real references in nesting order, and the definitions are unchanged afterwards
    (the walker copies before it transforms). Seeds 0..199."""
    for tohum in TOHUMLAR:
        rng = random.Random(tohum)
        doc, ust = _rastgele_cizim(rng)
        tanimlar = {e.dxf.handle: e for blok in doc.blocks for e in blok}
        once = {h: (e.dxftype(), tuple(e.dxf.start) if e.dxftype() == "LINE" else None) for h, e in tanimlar.items()}
        for o in bg.blok_yapraklari(ust):
            if not isinstance(o, bg.Yaprak):
                continue
            assert o.kaynak_handle in tanimlar, (tohum, o.kaynak_handle)
            kaynak = tanimlar[o.kaynak_handle]
            assert o.tur == kaynak.dxftype() or (o.tur == "ELLIPSE" and kaynak.dxftype() == "CIRCLE"), (tohum, o.tur)
            assert o.zincir[0] == ust.dxf.handle, tohum
            for h in o.zincir[1:]:
                assert h in tanimlar and tanimlar[h].dxftype() == "INSERT", (tohum, h)
            assert o.nesne is not kaynak, tohum
        sonra = {h: (e.dxftype(), tuple(e.dxf.start) if e.dxftype() == "LINE" else None) for h, e in tanimlar.items()}
        assert once == sonra, tohum


def test_gorunmez_nesne_gorunur_yaprak_olmaz():
    """An entity with the invisible flag (group 60 = 1), a reference with it, or an invisible
    constant ATTDEF is not drawn, nor is anything below an invisible reference (a block is drawn
    through its reference). With the default policy no leaf may have an invisible source or an
    invisible reference on its chain. Seeds 0..199 with half of all entities invisible."""
    toplam_atlanan = 0
    for tohum in TOHUMLAR:
        rng = random.Random(tohum)
        doc, ust = _rastgele_cizim(rng, gorunmez_orani=0.5)
        tanimlar = {e.dxf.handle: e for blok in doc.blocks for e in blok}
        tanimlar[ust.dxf.handle] = ust
        for o in bg.blok_yapraklari(ust):
            if isinstance(o, bg.Atlanan):
                toplam_atlanan += o.neden == "gorunmez"
                continue
            kaynak = tanimlar[o.kaynak_handle]
            assert not int(kaynak.dxf.get("invisible", 0) or 0), (tohum, o.kaynak_handle)
            if kaynak.dxftype() == "ATTDEF":
                assert not kaynak.is_invisible, (tohum, o.kaynak_handle)
            for h in o.zincir:
                assert not int(tanimlar[h].dxf.get("invisible", 0) or 0), (tohum, h)
    assert toplam_atlanan > 50


@pytest.mark.parametrize("birim", sorted(CM_KARSILIGI))
def test_birim_donusumu_fiziksel_boyu_korur(birim):
    """OlcekModeli: a raw length L at f raw units per unit u is L / f * c(u) / c(t) in unit t, with
    c = cm per unit (mm 1/10, cm 1, m 100: exact decimals, NOT their binary approximations).
    SCA's float result is within 6u relative (four roundings + the 0.1 constant + slack for the
    squared path: 10u), round trips raw -> physical -> raw within 12u, and a length expressed in
    two units describes one physical size. Seeds 0..199."""
    kesin_cm = {"mm": Fraction(1, 10), "cm": Fraction(1), "m": Fraction(100)}
    for tohum in TOHUMLAR:
        rng = random.Random(tohum)
        f = 10.0 ** rng.uniform(-6, 6) * rng.choice((1.0, 1.0, 50.0, 0.02))
        model = OlcekModeli.acik_kalibrasyon(birim, f)
        L = 10.0 ** rng.uniform(-6, 8)
        for hedef in kesin_cm:
            kesin = Fraction(L) / Fraction(f) * kesin_cm[birim] / kesin_cm[hedef]
            sca = model.uzunluk_hamdan_fiziksele(L, hedef)
            assert abs(Fraction(sca) - kesin) <= 6 * Fraction(U) * kesin, (tohum, birim, hedef, f, L)
            alan = model.alan_hamdan_fiziksele(L, hedef)
            assert abs(Fraction(alan) - kesin * kesin / Fraction(L)) <= 10 * Fraction(U) * kesin * kesin / Fraction(L), \
                (tohum, birim, hedef, f, L)
            geri = model.uzunluk_fizikseldan_hama(sca, hedef)
            assert abs(geri - L) <= 12 * U * L, (tohum, birim, hedef, f, L, geri)
        cm = model.uzunluk_hamdan_fiziksele(L, "cm")
        mm = model.uzunluk_hamdan_fiziksele(L, "mm")
        assert abs(Fraction(mm) - 10 * Fraction(cm)) <= 12 * Fraction(U) * Fraction(mm), (tohum, f, L)


def test_sonlu_olmayan_koordinat_normal_sonuc_olarak_kabul_edilmez():
    """NaN/inf compare false with everything, so any threshold test silently passes or fails;
    a non-finite coordinate must end in an explicit refusal, never in a normal result."""
    for kotu in (math.nan, math.inf, -math.inf):
        kare = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        bozuk = [(0.0, 0.0), (kotu, 0.0), (1.0, 1.0), (0.0, 1.0)]
        assert geometri.basit_poligon_ozellikleri(bozuk) is None
        assert geometri.ortogonal_poligon_ozellikleri(bozuk) is None
        assert geometri.segment_poligon_mesafesi(((kotu, 0.0), (1.0, 2.0)), kare) is None
        assert kirpma.kutu_durumu((0.0, 0.0, kotu, 1.0), kare) == kirpma.COZULEMEDI
        assert geometri.koordinat_buyuklugu([(kotu, 1.0), (2.0, -3.0)]) == 3.0
        alt, ust = geometri.genislik_sinirlari(10.0, 80.0, kotu)
        assert math.isfinite(alt) and math.isfinite(ust) and alt < 10.0 < 80.0 < ust
        with pytest.raises(ValueError):
            OlcekModeli.acik_kalibrasyon("cm", kotu)
        with pytest.raises(ValueError):
            OlcekModeli.standart("cm").uzunluk_hamdan_fiziksele(kotu)
        # a reference with a non-finite scale, rotation or insertion point yields no leaf
        doc = ezdxf.new()
        doc.blocks.new("B").add_line((0, 0), (1, 1))
        for ozellik, ins in (({"xscale": kotu}, (0, 0, 0)), ({"yscale": kotu}, (0, 0, 0)),
                             ({"rotation": kotu}, (0, 0, 0)), ({}, (kotu, 0, 0)), ({}, (0, kotu, 0))):
            ref = doc.modelspace().add_blockref("B", ins, dxfattribs=ozellik)
            olaylar = list(bg.blok_yapraklari(ref))
            assert olaylar and all(isinstance(o, bg.Atlanan) for o in olaylar), (ozellik, ins)
    # finite but overflowing transform: 1e200 x 1e200 nested scale
    doc = ezdxf.new()
    doc.blocks.new("C").add_line((1e100, 0), (2e100, 1e100))
    doc.blocks.new("B").add_blockref("C", (0, 0), dxfattribs={"xscale": 1e200, "yscale": 1e200})
    ref = doc.modelspace().add_blockref("B", (0, 0), dxfattribs={"xscale": 1e200, "yscale": 1e200})
    for o in bg.blok_yapraklari(ref):
        if isinstance(o, bg.Yaprak):
            assert all(math.isfinite(v) for v in (*o.nesne.dxf.start, *o.nesne.dxf.end)), o
    m = donusum.donusum_durumu(ref.matrix44() @ ref.matrix44(), (1e100, 0, 2e100, 1e100))
    assert m != donusum.GECERLI
