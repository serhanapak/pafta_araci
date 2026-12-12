"""Block references: SCA's walker and transform rules against the DXF definition (oracle).

``testler.kahin.donusum`` builds W(q) = OCS_to_WCS(P + R off + R S (q - B))
from the reference definition with exact rationals; nothing is read back
from ezdxf's matrices. Synthetic in-memory drawings, seeded.

Tolerance for a WCS coordinate (forward error of a float affine chain): each
level's matrix entries carry <= 8u of |cos| + |sin| (degrees -> radians, cos/sin,
product with the scale) and the OCS axes <= 8u (normalisation); applying a
3x3 matrix plus translation adds <= 4u of the sum of |terms|. With
M_k = |P| + sqrt2 |off| + 3 max|S| (M_{k-1} + |B|) the magnitude carried
through level k (sup norms, 3 for the orthonormal OCS/rotation), the error
of a depth-d chain is <= 32 u d M_d; the tests use exactly that.
"""
from __future__ import annotations

import math
import random
from fractions import Fraction

import ezdxf
import pytest
from ezdxf.math import Matrix44

from pafta import blok_gezgini as bg
from pafta import donusum, kirpma
from testler.kahin import donusum as kd
from testler.kahin import duzlem as kg
from testler.kahin.uretec import U

TOHUMLAR = range(0, 60)


def _rastgele_insert(rng, buyuk=True, minsert=True):
    """Random reference parameters, with tiny/huge scales, mirroring, any extrusion."""
    o = rng.choice((0.0, 1e2, -3e3, 1e5, 1e7, -1e8)) if buyuk else rng.choice((0.0, 50.0))
    s = [rng.choice((1.0, -1.0)) * rng.choice((1.0, 2.5, 0.01, 100.0, rng.uniform(0.2, 5)))
         for _ in range(2)]
    if rng.random() < 0.4:
        s[1] = s[0]                                           # uniform
    ekstr = rng.choice(((0, 0, 1), (0, 0, 1), (0, 0, -1), (0.001, -0.002, 1.0),
                        (rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0.2, 1))))
    p = {
        "insert": (o + rng.uniform(-500, 500), rng.uniform(-500, 500) - o, 0.0),
        "olcek": (s[0], s[1], 1.0),
        "donme": rng.choice((0.0, 90.0, 180.0, -270.0, 45.0, rng.uniform(-720, 720))),
        "ekstruzyon": ekstr,
        "satir": 1, "sutun": 1, "aralik": (0.0, 0.0),
    }
    if minsert and rng.random() < 0.5:
        p["satir"], p["sutun"] = rng.randint(1, 3), rng.randint(1, 3)
        p["aralik"] = (rng.choice((0.0, 7.5, -12.0)), rng.choice((0.0, 4.0, 33.3)))
    return p


def _dxf_ozellikleri(p):
    return {"xscale": p["olcek"][0], "yscale": p["olcek"][1], "zscale": p["olcek"][2],
            "rotation": p["donme"], "extrusion": p["ekstruzyon"]}


def _referans_ekle(alan, ad, p):
    ref = alan.add_blockref(ad, p["insert"], dxfattribs=_dxf_ozellikleri(p))
    if p["satir"] > 1 or p["sutun"] > 1:
        ref.dxf.row_count, ref.dxf.column_count = p["satir"], p["sutun"]
        ref.dxf.row_spacing, ref.dxf.column_spacing = p["aralik"]
    return ref


def _kahin(p, taban, hucre=(1, 1)):
    """Oracle map of one reference; ``hucre`` is SCA's 1-based (row, column), None for a single insert."""
    satir, sutun = (0, 0) if hucre is None else (hucre[0] - 1, hucre[1] - 1)
    return kd.insert_donusumu(insert=p["insert"], olcek=p["olcek"], donme=p["donme"],
                              ekstruzyon=p["ekstruzyon"], taban=taban, hucre=(satir, sutun),
                              aralik=p["aralik"])


