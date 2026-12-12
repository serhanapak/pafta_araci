"""Module-level caches must not keep an analysed drawing alive (found on a real sheet, 2026-12-11:
two documents per analysis stayed in memory through the block content box cache)."""
import gc
import weakref

import ezdxf

from pafta import bolge, donusum


def _cizim():
    doc = ezdxf.new()
    b = doc.blocks.new("B")
    b.add_line((0, 0), (10, 5))
    b.add_attdef("AD", (0, 0), "S1").is_const = True
    doc.modelspace().add_blockref("B", (100, 100))
    return doc


def test_blok_kutusu_ve_sabit_etiket_onbellegi_cizimi_canli_tutmaz():
    doc = _cizim()
    ref = doc.modelspace().query("INSERT").first
    assert donusum.referans_gecerli(ref)                       # fills the box cache outside an analysis block
    assert donusum.blok_icerik_kutusu(ref.block()) == (0.0, 0.0, 10.0, 5.0)
    assert donusum.blok_icerik_kutusu(ref.block()) == (0.0, 0.0, 10.0, 5.0)   # second read: from the cache
    assert len(bolge._sabit_etiket_tanimlari(ref)) == 1
    zayif = weakref.ref(doc)
    del doc, ref
    gc.collect()
    assert zayif() is None


def test_analiz_blogu_icindeki_onbellek_blok_bitince_bosalir():
    from pafta.onbellek import analiz_baglami
    doc = _cizim()
    zayif = weakref.ref(doc)
    with analiz_baglami():
        ref = doc.modelspace().query("INSERT").first
        assert donusum.referans_gecerli(ref)
        assert len(bolge._sabit_etiket_tanimlari(ref)) == 1
        del ref
    del doc
    gc.collect()
    assert zayif() is None
