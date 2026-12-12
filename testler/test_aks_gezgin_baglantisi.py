"""Axis reader: block references read through the shared walker.

``kaynak_akslari_oku`` must give the same answer when the traversal of block
references moves to ``pafta.blok_gezgini``: same axes, names, candidates,
findings and order.

``ALTIN`` holds SHA-256 digests of the COMPLETE result object (every field,
every finding with code, severity, position, handle and detail, in report
order; floats as ``float.hex()``, so the comparison is bit exact; the
translated message text is left out) for seeded random drawings, read three
ways each (whole drawing, analysis region, analysis region with a context
region and context layers), 20 drawings per digest. They were written by the
UNMODIFIED reader (commit 2971586, a detached worktree) with

    PYTHONPATH=<reference tree> python testler/test_aks_gezgin_baglantisi.py

``ALTIN_EK`` is the same record for a second set of drawings (block base
points off the origin, tilted extrusions, arrays at every nesting level),
written the same way by the reader of commit d57413d, before array cells and
unequal scale factors were read through the walker.

Digests rewritten on purpose, once: the cycle rule. The reader left the
top-level block out of the names on the path, so a block that reaches itself
again was read one level deeper and its content counted twice. Nine drawings
hold such a cycle that is read (whole-drawing read only; with a region the
reference's extent cannot be computed and the reader leaves it out, as
before). In each of them every entry that left the record lies on a chain that
re-enters a block already on it, and the cycle finding names the chain one
reference shorter; nothing else changed in any of the 2160 reads:

    ALTIN     slice  6: drawings 129 (Y1 in Y1), 139 (U1 in U1)
    ALTIN     slice 16: drawing  333 (Y0 in Y0)
    ALTIN     slice 17: drawing  350 (U1 > O1 > U1)
    ALTIN     slice 21: drawing  427 (U1 > O0 > U1)
    ALTIN     slice 23: drawing  472 (U0 in U0; 10 vertical axes -> 6)
    ALTIN_EK  slice  5: drawing  107 (O0 in O0)
    ALTIN_EK  slice  6: drawing  139 (Y2 in Y2)
    ALTIN_EK  slice  7: drawing  157 (O0 > U1 > O0; 4 vertical axes -> 3, and the
                        remaining axis keeps its label "A", which the second
                        reading had made ambiguous)

Digests of these slices before the fix (reader of d57413d):
    ALTIN     6 3056b50b632264dd51119d672dc993470937b88f2241c990d58917a5c48cda98
    ALTIN    16 6cb9e92cdfe652eb1f9bad88114fe6c52f9f6b736d0ef14c31c8147524b42544
    ALTIN    17 4ac140cec789bb5744d2dc5214921478ab7df224bf688ffd365ae08a976bc4f8
    ALTIN    21 c90f77041c7e048a3bf20ae815b0a363901e434188eb312e8da4cca704a080c0
    ALTIN    23 90e3a1075bb2297acbca5dd05a5c2b74ab8c0fb9904d07926f0a7e6bc49cd62f
    ALTIN_EK  5 87b95342f150103f1c4bdf897daf6dca93b9d302fd467f54d8f893d9fbc95239
    ALTIN_EK  6 019378a43483a66b7bc2091a6f2100ca0c68cd65faf754e361e7f54294c64608
    ALTIN_EK  7 5cc70c4ef8765679ebebef0b468c2b5744f4af40d2959b5f356ffbd7dedbd64a

Synthetic drawings only: agreement here is not accuracy on real sheets. The
digests depend on the platform's ``math`` library.
"""
from testler.altin_platformu import yalniz_kayit_platformunda
import hashlib
import json
import math
import random

import ezdxf
from ezdxf import bbox as ezdxf_bbox
from ezdxf.xclip import XClip

from pafta import aks, blok_gezgini as bg
from pafta.aks import kaynak_akslari_oku
from pafta.birim import Ayar

ADET, DILIM = 480, 20
TOHUM = 86201
KATMANLAR = ("0", "AKS", "aks", "DIGER", "KOLON")
ACILAR = (0.0, 0.0, 0.0, 90.0, 180.0, 270.0, 17.0, 30.0, 137.5)
ETIKETLER = ("A", "B", "C", "D", "1", "2", "3", "12", "A'", "K101", "not")


def _balon(rng, yer, x, y, r, katman):
    """A circle with a label in it (TEXT or MTEXT), as axis bubbles are drawn."""
    yer.add_circle((x, y), r, dxfattribs={"layer": katman})
    etiket = rng.choice(ETIKETLER)
    if rng.random() < 0.7:
        metin = yer.add_text(etiket, dxfattribs={"layer": katman, "height": r * 0.8})
        metin.dxf.insert = (x - r * 0.3, y - r * 0.4)
    else:
        yer.add_mtext(etiket, dxfattribs={"layer": katman, "char_height": r * 0.8, "insert": (x - r * 0.3, y + r * 0.4)})