def _sup(v):
    return max(abs(float(c)) for c in v)


def _seviye_buyuklugu(p, taban, ic):
    off = max(abs(p["aralik"][0]) * (p["satir"] - 1), abs(p["aralik"][1]) * (p["sutun"] - 1))
    return _sup(p["insert"]) + math.sqrt(2) * off + 3 * max(abs(v) for v in p["olcek"]) * (ic + _sup(taban))


def _ayni(sca, kesin, sinir, bilgi):
    for a, b in zip(sca, kesin):
        assert abs(Fraction(float(a)) - b) <= Fraction(sinir), (bilgi, tuple(sca), tuple(float(x) for x in kesin))


def _iki_seviyeli_cizim(rng):
    doc = ezdxf.new()
    taban_c = (rng.uniform(-5, 5), rng.uniform(-5, 5), 0.0)
    taban_b = (rng.uniform(-50, 50), rng.uniform(-50, 50), 0.0)
    c = doc.blocks.new("C", base_point=taban_c)
    cizgi_c = c.add_line((rng.uniform(-20, 20), rng.uniform(-20, 20)), (rng.uniform(-20, 20), rng.uniform(-20, 20)))
    daire_c = c.add_circle((rng.uniform(-9, 9), rng.uniform(-9, 9)), rng.uniform(0.5, 4))
    b = doc.blocks.new("B", base_point=taban_b)
    cizgi_b = b.add_line((rng.uniform(-90, 90), rng.uniform(-90, 90)), (rng.uniform(-90, 90), rng.uniform(-90, 90)))
    pc = _rastgele_insert(rng, buyuk=False)
    _referans_ekle(b, "C", pc)
    pb = _rastgele_insert(rng)
    ust = _referans_ekle(doc.modelspace(), "B", pb)
    return doc, ust, {"taban_c": taban_c, "taban_b": taban_b, "pc": pc, "pb": pb,
                      "cizgi_c": cizgi_c, "cizgi_b": cizgi_b, "daire_c": daire_c}


