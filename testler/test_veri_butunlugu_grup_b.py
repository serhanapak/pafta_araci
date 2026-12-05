import hashlib
import json

import ezdxf

from pafta.kalibrasyon import KalibrasyonReferansi, kalibrasyon_hesapla
from pafta.kat import KatPaftasi


def _rectangle(msp, cx, cy, width, height, layer, z=0.0):
    points = [
        (cx-width/2, cy-height/2, z),
        (cx+width/2, cy-height/2, z),
        (cx+width/2, cy+height/2, z),
        (cx-width/2, cy+height/2, z),
    ]
    return msp.add_lwpolyline(points, close=True, dxfattribs={"layer": layer})


def _six_column_plan(path, insunits=0):
    doc = ezdxf.new("R2018")
    doc.header["$INSUNITS"] = insunits
    msp = doc.modelspace()
    for x in range(6):
        _rectangle(msp, x * 500, 0, 30, 60, "KOLON")
    doc.saveas(path)
    return path


def test_explicit_unit_with_insufficient_geometry_is_reported_as_unverified(tmp_path):
    source = ezdxf.new("R2018")
    source.header["$INSUNITS"] = 0
    msp = source.modelspace()
    for x in range(4):
        _rectangle(msp, x * 500, 0, 30, 60, "KOLON")
    source_path = tmp_path / "four-columns.dxf"
    source.saveas(source_path)

    report = KatPaftasi(source_path, birim_zorla="mm").temizle(tmp_path / "out-mm.dxf")

    assert report.birim == "mm"
    assert report.birim_durumu.endswith("GEO_KANITI_YETERSIZ")
    finding = next(item for item in report.bulgular if item.kod == "BIRIM_KANITI_YETERSIZ")
    assert finding.siddet == "UYARI"
    assert "yalnızca kullanıcı varsayımı" in finding.mesaj
    assert "BIRIM_KANITI_YETERSIZ" in report.konsol_raporu()


def test_explicit_unit_conflicting_with_sufficient_geometry_is_not_silent(tmp_path):
    source = _six_column_plan(tmp_path / "geometry-cm-insunits-mm.dxf", insunits=4)

    report = KatPaftasi(source, birim_zorla="mm", kapsam_onayli=True).temizle(tmp_path / "forced-mm.dxf")

    assert report.birim == "mm"  # no implicit override
    assert report.birim_geometrik_adayi == "cm"
    assert report.birim_durumu == "KULLANICI_SECIMI_GEOMETRI_CELISKILI"
    codes = {item.kod for item in report.bulgular}
    assert "BIRIM_SECIM_GEO_CELISKISI" in codes
    assert "BIRIM_SECIM_BASLIK_CELISKISI" not in codes
    assert report.kolon_sayisi == 6  # geometric analysis remains available
    assert report.fiziksel_on_kontrol_durumu == "DEGERLENDIRILEMEDI"
    assert report.geometrik_tolerans_birim_uyarisi
    assert "geometrik eşleştirme ölçek uyarısı" in report.konsol_raporu()
    assert not any(item.kod == "KOLON_MIN_KESIT" for item in report.bulgular)
    physical = [item for item in report.bulgular if item.kod == "FIZIKSEL_ON_KONTROL_BIRIM_CELISKISI"]
    assert len(physical) == report.kolon_sayisi
    assert all(item.detay["kontrol_turu"] == "DEGERLENDIRILEMEDI" for item in physical)
    payload = json.loads(report.to_json())
    assert payload["fiziksel_on_kontrol_durumu"] == "DEGERLENDIRILEMEDI"
    assert payload["geometrik_tolerans_birim_uyarisi"] == report.geometrik_tolerans_birim_uyarisi