def _icerik(rng, yer, olcek=1.0):
    """Axis lines, bubbles, labels and other axis-layer geometry in one layout."""
    for _ in range(rng.randint(0, 5)):
        katman = rng.choice(KATMANLAR)
        ek = {"layer": katman}
        if rng.random() < 0.06:
            ek["invisible"] = 1
        x, y = rng.uniform(-2000, 2000) * olcek, rng.uniform(-2000, 2000) * olcek
        boy, r = rng.choice((1500.0, 3000.0, 6000.0)) * olcek, rng.choice((20.0, 35.0)) * olcek
        tur = rng.choice(("DUSEY", "DUSEY", "YATAY", "YATAY", "DUSEY_BALON", "YATAY_BALON", "EGIK", "SIFIR", "LW",
                          "LW_BOZUK", "POLY", "ARC", "HATCH", "SPLINE", "ALTIGEN", "METIN", "DAIRE", "ATTDEF"))
        if tur == "DUSEY":
            yer.add_line((x, y), (x, y + boy), dxfattribs=ek)
        elif tur == "YATAY":
            yer.add_line((x, y), (x + boy, y), dxfattribs=ek)
        elif tur == "DUSEY_BALON":
            yer.add_line((x, y), (x, y + boy), dxfattribs=ek)
            _balon(rng, yer, x, y - r, r, rng.choice((katman, "AKS", "DIGER")))
            if rng.random() < 0.4:
                _balon(rng, yer, x, y + boy + r, r, katman)
        elif tur == "YATAY_BALON":
            yer.add_line((x, y), (x + boy, y), dxfattribs=ek)
            _balon(rng, yer, x - r, y, r, rng.choice((katman, "AKS", "DIGER")))
        elif tur == "EGIK":
            yer.add_line((x, y), (x + boy, y + boy * rng.choice((0.3, 1.0))), dxfattribs=ek)
        elif tur == "SIFIR":
            yer.add_line((x, y), (x, y), dxfattribs=ek)
        elif tur == "LW":
            yer.add_lwpolyline([(x, y, 0, 0, rng.choice((0.0, 0.4))), (x + boy, y), (x + boy, y + 50)], dxfattribs=ek)
        elif tur == "LW_BOZUK":
            yer.add_lwpolyline([(x, y, 0, 0, 1.0)] * rng.randint(1, 2), dxfattribs=ek)
        elif tur == "POLY":
            yer.add_polyline2d([(x, y, 0.5), (x + boy, y, 0.0)][:rng.randint(1, 2)], format="xyb", dxfattribs=ek)
        elif tur == "ARC":
            yer.add_arc((x, y), r * 3, 10, 200, dxfattribs=ek)
        elif tur == "HATCH":
            yer.add_hatch(dxfattribs=ek).paths.add_polyline_path(
                [(x, y), (x + 40, y), (x + 40, y + 40), (x, y + 40)], is_closed=True)
        elif tur == "SPLINE":
            yer.add_spline([(x, y), (x + 100, y + 50), (x + 200, y), (x + 300, y + 80)], dxfattribs=ek)
        elif tur == "ALTIGEN":
            # closed LINE loop with a label inside: a polygon bubble at the end of an axis
            kose = [(x + r * math.cos(math.radians(60 * i)), y + r * math.sin(math.radians(60 * i))) for i in range(6)]
            for i in range(6):
                yer.add_line(kose[i], kose[(i + 1) % 6], dxfattribs={"layer": rng.choice((katman, "DIGER"))})
            metin = yer.add_text(rng.choice(ETIKETLER), dxfattribs={"layer": katman, "height": r * 0.6})
            metin.dxf.insert = (x - r * 0.2, y - r * 0.3)
            yer.add_line((x + r, y), (x + r + boy, y), dxfattribs={"layer": "AKS"})
        elif tur == "METIN":
            yer.add_text(rng.choice(ETIKETLER), dxfattribs={**ek, "height": r, "insert": (x, y)})
        elif tur == "DAIRE":
            yer.add_circle((x, y), r, dxfattribs=ek)
        else:
            yer.add_attdef("AD", (x, y), dxfattribs={**ek, "height": r, "text": "A"})


def _izgara(rng, blok):
    """A small labelled grid: what an axis block usually holds."""
    r = 30.0
    for i in range(rng.randint(2, 4)):
        x = i * rng.choice((400.0, 550.0))
        blok.add_line((x, 0), (x, 2500), dxfattribs={"layer": rng.choice(("0", "AKS"))})
        blok.add_circle((x, -r), r, dxfattribs={"layer": "AKS"})
        blok.add_text(str(i + 1), dxfattribs={"layer": "AKS", "height": 25}).dxf.insert = (x - 8, -r - 10)
    for j in range(rng.randint(2, 3)):
        y = j * 600.0 + 100
        blok.add_line((-200, y), (2200, y), dxfattribs={"layer": "AKS"})
        blok.add_circle((-200 - r, y), r, dxfattribs={"layer": "AKS"})
        blok.add_text("ABCD"[j], dxfattribs={"layer": "AKS", "height": 25}).dxf.insert = (-200 - r - 8, y - 10)


def _balon_blogu(blok):
    """Two concentric circles and four radial tick strokes (a bubble symbol), plus an axis line."""
    blok.add_circle((0, 0), 30, dxfattribs={"layer": "0"})
    blok.add_circle((0, 0), 24, dxfattribs={"layer": "0"})
    for aci in (0, 90, 180, 270):
        c, s = math.cos(math.radians(aci)), math.sin(math.radians(aci))
        blok.add_line((30 * c, 30 * s), (38 * c, 38 * s), dxfattribs={"layer": "0"})
    blok.add_text("A", dxfattribs={"layer": "0", "height": 20}).dxf.insert = (-7, -9)
    blok.add_line((0, 38), (0, 3000), dxfattribs={"layer": "AKS"})


def _referans(rng, yer, ad, konum=5000.0, katmanlar=KATMANLAR):
    s = rng.choice((1.0, 1.0, 1.0, 0.5, 2.0, 10.0))
    bicim = rng.choice(("tekduze", "tekduze", "tekduze", "tekduze", "aynali", "aynali", "esit_degil", "esit_degil_aynali"))
    xs, ys = s, s
    if bicim in ("aynali", "esit_degil_aynali"):
        xs = -s
    if bicim in ("esit_degil", "esit_degil_aynali"):
        ys = s * rng.choice((1.7, 0.6))
    ek = {"layer": rng.choice(katmanlar), "rotation": rng.choice(ACILAR), "xscale": xs, "yscale": ys, "zscale": s}
    if rng.random() < 0.22:
        ek.update(column_count=rng.randint(1, 3), row_count=rng.randint(1, 3),
                  column_spacing=rng.choice((0.0, 3000.0, 5000.0)), row_spacing=rng.choice((0.0, 4000.0)))
    if rng.random() < 0.04:
        ek["invisible"] = 1
    ref = yer.add_blockref(ad, (rng.uniform(-konum, konum), rng.uniform(-konum, konum)), dxfattribs=ek)
    zar = rng.random()
    if zar < 0.10:
        XClip(ref).set_block_clipping_path([(rng.uniform(-900, 0), rng.uniform(-900, 0)),
                                            (rng.uniform(10, 2500), rng.uniform(10, 2500))])
    elif zar < 0.17:
        # an unusable transformation: a scale the DXF attribute checks would refuse
        ref.dxf.__dict__[rng.choice(("xscale", "yscale"))] = rng.choice((1e-20, 1e-20, 0.0, 1e-13, 1e-11, math.nan, math.inf))
    elif zar < 0.20:
        # tiny but proportionate scale far from the origin
        for ad_ in ("xscale", "yscale", "zscale"):
            ref.dxf.__dict__[ad_] = 1e-7
        ref.dxf.insert = (4e8, 3e8)
    elif zar < 0.23:
        ref.dxf.extrusion = (0, 0, -1)
    return ref


