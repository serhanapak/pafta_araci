"""Old expansion against the new walker, one consumer at a time (docs section 84.4).

The walker is NOT connected. For each consumer the same random drawings go
through the existing code and through the walker's adapter. On input the
existing code supports, the two must agree; every known disagreement is a
separate, named test that states which side matches the construction.
"""
import math
import random

import ezdxf
import pytest

from pafta import bolge, cizim_kume, profil
from pafta import blok_gezgini as bg
from pafta.geometri import metin_wcs_noktasi


def _sirali(noktalar):
    """Points in an order that does not depend on the last bits of nearly equal coordinates."""
    return tuple(sorted(noktalar, key=lambda p: (round(p[0], 5), round(p[1], 5))))


def _imza(e):
    """What an entity draws, in WCS, independent of how OCS/extrusion encode it."""
    t = e.dxftype()
    if t == "LINE":
        return (t, _sirali([(e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y)]))
    if t == "LWPOLYLINE":
        ocs, z = e.ocs(), e.dxf.elevation
        return (t, _sirali(tuple(ocs.to_wcs((p[0], p[1], z)).xyz[:2]) for p in e.get_points("xy")), bool(e.closed))
    if t == "CIRCLE":
        c = e.ocs().to_wcs(e.dxf.center)
        return (t, ((c.x, c.y),), e.dxf.radius)
    if t == "TEXT":
        p = metin_wcs_noktasi(e)
        return (t, ((p.x, p.y),), e.dxf.text, e.dxf.height)
    if t == "HATCH":
        ocs, z = e.ocs(), e.dxf.elevation.z
        return (t, _sirali(tuple(ocs.to_wcs((v[0], v[1], z)).xyz[:2]) for yol in e.paths for v in yol.vertices))
    return (t,)


def _sayilar(deger):
    if isinstance(deger, (int, float)) and not isinstance(deger, bool):
        yield float(deger)
    elif isinstance(deger, tuple):
        for d in deger:
            yield from _sayilar(d)


def _ayni(a, b):
    if a[0] != b[0] or [x for x in a if isinstance(x, (str, bool))] != [x for x in b if isinstance(x, (str, bool))]:
        return False
    sa, sb = list(_sayilar(a[1:])), list(_sayilar(b[1:]))
    return len(sa) == len(sb) and all(abs(u - v) <= 1e-7 * max(1.0, abs(u), abs(v)) for u, v in zip(sa, sb))


def _esit(eski, yeni):
    """Greedy multiset equality of (signature, *exact fields)."""
    kalan = list(yeni)
    for x in eski:
        es = next((y for y in kalan if x[1:] == y[1:] and _ayni(x[0], y[0])), None)
        if es is None:
            return False
        kalan.remove(es)
    return not kalan


def _rastgele_cizim(rng, minsert_ust=False, derinlik=None, tekduze=True):
    """Nested blocks with mixed entities at the bottom; uniform scales unless stated."""
    doc = ezdxf.new()
    derinlik = derinlik or rng.randint(1, 3)
    b0 = doc.blocks.new("B0", base_point=(rng.uniform(-5, 5), rng.uniform(-5, 5), 0))
    kat = lambda: rng.choice(["0", "KOLON", "KIRIS"])  # noqa: E731
    b0.add_line((rng.uniform(-50, 50), rng.uniform(-50, 50)), (rng.uniform(-50, 50), rng.uniform(-50, 50)), dxfattribs={"layer": kat()})
    x, y, s = rng.uniform(-40, 40), rng.uniform(-40, 40), rng.uniform(5, 30)
    b0.add_lwpolyline([(x, y), (x + s, y), (x + s, y + s), (x, y + s)], close=True, dxfattribs={"layer": kat()})
    b0.add_circle((rng.uniform(-40, 40), rng.uniform(-40, 40)), rng.uniform(2, 9), dxfattribs={"layer": kat()})
    b0.add_text("S%d 30/60" % rng.randint(1, 99), dxfattribs={"insert": (rng.uniform(-40, 40), rng.uniform(-40, 40)), "height": 5, "layer": kat()})
    h = b0.add_hatch(dxfattribs={"layer": kat()})
    hx, hy = rng.uniform(-40, 40), rng.uniform(-40, 40)
    h.paths.add_polyline_path([(hx, hy), (hx + 8, hy), (hx + 8, hy + 6), (hx, hy + 6)], is_closed=True)

    def ozellik():
        s = rng.choice([0.5, 1.0, 2.0, 10.0])
        d = {"xscale": s * rng.choice([1, -1]), "yscale": (s if tekduze else s * 3.0) * rng.choice([1, -1]), "zscale": s,
             "rotation": rng.choice([0.0, 90.0, rng.uniform(0, 360)]), "layer": rng.choice(["0", "DIS", "KOLON"])}
        if rng.random() < 0.2:
            d["extrusion"] = (0, 0, -1)
        return d
    for i in range(1, derinlik):
        doc.blocks.new(f"B{i}", base_point=(rng.uniform(-5, 5), 0, 0)).add_blockref(
            f"B{i - 1}", (rng.uniform(-200, 200), rng.uniform(-200, 200)), dxfattribs=ozellik())
    ust = ozellik()
    if minsert_ust:
        ust.update(row_count=2, column_count=3, row_spacing=400.0, column_spacing=700.0)
    ref = doc.modelspace().add_blockref(f"B{derinlik - 1}", (rng.uniform(-500, 500), rng.uniform(-500, 500)), dxfattribs=ust)
    return doc, ref


