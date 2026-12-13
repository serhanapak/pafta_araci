"""Array (MINSERT) references of the column engine are read through the shared walker.

The reference is the engine at commit d57413d, where every array reference was
still expanded with ezdxf ``multi_insert()``. The digests in
``veri/kolon_dizi_altin.json`` were written by running this file against an
untouched checkout of that commit

    cd <checkout of d57413d> && SCA_MOTOR_DILI=tr python -I -c "import sys, runpy; \
        sys.path.insert(0, '.'); sys.argv = ['x', '--yaz', '<path of the json>']; \
        runpy.run_path('<this file>', run_name='__main__')"

and the tests assert that today's engine reproduces every one of them (complete
column result at full float precision, see ``test_kolon_gezgin_baglantisi``).
Every clipped reference of the corpus is an array with a count above one, so
the circle clip box fix (which concerns readable boundaries) does not enter.

SYNTHETIC drawings only: no real sheet with array references was measured.
"""
from testler.altin_platformu import yalniz_kayit_platformunda
import hashlib
import json
import math
import os
import random
import sys

import ezdxf
from ezdxf.xclip import XClip

from testler.test_kolon_gezgin_baglantisi import _dortgen, ozet

ALTIN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "veri", "kolon_dizi_altin.json")
TOHUM_SAYISI = 720
TOHUM_TABANI = 91000
ACILAR = (0, 0, 17, 30, 45, 90, 137.5, 180, 270, 333.3)
EGIK = ((0, 0, -1), (0.3, 0.2, 0.9327379053088815), (0, 0.6, 0.8), (1e-9, 0, 1))


def _blok(rng, doc, ad, ic_ice):
    blok = doc.blocks.new(ad)
    for _ in range(rng.randint(1, 4)):
        tur = rng.choice(("HATCH", "HATCH", "LWPOLYLINE", "LWPOLYLINE", "POLYLINE", "CIRCLE", "LINE"))
        katman = rng.choice(("0", "KOLON", "KOLON", "DIGER"))
        x, y = rng.uniform(-200, 200), rng.uniform(-200, 200)
        kose = _dortgen(x, y, rng.choice((25, 30, 40, 60)), rng.choice((30, 50, 80)), rng.choice((0, 0, 17, 45, 90)))
        if tur == "HATCH":
            hatch = blok.add_hatch(dxfattribs={"layer": katman})
            hatch.paths.add_polyline_path(kose if rng.random() > 0.08 else kose[:3], is_closed=True)
            if rng.random() < 0.1:
                hatch.dxf.elevation = (0, 0, rng.choice((10.0, -3.0)))
        elif tur == "LWPOLYLINE":
            noktalar = list(kose)
            bicim = rng.random()
            if bicim < 0.15:
                noktalar.append(noktalar[0])
            elif bicim < 0.25:
                noktalar = [(px, py, 0.4) for px, py in kose]
            pl = blok.add_lwpolyline(noktalar, format="xyb" if len(noktalar[0]) == 3 else "xy",
                                     close=rng.random() > 0.07, dxfattribs={"layer": katman})
            if rng.random() < 0.1:
                pl.dxf.extrusion = (0, 0, -1)
        elif tur == "POLYLINE":
            blok.add_polyline2d(kose, close=rng.random() > 0.1, dxfattribs={"layer": katman})
        elif tur == "CIRCLE":
            blok.add_circle((x, y), rng.choice((15, 20, 30)), dxfattribs={"layer": katman})
        else:
            blok.add_line((x, y), (x + 40, y + 60), dxfattribs={"layer": katman})
    if ic_ice and rng.random() < 0.2:
        blok.add_blockref(rng.choice(ic_ice), (rng.uniform(-100, 100), rng.uniform(-100, 100)),
                          dxfattribs={"layer": rng.choice(("0", "KOLON"))})
    if rng.random() < 0.4:
        blok.block.dxf.base_point = (rng.uniform(-80, 80), rng.uniform(-80, 80), rng.choice((0, 0, 7.5)))


