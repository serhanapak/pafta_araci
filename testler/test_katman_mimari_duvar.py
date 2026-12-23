"""Wall layers that name architectural/masonry/partition walls (EN 1998-1 profile only).

Source of the rule: on the downloaded international sheets (public dataset,
docs/teknik_denetim_20261206.md §90) the automatically chosen structural-wall
layers were A-WALL, I-WALL, L-SITE-WALL, Brick Wall, BLOCK WALL and a parapet
wall layer, while the structural S-Walls layer was not chosen. Under the
EN profile such names are reported and not taken automatically; under
TBDY 2018 nothing changes.
"""
from __future__ import annotations

import ezdxf
import pytest

from pafta import yonetmelik
from pafta.katman import _katman_baglam, _siniflandir, katman_tani

MIMARI = ["A-WALL", "A-WALL-PATT", "I-WALL", "L-SITE-WALL", "Brick Wall", "BLOCK WALL",
          "balcony and paraphet wall", "CURTAIN WALL", "A_WALL", "WALL-PARTITION", "S-WALL-MASONRY"]
YAPISAL = ["S-WALL", "S-Walls", "WALL", "SHEAR_WALL", "S-_WALL----_E", "K-BETONGVÄGG", "MUROS-HA",
           "STRUCTURAL WALLS", "RC WALLS"]


def _doc(adlar):
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    for i, ad in enumerate(adlar):
        doc.layers.add(ad)
        msp.add_lwpolyline([(i * 1000, 0), (i * 1000 + 25, 0), (i * 1000 + 25, 300), (i * 1000, 300)],
                           close=True, dxfattribs={"layer": ad})
    return doc


@pytest.mark.parametrize("ad", MIMARI)
def test_en_profilinde_mimari_duvar_otomatik_secilmez(ad):
    with yonetmelik.etkin("EN1998-1"):
        assert "PERDE" in _siniflandir(ad)
        baglam = _katman_baglam(ad, _siniflandir(ad))
        assert baglam is not None and baglam[0] == "MIMARI"
        sonuc = katman_tani(_doc([ad]))
    assert ad not in sonuc.katmanlar["PERDE"]
    assert ad in sonuc.tanimsiz
    bulgu = [b for b in sonuc.bulgular if b.kod == "KATMAN_BAGLAMI_BELIRSIZ"]
    assert bulgu and bulgu[0].detay["baglam"] == "MIMARI" and bulgu[0].detay["katman"] == ad


@pytest.mark.parametrize("ad", YAPISAL)
def test_en_profilinde_yapisal_duvar_secilir(ad):
    with yonetmelik.etkin("EN1998-1"):
        assert _katman_baglam(ad, _siniflandir(ad)) is None
        sonuc = katman_tani(_doc([ad]))
    assert ad in sonuc.katmanlar["PERDE"]


@pytest.mark.parametrize("ad", MIMARI + YAPISAL)
def test_tbdy_profilinde_davranis_aynidir(ad):
    # TBDY 2018 (default): the old token rule decides alone; the plural WALLS
    # and the Swedish/Spanish compound names stay EN-only.
    sonuc = katman_tani(_doc([ad]))
    eski_perde = ad not in ("S-Walls", "K-BETONGVÄGG", "MUROS-HA", "STRUCTURAL WALLS", "RC WALLS")
    assert (ad in sonuc.katmanlar["PERDE"]) is eski_perde
    assert not [b for b in sonuc.bulgular if b.kod == "KATMAN_BAGLAMI_BELIRSIZ"]


def test_kullanici_secimi_mimari_duvari_perde_yapabilir():
    with yonetmelik.etkin("EN1998-1"):
        sonuc = katman_tani(_doc(["A-WALL", "S-WALL"]), {"PERDE": ["A-WALL"]})
    assert sonuc.katmanlar["PERDE"] == ["A-WALL"]  # explicit choice is authoritative, S-WALL not added


def test_baska_kategoriler_etkilenmez():
    with yonetmelik.etkin("EN1998-1"):
        for ad in ("A-COLS", "BRICK COLUMN", "A-BEAM", "A-GRID"):
            kategoriler = _siniflandir(ad)
            assert "PERDE" not in kategoriler
            assert _katman_baglam(ad, kategoriler) is None or _katman_baglam(ad, kategoriler)[0] != "MIMARI"


