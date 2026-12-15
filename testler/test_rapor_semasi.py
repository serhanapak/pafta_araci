"""The JSON report keeps the documented shape (docs/rapor_semasi_<version>.json).

A renamed or removed field breaks consumers silently (the GUI and scripts read
them with .get()); this test makes such a change fail loudly. Changing the
shape means bumping RAPOR_SEMA_SURUMU and the schema file together.
"""
import json
from pathlib import Path

import ezdxf
import pytest

from pafta.kat import KatPaftasi
from pafta.rapor import RAPOR_SEMA_SURUMU

SEMA = json.loads((Path(__file__).resolve().parents[1] / "docs" / f"rapor_semasi_{RAPOR_SEMA_SURUMU}.json")
                  .read_text(encoding="utf-8"))
_TURLER = {"null": type(None), "boolean": bool, "string": str, "array": list, "object": dict}


def _tur_uyar(deger, tur):
    if tur == "integer":
        return isinstance(deger, int) and not isinstance(deger, bool)
    if tur == "number":
        return isinstance(deger, (int, float)) and not isinstance(deger, bool)
    return isinstance(deger, _TURLER[tur])


def _dogrula(deger, sema, yol="$"):
    """Small subset of JSON Schema: type, const, required, properties, items, minimum."""
    hatalar = []
    if "const" in sema and deger != sema["const"]:
        hatalar.append(f"{yol}: {deger!r} != {sema['const']!r}")
    if "type" in sema:
        turler = sema["type"] if isinstance(sema["type"], list) else [sema["type"]]
        if not any(_tur_uyar(deger, t) for t in turler):
            hatalar.append(f"{yol}: type {type(deger).__name__} not in {turler}")
            return hatalar
    if "minimum" in sema and isinstance(deger, (int, float)) and deger < sema["minimum"]:
        hatalar.append(f"{yol}: {deger} < {sema['minimum']}")
    if isinstance(deger, dict):
        for anahtar in sema.get("required", ()):
            if anahtar not in deger:
                hatalar.append(f"{yol}: missing {anahtar}")
        for anahtar, alt in sema.get("properties", {}).items():
            if anahtar in deger:
                hatalar += _dogrula(deger[anahtar], alt, f"{yol}.{anahtar}")
    if isinstance(deger, list) and "items" in sema:
        for i, oge in enumerate(deger):
            hatalar += _dogrula(oge, sema["items"], f"{yol}[{i}]")
    return hatalar


def _rapor(yol, tmp_path, **kw):
    with KatPaftasi(str(yol), kapsam_onayli=True, **kw) as p:
        return json.loads(p.temizle(str(tmp_path / "o.dxf")).to_json())


@pytest.mark.parametrize("kod,profil", [("TR", "TBDY2018"), ("SV", "EN1998-1")])
def test_demo_report_matches_schema(kod, profil, tmp_path):
    import importlib.util
    kok = Path(__file__).resolve().parents[1]
    spec = importlib.util.spec_from_file_location("demo_uret", kok / "ornek_pafta" / "demo" / "uret.py")
    uret = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(uret)
    gt = uret.pafta(kod, tmp_path)
    assert _dogrula(_rapor(tmp_path / gt["dosya"], tmp_path, yonetmelik=profil), SEMA) == []


def test_empty_drawing_report_matches_schema(tmp_path):
    yol = tmp_path / "bos.dxf"
    ezdxf.new().saveas(yol)
    assert _dogrula(_rapor(yol, tmp_path, birim_zorla="cm"), SEMA) == []


def test_validator_reports_a_renamed_field():
    rapor = {"sema_surumu": RAPOR_SEMA_SURUMU}
    assert any("missing" in h for h in _dogrula(rapor, SEMA))


def test_every_top_level_field_is_in_the_schema(tmp_path):
    """A field added to the report without the schema (and its version) following is a
    silent contract change: three fields had been added under "1.0" before this test."""
    yol = tmp_path / "bos.dxf"
    ezdxf.new().saveas(yol)
    rapor = _rapor(yol, tmp_path, birim_zorla="cm")
    assert sorted(set(rapor) - set(SEMA["properties"])) == []
    assert SEMA["properties"]["sema_surumu"] == {"const": RAPOR_SEMA_SURUMU}


def test_previous_schema_is_kept_and_only_grew():
    for eski in ("1.0", "1.1", "1.2", "1.3", "1.4"):
        onceki = json.loads((Path(__file__).resolve().parents[1] / "docs" / f"rapor_semasi_{eski}.json").read_text(encoding="utf-8"))
        assert set(onceki["required"]) <= set(SEMA["required"])
        for ad, tanim in onceki["properties"].items():
            if ad != "sema_surumu":
                assert SEMA["properties"][ad] == tanim, (eski, ad)
