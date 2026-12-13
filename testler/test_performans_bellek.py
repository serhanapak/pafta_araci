"""Speed and memory changes of the GUI path keep the engine's results (2026-12-13).

* The viewer's document is read without other applications' XDATA
  (``pafta.dxf_onfiltre.dxf_oku``); ids ezdxf interprets and SCA's own marks stay.
* A region analysis on the GUI's shared document opens the shared source
  geometry table for that analysis only (``KatPaftasi.close`` drops it).
* With ``profil_aks_asamasinda`` the region profile is built once, by the
  axis pass, instead of by both passes.
"""
import dataclasses
import json

import ezdxf
import pytest

from pafta.dxf_onfiltre import dxf_oku, dxf_oku_ayiklayarak
from pafta.geometri import KAYNAK_GEOMETRI_ADI, KaynakGeometri
from pafta.isaret import APPID_VARSAYILAN
from pafta.kat import KatPaftasi


def _xdata_cizimi(path):
    doc = ezdxf.new("R2010")
    for appid in ("STA4CAD APP2", "ACAD", "ACADANNOTATIVE", APPID_VARSAYILAN, "OTHER"):
        if appid not in doc.appids:
            doc.appids.new(appid)
    msp = doc.modelspace()
    line = msp.add_line((0, 0), (10, 0), dxfattribs={"layer": "A"})
    line.set_xdata("STA4CAD APP2", [(1000, "eleman"), (1070, 7), (1040, 1.5)])
    line.set_xdata("ACAD", [(1000, "keep")])
    line.set_xdata(APPID_VARSAYILAN, [(1000, "SCA_ISARET")])
    circle = msp.add_circle((5, 5), 2, dxfattribs={"layer": "B"})
    circle.set_xdata("OTHER", [(1000, "x"), (1002, "{"), (1000, "y"), (1002, "}")])
    circle.set_xdata("AcadAnnotative", [(1000, "AnnotativeData"), (1070, 1)])
    block = doc.blocks.new("BLK")
    inner = block.add_line((0, 0), (1, 1))
    inner.set_xdata("STA4CAD APP2", [(1000, "blok")])
    msp.add_blockref("BLK", (20, 20))
    layer = doc.layers.add("A")
    layer.set_xdata("STA4CAD APP2", [(1000, "katman")])   # TABLES: not filtered
    doc.saveas(path)


def _geometri(doc):
    out = []
    for e in doc.modelspace():
        out.append((e.dxftype(), e.dxf.handle, e.dxf.layer,
                    json.dumps({k: str(v) for k, v in e.dxf.all_existing_dxf_attribs().items()}, sort_keys=True)))
    return out


def test_yabanci_xdata_atlanir_korunanlar_kalir(tmp_path):
    src = tmp_path / "x.dxf"
    _xdata_cizimi(src)
    full = ezdxf.readfile(src)
    lean = dxf_oku(src, yabanci_xdata_atla=True)
    assert _geometri(lean) == _geometri(full)
    assert len(lean.entitydb) == len(full.entitydb)
    line, circle = list(lean.modelspace())[:2]
    assert not line.has_xdata("STA4CAD APP2")
    assert line.get_xdata("ACAD") == full.modelspace()[0].get_xdata("ACAD")
    assert line.get_xdata(APPID_VARSAYILAN) == full.modelspace()[0].get_xdata(APPID_VARSAYILAN)
    assert not circle.has_xdata("OTHER")
    assert circle.has_xdata("AcadAnnotative")
    assert not next(iter(lean.blocks.get("BLK"))).has_xdata("STA4CAD APP2")
    assert lean.layers.get("A").has_xdata("STA4CAD APP2")        # table entries keep theirs
    assert lean._sca_atlanan_xdata == {"STA4CAD APP2": 2, "OTHER": 1}
    # Without the option the reader is ezdxf's own and nothing is dropped.
    plain = dxf_oku(src)
    assert plain.modelspace()[0].has_xdata("STA4CAD APP2")
    assert not hasattr(plain, "_sca_atlanan_xdata")