def test_custom_calibration_does_not_compare_raw_geometry_to_standard_unit_ranges(tmp_path):
    doc = ezdxf.new("R2018")
    # A zero header isolates the assertion about custom raw geometry ranges;
    # a supported cm header would correctly conflict with this nonstandard scale.
    doc.header["$INSUNITS"] = 0
    msp = doc.modelspace()
    for x in range(6):
        _rectangle(msp, x * 0.1, 0, 0.006, 0.012, "KOLON")
    source = tmp_path / "custom-scale.dxf"
    doc.saveas(source)
    calibration = kalibrasyon_hesapla((
        KalibrasyonReferansi((0, 0), (0.0002, 0), 1, "cm", "dimension-a", referans_kimligi="a"),
        KalibrasyonReferansi((0, 0), (0, 0.0004), 2, "cm", "dimension-b", referans_kimligi="b"),
    ), "cm")

    report = KatPaftasi(source, kalibrasyon_sonucu=calibration).temizle(tmp_path / "custom-out.dxf")

    assert report.kalibrasyon_durumu == "COKLU_REFERANS_TUTARLI"
    assert report.olcek_ham_birim_per_birim == 0.0002
    assert "BIRIM_KALIBRASYON_METADATA_CELISKISI" not in {item.kod for item in report.bulgular}
    assert any(item.kod == "BIRIM_KULLANICI_KALIBRASYONU" for item in report.bulgular)


def test_identical_column_geometry_on_distinct_layers_is_preserved(tmp_path):
    doc = ezdxf.new("R2018")
    doc.header["$INSUNITS"] = 5
    msp = doc.modelspace()
    lower = _rectangle(msp, 0, 0, 30, 60, "KOLON_ALT")
    upper = _rectangle(msp, 0, 0, 30, 60, "KOLON_UST")
    source = tmp_path / "two-layer-columns.dxf"
    output = tmp_path / "two-layer-columns-out.dxf"
    doc.saveas(source)

    report = KatPaftasi(source, birim_zorla="cm").temizle(output)
    entities = list(ezdxf.readfile(output).modelspace().query("LWPOLYLINE"))

    assert report.kolon_sayisi == 2
    assert report.cakisik_kolon_silinen == 0
    assert {entity.dxf.handle for entity in entities} == {lower.dxf.handle, upper.dxf.handle}
    assert {entity.dxf.layer for entity in entities} == {"KOLON_ALT", "KOLON_UST"}


def test_selected_column_role_can_join_contiguous_loop_edges_across_layers(tmp_path):
    doc = ezdxf.new("R2018")
    doc.header["$INSUNITS"] = 5
    msp = doc.modelspace()
    points = [(0, 0, 0), (30, 0, 0), (30, 60, 0), (0, 60, 0)]
    source_handles = []
    for index in range(4):
        line = msp.add_line(points[index], points[(index + 1) % 4],
                            dxfattribs={"layer": f"KOLON_{index}"})
        source_handles.append(line.dxf.handle)
    source = tmp_path / "mixed-layer-loop.dxf"
    doc.saveas(source)

    report = KatPaftasi(
        source, secimler={"KOLON": [f"KOLON_{i}" for i in range(4)]}, birim_zorla="cm"
    ).temizle(tmp_path / "mixed-layer-loop-out.dxf")

    assert report.kolon_sayisi == 1
    assert report.dikey_elemanlar[0]["geometri_turu"] == "LINE_LOOP"
    assert set(report.dikey_elemanlar[0]["kaynak_handleleri"]) == set(source_handles)
    assert {tuple(point) for point in report.dikey_elemanlar[0]["geometri_noktalari"]} == {
        (0.0, 0.0), (30.0, 0.0), (30.0, 60.0), (0.0, 60.0)
    }


