"""The wall engine reads block references through the shared walker (connected 2026-12-11).

Changing the walker must preserve wall results. The golden file next to this test holds one digest
of the FULL wall result (walls, axes, findings with codes, handles, details,
shared-layer candidates, all in report order, every float at full precision)
per seeded random drawing, recorded from the engine BEFORE the connection:

    SCA_AGAC=<checkout of the starting commit> python testler/test_perde_gezgin_baglantisi.py --yaz

(``SCA_AGAC`` is the tree whose ``pafta`` package is imported; the drawings
and the digest function always come from this file.) The test asserts that
the engine of this tree reproduces every digest.

An exception to "recorded before the connection": the 45 runs of the 15
drawings with a reference to an undefined block crashed then (TypeError). They
were re-recorded with the crash fix (``TANIMSIZ_TOHUMLAR`` below, and the test
that pins what their new result is).

Astra S2: 326 more runs (163 drawings, the two runs selecting PERDE)
were checked against their source edges, transformed block vertices, sizes,
axes and classes and re-recorded for closed LINE loops and 2D POLYLINE.
The shared-only runs are unchanged. Counters reflect both corrections.

Synthetic drawings only. Agreement here is not real-sheet accuracy.
"""
from testler.altin_platformu import yalniz_kayit_platformunda
import dataclasses
import hashlib
import json
import math
import os
import random
import sys
from collections import Counter
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, os.environ.get("SCA_AGAC") or str(Path(__file__).resolve().parent.parent))

import ezdxf
import pytest
from ezdxf.xclip import XClip

ALTIN = Path(__file__).with_name("perde_gezgin_altin.json")
TOHUM_BASI, CIZIM_SAYISI = 880000, 720
PERDE, ORTAK, DIGER = "PERDE", "DUSEY", "DIGER"
ACILAR = (0, 0, 0, 17, 30, 90, 137.5, 180, 270)


def _dikdortgen(rng, uzun=None):
    """A long thin rectangle (or a stubby one), rotated inside the block now and then."""
    kalinlik = rng.choice((20, 25, 30, 40))
    boy = uzun or kalinlik * rng.choice((1.0, 3.0, 5.9, 5.9985, 6.0, 6.5, 8.0, 12.0))
    x, y = rng.choice((0.0, 0.0, rng.uniform(-400, 400))), rng.choice((0.0, rng.uniform(-400, 400)))
    aci = math.radians(rng.choice((0, 0, 0, 90, 17)))
    c, s = math.cos(aci), math.sin(aci)
    noktalar = [(x + px * c - py * s, y + px * s + py * c)
                for px, py in ((0, 0), (boy, 0), (boy, kalinlik), (0, kalinlik))]
    bas = rng.randrange(4)
    noktalar = noktalar[bas:] + noktalar[:bas]
    return noktalar[::-1] if rng.getrandbits(1) else noktalar


def _l_sekli(rng):
    t = rng.choice((25, 30))
    a, b = t * rng.choice((4, 6, 8)), t * rng.choice((3, 5, 7))
    x, y = rng.uniform(-300, 300), rng.uniform(-300, 300)
    return [(x, y), (x + a, y), (x + a, y + t), (x + t, y + t), (x + t, y + b), (x, y + b)]


def _blok_doldur(doc, blok, rng, ic_bloklar, katmanlar):
    """Wall outlines and everything else a real block holds beside them."""
    son_noktalar = None
    for _ in range(rng.randint(1, 4)):
        katman = rng.choice(katmanlar)
        secim = rng.random()
        noktalar = _l_sekli(rng) if secim < 0.2 else _dikdortgen(rng)
        son_noktalar = noktalar
        tur = rng.random()
        if tur < 0.45:
            poly = blok.add_lwpolyline(noktalar, close=rng.random() < 0.93, dxfattribs={"layer": katman})
            if rng.random() < 0.06:
                poly.dxf.elevation = rng.choice((0.0, 5.0))
        elif tur < 0.85:
            hatch = blok.add_hatch(dxfattribs={"layer": katman})
            hatch.paths.add_polyline_path(noktalar, is_closed=True)
            if rng.random() < 0.08:   # a second path: not one closed boundary
                hatch.paths.add_polyline_path([(p[0] + 1000, p[1]) for p in noktalar], is_closed=True)
        else:   # the same boundary twice in one block: outline and fill
            blok.add_lwpolyline(noktalar, close=True, dxfattribs={"layer": katman})
            hatch = blok.add_hatch(dxfattribs={"layer": rng.choice(katmanlar)})
            hatch.paths.add_polyline_path(noktalar, is_closed=True)
    ek = rng.random
    if ek() < 0.35:
        blok.add_line((rng.uniform(-200, 200), 0), (rng.uniform(-200, 200), rng.uniform(100, 600)),
                      dxfattribs={"layer": rng.choice(katmanlar)})
    if ek() < 0.2:   # four LINEs closing a loop
        kose = _dikdortgen(rng)
        katman = rng.choice(katmanlar)
        for a, b in zip(kose, kose[1:] + kose[:1]):
            blok.add_line(a, b, dxfattribs={"layer": katman})
    if ek() < 0.2:
        blok.add_circle((rng.uniform(-100, 100), rng.uniform(-100, 100)), rng.choice((15, 40)),
                        dxfattribs={"layer": rng.choice(katmanlar)})
    if ek() < 0.12:
        blok.add_arc((0, 0), 50, 10, 200, dxfattribs={"layer": rng.choice(katmanlar)})
    if ek() < 0.15:   # an outline with an arc segment
        blok.add_lwpolyline([(0, 0, 0.0), (300, 0, 0.5), (300, 30, 0.0), (0, 30, 0.0)], format="xyb", close=True,
                            dxfattribs={"layer": rng.choice(katmanlar)})
    if ek() < 0.1:
        blok.add_polyline2d([(0, 0), (240, 0), (240, 30), (0, 30)], close=True,
                            dxfattribs={"layer": rng.choice(katmanlar)})
    if ek() < 0.15:
        blok.add_text("P1 (30/240)", dxfattribs={"layer": rng.choice(katmanlar), "height": 10,
                                                 "insert": (rng.uniform(0, 50), rng.uniform(0, 50))})
    if ek() < 0.08:
        blok.add_mtext("PERDE", dxfattribs={"layer": rng.choice(katmanlar)})
    if ek() < 0.1:
        blok.add_ellipse((0, 0), (60, 0), 0.5, dxfattribs={"layer": rng.choice(katmanlar)})
    if ek() < 0.08:
        blok.add_point((1, 2), dxfattribs={"layer": rng.choice(katmanlar)})
    if ek() < 0.08:
        blok.add_solid([(0, 0), (30, 0), (0, 200), (30, 200)], dxfattribs={"layer": rng.choice(katmanlar)})
    if ek() < 0.06:
        blok.add_spline([(0, 0), (50, 30), (100, 0), (150, 30)], dxfattribs={"layer": rng.choice(katmanlar)})
    if ek() < 0.12:
        attdef = blok.add_attdef("AD", (5, 5), dxfattribs={"layer": rng.choice(katmanlar), "height": 8})
        if rng.random() < 0.5:
            attdef.is_const = True
            attdef.dxf.text = "P2 (25/300)"
    if ek() < 0.06 and son_noktalar is not None:
        gizli = blok.add_lwpolyline(son_noktalar, close=True, dxfattribs={"layer": rng.choice(katmanlar)})
        gizli.dxf.invisible = 1
    if ic_bloklar and ek() < 0.45:
        for _ in range(rng.randint(1, 2)):
            s = rng.choice((1.0, 1.0, 2.0, -1.0))
            blok.add_blockref(rng.choice(ic_bloklar), (rng.uniform(-200, 200), rng.uniform(-200, 200)), dxfattribs={
                "layer": rng.choice(katmanlar), "rotation": rng.choice(ACILAR),
                "xscale": s, "yscale": abs(s) * rng.choice((1.0, 1.0, 1.5)),
            })


