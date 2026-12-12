"""The block walker core against an independent oracle and against the existing expansion.

The oracle below does not use ezdxf matrices: it applies, reference by
reference from the innermost outwards, the DXF definition of a block reference
(subtract base point, scale, rotate about Z, add the MINSERT cell offset and
the insertion point in OCS, then OCS -> WCS for extrusion +Z or -Z).
Synthetic only; the walker is not connected to the engines.
"""
import math
import random

import ezdxf
import pytest
from ezdxf.xclip import XClip

from pafta import bolge
from pafta.blok_gezgini import (Atlanan, Politika, Yaprak, blok_yapraklari, hucre_matrisleri,
                                matris_ozeti, modelspace_yapraklari)


def _uygula(p, r):
    """One reference applied to a point of its block (pure Python)."""
    x, y = (p[0] - r["taban"][0]) * r["sx"], (p[1] - r["taban"][1]) * r["sy"]
    a = math.radians(r["donme"])
    c, s = math.cos(a), math.sin(a)
    x, y = x * c - y * s, x * s + y * c
    ox, oy = r["hucre"]                       # cell offset: rotated, not scaled
    x, y = x + ox * c - oy * s + r["yer"][0], y + ox * s + oy * c + r["yer"][1]
    return (-x, y) if r["ayna_ocs"] else (x, y)


def _rastgele_zincir(rng, derinlik, tekduze, minsert=True, ocs=True):
    """A chain of nested blocks with one LINE at the bottom; returns (doc, line points, references)."""
    doc = ezdxf.new()
    p, q = (rng.uniform(-50, 50), rng.uniform(-50, 50)), (rng.uniform(-50, 50), rng.uniform(-50, 50))
    refs = []
    for i in range(derinlik):
        s = rng.choice([0.01, 0.5, 1.0, 2.0, 100.0])
        sx = s * rng.choice([1, -1])
        sy = (s if tekduze else s * rng.choice([0.25, 3.0])) * rng.choice([1, -1])
        ust = minsert and rng.random() < 0.4
        refs.append({"taban": (rng.uniform(-20, 20), rng.uniform(-20, 20)), "sx": sx, "sy": sy,
                     "donme": rng.choice([0.0, 90.0, 180.0, rng.uniform(0, 360)]),
                     "yer": (rng.uniform(-500, 500), rng.uniform(-500, 500)),
                     "ayna_ocs": ocs and rng.random() < 0.25,
                     "satir": rng.randint(1, 2) if ust else 1, "sutun": rng.randint(2, 3) if ust else 1,
                     "rs": rng.uniform(50, 200), "cs": rng.uniform(50, 200),
                     "katman": rng.choice(["0", "0", f"K{i}"])})
    cizgi_katmani = rng.choice(["0", "CIZGI"])
    for i, r in enumerate(refs):               # refs[0] is the innermost reference
        blok = doc.blocks.new(f"B{i}", base_point=(*r["taban"], 0))
        if i == 0:
            blok.add_line(p, q, dxfattribs={"layer": cizgi_katmani})
        else:
            _ekle(blok, f"B{i - 1}", refs[i - 1])
    _ekle(doc.modelspace(), f"B{derinlik - 1}", refs[-1])
    return doc, (p, q), refs, cizgi_katmani


def _ekle(layout, ad, r):
    ozellik = {"xscale": r["sx"], "yscale": r["sy"], "zscale": abs(r["sx"]), "rotation": r["donme"], "layer": r["katman"]}
    if r["ayna_ocs"]:
        ozellik["extrusion"] = (0, 0, -1)
    if r["satir"] * r["sutun"] > 1:
        ozellik.update(row_count=r["satir"], column_count=r["sutun"], row_spacing=r["rs"], column_spacing=r["cs"])
    return layout.add_blockref(ad, r["yer"], dxfattribs=ozellik)


