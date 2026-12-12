"""Column, wall, beam, unit and axis engines: block input against walker input (docs section 85.5).

The walker is NOT connected to these engines. Each test gives the engine the
same random drawing twice: with the elements inside block references (what the
engine opens itself today) and flattened by the walker into plain model-space
geometry. Agreement means connecting the engine to the walker would not change
its answer on this kind of input; every disagreement is named in its own test.
Synthetic only: nothing here measures accuracy on real sheets.
"""
import math
import random

import ezdxf
import pytest
from ezdxf.math import Matrix44

from pafta import birim, blok_gezgini as bg
from pafta.aks import kaynak_akslari_oku
from pafta.birim import Ayar
from pafta.kiris import kirisleri_isle
from pafta.kolon import kolonlari_isle
from pafta.perde import perdeleri_isle

DIK = (0.0, 90.0, 180.0, 270.0)


def _yerlesimler(rng, doc, blok, adet, katman, adim=3000.0, dizi=True, olcek=(1.0,), aynali=True):
    refs = []
    for i in range(adet):
        s = rng.choice(olcek)
        d = {"layer": katman, "rotation": rng.choice(DIK), "xscale": s * (rng.choice([1, -1]) if aynali else 1),
             "yscale": s, "zscale": s}
        if dizi and rng.random() < 0.3:
            d.update(column_count=2, column_spacing=adim / 3, row_count=1, rotation=0.0)
        refs.append(doc.modelspace().add_blockref(blok, (i * adim, rng.choice([0.0, 4000.0, 9000.0])), dxfattribs=d))
    return refs


def _yakin(a, b, pay=1e-6):
    return len(a) == len(b) and all(abs(x - y) <= pay * max(1.0, abs(x), abs(y)) for x, y in zip(a, b))


def _ayni_kume(eski, yeni):
    kalan = list(yeni)
    for x in eski:
        es = next((y for y in kalan if _yakin(x, y)), None)
        if es is None:
            return False
        kalan.remove(es)
    return not kalan


# ---- unit evidence ------------------------------------------------------------------------

def test_birim_kaniti_blok_girdisi_ile_gezgin_girdisi_ayni():
    rng = random.Random(85501)
    for _ in range(120):
        doc = ezdxf.new()
        en, boy = rng.choice([30, 40, 50]), rng.choice([30, 60, 80])
        h = doc.blocks.new("K").add_hatch(dxfattribs={"layer": rng.choice(["0", "KOLON"])})
        h.paths.add_polyline_path([(0, 0), (en, 0), (en, boy), (0, boy)], is_closed=True)
        refs = _yerlesimler(rng, doc, "K", rng.randint(1, 6), "KOLON", olcek=(1.0, 0.1, 10.0))
        eski = sorted(round(k.olcu, 6) for k in birim._birim_kanitlari(doc.modelspace(), ["KOLON"]))
        yeni = []
        for ref in refs:
            alinan, bildirilen = bg.birim_girdisi(ref, ["KOLON"])
            assert not bildirilen
            for yaprak in alinan:
                olcu = birim._hatch_kolon_olculeri(yaprak.nesne, Matrix44())
                assert olcu is not None
                yeni.append(round(olcu[1][0], 6))
        assert eski == sorted(yeni) and eski


# ---- columns ------------------------------------------------------------------------------

def _kolon_ozeti(sonuc):
    return [(k.merkez[0], k.merkez[1], k.kisa_kenar, k.uzun_kenar) for k in sonuc.kolonlar]


def test_kolon_blok_girdisi_ile_gezgin_girdisi_ayni():
    """One hatch column per block (the block-column path) against the same hatches flattened."""
    rng = random.Random(85502)
    for _ in range(60):
        doc = ezdxf.new()
        en, boy = rng.choice([300, 400, 500]), rng.choice([300, 600, 900])
        h = doc.blocks.new("K").add_hatch(dxfattribs={"layer": rng.choice(["0", "KOLON"])})
        h.paths.add_polyline_path([(0, 0), (en, 0), (en, boy), (0, boy)], is_closed=True)
        _yerlesimler(rng, doc, "K", rng.randint(2, 7), "KOLON", adim=6000.0)
        ayar = Ayar.olustur("mm")
        eski = kolonlari_isle(doc, doc.modelspace(), ["KOLON"], ayar, duzelt=False)
        duz, _ = bg.duzlestirilmis_kopya(doc)
        yeni = kolonlari_isle(duz, duz.modelspace(), ["KOLON"], ayar, duzelt=False)
        assert eski.kolonlar and _ayni_kume(_kolon_ozeti(eski), _kolon_ozeti(yeni))


def test_kolon_ic_ice_blokta_motor_bildirir_gezgin_okur():
    """Known difference: the engine reports a nested column block as unresolved; the walker reads it."""
    doc = ezdxf.new()
    h = doc.blocks.new("K").add_hatch(dxfattribs={"layer": "KOLON"})
    h.paths.add_polyline_path([(0, 0), (400, 0), (400, 400), (0, 400)], is_closed=True)
    doc.blocks.new("DIS").add_blockref("K", (1000, 0), dxfattribs={"layer": "KOLON"})
    ref = doc.modelspace().add_blockref("DIS", (0, 0), dxfattribs={"layer": "KOLON", "xscale": 2, "yscale": 2, "zscale": 2})
    ayar = Ayar.olustur("mm")
    eski = kolonlari_isle(doc, doc.modelspace(), ["KOLON"], ayar, duzelt=False)
    assert not eski.kolonlar and any(b.kod == "KOLON_IC_ICE_INSERT_DESTEKLENMIYOR" for b in eski.bulgular)
    alinan, bildirilen = bg.kolon_girdisi(ref, ["KOLON"])
    assert not alinan and [o.tur for o in bildirilen] == ["HATCH"]            # the adapter keeps the engine's rule
    duz, _ = bg.duzlestirilmis_kopya(doc)
    yeni = kolonlari_isle(duz, duz.modelspace(), ["KOLON"], ayar, duzelt=False)
    assert [(k.merkez, k.kisa_kenar, k.uzun_kenar) for k in yeni.kolonlar] == [((2400.0, 400.0), 800.0, 800.0)]


