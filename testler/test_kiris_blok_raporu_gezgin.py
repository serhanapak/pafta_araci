"""Beam engine: the "beam-layer geometry inside a block" report read through the shared walker.

``kirisleri_isle`` does not pair block geometry on the direct (non-isolated)
path; it REPORTS the beam-layer sources it finds inside block references
(``KIRIS_INSERT_TEMSILI_INCELENMEDI``). The report must not change when its
traversal moves to ``pafta.blok_gezgini``.

``ALTIN_COKMELI`` holds SHA-256 digests of the complete finding list of the engine
(code, severity, position, handle, detail, in report order; not the translated message) and of the outcome type for
seeded random drawings, 25 drawings per digest. They were written by the
UNMODIFIED engine (commit 2971586, a detached worktree) with

    PYTHONPATH=<reference tree> python testler/test_kiris_blok_raporu_gezgin.py

``ALTIN`` is that record with the slices re-recorded after the crash on a
reference without a block definition was fixed (27 drawings).

Synthetic drawings only: agreement here is not accuracy on real sheets.
"""
import hashlib
import json
import math
import random

import ezdxf
from ezdxf.xclip import XClip

from pafta.birim import Ayar
from pafta.kiris import kirisleri_isle

ADET, DILIM = 500, 25
TOHUM = 86101
KATMANLAR = ("0", "KIRIS", "Kiris", "DIGER")
ACILAR = (0.0, 0.0, 17.0, 30.0, 90.0, 137.5, 270.0)


def _icerik(rng, blok):
    """Random beam-layer (and other) entities in one block definition."""
    for _ in range(rng.randint(0, 4)):
        katman = rng.choice(KATMANLAR)
        tur = rng.choice(("LINE", "LINE", "LW", "LW_YAY", "LW_BOZUK", "POLY", "POLY_YAY", "HATCH", "HATCH_YAY",
                          "CIRCLE", "TEXT", "ARC"))
        x, y, w, h = rng.uniform(-200, 200), rng.uniform(-200, 200), rng.choice((25, 30, 50)), rng.choice((300, 450))
        ek = {"layer": katman}
        if rng.random() < 0.08:
            ek["invisible"] = 1
        if tur == "LINE":
            blok.add_line((x, y), (x + h, y), dxfattribs=ek)
        elif tur == "LW":
            blok.add_lwpolyline([(x, y), (x + h, y), (x + h, y + w), (x, y + w)], close=True, dxfattribs=ek)
        elif tur == "LW_YAY":
            blok.add_lwpolyline([(x, y, 0, 0, 0.4), (x + h, y, 0, 0, 0), (x + h, y + w, 0, 0, -0.2), (x, y + w)],
                                close=rng.random() < 0.5, dxfattribs=ek)
        elif tur == "LW_BOZUK":
            # degenerate outlines: one vertex, or coincident vertices with a bulge
            blok.add_lwpolyline([(x, y, 0, 0, 1.0)] * rng.randint(1, 2), dxfattribs=ek)
        elif tur == "POLY":
            blok.add_polyline2d([(x, y), (x + h, y), (x + h, y + w)], dxfattribs=ek)
        elif tur == "POLY_YAY":
            blok.add_polyline2d([(x, y, 0.5), (x + h, y, 0.0)][:rng.randint(1, 2)], format="xyb", dxfattribs=ek)
        elif tur == "HATCH":
            blok.add_hatch(dxfattribs=ek).paths.add_polyline_path(
                [(x, y), (x + h, y), (x + h, y + w), (x, y + w)], is_closed=True)
        elif tur == "HATCH_YAY":
            blok.add_hatch(dxfattribs=ek).paths.add_edge_path().add_arc((x, y), w, 0, 360)
        elif tur == "CIRCLE":
            blok.add_circle((x, y), w, dxfattribs=ek)
        elif tur == "ARC":
            blok.add_arc((x, y), w, 10, 200, dxfattribs=ek)
        else:
            blok.add_text("K101 25/50", dxfattribs={**ek, "height": 12, "insert": (x, y)})


