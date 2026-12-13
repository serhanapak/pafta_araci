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


def test_unit_stop_releases_shared_geometry_and_private_conversion(tmp_path, monkeypatch):
    """The stopped analysis object is unreachable for the caller: it must release its own resources."""
    import ezdxf
    import pytest
    import pafta.geometri as geo_mod
    from pafta.birim import BirimBelirsizHatasi
    from pafta.kat import KatPaftasi

    doc = ezdxf.new(); doc.header['$INSUNITS'] = 4
    for i in range(5):
        x = i * 1000
        doc.modelspace().add_lwpolyline([(x, 0), (x + 300, 0), (x + 300, 300), (x, 300)], close=True,
                                        dxfattribs={'layer': 'KOLON'})
    source = tmp_path / 'birim.dxf'; doc.saveas(source)
    olaylar = []
    asil_kapat = geo_mod.kaynak_geometrisini_kapat
    monkeypatch.setattr(geo_mod, "kaynak_geometrisini_kapat",
                        lambda d: (olaylar.append(("geo", geo_mod.kaynak_geometrisi(d) is not None)), asil_kapat(d))[1])
    asil_close = KatPaftasi.close
    monkeypatch.setattr(KatPaftasi, "close", lambda self: (olaylar.append(("close",)), asil_close(self))[1])
    with pytest.raises(BirimBelirsizHatasi) as bilgi:
        KatPaftasi(source, analiz_bolgesi=(-1, -1, 400, 400))
    assert ("geo", True) in olaylar or ("geo", False) in olaylar
    assert ("close",) in olaylar
    assert bilgi.value.birim_sonucu is not None      # the evidence for the caller is kept


def _referansli_cizim(n=30):
    doc = ezdxf.new("R2010")
    b = doc.blocks.new("K")
    b.add_lwpolyline([(0, 0), (40, 0), (40, 60), (0, 60)], close=True, dxfattribs={"layer": "KOLON"})
    b.add_line((0, 0), (40, 60))
    ic = doc.blocks.new("IC")
    ic.add_blockref("K", (100, 0), dxfattribs={"rotation": 90})
    msp = doc.modelspace()
    for i in range(n):
        msp.add_blockref("K" if i % 2 else "IC", (i * 500.0, (i % 3) * 700.0), dxfattribs={"xscale": 1 + i % 2})
    msp.add_text("S101 40/60", dxfattribs={"insert": (0, -100), "height": 20})
    return doc


def test_tum_pafta_gecisleri_tabloya_yazmaz_ama_sonuclari_ayni():
    """Whole-sheet passes (cluster ink, profile inventory) read the table but never fill it (2026-12-13):
    storing them kept every expanded child of the sheet until the analysis ended (G04: ~240 MB)."""
    from pafta.cizim_kume import cizim_parcalari
    from pafta.profil import _entity_occurrences

    def gozlem(doc):
        return [(e.dxftype(), katman, handle, zincir, tur) for e, katman, handle, zincir, tur, _ek
                in _entity_occurrences(doc)]
    yalin = _referansli_cizim()
    beklenen_parca, beklenen_gozlem = list(cizim_parcalari(yalin)), gozlem(yalin)
    doc = _referansli_cizim()
    kaynak_geometrisini_ac(doc)
    geo = kaynak_geometrisi(doc)
    assert list(cizim_parcalari(doc)) == beklenen_parca
    assert gozlem(doc) == beklenen_gozlem
    assert geo.gezgin == {} and geo.canli == set()
    # an expansion stored by the region builder is replayed by them, not expanded again
    from pafta import blok_gezgini as bg
    ref = next(iter(doc.modelspace().query("INSERT")))
    tutulan = bg.ortak_olaylar(ref, geo)
    assert bg.ortak_olaylar(ref, geo, kaydet=False) is tutulan
    assert list(cizim_parcalari(doc)) == beklenen_parca and gozlem(doc) == beklenen_gozlem
    assert set(geo.gezgin) == {id(ref)}