def _beklenen(noktalar, refs):
    """All expected WCS images of the line: every combination of MINSERT cells."""
    sonuc = [(noktalar, ())]
    for r in refs:                              # innermost first
        yeni = []
        for satir in range(r["satir"]):
            for sutun in range(r["sutun"]):
                hucre = dict(r, hucre=(sutun * r["cs"], satir * r["rs"]))
                yerlesim = (satir + 1, sutun + 1) if r["satir"] * r["sutun"] > 1 else None
                for pts, yol in sonuc:
                    yeni.append((tuple(_uygula(pt, hucre) for pt in pts), (yerlesim, *yol)))
        sonuc = yeni
    return sonuc


def _yakin(a, b):
    return all(abs(u - v) <= 1e-9 * max(1.0, abs(u), abs(v)) for u, v in zip(a, b))


def _cizgi(y):
    return (y.nesne.dxf.start.x, y.nesne.dxf.start.y, y.nesne.dxf.end.x, y.nesne.dxf.end.y)


@pytest.mark.parametrize("tekduze", [True, False])
def test_birikmis_matris_bagimsiz_hesapla_ayni_noktayi_verir(tekduze):
    rng = random.Random(20261211 + tekduze)
    for _ in range(300):
        derinlik = rng.randint(1, 4)
        doc, noktalar, refs, cizgi_katmani = _rastgele_zincir(rng, derinlik, tekduze)
        bulunan = [y for y in modelspace_yapraklari(doc)]
        assert all(isinstance(y, Yaprak) for y in bulunan)
        beklenen = _beklenen(noktalar, refs)
        assert len(bulunan) == len(beklenen)
        kalan = list(beklenen)
        for y in bulunan:
            es = [b for b in kalan if b[1] == y.yerlesim]
            assert len(es) == 1, (y.yerlesim, [b[1] for b in kalan])
            (bp, bq), _ = es[0]
            assert _yakin(_cizgi(y), (*bp, *bq)), (refs, _cizgi(y), bp, bq)
            kalan.remove(es[0])
        # layer "0" inherits the nearest enclosing reference layer that is not "0"
        katman = cizgi_katmani
        for r in refs:
            if katman != "0":
                break
            katman = r["katman"]
        assert {y.katman for y in bulunan} == {katman}
        # identity: the definition line, and one reference handle per level, top first
        cizgi_handle = next(iter(doc.blocks.get("B0"))).dxf.handle
        ust = next(iter(doc.modelspace())).dxf.handle
        assert all(y.kaynak_handle == cizgi_handle and len(y.zincir) == derinlik and y.zincir[0] == ust for y in bulunan)
        # flags follow from the scales alone: mirrored = odd number of orientation flips
        cevrim = sum((r["sx"] * r["sy"] < 0) for r in refs) % 2 == 1
        assert all(y.aynali == cevrim for y in bulunan)
        if tekduze:
            assert all(y.tekduze for y in bulunan)


def test_matris_ozeti_benzerlik_ve_ayna():
    from ezdxf.math import Matrix44
    assert matris_ozeti(Matrix44.scale(3, 3, 3) @ Matrix44.z_rotate(1.1) @ Matrix44.translate(5, 6, 0)) == (True, False, True)
    assert matris_ozeti(Matrix44.scale(-3, 3, 3) @ Matrix44.z_rotate(0.3)) == (True, True, True)
    assert matris_ozeti(Matrix44.scale(2, 1, 1)) == (False, False, True)
    # rotation followed by a non-uniform scale shears: equal axis lengths are not enough
    kayik = Matrix44.z_rotate(math.radians(45)) @ Matrix44.scale(2, 1, 1)
    assert matris_ozeti(kayik)[0] is False
    assert matris_ozeti(Matrix44.scale(0, 1, 1)) == (False, False, False)