@pytest.mark.parametrize("ad", ["WALLS", "Walls", "A-WALLS", "INNER WALLS"])
def test_en_profilinde_yapisal_isaretsiz_cogul_duvar_secilmez(ad):
    # A bare WALLS layer on a real sheet held architectural walls (lines, arcs,
    # door swings): the plural is a wall layer only when the name says structural.
    with yonetmelik.etkin("EN1998-1"):
        assert "PERDE" not in _siniflandir(ad)
        sonuc = katman_tani(_doc([ad]))
    assert ad not in sonuc.katmanlar["PERDE"]


@pytest.mark.parametrize("ad, kategori", [
    ("S-_COLN----_E", "KOLON"), ("S-_COLN----_T2", "KOLON"), ("S-_ANOTGRID_E", "AKS"), ("S-_ANOTGRID_E2", "AKS"),
])
def test_tekla_structural_designer_katmanlari_yalniz_en_profilinde(ad, kategori):
    # Tekla Structural Designer layer names (real general arrangement, public dataset §90).
    with yonetmelik.etkin("EN1998-1"):
        assert _siniflandir(ad) == [kategori]
    assert _siniflandir(ad) == []  # TBDY 2018: unchanged


def test_tsd_metin_katmani_otomatik_secilmez():
    doc = ezdxf.new("R2010")
    doc.layers.add("S-_COLN----_E")
    doc.layers.add("S-_COLN----_T2")
    msp = doc.modelspace()
    msp.add_lwpolyline([(0, 0), (400, 0), (400, 400), (0, 400)], close=True, dxfattribs={"layer": "S-_COLN----_E"})
    msp.add_text("C1", dxfattribs={"layer": "S-_COLN----_T2"})
    with yonetmelik.etkin("EN1998-1"):
        sonuc = katman_tani(doc)
    assert sonuc.katmanlar["KOLON"] == ["S-_COLN----_E"]
    assert "S-_COLN----_T2" in sonuc.tanimsiz  # text only: not a geometry layer


# Review findings (2026-12-20): the designator is read after an xref prefix,
# two-letter designators count, a structural word in the name wins over a
# designator or a two-meaning word.
@pytest.mark.parametrize("ad", ["ARCH|A-WALL", "ARCH-BASE$0$A-WALL", "$0$I-WALL", "AR-WALL", "AD-WALL",
                                "BLOCK WALL", "WALL LINING", "A-WALL-FINISH"])
def test_en_profilinde_xref_ve_iki_harfli_onek_mimari(ad):
    with yonetmelik.etkin("EN1998-1"):
        baglam = _katman_baglam(ad, _siniflandir(ad))
        sonuc = katman_tani(_doc([ad]))
    assert baglam is not None and baglam[0] == "MIMARI"
    assert ad not in sonuc.katmanlar["PERDE"]


@pytest.mark.parametrize("ad", ["L-SHAPED SHEAR WALL", "A_SHEARWALL", "A-PLAN$0$S-WALL", "L-GROUND$0$S-WALL",
                                "SHEAR WALL BLOCK A", "S-WALL BLOCK B", "BLOCK B-GA$0$S-WALL", "RC LINING WALL",
                                "S-WALL-LINING", "A-RC WALL"])
def test_en_profilinde_yapisal_sozcuk_onek_ve_iki_anlamli_sozcugu_ezer(ad):
    with yonetmelik.etkin("EN1998-1"):
        assert _katman_baglam(ad, _siniflandir(ad)) is None
        sonuc = katman_tani(_doc([ad]))
    assert ad in sonuc.katmanlar["PERDE"]


def test_malzeme_sozcugu_yapisal_sozcuge_ragmen_belirleyici():
    with yonetmelik.etkin("EN1998-1"):
        for ad in ("S-WALL-MASONRY", "STRUCTURAL BRICK WALL", "RC PARAPET WALL"):
            baglam = _katman_baglam(ad, _siniflandir(ad))
            assert baglam is not None and baglam[0] == "MIMARI", ad
