"""Tests for faults that a targeted mutation run (``tools/mutasyon_kos.py``) showed no test noticed.

Each test names the planted fault it guards against (the mutation id of the
tool). Expected values come from the rule as written and hand-computed
geometry, not from the engine's current output. Synthetic inputs only:
passing says nothing about real sheets.
"""
import math

import ezdxf
import pytest
from types import SimpleNamespace

from pafta import blok_gezgini as bg
from pafta import kirpma
from pafta.birim import Ayar
from pafta.gorunmez import gorunmezleri_ayir
from pafta.kiris import (
    _baglamsal_kaynak_indeksi, _ortak_aks_siniri_adaylari,
    _tekrarlanan_dar_cizgi_alani_kaniti, kirisleri_isle,
)
from pafta.kolon import kolonlari_isle
from pafta.perde import perdeleri_isle


# ---------------------------------------------------------------- beam engine

def _poly_kiris(genislik, boy):
    doc = ezdxf.new()
    msp = doc.modelspace()
    msp.add_lwpolyline([(0, 0), (boy, 0), (boy, genislik), (0, genislik)], close=True,
                       dxfattribs={"layer": "KIRIS"})
    return kirisleri_isle(doc, msp, ["KIRIS"], [], Ayar.olustur("cm"), duzelt=False)


def test_kare_kapali_poliline_kiris_ekseni_olmaz():
    """B02: a 40 x 40 cm closed outline has no long side: it is not a beam (rule ``uzun > kisa``)."""
    assert len(_poly_kiris(40.0, 40.0).eksenler) == 0
    assert len(_poly_kiris(30.0, 400.0).eksenler) == 1      # control: an ordinary 30 x 400 outline is one


def test_azami_genisligi_asan_kapali_poliline_kiris_ekseni_olmaz():
    """B03: a 120 cm wide outline is wider than the 80 cm beam limit (``Ayar.kiris_en_max``)."""
    assert len(_poly_kiris(120.0, 400.0).eksenler) == 0
    assert len(_poly_kiris(80.0, 400.0).eksenler) == 1      # control: exactly on the limit


def _doku(konumlar, boylar=None, boy=400.0):
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    handles = []
    for sira, y in enumerate(konumlar):
        uzunluk = boy if boylar is None else boylar[sira]
        handles.append(msp.add_line((0.0, y), (uzunluk, y), dxfattribs={"layer": "BEAM"}).dxf.handle)
    orta = (konumlar[0] + konumlar[1]) / 2.0
    aday = {"geometri": ((0.0, orta), (boy, orta)), "analiz_handle": handles[:2]}
    indeks = _baglamsal_kaynak_indeksi(msp, ["BEAM"], 1.0)
    return _tekrarlanan_dar_cizgi_alani_kaniti(aday, indeks, msp, 1.0, 80.0)


def test_doku_icin_ucten_az_tekrarlanan_aralik_yetmez():
    """B05: eight line positions but the 12 cm pitch occurs only twice (rule: at least three).

    Positions 0, 12, 57, 69, 114, 159, 204, 249: gaps 12, 45, 12, 45, 45, 45, 45; every gap is
    within the 81 cm chain limit, so all eight form one chain.
    """
    assert _doku([0, 12, 57, 69, 114, 159, 204, 249]) is None
    # control: four 12 cm pairs (eight positions, four repeating gaps) are a texture
    assert _doku([0, 12, 57, 69, 114, 126, 171, 183]) is not None


