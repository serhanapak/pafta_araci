"""Find where the engine's decision flips at its highest-risk thresholds.

For each probe a minimal synthetic drawing is built with ezdxf (in memory),
handed to the engine function that owns the threshold, and the decision is
read back. The drawing is described by ONE physical parameter in centimetres
(beam width, gap, angle ...). The parameter is bisected on the bit pattern of
the float until two adjacent doubles give different decisions: that pair is
the flip point. The same physical case is then repeated

* in mm, cm and m (1 cm = 10, 1, 0.01 raw units),
* near the origin and with the whole drawing moved to 1e6 and 1e7 raw units,
* rotated by 30, 45 and 89.9 degrees and mirrored (x -> -x).

A flip point that moves, between these variants, by more than float noise
(``SAPMA_SINIRI`` of the nominal value) is reported as a finding: the same
physical drawing is then decided differently by its unit, position or
orientation. A flip point that sits on a documented band (``x (1 + 1e-4)``,
``x (1 - 1e-3)``) is the threshold working as written and is reported only.

Only synthetic drawings are used. Nothing here judges engineering accuracy.

Run: python -m tools.esik_kesfi [--hizli] [--json OUT] [--yoklama AD ...]
``--hizli`` uses a reduced variant set (for the tests).
"""
from __future__ import annotations

import argparse
import json
import math
import struct
import sys
import time

import ezdxf

from pafta.birim import Ayar, birim_tahmin
from pafta.donusum import donusum_durumu, GECERLI
from pafta.geometri import ortogonal_poligon_ozellikleri
from pafta.kiris import kirisleri_isle, _kapali_dikdortgen_poliline_ekseni
from pafta.kolon import kolonlari_isle
from pafta.kural import tbdy_on_kontrol

RAW_PER_CM = {"mm": 10.0, "cm": 1.0, "m": 0.01}
INSUNITS = {"mm": 4, "cm": 5, "m": 6}
SAPMA_SINIRI = 1e-9     # relative spread of the flip point treated as float noise ...
GURULTU_ULP = 256       # ... or this many ULP of the variant's largest raw coordinate

BIRIMLER = ("mm", "cm", "m")
KONUMLAR = (0.0, 1e6, 1e7)
YONLER = ((0.0, False), (30.0, False), (45.0, False), (89.9, False), (0.0, True), (30.0, True))


class Varyant:
    """Places a drawing described in physical cm into raw WCS coordinates."""

    __slots__ = ("birim", "konum", "aci", "ayna", "_c", "_s", "_k")

    def __init__(self, birim="cm", konum=0.0, aci=0.0, ayna=False):
        self.birim, self.konum, self.aci, self.ayna = birim, float(konum), float(aci), bool(ayna)
        a = math.radians(self.aci)
        self._c, self._s = math.cos(a), math.sin(a)
        self._k = RAW_PER_CM[birim]

    def __call__(self, x, y):
        k = self._k
        x, y = x * k, y * k
        if self.ayna:
            x = -x
        return (self.konum + x * self._c - y * self._s, self.konum + x * self._s + y * self._c)

    def ham(self, cm):
        return cm * self._k

    def gurultu_cm(self, olcek_cm=1000.0):
        """Float noise of this placement in physical cm (drawings up to ``olcek_cm``)."""
        return GURULTU_ULP * math.ulp(abs(self.konum) + olcek_cm * self._k) / self._k

    def ad(self):
        return f"{self.birim}@{self.konum:g}/{self.aci:g}{'M' if self.ayna else ''}"


def varyantlar(hizli=False):
    if hizli:
        return [Varyant(b, k, a, m) for b, k, (a, m) in (
            ("cm", 0.0, (0.0, False)), ("mm", 0.0, (0.0, False)), ("m", 0.0, (0.0, False)),
            ("cm", 1e7, (0.0, False)), ("cm", 0.0, (30.0, False)), ("m", 1e6, (45.0, True)))]
    return [Varyant(b, k, a, m) for b in BIRIMLER for k in KONUMLAR for (a, m) in YONLER]


# ---------------------------------------------------------------------------
# float bisection

def _bit(x):
    return struct.unpack("<q", struct.pack("<d", x))[0]


def _float(i):
    return struct.unpack("<d", struct.pack("<q", i))[0]