def cizim(tohum):
    """One seeded drawing whose references are arrays, and the column layers to analyse it with."""
    rng = random.Random(tohum)
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    _blok(rng, doc, "IC", [])
    adlar = []
    for i in range(rng.randint(1, 3)):
        _blok(rng, doc, f"B{i}", ["IC"])
        adlar.append(f"B{i}")
    for _ in range(rng.randint(2, 6)):
        s = rng.choice((1.0, 1.0, 0.5, 2.0, 100.0, 1e-3))
        ek = {"rotation": rng.choice(ACILAR), "layer": rng.choice(("KOLON", "KOLON", "DIGER", "0")),
              "xscale": s * rng.choice((1, 1, -1)), "yscale": s * rng.choice((1.0, 1.0, 1.7, 0.3, -1.0)), "zscale": s,
              "column_count": rng.choice((1, 2, 2, 3, 5)), "row_count": rng.choice((1, 2, 2, 3, 4)),
              "column_spacing": rng.choice((300, 500, 0, 123.456, -250, 1e-7, 0.1 + 0.2)),
              "row_spacing": rng.choice((300, 400, 0, -175.5, 1e4 / 3))}
        konum = (rng.uniform(-5e3, 5e3), rng.uniform(-5e3, 5e3), rng.choice((0, 0, 12.5)))
        ref = msp.add_blockref(rng.choice(adlar), konum, dxfattribs=ek)
        if rng.random() < 0.12:
            msp.add_blockref(ref.dxf.name, konum, dxfattribs=ek)            # a second array on the same cells
        ozel = rng.random()
        if ozel < 0.06:
            ref.dxf.__dict__["row_count"] = 0        # as read from a file: the setter would store 1
        elif ozel < 0.09:
            ref.dxf.__dict__["column_count"] = 0
        elif ozel < 0.12:
            ref.dxf.__dict__["row_count"] = -2       # with a negative column count: "6 cells", none of them real
            ref.dxf.__dict__["column_count"] = -3
            ref.dxf.column_spacing, ref.dxf.row_spacing = 300, 400
        elif ozel < 0.30:
            ref.dxf.extrusion = rng.choice(EGIK)
        elif ozel < 0.33:
            ref.dxf.invisible = 1
        elif ozel < 0.37:
            ref.dxf.__dict__["xscale"] = rng.choice((1e-20, 0.0, float("nan")))
        elif ozel < 0.40:
            ref.dxf.__dict__["zscale"] = rng.choice((0.0, float("nan"), -1.0))
        if rng.random() < 0.3 and (ref.dxf.row_count > 1 or ref.dxf.column_count > 1):
            x0, y0 = rng.uniform(-250, 50), rng.uniform(-250, 50)
            kirpma = XClip(ref)
            kirpma.set_block_clipping_path([(x0, y0), (x0 + rng.uniform(40, 500), y0 + rng.uniform(40, 500))])
            if rng.random() < 0.15:
                kirpma.disable_clipping()
    for _ in range(rng.randint(0, 2)):
        msp.add_lwpolyline(_dortgen(rng.uniform(-5e3, 5e3), rng.uniform(-5e3, 5e3), 40, 60), close=True,
                           dxfattribs={"layer": "KOLON"})
    return doc, ["KOLON"] + (["0"] if rng.random() < 0.1 else [])


def kos(tohum, ortusme_denetimi=False):
    """The golden record is of the column detection itself. The overlap pass (pafta.ortusme)
    came later and only appends findings; it is switched off here and its "appends only"
    property is tested on the same drawings below."""
    from pafta.birim import Ayar
    from pafta.kolon import kolonlari_isle

    doc, katmanlar = cizim(tohum)
    return ozet(kolonlari_isle(doc, doc.modelspace(), katmanlar, Ayar.olustur("cm"), duzelt=False,
                               ortusme_denetimi=ortusme_denetimi))


ORTUSME_KODLARI = {"DIKEY_KONTUR_TEKRARI", "DIKEY_KONTUR_ORTUSUYOR", "DIKEY_SAYIM_ARALIGI",
                   "DIKEY_ORTUSME_OLCULEMEDI"}


def test_ortusme_gecisi_yalniz_bulgu_ekler():
    """With the overlap pass on, columns, counters and every earlier finding are unchanged and
    in the same order; the new findings come after them."""
    eklenen = 0
    for t in range(0, TOHUM_SAYISI, 5):
        kapali, acik = kos(TOHUM_TABANI + t), kos(TOHUM_TABANI + t, ortusme_denetimi=True)
        assert {k: v for k, v in acik.items() if k != "bulgular"} == {k: v for k, v in kapali.items() if k != "bulgular"}
        n = len(kapali["bulgular"])
        assert acik["bulgular"][:n] == kapali["bulgular"]
        assert all(b["kod"] in ORTUSME_KODLARI and b["siddet"] == "UYARI" for b in acik["bulgular"][n:])
        eklenen += len(acik["bulgular"]) - n
    assert eklenen > 0, "the random block drawings do contain overlapping columns"


def parmak_izi(tohum):
    return hashlib.sha256(json.dumps(kos(tohum), sort_keys=True, ensure_ascii=True).encode()).hexdigest()[:20]