def _ortak_aks(genislik, aci_derece=0.0, boy=600.0):
    """A labelled beam LINE whose second face is a grid LINE ``genislik`` away, between two columns."""
    doc = ezdxf.new()
    msp = doc.modelspace()
    beam = msp.add_line((0, 0), (boy, 0), dxfattribs={"layer": "BEAMS"})
    t = math.tan(math.radians(aci_derece))
    orta = boy / 2.0
    msp.add_line((-80, genislik - (orta + 80) * t), (boy + 80, genislik + (orta + 80) * t),
                 dxfattribs={"layer": "GRIDS", "linetype": "CENTER"})
    msp.add_text(f"K17 ({genislik:g}/45)", dxfattribs={"layer": "BEAMS", "insert": (30, 10), "height": 8})
    carriers = []
    for x in (0, boy):
        poly = msp.add_lwpolyline([(x - 20, -10), (x + 20, -10), (x + 20, genislik + 10), (x - 20, genislik + 10)],
                                  close=True)
        carriers.append(SimpleNamespace(geometri_noktalari=tuple(poly.get_points("xy")),
                                        kaynak_handle=poly.dxf.handle))
    old = {"geometri": ((0, 0), (boy, 0)), "kaynak_handle": [beam.dxf.handle], "guven": "BELIRSIZ"}
    return _ortak_aks_siniri_adaylari([old], [], doc, {"BEAMS"}, {"GRIDS"}, (-2000, -2000, 2000, 2000),
                                      Ayar.olustur("cm"), carriers)


def test_ortak_aks_siniri_azami_kiris_genisligini_asamaz():
    """B01: a grid line 100 cm from a labelled beam face (label 100/45) is wider than any beam (80 cm)."""
    assert _ortak_aks(100.0) == []
    assert len(_ortak_aks(30.0)) == 1                       # control: the documented 30/45 case


# ---------------------------------------------------------------- columns

def test_uclari_3_cm_acik_kolon_polilinei_kapatilmaz():
    """L05: an open column outline whose ends are 3 cm apart (end tolerance 1 cm) is not closed or counted."""
    doc = ezdxf.new()
    msp = doc.modelspace()
    msp.add_lwpolyline([(500, 0), (530, 0), (530, 60), (500, 60)], close=True, dxfattribs={"layer": "KOLON"})
    acik = msp.add_lwpolyline([(0, 0), (30, 0), (30, 60), (0, 60), (0, 3)], close=False,
                              dxfattribs={"layer": "KOLON"})
    sonuc = kolonlari_isle(doc, msp, ["KOLON"], Ayar.olustur("cm"), duzelt=True)
    assert acik.closed is False
    assert len(sonuc.kolonlar) == 1
    assert sonuc.acik_kapatilan == 0


# ---------------------------------------------------------------- walls

def _perde(cizgiler):
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    for a, b in cizgiler:
        msp.add_line(a, b, dxfattribs={"layer": "PERDE"})
    msp.add_text("PB1 30/300", dxfattribs={"layer": "YAZI", "height": 10, "insert": (100, 10)})
    return [p.tur for p in perdeleri_isle(doc, msp, ["PERDE"], Ayar.olustur("cm"), duzelt=False).perdeler]


def test_iki_ucu_da_kaymis_yuzler_perde_cifti_olmaz():
    """P03: faces 300 cm long, 30 cm apart, the second shifted 5 cm along: neither end within 1 cm."""
    assert "LINE_PAIR" not in _perde([((0, 0), (300, 0)), ((5, 30), (305, 30))])
    assert _perde([((0, 0), (300, 0)), ((0, 30), (300, 30))]) == ["LINE_PAIR"]   # control


def test_paralel_olmayan_yuzler_perde_cifti_olmaz():
    """P07: a face 0.5 deg off parallel (limit 0.25 deg), its start 30 cm from the other face's start."""
    s = 300 * math.sin(math.radians(0.5))
    c = 300 * math.cos(math.radians(0.5))
    assert "LINE_PAIR" not in _perde([((0, 0), (300, 0)), ((0, 30), (c, 30 + s))])


# ---------------------------------------------------------------- block walker, clip, invisibility

def test_kendini_iceren_blok_bir_kez_acilir():
    """W14: a block holding a reference to itself is read once; the cycle is reported, not unrolled."""
    doc = ezdxf.new()
    blok = doc.blocks.new("A")
    blok.add_lwpolyline([(0, 0), (40, 0), (40, 40), (0, 40)], close=True)
    blok.add_blockref("A", (100, 0))
    ref = doc.modelspace().add_blockref("A", (0, 0))
    olaylar = list(bg.blok_yapraklari(ref))
    yapraklar = [o for o in olaylar if isinstance(o, bg.Yaprak)]
    assert len(yapraklar) == 1
    assert [o.neden for o in olaylar if isinstance(o, bg.Atlanan)] == ["dongu_veya_derinlik"]