# ---- walls --------------------------------------------------------------------------------

def _perde_ozeti(sonuc):
    return [(p.merkez[0], p.merkez[1], p.uzunluk, p.kalinlik) for p in sonuc.perdeler]


def test_perde_blok_girdisi_ile_gezgin_girdisi_ayni():
    rng = random.Random(85503)
    for _ in range(60):
        doc = ezdxf.new()
        kal, uz = rng.choice([20, 25, 30]), rng.choice([200, 300, 450])
        doc.blocks.new("P").add_lwpolyline([(0, 0), (uz, 0), (uz, kal), (0, kal)], close=True,
                                           dxfattribs={"layer": rng.choice(["0", "PERDE"])})
        _yerlesimler(rng, doc, "P", rng.randint(1, 5), "PERDE", adim=1500.0, dizi=False)
        ayar = Ayar.olustur("cm")
        eski = perdeleri_isle(doc, doc.modelspace(), ["PERDE"], ayar, duzelt=False)
        duz, _ = bg.duzlestirilmis_kopya(doc)
        yeni = perdeleri_isle(duz, duz.modelspace(), ["PERDE"], ayar, duzelt=False)
        assert eski.perdeler and _ayni_kume(_perde_ozeti(eski), _perde_ozeti(yeni))


# ---- beams --------------------------------------------------------------------------------

def test_kiris_kaynak_kimligi_motorun_bildirdigi_ile_gezginin_verdigi_ayni():
    """The beam engine does not read block geometry on this path; it reports the source
    entities with their chain. The walker must name exactly the same sources."""
    rng = random.Random(85504)
    for _ in range(40):
        doc = ezdxf.new()
        ic = doc.blocks.new("IC")
        for _i in range(rng.randint(1, 3)):
            ic.add_line((0, rng.uniform(0, 50)), (400, rng.uniform(0, 50)), dxfattribs={"layer": rng.choice(["0", "KIRIS", "DIGER"])})
        ic.add_lwpolyline([(0, 0), (400, 0), (400, 25), (0, 25)], close=True, dxfattribs={"layer": "KIRIS"})
        dis = doc.blocks.new("DIS")
        dis.add_line((0, 100), (300, 100), dxfattribs={"layer": "KIRIS"})
        ic_ref = dis.add_blockref("IC", (10, 10), dxfattribs={"layer": rng.choice(["0", "KIRIS", "DIGER"])})
        ref = doc.modelspace().add_blockref("DIS", (50, 75), dxfattribs={"layer": rng.choice(["0", "KIRIS"])})
        sonuc = kirisleri_isle(doc, doc.modelspace(), ["KIRIS"], [], Ayar.olustur("cm"), duzelt=False)
        uyari = [b for b in sonuc.bulgular if b.kod == "KIRIS_INSERT_TEMSILI_INCELENMEDI"]
        eski = sorted((g["handle"], g["entity_turu"], g["katman"], tuple(g["insert_zinciri"]))
                      for b in uyari for g in b.detay["kaynak_geometriler"])
        alinan, _ = bg.kiris_girdisi(ref, ["KIRIS"])
        yeni = sorted((y.kaynak_handle, y.tur, y.katman, y.zincir) for y in alinan)
        assert eski == yeni and eski


# ---- axes ---------------------------------------------------------------------------------

def _aks_ozeti(sonuc):
    return sorted((a["yon"], round(a["koordinat"], 6)) for a in sonuc.kaynak_akslar)


def test_aks_blok_girdisi_ile_gezgin_girdisi_ayni():
    rng = random.Random(85505)
    for _ in range(40):
        doc = ezdxf.new()
        b = doc.blocks.new("AKSLAR")
        for i in range(rng.randint(2, 5)):
            b.add_line((i * 500.0, -200), (i * 500.0, 3000), dxfattribs={"layer": rng.choice(["0", "AKS"])})
        for j in range(rng.randint(2, 4)):
            b.add_line((-200, j * 600.0), (3000, j * 600.0), dxfattribs={"layer": "AKS"})
        doc.modelspace().add_blockref("AKSLAR", (rng.uniform(-1000, 1000), rng.uniform(-1000, 1000)),
                                      dxfattribs={"layer": "AKS", "rotation": rng.choice(DIK),
                                                  "xscale": rng.choice([1, -1]), "yscale": 1})
        ayar = Ayar.olustur("cm")
        eski = kaynak_akslari_oku(doc, doc.modelspace(), ["AKS"], ayar)
        duz, _ = bg.duzlestirilmis_kopya(doc)
        yeni = kaynak_akslari_oku(duz, duz.modelspace(), ["AKS"], ayar)
        assert eski is not None and yeni is not None
        assert _aks_ozeti(eski) and _aks_ozeti(eski) == _aks_ozeti(yeni)
