"""Reproductions of the block/coordinate findings of audit section 81 (A1-A7 and the list after it).

Every case builds a tiny synthetic drawing whose correct answer is known by
construction and returns ``(expected, found)``. Two tests read the table:

* ``test_bugunku_davranis`` pins what the engine does TODAY (always passes);
* ``test_beklenen_dogru_sonuc`` asserts the correct answer. Cases the engine
  gets wrong are strict ``xfail``: the day one is fixed, the test fails until
  its mark and its pinned value are updated, so no fix goes unnoticed.

Classes: GERCEK_HATA (wrong coordinate/layer/count, silent), TUTARSIZLIK (two
code paths disagree on the same input), DESTEKLENMEYEN (unsupported geometry:
acceptable only if reported), YENIDEN_URETILEMEDI (suspected, engine is right).
Synthetic only: nothing here measures accuracy on real sheets.
"""
import math

import ezdxf
import pytest
from ezdxf.xclip import XClip

from pafta import birim, cizim_kume, etiket_olcek, kiris, perde, profil
from pafta.bolge import bolge_belgesi_olustur, tasiyici_insert_var_mi
from pafta.kat import KatPaftasi

BIG = (-1e6, -1e6, 1e6, 1e6)


def _kare(layout, x, y, s, layer="KOLON"):
    return layout.add_lwpolyline([(x, y), (x + s, y), (x + s, y + s), (x, y + s)], close=True,
                                 dxfattribs={"layer": layer})


def _hedef_cizgileri(target):
    out = []
    for layout in [target.modelspace(), *[b for b in target.blocks if not b.name.startswith("*")]]:
        for e in layout:
            if e.dxftype() == "LINE":
                out.append((round(e.dxf.start.x, 4), round(e.dxf.start.y, 4),
                            round(e.dxf.end.x, 4), round(e.dxf.end.y, 4), e.dxf.layer))
    return sorted(out)


def _analiz(doc, tmp_path, ad):
    kaynak = tmp_path / f"{ad}.dxf"
    doc.saveas(kaynak)
    return KatPaftasi(kaynak, birim_zorla="cm").temizle(tmp_path / f"{ad}_cikti.dxf")


def a1_olcekli_blok_icinde_minsert(tmp_path):
    """Block A holds a 1x3 MINSERT of B (spacing 10); A is inserted at scale 2: cells at x = 0, 20, 40."""
    doc = ezdxf.new()
    doc.blocks.new("B").add_line((0, 0), (1, 0), dxfattribs={"layer": "KIRIS"})
    doc.blocks.new("A").add_blockref("B", (0, 0), dxfattribs={"column_count": 3, "column_spacing": 10, "row_count": 1})
    doc.modelspace().add_blockref("A", (0, 0), dxfattribs={"xscale": 2, "yscale": 2, "zscale": 2})
    hedef, _ = bolge_belgesi_olustur(doc, BIG, {"KIRIS": ["KIRIS"]})
    beklenen = [(0.0, 0.0, 2.0, 0.0, "KIRIS"), (20.0, 0.0, 22.0, 0.0, "KIRIS"), (40.0, 0.0, 42.0, 0.0, "KIRIS")]
    return beklenen, _hedef_cizgileri(hedef)


def a2_esit_olmayan_olcekte_donuk_ic_blok(tmp_path):
    """Unit line rotated 30 deg in a child reference, parent scaled (2, 1): end = (2 cos30, sin30)."""
    doc = ezdxf.new()
    doc.blocks.new("B").add_line((0, 0), (1, 0), dxfattribs={"layer": "0"})
    doc.blocks.new("A").add_blockref("B", (0, 0), dxfattribs={"rotation": 30, "layer": "KIRIS"})
    doc.modelspace().add_blockref("A", (0, 0), dxfattribs={"xscale": 2, "yscale": 1, "layer": "DIS"})
    hedef, _ = bolge_belgesi_olustur(doc, BIG, {"KIRIS": ["KIRIS"]})
    return [(0.0, 0.0, round(2 * math.cos(math.radians(30)), 4), 0.5, "KIRIS")], _hedef_cizgileri(hedef)


def a3_gorunmez_kolon(tmp_path):
    """Four visible columns and one with the invisible flag (group 60): AutoCAD shows four."""
    doc = ezdxf.new()
    doc.header["$INSUNITS"] = 5
    for i in range(4):
        _kare(doc.modelspace(), i * 400, 1000, 40)
    _kare(doc.modelspace(), 0, 0, 50).dxf.invisible = 1
    return 4, _analiz(doc, tmp_path, "a3").kolon_sayisi