def test_minsert_hucreleri_dondurulur_ama_olceklenmez():
    doc = ezdxf.new()
    doc.blocks.new("B").add_line((0, 0), (1, 0))
    ref = doc.modelspace().add_blockref("B", (10, 20), dxfattribs={
        "xscale": 5, "yscale": 5, "rotation": 90, "row_count": 2, "column_count": 2, "row_spacing": 7, "column_spacing": 3})
    hucreler = dict(hucre_matrisleri(ref))
    konum = {k: tuple(round(v, 9) for v in m.transform((0, 0, 0)).xyz[:2]) for k, m in hucreler.items()}
    assert konum == {(1, 1): (10.0, 20.0), (1, 2): (10.0, 23.0), (2, 1): (3.0, 20.0), (2, 2): (3.0, 23.0)}
    ref.dxf.column_spacing = 0                       # coinciding cells are given once
    assert [k for k, _ in hucre_matrisleri(ref)] == [(1, 1), (2, 1)]
    ref.dxf.row_count, ref.dxf.column_count = 2000, 2000
    assert hucre_matrisleri(ref, Politika(azami_hucre=1000)) is None


def test_hicbir_sey_sessiz_dusmez():
    doc = ezdxf.new()
    msp = doc.modelspace()
    b = doc.blocks.new("B")
    b.add_line((0, 0), (1, 0), dxfattribs={"invisible": 1})
    daire = b.add_circle((0, 0), 5)
    sabit = b.add_attdef("SABIT", (0, 0), "S1", dxfattribs={"flags": 2})
    b.add_attdef("SABLON", (0, 0), "x")
    dongu = doc.blocks.new("D")
    dongu.add_blockref("D", (0, 0))
    msp.add_blockref("B", (0, 0), dxfattribs={"xscale": 2, "yscale": 1})
    kirpik = msp.add_blockref("B", (0, 0))
    XClip(kirpik).set_block_clipping_path([(0, 0), (1, 1)])
    kucuk = msp.add_blockref("B", (0, 0))
    kucuk.dxf.__dict__["xscale"] = 0.0       # singular (ezdxf replaces such a value on creation; a file can hold it)
    msp.add_blockref("D", (0, 0))
    msp.add_blockref("B", (0, 0), dxfattribs={"invisible": 1})
    msp.add_line((0, 0), (1, 1), dxfattribs={"invisible": 1})
    blok_once = [e.dxf.handle for e in b]
    olaylar = list(modelspace_yapraklari(doc))
    yapraklar = [o for o in olaylar if isinstance(o, Yaprak)]
    assert [e.dxf.handle for e in b] == blok_once            # the source block is not touched
    # read once per usable reference (here: the non-uniform one): the constant label, and the
    # circle as the ellipse it becomes under a non-uniform scale (exact; it keeps the circle's identity)
    assert sorted((o.tur, o.kaynak_handle) for o in yapraklar) == sorted([("ATTDEF", sabit.dxf.handle), ("ELLIPSE", daire.dxf.handle)])
    elips = next(o.nesne for o in yapraklar if o.tur == "ELLIPSE")
    assert (round(elips.dxf.major_axis.magnitude, 9), round(elips.dxf.ratio, 9)) == (10.0, 0.5)
    nedenler = sorted((o.tur, o.neden) for o in olaylar if not isinstance(o, Yaprak))
    assert nedenler == sorted([
        ("LINE", "gorunmez"),
        ("INSERT", "xclip_desteklenmiyor"), ("INSERT", "olcek_gecersiz"), ("INSERT", "dongu_veya_derinlik"),
        ("INSERT", "gorunmez"), ("LINE", "gorunmez")])
    assert all(o.kaynak_handle for o in olaylar)
    # with the flags off the same entities are handed over
    serbest = Politika(gorunmezleri_atla=False, kirpilmisi_atla=False)
    assert sum(isinstance(o, Yaprak) for o in modelspace_yapraklari(doc, serbest)) >= 5


def test_derinlik_siniri_bildirilir():
    doc = ezdxf.new()
    doc.blocks.new("B0").add_line((0, 0), (7, 0))
    for i in range(1, 20):
        doc.blocks.new(f"B{i}").add_blockref(f"B{i - 1}", (0, 0))
    doc.modelspace().add_blockref("B16", (0, 0))       # 17 references: 16 below the top one
    assert [o.tur for o in modelspace_yapraklari(doc)] == ["LINE"]
    doc.modelspace().add_blockref("B17", (0, 0))
    son = list(modelspace_yapraklari(doc))[-1]
    assert isinstance(son, Atlanan) and son.neden == "dongu_veya_derinlik" and len(son.zincir) == 17