def test_beam_duplicate_suppression_keeps_equal_lines_from_distinct_layers(tmp_path):
    doc = ezdxf.new("R2018")
    doc.header["$INSUNITS"] = 5
    msp = doc.modelspace()
    msp.add_line((0, 0, 3), (500, 0, 4), dxfattribs={"layer": "KIRIS_A"})
    msp.add_line((0, 0, 3), (500, 0, 4), dxfattribs={"layer": "KIRIS_B"})
    source = tmp_path / "cross-layer-beams.dxf"
    output = tmp_path / "cross-layer-beams-out.dxf"
    doc.saveas(source)

    KatPaftasi(source, secimler={"KIRIS": ["KIRIS_A", "KIRIS_B"]}, birim_zorla="cm").temizle(output)
    lines = list(ezdxf.readfile(output).modelspace().query("LINE"))

    assert len(lines) == 2
    assert {line.dxf.layer for line in lines} == {"KIRIS_A", "KIRIS_B"}
    assert {(line.dxf.start.z, line.dxf.end.z) for line in lines} == {(3.0, 4.0)}


def test_beam_analysis_snapping_does_not_rewrite_source_xy_z_or_layer(tmp_path):
    doc = ezdxf.new("R2018")
    doc.header["$INSUNITS"] = 5
    msp = doc.modelspace()
    for x in (0, 500):
        _rectangle(msp, x, 0, 30, 30, "KOLON")
    low = msp.add_line((0.5, -0.4, 7), (499.5, -0.4, 8), dxfattribs={"layer": "KIRIS_ALT"})
    high = msp.add_line((0.5, 0.4, 9), (499.5, 0.4, 10), dxfattribs={"layer": "KIRIS_UST"})
    source_values = {
        line.dxf.handle: (tuple(line.dxf.start), tuple(line.dxf.end), line.dxf.layer)
        for line in (low, high)
    }
    source = tmp_path / "snap-source.dxf"
    output = tmp_path / "snap-output.dxf"
    doc.saveas(source)
    source_hash = hashlib.sha256(source.read_bytes()).digest()

    KatPaftasi(source, secimler={"KOLON": ["KOLON"], "KIRIS": ["KIRIS_ALT", "KIRIS_UST"]},
               birim_zorla="cm").temizle(output)
    out_lines = list(ezdxf.readfile(output).modelspace().query("LINE"))

    assert hashlib.sha256(source.read_bytes()).digest() == source_hash
    assert {
        line.dxf.handle: (tuple(line.dxf.start), tuple(line.dxf.end), line.dxf.layer)
        for line in out_lines
    } == {
        low.dxf.handle: ((0.0, 0.0, 7.0), (500.0, 0.0, 8.0), "KIRIS_ALT"),
        high.dxf.handle: ((0.0, 0.0, 9.0), (500.0, 0.0, 10.0), "KIRIS_UST"),
    }


def test_explicit_same_path_write_remains_supported_and_backup_is_exact(tmp_path):
    doc = ezdxf.new("R2018")
    doc.header["$INSUNITS"] = 5
    msp = doc.modelspace()
    for x in (0, 500):
        _rectangle(msp, x, 0, 30, 30, "KOLON")
    msp.add_line((0.5, -2, 7), (499.5, -2, 8), dxfattribs={"layer": "KIRIS"})
    msp.add_line((0.5, -2, 7), (499.5, -2, 8), dxfattribs={"layer": "KIRIS"})
    msp.add_line((100, 300, 1), (100.5, 300, 1), dxfattribs={"layer": "KIRIS"})
    path = tmp_path / "explicit-in-place.dxf"
    doc.saveas(path)
    original_hash = hashlib.sha256(path.read_bytes()).digest()

    report = KatPaftasi(path, birim_zorla="cm").temizle(path)

    backup = path.with_name(path.name + ".bak")
    assert report.cikis_dosyasi == str(path)
    assert backup.exists()
    assert hashlib.sha256(backup.read_bytes()).digest() == original_hash
    assert hashlib.sha256(path.read_bytes()).digest() != original_hash
    lines = list(ezdxf.readfile(path).modelspace().query('LINE[layer=="KIRIS"]'))
    assert len(lines) == 2  # the exact duplicate is removed; the non-zero short LINE remains
    assert sorted((line.dxf.start.z, line.dxf.end.z) for line in lines) == [(1.0, 1.0), (7.0, 8.0)]
    short = next(line for line in lines if abs(line.dxf.end.x - line.dxf.start.x) == 0.5)
    assert short.dxf.layer == "KIRIS"