def _altin():
    with open(ALTIN, encoding="utf-8") as dosya:
        return json.load(dosya)


@yalniz_kayit_platformunda
def test_dizi_kolonlari_baglantidan_onceki_motorla_ayni():
    kayit = _altin()
    assert kayit["commit"] == "d57413d" and len(kayit["ozetler"]) == TOHUM_SAYISI
    farkli = [t for t in range(TOHUM_SAYISI) if parmak_izi(TOHUM_TABANI + t) != kayit["ozetler"][t]]
    assert farkli == []


def test_dizi_kumesi_bos_degil_ve_gezginden_okunur(monkeypatch):
    """The corpus does hold the array shapes it claims, columns come out of them with cell
    identities, and the array references go through the walker."""
    from pafta import kolon
    from pafta.donusum import referans_gecerli

    asil, yol = kolon._gezgin_hucreleri, {"gezgin_dizi": 0, "onceki_dizi": 0}

    def say(ins, *a):
        hucreler = asil(ins, *a)
        if ins.mcount > 1 and (hucreler is not None or referans_gecerli(ins)):   # refused references are not read
            yol["onceki_dizi" if hucreler is None else "gezgin_dizi"] += 1
            if hucreler is None:
                assert list(ins.multi_insert()) == []      # zero or negative counts: an array without any cell
        return hucreler

    monkeypatch.setattr(kolon, "_gezgin_hucreleri", say)
    gorulen, hucreli, kodlar = {}, 0, {}
    for t in range(0, TOHUM_SAYISI, 4):
        doc, _ = cizim(TOHUM_TABANI + t)
        for r in doc.modelspace().query("INSERT"):
            d = r.dxf
            taban = doc.blocks.get(d.name).block.dxf.base_point
            for ad, kosul in (
                    ("dizi", r.mcount > 1), ("sifir_aralik", d.row_count > 1 and d.row_spacing == 0),
                    ("cakisan_hucre", r.mcount == 1 and d.column_count > 1), ("satir_sifir", d.row_count == 0),
                    ("hucresiz_dizi", r.mcount > 1 and d.row_count < 0),
                    ("eksi_aralik", r.mcount > 1 and (d.column_spacing < 0 or d.row_spacing < 0)),
                    ("taban_noktasi", r.mcount > 1 and tuple(taban) != (0, 0, 0)),
                    ("egik", r.mcount > 1 and abs(d.extrusion.z) < 0.99),
                    ("aynali", r.mcount > 1 and d.xscale * d.yscale < 0),
                    ("egik_donme", r.mcount > 1 and d.rotation % 90 != 0),
                    ("esit_olmayan", r.mcount > 1 and abs(d.xscale) != abs(d.yscale)),
                    ("kirpilmis", r.mcount > 1 and r.has_extension_dict)):
                gorulen[ad] = gorulen.get(ad, 0) + bool(kosul)
        o = kos(TOHUM_TABANI + t)
        hucreli += sum(1 for k in o["kolonlar"] if k["yerlesim"][1] is not None)
        for b in o["bulgular"]:
            kodlar[b["kod"]] = kodlar.get(b["kod"], 0) + 1
    assert all(adet >= 10 for adet in gorulen.values()), gorulen
    assert hucreli > 1000
    for kod in ("KOLON_XCLIP_COZULEMEDI", "BLOK_SIFIR_OLCEK", "BLOK_CAKISIK", "KOLON_INSERT_COCUGU_DESTEKLENMIYOR",
                "KOLON_IC_ICE_INSERT_DESTEKLENMIYOR"):
        assert kodlar.get(kod, 0) >= 3, kod
    # Previous reading only where the walker refuses the whole reference although the
    # engine's validity test accepts it: here, counts that describe no cell at all.
    assert yol["gezgin_dizi"] > 400 and 0 < yol["onceki_dizi"] <= yol["gezgin_dizi"] // 20, yol


def _uzak_dizi(aralik):
    doc = ezdxf.new("R2010")
    blok = doc.blocks.new("B")
    blok.add_hatch(dxfattribs={"layer": "KOLON"}).paths.add_polyline_path(_dortgen(0, 0, 30, 60), is_closed=True)
    ref = doc.modelspace().add_blockref("B", (100, 200), dxfattribs={
        "layer": "KOLON", "column_count": 3, "row_count": 1, "column_spacing": aralik, "row_spacing": 0})
    return doc, ref