def _referans(rng, yer, ad, konum_olcegi=1.0):
    s = rng.choice((1.0, 1.0, 0.5, 2.0, 100.0))
    bicim = rng.choice(("tekduze", "tekduze", "tekduze", "aynali", "esit_degil", "esit_degil_aynali"))
    xs, ys = s, s
    if bicim in ("aynali", "esit_degil_aynali"):
        xs = -s
    if bicim in ("esit_degil", "esit_degil_aynali"):
        ys = s * rng.choice((1.7, 0.6))
    ek = {"layer": rng.choice(KATMANLAR), "rotation": rng.choice(ACILAR), "xscale": xs, "yscale": ys, "zscale": s}
    if rng.random() < 0.25:
        ek.update(column_count=rng.randint(1, 3), row_count=rng.randint(1, 3),
                  column_spacing=rng.choice((0.0, 300.0, 500.0)), row_spacing=rng.choice((0.0, 400.0)))
    if rng.random() < 0.05:
        ek["invisible"] = 1
    ref = yer.add_blockref(ad, (rng.uniform(-5e3, 5e3) * konum_olcegi, rng.uniform(-5e3, 5e3) * konum_olcegi),
                           dxfattribs=ek)
    zar = rng.random()
    if zar < 0.12:
        XClip(ref).set_block_clipping_path([(rng.uniform(-300, 0), rng.uniform(-300, 0)),
                                            (rng.uniform(10, 400), rng.uniform(10, 400))])
    elif zar < 0.20:
        # an unusable transformation: a scale the DXF attribute checks would refuse
        ref.dxf.__dict__[rng.choice(("xscale", "yscale"))] = rng.choice((1e-20, 1e-20, 0.0, 1e-13, math.nan, math.inf))
    elif zar < 0.23:
        # tiny but proportionate scale far from the origin
        for ad_ in ("xscale", "yscale", "zscale"):
            ref.dxf.__dict__[ad_] = 1e-7
        ref.dxf.insert = (4e8, 3e8)
    return ref


def _cizim(rng):
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    yaprak = [f"Y{i}" for i in range(3)]
    orta = [f"O{i}" for i in range(2)]
    ust = [f"U{i}" for i in range(2)]
    for ad in yaprak:
        _icerik(rng, doc.blocks.new(ad))
    for ad in orta:
        blok = doc.blocks.new(ad)
        _icerik(rng, blok)
        for _ in range(rng.randint(0, 2)):
            _referans(rng, blok, rng.choice(yaprak), 0.05)
        _icerik(rng, blok)
    for ad in ust:
        blok = doc.blocks.new(ad)
        for _ in range(rng.randint(0, 2)):
            _referans(rng, blok, rng.choice(orta + yaprak), 0.05)
        _icerik(rng, blok)
    zar = rng.random()
    if zar < 0.06:
        doc.blocks.get(rng.choice(orta)).add_blockref(rng.choice(ust), (10, 10))      # cycle through two levels
    elif zar < 0.10:
        ad = rng.choice(ust + orta + yaprak)
        doc.blocks.get(ad).add_blockref(ad, (5, 5), dxfattribs={"layer": "KIRIS"})     # a block holding itself
    elif zar < 0.13:
        doc.blocks.get(rng.choice(orta)).add_blockref("TANIMSIZ", (0, 0))             # reference without a definition
    # plain model-space beam lines so that the rest of the engine has work to do
    for i in range(rng.randint(0, 2)):
        y = 900.0 * i
        msp.add_line((0, y), (500, y), dxfattribs={"layer": "KIRIS"})
        msp.add_line((0, y + 25), (500, y + 25), dxfattribs={"layer": "KIRIS"})
    for _ in range(rng.randint(1, 6)):
        _referans(rng, msp, rng.choice(ust + ust + orta + yaprak))
    if rng.random() < 0.03:
        msp.add_blockref("TANIMSIZ", (0, 0), dxfattribs={"layer": "KIRIS"})
    return doc


