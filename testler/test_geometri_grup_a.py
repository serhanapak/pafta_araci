import math

import ezdxf
import pytest

from pafta.ortak import eksen_uzat
from pafta.geometri import ortogonal_poligon_ozellikleri, segment_poligon_mesafesi
from pafta.perde import _bilgi_uret


def _undirected_points(axis):
    return tuple(sorted(tuple(point) for point in axis))


def test_segment_poligon_mesafesi_is_dimensionally_consistent_at_small_and_large_scales():
    for scale, origin in ((1e-9, (-3e-9, -2e-9)), (1e-3, (-1e-3, -2e-3)),
                          (1.0, (-1e9, -1e9))):
        x, y = origin
        polygon = [(x, y), (x + scale, y), (x + scale, y + scale), (x, y + scale)]
        crossing = ((x - scale, y + scale / 2), (x + 2 * scale, y + scale / 2))
        separated = ((x - scale, y - scale / 4), (x + 2 * scale, y - scale / 4))
        assert segment_poligon_mesafesi(crossing, polygon) == 0.0
        assert segment_poligon_mesafesi(separated, polygon) == pytest.approx(scale / 4)

    assert segment_poligon_mesafesi(((0, 0), (1, 0)), [(2, 2), (3, 2), (3, 3), (2, 3)]) == pytest.approx(math.sqrt(5))


def test_eksen_uzatma_egik_olcekli_ters_ve_negatif_koordinatlarda_projeksiyon_korur():
    angles = (0.00001, 0.001, 0.1, 30, 45, 60, 89.99999, 90)
    for scale in (1e-9, 1e-3, 1.0, 1e3, 1e9):
        for degrees in angles:
            theta = math.radians(degrees)
            ux, uy = math.cos(theta), math.sin(theta)
            origin = (-1000 * scale, -500 * scale)
            length, inset = 500 * scale, 15 * scale
            center_start = origin
            center_end = (origin[0] + length * ux, origin[1] + length * uy)
            p = (origin[0] + inset * ux, origin[1] + inset * uy)
            q = (center_end[0] - inset * ux, center_end[1] - inset * uy)
            expected = _undirected_points((center_start, center_end))
            tolerance = max(1e-12, scale * 1e-10)
            for source_axis in ((p, q), (q, p)):
                result = eksen_uzat(
                    *source_axis,
                    (center_start, center_end),
                    yuz_max=20 * scale,
                    tol_dik=2 * scale,
                    tol_uc=1 * scale,
                )
                assert result is not None
                for actual_point, expected_point in zip(_undirected_points(result), expected):
                    assert actual_point == pytest.approx(expected_point, abs=tolerance)
                dx, dy = result[1][0] - result[0][0], result[1][1] - result[0][1]
                measured = math.degrees(math.atan2(dy, dx)) % 180
                assert min(abs(measured - degrees), abs(measured - degrees + 180), abs(measured - degrees - 180)) < 1e-7

    assert eksen_uzat((1, 1), (1, 1), (), 10, 1, 1) is None
    assert eksen_uzat((0, 0), (math.nan, 1), (), 10, 1, 1) is None
    assert eksen_uzat((0, 0), (10, 0), ((-5, 3), (15, 0)), 10, 2, 1) == ((0.0, 0.0), (15.0, 0.0))