def test_kopya_referansin_kimligi_kaynagin_handleidir():
    """W10: a reference handed over as a copy (ezdxf's expansion sets ``source_of_copy``) keeps the source handle."""
    doc = ezdxf.new()
    doc.blocks.new("K").add_line((0, 0), (10, 0))
    ref = doc.modelspace().add_blockref("K", (0, 0))
    kopya = ref.copy()
    kopya.set_source_of_copy(ref)
    yapraklar = [o for o in bg.blok_yapraklari(kopya) if isinstance(o, bg.Yaprak)]
    assert [o.zincir for o in yapraklar] == [(ref.dxf.handle,)]


def test_ic_ice_kirpmada_disarida_kalan_kismen_degil_disaridadir():
    """W12: outside one clip boundary is invisible, whatever another boundary on the path says."""
    doc = ezdxf.new()
    cizgi = doc.modelspace().add_line((0, 0), (10, 10))
    kesen = [(5, -100), (200, -100), (200, 200), (5, 200)]        # crosses the line's box
    disarida = [(500, 500), (600, 500), (600, 600), (500, 600)]  # far from it
    assert kirpma.kutu_durumu((0, 0, 10, 10), kesen) == kirpma.KISMEN
    assert bg._kirpma_sinifi(cizgi, [kesen, disarida]) == kirpma.DISARIDA
    assert bg._kirpma_sinifi(cizgi, [disarida, kesen]) == kirpma.DISARIDA


def test_kirpma_siniri_paydan_yakin_kutu_kesin_sayilmaz():
    """C03: a box 1e-12 from the boundary (margin 1e-9 of the coordinate size) is KISMEN, not certain."""
    sinir = [(10 + 1e-12, -5), (30, -5), (30, 15), (10 + 1e-12, 15)]
    assert kirpma.kutu_durumu((0, 0, 10, 10), sinir) == kirpma.KISMEN
    assert kirpma.kutu_durumu((0, 0, 10, 10), [(11, -5), (30, -5), (30, 15), (11, 15)]) == kirpma.DISARIDA


def test_gorunmez_nesne_geri_konunca_eski_sirasina_doner():
    """V03: an invisible entity taken out for the analysis returns to its original place in model space."""
    doc = ezdxf.new()
    msp = doc.modelspace()
    a = msp.add_line((0, 0), (1, 0))
    b = msp.add_line((0, 1), (1, 1), dxfattribs={"invisible": 1})
    c = msp.add_line((0, 2), (1, 2))
    kayit = gorunmezleri_ayir(doc)
    assert [e.dxf.handle for e in msp] == [a.dxf.handle, c.dxf.handle]
    kayit.geri_koy()
    assert [e.dxf.handle for e in msp] == [a.dxf.handle, b.dxf.handle, c.dxf.handle]


def test_mutasyon_listesi_guncel_her_girdi_tam_bir_kez_bulunur():
    """A mutation whose old text is no longer in the file is reported INVALID and tests
    nothing. Twelve entries had gone stale that way after refactors; the list is now
    checked with the ordinary suite, so a refactor that orphans one fails here."""
    from pathlib import Path

    from tools import mutasyon_kos

    kok = Path(mutasyon_kos.__file__).resolve().parents[1]
    liste = next(v for v in vars(mutasyon_kos).values()
                 if isinstance(v, list) and v and isinstance(v[0], tuple) and len(v[0]) >= 6)
    assert len(liste) >= 160 and len({g[0] for g in liste}) == len(liste)
    bozuk = [g[0] for g in liste if (kok / g[1]).read_text(encoding="utf-8").count(g[2]) != 1 or g[2] == g[3]]
    assert bozuk == []