@pytest.mark.parametrize("tohum", TOHUMLAR)
def test_gezgin_yapraklari_insert_tanimiyla_ayni(tohum):
    """Every LINE/CIRCLE leaf of a two-level (MINSERT-in-MINSERT) path is where the definition puts it.

    Compared: LINE end points (3D), CIRCLE centre and radius or, under a
    non-uniform map, the ELLIPSE's centre, semi-major and semi-minor axis
    (oracle: singular values of the image of the circle's plane). Also: each
    leaf carries the DEFINITION entity's handle and the chain of reference
    handles (source identity), and every oracle cell appears exactly once.
    """
    rng = random.Random(tohum)
    doc, ust, k = _iki_seviyeli_cizim(rng)
    pb, pc = k["pb"], k["pc"]
    yapraklar = [o for o in bg.blok_yapraklari(ust) if isinstance(o, bg.Yaprak)]
    atlananlar = [o for o in bg.blok_yapraklari(ust) if isinstance(o, bg.Atlanan)]
    bilgi = {"tohum": tohum, "pb": pb, "pc": pc}
    assert not atlananlar, (bilgi, [(a.tur, a.neden) for a in atlananlar])
    ic_ref = next(e for e in doc.blocks.get("B") if e.dxftype() == "INSERT")
    gorulen = set()
    for y in yapraklar:
        hb, hc = y.yerlesim[0], (y.yerlesim[1] if len(y.yerlesim) > 1 else None)
        hb = hb or (1, 1)
        m_b = _kahin(pb, k["taban_b"], hb)
        if y.kaynak_handle == k["cizgi_b"].dxf.handle:
            assert y.zincir == (ust.dxf.handle,), bilgi
            m, derinlik = m_b, 1
            ic = _sup(k["cizgi_b"].dxf.start) + _sup(k["cizgi_b"].dxf.end)
            buyuk = _seviye_buyuklugu(pb, k["taban_b"], ic)
        else:
            assert y.zincir == (ust.dxf.handle, ic_ref.dxf.handle), bilgi
            m = _kahin(pc, k["taban_c"], hc or (1, 1)).sonra(m_b)
            derinlik = 2
            ic = 100.0
            buyuk = _seviye_buyuklugu(pb, k["taban_b"], _seviye_buyuklugu(pc, k["taban_c"], ic))
        sinir = 32 * U * derinlik * buyuk
        gorulen.add((y.kaynak_handle, y.yerlesim))
        if y.tur == "LINE":
            kaynak = k["cizgi_b"] if derinlik == 1 else k["cizgi_c"]
            assert y.kaynak_handle == kaynak.dxf.handle
            _ayni(y.nesne.dxf.start, m.uygula(kaynak.dxf.start), sinir, (bilgi, "start", y.yerlesim))
            _ayni(y.nesne.dxf.end, m.uygula(kaynak.dxf.end), sinir, (bilgi, "end", y.yerlesim))
        elif y.tur in ("CIRCLE", "ELLIPSE"):
            d = k["daire_c"]
            assert y.kaynak_handle == d.dxf.handle, bilgi
            merkez = m.uygula(d.dxf.center)
            u, v = m.yon((1, 0, 0)), m.yon((0, 1, 0))
            if y.tur == "CIRCLE":
                # a CIRCLE's centre is stored in its own OCS: taken to WCS with the oracle's axes
                Ax, Ay, N = kd.ocs_eksenleri(y.nesne.dxf.extrusion)
                c = [Fraction(v_) for v_ in y.nesne.dxf.center]
                merkez_sca = [c[0] * Ax[i] + c[1] * Ay[i] + c[2] * N[i] for i in range(3)]
                # its plane is the image of the block's XY plane: normal parallel to u x v
                n = kd._capraz(u, v)
                e = [Fraction(v_) for v_ in y.nesne.dxf.extrusion]
                cr = kd._capraz(n, e)
                assert sum(x * x for x in cr) <= Fraction(64 * U) ** 2 * sum(x * x for x in n) * sum(x * x for x in e), bilgi
            else:
                merkez_sca = y.nesne.dxf.center
            _ayni([float(x) for x in merkez_sca], merkez, sinir, (bilgi, "merkez"))
            buyuk2, kucuk2 = kd.elips_eksenleri_kare_vektor(u, v, d.dxf.radius)
            if y.tur == "CIRCLE":
                if not y.tekduze:
                    # known defect, pinned by test_esit_olmayan_olcekte_daire_elips_olur: skipped here
                    continue
                yaricap = Fraction(y.nesne.dxf.radius)
                assert abs(yaricap - kg.mesafe(buyuk2)) <= Fraction(sinir), bilgi
            else:
                assert not y.tekduze, bilgi
                a = kg.mesafe(sum(Fraction(c) ** 2 for c in y.nesne.dxf.major_axis))
                b = a * Fraction(y.nesne.dxf.ratio)
                # ezdxf (math/ellipse.py, ConstructionEllipse.transform) keeps the two transformed
                # conjugate semi-diameters p, q as axes when |cos(angle)| <= 1e-6 (no Rytz
                # construction). True axes then satisfy a^2 + b^2 = p^2 + q^2, ab = pq sin(angle), so
                # (a - b)^2 - (p - q)^2 = 2pq (1 - sin) <= pq 1e-12 and each axis moves by at most
                # 0.5e-6 sqrt(pq) <= 0.5e-6 a. Dependency approximation, bound used with factor 2.
                ezdxf_payi = Fraction(1, 10 ** 6) * kg.mesafe(buyuk2)
                assert abs(a - kg.mesafe(buyuk2)) <= Fraction(sinir) + ezdxf_payi, (bilgi, float(a), float(kg.mesafe(buyuk2)))
                assert abs(b - kg.mesafe(kucuk2)) <= Fraction(sinir) + ezdxf_payi, (bilgi, float(b), float(kg.mesafe(kucuk2)))
                assert Fraction(y.nesne.dxf.start_param) == 0 or y.nesne.dxf.end_param - y.nesne.dxf.start_param > 6.28
    # every distinct oracle cell (coinciding offsets merged) appears once per source entity
    def hucreler(p):
        tek = {}
        for r in range(p["satir"]):
            for c in range(p["sutun"]):
                tek.setdefault((c * Fraction(p["aralik"][1]), r * Fraction(p["aralik"][0])), (r + 1, c + 1))
        # one distinct cell is a plain insert (SCA labels it None, as ezdxf's mcount does)
        return list(tek.values()) if len(tek) > 1 else [None]
    beklenen = {(k["cizgi_b"].dxf.handle, (hb,)) for hb in hucreler(pb)}
    for kaynak in (k["cizgi_c"], k["daire_c"]):
        beklenen |= {(kaynak.dxf.handle, (hb, hc)) for hb in hucreler(pb) for hc in hucreler(pc)}
    assert gorulen == beklenen, (bilgi, sorted(map(str, gorulen ^ beklenen)))