def _duz(deger):
    if isinstance(deger, float):
        return float(f"{deger:.9g}") if math.isfinite(deger) else repr(deger)
    if isinstance(deger, dict):
        return {str(k): _duz(v) for k, v in deger.items()}
    if isinstance(deger, (list, tuple)):
        return [_duz(v) for v in deger]
    if isinstance(deger, (set, frozenset)):
        return sorted(_duz(v) for v in deger)
    return deger if isinstance(deger, (str, int, bool, type(None))) else str(deger)


def _sonuc(doc):
    """Canonical form of everything the engine reports for one drawing."""
    try:
        sonuc = kirisleri_isle(doc, doc.modelspace(), ["KIRIS"], [], Ayar.olustur("cm"), duzelt=False)
    except Exception as hata:  # noqa: BLE001 - a crash of the old engine is part of the record
        return {"hata": type(hata).__name__, "metin": str(hata)}
    return {"kiris": [len(sonuc.cizgiler), len(sonuc.eksenler), len(sonuc.guvenilir_adaylar), len(sonuc.belirsiz_adaylar)],
            "bulgular": [[b.kod, b.siddet, _duz(b.konum), _duz(b.handle), _duz(b.detay)] for b in sonuc.bulgular]}


def _blok_raporu(doc):
    return [b for b in kirisleri_isle(doc, doc.modelspace(), ["KIRIS"], [], Ayar.olustur("cm"), duzelt=False).bulgular
            if b.kod == "KIRIS_INSERT_TEMSILI_INCELENMEDI"]


COKME_KAYDI = {"hata": "TypeError", "metin": "'NoneType' object is not iterable"}


def _tanimsiz_referansa_ulasilir(doc):
    """True when a model-space reference leads, through block definitions, to a reference naming no definition."""
    def bak(ad, gorulen):
        if ad in gorulen:
            return False
        blok = doc.blocks.get(ad)
        if blok is None:
            return True
        return any(bak(c.dxf.name, gorulen | {ad}) for c in blok if c.dxftype() == "INSERT")
    return any(bak(ref.dxf.name, frozenset()) for ref in doc.modelspace().query("INSERT"))