def a4_aynali_dikdortgen_olmayan_perde(tmp_path):
    """L-shaped closed polyline with extrusion (0,0,-1): WCS box is x 10..16."""
    doc = ezdxf.new()
    wcs = [(10, 0), (16, 0), (16, 1), (11, 1), (11, 4), (10, 4)]
    pl = doc.modelspace().add_lwpolyline([(-x, y) for x, y in wcs], close=True,
                                         dxfattribs={"layer": "PERDE", "extrusion": (0, 0, -1)})
    bilgi = perde._bilgi_uret(pl, "PERDE")
    return (10.0, 0.0, 16.0, 4.0), tuple(bilgi.kutu)


def a5_aynali_yazi_kume_murekkebi(tmp_path):
    """TEXT with extrusion (0,0,-1) at OCS (-100, 50): WCS anchor x = +100, ink runs towards -x."""
    doc = ezdxf.new()
    doc.modelspace().add_text("K101 25/60", dxfattribs={"height": 2.5, "insert": (-100, 50), "extrusion": (0, 0, -1)})
    p = list(cizim_kume.cizim_parcalari(doc))
    return (100.0, 50.0), (p[0], p[1])


def a6_aynali_tarama_kiris_dizini(tmp_path):
    """HATCH with extrusion (0,0,-1), OCS x -10..-13: WCS x 10..13."""
    doc = ezdxf.new()
    h = doc.modelspace().add_hatch(dxfattribs={"layer": "KOLON", "extrusion": (0, 0, -1)})
    h.paths.add_polyline_path([(-10, 0), (-13, 0), (-13, 3), (-10, 3)], is_closed=True)
    dizin = kiris._baglamsal_kaynak_indeksi(doc.modelspace(), ["KIRIS"], 1.0)
    xs = [p[0] for a, b in dizin["hatches"][0]["paths"][0]["segments"] for p in (a, b)]
    return (10.0, 13.0), (min(xs), max(xs))


def a7_kirpilmis_kolon_blogu(tmp_path):
    """Four columns plus a block whose only column lies outside its XCLIP boundary: four are visible.

    Correct is either four columns or five with a column finding that names the clip.
    """
    doc = ezdxf.new()
    doc.header["$INSUNITS"] = 5
    for i in range(4):
        _kare(doc.modelspace(), i * 400, 1000, 40)
    _kare(doc.blocks.new("B"), 500, 0, 60)
    ref = doc.modelspace().add_blockref("B", (0, 0), dxfattribs={"layer": "KOLON"})
    XClip(ref).set_block_clipping_path([(-10, -10), (100, 100)])
    r = _analiz(doc, tmp_path, "a7")
    bildirildi = any(b.kod.startswith("KOLON") and "XCLIP" in b.kod for b in r.bulgular)
    return "dort_kolon_ya_da_bildirim", ("dort_kolon_ya_da_bildirim" if r.kolon_sayisi == 4 or bildirildi
                                         else f"{r.kolon_sayisi}_kolon_bildirimsiz")


def b1_sabit_attdef_kaydi(tmp_path):
    """A constant ATTDEF label is not read; the region report should at least record that."""
    doc = ezdxf.new()
    b = doc.blocks.new("B")
    _kare(b, 0, 0, 30)
    b.add_attdef("AD", (0, 40), "S101 30/30", dxfattribs={"height": 5, "flags": 2})
    doc.modelspace().add_blockref("B", (100, 100), dxfattribs={"layer": "KOLON"})
    _, rapor = bolge_belgesi_olustur(doc, BIG, {"KOLON": ["KOLON"]})
    return True, any(x["tur"] == "ATTDEF" for x in rapor["izlenebilirlik"])


def b2_attrib_hem_dislandi_hem_kullanildi(tmp_path):
    """One ATTRIB must not be reported both as discarded and as used in the annotation view."""
    doc = ezdxf.new()
    _kare(doc.blocks.new("B"), 0, 0, 30)
    ref = doc.modelspace().add_blockref("B", (100, 100), dxfattribs={"layer": "KOLON"})
    ref.add_attrib("AD", "S101", (100, 140), dxfattribs={"height": 5})
    _, rapor = bolge_belgesi_olustur(doc, BIG, {"KOLON": ["KOLON"]})
    nedenler = sorted(x["neden"] for x in rapor["izlenebilirlik"] if x["tur"] in ("ATTRIB", "TEXT"))
    return ["attrib_etiketi_okuma_gorunumunde"], nedenler


def b3_minsert_hizali_attrib(tmp_path):
    """ezdxf itself: the aligned ATTRIB of the second MINSERT cell keeps the first cell's align point."""
    doc = ezdxf.new()
    _kare(doc.blocks.new("B"), 0, 0, 30)
    ref = doc.modelspace().add_blockref("B", (0, 0), dxfattribs={"column_count": 2, "column_spacing": 1000, "row_count": 1})
    a = ref.add_attrib("AD", "S101", (0, 40), dxfattribs={"height": 5})
    a.dxf.halign = 1
    a.dxf.align_point = (15, 40)
    bulunan = [round(at.dxf.align_point.x) for hucre in ref.multi_insert() for at in hucre.attribs]
    return [15, 1015], bulunan