def cizim(tohum):
    """One seeded drawing; the seed's class guarantees every theme is present."""
    rng = random.Random(tohum)
    tema = tohum % 12
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    for ad in (PERDE, ORTAK, DIGER):
        doc.layers.add(ad)
    katmanlar = ("0", "0", PERDE, PERDE, ORTAK, DIGER)
    yaprak_adlari = []
    for i in range(rng.randint(1, 3)):
        blok = doc.blocks.new(f"Y{i}")
        if rng.random() < 0.2 or tema == 9:
            blok.block.dxf.base_point = (rng.choice((0.0, 12.5, -33.3)), rng.choice((7.1, 0.0)), 0.0)
        _blok_doldur(doc, blok, rng, [], katmanlar)
        yaprak_adlari.append(blok.name)
    adlar = list(yaprak_adlari)
    if tema in (6, 7) or rng.random() < 0.25:   # nested blocks, two levels now and then
        for i in range(rng.randint(1, 2)):
            blok = doc.blocks.new(f"D{i}")
            _blok_doldur(doc, blok, rng, list(adlar), katmanlar)
            adlar.append(blok.name)
    if rng.random() < 0.05:
        doc.blocks.new("BOS")
        adlar.append("BOS")

    for _ in range(rng.randint(2, 7)):
        s = rng.choice((1.0, 1.0, 0.5, 2.0, 100.0, 0.01))
        esit_degil = tema in (1, 7, 10) or rng.random() < 0.15
        ayna = tema == 2 or rng.random() < 0.2
        ek = {
            "layer": rng.choice((PERDE, PERDE, ORTAK, DIGER, "0")),
            "rotation": rng.choice(ACILAR if tema != 3 else (17, 30, 137.5)),
            "xscale": -s if ayna else s,
            "yscale": s * rng.choice((1.7, 0.4, 3.0)) if esit_degil else s,
            "zscale": s,
        }
        if rng.random() < 0.1:
            ek["yscale"] = -ek["yscale"]
        if rng.random() < 0.08:
            ek["extrusion"] = rng.choice(((0, 0, -1), (0, 0, -1), (0.3, 0.1, 0.9)))
        if tema in (4, 9) or rng.random() < 0.12:
            ek.update(row_count=rng.choice((1, 2, 3)), column_count=rng.choice((1, 2, 4)),
                      row_spacing=rng.choice((0.0, 350.0, 500.0, -410.5)),
                      column_spacing=rng.choice((0.0, 300.0, 777.7)))
            if rng.random() < 0.06:
                ek["row_count"] = rng.choice((0, -2))
        konum = (rng.uniform(-5e3, 5e3), rng.uniform(-5e3, 5e3))
        if rng.random() < 0.08:
            konum = rng.choice(((0.0, 0.0), (-0.0, -0.0), (-0.0, 250.0)))
        ref = msp.add_blockref(rng.choice(adlar), konum, dxfattribs=ek)
        if rng.random() < 0.08:
            ref.add_attrib("AD", "P9 (30/400)", konum, dxfattribs={"layer": rng.choice(katmanlar)})
        if rng.random() < 0.04:
            ref.dxf.invisible = 1
        if tema == 5 or rng.random() < 0.06:
            if rng.random() < 0.7:
                clip = XClip(ref)
                clip.set_block_clipping_path([(rng.uniform(-80, 0), rng.uniform(-80, 0)),
                                              (rng.uniform(10, 400), rng.uniform(10, 400))])
                if rng.random() < 0.2:
                    clip.discard_clipping_path()   # extension dictionary stays, the clip is gone
        if tema == 8 or rng.random() < 0.04:
            if rng.random() < 0.6:
                ref.dxf.__dict__[rng.choice(("xscale", "yscale"))] = rng.choice((1e-20, 0.0, 1e-300, math.inf, math.nan))
            elif rng.random() < 0.5:
                ref.dxf.__dict__["zscale"] = rng.choice((0.0, math.nan, math.inf, -1.0))
        if rng.random() < 0.004:
            ref.dxf.name = "YOK"   # no such block definition

    # Model-space twins: the same boundary as a block already drew (cross
    # representation), free rectangles, loose lines.
    if tema == 11 or rng.random() < 0.3:
        for _ in range(rng.randint(1, 3)):
            noktalar = _dikdortgen(rng, uzun=rng.choice((240, 300)))
            katman = rng.choice((PERDE, ORTAK, DIGER, "0"))
            if rng.getrandbits(1):
                msp.add_lwpolyline(noktalar, close=True, dxfattribs={"layer": katman})
            else:
                msp.add_hatch(dxfattribs={"layer": katman}).paths.add_polyline_path(noktalar, is_closed=True)
            if rng.random() < 0.5:   # and the same boundary once more inside a block at the identity
                blok = doc.blocks.new(f"E{len(doc.blocks)}")
                blok.add_hatch(dxfattribs={"layer": rng.choice(katmanlar)}).paths.add_polyline_path(noktalar, is_closed=True)
                blok.add_lwpolyline(noktalar, close=True, dxfattribs={"layer": rng.choice(katmanlar)})
                for _ in range(rng.randint(1, 2)):
                    msp.add_blockref(blok.name, (0, 0), dxfattribs={"layer": rng.choice((PERDE, ORTAK))})
    return doc