def test_eksen_uzatma_basarisiz_geometriyi_geometrik_kiris_guvenine_yukseltmez(tmp_path, monkeypatch):
    import pafta.kiris as kiris_module
    from pafta.kat import KatPaftasi

    doc = ezdxf.new("R2018")
    doc.header["$INSUNITS"] = 5
    msp = doc.modelspace()
    for cx in (0, 500):
        msp.add_lwpolyline(
            [(cx - 15, -15), (cx + 15, -15), (cx + 15, 15), (cx - 15, 15)],
            close=True,
            dxfattribs={"layer": "KOLON"},
        )
    msp.add_line((15, -12.5), (485, -12.5), dxfattribs={"layer": "KIRIS"})
    msp.add_line((15, 12.5), (485, 12.5), dxfattribs={"layer": "KIRIS"})
    source = tmp_path / "invalid_axis_source.dxf"
    doc.saveas(source)

    monkeypatch.setattr(kiris_module, "eksen_uzat", lambda *args, **kwargs: None)
    report = KatPaftasi(source, birim_zorla="cm").temizle(tmp_path / "invalid_axis_output.dxf")

    assert report.guvenilir_kiris_sayisi == 0
    assert report.belirsiz_kiris_sayisi >= 1
    assert any(item.kod == "KIRIS_EKSEN_GEOMETRISI_GECERSIZ" for item in report.bulgular)


def test_kiris_motoru_kucuk_ve_egik_acilarda_eksen_yonunu_ve_kaynaklari_korur(tmp_path):
    from pafta.kat import KatPaftasi

    slopes = (1e-5, 1e-3, math.tan(math.radians(0.1)), math.tan(math.radians(30)),
              math.tan(math.radians(45)), math.tan(math.radians(60)), 1e5)
    for index, slope in enumerate(slopes):
        theta = math.atan(slope)
        u = (math.cos(theta), math.sin(theta))
        n = (-u[1], u[0])
        p0, length, width = (-1000.0, -500.0), 500.0, 25.0
        p1 = (p0[0] + length * u[0], p0[1] + length * u[1])
        doc = ezdxf.new("R2018")
        doc.header["$INSUNITS"] = 5
        doc.layers.add("KIRIS", color=2)   # beam pen differs from the columns (A1 rule)
        msp = doc.modelspace()
        for cx, cy in (p0, p1):
            corners = [(-15, -15), (15, -15), (15, 15), (-15, 15)]
            corners = [
                (cx + x * u[0] - y * u[1], cy + x * u[1] + y * u[0])
                for x, y in corners
            ]
            msp.add_lwpolyline(corners, close=True, dxfattribs={"layer": "KOLON"})
        sources = []
        for offset in (-width / 2, width / 2):
            start = (p0[0] + 15 * u[0] + offset * n[0], p0[1] + 15 * u[1] + offset * n[1])
            end = (p0[0] + (length - 15) * u[0] + offset * n[0], p0[1] + (length - 15) * u[1] + offset * n[1])
            sources.append(msp.add_line(start, end, dxfattribs={"layer": "KIRIS"}).dxf.handle)

        source_path = tmp_path / f"oblique_{index}.dxf"
        doc.saveas(source_path)
        report = KatPaftasi(source_path, birim_zorla="cm").temizle(tmp_path / f"oblique_{index}_out.dxf")
        candidates = [item for item in report.kiris_adaylari if item.get("guven") == "GEOMETRIK"]
        assert len(candidates) == 1
        assert set(candidates[0]["kaynak_handle"]) == set(sources)
        p, q = candidates[0]["geometri"]
        assert math.dist(p, q) == pytest.approx(length, abs=1e-7)
        actual = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])) % 180
        expected = math.degrees(theta) % 180
        assert min(abs(actual - expected), abs(actual - expected + 180), abs(actual - expected - 180)) < 1e-7


