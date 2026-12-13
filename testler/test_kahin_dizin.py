"""Spatial and sorted indexes of SCA against brute force and exact cell arithmetic.

An index is a speed device: it must hand the unchanged exact test a
SUPERSET of what that test can accept (or the same minimum, bit for bit).
Compared exactly (ids, positions, float results), no tolerance. Seeded.
"""
from __future__ import annotations

import math
import random
from fractions import Fraction

import pytest

from pafta import cizim_kume, kiris, kiris_eslestirme, perde
from testler.kahin import duzlem as kg
from testler.kahin.uretec import U

TOHUMLAR = range(0, 300)


def _merkezler(rng):
    ox = rng.choice((0.0, 1e3, -2e5, 1e7, 1e8, -1e8))
    oy = rng.choice((0.0, 1e3, -2e5, 1e7, 1e8, -1e8))
    s = rng.choice((1e-3, 1.0, 500.0, 1e5))
    n = rng.choice((8, 9, 20, 64, 200))
    tur = rng.random()
    if tur < 0.2:                                           # clusters far apart
        merkezler = [(ox + rng.choice((-s, s)) * 50 + rng.uniform(-s, s), oy + rng.uniform(-s, s))
                     for _ in range(n)]
    elif tur < 0.35:                                        # on a grid: ties and cell edges
        merkezler = [(ox + s * rng.randint(0, 6), oy + s * rng.randint(0, 6)) for _ in range(n)]
    elif tur < 0.45:                                        # duplicates
        p = (ox + rng.uniform(-s, s), oy)
        merkezler = [p] * (n - 1) + [(ox + s, oy + s)]
    else:
        merkezler = [(ox + rng.uniform(-s, s), oy + rng.uniform(-s, s)) for _ in range(n)]
    return merkezler, (ox, oy, s)


def test_en_yakin_merkez_dizini_kaba_kuvvetle_bit_bit_ayni():
    """kiris._en_yakin_merkez_mesafesi with its grid == min(math.dist) over all centres, the same float.

    Queries: centres themselves, cell corners, near and far points (up to 1e6
    sizes away), negative and 1e8 coordinates; 300 seeds x 25 queries.
    """
    for tohum in TOHUMLAR:
        rng = random.Random(tohum)
        merkezler, (ox, oy, s) = _merkezler(rng)
        dizin = kiris._en_yakin_merkez_dizini(merkezler)
        sorgular = [rng.choice(merkezler) for _ in range(5)]
        sorgular += [(ox + rng.uniform(-3 * s, 3 * s), oy + rng.uniform(-3 * s, 3 * s)) for _ in range(10)]
        sorgular += [(ox + rng.choice((-1, 1)) * s * 10.0 ** rng.uniform(0, 6), oy + s * rng.uniform(-9, 9))
                     for _ in range(5)]
        if dizin is not None:
            h = dizin[0]
            sorgular += [(math.floor(ox / h) * h + k * h, math.floor(oy / h) * h) for k in range(-2, 3)]
        for q in sorgular:
            beklenen = min(math.dist(q, c) for c in merkezler)
            assert kiris._en_yakin_merkez_mesafesi(q, merkezler, dizin) == beklenen, (tohum, q, dizin is None)


def test_en_yakin_merkez_dizini_sonlu_olmayanda_dizin_kurmaz():
    """A non-finite centre: no index (fall back to measuring all), never a wrong 'nearest'."""
    merkezler = [(float(i), 0.0) for i in range(9)] + [(math.nan, 0.0)]
    assert kiris._en_yakin_merkez_dizini(merkezler) is None
    merkezler = [(float(i), 0.0) for i in range(9)]
    dizin = kiris._en_yakin_merkez_dizini(merkezler)
    for q in ((math.nan, 0.0), (math.inf, 0.0)):
        sonuc = kiris._en_yakin_merkez_mesafesi(q, merkezler, dizin)
        assert sonuc is None or not math.isfinite(sonuc), sonuc


