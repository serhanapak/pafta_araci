"""Unit evidence reads block hatches through the shared walker (connected 2026-12-11).

The loop it replaced is kept here as the reference: both must give the same
evidence on oblique rotations, mirrors, non-uniform scales, arrays, layer
inheritance and clipped references.
"""
import math
import random

import ezdxf
from ezdxf.xclip import XClip

from pafta import birim, kirpma
from pafta.donusum import referans_gecerli
from pafta.kolon import _hatch_kolon_olculeri, _insert_etkin_katman


def _eski_blok_kanitlari(msp, kat):
    kanitlar = []
    for ins in msp.query("INSERT"):
        if not referans_gecerli(ins):
            continue
        block = msp.doc.blocks.get(ins.dxf.name)
        if block is None:
            continue
        durum, cokgen = kirpma.kirpma_siniri(ins)
        if durum == kirpma.COZULEMEDI:
            continue
        for yerlesim in ins.multi_insert() if ins.mcount > 1 else (ins,):
            matrix = yerlesim.matrix44()
            for hatch in block.query("HATCH"):
                if kat is not None and _insert_etkin_katman(hatch, ins).upper() not in kat:
                    continue
                olcu = _hatch_kolon_olculeri(hatch, matrix)
                if olcu is not None and math.isfinite(olcu[1][0]) and olcu[1][0] > 0:
                    if cokgen is not None:
                        xs, ys = [p[0] for p in olcu[0]], [p[1] for p in olcu[0]]
                        if kirpma.kutu_durumu((min(xs), min(ys), max(xs), max(ys)), cokgen) != kirpma.ICERIDE:
                            continue
                    kanitlar.append((olcu[1][0], tuple(olcu[0])))
    return kanitlar


def _yeni_blok_kanitlari(msp, kat):
    return [(k.olcu, k.geometri) for k in birim._birim_kanitlari(msp, kat) if k.kaynak == "insert"]


def _yakin(a, b):
    def duz(k):
        return sorted((round(o, 6), tuple(sorted((round(x, 5), round(y, 5)) for x, y in g))) for o, g in k)
    return duz(a) == duz(b)


def _cizim(rng, *, tekduze=True, kirp=False):
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    for b in range(3):
        blok = doc.blocks.new(f"B{b}")
        for _ in range(rng.randint(1, 3)):
            x, y, w, h = rng.uniform(-50, 50), rng.uniform(-50, 50), rng.choice((25, 30, 40, 60)), rng.choice((30, 50, 80))
            aci = math.radians(rng.choice((0, 0, 17, 45, 90)))
            kose = [(x + px * math.cos(aci) - py * math.sin(aci), y + px * math.sin(aci) + py * math.cos(aci))
                    for px, py in ((0, 0), (w, 0), (w, h), (0, h))]
            hatch = blok.add_hatch(dxfattribs={"layer": rng.choice(("0", "KOLON", "DIGER"))})
            hatch.paths.add_polyline_path(kose, is_closed=True)
        blok.add_line((0, 0), (100, 0))
    for _ in range(rng.randint(2, 6)):
        s = rng.choice((1.0, 0.5, 2.0, 100.0))
        ek = {"rotation": rng.choice((0, 0, 30, 90, 137.5, 270)), "layer": rng.choice(("KOLON", "DIGER")),
              "xscale": s * rng.choice((1, -1)), "yscale": s if tekduze else s * rng.choice((1.0, 1.0, 1.7)), "zscale": s}
        if rng.random() < 0.3:
            ek.update(column_count=rng.randint(1, 3), row_count=rng.randint(1, 2),
                      column_spacing=rng.choice((300, 500)), row_spacing=rng.choice((300, 400)))
        ref = msp.add_blockref(f"B{rng.randrange(3)}", (rng.uniform(-5e3, 5e3), rng.uniform(-5e3, 5e3)), dxfattribs=ek)
        if kirp and ref.mcount == 1 and rng.random() < 0.7:
            XClip(ref).set_block_clipping_path([(rng.uniform(-80, 0), rng.uniform(-80, 0)), (rng.uniform(10, 120), rng.uniform(10, 120))])
    return doc


def test_tekduze_olcekte_eski_dongu_ile_ayni():
    rng = random.Random(87001)
    toplam = 0
    for _ in range(200):
        doc = _cizim(rng)
        for kat in (None, {"KOLON"}):
            eski, yeni = _eski_blok_kanitlari(doc.modelspace(), kat), _yeni_blok_kanitlari(doc.modelspace(), kat)
            assert _yakin(eski, yeni)
            toplam += len(eski)
    assert toplam > 500


def test_esit_olmayan_olcekte_eski_dongu_ile_ayni():
    rng = random.Random(87002)
    toplam = 0
    for _ in range(200):
        doc = _cizim(rng, tekduze=False)
        eski, yeni = _eski_blok_kanitlari(doc.modelspace(), None), _yeni_blok_kanitlari(doc.modelspace(), None)
        assert _yakin(eski, yeni)
        toplam += len(eski)
    assert toplam > 300


def test_kirpilmis_referansta_yeni_okuma_eskisinden_fazla_kanit_vermez():
    """The clip test now uses the hatch's whole box: never more evidence than before."""
    rng = random.Random(87003)
    esit = 0
    for _ in range(200):
        doc = _cizim(rng, kirp=True)
        eski, yeni = _eski_blok_kanitlari(doc.modelspace(), None), _yeni_blok_kanitlari(doc.modelspace(), None)
        anahtar = lambda k: {(round(o, 6), tuple(sorted((round(x, 5), round(y, 5)) for x, y in g))) for o, g in k}  # noqa: E731
        assert anahtar(yeni) <= anahtar(eski)
        esit += anahtar(yeni) == anahtar(eski)
    assert esit >= 190


def test_ic_ice_bloktaki_tarama_kanit_degil():
    doc = ezdxf.new("R2010")
    doc.blocks.new("IC").add_hatch().paths.add_polyline_path([(0, 0), (30, 0), (30, 60), (0, 60)], is_closed=True)
    doc.blocks.new("DIS").add_blockref("IC", (0, 0))
    doc.modelspace().add_blockref("DIS", (0, 0))
    assert _yeni_blok_kanitlari(doc.modelspace(), None) == _eski_blok_kanitlari(doc.modelspace(), None) == []