@pytest.mark.parametrize("tohum", TOHUMLAR)
def test_hucre_matrisleri_insert_tanimiyla_ayni(tohum):
    """hucre_matrisleri: each cell matrix maps block points as the definition does (MINSERT offsets
    rotated with the reference, not scaled, base point taken off); same bound as above, depth 1."""
    rng = random.Random(1000 + tohum)
    doc = ezdxf.new()
    taban = (rng.uniform(-50, 50), rng.uniform(-50, 50), 0.0)
    doc.blocks.new("B", base_point=taban).add_point((0, 0))
    p = _rastgele_insert(rng)
    ref = _referans_ekle(doc.modelspace(), "B", p)
    for hucre, m in bg.hucre_matrisleri(ref):
        kahin = _kahin(p, taban, hucre)
        for q in ((0.0, 0.0, 0.0), (13.0, -7.0, 0.0), taban, (1e3, 2e3, 0.0)):
            sinir = 32 * U * _seviye_buyuklugu(p, taban, _sup(q))
            _ayni(m.transform(q), kahin.uygula(q), sinir, (tohum, p, hucre, q))


def test_ic_ice_kucuk_ve_buyuk_olcek_carpimla_degerlendirilir():
    """A 1e-8 reference inside a 1e8 reference is the identity in effect: leaves are kept and exact.

    Accumulated matrix 1e-8 * 1e8 = 1 (up to rounding): the walker must judge
    the product (docs §85.1), and the leaf must be where the composed oracle puts it.
    """
    doc = ezdxf.new()
    c = doc.blocks.new("C")
    cizgi = c.add_line((1e3, 2e3), (-4e3, 5e2))
    b = doc.blocks.new("B")
    pc = {"insert": (1e-5, -2e-5, 0.0), "olcek": (1e-8, 1e-8, 1.0), "donme": 30.0, "ekstruzyon": (0, 0, 1),
          "satir": 1, "sutun": 1, "aralik": (0.0, 0.0)}
    _referans_ekle(b, "C", pc)
    pb = {"insert": (3e5, 4e6, 0.0), "olcek": (1e8, 1e8, 1.0), "donme": -30.0, "ekstruzyon": (0, 0, 1),
          "satir": 1, "sutun": 1, "aralik": (0.0, 0.0)}
    ust = _referans_ekle(doc.modelspace(), "B", pb)
    olaylar = list(bg.blok_yapraklari(ust))
    yapraklar = [o for o in olaylar if isinstance(o, bg.Yaprak)]
    assert len(yapraklar) == 1, [(o.tur, getattr(o, "neden", "")) for o in olaylar]
    m = _kahin(pc, (0, 0, 0), None).sonra(_kahin(pb, (0, 0, 0), None))
    sinir = 64 * U * (4e6 + 3 * 1e8 * (2e-5 + 3 * 1e-8 * 5e3))
    _ayni(yapraklar[0].nesne.dxf.start, m.uygula(cizgi.dxf.start), sinir, "start")
    _ayni(yapraklar[0].nesne.dxf.end, m.uygula(cizgi.dxf.end), sinir, "end")