def _cizim(rng):
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    yaprak = [f"Y{i}" for i in range(3)]
    orta = [f"O{i}" for i in range(2)]
    ust = [f"U{i}" for i in range(2)]
    for ad in yaprak:
        blok = doc.blocks.new(ad)
        (_izgara if rng.random() < 0.35 else _icerik)(rng, blok)
    _balon_blogu(doc.blocks.new("AKS_BALON"))
    for ad in orta:
        blok = doc.blocks.new(ad)
        _icerik(rng, blok, 0.5)
        for _ in range(rng.randint(0, 2)):
            _referans(rng, blok, rng.choice(yaprak + ["AKS_BALON"]), 800.0)
        _icerik(rng, blok, 0.5)
    for ad in ust:
        blok = doc.blocks.new(ad)
        for _ in range(rng.randint(0, 2)):
            _referans(rng, blok, rng.choice(orta + yaprak), 800.0)
        _icerik(rng, blok, 0.5)
    zar = rng.random()
    if zar < 0.06:
        doc.blocks.get(rng.choice(orta)).add_blockref(rng.choice(ust), (10, 10), dxfattribs={"layer": "AKS"})
    elif zar < 0.10:
        ad = rng.choice(ust + orta + yaprak)
        doc.blocks.get(ad).add_blockref(ad, (700, 300), dxfattribs={"layer": "AKS"})
    elif zar < 0.13:
        doc.blocks.get(rng.choice(orta)).add_blockref("TANIMSIZ", (0, 0), dxfattribs={"layer": "AKS"})
    if rng.random() < 0.5:
        _icerik(rng, msp)
    for _ in range(rng.randint(1, 6)):
        _referans(rng, msp, rng.choice(ust + ust + orta + yaprak + yaprak))
    for _ in range(rng.randint(0, 2)):
        _referans(rng, msp, "AKS_BALON", katmanlar=("AKS-SYMBOL", "AKS-SYMBOL", "AKS"))
    if rng.random() < 0.04:
        msp.add_blockref("TANIMSIZ", (0, 0), dxfattribs={"layer": "AKS"})
    return doc


EK_ADET, EK_TOHUM = 240, 86203
EGIK = ((0.0, 0.6, 0.8), (0.3, 0.1, 0.9), (0.0, 0.0, -1.0), (-0.48, 0.0, 0.8772684879784524))


def _ek_cizim(rng):
    """A drawing of ``_cizim`` with what ezdxf's array expansion and the walker's cell
    matrices must agree on: block base points off the origin, tilted extrusions and many
    more arrays (negative and zero spacings, one-cell counts) at every nesting level."""
    doc = _cizim(rng)
    for blok in doc.blocks:
        if blok.name.startswith("*"):
            continue
        if rng.random() < 0.45:
            blok.block.dxf.base_point = (rng.choice((0.0, 3.3, -250.0, 1e3 / 3)), rng.choice((0.0, -7.1, 400.0)), 0.0)
    yerler = [doc.modelspace()] + [b for b in doc.blocks if not b.name.startswith("*")]
    for yer in yerler:
        for ref in yer.query("INSERT"):
            zar = rng.random()
            if zar < 0.45:
                ref.dxf.column_count = rng.choice((1, 2, 2, 3))
                ref.dxf.row_count = rng.choice((1, 1, 2, 3))
                ref.dxf.column_spacing = rng.choice((0.0, 3000.0, -2500.5, 1e4 / 7))
                ref.dxf.row_spacing = rng.choice((0.0, 4000.0, -1e4 / 3))
            if rng.random() < 0.25:
                ref.dxf.extrusion = rng.choice(EGIK)
            if rng.random() < 0.15:
                ref.dxf.insert = (rng.choice((0.0, -0.0, 1e5 / 7)), rng.uniform(-3000, 3000), rng.choice((0.0, 0.0, 120.0)))
    return doc


def _duz(deger):
    if isinstance(deger, float):
        return (deger + 0.0).hex() if math.isfinite(deger) else repr(deger)
    if isinstance(deger, dict):
        return {str(k): _duz(v) for k, v in deger.items()}
    if isinstance(deger, (list, tuple)):
        return [_duz(v) for v in deger]
    if isinstance(deger, (set, frozenset)):
        return sorted((_duz(v) for v in deger), key=repr)
    if isinstance(deger, (str, int, bool, type(None))):
        return deger
    if hasattr(deger, "xyz"):
        return [_duz(float(v)) for v in deger.xyz]
    return type(deger).__name__


def _kayit(sonuc):
    if sonuc is None:
        return None
    kayit = {ad: _duz(getattr(sonuc, ad)) for ad in (
        "xs", "ys", "aciklik_x", "aciklik_y", "bos_kesisim", "dusey_aks_sayisi", "yatay_aks_sayisi", "kaynak",
        "kaynak_akslar", "kaynak_aks_adaylari", "tahmini_akslar", "kaynak_cizgi_nesne_sayisi")}
    kayit["bulgular"] = [[b.kod, b.siddet, _duz(b.konum), _duz(b.handle), _duz(b.detay)] for b in sonuc.bulgular]
    return kayit


def _okumalar(rng):
    """The three ways every drawing is read; the boxes are drawn before the drawing is read."""
    x0, y0 = rng.uniform(-6000, 0), rng.uniform(-6000, 0)
    bolge = (x0, y0, x0 + rng.uniform(3000, 9000), y0 + rng.uniform(3000, 9000))
    genis = (bolge[0] - 1500, bolge[1] - 1500, bolge[2] + 1500, bolge[3] + 1500)
    return ({}, {"bolge": bolge}, {"bolge": bolge, "baglamsal_bolge": genis, "baglamsal_katmanlar": ["KOLON"]})