def kirilma_noktasi(karar, alt, ust):
    """Smallest double in (alt, ust] whose decision equals karar(ust); both > 0.

    Assumes one flip in the interval. Returns (flip, decision below, decision above)
    or None when both ends decide alike.
    """
    ka, ku = karar(alt), karar(ust)
    if ka == ku:
        return None
    lo, hi = _bit(alt), _bit(ust)
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if karar(_float(mid)) == ku:
            hi = mid
        else:
            lo = mid
    return _float(hi), ka, ku


# ---------------------------------------------------------------------------
# drawings and engine calls

def _doc(v):
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = INSUNITS[v.birim]
    return doc, doc.modelspace()


def _cizgi(msp, v, a, b, katman="KIRIS"):
    msp.add_line(v(*a), v(*b), dxfattribs={"layer": katman})


def _kiris(doc, msp, v, merkezler=()):
    ayar = Ayar.olustur(v.birim)
    return kirisleri_isle(doc, msp, ["KIRIS"], [v(*m) for m in merkezler], ayar,
                          duzelt=False, eksen_uret=False)


def _cift_karari(r):
    return (len(r.guvenilir_adaylar), len(r.belirsiz_adaylar), len(r.tek_cizgiler))


def kiris_genisligi(w, v, uzunluk=500.0):
    """Two parallel LINE faces ``w`` cm apart: paired (reliable) or left as single lines."""
    doc, msp = _doc(v)
    _cizgi(msp, v, (0, 0), (uzunluk, 0))
    _cizgi(msp, v, (0, w), (uzunluk, w))
    return _cift_karari(_kiris(doc, msp, v))


def kiris_ortusme(s, v, uzunluk=200.0, w=50.0):
    """Second face shifted by ``s`` cm along the beam: overlap ratio (0.8) with cap stagger."""
    doc, msp = _doc(v)
    _cizgi(msp, v, (0, 0), (uzunluk, 0))
    _cizgi(msp, v, (s, w), (uzunluk + s, w))
    return _cift_karari(_kiris(doc, msp, v))


def kiris_kap_kaymasi(s, v, uzunluk=1000.0, w=50.0):
    """Long faces shifted by ``s``: the cap stagger limit (width x (1 + 1e-4) + 64 ULP)."""
    return kiris_ortusme(s, v, uzunluk, w)


def kiris_aci(derece, v, uzunluk=500.0, w=30.0):
    """Second face turned by ``derece`` about its start: parallelism (0.25 deg) and end spread (tol)."""
    doc, msp = _doc(v)
    _cizgi(msp, v, (0, 0), (uzunluk, 0))
    t = math.radians(derece)
    _cizgi(msp, v, (0, w), (uzunluk * math.cos(t), w + uzunluk * math.sin(t)))
    return _cift_karari(_kiris(doc, msp, v))


def kiris_aci_kisa(derece, v):
    return kiris_aci(derece, v, uzunluk=100.0)


def kiris_bosluk(g, v, w=30.0):
    """One face drawn as two collinear pieces with gap ``g`` cm: merged into one rail or not."""
    doc, msp = _doc(v)
    _cizgi(msp, v, (0, 0), (200, 0))
    _cizgi(msp, v, (200 + g, 0), (400, 0))
    _cizgi(msp, v, (0, w), (400, w))
    r = _kiris(doc, msp, v)
    return _cift_karari(r) + (tuple(sorted(len(a["kaynak_handle"]) for a in r.guvenilir_adaylar)),)


def kiris_cakisik(d, v):
    """A copy of a face moved ``d`` cm sideways: removed as a duplicate or kept."""
    doc, msp = _doc(v)
    _cizgi(msp, v, (0, 0), (500, 0))
    _cizgi(msp, v, (0, d), (500, d))
    _cizgi(msp, v, (0, 30), (500, 30))
    return _kiris(doc, msp, v).cakisik_silinen_sayisi


def kiris_kisa_cizgi(L, v):
    """A LINE ``L`` cm long: reported as shorter than the endpoint tolerance or not."""
    doc, msp = _doc(v)
    _cizgi(msp, v, (0, 0), (L, 0))
    r = _kiris(doc, msp, v)
    return sum(b.kod == "KIRIS_KISA_CIZGI_BELIRSIZ" for b in r.bulgular)


def _uzama_bas(r, v):
    """Start of the reliable axis, as physical cm along the beam (from the variant's frame)."""
    if not r.guvenilir_adaylar:
        return None
    p, q = r.guvenilir_adaylar[0]["geometri"]
    k = v.ham(1.0)
    c, s = math.cos(math.radians(v.aci)), math.sin(math.radians(v.aci))

    def yerel(pt):
        x, y = pt[0] - v.konum, pt[1] - v.konum
        lx = (x * c + y * s) / k
        return -lx if v.ayna else lx
    return round(min(yerel(p), yerel(q)), 3)