def test_genislik_dizini_ust_kume_verir():
    """kiris_eslestirme._eslestirme_rows_stating_width returns every row the caller's exact test
    ``min(abs(w - target)) <= allowance`` can accept (float, as the caller computes it, and the
    exact rational version), in the original order, and only rows of the list. 300 seeds."""
    for tohum in TOHUMLAR:
        rng = random.Random(tohum)
        hedef = rng.choice((0.25, 25.0, 30.0, 250.0, 1e-3, 1e5)) * rng.choice((1.0, 1.0 + 1e-12, 0.999))
        pay = rng.choice((0.0, 1e-9, 1e-6, 0.01 * hedef, hedef))
        satirlar = []
        for i in range(rng.choice((10, 32, 33, 100, 400))):
            genislikler = []
            for _ in range(rng.randint(1, 3)):
                genislikler.append(rng.choice((
                    hedef, hedef + pay, hedef - pay, hedef + pay * (1 + 1e-15), math.nextafter(hedef + pay, math.inf),
                    hedef * rng.uniform(0.5, 1.5), rng.uniform(0, 2 * hedef), math.nan if rng.random() < 0.02 else hedef)))
            satirlar.append((f"etiket{i}", (0.0, 0.0), genislikler, 1.0))
        dizinler = {}
        donen = kiris_eslestirme._eslestirme_rows_stating_width(dizinler, "k", satirlar, hedef, pay)
        konum = {id(r): i for i, r in enumerate(satirlar)}
        sira = [konum[id(r)] for r in donen]
        assert sira == sorted(sira) and len(set(sira)) == len(sira), tohum
        donen_id = {id(r) for r in donen}
        for r in satirlar:
            kabul_float = min(abs(w - hedef) for w in r[2]) <= pay
            kabul_kesin = all(math.isfinite(w) for w in r[2]) and min(
                abs(Fraction(w) - Fraction(hedef)) for w in r[2]) <= Fraction(pay)
            if kabul_float or kabul_kesin:
                assert id(r) in donen_id, (tohum, r, hedef, pay)


def test_perde_hucre_araligi_noktalarin_hucrelerini_kapsar():
    """perde._hucre_araligi(box) contains the cell _nokta_izgarasi files every point of the box under.

    Division and floor are monotone in binary64, so floor(fl(x/h)) of any x in
    [x_lo, x_hi] lies between those of the ends: the property is exact, also
    at 1e8 and for points on cell edges. Also: the keys equal the exact
    rational cells floor(x/h) except where x/h rounds onto an integer
    (reported, not a defect: index and query use the same float rule).
    """
    for tohum in range(2000):
        rng = random.Random(tohum)
        h = rng.choice((1.0, 81.0, 0.81, 64.0, 1e-3, 3.7))
        o = rng.choice((0.0, -1e5, 1e7, 1e8, -1e8))
        x0 = o + rng.uniform(-5 * h, 5 * h)
        y0 = -o + rng.uniform(-5 * h, 5 * h)
        x1, y1 = x0 + rng.uniform(0, 4 * h), y0 + rng.uniform(0, 4 * h)
        anahtarlar = perde._hucre_araligi(x0, y0, x1, y1, h, limit=10 ** 6)
        assert anahtarlar is not None
        kume = set(anahtarlar)
        noktalar = [(x0, y0), (x1, y1), (x0, y1), (x1, y0)]
        noktalar += [(rng.uniform(x0, x1), rng.uniform(y0, y1)) for _ in range(20)]
        izgara = perde._nokta_izgarasi(noktalar, h)
        for anahtar in izgara:
            assert anahtar in kume, (tohum, anahtar, (x0, y0, x1, y1, h))


def test_perde_ayni_geometri_arama_hucreleri_esini_kaybetmez():
    """For any boundary b that perde._geometri_ayni accepts as equal to a, the cells returned for a
    hold a cell of b's points (so the grid search finds b). b = a moved by up to the equality
    tolerance (scale 1e-9) in random directions, at 1e8 and on cell edges; 2000 seeds."""
    bulunan = 0
    for tohum in range(2000):
        rng = random.Random(tohum)
        h = rng.choice((64.0, 0.64, 6400.0))
        o = rng.choice((0.0, 1e5, -1e7, 1e8))
        s = rng.choice((0.3, 30.0, 3000.0))
        x0 = math.floor(o / h) * h + rng.choice((0.0, 1e-12, -1e-12, rng.uniform(0, h)))
        y0 = o + rng.uniform(-h, h)
        a = [(x0, y0), (x0 + s, y0), (x0 + s, y0 + s / 2), (x0, y0 + s / 2)]
        olcek = max(max(math.dist(a[0], p) for p in a), 1.0)
        tol = olcek * 1e-9
        b = []
        for p in a:
            t = rng.uniform(0, 2 * math.pi)
            r = tol * rng.choice((0.0, 0.5, 0.999, 1.0))
            b.append((p[0] + r * math.cos(t), p[1] + r * math.sin(t)))
        # Same boundary in another cyclic order (CD-14: a shuffled vertex set is another boundary).
        k = rng.randrange(len(b))
        b = b[k:] + b[:k]
        if rng.random() < 0.5:
            b = b[::-1]
        if not perde._geometri_ayni(a, b):
            continue
        bulunan += 1
        hucreler = perde._ayni_geometri_arama_hucreleri(a, h)
        assert hucreler is not None
        assert perde._nokta_hucreleri(b, h) & set(hucreler), (tohum, a, b, h)
    assert bulunan > 1000