def test_hizali_attrib_her_hucrede_kaydirilir():
    doc = ezdxf.new()
    doc.blocks.new("B").add_line((0, 0), (1, 0))
    ref = doc.modelspace().add_blockref("B", (0, 0), dxfattribs={"column_count": 2, "column_spacing": 1000, "row_count": 1})
    a = ref.add_attrib("AD", "S101", (0, 40), dxfattribs={"height": 5})
    a.dxf.halign = 1
    a.dxf.align_point = (15, 40)
    etiketler = [o for o in blok_yapraklari(ref) if o.tur == "ATTRIB"]
    assert [(round(o.nesne.dxf.insert.x), round(o.nesne.dxf.align_point.x), o.yerlesim) for o in etiketler] == [
        (0, 15, ((1, 1),)), (1000, 1015, ((1, 2),))]
    assert a.dxf.align_point.x == 15                    # the source attribute is untouched


def _eski_cizgiler(doc):
    """LINE leaves of the existing expansion (pafta.bolge._yapraklari_ac), with what it discarded."""
    cizgiler, atilan = [], []
    for ref in doc.modelspace().query("INSERT"):
        yapraklar = []
        bolge._yapraklari_ac(ref, str(ref.dxf.layer), (), False, (str(ref.dxf.name),), yapraklar,
                             lambda e, n: atilan.append(n), lambda e, n, z=None: atilan.append(n))
        for yaprak, katman, _zincir, _nu in yapraklar:
            if yaprak.dxftype() == "LINE":
                cizgiler.append((yaprak.dxf.start.x, yaprak.dxf.start.y, yaprak.dxf.end.x, yaprak.dxf.end.y, katman))
    return cizgiler, atilan


def _esit_kumeler(a, b):
    kalan = list(b)                     # greedy matching: sorting nearly equal floats is not stable
    for x in a:
        es = next((y for y in kalan if x[4] == y[4] and _yakin(x[:4], y[:4])), None)
        if es is None:
            return False
        kalan.remove(es)
    return not kalan


def test_yan_yana_desteklenen_girdide_eski_altyapiyla_ayni():
    """Uniform scales and top-level MINSERTs: both expansions give the same lines and layers."""
    rng = random.Random(8261211)
    for _ in range(300):
        derinlik = rng.randint(1, 4)
        doc, _n, refs, _k = _rastgele_zincir(rng, derinlik, tekduze=True, minsert=False)
        ust = next(iter(doc.modelspace()))
        if rng.random() < 0.5:                      # MINSERT only at the top level, where the old code is right
            ust.dxf.row_count, ust.dxf.column_count = 2, 3
            ust.dxf.row_spacing, ust.dxf.column_spacing = 120.0, 75.0
        eski, atilan = _eski_cizgiler(doc)
        yeni = [(*_cizgi(y), y.katman) for y in modelspace_yapraklari(doc) if isinstance(y, Yaprak)]
        # the old entry point is called per MINSERT cell by its caller; do the same here
        if ust.mcount > 1:
            eski = []
            for hucre in ust.multi_insert():
                yapraklar = []
                bolge._yapraklari_ac(hucre, str(ust.dxf.layer), (), False, (str(ust.dxf.name),), yapraklar,
                                     lambda e, n: None, lambda e, n, z=None: None)
                eski += [(y.dxf.start.x, y.dxf.start.y, y.dxf.end.x, y.dxf.end.y, k) for y, k, _z, _u in yapraklar]
        assert not atilan
        assert _esit_kumeler(eski, yeni), (refs, eski, yeni)