def _ozetler(eski_cokme=False):
    """Digests and counters; ``eski_cokme`` puts the old crash record back where a definition is missing."""
    rng = random.Random(TOHUM)
    ozetler, sayac, tanimsiz = [], {"rapor": 0, "kaynak": 0, "hata": 0}, []
    for dilim in range(ADET // DILIM):
        h = hashlib.sha256()
        for _ in range(DILIM):
            doc = _cizim(rng)
            kayit = _sonuc(doc)
            if _tanimsiz_referansa_ulasilir(doc):
                tanimsiz.append(dilim)
                if eski_cokme:
                    assert "hata" not in kayit
                    kayit = dict(COKME_KAYDI)
            if "hata" in kayit:
                sayac["hata"] += 1
            else:
                raporlar = [b for b in kayit["bulgular"] if b[0] == "KIRIS_INSERT_TEMSILI_INCELENMEDI"]
                sayac["rapor"] += len(raporlar)
                sayac["kaynak"] += sum(len(b[4]["kaynak_geometriler"]) for b in raporlar)
            h.update(json.dumps(kayit, sort_keys=True, ensure_ascii=True).encode())
        ozetler.append(h.hexdigest())
    sayac["tanimsiz_dilimler"] = tanimsiz
    return ozetler, sayac


# Written by the UNMODIFIED engine (commit 2971586): 27 of the 500 drawings crashed there with
# TypeError because a reference named a block without a definition.
ALTIN_COKMELI = [
    "2863b99398c35770614b59ddb90621bc4e7979c84a9622e0e91cbbede44ffa5d",
    "d192dfdd94fe21f19aded99763ba244c3679327f06f24fec9ad08920f23f7c26",
    "155890fcabd34769d7859a26bba87e5fd038fcfd136de6abc8b3fea924adc8bb",
    "85ebe3d83a1b170a69f5e97f49352a2af4919628b730a09a6c2a204bb36fc73d",
    "2226a6a7667835b8be90bc046e295814e7e7bb59cdd87655a5ba329abeaa86fc",
    "cc96e4875db97a56aeff01a0191d5f1d1a5539ab46cde775399aa9fbd0d5ff4e",
    "25ed83cd7309046c215d6101cb763d3a38c7618b83de48a46ae228e8ad419281",
    "d48afbace5da563affa536ebf06a80d3db76aa3e0e4027899917543c5a5ceaa3",
    "5f20dfb8aeb75f8cbc9d3c3773d14d02ae1fdca2d5c99fec3b359e520488fd0f",
    "9223ad47eb282889a454e422239e32b21841555a608bedf9a215bb8b97bf3d44",
    "0db349d453c2f912e3d09939ad313730a292acc8abcfb7c6ae956be87eb88a60",
    "05a3d5c6ca004194385e9e73bbca43d19225a364cdcb209453980214449b77d1",
    "5d94180b1473145d2fe14721fad2ad63a4a560037053e541c11839be763b69f4",
    "afa96990456059036c5ac96f4fcba62c20c1e0931edda856f1111d57e41917df",
    "b60bcd89130ab4275c24e155df846c2102d8212cbed1d62074a43f8925002514",
    "43f76278e05fb3e0099c79418ced3541baa769d1192b8d8535f7ce73461cbfe7",
    "fa9ef1ff29dfc017966f142d178158a5fe9ab1701232579140e9a43136953d6e",
    "c8565aeb988e31419f72eb86d07824853ca17885f62939f39a92923fc214efc8",
    "524499ee768dfeb79aa37bef2381236e6bdeeb4acacb598203ecfc5238706b34",
    "dc282c3f7ad3bb6dbd47bd6ccfa9095df7a5edfeca74f700328202d8d6b59b7f",
]
ALTIN_COKMELI_SAYAC = {'rapor': 1286, 'kaynak': 3505, 'hata': 27}

# Slices re-recorded after the missing-definition crash was fixed; every other slice is the old digest.
YENIDEN_KAYIT = {
    0: "cffdbb6555d202d3b38fe980a00d3006be8c161daddb25b88a8714cc61859fc2",
    1: "b7bac190b51b7692737501a97310ca3931cca732e88ce4303a7f827e7133a2d9",
    4: "82ebb8bdfaba1cec8087d2f1c0472bf568594df7a6ba86896cb7a691f2b5fe2d",
    6: "7fb91a90d0877595b76236b5b9e991c181721c6af555db954946fd0941a7405a",
    7: "a53e88fe04a7687072ece4aa2182e0d59d2884e94e9ee82d428fbdef5827f038",
    8: "ba3849c4e586c284a95f118d7c263237b517c6ee3484b4c4732a89be3e24fe9d",
    9: "1333b362e45c587cc8eb339fd317f5f104ac84aade348648543ea7356114d216",
    10: "85fde9b29317218895adccf88af68af7887460ba384e24fc0ccec1dcf28f0cf1",
    13: "c31b30df18a2935600fe715d120fd72ef32dba03f15bd0364133c1a4b3360bbd",
    14: "05009792eac55d828b4c48e6541cc0b3920d9f2e5290a8b16ec76dff9e2fe3ad",
    15: "412a5e3bde1c320315abb54e9fdd830491f8baaf6189c7c9a196329dfa127f8c",
    16: "79b65edf6cba824043ccf00104c3142eb092df5dab29797e46b9711f46ba2929",
    17: "d3f88ac13a06134503c15b9764084e028301fedec5dc8cd0f2405b2bd6c6f440",
    18: "1685d5d1ed3f11cf451f0ddda4a27802ec197d676eac7b792cf44a6b70f155bb",
    19: "7d551d19edef13b453ce419bb74307dd46e6f7f94b37d4b969d36be776830838",
}
ALTIN = [YENIDEN_KAYIT.get(i, ozet) for i, ozet in enumerate(ALTIN_COKMELI)]
ALTIN_SAYAC = {'rapor': 1356, 'kaynak': 3708, 'hata': 0}


def _sayilar(sayac):
    return {ad: sayac[ad] for ad in ("rapor", "kaynak", "hata")}


def test_blok_raporu_degismemis_motorun_kaydi_ile_ayni():
    ozetler, sayac = _ozetler()
    assert _sayilar(sayac) == ALTIN_SAYAC
    farkli = [i for i, (a, b) in enumerate(zip(ALTIN, ozetler)) if a != b]
    assert len(ozetler) == len(ALTIN) and not farkli, f"slices that differ from the record: {farkli}"
    # only slices holding a drawing with a reachable definition-less reference were re-recorded
    assert sorted(set(sayac["tanimsiz_dilimler"])) == sorted(YENIDEN_KAYIT)
    assert len(sayac["tanimsiz_dilimler"]) == ALTIN_COKMELI_SAYAC["hata"]


def test_yeniden_kayit_yalniz_tanimsiz_referansli_cizimlerde_farkli():
    """Putting the old crash record back on the 27 drawings that reach a definition-less reference
    reproduces every digest of the unmodified engine: nothing else changed."""
    ozetler, sayac = _ozetler(eski_cokme=True)
    assert _sayilar(sayac) == ALTIN_COKMELI_SAYAC
    assert ozetler == ALTIN_COKMELI


def test_kayit_yeterince_rapor_iceriyor():
    """The record is not vacuous: many reports, many sources, and some crashes of the old code kept as they are."""
    assert ALTIN_SAYAC["rapor"] > 800 and ALTIN_SAYAC["kaynak"] > 3000


def test_dizi_referansinda_kaynak_bir_kez_bildirilir():
    doc = ezdxf.new("R2010")
    doc.blocks.new("B").add_line((0, 0), (400, 0), dxfattribs={"layer": "0"})
    ref = doc.modelspace().add_blockref("B", (0, 0), dxfattribs={
        "layer": "KIRIS", "column_count": 3, "row_count": 2, "column_spacing": 500, "row_spacing": 300})
    (rapor,) = _blok_raporu(doc)
    assert rapor.handle == ref.dxf.handle
    assert [(g["entity_turu"], g["katman"], g["insert_zinciri"]) for g in rapor.detay["kaynak_geometriler"]] == [
        ("LINE", "KIRIS", [ref.dxf.handle])]


def test_gecersiz_olcekli_referansin_icerigi_bildirilmeye_devam_eder():
    """The report names sources; it never used the transformation, so an unusable one does not hide them."""
    doc = ezdxf.new("R2010")
    cizgi = doc.blocks.new("B").add_line((0, 0), (400, 0), dxfattribs={"layer": "KIRIS"})
    ref = doc.modelspace().add_blockref("B", (0, 0))
    ref.dxf.__dict__["xscale"] = 1e-20
    (rapor,) = _blok_raporu(doc)
    assert [g["handle"] for g in rapor.detay["kaynak_geometriler"]] == [cizgi.dxf.handle]


def test_esit_olmayan_olcekte_bozuk_yayli_cevre_bildirilmeye_devam_eder():
    """A one-vertex bulged outline cannot be transformed under a non-uniform scale; it is still a source."""
    doc = ezdxf.new("R2010")
    blok = doc.blocks.new("B")
    bozuk = blok.add_lwpolyline([(0, 0, 0, 0, 1.0)], dxfattribs={"layer": "KIRIS"})
    yayli = blok.add_lwpolyline([(0, 0, 0, 0, 0.5), (300, 0), (300, 25)], dxfattribs={"layer": "KIRIS"})
    doc.modelspace().add_blockref("B", (0, 0), dxfattribs={"xscale": 2, "yscale": 3, "rotation": 17})
    (rapor,) = _blok_raporu(doc)
    assert [(g["handle"], g["entity_turu"]) for g in rapor.detay["kaynak_geometriler"]] == [
        (bozuk.dxf.handle, "LWPOLYLINE"), (yayli.dxf.handle, "LWPOLYLINE")]


def test_ic_ice_uc_seviye_zincir_ve_katman_devri():
    doc = ezdxf.new("R2010")
    cizgi = doc.blocks.new("C").add_line((0, 0), (400, 0), dxfattribs={"layer": "0"})
    r3 = doc.blocks.new("B").add_blockref("C", (5, 5), dxfattribs={"layer": "0", "rotation": 30})
    r2 = doc.blocks.new("A").add_blockref("B", (5, 5), dxfattribs={"layer": "KIRIS", "xscale": -1})
    r1 = doc.modelspace().add_blockref("A", (0, 0), dxfattribs={"layer": "DIGER", "rotation": 137.5})
    (rapor,) = _blok_raporu(doc)
    assert rapor.detay["kaynak_geometriler"] == [{
        "handle": cizgi.dxf.handle, "entity_turu": "LINE", "katman": "KIRIS",
        "insert_zinciri": [r1.dxf.handle, r2.dxf.handle, r3.dxf.handle]}]


def test_kopya_nesnede_kopyanin_kendi_kimligi_bildirilir():
    """A block entity made by copying another one is reported with its own handle, not its source's."""
    doc = ezdxf.new("R2010")
    asil = doc.modelspace().add_line((0, 0), (400, 0), dxfattribs={"layer": "KIRIS"})
    kopya = asil.copy()
    doc.blocks.new("B").add_entity(kopya)
    assert kopya.source_of_copy is asil and kopya.dxf.handle not in (None, asil.dxf.handle)
    ref = doc.modelspace().add_blockref("B", (0, 1000))
    (rapor,) = _blok_raporu(doc)
    assert rapor.handle == ref.dxf.handle
    assert [g["handle"] for g in rapor.detay["kaynak_geometriler"]] == [kopya.dxf.handle]


def test_tanimi_olmayan_blok_referansi_cokertmez():
    """A top-level reference naming a block without a definition contributes no sources and raises nothing."""
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    msp.add_line((0, 0), (500, 0), dxfattribs={"layer": "KIRIS"})
    msp.add_line((0, 25), (500, 25), dxfattribs={"layer": "KIRIS"})
    msp.add_blockref("YOK", (0, 0), dxfattribs={"layer": "KIRIS"})
    assert _blok_raporu(doc) == []
    sonuc = kirisleri_isle(doc, msp, ["KIRIS"], [], Ayar.olustur("cm"), duzelt=False)
    assert len(sonuc.cizgiler) == 2


def test_ic_ice_tanimsiz_referans_obur_kaynaklari_gizlemez():
    """A nested reference without a definition is skipped; the sources beside it are still reported."""
    doc = ezdxf.new("R2010")
    blok = doc.blocks.new("B")
    once = blok.add_line((0, 0), (400, 0), dxfattribs={"layer": "KIRIS"})
    blok.add_blockref("YOK", (0, 0), dxfattribs={"layer": "KIRIS"})
    sonra = blok.add_line((0, 25), (400, 25), dxfattribs={"layer": "KIRIS"})
    ref = doc.modelspace().add_blockref("B", (0, 0))
    (rapor,) = _blok_raporu(doc)
    assert rapor.handle == ref.dxf.handle
    assert [g["handle"] for g in rapor.detay["kaynak_geometriler"]] == [once.dxf.handle, sonra.dxf.handle]
    assert all(g["insert_zinciri"] == [ref.dxf.handle] for g in rapor.detay["kaynak_geometriler"])


if __name__ == "__main__":
    import pafta
    ozetler, sayac = _ozetler()
    print("#", pafta.__file__)
    print("ALTIN = [")
    for o in ozetler:
        print(f'    "{o}",')
    print("]")
    print("ALTIN_SAYAC =", _sayilar(sayac))