def kiris_kolon_yanal(d, v, w=30.0):
    """Column centre 30 cm before the beam, ``d`` cm off its axis: axis extended to it or not (tol_eksen)."""
    doc, msp = _doc(v)
    _cizgi(msp, v, (0, 0), (500, 0))
    _cizgi(msp, v, (0, w), (500, w))
    return _uzama_bas(_kiris(doc, msp, v, merkezler=[(-30.0, w / 2 + d)]), v)


def kiris_kolon_boyuna(a, v, w=30.0):
    """Column centre on the axis, ``a`` cm before the beam end: extended or not (yuz_max)."""
    doc, msp = _doc(v)
    _cizgi(msp, v, (0, 0), (500, 0))
    _cizgi(msp, v, (0, w), (500, w))
    return _uzama_bas(_kiris(doc, msp, v, merkezler=[(-a, w / 2)]), v)


def kiris_kolon_yakalama(d, v):
    """Column centre ``d`` cm from a face endpoint (along the face): endpoint snapped (tol_uc) or not."""
    doc, msp = _doc(v)
    _cizgi(msp, v, (0, 0), (500, 0))
    return _kiris(doc, msp, v, merkezler=[(-d, 0.0)]).yakalanan_uc_sayisi


def _dikdortgen(msp, v, x0, y0, a, b, katman):
    pts = [v(x0, y0), v(x0 + a, y0), v(x0 + a, y0 + b), v(x0, y0 + b)]
    return msp.add_lwpolyline(pts, close=True, dxfattribs={"layer": katman})


def birim_kisa_kenar(s, v):
    """Five closed rectangles s x 2s on a column layer: unit found from geometry or not (15-120 cm)."""
    doc, msp = _doc(v)
    for i in range(5):
        _dikdortgen(msp, v, i * 1000.0, 0.0, s, 2 * s, "KOLON")
    return birim_tahmin(doc, ["KOLON"]).birim


def kolon_min_kesit(s, v):
    """One s x 60 cm column: prescreen 'below the code value' finding (30 cm, -0.1 %) or not."""
    doc, msp = _doc(v)
    _dikdortgen(msp, v, 0.0, 0.0, s, 60.0, "KOLON")
    ayar = Ayar.olustur(v.birim)
    sonuc = kolonlari_isle(doc, msp, ["KOLON"], ayar, duzelt=False)
    return sum(1 for b in tbdy_on_kontrol(sonuc, ayar) if "MIN" in str(b.kod))


def dikdortgen_carpikligi(e, v, w=30.0, L=300.0):
    """Closed beam outline w x L with one far corner moved ``e`` cm sideways: still a rectangle?"""
    doc, msp = _doc(v)
    pts = [v(0, 0), v(L, 0), v(L, w + e), v(0, w)]
    pl = msp.add_lwpolyline(pts, close=True, dxfattribs={"layer": "KIRIS"})
    return _kapali_dikdortgen_poliline_ekseni(pl) is not None


def blok_cozunurluk(k, v, icerik=100.0):
    """Block content ``icerik`` raw units wide, inserted at scale ``k`` (raw), placed per the variant.

    Not a physical case: the 2^-12 rule is about surviving float bits, so the
    variant's unit is ignored and only position and rotation count.
    """
    from ezdxf.math import Matrix44
    m = Matrix44.scale(k, k, 1.0)
    if v.ayna:
        m = m @ Matrix44.scale(-1.0, 1.0, 1.0)
    m = m @ Matrix44.z_rotate(math.radians(v.aci)) @ Matrix44.translate(v.konum, v.konum, 0.0)
    return donusum_durumu(m, (0.0, 0.0, icerik, icerik)) == GECERLI


# ---------------------------------------------------------------------------
# registry: name -> (function, nominal cm, lower bracket, upper bracket, source, note
#                    [, position dependence intended])