def _sayi(v):
    return v.hex() if isinstance(v, float) else repr(v)


# ``PerdeBilgi.analiz_handle`` (2026-12-16) names the wall's entity in the analysed
# document. These runs analyse the source drawing itself, where it equals ``handle``
# (``test_kaynak_cizimde_analiz_handle_handle_ile_ayni``); it is left out of the digest
# so the digests recorded before the field existed stay valid.
_OZET_DISI_ALANLAR = frozenset({"analiz_handle"})


def _duz(deger):
    """Canonical nested structure: floats bit-exact (hex), -0.0 kept apart from 0.0."""
    if isinstance(deger, float):
        return deger.hex()
    if dataclasses.is_dataclass(deger) and not isinstance(deger, type):
        return {ad.name: _duz(getattr(deger, ad.name)) for ad in dataclasses.fields(deger)
                if ad.name not in _OZET_DISI_ALANLAR}
    if isinstance(deger, dict):
        return {str(k): _duz(v) for k, v in deger.items()}
    if isinstance(deger, (list, tuple)):
        return [_duz(v) for v in deger]
    if deger is None or isinstance(deger, (str, int, bool)):
        return deger
    return repr(deger)


def sonuc_metni(doc, kosu):
    from pafta.birim import Ayar
    from pafta.perde import perdeleri_isle

    perde_katmanlari, ortak_katmanlar = kosu
    try:
        sonuc = perdeleri_isle(doc, doc.modelspace(), list(perde_katmanlari), Ayar.olustur("cm"), duzelt=False,
                               ortak_katmanlar=list(ortak_katmanlar) if ortak_katmanlar else None)
    except Exception as exc:  # noqa: BLE001 - a crash of the engine is part of today's behaviour too
        return json.dumps({"hata": type(exc).__name__, "metin": str(exc)}), None
    return json.dumps({
        "perdeler": _duz(sonuc.perdeler), "eksenler": _duz(sonuc.eksenler),
        "bulgular": _duz(sonuc.bulgular), "geometrik_adaylar": _duz(sonuc.geometrik_adaylar),
    }, sort_keys=True, ensure_ascii=False), sonuc


KOSULAR = (((PERDE,), ()), ((), (ORTAK,)), ((PERDE,), (ORTAK, PERDE)))


def ozetler(tohum, sayac=None):
    """Digest of each run of one drawing (a fresh drawing per run: nothing is shared)."""
    cikti = []
    for kosu in KOSULAR:
        metin, sonuc = sonuc_metni(cizim(tohum), kosu)
        cikti.append(hashlib.sha256(metin.encode("utf-8")).hexdigest()[:20])
        if sayac is not None:
            if sonuc is None:
                sayac["motor_hatasi"] += 1
                continue
            sayac["perde"] += len(sonuc.perdeler)
            sayac["blok_perdesi"] += sum(1 for p in sonuc.perdeler if p.insert_zinciri)
            sayac["dogrulanmis_blok_perdesi"] += sum(1 for p in sonuc.perdeler if p.insert_zinciri and p.geometri_dogrulandi)
            sayac["hucreli"] += sum(1 for p in sonuc.perdeler if p.yerlesim_kimligi)
            sayac["ortak_aday"] += len(sonuc.geometrik_adaylar)
            sayac["blok_ortak_aday"] += sum(1 for a in sonuc.geometrik_adaylar
                                            if any(r.get("kaynak_insert_handle") for r in a["kaynak_iliskileri"]))
            for bulgu in sonuc.bulgular:
                sayac[bulgu.kod] += 1
    return cikti