def b4_minsert_tasiyici_karari(tmp_path):
    """A 1x3 MINSERT of a column block holds three footprints: the region builder flattens all three,
    so the container test must see the same three."""
    doc = ezdxf.new()
    _kare(doc.blocks.new("B"), 0, 0, 30)
    doc.modelspace().add_blockref("B", (0, 0), dxfattribs={"layer": "KOLON", "column_count": 3, "column_spacing": 500, "row_count": 1})
    _, rapor = bolge_belgesi_olustur(doc, BIG, {"KOLON": ["KOLON"]})
    return (3, True), (rapor["alinan_turler"].get("LWPOLYLINE"), tasiyici_insert_var_mi(doc, ["KOLON"]))


def b5_minsert_kume_murekkebi(tmp_path):
    """The cluster ink of a 1x3 MINSERT covers three cells, not the first one only."""
    doc = ezdxf.new()
    _kare(doc.blocks.new("B"), 0, 0, 30)
    doc.modelspace().add_blockref("B", (0, 0), dxfattribs={"layer": "KOLON", "column_count": 3, "column_spacing": 500, "row_count": 1})
    p = list(cizim_kume.cizim_parcalari(doc))
    return 1030.0, max(p[0::4] + p[2::4])


def _ic_ice(n):
    doc = ezdxf.new()
    doc.blocks.new("B0").add_line((0, 0), (7, 0), dxfattribs={"layer": "KIRIS"})
    for i in range(1, n + 1):
        doc.blocks.new(f"B{i}").add_blockref(f"B{i - 1}", (0, 0))
    doc.modelspace().add_blockref(f"B{n}", (0, 0))
    return doc


def b6_derinlik_sinirlari_ayni_degil(tmp_path):
    """Ten nesting levels: the region builder (limit 16) reads the line, the inventory (limit 8) must too."""
    doc = _ic_ice(9)
    _, rapor = bolge_belgesi_olustur(doc, BIG, {"KIRIS": ["KIRIS"]})
    envanter = sum(1 for e, *_ in profil._entity_occurrences(doc) if e.dxftype() == "LINE")
    return (1, 1), (rapor["alinan_turler"].get("LINE", 0), envanter)


def b7_olcek_esigi_ust_ve_ic(tmp_path):
    """Scale 1e-8 on a reference: the same decision at top level and one level down."""
    kararlar = []
    for ic in (False, True):
        doc = ezdxf.new()
        doc.blocks.new("B").add_line((0, 0), (7e8, 0), dxfattribs={"layer": "KIRIS"})
        ozellik = {"xscale": 1e-8, "yscale": 1e-8, "zscale": 1e-8}
        if ic:
            doc.blocks.new("A").add_blockref("B", (0, 0), dxfattribs=ozellik)
            doc.modelspace().add_blockref("A", (0, 0))
        else:
            doc.modelspace().add_blockref("B", (0, 0), dxfattribs=ozellik)
        _, rapor = bolge_belgesi_olustur(doc, BIG, {"KIRIS": ["KIRIS"]})
        kararlar.append(rapor["alinan_turler"].get("LINE", 0))
    return True, kararlar[0] == kararlar[1]


def b8_esit_olmayan_olcekte_kaynak_kimligi(tmp_path):
    """Non-uniform scale: ezdxf explodes a bulged outline into LINE + ELLIPSE; every piece taken or
    discarded must still name the source polyline."""
    doc = ezdxf.new()
    b = doc.blocks.new("B")
    pl = b.add_lwpolyline([(20, 0, 0, 0, 0.5), (30, 0), (30, 10), (20, 10)], format="xyseb", close=True,
                          dxfattribs={"layer": "KOLON"})
    doc.modelspace().add_blockref("B", (0, 0), dxfattribs={"xscale": 2, "yscale": 1})
    _, rapor = bolge_belgesi_olustur(doc, BIG, {"KOLON": ["KOLON"]})
    return {pl.dxf.handle}, {x["kaynak_handle"] for x in rapor["izlenebilirlik"]}


def b9_envanterde_minsert_hucre_kimligi(tmp_path):
    """The three cells of a MINSERT are three occurrences: the inventory must tell them apart."""
    doc = ezdxf.new()
    doc.blocks.new("B").add_line((0, 0), (7, 0), dxfattribs={"layer": "KIRIS"})
    doc.modelspace().add_blockref("B", (0, 0), dxfattribs={"column_count": 3, "column_spacing": 50, "row_count": 1})
    kimlikler = {(h, tuple(z), tur) for e, _k, h, z, tur in profil._entity_occurrences(doc) if e.dxftype() == "LINE"}
    return 3, len(kimlikler)