# --- Rasterisation of ink into cells (cizim_kume._hucreleri_doldur) ----------------------

def _hucre_kutusu(k, h):
    return (k[0] * Fraction(h), k[1] * Fraction(h), (k[0] + 1) * Fraction(h), (k[1] + 1) * Fraction(h))


def _parca_hucre_mesafesi_kare(a, b, k, h):
    if kg.parca_kutu_degiyor(a, b, _hucre_kutusu(k, h)):
        return Fraction(0)
    return min(kg.parca_parca_kare(a, b, c, d) for c, d in kg.kutu_kenarlari(_hucre_kutusu(k, h)))


def test_hucre_doldurma_kesin_degen_hucreler_ve_baglanti():
    """Every filled cell is touched by its piece (exactly, up to the sample-point rounding
    4u M), both end cells are filled up to that rounding, and the cells of one piece are
    8-connected (sample step <= h/2 while the step count is not capped). 300 seeds."""
    for tohum in TOHUMLAR:
        rng = random.Random(tohum)
        h = rng.choice((1.0, 0.06, 18.0, 600.0))
        o = rng.choice((0.0, 1e4, -1e6, 1e8))
        a = (o + rng.uniform(-50 * h, 50 * h), -o + rng.uniform(-50 * h, 50 * h))
        uz = h * rng.choice((0.0, 0.3, 1.0, 7.0, 29.0, 300.0))
        t = rng.uniform(0, 2 * math.pi)
        b = (a[0] + uz * math.cos(t), a[1] + uz * math.sin(t))
        if rng.random() < 0.2:
            b = (a[0] + uz, a[1])                                    # axis-parallel along a cell row
        hucreler = cizim_kume._hucreleri_doldur(None, h, None, [*a, *b])
        m = max(abs(v) for v in (*a, *b))
        pay2 = Fraction(4 * U * m + 4 * U * h) ** 2
        # exact check on at most 40 cells per piece (seeded choice) to keep the run short
        for k in (sorted(hucreler) if len(hucreler) <= 40 else rng.sample(sorted(hucreler), 40)):
            assert _parca_hucre_mesafesi_kare(a, b, k, h) <= pay2, (tohum, k, a, b, h)
        for uc in (a, b):
            fx, fy = math.floor(uc[0] / h), math.floor(uc[1] / h)
            yakin = [k for k in hucreler if abs(k[0] - fx) <= 1 and abs(k[1] - fy) <= 1]
            assert any(_parca_hucre_mesafesi_kare(uc, uc, k, h) <= pay2 for k in yakin), (tohum, uc, h)
        # 8-connected
        baslangic = next(iter(hucreler))
        gorulen, yigin = {baslangic}, [baslangic]
        while yigin:
            gx, gy = yigin.pop()
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    k = (gx + i, gy + j)
                    if k in hucreler and k not in gorulen:
                        gorulen.add(k)
                        yigin.append(k)
        assert gorulen == hucreler, (tohum, a, b, h)


def test_hucre_doldurma_uzun_parca_kurali_varsayilanda():
    """With the default long-piece rule (30 cells) a piece longer than 30 cells fills nothing,
    a shorter one is filled: the rule compares the exact length with 30 h (beyond 4u relative)."""
    h = 2.0
    for uz, dolu in ((59.0, True), (61.0, False)):
        hucreler = cizim_kume._hucreleri_doldur(None, h, cizim_kume.UZUN_PARCA_HUCRE, [1e6, 0.0, 1e6 + uz, 0.0])
        assert bool(hucreler) is dolu


def test_hucre_doldurma_kural_kapaliyken_cok_uzun_parca_kopmaz():
    """A straight piece is one connected run of cells (it is one stroke of ink). Length 5000 cells,
    long-piece rule disabled (None, which the module doc allows). Until 2026-12-13 the sample
    count was capped at 4000: samples 1.25 cells apart skipped whole cells and the piece fell
    apart into 1000s of components (strict xfail X5). Now it is sampled every half cell."""
    h = 1.0
    hucreler = cizim_kume._hucreleri_doldur(None, h, None, [0.5, 0.5, 5000.5, 0.5])
    assert hucreler == {(i, 0) for i in range(0, 5001)}, len(hucreler)