def test_ayiklayarak_okuma_xdata_secenegi(tmp_path):
    src = tmp_path / "x.dxf"
    _xdata_cizimi(src)
    doc, _ozet = dxf_oku_ayiklayarak(src, tmp_path, yabanci_xdata_atla=True)
    assert not doc.modelspace()[0].has_xdata("STA4CAD APP2")
    doc2, _ozet = dxf_oku_ayiklayarak(src, tmp_path)
    assert doc2.modelspace()[0].has_xdata("STA4CAD APP2")


def _plan(path, xdata=False):
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 5
    for name in ("KOLON", "KIRIS", "NOT"):
        doc.layers.add(name)
    if xdata:
        doc.appids.new("STA4CAD APP2")
    msp = doc.modelspace()
    for x in (0, 500, 1000):
        for y in (0, 400):
            p = msp.add_lwpolyline([(x, y), (x + 30, y), (x + 30, y + 50), (x, y + 50)],
                                   close=True, dxfattribs={"layer": "KOLON"})
            if xdata:
                p.set_xdata("STA4CAD APP2", [(1000, "kolon"), (1070, 3)])
    for y in (10, 40):
        line = msp.add_line((30, y), (500, y), dxfattribs={"layer": "KIRIS"})
        if xdata:
            line.set_xdata("STA4CAD APP2", [(1000, "kiris")])
    msp.add_text("K101 30/50", dxfattribs={"layer": "KIRIS", "insert": (200, 60), "height": 10})
    # A section title inside the region: the profile's mixed-context warning.
    msp.add_text("A-A KESITI", dxfattribs={"layer": "NOT", "insert": (600, 200), "height": 10})
    doc.saveas(path)


def _rapor(report):
    data = dataclasses.asdict(report)
    for key in list(data):
        if "sure" in key or "bellek" in key or key in ("dosya_adi", "cikis_dosyasi"):
            data.pop(key)
    return data


SECIM = {"KOLON": ["KOLON"], "KIRIS": ["KIRIS"], "PERDE": [], "AKS": []}
BOLGE = (-100.0, -100.0, 1200.0, 600.0)


def _iki_gecis(src, tmp_path, doc, **ek):
    with KatPaftasi(src, birim_zorla="cm", secimler=SECIM, analiz_bolgesi=BOLGE,
                    kaynak_belge=doc, **ek) as sheet:
        sheet.temizle(tmp_path / "out.dxf")
        report = sheet.aks_uret(tmp_path / "aks.dxf")
    return report


def test_xdatasiz_okunan_belge_ayni_rapor(tmp_path):
    src = tmp_path / "plan.dxf"
    _plan(src, xdata=True)
    full = _rapor(_iki_gecis(src, tmp_path, ezdxf.readfile(src)))
    lean = _rapor(_iki_gecis(src, tmp_path, dxf_oku(src, yabanci_xdata_atla=True)))
    assert lean == full


def test_paylasilan_belgede_geometri_tablosu_analizle_kapanir(tmp_path):
    src = tmp_path / "plan.dxf"
    _plan(src)
    shared = ezdxf.readfile(src)
    seen = []
    import pafta.bolge as bolge_mod
    real = bolge_mod.bolge_belgesi_olustur

    def spy(doc, *a, **k):
        seen.append(getattr(doc, KAYNAK_GEOMETRI_ADI, None))
        return real(doc, *a, **k)

    from unittest import mock
    with mock.patch("pafta.kat.bolge_belgesi_olustur", spy):
        _iki_gecis(src, tmp_path, shared)
    assert isinstance(seen[0], KaynakGeometri)               # open during the analysis
    assert getattr(shared, KAYNAK_GEOMETRI_ADI, None) is None    # dropped afterwards
    # A table left behind by an aborted analysis is never reused.
    stale = KaynakGeometri()
    setattr(shared, KAYNAK_GEOMETRI_ADI, stale)
    seen.clear()
    with mock.patch("pafta.kat.bolge_belgesi_olustur", spy):
        _iki_gecis(src, tmp_path, shared)
    assert seen[0] is not stale
    assert getattr(shared, KAYNAK_GEOMETRI_ADI, None) is None