@yalniz_kayit_platformunda
def test_motor_dogrulanmis_altin_kaydi_aynen_verir():
    altin = json.loads(ALTIN.read_text(encoding="utf-8"))
    assert altin["cizim_sayisi"] == CIZIM_SAYISI >= 600 and altin["tohum_basi"] == TOHUM_BASI
    sayac = Counter()
    farkli = []
    for sira in range(CIZIM_SAYISI):
        tohum = TOHUM_BASI + sira
        if ozetler(tohum, sayac) != altin["ozetler"][str(tohum)]:
            farkli.append(tohum)
    assert not farkli, f"{len(farkli)} drawings differ from the recorded result, first seeds: {farkli[:10]}"
    # The corpus really exercises the block paths (counts of the recorded engine).
    assert dict(sayac) == altin["sayac"]
    assert sayac["motor_hatasi"] == 0
    for anahtar in ("dogrulanmis_blok_perdesi", "hucreli", "blok_ortak_aday", "PERDE_INSERT_GECERSIZ",
                    "PERDE_INSERT_XCLIP_DESTEKLENMIYOR", "PERDE_IC_ICE_INSERT_DESTEKLENMIYOR",
                    "PERDE_INSERT_COCUGU_DESTEKLENMIYOR", "PERDE_HATCH_GECERSIZ"):
        assert sayac[anahtar] > 20, anahtar


def test_kaynak_cizimde_analiz_handle_handle_ile_ayni():
    """On the source drawing the analysed entity is the source entity: ``analiz_handle``,
    left out of the digests above, equals ``handle`` and names an entity of the drawing
    (both are empty for a piece of a block that carries no source)."""
    dolu = 0
    for tohum in range(TOHUM_BASI, TOHUM_BASI + 120):
        for kosu in KOSULAR:
            doc = cizim(tohum)
            _metin, sonuc = sonuc_metni(doc, kosu)
            for perde in (sonuc.perdeler if sonuc is not None else ()):
                assert perde.analiz_handle == perde.handle, (tohum, kosu, perde.tur, perde.handle)
                if perde.analiz_handle:
                    assert doc.entitydb.get(perde.analiz_handle) is not None, (tohum, kosu, perde.analiz_handle)
                    dolu += 1
    assert dolu > 1000


def _sayarak(monkeypatch):
    """Count the placements read and those still read by ezdxf's own expansion."""
    from pafta import perde

    sayac = Counter()
    eski_okuma, uretec = perde._ezdxf_cocuklari, perde._yerlesim_cocuklari

    def sayan_eski(ref):
        sayac["ezdxf"] += 1
        return eski_okuma(ref)

    def sayan_uretec(insert, *secim):
        for kayit in uretec(insert, *secim):
            sayac["yerlesim"] += 1
            yield kayit

    monkeypatch.setattr(perde, "_ezdxf_cocuklari", sayan_eski)
    monkeypatch.setattr(perde, "_yerlesim_cocuklari", sayan_uretec)
    return sayac


def test_yerlesimlerin_cogu_gezginden_okunur(monkeypatch):
    """The connection is real: nearly every placement of the corpus comes from the
    walker (under 1 %: nested references ezdxf explodes, and the error text of
    references to an undefined block)."""
    sayac = _sayarak(monkeypatch)
    for tohum in range(TOHUM_BASI, TOHUM_BASI + 240):
        ozetler(tohum)
    assert sayac["yerlesim"] > 2000
    assert 0 < sayac["ezdxf"] < 0.01 * sayac["yerlesim"]


def test_tekduze_yalin_cizimde_her_yerlesim_gezginden(monkeypatch):
    """Plain case (uniform scale, oblique rotation, mirror, array, base point at
    the origin, nothing unsupported in the block): nothing is left to ezdxf."""
    sayac = _sayarak(monkeypatch)
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    doc.layers.add(PERDE)
    blok = doc.blocks.new("P")
    blok.add_lwpolyline([(0, 0), (300, 0), (300, 30), (0, 30)], close=True, dxfattribs={"layer": "0"})
    blok.add_hatch(dxfattribs={"layer": PERDE}).paths.add_polyline_path([(0, 100), (240, 100), (240, 125), (0, 125)], is_closed=True)
    blok.add_line((0, 0), (0, 500), dxfattribs={"layer": PERDE})
    for i, aci in enumerate((0, 17, 30, 137.5)):
        msp.add_blockref("P", (i * 2000.0, 55.5), dxfattribs={"layer": PERDE, "rotation": aci, "xscale": -2.0 if i % 2 else 2.0,
                                                              "yscale": 2.0, "zscale": 2.0})
    msp.add_blockref("P", (0, 9000), dxfattribs={"layer": PERDE, "rotation": 30, "row_count": 2, "column_count": 3,
                                                 "row_spacing": 700, "column_spacing": 900})
    metin, sonuc = sonuc_metni(doc, ((PERDE,), (PERDE,)))
    assert sonuc is not None and len(sonuc.perdeler) == 10 * 3
    assert sum(1 for p in sonuc.perdeler if p.yerlesim_kimligi) == 6 * 3
    assert sayac["yerlesim"] == 2 * 10 and sayac["ezdxf"] == 0


def _yalniz_ezdxf_ile(monkeypatch, kur, kosu):
    """Result text of ``kur()`` with every placement read by ezdxf's own expansion."""
    from pafta import perde

    def yalniz_ezdxf(insert, *_secim):
        for ref, satir, sutun in perde._insert_placements(insert):
            yield (satir, sutun, *perde._ezdxf_cocuklari(ref))

    with monkeypatch.context() as yama:
        yama.setattr(perde, "_yerlesim_cocuklari", yalniz_ezdxf)
        return sonuc_metni(kur(), kosu)[0]