def _eski_bolge(ref):
    cikti = []
    for hucre in (ref.multi_insert() if ref.mcount > 1 else [ref]):
        yapraklar = []
        bolge._yapraklari_ac(hucre, str(ref.dxf.layer), (), False, (str(ref.dxf.name),), yapraklar,
                             lambda e, n: None, lambda e, n, z=None: None)
        cikti += [(_imza(y), k, bool(nu)) for y, k, _z, nu in yapraklar]
    return cikti


# ---- consumer 1: region builder leaves -------------------------------------------------

@pytest.mark.parametrize("minsert_ust", [False, True])
def test_bolge_yapraklari_desteklenen_girdide_ayni(minsert_ust):
    rng = random.Random(84001 + minsert_ust)
    for _ in range(150):
        doc, ref = _rastgele_cizim(rng, minsert_ust)
        yeni = [(_imza(n), k, bool(nu)) for n, k, _z, nu in bg.bolge_bicimi(ref)[0]]
        assert _esit(_eski_bolge(ref), yeni)


def test_bolge_zincir_kimligi_ayni():
    """The nested chain below the top reference names the same INSERT handles in both."""
    rng = random.Random(84002)
    for _ in range(60):
        doc, ref = _rastgele_cizim(rng, derinlik=3)
        eski = []
        bolge._yapraklari_ac(ref, str(ref.dxf.layer), (), False, (str(ref.dxf.name),), eski,
                             lambda e, n: None, lambda e, n, z=None: None)
        yeni = bg.bolge_bicimi(ref)[0]
        assert {tuple(z) for _e, _k, z, _n in eski} == {tuple(z) for _e, _k, z, _n in yeni}
        assert all(len(z) == 2 for _e, _k, z, _n in yeni)


# ---- consumer 2: source inventory (CONNECTED 2026-12-11: old reader kept for comparison) ----

def _envanter(okuyucu, doc):
    return [(_imza(r[0]), r[1], r[2], tuple(r[3]), r[4]) for r in okuyucu(doc) if r[0].dxftype() != "INSERT"]


def test_envanter_eski_ve_yeni_okuyucu_tekduze_olcekte_ayni():
    """Nested blocks, oblique rotations, mirrors, layer inheritance; half with a top-level MINSERT."""
    rng = random.Random(84003)
    for _ in range(200):
        doc, ref = _rastgele_cizim(rng, minsert_ust=rng.random() < 0.5)
        assert _esit(_envanter(profil._entity_occurrences_eski, doc), _envanter(profil._entity_occurrences, doc))
        kaplar = lambda f: sorted((r[2], tuple(r[3])) for r in f(doc) if r[4] == "INSERT_CONTAINER")  # noqa: E731
        assert kaplar(profil._entity_occurrences_eski) == kaplar(profil._entity_occurrences)


def test_envanter_esit_olmayan_olcekte_tek_seviyede_ayni():
    """One level under a non-uniform scale (ezdxf is exact there): same geometry, same identity."""
    rng = random.Random(84013)
    for _ in range(100):
        doc, _ref = _rastgele_cizim(rng, derinlik=1, tekduze=False)
        yeni = [x for x in _envanter(profil._entity_occurrences, doc) if x[0][0] != "ELLIPSE"]
        eski = [x for x in _envanter(profil._entity_occurrences_eski, doc) if x[0][0] != "ELLIPSE"]
        assert _esit(eski, yeni)
        say = lambda f: sum(1 for r in f(doc) if r[0].dxftype() == "ELLIPSE")  # noqa: E731
        assert say(profil._entity_occurrences) == say(profil._entity_occurrences_eski) == 1   # the circle