def test_paylasilan_belgede_tablo_birim_durmasinda_da_kapanir(tmp_path):
    src = tmp_path / "plan.dxf"
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 0
    doc.modelspace().add_line((0, 0), (1, 1))
    doc.saveas(src)
    shared = ezdxf.readfile(src)
    with pytest.raises(Exception):
        with KatPaftasi(src, analiz_bolgesi=(-10, -10, 10, 10), kaynak_belge=shared) as sheet:
            sheet.temizle(tmp_path / "o.dxf")
    import gc
    gc.collect()
    assert getattr(shared, KAYNAK_GEOMETRI_ADI, None) is None


def test_profil_aks_asamasinda_bir_kez_kurulur(tmp_path):
    src = tmp_path / "plan.dxf"
    _plan(src)
    once = _iki_gecis(src, tmp_path, ezdxf.readfile(src))
    deferred = _iki_gecis(src, tmp_path, ezdxf.readfile(src), profil_aks_asamasinda=True)
    kod = "BOLGE_KARISIK_CIZIM_BAGLAMI"
    # Built by both passes, the warning was appended twice; built once, once.
    assert [b.kod for b in once.bulgular].count(kod) == 2
    assert [b.kod for b in deferred.bulgular].count(kod) == 1
    a, b = _rapor(once), _rapor(deferred)
    assert a["bolgesel_cizim_profili"] == b["bolgesel_cizim_profili"]
    assert a["manuel_inceleme_kuyrugu"] == b["manuel_inceleme_kuyrugu"]
    for key in a:
        if key not in ("bulgular", "bulgu_ozeti", "kategori_ozeti"):
            assert a[key] == b[key], key
    # Every other finding is the same, in the same order.
    rest = lambda r: [json.dumps(dataclasses.asdict(x), sort_keys=True, default=str)
                      for x in r.bulgular if x.kod != kod]
    assert rest(once) == rest(deferred)


def test_profil_aks_asamasinda_tek_gecis_profil_uretmez(tmp_path):
    """Only temizle (no axis pass): the option leaves the profile to aks_uret."""
    src = tmp_path / "plan.dxf"
    _plan(src)
    with KatPaftasi(src, birim_zorla="cm", secimler=SECIM, analiz_bolgesi=BOLGE,
                    kaynak_belge=ezdxf.readfile(src), profil_aks_asamasinda=True) as sheet:
        report = sheet.temizle(tmp_path / "out.dxf")
    assert report.bolgesel_cizim_profili is None


def test_belge_kalici_sonuc_yalniz_salt_okunur_belgede():
    from pafta.onbellek import belge_kalici_sonuc, salt_okunur_isaretle
    doc = ezdxf.new()
    doc.modelspace().add_line((0, 0), (1, 0))
    calls = []

    def uret(d):
        calls.append(1)
        return {"liste": [len(d.modelspace())]}

    belge_kalici_sonuc(doc, "a", uret)
    belge_kalici_sonuc(doc, "a", uret)
    assert len(calls) == 2                      # not marked: computed every time
    salt_okunur_isaretle(doc)
    first = belge_kalici_sonuc(doc, "a", uret)
    first["liste"].append("caller change")
    second = belge_kalici_sonuc(doc, "a", uret)
    assert len(calls) == 3 and second == {"liste": [1]}   # once, and every caller gets a copy
    doc.modelspace().add_line((0, 1), (1, 1))
    assert belge_kalici_sonuc(doc, "a", uret) == {"liste": [2]} and len(calls) == 4


