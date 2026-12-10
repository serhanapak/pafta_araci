"""Spatial pruning must preserve the original ordered, tolerance-based groups."""
from dataclasses import asdict
from itertools import permutations
import hashlib
import math
import random

import ezdxf
import pytest

from pafta import birim


def eski_sayim(kanitlar):
    # Frozen reference from the independently profiled Kaggle source.
    fiziksel = []
    for k in kanitlar:
        if not any(birim._ayni_fiziksel_geometri(k, g[0]) for g in fiziksel):
            fiziksel.append([k, set()])
        grup = next(g for g in fiziksel if birim._ayni_fiziksel_geometri(k, g[0]))
        grup[1].add(k.kaynak)
    model = sum("model" in kaynaklar for _, kaynaklar in fiziksel)
    insert_var = any("insert" in kaynaklar for _, kaynaklar in fiziksel)
    return len(fiziksel), model if model else int(insert_var)


def rect(x=0.0, y=0.0, size=40.0, source="model", order=(0, 1, 2, 3)):
    points = ((x, y), (x + size, y), (x + size, y + size), (x, y + size))
    return birim._BirimKaniti(size, "rect", tuple(points[i] for i in order), source)


@pytest.mark.parametrize("factor", [0, 0.5, 0.999999, 1, 1.000001, 1.5, 2.1])
@pytest.mark.parametrize("sign", [-1, 1])
def test_tolerance_and_negative_cell_boundaries(factor, sign):
    tol = 40.0 * 1e-8 + 1e-10
    cell = 2 * tol
    for edge in (0.0, cell, -cell, math.nextafter(cell, -math.inf),
                 math.nextafter(cell, math.inf)):
        evidence = [rect(edge, source="insert"), rect(edge + sign * factor * tol)]
        assert birim._kanit_sayilari(evidence) == eski_sayim(evidence)


def test_hash_order_keeps_first_matching_representative():
    tol = 40.0 * 1e-8 + 1e-10
    evidence = [rect(0.75 * tol, source="insert"), rect(-0.75 * tol), rect()]
    assert eski_sayim(evidence) == (2, 2)
    for values in permutations(evidence):
        assert birim._kanit_sayilari(values) == eski_sayim(values)


@pytest.mark.parametrize("angle", [0, 30, 45, 89, 180])
def test_rotated_diagonal_tolerance_at_utm_coordinates(angle):
    tol = 40.0 * 1e-8 + 1e-10
    radians = math.radians(angle)
    points = tuple((4.5e7 + x * math.cos(radians) - y * math.sin(radians),
                    -4.4e6 + x * math.sin(radians) + y * math.cos(radians))
                   for x, y in rect().geometri)
    base = birim._BirimKaniti(40., "rect", points, "insert")
    for factor in (0.99, 1., 1.01):
        shifted = tuple((x + 0.6 * factor * tol, y + 0.8 * factor * tol) for x, y in points)
        other = birim._BirimKaniti(40., "rect", shifted[::-1], "model")
        assert birim._kanit_sayilari([base, other]) == eski_sayim([base, other])


def test_corner_order_duplicates_and_provenance_do_not_change_counts():
    evidence = [rect(order=order, source="insert") for order in permutations(range(4))]
    evidence += [rect(source="model")] * 20
    evidence += [rect(600 * i) for i in range(1, 6)]
    assert birim._kanit_sayilari(evidence) == eski_sayim(evidence) == (6, 6)


def test_concentric_sizes_and_different_geometry_types_stay_distinct():
    evidence = [rect(size=s, source="insert") for s in (30, 40, 50, 60, 70)]
    evidence += [birim._BirimKaniti(40, "circle", ((0., 0.), (20., 0.)), "model")]
    assert birim._kanit_sayilari(evidence) == eski_sayim(evidence) == (6, 1)


def test_seeded_mixed_scale_coordinate_and_tolerance_equivalence():
    rng = random.Random(9122026)
    for _ in range(150):
        evidence = []
        for _ in range(20):
            size = rng.choice((1e-20, 0.003, 30., 40., 300., 1e100))
            x = rng.choice((-1e300, -4.5e7, -600., 0., 600., 4.5e7, 1e300))
            y = rng.choice((-1000., 0., 1000.))
            item = rect(x, y, size, rng.choice(("model", "insert")))
            evidence.append(item)
            if rng.random() < 0.6:
                shift = (size * 1e-8 + 1e-10) * rng.choice((0., 0.75, 1., 1.25))
                evidence.append(rect(x + shift, y, size, rng.choice(("model", "insert")),
                                     rng.choice(tuple(permutations(range(4))))))
        rng.shuffle(evidence)
        assert birim._kanit_sayilari(evidence) == eski_sayim(evidence)