class _SinirBellegi:
    """``ezdxf.bbox`` for the reader, with one answer per entity while ONE drawing is read
    three times. The reader asks for the extent of the same block reference in every read and
    under every placement; for a reference to a cyclic block each of those questions ends in a
    ``RecursionError`` after about 0.4 s, which was two thirds of this test's time. The drawing
    does not change between the reads, so the first answer (or failure) is the answer. The
    recorded digests were written WITHOUT this memo: equal digests show it changes nothing."""

    def __init__(self):
        self.kayit = {}

    def extents(self, nesneler, *, fast):
        (nesne,) = nesneler
        kayit = self.kayit.get(id(nesne))
        if kayit is None or kayit[0] is not nesne or kayit[1] != fast:
            try:
                kayit = (nesne, fast, ezdxf_bbox.extents(nesneler, fast=fast), None)
            except Exception as hata:  # noqa: BLE001 - the failure is the answer; raised again below
                kayit = (nesne, fast, None, hata)
            self.kayit[id(nesne)] = kayit
        if kayit[3] is not None:
            raise kayit[3]
        return kayit[2]


def _sonuc(doc, okumalar, bellek=False):
    kayitlar = []
    asil = aks.ezdxf_bbox
    if bellek:
        aks.ezdxf_bbox = _SinirBellegi()
    try:
        for ek in okumalar:
            try:
                kayitlar.append(_kayit(kaynak_akslari_oku(doc, doc.modelspace(), ["AKS"], Ayar.olustur("cm"), **ek)))
            except Exception as hata:  # noqa: BLE001 - a crash of the old reader is part of the record
                kayitlar.append({"hata": type(hata).__name__, "metin": str(hata)})
    finally:
        aks.ezdxf_bbox = asil
    return kayitlar