def b10_blok_icindeki_etiket_olcegi(tmp_path):
    """Eight labelled 30x30 columns inside one block: the label-scale reader sees model space only."""
    doc = ezdxf.new()
    b = doc.blocks.new("PLAN")
    for i in range(8):
        _kare(b, i * 400, 0, 30)
        b.add_text(f"S{101 + i} 30/30", dxfattribs={"height": 8, "insert": (i * 400, 40), "layer": "YAZI"})
    doc.modelspace().add_blockref("PLAN", (0, 0))
    return "ONERI", etiket_olcek.etiket_olcek_onerisi(doc).durum


def c1_aynali_kolon_birim_ve_motor(tmp_path):
    """Five mirrored (0,0,-1) column squares: unit evidence and the column engine both read five."""
    doc = ezdxf.new()
    doc.header["$INSUNITS"] = 5
    for i in range(5):
        x = i * 400
        doc.modelspace().add_lwpolyline([(-x, 0), (-(x + 40), 0), (-(x + 40), 40), (-x, 40)], close=True,
                                        dxfattribs={"layer": "KOLON", "extrusion": (0, 0, -1)})
    kanit = len(birim._birim_kanitlari(doc.modelspace(), ["KOLON"]))
    return (5, 5), (kanit, _analiz(doc, tmp_path, "c1").kolon_sayisi)


# case, class, value the engine returns today (None: today's value is the correct one)
BULGULAR = [
    (a1_olcekli_blok_icinde_minsert, "GERCEK_HATA",
     [(0.0, 0.0, 2.0, 0.0, "KIRIS"), (10.0, 0.0, 12.0, 0.0, "KIRIS"), (20.0, 0.0, 22.0, 0.0, "KIRIS")]),
    (a2_esit_olmayan_olcekte_donuk_ic_blok, "GERCEK_HATA", [(0.0, 0.0, 1.9215, 0.5547, "KIRIS")]),
    (a3_gorunmez_kolon, "GERCEK_HATA", 5),
    (a4_aynali_dikdortgen_olmayan_perde, "GERCEK_HATA", (-16.0, 0.0, -10.0, 4.0)),
    (a5_aynali_yazi_kume_murekkebi, "GERCEK_HATA", (-100.0, 50.0)),
    (a6_aynali_tarama_kiris_dizini, "GERCEK_HATA", (-13.0, -10.0)),
    (a7_kirpilmis_kolon_blogu, "GERCEK_HATA", "5_kolon_bildirimsiz"),
    (b1_sabit_attdef_kaydi, "DESTEKLENMEYEN", False),
    (b2_attrib_hem_dislandi_hem_kullanildi, "TUTARSIZLIK",
     ["attrib_donusumu_desteklenmiyor", "attrib_etiketi_okuma_gorunumunde"]),
    (b3_minsert_hizali_attrib, "GERCEK_HATA", [15, 15]),
    (b4_minsert_tasiyici_karari, "TUTARSIZLIK", (3, False)),
    (b5_minsert_kume_murekkebi, "GERCEK_HATA", 30.0),
    (b6_derinlik_sinirlari_ayni_degil, "TUTARSIZLIK", (1, 0)),
    (b7_olcek_esigi_ust_ve_ic, "TUTARSIZLIK", False),
    (b8_esit_olmayan_olcekte_kaynak_kimligi, "DESTEKLENMEYEN", {None}),
    (b9_envanterde_minsert_hucre_kimligi, "TUTARSIZLIK", 1),
    (b10_blok_icindeki_etiket_olcegi, "DESTEKLENMEYEN", "YETERSIZ"),
    (c1_aynali_kolon_birim_ve_motor, "YENIDEN_URETILEMEDI", None),
]


@pytest.mark.parametrize("durum,sinif,bugun", BULGULAR, ids=[d.__name__ for d, _, _ in BULGULAR])
def test_bugunku_davranis(durum, sinif, bugun, tmp_path):
    beklenen, bulunan = durum(tmp_path)
    assert bulunan == (beklenen if bugun is None else bugun)


@pytest.mark.parametrize("durum,sinif,bugun", [
    pytest.param(d, s, b, id=d.__name__, marks=([] if b is None else [pytest.mark.xfail(strict=True, raises=AssertionError, reason=s)]))
    for d, s, b in BULGULAR])
def test_beklenen_dogru_sonuc(durum, sinif, bugun, tmp_path):
    beklenen, bulunan = durum(tmp_path)
    assert bulunan == beklenen