def test_api_without_output_path_never_writes_source(tmp_path):
    source = _six_column_plan(tmp_path / "source-no-default-write.dxf", insunits=5)
    before = hashlib.sha256(source.read_bytes()).digest()
    drawing = KatPaftasi(source, birim_zorla="cm")

    import pytest
    with pytest.raises(ValueError, match="ayrı bir yol belirtin"):
        drawing.temizle()
    with pytest.raises(ValueError, match="ayrı bir yol belirtin"):
        drawing.aks_uret()

    assert hashlib.sha256(source.read_bytes()).digest() == before
    assert not source.with_name(source.name + ".bak").exists()


def test_single_reference_calibration_does_not_run_physical_prescreen(tmp_path):
    doc = ezdxf.new("R2018")
    doc.header["$INSUNITS"] = 0
    _rectangle(doc.modelspace(), 0, 0, 2, 2, "KOLON")
    source = tmp_path / "single-reference.dxf"
    doc.saveas(source)
    calibration = kalibrasyon_hesapla((KalibrasyonReferansi(
        (0, 0), (2, 0), 2, "cm", "single", referans_kimligi="single"
    ),), "cm")

    report = KatPaftasi(source, kalibrasyon_sonucu=calibration, kapsam_onayli=True).temizle(tmp_path / "single-out.dxf")

    assert report.kalibrasyon_durumu == "TEK_REFERANS"
    assert report.fiziksel_on_kontrol_durumu == "DEGERLENDIRILEMEDI"
    assert any(item.kod == "FIZIKSEL_OLCEK_DOGRULANAMADI" for item in report.bulgular)
    assert "KOLON_MIN_KESIT" not in {item.kod for item in report.bulgular}


def test_conflicting_scale_also_gates_wall_physical_thickness_prescreen(tmp_path):
    doc = ezdxf.new("R2018")
    doc.header["$INSUNITS"] = 4
    msp = doc.modelspace()
    for x in range(6):
        _rectangle(msp, x * 500, 0, 30, 60, "KOLON")
    _rectangle(msp, 2500, 300, 20, 200, "PERDE")
    source = tmp_path / "conflicting-wall-scale.dxf"
    doc.saveas(source)

    report = KatPaftasi(source, birim_zorla="mm").temizle(tmp_path / "conflicting-wall-scale-out.dxf")

    codes = {item.kod for item in report.bulgular}
    assert report.fiziksel_on_kontrol_durumu == "DEGERLENDIRILEMEDI"
    assert "PERDE_KALINLIK_YETERSIZ" not in codes
    wall_measurements = [item for item in report.bulgular if item.kod == "PERDE_FIZIKSEL_OLCU_DEGERLENDIRILEMEDI"]
    assert wall_measurements
    assert all(item.detay["fiziksel_birim"] is None for item in wall_measurements)
    assert all(item.detay["kontrol_turu"] == "DEGERLENDIRILEMEDI" for item in wall_measurements)


def test_unsupported_nonzero_insunits_does_not_authorize_physical_prescreen(tmp_path):
    doc = ezdxf.new("R2018")
    doc.header["$INSUNITS"] = 1  # DXF inch code is outside the supported mm/cm/m set.
    _rectangle(doc.modelspace(), 0, 0, 20, 60, "KOLON")
    source = tmp_path / "unsupported-inch-header.dxf"
    doc.saveas(source)

    report = KatPaftasi(source, birim_zorla="mm").temizle(tmp_path / "unsupported-inch-out.dxf")

    assert any(item.kod == "BIRIM_BASLIK_DESTEKLENMIYOR" for item in report.bulgular)
    assert report.fiziksel_on_kontrol_durumu == "DEGERLENDIRILEMEDI"
    assert "KOLON_MIN_KESIT" not in {item.kod for item in report.bulgular}