def _hucreleri_doldur_94dcc9e(hucre, uzun_sinir, parcalar):
    """Frozen copy of cizim_kume._hucreleri_doldur at 94dcc9e (before the X5 change), trace removed."""
    hucreler = set()
    for i4 in range(0, len(parcalar), 4):
        ax, ay, bx, by = parcalar[i4:i4 + 4]
        boy = math.hypot(bx - ax, by - ay)
        if uzun_sinir is not None and boy > uzun_sinir * hucre:
            continue
        adim = min(4_000, int(boy / (hucre * 0.5)) + 1)
        for i in range(adim + 1):
            t = i / adim
            hucreler.add((math.floor((ax + (bx - ax) * t) / hucre), math.floor((ay + (by - ay) * t) / hucre)))
    return hucreler


def _eski_adim(parca, h):
    ax, ay, bx, by = parca
    return int(math.hypot(bx - ax, by - ay) / (h * 0.5)) + 1


def test_hucre_doldurma_sinir_altindaki_parcalarda_eskisiyle_bit_bit_ayni():
    """Every piece whose step count is within the old cap (4000; always so under the default
    30-cell rule and the 8-cell title rule) gives exactly the old cell set, piece by piece and
    for batches, with the rule off (None), 30 and 8. Seeds 0..699; lengths 0..~2000 cells
    (log-uniform), the last cells below the cap, axis-parallel pieces and cell-edge ends."""
    sinira_yakin = 0
    for tohum in range(700):
        rng = random.Random(tohum)
        h = rng.choice((1.0, 0.06, 18.0, 600.0, rng.uniform(0.01, 1000.0)))
        o = rng.choice((0.0, 1e4, -1e6, 1e8))
        parcalar = []
        for _ in range(rng.randint(1, 4)):
            ax, ay = o + rng.uniform(-50 * h, 50 * h), -o + rng.uniform(-50 * h, 50 * h)
            if rng.random() < 0.2:
                ax, ay = math.floor(ax / h) * h, math.floor(ay / h) * h          # on a cell corner
            tur = rng.random()
            if tur < 0.15:
                uz = h * rng.uniform(1990.0, 2000.0)                             # just below the cap
            elif tur < 0.2:
                uz = 0.0
            else:
                uz = h * 10 ** rng.uniform(-2, math.log10(1999.0))
            t = rng.choice((0.0, math.pi / 2, math.pi, rng.uniform(0, 2 * math.pi)))
            parcalar.append((ax, ay, ax + uz * math.cos(t), ay + uz * math.sin(t)))
        parcalar = [p for p in parcalar if _eski_adim(p, h) <= cizim_kume._PARCA_ADIM_SINIRI]
        sinira_yakin += sum(_eski_adim(p, h) > 3_950 for p in parcalar)
        duz = [v for p in parcalar for v in p]
        for kural in (None, cizim_kume.UZUN_PARCA_HUCRE, 8.0):
            assert cizim_kume._hucreleri_doldur(None, h, kural, duz) == _hucreleri_doldur_94dcc9e(h, kural, duz), \
                (tohum, kural, h, parcalar)
            for p in parcalar:
                assert cizim_kume._hucreleri_doldur(None, h, kural, list(p)) == \
                    _hucreleri_doldur_94dcc9e(h, kural, list(p)), (tohum, kural, h, p)
    assert sinira_yakin > 50