def test_dikdortgen_perde_ekseni_gercek_uzun_kenar_dogrultusunu_izler():
    for degrees in (0, 30, 45, 60, 90, 120):
        theta = math.radians(degrees)
        u = (math.cos(theta), math.sin(theta))
        v = (-u[1], u[0])
        center = (-230.0, -75.0)
        long, short = 300.0, 25.0
        points = [
            (center[0] - long / 2 * u[0] - short / 2 * v[0], center[1] - long / 2 * u[1] - short / 2 * v[1]),
            (center[0] + long / 2 * u[0] - short / 2 * v[0], center[1] + long / 2 * u[1] - short / 2 * v[1]),
            (center[0] + long / 2 * u[0] + short / 2 * v[0], center[1] + long / 2 * u[1] + short / 2 * v[1]),
            (center[0] - long / 2 * u[0] + short / 2 * v[0], center[1] - long / 2 * u[1] + short / 2 * v[1]),
        ]
        doc = ezdxf.new()
        polyline = doc.modelspace().add_lwpolyline(points, close=True, dxfattribs={"layer": "PERDE"})
        item = _bilgi_uret(polyline, "PERDE")

        assert item.eksen is not None
        assert math.dist(*item.eksen) == pytest.approx(long)
        assert tuple(map(sum, zip(*item.eksen))) == pytest.approx((2 * center[0], 2 * center[1]))
        actual = math.degrees(math.atan2(item.eksen[1][1] - item.eksen[0][1], item.eksen[1][0] - item.eksen[0][0])) % 180
        assert min(abs(actual - degrees), abs(actual - degrees + 180), abs(actual - degrees - 180)) < 1e-7

    doc = ezdxf.new()
    square = doc.modelspace().add_lwpolyline([(0, 0), (20, 0), (20, 20), (0, 20)], close=True)
    assert _bilgi_uret(square, "PERDE").eksen is None


def test_l_u_t_geometrisi_baslangic_ve_winding_bagimsiz_ve_bagimsiz_olculerle_uyumlu():
    shapes = (
        ("L", [(0, 0), (50, 0), (50, 30), (30, 30), (30, 50), (0, 50)], 2100.0, 200.0, (30.0, 30.0)),
        ("U", [(0, 0), (100, 0), (100, 100), (75, 100), (75, 25), (25, 25), (25, 100), (0, 100)], 6250.0, 550.0, (25.0, 25.0, 25.0)),
        ("T", [(0, 0), (100, 0), (100, 25), (62.5, 25), (62.5, 100), (37.5, 100), (37.5, 25), (0, 25)], 4375.0, 400.0, (25.0, 25.0)),
    )
    for expected_shape, vertices, expected_area, expected_perimeter, expected_arms in shapes:
        variants = []
        for degrees in (0, 30, 45, 90):
            theta = math.radians(degrees)
            rotated = [
                (x * math.cos(theta) - y * math.sin(theta), x * math.sin(theta) + y * math.cos(theta))
                for x, y in vertices
            ]
            for winding in (rotated, list(reversed(rotated))):
                for shift in range(len(winding)):
                    variants.append(winding[shift:] + winding[:shift])

        for points in variants:
            result = ortogonal_poligon_ozellikleri(points)
            assert result is not None
            assert result["sekil"] == expected_shape
            assert result["alan"] == pytest.approx(expected_area, rel=1e-10, abs=1e-9)
            assert result["cevre"] == pytest.approx(expected_perimeter, rel=1e-10, abs=1e-9)
            assert result["yerel_boyutlar"] == pytest.approx((50, 50) if expected_shape == "L" else (100, 100))
            assert result["kol_kalinliklari"] == pytest.approx(expected_arms)
            assert result["kol_kalinlik_guveni"] == "KESIN_GEOMETRI"

    # The documented 50 x 50 L contour leaves 30-unit arms and a 20 x 20 notch.
    l_shape = ortogonal_poligon_ozellikleri(shapes[0][1])
    assert l_shape["kol_kalinliklari"] == pytest.approx((30, 30))


def test_bilesik_perde_adayi_icin_desteklenmeyen_bbox_ekseni_uretmez():
    from pafta.birim import Ayar
    from pafta.perde import perdeleri_isle

    doc = ezdxf.new()
    doc.layers.add("PERDE")
    source = doc.modelspace().add_lwpolyline(
        [(0, 0), (50, 0), (50, 30), (30, 30), (30, 50), (0, 50)],
        close=True,
        dxfattribs={"layer": "PERDE"},
    )
    result = perdeleri_isle(doc, doc.modelspace(), ["PERDE"], Ayar.olustur("cm"), duzelt=False)

    assert any(item.handle == source.dxf.handle and not item.geometri_dogrulandi for item in result.perdeler)
    assert result.eksenler == []