@pytest.mark.parametrize("item", [
    birim._BirimKaniti(0, "rect", ((0., 0.),), "model"),
    birim._BirimKaniti(40, "rect", (), "insert"),
    birim._BirimKaniti(math.inf, "rect", ((0., 0.),), "insert"),
    birim._BirimKaniti(40, "rect", ((0., 0., 1.),), "model"),
])
def test_unindexable_evidence_keeps_linear_semantics(item):
    evidence = [item, item]
    assert birim._kanit_sayilari(evidence) == eski_sayim(evidence)


@pytest.mark.parametrize("item", [
    birim._BirimKaniti(math.nan, "rect", ((0., 0.),), "model"),
    birim._BirimKaniti(40, "rect", ((math.nan, 0.),), "model"),
    birim._BirimKaniti(-40, "rect", ((0., 0.),), "model"),
])
def test_invalid_evidence_does_not_acquire_a_new_decision(item):
    with pytest.raises(StopIteration):
        eski_sayim([item])
    with pytest.raises(StopIteration):
        birim._kanit_sayilari([item])


@pytest.mark.parametrize("header", [0, 1, 4, 5, 6])
@pytest.mark.parametrize("sizes", [(40.,) * 6, (300.,) * 6, (40., 300.) * 3])
def test_all_unit_result_fields_equal_the_original(monkeypatch, header, sizes):
    doc = ezdxf.new()
    doc.header["$INSUNITS"] = header
    for i, size in enumerate(sizes):
        for repeat in range(2):
            p = rect(i * 1000, size=size)
            doc.modelspace().add_lwpolyline(p.geometri, close=True, dxfattribs={"layer": "KOLON"})
    actual = asdict(birim.birim_tahmin(doc, ["KOLON"]))
    monkeypatch.setattr(birim, "_kanit_sayilari", eski_sayim)
    assert actual == asdict(birim.birim_tahmin(doc, ["KOLON"]))


def test_separate_columns_do_not_need_quadratic_exact_comparisons(monkeypatch):
    original = birim._ayni_fiziksel_geometri
    calls = 0

    def compare(a, b):
        nonlocal calls
        calls += 1
        return original(a, b)

    monkeypatch.setattr(birim, "_ayni_fiziksel_geometri", compare)
    assert birim._kanit_sayilari(rect(i * 600) for i in range(1000)) == (1000, 1000)
    assert calls <= 1000


@pytest.mark.parametrize("header,forced,count,expected_code", [
    (5, "cm", 6, None),
    (4, "mm", 6, "BIRIM_SECIM_GEO_CELISKISI"),
    (1, "cm", 6, "BIRIM_BASLIK_DESTEKLENMIYOR"),
    (5, "cm", 1, "BIRIM_KANITI_YETERSIZ"),
])
def test_forced_unit_keeps_full_safety_report_and_source(monkeypatch, tmp_path,
                                                        header, forced, count, expected_code):
    from pafta.kat import KatPaftasi
    doc = ezdxf.new()
    doc.header["$INSUNITS"] = header
    for i in range(count):
        doc.modelspace().add_lwpolyline(rect(i * 600).geometri, close=True,
                                       dxfattribs={"layer": "KOLON"})
    source, output = tmp_path / "source.dxf", tmp_path / "result.dxf"
    doc.saveas(source)
    before = hashlib.sha256(source.read_bytes()).hexdigest()
    with KatPaftasi(source, birim_zorla=forced, kapsam_onayli=True) as drawing:
        actual = drawing.temizle(output).to_dict()
    monkeypatch.setattr(birim, "_kanit_sayilari", eski_sayim)
    with KatPaftasi(source, birim_zorla=forced, kapsam_onayli=True) as drawing:
        expected = drawing.temizle(output).to_dict()
    assert actual == expected
    assert hashlib.sha256(source.read_bytes()).hexdigest() == before
    if expected_code:
        assert expected_code in {item["kod"] for item in actual["bulgular"]}
    if expected_code in {"BIRIM_SECIM_GEO_CELISKISI", "BIRIM_KANITI_YETERSIZ"}:
        assert actual["fiziksel_on_kontrol_durumu"] == "DEGERLENDIRILEMEDI"