def test_hucre_doldurma_cok_uzun_parca_her_hucreye_degir_ve_bagli():
    """Pieces of 2 000..30 000 cells (above the old cap) with the rule off: every filled cell is
    touched by the piece (exact, up to the sample rounding 4u M + 4u h, on 40 seeded cells),
    both end cells are filled and the cells are one 8-connected run. Seeds 0..39."""
    for tohum in range(40):
        rng = random.Random(tohum)
        h = rng.choice((1.0, 0.06, 18.0, 600.0))
        o = rng.choice((0.0, 1e4, -1e6))
        a = (o + rng.uniform(-50 * h, 50 * h), -o + rng.uniform(-50 * h, 50 * h))
        uz = h * rng.uniform(2_000.0, 30_000.0)
        t = rng.choice((0.0, math.pi / 2, rng.uniform(0, 2 * math.pi)))
        b = (a[0] + uz * math.cos(t), a[1] + uz * math.sin(t))
        assert _eski_adim((*a, *b), h) > cizim_kume._PARCA_ADIM_SINIRI
        hucreler = cizim_kume._hucreleri_doldur(None, h, None, [*a, *b])
        m = max(abs(v) for v in (*a, *b))
        pay2 = Fraction(4 * U * m + 4 * U * h) ** 2
        for k in rng.sample(sorted(hucreler), 40):
            assert _parca_hucre_mesafesi_kare(a, b, k, h) <= pay2, (tohum, k, a, b, h)
        for uc in (a, b):
            assert (math.floor(uc[0] / h), math.floor(uc[1] / h)) in hucreler, (tohum, uc, h)
        baslangic = next(iter(hucreler))
        gorulen, yigin = {baslangic}, [baslangic]
        while yigin:
            gx, gy = yigin.pop()
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    k = (gx + i, gy + j)
                    if k in hucreler and k not in gorulen:
                        gorulen.add(k)
                        yigin.append(k)
        assert gorulen == hucreler, (tohum, a, b, h, len(gorulen), len(hucreler))


def test_hucre_doldurma_uzun_parca_butcesi_acikca_bildirilir(monkeypatch):
    """The cost of pieces above the old cap is bounded per call: a piece of 1e12 cells or a
    non-finite length raises ParcaOrnekButcesiAsildi at once (no hang, no memory, no gaps);
    the default rule still drops such a piece silently, as before; several long pieces share
    one budget (lowered here to keep the test small)."""
    for parca in ([0.0, 0.0, 1e12, 0.0], [-1.7e308, 0.0, 1.7e308, 0.0]):
        with pytest.raises(cizim_kume.ParcaOrnekButcesiAsildi):
            cizim_kume._hucreleri_doldur(None, 1.0, None, parca)
        assert cizim_kume._hucreleri_doldur(None, 1.0, cizim_kume.UZUN_PARCA_HUCRE, parca) == set()
    assert issubclass(cizim_kume.ParcaOrnekButcesiAsildi, ValueError)
    monkeypatch.setattr(cizim_kume, "_UZUN_PARCA_ORNEK_BUTCESI", 25_000)
    iki = [0.5, 0.5, 5000.5, 0.5, 0.5, 9.5, 5000.5, 9.5]                   # 2 x 10 001 steps
    assert len(cizim_kume._hucreleri_doldur(None, 1.0, None, iki)) == 2 * 5001
    with pytest.raises(cizim_kume.ParcaOrnekButcesiAsildi):
        cizim_kume._hucreleri_doldur(None, 1.0, None, iki + [0.5, 20.5, 5000.5, 20.5])
    # pieces within the old cap never draw from the budget
    kisa = [v for i in range(40) for v in (0.5, 30.5 + i, 1999.0, 30.5 + i)]   # 40 x 3998 steps
    assert len(cizim_kume._hucreleri_doldur(None, 1.0, None, iki + kisa)) == 2 * 5001 + 40 * 2000


def test_ortusen_aralik_bulucu_kaba_kuvvetle_ayni():
    """kiris._ortusen_aralik_bulucu (segment tree) == brute force with the exact closed-interval
    overlap (oracle: min(b, hi) - max(a, lo) >= 0), including touching ends, points, duplicates,
    removal and the 'report once' rule; ids compared exactly. Seeds 0..299, 30 queries each."""
    for tohum in TOHUMLAR:
        rng = random.Random(tohum)
        o = rng.choice((0.0, 1e8, -3e5))
        uclar = [o + rng.choice((rng.randint(0, 20), rng.uniform(0, 20))) for _ in range(40)]
        araliklar = []
        for _ in range(rng.choice((0, 1, 5, 33))):
            a, b = sorted(rng.sample(uclar, 2)) if rng.random() < 0.9 else (uclar[0], uclar[0])
            araliklar.append((a, b))
        bul = kiris._ortusen_aralik_bulucu(araliklar)
        mevcut = set(range(len(araliklar)))
        for _ in range(30):
            if araliklar and rng.random() < 0.2:
                i = rng.randrange(len(araliklar))
                bul(i, 0.0, 0.0, None)
                mevcut.discard(i)
                continue
            lo, hi = sorted(rng.sample(uclar, 2))
            cikti = []
            bul(None, lo, hi, cikti)
            beklenen = {i for i in mevcut if kg.aralik_ortusmesi(*araliklar[i], lo, hi) >= 0}
            assert sorted(cikti) == sorted(beklenen) and len(cikti) == len(set(cikti)), (tohum, lo, hi)
            mevcut -= beklenen