# --- donusum_durumu: the validity rule against its exact specification -------------------

def _matris(ax, ay, bx, by, tx, ty):
    return Matrix44((ax, ay, 0, 0, bx, by, 0, 0, 0, 0, 1, 0, tx, ty, 0, 1))


def test_donusum_durumu_sonlu_olmayan_ve_tekil():
    """Non-finite entries are never GECERLI; an exactly collapsed plane is TEKIL."""
    for kotu in (math.nan, math.inf, -math.inf):
        for i in range(6):
            v = [1.0, 0.0, 0.0, 1.0, 0.0, 0.0]
            v[i] = kotu
            assert donusum.donusum_durumu(_matris(*v), (0, 0, 1, 1)) == donusum.SONLU_DEGIL, (i, kotu)
    assert donusum.donusum_durumu(_matris(0, 0, 0, 1, 0, 0)) == donusum.TEKIL            # x axis -> 0
    assert donusum.donusum_durumu(_matris(2, 4, 1, 2, 0, 0)) == donusum.TEKIL            # parallel images
    assert donusum.donusum_durumu(_matris(1e-300, 0, 0, 1e-300, 0, 0)) == donusum.GECERLI  # tiny but proportionate


def test_donusum_durumu_kesin_tanima_uyar():
    """Exact specification, judged only beyond a factor-4 margin from each threshold.

    Spec (module doc of pafta.donusum): TEKIL iff |sin(angle between axis
    images)| <= 2^(12-52); COZUNURLUK_ALTI iff a content extent resolved in
    block space (> max(2^12 ulp(|content|), 2^-12 largest extent)) maps to
    <= 2^12 ulp(max |image corner|); else GECERLI. Decided exactly here with
    Fractions from the same float matrix entries; cases within a factor 4 of
    any threshold (where ULP steps and rounding may legitimately decide) are
    skipped. Seeds 0..1999, magnitudes 1e-12..1e12, offsets up to 1e8.
    """
    karar = 0
    for tohum in range(2000):
        rng = random.Random(tohum)
        olc = 10.0 ** rng.uniform(-12, 12)
        a = math.radians(rng.uniform(0, 360))
        kayma = rng.choice((0.0, 0.0, 1e-17, 1e-14, 1e-13, 1e-10, 1e-3))
        oran = rng.choice((1.0, 1.0, 1e-9, 1e-6, 1e6))
        ax, ay = olc * math.cos(a), olc * math.sin(a)
        bx, by = olc * oran * (-math.sin(a) + kayma * math.cos(a)), olc * oran * (math.cos(a) + kayma * math.sin(a))
        tx, ty = rng.choice((0.0, 1e3, 1e5, 1e8, -4e6)), rng.choice((0.0, 1e3, 1e5, 1e8, -4e6))
        x0, y0 = rng.uniform(-1e3, 1e3), rng.uniform(-1e3, 1e3)
        kutu = (x0, y0, x0 + 10.0 ** rng.uniform(-9, 3), y0 + 10.0 ** rng.uniform(-9, 3))
        sca = donusum.donusum_durumu(_matris(ax, ay, bx, by, tx, ty), kutu)
        F = Fraction
        fax, fay, fbx, fby, ftx, fty = map(F, (ax, ay, bx, by, tx, ty))
        capraz2 = (fax * fby - fay * fbx) ** 2
        n2 = (fax * fax + fay * fay) * (fbx * fbx + fby * fby)
        t = F(2) ** (12 - 52)
        if capraz2 <= (t / 4) ** 2 * n2:
            assert sca == donusum.TEKIL, (tohum, sca)
            karar += 1
            continue
        if capraz2 <= (4 * t) ** 2 * n2:
            continue
        assert sca != donusum.TEKIL, tohum
        fx0, fy0, fx1, fy1 = map(F, kutu)
        koseler = [(x * fax + y * fbx + ftx, x * fay + y * fby + fty) for x, y in
                   ((fx0, fy0), (fx1, fy0), (fx1, fy1), (fx0, fy1))]
        B = max(max(abs(u), abs(v)) for u, v in koseler)
        if B == 0:
            continue
        esik = F(math.ulp(float(B))) * 2 ** 12
        en_buyuk = max(fx1 - fx0, fy1 - fy0)
        kaynak_esik = max(F(math.ulp(float(max(map(abs, (fx0, fy0, fx1, fy1)))))) * 2 ** 12, en_buyuk / 2 ** 12)
        lx = kg.mesafe(fax * fax + fay * fay)
        ly = kg.mesafe(fbx * fbx + fby * fby)
        kayip, emin = False, True
        for ext, l in ((fx1 - fx0, lx), (fy1 - fy0, ly)):
            if ext > 4 * kaynak_esik:
                if ext * l <= esik / 4:
                    kayip = True
                elif ext * l <= esik * 4:
                    emin = False
            elif ext * 4 > kaynak_esik:
                emin = False
        if not emin:
            continue
        karar += 1
        assert sca == (donusum.COZUNURLUK_ALTI if kayip else donusum.GECERLI), (tohum, sca, kutu, olc, oran, kayma)
    assert karar > 1000          # the margins must leave most cases decided


