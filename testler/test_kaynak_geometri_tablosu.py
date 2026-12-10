"""The shared source-geometry table replays ezdxf's own block expansion and boxes (docs §79)."""
import ezdxf
from ezdxf import bbox

from pafta.geometri import (blok_olaylari, kaynak_geometrisi, kaynak_geometrisini_ac, ortak_sinir_kutusu)


def _cizim():
    doc = ezdxf.new("R2010")
    ic = doc.blocks.new("IC")
    ic.add_line((0, 0), (10, 5))
    ic.add_circle((3, 3), 2)
    dis = doc.blocks.new("DIS")
    dis.add_text("S1 30/60", dxfattribs={"insert": (2, 2), "height": 3})
    dis.add_blockref("IC", (20, 0), dxfattribs={"rotation": 30})
    dis.add_lwpolyline([(0, 0), (40, 0), (40, 60)], close=True)
    msp = doc.modelspace()
    msp.add_blockref("DIS", (500, 500), dxfattribs={"xscale": 2, "yscale": -1, "rotation": 45})
    msp.add_arc((0, 0), 30, 10, 200)
    return doc


def _iz(entities):
    return [(e.dxftype(), e.dxf.layer, tuple(round(v, 9) for v in bbox.extents([e], fast=True).extmin)) for e in entities]


def test_without_a_table_ezdxf_is_used_directly():
    doc = _cizim()
    ref = doc.modelspace().query("INSERT").first
    assert kaynak_geometrisi(doc) is None
    assert _iz(blok_olaylari(ref, None)) == _iz(ref.virtual_entities())


def test_expansion_is_done_once_and_children_are_shared():
    doc = _cizim()
    kaynak_geometrisini_ac(doc)
    geo = kaynak_geometrisi(doc)
    ref = doc.modelspace().query("INSERT").first
    ilk = list(blok_olaylari(ref, geo))
    assert _iz(ilk) == _iz(ref.virtual_entities())
    assert all(a is b for a, b in zip(ilk, blok_olaylari(ref, geo)))
    ic = next(e for e in ilk if e.dxftype() == "INSERT")       # nested: shared because the table holds it
    assert all(a is b for a, b in zip(list(blok_olaylari(ic, geo)), blok_olaylari(ic, geo)))
    for e in ilk:
        k = ortak_sinir_kutusu(e, geo)
        assert ortak_sinir_kutusu(e, geo) is k
        assert (k.has_data, tuple(k.extmin), tuple(k.extmax)) == (lambda b: (b.has_data, tuple(b.extmin), tuple(b.extmax)))(bbox.extents([e], fast=True))


def test_a_virtual_reference_the_table_does_not_hold_is_never_stored():
    doc = _cizim()
    kaynak_geometrisini_ac(doc)
    geo = kaynak_geometrisi(doc)
    ref = doc.modelspace().query("INSERT").first
    serbest = next(e for e in ref.virtual_entities() if e.dxftype() == "INSERT")   # not from the table
    list(blok_olaylari(serbest, geo))
    ortak_sinir_kutusu(serbest, geo)
    assert not geo.blok and not geo.kutu


def test_skipped_entities_are_reported_in_place_on_every_replay():
    class Sahte:
        is_virtual = False

        def virtual_entities(self, skipped_entity_callback=None):
            yield "a"
            skipped_entity_callback("x", "neden")
            yield "b"

    from pafta.geometri import KaynakGeometri
    geo, ref = KaynakGeometri(), Sahte()
    for _ in range(2):
        olay = []
        for c in blok_olaylari(ref, geo, lambda e, n: olay.append(("atlandi", e, n))):
            olay.append(("cocuk", c))
        assert olay == [("cocuk", "a"), ("atlandi", "x", "neden"), ("cocuk", "b")]