def test_dizi_hucreleri_taban_noktasi_egik_eksen_ve_bozuk_sayilarla_gezginden(monkeypatch):
    """Arrays the walker now reads exactly as ezdxf does: block base point off
    the origin, tilted and flipped extrusion, counts with zero spacing, counts
    below one, negative-zero insertion point, negative Z scale. No placement is
    left to ezdxf and the result is bit for bit that of ezdxf's expansion."""
    def kur():
        doc = ezdxf.new("R2010")
        msp = doc.modelspace()
        doc.layers.add(PERDE)
        blok = doc.blocks.new("P")
        blok.block.dxf.base_point = (12.5, 7.1, 0.0)
        blok.add_lwpolyline([(0, 0), (300, 0), (300, 30), (0, 30)], close=True, dxfattribs={"layer": "0"})
        blok.add_hatch(dxfattribs={"layer": PERDE}).paths.add_polyline_path(
            [(0, 100), (240, 100), (240, 125), (0, 125)], is_closed=True)
        dizi = dict(row_count=2, column_count=3, row_spacing=-410.5, column_spacing=777.7)
        for i, ek in enumerate((
                dict(dizi, rotation=17),
                dict(dizi, rotation=137.5, extrusion=(0.3, 0.1, 0.9)),
                dict(dizi, extrusion=(0, 0, -1), xscale=-2.0, yscale=2.0, zscale=2.0),
                dict(dizi, row_spacing=0.0),                 # three cells, not six
                dict(dizi, row_count=3, column_spacing=0.0, column_count=4),
                dict(dizi, BOZUK=0),                         # a stored count of zero: no array at all
                dict(dizi, BOZUK=-2, rotation=30),
                dict(dizi, zscale=-1.0),
                dict(rotation=90, zscale=-1.0))):
            bozuk = ek.pop("BOZUK", None)
            ref = msp.add_blockref("P", (i * 4000.0 + 0.1, 333.3), dxfattribs={"layer": PERDE, **ek})
            if bozuk is not None:
                ref.dxf.__dict__["row_count"] = bozuk    # past ezdxf's own correction of the attribute
                assert ref.dxf.row_count == bozuk
        msp.add_blockref("P", (-0.0, -0.0), dxfattribs={"layer": PERDE, **dizi})
        msp.add_blockref("P", (-0.0, 25000.0), dxfattribs={"layer": PERDE, "rotation": 180})
        return doc

    for kosu in (KOSULAR[0], ((PERDE,), (PERDE,))):
        sayac = _sayarak(monkeypatch)
        metin, sonuc = sonuc_metni(kur(), kosu)
        assert sonuc is not None, metin
        assert sayac["ezdxf"] == 0 and sayac["yerlesim"] >= 39
        # two boundaries per cell; the tilted reference gives one per cell (from either reader)
        assert sum(1 for p in sonuc.perdeler if p.yerlesim_kimligi) == 2 * (6 + 6 + 3 + 3 + 6 + 6) + 6
        assert sum(1 for p in sonuc.perdeler if not p.yerlesim_kimligi) == 2 * 4
        assert metin == _yalniz_ezdxf_ile(monkeypatch, kur, kosu)


def test_esit_olmayan_olcekte_donusen_parcalar_gezginden_kaynaksiz_okunur(monkeypatch):
    """Under a non-uniform scale a circle becomes an ellipse and an outline with
    an arc becomes lines and an elliptic arc. Both readers build the same
    pieces; the reports name no source for them today (ezdxf's pieces have
    none), so the walker's piece is handed over without its source identity:
    same result, and the placement is not read a second time."""
    def kur():
        doc = ezdxf.new("R2010")
        doc.layers.add(PERDE)
        blok = doc.blocks.new("P")
        blok.add_lwpolyline([(0, 0), (300, 0), (300, 30), (0, 30)], close=True, dxfattribs={"layer": PERDE})
        blok.add_lwpolyline([(0, 200, 0.0), (300, 200, 0.5), (300, 230, 0.0), (0, 230, 0.0)], format="xyb", close=True,
                            dxfattribs={"layer": PERDE})
        blok.add_circle((50, 400), 40, dxfattribs={"layer": PERDE})
        blok.add_arc((0, 600), 50, 10, 200, dxfattribs={"layer": "0"})
        msp = doc.modelspace()
        msp.add_blockref("P", (1000, 2000), dxfattribs={"layer": PERDE, "xscale": 1.0, "yscale": 1.7, "rotation": 17})
        msp.add_blockref("P", (9000, 2000), dxfattribs={"layer": PERDE, "xscale": -2.0, "yscale": 0.8, "row_count": 2,
                                                        "column_count": 2, "row_spacing": 900, "column_spacing": 900})
        return doc

    for kosu in (KOSULAR[0], ((PERDE,), (PERDE,))):
        sayac = _sayarak(monkeypatch)
        metin, sonuc = sonuc_metni(kur(), kosu)
        assert sayac["ezdxf"] == 0 and sayac["yerlesim"] >= 5
        # the pieces did reach the engine: unsupported ELLIPSEs on the wall layer, reported with the reference's handle
        elipsler = [b for b in sonuc.bulgular if b.kod == "PERDE_INSERT_COCUGU_DESTEKLENMIYOR" and "ELLIPSE" in b.mesaj]
        assert len(elipsler) == 5 * 3 and all(b.handle == b.detay["insert_handle"] for b in elipsler)
        assert metin == _yalniz_ezdxf_ile(monkeypatch, kur, kosu)


def test_gezginin_atladigi_nesnede_yerlesim_ezdxf_ile_okunur(monkeypatch):
    """What the walker reports as skipped (here: an outline of one bulged vertex
    under a non-uniform scale, which has no piece at all) does not say how
    ezdxf's expansion would have failed, and the engine's report depends on
    that. Such a placement is read by ezdxf's expansion, as before."""
    def kur():
        doc = ezdxf.new("R2010")
        doc.layers.add(PERDE)
        blok = doc.blocks.new("P")
        blok.add_lwpolyline([(0, 0), (300, 0), (300, 30), (0, 30)], close=True, dxfattribs={"layer": PERDE})
        blok.add_lwpolyline([(5, 5, 0.5)], format="xyb", dxfattribs={"layer": PERDE})
        doc.modelspace().add_blockref("P", (1000, 2000), dxfattribs={"layer": PERDE, "xscale": 1.0, "yscale": 1.7})
        doc.modelspace().add_blockref("P", (5000, 2000), dxfattribs={"layer": PERDE})
        return doc

    sayac = _sayarak(monkeypatch)
    metin, sonuc = sonuc_metni(kur(), KOSULAR[0])
    assert len(sonuc.perdeler) == 2
    assert sayac["yerlesim"] == 2 and sayac["ezdxf"] == 1
    assert metin == _yalniz_ezdxf_ile(monkeypatch, kur, KOSULAR[0])