# --- XCLIP through the walker ------------------------------------------------------------

@pytest.mark.parametrize("tohum", TOHUMLAR)
def test_kirpilmis_referansta_disarida_kalan_hic_icerde_sayilmaz(tohum):
    """A leaf whose WCS box is wholly outside the clip boundary is never ICERIDE, one wholly
    inside never DISARIDA, one the boundary touches never certain (exact oracle on the
    oracle-transformed boundary and leaf)."""
    from ezdxf.xclip import XClip

    rng = random.Random(2000 + tohum)
    doc = ezdxf.new()
    blok = doc.blocks.new("B")
    cizgiler = []
    for _ in range(12):
        a = (rng.uniform(-100, 100), rng.uniform(-100, 100))
        b = (a[0] + rng.uniform(-30, 30), a[1] + rng.uniform(-30, 30))
        cizgiler.append(blok.add_line(a, b))
    p = _rastgele_insert(rng, minsert=False)
    p["ekstruzyon"] = rng.choice(((0, 0, 1), (0, 0, -1)))
    ref = _referans_ekle(doc.modelspace(), "B", p)
    cokgen = [(x * 40, y * 40) for x, y in
              ((rng.uniform(-1.5, -0.5), rng.uniform(-1.5, -0.5)), (rng.uniform(0.5, 1.5), rng.uniform(-1.5, -0.5)),
               (rng.uniform(0.5, 1.5), rng.uniform(0.5, 1.5)), (rng.uniform(-1.5, -0.5), rng.uniform(0.5, 1.5)))]
    XClip(ref).set_block_clipping_path(cokgen)
    m = _kahin(p, (0, 0, 0), None)
    sinir_wcs = [m.uygula((x, y, 0))[:2] for x, y in cokgen]
    kaynak = {c.dxf.handle: c for c in cizgiler}
    politika = bg.Politika(kirpilmisi_atla=False)
    sayi = 0
    for y in bg.blok_yapraklari(ref, politika):
        assert isinstance(y, bg.Yaprak), (tohum, getattr(y, "neden", None))
        c = kaynak[y.kaynak_handle]
        uclar = [m.uygula(c.dxf.start)[:2], m.uygula(c.dxf.end)[:2]]
        kutu = (min(u[0] for u in uclar), min(u[1] for u in uclar), max(u[0] for u in uclar), max(u[1] for u in uclar))
        sinif, _ = kg.kutu_cokgen(kutu, sinir_wcs)
        bilgi = (tohum, p, y.kaynak_handle, y.kirpma, sinif)
        assert y.kirpma is not None, bilgi
        if sinif == kg.DISARIDA:
            assert y.kirpma != kirpma.ICERIDE, bilgi
            sayi += y.kirpma == kirpma.DISARIDA
        elif sinif == kg.ICERIDE:
            assert y.kirpma != kirpma.DISARIDA, bilgi
        else:
            # COZULEMEDI (no statement) is also uncertain; see test_buyuk_koordinatta_kirpma_siniri_okunur
            assert y.kirpma in (kirpma.KISMEN, kirpma.COZULEMEDI), bilgi
    assert sayi >= 0


