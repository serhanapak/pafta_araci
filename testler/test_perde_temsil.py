"""Equivalent wall representations. Expectations use the drawing parameters."""
import math

import ezdxf
import pytest

from pafta.birim import Ayar
from pafta.perde import perdeleri_isle
from testler.dogruluk.kosu import ciz_ve_analiz


@pytest.mark.parametrize("tur", ["lw_uc_tekrari", "polyline", "line", "iki_acik_yol"])
def test_aynali_blokta_tek_perde_tek_eksen_ve_tum_kaynaklar(tur, tmp_path):
    doc = ezdxf.new("R2010", units=6)
    doc.layers.add("PERDE")
    block = doc.blocks.new("P", base_point=(7, -9))
    # Coordinates in cm about a non-zero base point. The right edge is split.
    a, b, c, d, e = [(7 + x, -9 + y) for x, y in
                     [(-12.5, -125), (12.5, -125), (12.5, 0), (12.5, 125), (-12.5, 125)]]
    if tur == "lw_uc_tekrari":
        children = [block.add_lwpolyline([d, c, b, a, e, d], close=False)]
    elif tur == "polyline":
        children = [block.add_polyline2d([a, b, c, d, e], close=True)]
    elif tur == "line":
        children = [block.add_line(p, q) for p, q in [(d, c), (a, b), (e, a), (c, b), (e, d)]]
    else:
        children = [block.add_lwpolyline([d, c, b, a]), block.add_lwpolyline([d, e, a])]
    center = (100000, -250000)
    ref = doc.modelspace().add_blockref("P", center, dxfattribs={
        "layer": "PERDE", "xscale": -0.01, "yscale": 0.01, "zscale": 0.01,
        "rotation": math.degrees(math.atan2(3, 4)),
    })
    report = ciz_ve_analiz(doc, tur, tmp_path, birim_zorla="m")
    assert (report.perde_sayisi, report.perde_eksen_sayisi, report.perde_cizgi_siniri_kaydi_sayisi) == (1, 1, 0)
    wall, = report.dikey_elemanlar
    assert wall["sinif"] == "PERDE_ADAYI"
    assert wall["merkez"] == pytest.approx(center, abs=1e-8)
    assert (wall["kisa_kenar"], wall["uzun_kenar"]) == pytest.approx((0.25, 2.5), abs=1e-8)
    assert wall["insert_zinciri"] == [ref.dxf.handle]
    handles = {child.dxf.handle for child in children}
    assert set(wall.get("kaynak_handleleri") or [wall["kaynak_handle"]]) == handles
    assert {(r["cocuk_handle"], r["ebeveyn_insert_handle"]) for r in wall["kaynak_iliskileri"]} == {
        (h, ref.dxf.handle) for h in handles
    }
    # 3-4-5 triangle. Long half-axis (-0.75, 1), mirrored half-width (-0.1, -0.075).
    ends = [(center[0] - 0.75, center[1] + 1), (center[0] + 0.75, center[1] - 1)]
    expected = [(x + sign * 0.1, y + sign * 0.075) for x, y in ends for sign in (-1, 1)]
    ring = wall["source_contour_wcs_raw"]
    assert len(ring) == 4 and all(min(math.dist(p, q) for q in ring) < 1e-8 for p in expected)
    output = ezdxf.readfile(tmp_path / f"{tur}_out.dxf")
    axis, = output.modelspace().query('LINE[layer=="PERDE_EKSEN"]')
    actual = [tuple(p)[:2] for p in (axis.dxf.start, axis.dxf.end)]
    assert all(min(math.dist(p, q) for q in actual) < 1e-8 for p in ends)


def test_ayni_sinir_farkli_temsiller_tek_kayit_iki_yerlesim_ayri():
    doc = ezdxf.new()
    block = doc.blocks.new("P")
    pts = [(0, 0), (250, 0), (250, 25), (0, 25)]
    children = [block.add_line(a, b) for a, b in zip(pts, pts[1:] + pts[:1])]
    children.append(block.add_lwpolyline(pts, close=True))
    children.append(block.add_polyline2d(pts[::-1], close=True))
    ref = doc.modelspace().add_blockref("P", (0, 0), dxfattribs={
        "layer": "PERDE", "column_count": 2, "column_spacing": 500,
    })
    result = perdeleri_isle(doc, doc.modelspace(), ["PERDE"], Ayar.olustur("cm"), duzelt=False)
    assert len(result.perdeler) == len(result.eksenler) == 2
    assert {p.merkez for p in result.perdeler} == {(125, 12.5), (625, 12.5)}
    for wall in result.perdeler:
        cell = "r1:c1" if wall.merkez[0] == 125 else "r1:c2"
        assert wall.sinif == "PERDE_ADAYI"
        assert len(wall.kaynak_iliskileri) == len(children)
        assert {(r["cocuk_handle"], r["ebeveyn_insert_handle"], r["yerlesim_kimligi"])
                for r in wall.kaynak_iliskileri} == {(e.dxf.handle, ref.dxf.handle, cell) for e in children}


def test_eksik_egri_ve_celisik_kenarlardan_dikdortgen_kurulmaz():
    doc = ezdxf.new()
    msp = doc.modelspace()
    attrs = {"layer": "PERDE"}
    msp.add_lwpolyline([(0, 0), (250, 0), (250, 25), (0, 25), (0, 1e-8)], dxfattribs=attrs)
    curved = msp.add_polyline2d([(0, 50), (250, 50), (250, 75), (0, 75)], close=True, dxfattribs=attrs)
    curved.vertices[1].dxf.bulge = 0.5
    pts = [(0, 100), (250, 100), (250, 125), (0, 125)]
    for p, q in zip(pts, pts[1:] + pts[:1]):
        msp.add_line(p, q, dxfattribs=attrs)
    msp.add_line(pts[0], pts[2], dxfattribs=attrs)
    result = perdeleri_isle(doc, msp, ["PERDE"], Ayar.olustur("cm"), duzelt=False)
    assert all(not p.geometri_dogrulandi and p.sinif == "BELIRSIZ" for p in result.perdeler)


def test_iki_acik_yuz_icin_ayni_etiket_kaniti_gerekir():
    doc = ezdxf.new()
    msp = doc.modelspace()
    for y in (0, 25):
        msp.add_lwpolyline([(0, y), (250, y)], dxfattribs={"layer": "PERDE"})
    ayar = Ayar.olustur("cm")
    before = perdeleri_isle(doc, msp, ["PERDE"], ayar, duzelt=False)
    assert [w.sinif for w in before.perdeler] == ["BELIRSIZ", "BELIRSIZ"]
    msp.add_text("PB1 25/250", dxfattribs={"insert": (100, 10), "height": 10})
    wall, = perdeleri_isle(doc, msp, ["PERDE"], ayar, duzelt=False).perdeler
    assert (wall.tur, wall.sinif, wall.kalinlik, wall.uzunluk) == ("LINE_PAIR", "PERDE_ADAYI", 25, 250)
    assert [r["entity_turu"] for r in wall.kaynak_iliskileri] == ["LWPOLYLINE", "LWPOLYLINE"]