def _ozetler(tohum=TOHUM, adet=ADET, cizim=_cizim, bellek=False):
    rng = random.Random(tohum)
    ozetler = []
    sayac = {"aks": 0, "adli_aks": 0, "aday": 0, "bulgu": 0, "hata": 0, "bos": 0}
    for _ in range(adet // DILIM):
        h = hashlib.sha256()
        for _ in range(DILIM):
            doc = cizim(rng)
            kayitlar = _sonuc(doc, _okumalar(rng), bellek)
            for kayit in kayitlar:
                if kayit is None:
                    sayac["bos"] += 1
                elif "hata" in kayit:
                    sayac["hata"] += 1
                else:
                    sayac["aks"] += len(kayit["kaynak_akslar"])
                    sayac["adli_aks"] += sum(1 for a in kayit["kaynak_akslar"] if a.get("etiket") or a.get("ad"))
                    sayac["aday"] += len(kayit["kaynak_aks_adaylari"])
                    sayac["bulgu"] += len(kayit["bulgular"])
            h.update(json.dumps(kayitlar, sort_keys=True, ensure_ascii=True).encode())
        ozetler.append(h.hexdigest())
    return ozetler, sayac


ALTIN = [
    "cacb2e52823d05f23c474a5f1a90948b43d7e7ccc41f3f5cabfa661c627a8ea1",
    "81d41129ced6646f84b3066e8f094a154e2a2b61f76af4a11916b4c4e4919e2d",
    "b848f2cbedd1d292552f9bcc30c659179a192bef0521bdfbc068fc343dcad3c3",
    "c99a92f859d2a7dc45c448b8cfc4dcfed0f7982d9a5d731e62db117b91f63b94",
    "1b0fc725b6a3eb2370cf9d345993acad669c2eda9b93d3b5fb57883561665484",
    "0999bc3cd926ad38b3b4a5a40f69d80580374236399a20f56a97ca7e277d9021",
    "8205f888f545b5cd11b95a6f9f8ccc31440efc9b400533d7755162599b5448a8",
    "f85b8613756198e605f5d932f9ca7b75f2dc133feeb83040549545b1e737a341",
    "c202a59f58d8a4c3da115441162bdd26b4d83547145333e8837145b56409550a",
    "cc3fafda35d89f6ac3244ec38bb81ecadc41f65c43f029dccd1a89a09f44218f",
    "91c0c903d2cbaf41d403ebc140d6dcc94fbb7b7b97971f9476d0bb7da8bbd819",
    "bce4467eff4fba5514610dbe1f45070a73adddf9e3e67b3fd4dc81126c3993f6",
    "d2492678c55926855ecf71ee2fcb87fe8f419aee5f64a37808399625eed1bbd1",
    "0a148e049c06f34d0f9c243ba41bd12c0039caa8cf611622cce6d95eb8fdb558",
    "8ff178bd89a9753b73a62272ac44c6b3213dec3e4ce70bb1351045e335294592",
    "8d3d2376f84becaa25aa0cfc2670fe39d9d42281cf434ff7d5c5d6a2976e20c1",
    "2a47d6648a71e6aaa96ef03b0b0f5b040127637e51b0b2ffdcd35dc444910030",
    "3ccdb1123fbfebe6945a818cd21c470d0eb840dae78893a069e9217ce98fd783",  # re-recorded 2026-12-11 after merging kapanis/aks: text height now enters the block
    # content box (audit finding 7); drawing 342 holds a 1e-7 reference at (4e8, 3e8) to a SPLINE+TEXT block,
    # now refused like every other such reference (aday -2, bulgu -1)
    "f8e1caabae8addfe9e93d8e2d4c955a4dcf259541c499839d502c39e7648d394",
    "41b538d2cc1606577b35a033112e3dc673d4ee2c356abcc0426e90d260e3ee54",
    "be9986865ecdcfb15739dc5d5b88a21c164cfa832dfd3ed8a961e96348e28d09",
    "1842f005b3b6e16e8c2f20dd076f72d87a253d5c6c07d886dbd3ebc6db2930f2",
    "cd50c962904f01bee6f31cce49ee32946c3ede4617219aa1127e6555fb530094",
    "1e17d4b834a72a21acd4b5f796b6320c168dc68bf69cfb6dae3e9ab5276bf60f",
]
ALTIN_SAYAC = {'aks': 3860, 'adli_aks': 946, 'aday': 11778, 'bulgu': 13538, 'hata': 0, 'bos': 67}  # slice 17: see above


# Base points off the origin, tilted extrusions, arrays at every level: written by the
# reader of commit d57413d (arrays still expanded by ezdxf ``multi_insert``).
ALTIN_EK = [
    "3261f5701baf456e63b26983ac8984260e51639fb20b4104964992d83021c5b8",
    "bbb06c605b23cb139330b5314dfbd8732552ab5b7aad9277ee862bfce5b07981",
    "f3c3a77731bed6f7a50fd1485bf561beb227e3bf3a49530684c08d373e002aac",
    "efb6895083c3637ecfaaa44ac99547a0d8ef1804f48a61001c45bb4b1feb74d5",
    "f824b39553aa862ecd7ce1eeb594fcf5e03a488982a475e35f2c43c31125a481",
    "f07c77d9a0453156f50569d24ca51db18e9e0d72a01dc25fbb13dcd12338ffff",
    "45da59073ba905c9d69b9cfafd1d35d4521785564c0e2dc6d42b1e4f3198a755",
    "573b46813246b4decfb670bfeb7ccaa8c53bbe8af51a3f7438c6edebab62eca0",
    "75f1e4f83632e83f2099aeff33db96732299ea648fa4dd7dcb30f5b2b53d3196",
    "a099a050c801d16560f1073f7d9e65741426d6b5a0936c7961e2ea2c55edc19d",
    "9041f6ffcc756f13e6534f9cbc5837ecf31efe4754f1d757d815df39c23eb134",
    "11e54bd4d1b3f689451f8bca6e1ed6a3c1c7beaab1e6c8e2bfd8a7796fccfa64",
]
ALTIN_EK_SAYAC = {'aks': 2854, 'adli_aks': 386, 'aday': 10003, 'bulgu': 10589, 'hata': 0, 'bos': 42}


@yalniz_kayit_platformunda
def test_aks_okumasi_degismemis_okuyucunun_kaydi_ile_ayni():
    ozetler, sayac = _ozetler(bellek=True)
    assert sayac == ALTIN_SAYAC
    farkli = [i for i, (a, b) in enumerate(zip(ALTIN, ozetler)) if a != b]
    assert len(ozetler) == len(ALTIN) and not farkli, f"slices that differ from the record: {farkli}"


@yalniz_kayit_platformunda
def test_ek_cizimlerde_aks_okumasi_kayit_ile_ayni():
    """Non-zero block base points, tilted extrusions and arrays at every nesting level."""
    ozetler, sayac = _ozetler(EK_TOHUM, EK_ADET, _ek_cizim, bellek=True)
    assert sayac == ALTIN_EK_SAYAC
    farkli = [i for i, (a, b) in enumerate(zip(ALTIN_EK, ozetler)) if a != b]
    assert len(ozetler) == len(ALTIN_EK) and not farkli, f"slices that differ from the record: {farkli}"


class _GezginVekili:
    """Stands in for ``pafta.blok_gezgini`` inside the reader: counts the references read
    through the walker, or refuses every walk so that the reader's own expansion reads them."""

    def __init__(self, kapali=False):
        self.kapali, self.okunan = kapali, 0

    def __getattr__(self, ad):
        return getattr(bg, ad)

    def blok_yapraklari(self, *a, **k):
        if self.kapali:
            raise RuntimeError("walker switched off")
        return bg.blok_yapraklari(*a, **k)

    def hucre_matrisleri(self, ref, *a, **k):
        if ref.dxf.owner == ref.doc.modelspace().layout_key:
            self.okunan += 1
        return bg.hucre_matrisleri(ref, *a, **k)


def test_gezgin_yolu_ile_okuyucunun_kendi_acilimi_bit_bit_ayni(monkeypatch):
    """The same drawings with the walker path in use and switched off (platform independent)."""
    rng = random.Random(86202)
    acik, kapali = _GezginVekili(), _GezginVekili(kapali=True)
    for _ in range(80):
        doc = _cizim(rng)
        okumalar = _okumalar(rng)
        monkeypatch.setattr(aks, "_bg", acik)
        yeni = json.dumps(_sonuc(doc, okumalar), sort_keys=True)
        monkeypatch.setattr(aks, "_bg", kapali)
        assert yeni == json.dumps(_sonuc(doc, okumalar), sort_keys=True)
    assert acik.okunan > 250 and kapali.okunan == 0


def _tek_okuma(doc):
    return kaynak_akslari_oku(doc, doc.modelspace(), ["AKS"], Ayar.olustur("cm"))


def test_ic_ice_dizi_referansinda_zincir_yerlesim_ve_katman_devri(monkeypatch):
    """Three levels, an array at two of them, layer "0" inherited twice: identity as the reader always gave it."""
    vekil = _GezginVekili()
    monkeypatch.setattr(aks, "_bg", vekil)
    doc = ezdxf.new("R2010")
    cizgi = doc.blocks.new("C").add_line((0, 0), (0, 1000), dxfattribs={"layer": "0"})
    r3 = doc.blocks.new("B").add_blockref("C", (100, 0), dxfattribs={"layer": "0", "column_count": 2, "column_spacing": 300})
    r2 = doc.blocks.new("A").add_blockref("B", (0, 50), dxfattribs={"layer": "AKS", "xscale": -1})
    r1 = doc.modelspace().add_blockref("A", (1000, 2000), dxfattribs={
        "layer": "DIGER", "rotation": 90, "row_count": 2, "row_spacing": 5000})
    sonuc = _tek_okuma(doc)
    # mirrored (x -> -x), then rotated 90 degrees: block x becomes -y, so the lines are horizontal
    assert sorted((a["yon"], round(a["koordinat"], 6), a["yerlesim_kimligi"]) for a in sonuc.kaynak_akslar) == sorted(
        ("Y", y, f"{r1.dxf.handle}:{i}/{r2.dxf.handle}:0/{r3.dxf.handle}:{j}")
        for i, y0 in enumerate((2000.0, 2000.0)) for j, y in enumerate((y0 - 100.0, y0 - 400.0)))
    for a in sonuc.kaynak_akslar:
        assert a["katman"] == "AKS" and a["kaynak_handlelar"] == [cizgi.dxf.handle]
        assert a["insert_zinciri"] == [r1.dxf.handle, r2.dxf.handle, r3.dxf.handle]
    assert vekil.okunan == 1


def test_esit_olmayan_olcek_ve_gecersiz_ic_referans_gezgin_yolunda_ayni_sonuc(monkeypatch):
    """Unequal scale factors are read through the walker (its leaves are the definition
    entities, nothing is transformed). A nested reference the reader refuses is refused by the
    reader's own rule on the walker path too: same finding, nothing below it read."""
    vekil = _GezginVekili()
    monkeypatch.setattr(aks, "_bg", vekil)
    doc = ezdxf.new("R2010")
    doc.blocks.new("C").add_line((0, 0), (0, 1000), dxfattribs={"layer": "AKS"})
    ic = doc.blocks.new("A").add_blockref("C", (0, 0), dxfattribs={"layer": "AKS"})
    doc.blocks.get("A").add_line((500, 0), (500, 1000), dxfattribs={"layer": "AKS"})
    doc.modelspace().add_blockref("C", (0, 0), dxfattribs={"layer": "AKS", "xscale": 2, "yscale": 3})
    assert _tek_okuma(doc).dusey_aks_sayisi == 1 and vekil.okunan == 1
    ic.dxf.__dict__["xscale"] = 1e-20
    doc.modelspace().add_blockref("A", (3000, 0), dxfattribs={"layer": "AKS"})
    vekil.okunan = 0
    sonuc = _tek_okuma(doc)
    assert vekil.okunan == 2 and sonuc.dusey_aks_sayisi == 2
    assert [b.handle for b in sonuc.bulgular if b.kod == "AKS_NESTED_INSERT_OKUNAMADI"] == [ic.dxf.handle]
    monkeypatch.setattr(aks, "_bg", _GezginVekili(kapali=True))
    assert json.dumps(_kayit(sonuc), sort_keys=True) == json.dumps(_kayit(_tek_okuma(doc)), sort_keys=True)


def test_esit_olmayan_olcek_zincirinde_gezgin_yolu_ile_kendi_acilimi_ayni(monkeypatch):
    """Unequal factors at two levels over everything the walker would have to split or replace
    when it transforms (bulged outlines, also one without any piece, circles, arcs): the reader
    takes the definition entities, so both ways give the same record."""
    doc = ezdxf.new("R2010")
    ic = doc.blocks.new("IC")
    ic.add_line((0, 0), (0, 1000), dxfattribs={"layer": "AKS"})
    ic.add_line((0, 0), (800, 600), dxfattribs={"layer": "AKS"})
    ic.add_lwpolyline([(0, 0, 0, 0, 0.5), (300, 0), (300, 200)], dxfattribs={"layer": "AKS"})
    ic.add_lwpolyline([(50, 50, 0, 0, 1.0)], dxfattribs={"layer": "AKS"})
    ic.add_polyline2d([(0, 0, 0.5), (400, 0, 0.0)], format="xyb", dxfattribs={"layer": "AKS"})
    ic.add_arc((0, 0), 90, 10, 200, dxfattribs={"layer": "AKS"})
    ic.add_circle((0, -30), 30, dxfattribs={"layer": "AKS"})
    ic.add_text("A", dxfattribs={"layer": "AKS", "height": 20}).dxf.insert = (-7, -39)
    dis = doc.blocks.new("DIS")
    dis.add_line((0, 100), (2000, 100), dxfattribs={"layer": "0"})
    dis.add_blockref("IC", (300, 0), dxfattribs={"layer": "0", "xscale": 1.5, "yscale": 0.5, "rotation": 90,
                                                 "column_count": 2, "column_spacing": 700})
    doc.modelspace().add_blockref("DIS", (1000, 2000), dxfattribs={"layer": "AKS", "xscale": -2, "yscale": 3})
    acik, kapali = _GezginVekili(), _GezginVekili(kapali=True)
    monkeypatch.setattr(aks, "_bg", acik)
    yeni = _kayit(_tek_okuma(doc))
    monkeypatch.setattr(aks, "_bg", kapali)
    assert json.dumps(yeni, sort_keys=True) == json.dumps(_kayit(_tek_okuma(doc)), sort_keys=True)
    assert acik.okunan == 1 and kapali.okunan == 0
    kodlar = [b[0] for b in yeni["bulgular"]]
    assert kodlar.count("AKS_GEOMETRISI_TURU_DESTEKLENMIYOR") == 8      # 4 outlines and arcs in each of 2 cells
    assert len(yeni["kaynak_akslar"]) == 3      # the block's own line and the inner line in two cells


def test_kopya_nesnede_kopyanin_kendi_kimligi_ve_geometrisi_okunur(monkeypatch):
    """A block entity made by copying another one, then moved: the copy is read, not its source,
    through the walker as well (it hands over the entity of the definition)."""
    doc = ezdxf.new("R2010")
    asil = doc.blocks.new("KAYNAK").add_line((0, 0), (0, 1000), dxfattribs={"layer": "AKS"})
    kopya = asil.copy()
    doc.blocks.new("B").add_entity(kopya)
    kopya.dxf.start, kopya.dxf.end = (700, 0), (700, 1000)
    assert kopya.source_of_copy is asil
    doc.modelspace().add_blockref("B", (0, 0), dxfattribs={"layer": "AKS"})
    for vekil, okunan in ((_GezginVekili(), 1), (_GezginVekili(kapali=True), 0)):
        monkeypatch.setattr(aks, "_bg", vekil)
        sonuc = _tek_okuma(doc)
        assert [(a["koordinat"], a["kaynak_handlelar"]) for a in sonuc.kaynak_akslar] == [(700.0, [kopya.dxf.handle])]
        assert vekil.okunan == okunan


def test_kopya_referans_okuyucunun_kendi_aciliminda_kalir(monkeypatch):
    """A nested reference that is a copy naming its source: the walker identifies it by the
    source's handle, the reader by its own. It is read by the reader's own expansion."""
    vekil = _GezginVekili()
    monkeypatch.setattr(aks, "_bg", vekil)
    doc = ezdxf.new("R2010")
    cizgi = doc.blocks.new("C").add_line((0, 0), (0, 1000), dxfattribs={"layer": "AKS"})
    a = doc.blocks.new("A")
    asil = a.add_blockref("C", (0, 0), dxfattribs={"layer": "AKS"})
    kopya = asil.copy()
    a.add_entity(kopya)
    kopya.dxf.insert = (900, 0)
    assert kopya.source_of_copy is asil and kopya.dxf.handle != asil.dxf.handle
    ust = doc.modelspace().add_blockref("A", (0, 0), dxfattribs={"layer": "AKS"})
    sonuc = _tek_okuma(doc)
    assert sorted((x["koordinat"], x["insert_zinciri"], x["kaynak_handlelar"]) for x in sonuc.kaynak_akslar) == [
        (0.0, [ust.dxf.handle, asil.dxf.handle], [cizgi.dxf.handle]),
        (900.0, [ust.dxf.handle, kopya.dxf.handle], [cizgi.dxf.handle])]
    assert vekil.okunan == 0


def test_birikimli_matris_yalniz_yuvarlamada_ayrilir():
    """Why the reader keeps computing a point level by level (one reference matrix after the
    other, as it always did) instead of with the matrix the walker accumulates: both are the same
    transformation, but they round differently, and reports are compared byte by byte."""
    rng = random.Random(86204)
    doc = ezdxf.new("R2010")
    doc.blocks.new("C")
    ic = doc.blocks.new("B").add_blockref("C", (0, 0))
    orta = doc.blocks.new("A").add_blockref("B", (0, 0))
    ust = doc.modelspace().add_blockref("A", (0, 0))
    farkli = 0
    for _ in range(500):
        for ref in (ic, orta, ust):
            s = rng.choice((1.0, 0.5, 2.0, 10.0))
            ref.dxf.insert = (rng.uniform(-5000, 5000), rng.uniform(-5000, 5000))
            ref.dxf.rotation = rng.choice(ACILAR)
            ref.dxf.xscale, ref.dxf.yscale, ref.dxf.zscale = rng.choice((s, -s)), s * rng.choice((1.0, 1.0, 1.7)), s
        nokta = (rng.uniform(-2000, 2000), rng.uniform(-2000, 2000), 0.0)
        yaprak = next(o for o in bg.blok_yapraklari(ust, bg.Politika(kopyasiz=True)) if isinstance(o, bg.Yaprak)) \
            if len(doc.blocks.get("C")) else None
        birikimli = ic.matrix44() @ orta.matrix44() @ ust.matrix44()      # what the walker hands over as Yaprak.matris
        assert yaprak is None or tuple(yaprak.matris) == tuple(birikimli)
        a = aks._transform_stack_point(nokta, (ust.matrix44(), orta.matrix44(), ic.matrix44()))
        b = birikimli.transform(nokta)
        buyukluk = max(abs(v) for v in (*a.xyz, *b.xyz, 5000.0 * 10 * 10))
        assert max(abs(x - y) for x, y in zip(a.xyz, b.xyz)) <= 1e-12 * buyukluk
        farkli += a.xyz != b.xyz
    assert farkli > 50      # not bit-identical: enough to reorder equal axes and flip ties in a report


def _dongu_okumalari(monkeypatch, doc):
    """The same drawing through the walker and through the reader's own expansion: one record."""
    acik, kapali = _GezginVekili(), _GezginVekili(kapali=True)
    monkeypatch.setattr(aks, "_bg", acik)
    sonuc = _tek_okuma(doc)
    monkeypatch.setattr(aks, "_bg", kapali)
    assert json.dumps(_kayit(sonuc), sort_keys=True) == json.dumps(_kayit(_tek_okuma(doc)), sort_keys=True)
    assert kapali.okunan == 0
    return sonuc, acik.okunan


def test_kendini_iceren_blok_bir_kez_okunur(monkeypatch):
    """A block that contains a reference to itself is a cycle at the first re-entry. Reading it
    one level deeper counted every axis line of the block twice (once more, shifted by the
    inner reference): two axes where the drawing has one line."""
    doc = ezdxf.new("R2010")
    a = doc.blocks.new("A")
    cizgi = a.add_line((0, 0), (0, 1000), dxfattribs={"layer": "AKS"})
    ic = a.add_blockref("A", (700, 300), dxfattribs={"layer": "AKS"})
    ust = doc.modelspace().add_blockref("A", (0, 0), dxfattribs={"layer": "AKS"})
    sonuc, gezginden = _dongu_okumalari(monkeypatch, doc)
    assert [(x["yon"], x["koordinat"], x["kaynak_handlelar"], x["insert_zinciri"]) for x in sonuc.kaynak_akslar] == [
        ("D", 0.0, [cizgi.dxf.handle], [ust.dxf.handle])]
    assert sonuc.kaynak_cizgi_nesne_sayisi == 1
    dongu = [b for b in sonuc.bulgular if b.kod == "AKS_INSERT_DONGUSU"]
    assert [(b.handle, b.detay["insert_zinciri"], b.detay["blok"]) for b in dongu] == [
        (ic.dxf.handle, [ust.dxf.handle, ic.dxf.handle], "A")]
    assert gezginden == 1


def test_iki_bloklu_dongude_her_blok_bir_kez_okunur(monkeypatch):
    """A -> B -> A: the top-level block is not read a second time below "B"."""
    doc = ezdxf.new("R2010")
    a, b = doc.blocks.new("A"), doc.blocks.new("B")
    a_cizgi = a.add_line((0, 0), (0, 1000), dxfattribs={"layer": "AKS"})
    b_cizgi = b.add_line((0, 0), (2000, 0), dxfattribs={"layer": "AKS"})
    a_b = a.add_blockref("B", (100, 0), dxfattribs={"layer": "AKS"})
    b_a = b.add_blockref("A", (0, 50), dxfattribs={"layer": "AKS", "column_count": 2, "column_spacing": 400})
    ust = doc.modelspace().add_blockref("A", (0, 0), dxfattribs={"layer": "AKS", "row_count": 2, "row_spacing": 9000})
    sonuc, gezginden = _dongu_okumalari(monkeypatch, doc)
    assert sorted((x["yon"], x["koordinat"], x["kaynak_handlelar"], x["yerlesim_kimligi"]) for x in sonuc.kaynak_akslar) == [
        ("D", 0.0, [a_cizgi.dxf.handle], f"{ust.dxf.handle}:0"),
        ("D", 0.0, [a_cizgi.dxf.handle], f"{ust.dxf.handle}:1"),
        ("Y", 0.0, [b_cizgi.dxf.handle], f"{ust.dxf.handle}:0/{a_b.dxf.handle}:0"),
        ("Y", 9000.0, [b_cizgi.dxf.handle], f"{ust.dxf.handle}:1/{a_b.dxf.handle}:0")]
    assert sonuc.kaynak_cizgi_nesne_sayisi == 4      # two lines in each of the two cells, none twice
    dongu = [b for b in sonuc.bulgular if b.kod == "AKS_INSERT_DONGUSU"]
    assert [(b.handle, b.detay["insert_zinciri"]) for b in dongu] == [
        (b_a.dxf.handle, [ust.dxf.handle, a_b.dxf.handle, b_a.dxf.handle])]
    assert gezginden == 1


def test_dongu_ust_duzeyin_altinda_baslarsa_okuma_degismez(monkeypatch):
    """The cycle lies below the top-level block (U -> A -> A): "A" is read once below "U", as before."""
    doc = ezdxf.new("R2010")
    a = doc.blocks.new("A")
    cizgi = a.add_line((0, 0), (0, 1000), dxfattribs={"layer": "AKS"})
    ic = a.add_blockref("A", (700, 300), dxfattribs={"layer": "AKS"})
    u_a = doc.blocks.new("U").add_blockref("A", (0, 0), dxfattribs={"layer": "AKS"})
    ust = doc.modelspace().add_blockref("U", (0, 0), dxfattribs={"layer": "AKS"})
    sonuc, gezginden = _dongu_okumalari(monkeypatch, doc)
    assert [(x["koordinat"], x["kaynak_handlelar"]) for x in sonuc.kaynak_akslar] == [(0.0, [cizgi.dxf.handle])]
    dongu = [b for b in sonuc.bulgular if b.kod == "AKS_INSERT_DONGUSU"]
    assert [(b.handle, b.detay["insert_zinciri"]) for b in dongu] == [
        (ic.dxf.handle, [ust.dxf.handle, u_a.dxf.handle, ic.dxf.handle])]
    assert gezginden == 1


def test_blok_nesnesinin_siniri_okuma_basina_bir_kez_hesaplanir(monkeypatch):
    """The extent of a block-definition entity (a nested reference tested against the region, a
    label measured for its bubble) is the same under every placement: asked once per read."""
    import collections

    doc = ezdxf.new("R2010")
    y = doc.blocks.new("Y")
    y.add_line((0, 0), (0, 2500), dxfattribs={"layer": "AKS"})
    y.add_circle((0, -30), 30, dxfattribs={"layer": "AKS"})
    etiket = y.add_text("A", dxfattribs={"layer": "AKS", "height": 25})
    etiket.dxf.insert = (-8, -40)
    ic = doc.blocks.new("U").add_blockref("Y", (300, 100), dxfattribs={"layer": "AKS"})
    ust = [doc.modelspace().add_blockref("U", (i * 5000.0, 0), dxfattribs={"layer": "AKS"}) for i in range(6)]
    sayac = collections.Counter()

    class Sayan:
        @staticmethod
        def extents(nesneler, *, fast):
            sayac[nesneler[0].dxf.handle] += 1
            return ezdxf_bbox.extents(nesneler, fast=fast)

    bolge = {"bolge": (-1000.0, -1000.0, 40000.0, 5000.0)}
    beklenen = json.dumps(_sonuc(doc, [bolge]), sort_keys=True)
    monkeypatch.setattr(aks, "ezdxf_bbox", Sayan)
    for vekil in (_GezginVekili(), _GezginVekili(kapali=True)):
        monkeypatch.setattr(aks, "_bg", vekil)
        sayac.clear()
        sonuc = kaynak_akslari_oku(doc, doc.modelspace(), ["AKS"], Ayar.olustur("cm"), **bolge)
        assert json.dumps([_kayit(sonuc)], sort_keys=True) == beklenen
        assert sayac == {ic.dxf.handle: 1, etiket.dxf.handle: 1, **{r.dxf.handle: 1 for r in ust}}


if __name__ == "__main__":
    import collections
    import pafta
    ozetler, sayac = _ozetler()
    print("#", pafta.__file__)
    print("ALTIN = [")
    for o in ozetler:
        print(f'    "{o}",')
    print("]")
    print("ALTIN_SAYAC =", sayac)
    ozetler, sayac = _ozetler(EK_TOHUM, EK_ADET, _ek_cizim)
    print("ALTIN_EK = [")
    for o in ozetler:
        print(f'    "{o}",')
    print("]")
    print("ALTIN_EK_SAYAC =", sayac)
    # what the record covers (not part of the test)
    rng = random.Random(TOHUM)
    kodlar, alanlar = collections.Counter(), collections.Counter()
    ek_rng = random.Random(EK_TOHUM)
    for sira in range(ADET + EK_ADET):
        doc = _cizim(rng) if sira < ADET else _ek_cizim(ek_rng)
        if sira >= ADET:
            rng = ek_rng
        for kayit in _sonuc(doc, _okumalar(rng)):
            if kayit and "hata" not in kayit:
                kodlar.update(b[0] for b in kayit["bulgular"])
                kodlar.update("ADAY:" + str(a.get("durum")) for a in kayit["kaynak_aks_adaylari"])
                for a in kayit["kaynak_akslar"]:
                    alanlar.update(k for k, v in a.items() if v not in (None, "", [], {}))
            elif kayit:
                kodlar["HATA:" + kayit["hata"]] += 1
    print("# KAPSAM", dict(kodlar))
    print("# ALANLAR", dict(alanlar))