def test_okunmayan_katmandaki_nesneler_kopyalanmaz_ve_donusturulmez(monkeypatch):
    """The engine asks the walker for the definition entities and transforms
    only those on the layers it reads: text, circles and outlines on other
    layers are never copied. Same result as ezdxf's expansion of everything."""
    from ezdxf.entities import Circle, LWPolyline, Text

    def kur():
        doc = ezdxf.new("R2010")
        for ad in (PERDE, DIGER):
            doc.layers.add(ad)
        blok = doc.blocks.new("P")
        blok.add_lwpolyline([(0, 0), (300, 0), (300, 30), (0, 30)], close=True, dxfattribs={"layer": "0"})
        blok.add_text("P1", dxfattribs={"layer": DIGER, "height": 10})
        blok.add_circle((0, 0), 5, dxfattribs={"layer": DIGER})
        blok.add_lwpolyline([(0, 0, 0.0), (300, 0, 0.5), (300, 30, 0.0)], format="xyb", dxfattribs={"layer": DIGER})
        msp = doc.modelspace()
        msp.add_blockref("P", (1000, 2000), dxfattribs={"layer": PERDE, "rotation": 17})
        msp.add_blockref("P", (5000, 2000), dxfattribs={"layer": PERDE, "xscale": 1.0, "yscale": 1.5})
        msp.add_blockref("P", (9000, 2000), dxfattribs={"layer": PERDE, "row_count": 2, "column_count": 2,
                                                        "row_spacing": 900, "column_spacing": 900})
        return doc

    beklenen = _yalniz_ezdxf_ile(monkeypatch, kur, KOSULAR[0])
    donusen = Counter()
    for sinif in (Text, Circle, LWPolyline):
        asil = sinif.transform

        def sayan(self, m, _asil=asil, _ad=sinif.__name__):
            donusen[_ad] += 1
            return _asil(self, m)

        monkeypatch.setattr(sinif, "transform", sayan)
    sayac = _sayarak(monkeypatch)
    metin, sonuc = sonuc_metni(kur(), KOSULAR[0])
    assert metin == beklenen and len(sonuc.perdeler) == 6
    assert sayac["ezdxf"] == 0 and sayac["yerlesim"] == 6
    assert dict(donusen) == {"LWPolyline": 6}      # the wall outline of each placement, nothing else


def test_kopyalanamayan_nesnenin_parcalari_baska_katmanda_olsa_da_okunur(monkeypatch):
    """ezdxf hands over an entity it cannot copy (a proxy entity) as its
    pieces, and a piece may lie on another layer than the entity. Such an
    entity is therefore never passed over because of its own layer: the
    placement is read by ezdxf's expansion, as before."""
    from ezdxf.entities import LWPolyline, factory
    from ezdxf.entities.acad_proxy_entity import ACADProxyEntity

    def parcalar(self):
        parca = LWPolyline.new(dxfattribs={"layer": PERDE})
        parca.set_points([(0, 500), (240, 500), (240, 525), (0, 525)])
        parca.close(True)
        yield parca

    monkeypatch.setattr(ACADProxyEntity, "__virtual_entities__", parcalar)

    def kur():
        doc = ezdxf.new("R2010")
        for ad in (PERDE, DIGER):
            doc.layers.add(ad)
        blok = doc.blocks.new("P")
        blok.add_lwpolyline([(0, 0), (300, 0), (300, 30), (0, 30)], close=True, dxfattribs={"layer": PERDE})
        blok.add_entity(factory.create_db_entry("ACAD_PROXY_ENTITY", {"layer": DIGER}, doc))
        doc.modelspace().add_blockref("P", (1000, 2000), dxfattribs={"layer": PERDE, "rotation": 30})
        return doc

    sayac = _sayarak(monkeypatch)
    metin, sonuc = sonuc_metni(kur(), KOSULAR[0])
    assert len(sonuc.perdeler) == 2                 # the block's outline and the proxy's piece
    assert sayac["yerlesim"] == 1 and sayac["ezdxf"] == 1
    assert metin == _yalniz_ezdxf_ile(monkeypatch, kur, KOSULAR[0])


@yalniz_kayit_platformunda
def test_gezgin_yuruyusu_yarida_kesilirse_kalan_yerlesimler_eski_okumayla_tamamlanir(monkeypatch):
    """A walk cut short by the walker's leaf budget loses nothing: same result as recorded."""
    from pafta import perde

    altin = json.loads(ALTIN.read_text(encoding="utf-8"))
    monkeypatch.setattr(perde, "_BLOK_OKUMA", dataclasses.replace(perde._BLOK_OKUMA, azami_yaprak=3))
    sayac = _sayarak(monkeypatch)
    for tohum in range(TOHUM_BASI, TOHUM_BASI + 120):
        assert ozetler(tohum) == altin["ozetler"][str(tohum)], tohum
    assert sayac["ezdxf"] > 0.3 * sayac["yerlesim"]