def test_envanter_esit_olmayan_olcekte_ic_ice_blokta_yalniz_yeni_okuyucu_dogru():
    """Known difference: a rotated child under a non-uniform parent (the old reader inherits ezdxf's wrong INSERT)."""
    doc = ezdxf.new()
    doc.blocks.new("B").add_line((0, 0), (1, 0))
    doc.blocks.new("A").add_blockref("B", (0, 0), dxfattribs={"rotation": 30})
    doc.modelspace().add_blockref("A", (0, 0), dxfattribs={"xscale": 2, "yscale": 1})
    uc = lambda f: next((round(r[0].dxf.end.x, 6), round(r[0].dxf.end.y, 6)) for r in f(doc) if r[0].dxftype() == "LINE")  # noqa: E731
    assert uc(profil._entity_occurrences) == (round(2 * math.cos(math.radians(30)), 6), 0.5)
    assert uc(profil._entity_occurrences_eski) != uc(profil._entity_occurrences)


def test_envanter_dizi_hucreleri_ayri_kimlik_tasir_dizisiz_kayit_ayni_kalir():
    doc = ezdxf.new()
    doc.blocks.new("B").add_line((0, 0), (7, 0), dxfattribs={"layer": "KIRIS"})
    doc.modelspace().add_blockref("B", (0, 0), dxfattribs={"column_count": 3, "column_spacing": 50, "row_count": 1})
    doc.modelspace().add_blockref("B", (0, 900))
    kayitlar = [r for r in profil._entity_occurrences(doc) if r[0].dxftype() == "LINE"]
    assert sorted(tuple(r[5].get("placement_chain", ())) for r in kayitlar) == [(), ("r1:c1",), ("r1:c2",), ("r1:c3",)]
    assert len({(r[2], tuple(r[3])) for r in kayitlar}) == 2          # handle + chain alone: as before


def test_envanter_ic_ice_dizide_hucre_zinciri():
    doc = ezdxf.new()
    doc.blocks.new("B").add_line((0, 0), (1, 0))
    doc.blocks.new("A").add_blockref("B", (0, 0), dxfattribs={"column_count": 2, "column_spacing": 10, "row_count": 1})
    doc.modelspace().add_blockref("A", (0, 0), dxfattribs={"xscale": 2, "yscale": 2, "zscale": 2})
    kayitlar = [r for r in profil._entity_occurrences(doc) if r[0].dxftype() == "LINE"]
    assert sorted((r[0].dxf.start.x, tuple(r[5]["placement_chain"])) for r in kayitlar) == [(0.0, (None, "r1:c1")), (20.0, (None, "r1:c2"))]


def test_envanter_kirpilmis_referansin_cocuklari_kirpma_sinifi_tasir():
    from ezdxf.xclip import XClip
    doc = ezdxf.new()
    b = doc.blocks.new("B")
    b.add_line((0, 0), (10, 0))
    b.add_line((90, 0), (110, 0))
    b.add_line((500, 0), (510, 0))
    doc.blocks.new("DIS").add_blockref("B", (0, 0))
    XClip(doc.modelspace().add_blockref("B", (0, 0))).set_block_clipping_path([(-10, -10), (100, 100)])
    XClip(doc.blocks.get("DIS").query("INSERT").first).set_block_clipping_path([(-10, -10), (100, 100)])
    doc.modelspace().add_blockref("DIS", (0, 1000), dxfattribs={"xscale": 2, "yscale": 2, "zscale": 2})   # nested clip
    doc.modelspace().add_blockref("B", (0, 5000))                                                           # no clip
    siniflar = sorted((round(r[0].dxf.start.y), round(r[0].dxf.start.x), r[5].get("clip_state"))
                      for r in profil._entity_occurrences(doc) if r[0].dxftype() == "LINE")
    assert siniflar == [(0, 0, "ICERIDE"), (0, 90, "KISMEN"), (0, 500, "DISARIDA"),
                        (1000, 0, "ICERIDE"), (1000, 180, "KISMEN"), (1000, 1000, "DISARIDA"),
                        (5000, 0, None), (5000, 90, None), (5000, 500, None)]


def test_envanterde_derinlik_on_seviyede_okunur():
    doc = ezdxf.new()
    doc.blocks.new("B0").add_line((0, 0), (7, 0))
    for i in range(1, 10):
        doc.blocks.new(f"B{i}").add_blockref(f"B{i - 1}", (0, 0))
    doc.modelspace().add_blockref("B9", (0, 0))
    assert sum(1 for r in profil._entity_occurrences(doc) if r[0].dxftype() == "LINE") == 1


# ---- consumer 3: cluster ink -------------------------------------------------------------

def _parcalar(duz):
    return [((duz[i], duz[i + 1], duz[i + 2], duz[i + 3]),) for i in range(0, len(duz), 4)]


