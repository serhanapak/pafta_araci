"""GUI reuses its parsed display document for region analysis.

The analysis must give the same report as a fresh parse and must leave the
shared document untouched (ezdxf's Importer writes to source table entries).
"""
import dataclasses
import io
import json

import ezdxf
import pytest

from pafta.kat import KatPaftasi


def _plan(path):
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 5
    doc.layers.add("KOLON")
    doc.layers.add("KIRIS")
    msp = doc.modelspace()
    for x in (0, 500, 1000):
        for y in (0, 400):
            msp.add_lwpolyline([(x, y), (x + 30, y), (x + 30, y + 50), (x, y + 50)],
                               close=True, dxfattribs={"layer": "KOLON"})
    for y in (10, 40):
        msp.add_line((30, y), (500, y), dxfattribs={"layer": "KIRIS"})
    msp.add_text("K101 30/50", dxfattribs={"layer": "KIRIS", "insert": (200, 60), "height": 10})
    doc.saveas(path)


def _rapor(report):
    data = dataclasses.asdict(report)
    for key in list(data):
        if "sure" in key or "bellek" in key or key == "dosya_adi":
            data.pop(key)
    return json.dumps(data, sort_keys=True, default=str)


def _icerik(doc):
    stream = io.StringIO()
    doc.write(stream)
    skip = {"$TDCREATE", "$TDUPDATE", "$VERSIONGUID", "$TDINDWG", "$TDUSRTIMER"}
    lines = stream.getvalue().splitlines()
    kept, drop_next = [], 0
    for index, line in enumerate(lines):
        if drop_next:
            drop_next -= 1
            continue
        if line.strip() in skip:
            drop_next = 2
            continue
        kept.append(line)
    return "\n".join(kept[:-30])


def test_paylasilan_belge_ayni_rapor_ve_kaynak_degismez(tmp_path):
    src = tmp_path / "plan.dxf"
    _plan(src)
    region = (-100.0, -100.0, 1200.0, 600.0)
    secim = {"KOLON": ["KOLON"], "KIRIS": ["KIRIS"], "PERDE": [], "AKS": []}
    with KatPaftasi(src, birim_zorla="cm", secimler=secim, analiz_bolgesi=region) as sheet:
        expected = _rapor(sheet.temizle(tmp_path / "out.dxf"))

    shared = ezdxf.readfile(src)
    before = _icerik(shared)
    layer_owner = shared.layers.get("KOLON").doc
    for _ in range(2):
        with KatPaftasi(src, birim_zorla="cm", secimler=secim, analiz_bolgesi=region,
                        kaynak_belge=shared) as sheet:
            assert _rapor(sheet.temizle(tmp_path / "out.dxf")) == expected
    assert shared.layers.get("KOLON").doc is layer_owner
    assert _icerik(shared) == before


def test_paylasilan_belge_bolgesiz_reddedilir(tmp_path):
    src = tmp_path / "plan.dxf"
    _plan(src)
    with pytest.raises(ValueError):
        KatPaftasi(src, birim_zorla="cm", kaynak_belge=ezdxf.readfile(src))


def test_paylasilan_belge_tek_plan_beyani(tmp_path):
    src = tmp_path / "plan.dxf"
    _plan(src)
    secim = {"KOLON": ["KOLON"], "KIRIS": ["KIRIS"], "PERDE": [], "AKS": []}
    with KatPaftasi(src, birim_zorla="cm", secimler=secim, kapsam_onayli=True) as sheet:
        expected = _rapor(sheet.temizle(tmp_path / "out.dxf"))
    shared = ezdxf.readfile(src)
    before = _icerik(shared)
    with KatPaftasi(src, birim_zorla="cm", secimler=secim, kapsam_onayli=True,
                    kaynak_belge=shared) as sheet:
        report = sheet.temizle(tmp_path / "out.dxf")
    assert _rapor(report) == expected
    assert any(b.kod == "TEK_PLAN_TUM_CIZIM_BOLGESI" for b in report.bulgular)
    assert _icerik(shared) == before