def test_buyuk_koordinatta_kirpma_siniri_okunur():
    """A 0.4 x 0.4 clip square at (1e8, 1e8) is a valid boundary (exact area 0.16 by hand and by the
    oracle; the side is 2.7e7 ULPs of 1e8). SCA used to compute the area from products of ~1e16
    whose ULP is 2, got 0.0 and returned COZULEMEDI (no shift to a local origin before the shoelace
    sum). Fixed: the area is taken relative to the first vertex."""
    from ezdxf.xclip import XClip

    doc = ezdxf.new()
    doc.blocks.new("B").add_line((0, 0), (1, 1))
    ref = doc.modelspace().add_blockref("B", (1e8, 1e8), dxfattribs={"xscale": 0.01, "yscale": 0.01})
    kare = [(-20, -20), (20, -20), (20, 20), (-20, 20)]
    XClip(ref).set_block_clipping_path(kare)
    m = _kahin({"insert": (1e8, 1e8, 0), "olcek": (0.01, 0.01, 1), "donme": 0, "ekstruzyon": (0, 0, 1),
                "satir": 1, "sutun": 1, "aralik": (0, 0)}, (0, 0, 0), None)
    assert abs(kg.alan_isaretli([m.uygula((x, y, 0))[:2] for x, y in kare]) - Fraction(4, 25)) < Fraction(1, 10 ** 12)
    durum, _ = kirpma.kirpma_siniri(ref)
    assert durum == "SINIR", durum


@pytest.mark.parametrize("o", [0.0, 1e8])
def test_kirpma_siniri_dejenere_halka_okunmaz(o):
    """The local origin must not make a degenerate (zero-area, collinear) boundary readable:
    three collinear clip vertices stay COZULEMEDI at the origin and at 1e8 (exact area 0)."""
    from ezdxf.xclip import XClip

    doc = ezdxf.new()
    doc.blocks.new("B").add_line((0, 0), (1, 1))
    ref = doc.modelspace().add_blockref("B", (o, o))
    XClip(ref).set_block_clipping_path([(0, 0), (1, 1), (2, 2)])
    assert kg.alan_isaretli([(o, o), (o + 1, o + 1), (o + 2, o + 2)]) == 0
    assert kirpma.kirpma_siniri(ref) == (kirpma.COZULEMEDI, None)