YOKLAMALAR = {
    "kiris_en_min": (kiris_genisligi, 10.0, 9.9, 10.1,
                     "pafta/birim.py Ayar.olustur 10*c + geometri.genislik_sinirlari",
                     "inclusive; band max(16 ULP, 1e-9 x limit)"),
    "kiris_en_max": (kiris_genisligi, 80.0, 79.9, 80.1,
                     "pafta/birim.py Ayar.olustur 80*c + geometri.genislik_sinirlari",
                     "inclusive; band max(16 ULP, 1e-9 x limit)"),
    "kiris_ortusme_orani": (kiris_ortusme, 40.0, 39.0, 41.0,
                            "pafta/kiris_eslestirme.py _eslestirme_build_pair_edges ratio<.8",
                            "200 cm faces, 50 cm apart: ratio 0.8 at a 40 cm shift; 0.8 kept"),
    "kiris_kap_kaymasi": (kiris_kap_kaymasi, 50.0, 49.0, 51.0,
                          "pafta/kiris_eslestirme.py cap_limit=max(width,2 tol)(1+1e-4)+64 ULP",
                          "1000 cm faces 50 cm apart: stagger allowed up to 50.005 cm"),
    "kiris_paralellik_uzun": (kiris_aci, None, 1e-6, 0.3,
                              "pafta/kiris_eslestirme.py _eslestirme_relation |d1-d2|<=tol, sin(0.25 deg)",
                              "500 cm faces: end spread 1 cm (tol_uc) decides, at 0.1146 deg near the origin;"
                              " the broad phase (_eslestirme_candidate_group_pairs) cuts it far from the origin"),
    "kiris_paralellik_kisa": (kiris_aci_kisa, 0.25, 1e-6, 0.4,
                              "pafta/kiris_eslestirme.py _eslestirme_relation sin(0.25 deg)",
                              "100 cm faces: 0.25 deg decides before the 1 cm end spread"),
    "kiris_bosluk": (kiris_bosluk, 1.0, 0.5, 1.5,
                     "pafta/kiris_eslestirme.py _eslestirme_merge_fragments gap<=tol",
                     "tol = Ayar.tol_uc = 1 cm, no band"),
    "kiris_cakisik": (kiris_cakisik, 0.1, 0.05, 0.15,
                      "pafta/kiris.py kirisleri_isle tol_cakisma*2 = 0.2 tol_uc",
                      "sum of the two endpoint distances <= 0.2 cm, no band"),
    "kiris_kisa_cizgi": (kiris_kisa_cizgi, 1.0, 0.5, 1.5,
                         "pafta/kiris.py kirisleri_isle raw_length <= tol_uc",
                         "warning only; no band"),
    "kiris_kolon_yanal": (kiris_kolon_yanal, 10.0, 9.0, 11.0,
                          "pafta/ortak.py eksen_uzat tol_dik = Ayar.tol_eksen (10 cm)",
                          "band 1e-4 x limit + 64 ULP"),
    "kiris_kolon_boyuna": (kiris_kolon_boyuna, 60.0, 59.0, 61.0,
                           "pafta/ortak.py eksen_uzat yuz_max = Ayar.yuz_max (60 cm)",
                           "band 1e-4 x limit + 64 ULP"),
    "kiris_kolon_yakalama": (kiris_kolon_yakalama, 1.0, 0.5, 1.5,
                             "pafta/kiris.py _en_yakin_nokta d <= tol_uc",
                             "no band"),
    "birim_kisa_kenar_alt": (birim_kisa_kenar, 15.0, 14.0, 16.0,
                             "pafta/birim.py KISA_KENAR_CM[0] (_geometrik_aday)",
                             "inclusive, no band"),
    "birim_kisa_kenar_ust": (birim_kisa_kenar, 120.0, 119.0, 121.0,
                             "pafta/birim.py KISA_KENAR_CM[1] (_geometrik_aday)",
                             "inclusive, no band"),
    "kolon_min_kesit": (kolon_min_kesit, 30.0, 29.0, 30.5,
                        "pafta/kural.py esik_altinda(kisa, kolon_min_dikdortgen)",
                        "30 cm, finding below 30 x (1 - 1e-3) = 29.97"),
    "dikdortgen_carpikligi": (dikdortgen_carpikligi, None, 0.001, 1.0,
                              "pafta/geometri.py DIKDORTGEN_BAGIL_TOLERANSI (2e-4 x extent)",
                              "300 x 30 cm outline; the allowance uses the axis-aligned extent"),
    "blok_cozunurluk": (blok_cozunurluk, None, 1e-12, 1.0,
                        "pafta/donusum.py COZUNURLUK_BIT = 12",
                        "flip depends on ULP of the image coordinates by design", True),
}