def test_gecersiz_hucre_kolon_uretmez(monkeypatch):
    """The reference is judged by its first cell. A cell so far away that a 30x60 outline keeps
    fewer than 12 bits there (1e18: one unit in the last place is 128) is not usable under
    pafta.donusum: it gives no column and is reported with its cell identity. The same answer
    on the walker path and on the previous reading."""
    from pafta import blok_gezgini, kolon
    from pafta.birim import Ayar
    from pafta.donusum import COZUNURLUK_ALTI, GECERLI, blok_icerik_kutusu, donusum_durumu

    doc, ref = _uzak_dizi(1e18)
    durumlar = [donusum_durumu(m, blok_icerik_kutusu(ref.block())) for _, m in blok_gezgini.hucre_matrisleri(ref)]
    assert durumlar == [GECERLI, COZUNURLUK_ALTI, COZUNURLUK_ALTI]
    sonuclar = []
    for onceki_yol in (False, True):
        if onceki_yol:
            monkeypatch.setattr(kolon, "_gezgin_hucreleri", lambda *a: None)
        sonuc = kolon.kolonlari_isle(doc, doc.modelspace(), ["KOLON"], Ayar.olustur("cm"), duzelt=False)
        assert [(k.yerlesim_satir, k.yerlesim_sutun) for k in sonuc.kolonlar] == [(1, 1)]
        assert sonuc.kolonlar[0].merkez == (115.0, 230.0)
        bulgular = [b for b in sonuc.bulgular if b.kod == "BLOK_SIFIR_OLCEK"]
        assert [b.detay["yerlesim_kimligi"] for b in bulgular] == ["r1:c2", "r1:c3"]
        assert all(b.handle == ref.dxf.handle and b.siddet == "HATA" for b in bulgular)
        assert sonuc.sifir_olcek_sayisi == 1
        sonuclar.append(ozet(sonuc))
    assert sonuclar[0] == sonuclar[1]


def test_uzak_ama_gecerli_hucre_kolon_uretir():
    """Far is not invalid by itself: at 1e9 the same outline keeps its shape and every cell counts."""
    from pafta import kolon
    from pafta.birim import Ayar

    doc, _ = _uzak_dizi(1e9)
    sonuc = kolon.kolonlari_isle(doc, doc.modelspace(), ["KOLON"], Ayar.olustur("cm"), duzelt=False)
    assert [(k.yerlesim_satir, k.yerlesim_sutun) for k in sonuc.kolonlar] == [(1, 1), (1, 2), (1, 3)]
    assert sonuc.sifir_olcek_sayisi == 0 and not [b for b in sonuc.bulgular if b.kod == "BLOK_SIFIR_OLCEK"]


def test_ilk_hucresi_gecersiz_dizi_butunuyle_reddedilir():
    """Unchanged: a reference whose first cell is not usable is refused as a whole, as before."""
    from pafta import kolon
    from pafta.birim import Ayar

    doc, ref = _uzak_dizi(-1e18)
    ref.dxf.insert = (1e18, 200)
    sonuc = kolon.kolonlari_isle(doc, doc.modelspace(), ["KOLON"], Ayar.olustur("cm"), duzelt=False)
    assert sonuc.kolonlar == [] and sonuc.sifir_olcek_sayisi == 1
    assert [b.detay for b in sonuc.bulgular if b.kod == "BLOK_SIFIR_OLCEK"] == [{}]


def test_dizi_hucre_matrisi_motorun_onceki_okumasiyla_bit_bit_ayni():
    """What the connection rests on: per cell, the matrix the engine now takes from the walker
    is the matrix of ezdxf's virtual cell reference, bit for bit, with the same row/column."""
    from pafta import blok_gezgini, kolon

    adet = 0
    for t in range(0, TOHUM_SAYISI, 3):
        doc, _ = cizim(TOHUM_TABANI + t)
        for ref in doc.modelspace().query("INSERT"):
            if ref.mcount <= 1 or not all(math.isfinite(v) for v in (ref.dxf.xscale, ref.dxf.zscale)):
                continue
            onceki = [(row, col, tuple(v.hex() for v in y.matrix44())) for y, row, col in kolon._minsert_yerlesimleri(ref)]
            yeni = [(h[0], h[1], tuple(v.hex() for v in m)) for h, m in blok_gezgini.hucre_matrisleri(ref)]
            assert onceki == yeni
            adet += len(yeni)
    assert adet > 3000


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--yaz":
        ozetler = [parmak_izi(TOHUM_TABANI + t) for t in range(TOHUM_SAYISI)]
        with open(sys.argv[2], "w", encoding="utf-8") as cikti:
            json.dump({"commit": "d57413d", "tohum_tabani": TOHUM_TABANI, "ozetler": ozetler}, cikti, indent=0)
        print(len(ozetler), "digests written")
    else:
        raise SystemExit("usage: --yaz <json path>")