def test_yan_yana_kanitli_iki_hatada_ikisi_de_dogru():
    """The region builder now hands these two subtrees to the walker (it was wrong before 2026-12-11)."""
    # a1: MINSERT inside a scaled block
    doc = ezdxf.new()
    doc.blocks.new("B").add_line((0, 0), (1, 0), dxfattribs={"layer": "KIRIS"})
    doc.blocks.new("A").add_blockref("B", (0, 0), dxfattribs={"column_count": 3, "column_spacing": 10, "row_count": 1})
    doc.modelspace().add_blockref("A", (0, 0), dxfattribs={"xscale": 2, "yscale": 2, "zscale": 2})
    dogru = [(0.0, 0.0, 2.0, 0.0, "KIRIS"), (20.0, 0.0, 22.0, 0.0, "KIRIS"), (40.0, 0.0, 42.0, 0.0, "KIRIS")]
    yeni = [(*_cizgi(y), y.katman) for y in modelspace_yapraklari(doc)]
    assert _esit_kumeler(yeni, dogru) and _esit_kumeler(_eski_cizgiler(doc)[0], dogru)
    # a2: rotated reference inside a non-uniformly scaled block
    doc = ezdxf.new()
    doc.blocks.new("B").add_line((0, 0), (1, 0), dxfattribs={"layer": "0"})
    doc.blocks.new("A").add_blockref("B", (0, 0), dxfattribs={"rotation": 30, "layer": "KIRIS"})
    doc.modelspace().add_blockref("A", (0, 0), dxfattribs={"xscale": 2, "yscale": 1, "layer": "DIS"})
    dogru = [(0.0, 0.0, 2 * math.cos(math.radians(30)), 0.5, "KIRIS")]
    yeni = [(*_cizgi(y), y.katman) for y in modelspace_yapraklari(doc)]
    assert _esit_kumeler(yeni, dogru) and _esit_kumeler(_eski_cizgiler(doc)[0], dogru)
    assert [y.tekduze for y in modelspace_yapraklari(doc)] == [False]


def test_dizi_hucre_matrisleri_ezdxf_ile_bit_bit_ayni():
    """Cells, their order and their floats are ezdxf's own (``multi_insert``), also for a block
    base point off the origin, tilted extrusions, zero spacings and negative zeros."""
    import random
    from pafta.blok_gezgini import hucre_matrisleri
    rng = random.Random(88001)
    for _ in range(400):
        doc = ezdxf.new()
        doc.blocks.new("B", base_point=(rng.choice((0, 3.3, -7.1)), rng.choice((0, 1e3 / 3)), 0)).add_line((0, 0), (1, 0))
        ref = doc.modelspace().add_blockref("B", (rng.choice((0.0, -0.0, 1e5 / 7, -123.456)), rng.uniform(-1e4, 1e4)), dxfattribs={
            "rotation": rng.choice((0, 17, 30, 90, 137.5, 270)), "xscale": rng.choice((1, -1, 0.3, 100)),
            "yscale": rng.choice((1, 0.3, 2.5)), "zscale": rng.choice((1, -1)),
            "extrusion": rng.choice(((0, 0, 1), (0, 0, -1), (0.3, 0.1, 0.9))),
            "row_count": rng.choice((0, 1, 2, 3)), "column_count": rng.choice((1, 2, 4)),
            "row_spacing": rng.choice((0, 300, 1e3 / 7)), "column_spacing": rng.choice((0, 500, -250.5))})
        beklenen = [tuple(h.matrix44()) for h in ref.multi_insert()] if ref.mcount > 1 else [tuple(ref.matrix44())]
        bulunan = hucre_matrisleri(ref)
        assert [tuple(m) for _h, m in bulunan] == beklenen
        assert [math.copysign(1, v) for _h, m in bulunan for v in m] == [math.copysign(1, v) for m in beklenen for v in m]
        assert (bulunan[0][0] is None) == (ref.mcount <= 1) if bulunan else ref.mcount > 1


def test_esit_olmayan_olcekte_parcasi_olmayan_yayli_cizgi_bildirilir():
    doc = ezdxf.new()
    b = doc.blocks.new("B")
    tek = b.add_lwpolyline([(0, 0, 0, 0, 1.0)])
    doc.modelspace().add_blockref("B", (0, 0), dxfattribs={"xscale": 2, "yscale": 3})
    olaylar = list(modelspace_yapraklari(doc))
    assert [(type(o).__name__, o.tur, o.kaynak_handle) for o in olaylar] == [("Atlanan", "LWPOLYLINE", tek.dxf.handle)]