def _sinifla(kayan, nominal_farkli, kirilmasiz, tasarim):
    if tasarim:
        return "TASARIM_GEREGI_KONUMA_BAGLI"
    if kirilmasiz:
        return "BAZI_VARYANTTA_KIRILMA_YOK"
    if kayan:
        return "KIRILMA_NOKTASI_KAYIYOR"
    if nominal_farkli:
        return "TAM_DEGERDE_GURULTU_KARAR_VERIYOR"
    return "TUTARLI"


def yokla(ad, hizli=False):
    """Flip point of one probe in every variant, and its class.

    The flip point of each variant is compared with the first variant's (cm,
    origin, unrotated): a difference above both ``SAPMA_SINIRI`` (relative)
    and the variant's own float noise (``Varyant.gurultu_cm``) means the same
    physical drawing is decided differently there. ``nominal`` is the value a
    drafter would draw; when the variants disagree AT it while their flip
    points agree within noise, the exact value is decided by rounding.
    """
    fn, nominal, alt, ust, kaynak, not_, *ek = YOKLAMALAR[ad]
    tasarim = bool(ek and ek[0])
    satirlar = []
    for v in varyantlar(hizli):
        karar = lambda x, v=v: fn(x, v)
        sonuc = kirilma_noktasi(karar, alt, ust)
        satir = {"varyant": v.ad(), "kirilma": None, "gurultu_cm": v.gurultu_cm()}
        if sonuc is not None:
            flip, ka, ku = sonuc
            satir.update(kirilma=flip, alti=repr(ka), ustu=repr(ku))
        if nominal is not None:
            satir["nominalde"] = repr(karar(nominal))
        satirlar.append(satir)
    ref = satirlar[0]["kirilma"]
    kayan = []
    for s in satirlar:
        if ref is not None and s["kirilma"] is not None:
            fark = abs(s["kirilma"] - ref)
            s["referanstan_fark_cm"] = fark
            if fark > max(SAPMA_SINIRI * abs(ref), s["gurultu_cm"]):
                kayan.append(s["varyant"])
    flips = [s["kirilma"] for s in satirlar if s["kirilma"] is not None]
    yayilma = (max(flips) / min(flips) - 1.0) if flips else None
    kirilmasiz = [s["varyant"] for s in satirlar if s["kirilma"] is None]
    nominal_farkli = len({s.get("nominalde") for s in satirlar if "nominalde" in s}) > 1
    sinif = _sinifla(kayan, nominal_farkli, kirilmasiz, tasarim)
    return {
        "ad": ad, "kaynak": kaynak, "not": not_, "nominal_cm": nominal,
        "satirlar": satirlar, "bagil_yayilma": yayilma, "kirilmasiz": kirilmasiz,
        "kayan_varyantlar": kayan, "nominal_kararlari_farkli": nominal_farkli, "sinif": sinif,
        "bulgu": sinif not in ("TUTARLI", "TASARIM_GEREGI_KONUMA_BAGLI"),
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--hizli", action="store_true")
    ap.add_argument("--json")
    ap.add_argument("--yoklama", nargs="*")
    args = ap.parse_args(argv)
    adlar = args.yoklama or list(YOKLAMALAR)
    sonuclar = []
    for ad in adlar:
        t = time.perf_counter()
        r = yokla(ad, args.hizli)
        r["sure_s"] = round(time.perf_counter() - t, 2)
        sonuclar.append(r)
        flips = [s["kirilma"] for s in r["satirlar"] if s["kirilma"] is not None]
        print(f"{ad:24s} nominal={r['nominal_cm']!s:6s} "
              f"kirilma=[{min(flips) if flips else '-'!s} .. {max(flips) if flips else '-'!s}] "
              f"yayilma={r['bagil_yayilma'] if r['bagil_yayilma'] is None else format(r['bagil_yayilma'], '.3g')} "
              f"{r['sinif']} ({r['sure_s']} s)")
        if r["bulgu"]:
            for s in r["satirlar"]:
                if not (s["varyant"] in r["kayan_varyantlar"] or s["kirilma"] is None
                        or r["sinif"] == "TAM_DEGERDE_GURULTU_KARAR_VERIYOR"):
                    continue
                print(f"    {s['varyant']:22s} {s['kirilma']!r:24s} {s.get('alti', '')} -> {s.get('ustu', '')}"
                      f"  nominalde={s.get('nominalde', '')}")
        sys.stdout.flush()
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(sonuclar, f, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