def test_salt_okunur_belgede_tekrarlanan_analiz_ayni_rapor(tmp_path):
    from pafta.onbellek import salt_okunur_isaretle
    src = tmp_path / "plan.dxf"
    _plan(src)
    plain = _rapor(_iki_gecis(src, tmp_path, ezdxf.readfile(src), profil_aks_asamasinda=True))
    shared = ezdxf.readfile(src)
    salt_okunur_isaretle(shared)
    for _ in range(3):
        again = _rapor(_iki_gecis(src, tmp_path, shared, profil_aks_asamasinda=True))
        assert again == plain


def test_tembel_yazitipi_ayni_metin_kutusu():
    """Fonts opened with lazy=True give the same text extents as full reading."""
    from ezdxf import bbox
    from ezdxf.fonts import fonts, font_manager
    from fontTools.ttLib import TTFont
    from pafta.yazitipi import tembel_yazitipi_yukle

    assert tembel_yazitipi_yukle() is True and tembel_yazitipi_yukle() is True
    lazy_factory = font_manager.TTFont
    assert getattr(lazy_factory, "_sca_tembel", False)

    def kutular():
        doc = ezdxf.new()
        doc.styles.add("ARIALX", font="arial.ttf")
        msp = doc.modelspace()
        out = []
        for i, text in enumerate(("K101 30/50", "ÇĞİÖŞÜ çğıöşü", "Ab-12 x 3,5", "W" * 20)):
            e = msp.add_text(text, dxfattribs={"style": "ARIALX", "height": 2.5 + i, "rotation": 15 * i})
            box = bbox.extents([e], fast=False)
            out.append((tuple(box.extmin), tuple(box.extmax)))
        m = msp.add_mtext("KOLON S1\\P40/60", dxfattribs={"style": "ARIALX", "char_height": 3})
        box = bbox.extents([m], fast=False)
        out.append((tuple(box.extmin), tuple(box.extmax)))
        return out

    def temizle():
        # Both ezdxf caches: loaded TTFont objects and per-font glyph renderers.
        fonts.font_manager._loaded_ttf_fonts.clear()
        fonts._CachedFont._glyph_caches.clear()

    loaded = []

    try:
        temizle()
        font_manager.TTFont = TTFont
        full = kutular()
        assert not any(getattr(f, "lazy", None) for f in fonts.font_manager._loaded_ttf_fonts.values())
        temizle()
        font_manager.TTFont = lazy_factory
        lazy = kutular()
        loaded = list(fonts.font_manager._loaded_ttf_fonts.values())
    finally:
        font_manager.TTFont = lazy_factory
        temizle()
    assert loaded and all(f.lazy is True for f in loaded)     # the second pass really read lazily
    assert lazy == full


def test_profil_aks_asamasinda_kolonsuz_paftada_da_kurulur(tmp_path):
    """aks_uret returns early when there are no columns; the deferred profile is built there too."""
    src = tmp_path / "kolonsuz.dxf"
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 5
    doc.layers.add("KIRIS")
    doc.layers.add("KOLON")                      # selected, but holds no column
    msp = doc.modelspace()
    for y in (10, 40):
        msp.add_line((30, y), (500, y), dxfattribs={"layer": "KIRIS"})
    msp.add_text("A-A KESITI", dxfattribs={"layer": "KIRIS", "insert": (600, 200), "height": 10})
    doc.saveas(src)
    once = _iki_gecis(src, tmp_path, ezdxf.readfile(src))
    deferred = _iki_gecis(src, tmp_path, ezdxf.readfile(src), profil_aks_asamasinda=True)
    assert any(b.kod == "KOLON_BULUNAMADI" for b in deferred.bulgular)
    assert deferred.bolgesel_cizim_profili is not None
    a, b = _rapor(once), _rapor(deferred)
    assert a["bolgesel_cizim_profili"] == b["bolgesel_cizim_profili"]
    assert a["manuel_inceleme_kuyrugu"] == b["manuel_inceleme_kuyrugu"]