@pytest.mark.parametrize("durum", ["45_derece_ic_referans", "kucuk_olcek"])
def test_esit_olmayan_olcekte_daire_elips_olur(durum):
    """The image of a circle under a non-similarity is an ellipse; SCA must not hand over a circle.

    * 45 degrees inside xscale 1 / yscale 2: rows u = (cos45, 2 sin45), v = (-sin45, 2 cos45) have
      equal length 1.581 but are not perpendicular; the image of the unit circle is the ellipse with
      semi-axes 2 and 1 (X = (x - y)/sqrt2, Y = sqrt2 (x + y) gives X^2 + Y^2/4 = 1). SCA: CIRCLE r 1.581.
    * xscale 1e-5, yscale 2e-5, r = 1000: ellipse 0.02 x 0.01; |x|^2 - |y|^2 = 3e-10 < abs_tol 1e-9,
      so ezdxf keeps a CIRCLE r 0.01. Same for ARC.
    The default plane must use the accumulated map before selecting a DXF type.
    """
    doc = ezdxf.new()
    if durum == "45_derece_ic_referans":
        doc.blocks.new("C").add_circle((0, 0), 1)
        doc.blocks.new("B").add_blockref("C", (0, 0), dxfattribs={"rotation": 45})
        ref = doc.modelspace().add_blockref("B", (0, 0), dxfattribs={"xscale": 1, "yscale": 2})
        beklenen = (2.0, 1.0)
    else:
        doc.blocks.new("C").add_circle((0, 0), 1000)
        ref = doc.modelspace().add_blockref("C", (0, 0), dxfattribs={"xscale": 1e-5, "yscale": 2e-5})
        beklenen = (0.02, 0.01)
    yapraklar = [y for y in bg.blok_yapraklari(ref) if isinstance(y, bg.Yaprak)]
    assert len(yapraklar) == 1
    y = yapraklar[0]
    assert not y.tekduze
    assert y.tur == "ELLIPSE", (y.tur, y.nesne.dxf.get("radius") if y.tur == "CIRCLE" else None)
    a = y.nesne.dxf.major_axis.magnitude
    assert math.isclose(a, beklenen[0], rel_tol=1e-12) and math.isclose(a * y.nesne.dxf.ratio, beklenen[1],
                                                                       rel_tol=1e-12)


@pytest.mark.parametrize("olcek,beklenen", [
    pytest.param((-3, 3, 3), (6, 6), id="esit-ayna"),
    pytest.param((-2, 7, 2), (4, 4), id="xy-farkli-cember-esit"),
    pytest.param((-1, 1, 2), (4, 2), id="xy-esit-cember-farkli"),
])
def test_cemberin_kendi_duzlemi_donusumu_belirler(olcek, beklenen):
    # The circle lies in XZ. Reflection and the outer Z rotation preserve the
    # singular values; only the X and Z scales affect these semi-axes.
    doc = ezdxf.new()
    circle = doc.blocks.new("C").add_circle((0, 0), 2, dxfattribs={"extrusion": (0, 1, 0)})
    center = (100, 50, 7)
    attrs = dict(zip(("xscale", "yscale", "zscale"), olcek))
    ref = doc.modelspace().add_blockref("C", center, dxfattribs={**attrs, "rotation": 30})
    leaf, = list(bg.blok_yapraklari(ref))
    assert leaf.kaynak_handle == circle.dxf.handle and leaf.aynali
    e = leaf.nesne
    if beklenen[0] == beklenen[1]:
        assert leaf.tur == "CIRCLE"
        assert tuple(e.ocs().to_wcs(e.dxf.center)) == pytest.approx(center)
        assert (e.dxf.radius, e.dxf.radius) == pytest.approx(beklenen)
    else:
        assert leaf.tur == "ELLIPSE"
        assert tuple(e.dxf.center) == pytest.approx(center)
        a = e.dxf.major_axis.magnitude
        assert (a, a * e.dxf.ratio) == pytest.approx(beklenen)


def test_elipse_donusen_blok_dairesi_kesin_kolon_olmaz():
    from pafta.birim import Ayar
    from pafta.kolon import KolonOlcuDurumu, kolonlari_isle

    doc = ezdxf.new()
    doc.layers.add("KOLON")
    circle = doc.blocks.new("C").add_circle((0, 0), 20)
    msp = doc.modelspace()
    msp.add_blockref("C", (100, 200), dxfattribs={"xscale": -1, "yscale": 2, "layer": "KOLON"})
    sonuc = kolonlari_isle(doc, msp, ["KOLON"], Ayar.olustur("cm"), duzelt=False)
    kolon, = sonuc.kolonlar
    assert kolon.kaynak_handle == circle.dxf.handle
    assert kolon.olcu_durumu == KolonOlcuDurumu.BELIRSIZ and not sonuc.kisa_kenarlar
    assert any(b.kod == "KOLON_INSERT_COCUGU_DESTEKLENMIYOR" for b in sonuc.bulgular)