def test_ezdxf_in_parcaladigi_ic_ice_referans_bugunku_gibi_okunur(monkeypatch):
    """A nested reference with a tilted extrusion under a non-uniform scale cannot
    be transformed as an INSERT: ezdxf hands over the nested block's pieces and
    the engine reads them today. That placement stays on ezdxf's expansion."""
    from ezdxf.entities import Insert
    from ezdxf.math.transformtools import InsertTransformationError
    from pafta import perde

    def kur():
        doc = ezdxf.new("R2010")
        doc.layers.add(PERDE)
        doc.blocks.new("IC").add_lwpolyline([(0, 0), (300, 0), (300, 30), (0, 30)], close=True, dxfattribs={"layer": PERDE})
        dis = doc.blocks.new("DIS")
        dis.add_blockref("IC", (100, 50), dxfattribs={"layer": PERDE, "extrusion": (0.3, 0.1, 0.9)})
        dis.add_lwpolyline([(0, 0), (240, 0), (240, 25), (0, 25)], close=True, dxfattribs={"layer": PERDE})
        doc.modelspace().add_blockref("DIS", (1000, 2000), dxfattribs={"layer": PERDE, "xscale": 1, "yscale": 2})
        return doc

    hatalar = []
    asil = Insert.transform

    def izleyen(self, m):
        try:
            return asil(self, m)
        except InsertTransformationError:
            hatalar.append(self.dxf.name)
            raise

    monkeypatch.setattr(Insert, "transform", izleyen)
    yeni = sonuc_metni(kur(), KOSULAR[2])[0]
    assert "IC" in hatalar

    def yalniz_ezdxf(insert, *_secim):
        for ref, satir, sutun in perde._insert_placements(insert):
            yield (satir, sutun, *perde._ezdxf_cocuklari(ref))

    monkeypatch.setattr(perde, "_yerlesim_cocuklari", yalniz_ezdxf)
    assert sonuc_metni(kur(), KOSULAR[2])[0] == yeni


def test_bulgu_parcalanan_ic_ice_referansin_parcalari_ust_referansin_katmanini_alir():
    """The layer-0 outline belongs to IC's explicit DIGER layer even if exploded."""
    def perde_sayisi(egik):
        doc = ezdxf.new("R2010")
        for ad in (PERDE, DIGER):
            doc.layers.add(ad)
        doc.blocks.new("IC").add_lwpolyline([(0, 0), (300, 0), (300, 30), (0, 30)], close=True, dxfattribs={"layer": "0"})
        dis = doc.blocks.new("DIS")
        dis.add_blockref("IC", (100, 50), dxfattribs={"layer": DIGER, **({"extrusion": (0.3, 0.1, 0.9)} if egik else {})})
        dis.add_lwpolyline([(0, 1000), (240, 1000), (240, 1025), (0, 1025)], close=True, dxfattribs={"layer": PERDE})
        doc.modelspace().add_blockref("DIS", (1000, 2000), dxfattribs={"layer": PERDE, "xscale": 1, "yscale": 2})
        _, sonuc = sonuc_metni(doc, KOSULAR[0])
        return len(sonuc.perdeler)

    assert perde_sayisi(egik=False) == 1      # only DIS's own outline
    assert perde_sayisi(egik=True) == 1


def _tanimsiz_referansli_cizim(ic_ice=False):
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    for ad in (PERDE, ORTAK, DIGER):
        doc.layers.add(ad)
    doc.blocks.new("P").add_lwpolyline([(0, 0), (300, 0), (300, 30), (0, 30)], close=True, dxfattribs={"layer": PERDE})
    saglam = msp.add_blockref("P", (1000, 0), dxfattribs={"layer": PERDE})
    if ic_ice:
        dis = doc.blocks.new("DIS")
        dis.add_blockref("YOK", (0, 0), dxfattribs={"layer": DIGER})   # before anything that makes the block relevant
        dis.add_lwpolyline([(0, 0), (240, 0), (240, 25), (0, 25)], close=True, dxfattribs={"layer": ORTAK})
        bozuk = msp.add_blockref("DIS", (5000, 0), dxfattribs={"layer": DIGER})
    else:
        bozuk = msp.add_blockref("YOK", (0, 0), dxfattribs={"layer": PERDE})
    return doc, saglam, bozuk


def test_tanimi_olmayan_blok_referansi_motoru_dusurmez_ve_bildirilir():
    """An INSERT naming a block that has no definition (``msp.add_blockref("YOK", ...)``)
    holds no geometry. It used to raise TypeError out of the engine; now it is
    reported once, with its own handle, as an unreadable reference, and the
    rest of the drawing is read as if it were not there."""
    for kosu in KOSULAR:
        doc, saglam, bozuk = _tanimsiz_referansli_cizim()
        metin, sonuc = sonuc_metni(doc, kosu)
        assert sonuc is not None, metin
        bildirim = [b for b in sonuc.bulgular if b.handle == bozuk.dxf.handle]
        assert [b.kod for b in bildirim] == ["PERDE_INSERT_DONUSUMU_BASARISIZ"]
        assert bildirim[0].siddet == "UYARI" and "YOK" in bildirim[0].mesaj
        # Same result as the drawing without the dangling reference, plus that one finding.
        temiz, _, fazla = _tanimsiz_referansli_cizim()
        temiz.modelspace().delete_entity(fazla)
        _, beklenen = sonuc_metni(temiz, kosu)
        assert _duz(sonuc.perdeler) == _duz(beklenen.perdeler)
        assert _duz(sonuc.geometrik_adaylar) == _duz(beklenen.geometrik_adaylar)
        assert _duz([b for b in sonuc.bulgular if b.handle != bozuk.dxf.handle]) == _duz(beklenen.bulgular)
        if PERDE in kosu[0]:
            assert [p.kaynak_insert_handle for p in sonuc.perdeler] == [saglam.dxf.handle]