def _parca_esit(eski, yeni):
    kalan = list(yeni)
    for (a,) in eski:
        es = next((y for y in kalan if all(abs(u - v) <= 1e-7 * max(1.0, abs(u), abs(v)) for u, v in zip(a, y[0]))), None)
        if es is None:
            return False
        kalan.remove(es)
    return not kalan


def test_kume_murekkebi_desteklenen_girdide_ayni():
    """Depth <= 3 (the ink reader's limit is 4); half of the drawings hold a top-level MINSERT."""
    rng = random.Random(84004)
    for _ in range(150):
        doc, _ref = _rastgele_cizim(rng, minsert_ust=rng.random() < 0.5)
        assert _parca_esit(_parcalar(cizim_kume.cizim_parcalari(doc)), _parcalar(bg.kume_murekkebi(doc)))


def test_kume_murekkebi_coklu_yerlesimde_ikisi_de_tam():
    """The ink reader took the first cell only until 2026-12-11."""
    doc = ezdxf.new()
    doc.blocks.new("B").add_lwpolyline([(0, 0), (30, 0), (30, 30), (0, 30)], close=True)
    doc.modelspace().add_blockref("B", (0, 0), dxfattribs={"column_count": 3, "column_spacing": 500, "row_count": 1})
    eski, yeni = cizim_kume.cizim_parcalari(doc), bg.kume_murekkebi(doc)
    assert max(eski[0::4] + eski[2::4]) == 1030.0 == max(yeni[0::4] + yeni[2::4]) and len(yeni) == len(eski)


def test_kume_murekkebi_ic_ice_dizi_ust_blokla_olceklenir():
    """A 1x3 array (spacing 10) inside a block inserted at scale 2: ink reaches x = 40 + 2."""
    doc = ezdxf.new()
    doc.blocks.new("B").add_line((0, 0), (1, 0))
    doc.blocks.new("A").add_blockref("B", (0, 0), dxfattribs={"column_count": 3, "column_spacing": 10, "row_count": 1})
    doc.modelspace().add_blockref("A", (0, 0), dxfattribs={"xscale": 2, "yscale": 2, "zscale": 2})
    eski, yeni = cizim_kume.cizim_parcalari(doc), bg.kume_murekkebi(doc)
    assert sorted(eski[0::4]) == [0.0, 20.0, 40.0] == sorted(yeni[0::4]) and max(eski[2::4]) == 42.0


# ---- consumer 4: container decision ------------------------------------------------------

def _eski_ayak_izi(ref, kolon=("KOLON",)):
    yapraklar = []
    bolge._yapraklari_ac(ref, str(ref.dxf.layer), (), False, (str(ref.dxf.name),), yapraklar,
                         lambda e, n: None, lambda e, n, z=None: None)
    return bolge._kolon_ayak_izi_sayisi([y for y, k, _z, _n in yapraklar if k.upper() in kolon])


def test_tasiyici_karari_coklu_yerlesim_yoksa_ayni():
    rng = random.Random(84005)
    for _ in range(150):
        doc, ref = _rastgele_cizim(rng)
        assert _eski_ayak_izi(ref) == bg.tasiyici_ayak_izleri(ref, ["KOLON"])


def test_tasiyici_karari_coklu_yerlesimde_yalniz_yeni_gezgin_tum_hucreleri_gorur():
    doc = ezdxf.new()
    doc.blocks.new("B").add_lwpolyline([(0, 0), (30, 0), (30, 30), (0, 30)], close=True, dxfattribs={"layer": "KOLON"})
    ref = doc.modelspace().add_blockref("B", (0, 0), dxfattribs={"layer": "KOLON", "column_count": 3, "column_spacing": 500, "row_count": 1})
    assert _eski_ayak_izi(ref) == 1 and bg.tasiyici_ayak_izleri(ref, ["KOLON"]) == 3
    # B4 fixed (Codex audit): the container test now counts every cell, like the region builder.
    assert bolge.tasiyici_insert_var_mi(doc, ["KOLON"]) is True


# ---- limits ------------------------------------------------------------------------------

def test_yaprak_butcesi_asilinca_bildirilir():
    doc = ezdxf.new()
    b = doc.blocks.new("B")
    for i in range(10):
        b.add_line((i, 0), (i, 1))
    doc.modelspace().add_blockref("B", (0, 0), dxfattribs={"column_count": 50, "column_spacing": 20, "row_count": 1})
    olaylar = list(bg.modelspace_yapraklari(doc, bg.Politika(azami_yaprak=120)))
    assert sum(isinstance(o, bg.Yaprak) for o in olaylar) == 120
    assert isinstance(olaylar[-1], bg.Atlanan) and olaylar[-1].neden == "butce_asildi"
    assert sum(isinstance(o, bg.Yaprak) for o in bg.modelspace_yapraklari(doc)) == 500