def test_ic_ice_tanimsiz_referans_motoru_dusurmez():
    """The same dangling reference one level down, met while the engine asks
    whether a block holds wall geometry: it holds none, and the search goes on
    to the block's other children. (Nested references are not read; a nested
    dangling reference off the selected layers is not reported.)"""
    for kosu in KOSULAR:
        doc, saglam, dis = _tanimsiz_referansli_cizim(ic_ice=True)
        metin, sonuc = sonuc_metni(doc, kosu)
        assert sonuc is not None, metin
        assert not [b for b in sonuc.bulgular if b.kod == "PERDE_INSERT_DONUSUMU_BASARISIZ"]
        if kosu[1]:   # the outline next to the dangling reference is still found
            assert any(r.get("kaynak_insert_handle") == dis.dxf.handle
                       for a in sonuc.geometrik_adaylar for r in a["kaynak_iliskileri"])



# The 15 drawings of the corpus that hold a reference to the undefined block
# "YOK". Until the dangling-reference fix all three runs of each raised
# TypeError and the golden file recorded that crash (45 runs); ONLY these 45
# digests were re-recorded with that fix. See the module docstring for S2.
TANIMSIZ_TOHUMLAR = (880020, 880025, 880152, 880194, 880226, 880282, 880288, 880312, 880502, 880566, 880586,
                     880594, 880651, 880660, 880699)


def test_tanimsiz_blok_cizimleri_yalniz_ek_bulgu_verir():
    """Which drawings hold the dangling reference follows from the drawings, and
    their re-recorded result is exactly: the same drawing without the dangling
    references, plus one finding per dangling reference."""
    bulunan = []
    for sira in range(CIZIM_SAYISI):
        tohum = TOHUM_BASI + sira
        doc = cizim(tohum)
        if any(ref.dxf.name == "YOK" for ref in doc.modelspace().query("INSERT")):
            bulunan.append(tohum)
    assert tuple(bulunan) == TANIMSIZ_TOHUMLAR
    for tohum in TANIMSIZ_TOHUMLAR:
        for kosu in KOSULAR:
            _, sonuc = sonuc_metni(cizim(tohum), kosu)
            temiz = cizim(tohum)
            bozuklar = [ref for ref in temiz.modelspace().query("INSERT") if ref.dxf.name == "YOK"]
            kimlikler = [ref.dxf.handle for ref in bozuklar]
            for ref in bozuklar:
                temiz.modelspace().delete_entity(ref)
            _, beklenen = sonuc_metni(temiz, kosu)
            assert sonuc is not None and beklenen is not None
            bildirim = [b for b in sonuc.bulgular if b.kod == "PERDE_INSERT_DONUSUMU_BASARISIZ" and b.handle in kimlikler]
            assert sorted(b.handle for b in bildirim) == sorted(kimlikler)
            kalan = [b for b in sonuc.bulgular if not any(b is x for x in bildirim)]
            assert json.dumps([_duz(sonuc.perdeler), _duz(sonuc.eksenler), _duz(kalan), _duz(sonuc.geometrik_adaylar)]) == \
                json.dumps([_duz(beklenen.perdeler), _duz(beklenen.eksenler), _duz(beklenen.bulgular),
                            _duz(beklenen.geometrik_adaylar)]), (tohum, kosu)


if __name__ == "__main__":
    if "--yaz" in sys.argv:
        import pafta
        sayac = Counter()
        kayit = {"agac": "starting commit (see docstring)", "tohum_basi": TOHUM_BASI, "cizim_sayisi": CIZIM_SAYISI,
                 "ozetler": {str(TOHUM_BASI + i): ozetler(TOHUM_BASI + i, sayac) for i in range(CIZIM_SAYISI)}}
        kayit["sayac"] = dict(sayac)
        ALTIN.write_text(json.dumps(kayit, indent=0, sort_keys=True) + "\n", encoding="utf-8")
        print("engine:", pafta.__file__)
        print(json.dumps(dict(sorted(sayac.items())), indent=1))
    else:
        altin = json.loads(ALTIN.read_text(encoding="utf-8"))
        farkli = [t for t in range(TOHUM_BASI, TOHUM_BASI + CIZIM_SAYISI) if ozetler(t) != altin["ozetler"][str(t)]]
        print("different:", len(farkli), farkli[:40])


@pytest.mark.parametrize("seviye", [2, 3])
def test_parcalanan_blokta_katman_tam_yoldan_gelir(seviye):
    from pafta import perde

    doc = ezdxf.new()
    inner = doc.blocks.new("IC")
    inherited = inner.add_line((0, 0), (10, 0))
    explicit = inner.add_line((0, 3), (10, 3), dxfattribs={"layer": "ACIK"})
    outer = doc.blocks.new("DIS")
    tilt = {"extrusion": (0.3, 0.1, 0.9)}
    if seviye == 2:
        refs = [outer.add_blockref("IC", (0, 0), dxfattribs={**tilt, "layer": "ALT"}),
                outer.add_blockref("IC", (40, 0), dxfattribs=tilt)]
        layers = ["ALT", "ACIK", "UST", "ACIK"]
    else:
        middle = doc.blocks.new("ARA")
        refs = [outer.add_blockref("ARA", (0, 0), dxfattribs={**tilt, "layer": "ORTA"}),
                middle.add_blockref("IC", (0, 0)),
                middle.add_blockref("IC", (40, 0), dxfattribs={"layer": "ALT"})]
        layers = ["ORTA", "ACIK", "ALT", "ACIK"]
    top = doc.modelspace().add_blockref("DIS", (0, 0), dxfattribs={"layer": "UST", "yscale": 2})
    originals = [e.dxf.layer for e in (*refs, inherited, explicit)]
    children, skipped, error = perde._ezdxf_cocuklari(top)
    assert error is None and skipped == []
    assert [e.dxftype() for e in children] == ["LINE"] * 4
    assert [e.dxf.layer for e in children] == layers
    assert [e.source_of_copy.dxf.handle for e in children] == [inherited.dxf.handle, explicit.dxf.handle] * 2
    assert [e.dxf.layer for e in (*refs, inherited, explicit)] == originals
