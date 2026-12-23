import hashlib
import json
import subprocess
from pathlib import Path

import ezdxf
import pytest

import pafta.kat as kat_mod
import pafta.dwg_okuyucu as dwg_mod
from pafta.kat import KatPaftasi
from pafta.dwg_okuyucu import DwgDonusumHatasi


class _TempOwner:
    def __init__(self):
        self.cleaned = False

    def cleanup(self):
        self.cleaned = True


def test_dwg_reader_is_explicit_and_reports_provenance_without_touching_source(tmp_path, monkeypatch):
    source = tmp_path / "source.dwg"
    source.write_bytes(b"DWG fixture placeholder")
    original_hash = hashlib.sha256(source.read_bytes()).hexdigest()
    converted = tmp_path / "converted.dxf"
    doc = ezdxf.new()
    doc.header["$INSUNITS"] = 4
    doc.saveas(converted)
    owner = _TempOwner()
    summary = {
        "reader": "ACadSharp", "source_commit": "d7fd6b0", "status": "converted_with_warnings",
        "insunits": 4, "warning_count": 1, "warning_counts": {"Warning": 1},
        "warning_samples": {"Warning": "non-geometric metadata notice"},
        "entity_count_scope_note": "not proof of geometry loss",
    }
    monkeypatch.setattr(kat_mod, "acadsharp_belge_hazirla",
                        lambda _: (owner, converted, summary, ezdxf.readfile(converted)))

    with pytest.raises(ValueError, match="açıkça seçin"):
        KatPaftasi(source, birim_zorla="mm")

    pafta = KatPaftasi(source, birim_zorla="mm", dwg_okuyucu="acadsharp")
    report = pafta.temizle(tmp_path / "result.dxf")
    assert report.dwg_okuyucu_ozeti["source_commit"] == "d7fd6b0"
    assert "not proof of geometry loss" in report.dwg_okuyucu_ozeti["entity_count_scope_note"]
    assert json.loads(report.to_json())["dwg_okuyucu_ozeti"]["reader"] == "ACadSharp"
    assert [item.kod for item in report.bulgular].count("DWG_DONUSTURULDU") == 1
    assert any(item.kod == "DWG_OKUYUCU_UYARISI" for item in report.bulgular)
    assert report.birim_insunits_kodu == 4
    assert hashlib.sha256(source.read_bytes()).hexdigest() == original_hash

    with pytest.raises(ValueError, match="çıkış yolu belirtin"):
        pafta.temizle()
    with pytest.raises(ValueError, match=r"\.dxf olmalıdır"):
        pafta.aks_uret(source)
    pafta.close()
    assert owner.cleaned


def test_dxf_input_keeps_existing_path_and_does_not_call_dwg_reader(tmp_path, monkeypatch):
    source = tmp_path / "input.dxf"
    ezdxf.new().saveas(source)

    def fail(_):
        raise AssertionError("DXF path must not call the optional DWG reader")

    monkeypatch.setattr(kat_mod, "acadsharp_belge_hazirla", fail)
    pafta = KatPaftasi(source, birim_zorla="mm")
    assert pafta.dwg_okuyucu is None
    assert pafta.dwg_okuyucu_ozeti is None


def test_dwgs_are_not_accepted_as_acadsharp_output_files(tmp_path, monkeypatch):
    source = tmp_path / "input.dwg"
    source.write_bytes(b"unchanged")
    converted = tmp_path / "converted.dxf"
    ezdxf.new().saveas(converted)
    monkeypatch.setattr(
        kat_mod,
        "acadsharp_belge_hazirla",
        lambda _: (_TempOwner(), converted, {"reader": "ACadSharp", "status": "converted", "warning_counts": {}},
                   ezdxf.readfile(converted)),
    )
    pafta = KatPaftasi(source, birim_zorla="mm", dwg_okuyucu="acadsharp")
    with pytest.raises(ValueError, match=r"\.dxf olmalıdır"):
        pafta.temizle(source)
    alias = tmp_path / "alias.dxf"
    alias.symlink_to(source)
    with pytest.raises(ValueError, match="aynı dosyaya"):
        pafta.temizle(alias)
    assert source.read_bytes() == b"unchanged"
    pafta.close()


def test_critical_reader_notice_blocks_partial_dwg_conversion(tmp_path, monkeypatch):
    source = tmp_path / "broken.dwg"
    source.write_bytes(b"unchanged")
    payload = {
        "status": "reader_error",
        "notices": [{"type": "Error", "message": "Could not read graphical entity"}],
    }
    monkeypatch.setattr(dwg_mod, "_acadsharp_command", lambda: ["reader-test-double"])
    monkeypatch.setattr(
        dwg_mod.subprocess,
        "run",
        lambda *args, **kwargs: subprocess.CompletedProcess(args[0], 2, json.dumps(payload), ""),
    )

    with pytest.raises(DwgDonusumHatasi, match="Could not read graphical entity"):
        dwg_mod.acadsharp_dxf_hazirla(source)
    assert source.read_bytes() == b"unchanged"


@pytest.mark.parametrize(
    ("status", "exit_code"),
    [("converted", 3), ("writer_error", 0), ("failed", 0), ("converted", 2)],
)
def test_dwg_sidecar_status_and_exit_must_agree(tmp_path, monkeypatch, status, exit_code):
    source = tmp_path / f"protocol-{status}-{exit_code}.dwg"
    source.write_bytes(b"unchanged")
    payload = {"status": status, "notices": []}
    monkeypatch.setattr(dwg_mod, "_acadsharp_command", lambda: ["reader-test-double"])
    monkeypatch.setattr(
        dwg_mod.subprocess,
        "run",
        lambda *args, **kwargs: subprocess.CompletedProcess(args[0], exit_code, json.dumps(payload), ""),
    )

    with pytest.raises(DwgDonusumHatasi, match="güvenli biçimde tamamlanmadı"):
        dwg_mod.acadsharp_dxf_hazirla(source)
    assert source.read_bytes() == b"unchanged"


def _mock_acadsharp_conversion(monkeypatch, output_entities, source_types,
                               source_block_types=None, source_block_count=0, notices=()):
    monkeypatch.setattr(dwg_mod, "_acadsharp_command", lambda: ["reader-test-double"])

    def run(command, **kwargs):
        target = command[-1]
        doc = ezdxf.new()
        doc.header["$INSUNITS"] = 0
        doc.header["$MEASUREMENT"] = 0
        for kind in output_entities:
            if kind == "LINE":
                doc.modelspace().add_line((0, 0), (1, 1))
        doc.saveas(target)
        payload = {
            "status": "converted", "notices": list(notices), "insunits": 0, "measurement": 0,
            "protocolVersion": 1,
            "entityCount": sum(source_types.values()),
            "modelspaceTypeCounts": source_types,
            "blockDefinitionCount": source_block_count,
            "blockEntityTypeCounts": source_block_types or {},
        }
        return subprocess.CompletedProcess(command, 0, json.dumps(payload), "")

    monkeypatch.setattr(dwg_mod.subprocess, "run", run)


def test_dwg_type_count_detects_critical_modelspace_geometry_loss(tmp_path, monkeypatch):
    source = tmp_path / "source.dwg"
    source.write_bytes(b"unchanged")
    _mock_acadsharp_conversion(monkeypatch, [], {"LINE": 1})

    with pytest.raises(DwgDonusumHatasi, match="modelspace geometrik nesne türü sayısı azaldı"):
        dwg_mod.acadsharp_dxf_hazirla(source)
    assert source.read_bytes() == b"unchanged"


def test_dwg_block_inventory_detects_missing_block_geometry(tmp_path, monkeypatch):
    source = tmp_path / "block-loss.dwg"
    source.write_bytes(b"unchanged")
    _mock_acadsharp_conversion(
        monkeypatch, [], {}, {"LINE": 1}, source_block_count=1,
    )

    with pytest.raises(DwgDonusumHatasi, match="blok geometrik envanteri azaldı"):
        dwg_mod.acadsharp_dxf_hazirla(source)
    assert source.read_bytes() == b"unchanged"


def test_dwg_matching_type_counts_are_partial_evidence_not_equivalence(tmp_path, monkeypatch):
    source = tmp_path / "source.dwg"
    source.write_bytes(b"unchanged")
    _mock_acadsharp_conversion(monkeypatch, ["LINE"], {"LINE": 1})

    owner, output, report = dwg_mod.acadsharp_dxf_hazirla(source)
    assert report["geometry_equivalence"] == "PARTIAL_COUNTS_ONLY"
    assert report["source_modelspace_entity_type_counts"] == {"LINE": 1}
    assert report["dxf_modelspace_entity_type_counts"] == {"LINE": 1}
    assert report["reader_protocol_version"] == 1
    assert report["source_block_entity_type_counts"] == {}
    assert report["requires_review"] is True
    assert "do not prove" in report["entity_count_scope_note"]
    owner.cleanup()
    assert source.read_bytes() == b"unchanged"


@pytest.mark.parametrize("payload", [
    {"status": "converted", "notices": [], "entityCount": 1},
    {"status": "converted", "notices": [], "protocolVersion": 0,
     "entityCount": 1, "modelspaceTypeCounts": {"LINE": 1},
     "blockDefinitionCount": 0, "blockEntityTypeCounts": {}},
    {"status": "converted", "notices": [], "protocolVersion": 1,
     "entityCount": 2, "modelspaceTypeCounts": {"LINE": 1},
     "blockDefinitionCount": 0, "blockEntityTypeCounts": {}},
])
def test_dwg_conversion_rejects_missing_or_inconsistent_inventory_protocol(tmp_path, monkeypatch, payload):
    source = tmp_path / "old-sidecar.dwg"
    source.write_bytes(b"unchanged")
    monkeypatch.setattr(dwg_mod, "_acadsharp_command", lambda: ["reader-test-double"])

    def run(command, **kwargs):
        output = ezdxf.new()
        output.header["$INSUNITS"] = 0
        output.header["$MEASUREMENT"] = 0
        output.modelspace().add_line((0, 0), (1, 1))
        output.saveas(command[-1])
        return subprocess.CompletedProcess(command, 0, json.dumps(payload), "")

    monkeypatch.setattr(dwg_mod.subprocess, "run", run)
    with pytest.raises(DwgDonusumHatasi, match="eski veya tutarsız envanter protokolü"):
        dwg_mod.acadsharp_dxf_hazirla(source)
    assert source.read_bytes() == b"unchanged"


def test_unreadable_dimstyle_is_reported_not_hidden(tmp_path, monkeypatch):
    """Real foreign sheet (G09) was rejected for one unreadable DIMSTYLE.

    The sidecar now reports it as a non-blocking DegradedStyle notice; the
    conversion is accepted but the notice stays visible and review is required.
    """
    source = tmp_path / "source.dwg"
    source.write_bytes(b"unchanged")
    notice = {"type": "DegradedStyle", "message": "Could not read DIMSTYLE with handle: 137750"}
    _mock_acadsharp_conversion(monkeypatch, ["LINE"], {"LINE": 1}, notices=[notice])
    owner, output, report = dwg_mod.acadsharp_dxf_hazirla(source)
    assert report["status"] == "converted_with_warnings"
    assert report["requires_review"] is True
    assert any(d.get("type", d.get("kind")) == "DegradedStyle" or "DIMSTYLE" in str(d)
               for d in report["warning_details"])
    owner.cleanup()
    assert source.read_bytes() == b"unchanged"


def test_unreadable_layout_is_reported_not_hidden(tmp_path, monkeypatch):
    """A real Sta4CAD export written by another DWG library was rejected for
    two unreadable LAYOUT (page setup) records (public dataset, docs §90).

    The sidecar reports them as non-blocking DegradedLayout notices; model
    space is still inventoried and compared, and review is required.
    """
    source = tmp_path / "sta4cad_export.dwg"
    source.write_bytes(b"unchanged")
    notices = [{"type": "DegradedLayout", "message": "Could not read LAYOUT with handle: 30"},
               {"type": "DegradedLayout", "message": "Could not read LAYOUT with handle: 34"}]
    _mock_acadsharp_conversion(monkeypatch, ["LINE"], {"LINE": 1}, notices=notices)
    owner, output, report = dwg_mod.acadsharp_dxf_hazirla(source)
    assert report["status"] == "converted_with_warnings"
    assert report["requires_review"] is True
    assert report["warning_counts"] == {"DegradedLayout": 2}
    owner.cleanup()
    assert source.read_bytes() == b"unchanged"


def test_degraded_layout_does_not_hide_a_geometry_loss(tmp_path, monkeypatch):
    source = tmp_path / "sta4cad_export.dwg"
    source.write_bytes(b"unchanged")
    _mock_acadsharp_conversion(monkeypatch, [], {"LINE": 1},
                               notices=[{"type": "DegradedLayout", "message": "Could not read LAYOUT with handle: 30"}])
    with pytest.raises(DwgDonusumHatasi, match="modelspace geometrik nesne türü sayısı azaldı"):
        dwg_mod.acadsharp_dxf_hazirla(source)
    assert source.read_bytes() == b"unchanged"


def _mock_table_conversion(monkeypatch, output_inserts, source_inserts):
    monkeypatch.setattr(dwg_mod, "_acadsharp_command", lambda: ["reader-test-double"])

    def run(command, **kwargs):
        doc = ezdxf.new()
        doc.header["$INSUNITS"] = 0
        doc.header["$MEASUREMENT"] = 0
        doc.blocks.new("*T2").add_line((0, 0), (10, 0))  # the table's display block stays, unreferenced
        doc.blocks.new("DETAY").add_line((0, 0), (5, 5))
        doc.modelspace().add_line((0, 0), (1, 1))
        for i in range(output_inserts):
            doc.modelspace().add_blockref("DETAY", (i * 10, 0))
        doc.saveas(command[-1])
        payload = {
            "status": "converted", "insunits": 0, "measurement": 0, "protocolVersion": 1,
            "notices": [{"type": "TableNotAnalysed",
                         "message": "ACAD_TABLE 1985 in *Model_Space (display block *T2, 1 entities) is a table, "
                                    "not drawing geometry; it is left out of the DXF given to the analysis"}],
            "entityCount": 2 + source_inserts,
            "modelspaceTypeCounts": {"LINE": 1, "ACAD_TABLE": 1, **({"INSERT": source_inserts} if source_inserts else {})},
            "blockDefinitionCount": 2, "blockEntityTypeCounts": {"LINE": 2},
        }
        return subprocess.CompletedProcess(command, 0, json.dumps(payload), "")

    monkeypatch.setattr(dwg_mod.subprocess, "run", run)


def test_table_left_out_of_analysis_is_reported(tmp_path, monkeypatch):
    """ACAD_TABLE is left out of the analysed DXF (the DXF path ignores tables too).

    The source inventory still lists the table: the report shows a
    non-critical ACAD_TABLE difference and the notice, and review is required.
    """
    source = tmp_path / "with_table.dwg"
    source.write_bytes(b"unchanged")
    _mock_table_conversion(monkeypatch, output_inserts=1, source_inserts=1)
    owner, output, report = dwg_mod.acadsharp_dxf_hazirla(source)
    assert report["status"] == "converted_with_warnings"
    assert report["requires_review"] is True
    assert report["warning_counts"] == {"TableNotAnalysed": 1}
    farklar = {d["entity_type"]: d["delta"] for d in report["comparable_entity_type_differences"]}
    assert farklar == {"ACAD_TABLE": -1}
    assert report["critical_modelspace_geometry_losses"] == []
    owner.cleanup()
    assert source.read_bytes() == b"unchanged"


def test_table_notice_does_not_mask_a_dropped_insert(tmp_path, monkeypatch):
    """A table being left out must not hide another INSERT the writer dropped (code review, §90)."""
    source = tmp_path / "with_table.dwg"
    source.write_bytes(b"unchanged")
    _mock_table_conversion(monkeypatch, output_inserts=1, source_inserts=2)
    with pytest.raises(DwgDonusumHatasi, match="modelspace geometrik nesne türü sayısı azaldı"):
        dwg_mod.acadsharp_dxf_hazirla(source)
    assert source.read_bytes() == b"unchanged"


def test_sidecar_source_keeps_the_degradations_narrow():
    """The bridge downgrades only these exact reader messages and notice types; other errors still block."""
    kaynak = (Path(dwg_mod.__file__).resolve().parent / "dwg_sidecar" / "Program.cs").read_text(encoding="utf-8")
    assert 'message.StartsWith("Could not read LAYOUT with handle", StringComparison.Ordinal)' in kaynak
    assert 'type = "DegradedLayout";' in kaynak
    assert "OfType<ACadSharp.Entities.TableEntity>()" in kaynak
    # Only these three notice types are exempted before the message is looked at.
    muaf = kaynak[kaynak.index("static bool IsBlockingNotice"):]
    muaf = muaf[:muaf.index("return false;")]
    import re as _re
    assert set(_re.findall(r'notice\.Type\.Equals\("([A-Za-z]+)"', muaf)) == {"DegradedStyle", "DegradedLayout",
                                                                              "TableNotAnalysed"}
    # The table notice's own text must not contain a word that makes any notice blocking.
    bildirim = kaynak[kaynak.index('new ReaderNotice("TableNotAnalysed",'):]
    bildirim = bildirim[:bildirim.index("));")]
    for kelime in ("UnknownEntity", "Entity not implemented", "Could not read", "Failed to parse"):
        assert kelime not in bildirim


def test_sidecar_reports_the_source_entity_count_taken_before_tables_are_left_out():
    """entityCount must reconcile with modelspaceTypeCounts, which describe the DWG as read.

    A count read after the tables were removed made every sheet with a table fail the
    protocol check (two real sheets, docs §90); the mocked tests above cannot see that.
    """
    kaynak = (Path(dwg_mod.__file__).resolve().parent / "dwg_sidecar" / "Program.cs").read_text(encoding="utf-8")
    govde = kaynak[kaynak.index("var document = DwgReader.Read(input, Notify);"):kaynak.index("catch (Exception ex)")]
    sayim = govde.index("var entityCount = document.Entities.Count;")
    assert sayim < govde.index("var modelspaceTypeCounts = document.Entities")
    assert sayim < govde.index("TablolariAnalizdenCikar(document);")
    assert "document.Entities.Count" not in govde[sayim + len("var entityCount = document.Entities.Count;"):]
    assert govde.count("Convert.ToInt32(document.Header.MeasurementUnits), entityCount,") == 3


@pytest.mark.parametrize('payload', [None, [], {'status': 'converted', 'notices': [None]},
                                     {'status': 'converted', 'notices': 'bad notice'}])
def test_invalid_reader_json_shape_is_controlled_and_cleaned(tmp_path, monkeypatch, payload):
    source = tmp_path / 'source.dwg'
    source.write_bytes(b'unchanged synthetic source')
    owner = _TempOwner()
    owner.name = str(tmp_path / 'reader-output')
    monkeypatch.setattr(dwg_mod.tempfile, 'TemporaryDirectory', lambda **kwargs: owner)
    monkeypatch.setattr(dwg_mod, '_acadsharp_command', lambda: ['reader-test-double'])
    monkeypatch.setattr(dwg_mod.subprocess, 'run', lambda *args, **kwargs:
                        subprocess.CompletedProcess([], 0, json.dumps(payload), ''))
    with pytest.raises(DwgDonusumHatasi, match='sonucu okunamadı'):
        dwg_mod.acadsharp_belge_hazirla(source)
    assert owner.cleaned
    assert source.read_bytes() == b'unchanged synthetic source'


def test_reader_process_is_terminated_and_tempdir_cleaned_on_cancel(tmp_path, monkeypatch):
    import sys
    import threading
    import time

    source = tmp_path / "source.dwg"
    source.write_bytes(b"synthetic source")
    real_tempdir = dwg_mod.tempfile.TemporaryDirectory
    owners = []

    def tempdir(**kwargs):
        owner = real_tempdir(dir=tmp_path, **kwargs)
        owners.append(owner)
        return owner

    monkeypatch.setattr(dwg_mod.tempfile, "TemporaryDirectory", tempdir)
    monkeypatch.setattr(dwg_mod, "_acadsharp_command", lambda: [
        sys.executable, "-c", "import time; time.sleep(30)"
    ])
    cancelled = threading.Event()
    errors = []

    def convert():
        try:
            dwg_mod.acadsharp_belge_hazirla(source, timeout=10, cancel_event=cancelled)
        except Exception as exc:
            errors.append(exc)

    started = time.monotonic()
    thread = threading.Thread(target=convert)
    thread.start()
    time.sleep(0.15)
    cancelled.set()
    thread.join(2)
    assert not thread.is_alive()
    assert errors and "iptal edildi" in str(errors[0])
    assert time.monotonic() - started < 2
    assert owners and all(not __import__("pathlib").Path(owner.name).exists() for owner in owners)


def test_conversion_is_reused_only_for_identical_source_bytes_and_checks_still_run(tmp_path, monkeypatch):
    """Opt-in reuse of the sidecar output (docs §80): same bytes, same checks; never across different bytes."""
    source = tmp_path / "source.dwg"
    source.write_bytes(b"first")
    _mock_acadsharp_conversion(monkeypatch, ["LINE"], {"LINE": 1})
    asil = dwg_mod.subprocess.run
    cagri = []
    monkeypatch.setattr(dwg_mod.subprocess, "run", lambda command, **kw: (cagri.append(command[-1]), asil(command, **kw))[1])

    for _ in range(2):          # off by default: every call converts
        owner, _out, _rep = dwg_mod.acadsharp_dxf_hazirla(source)
        owner.cleanup()
    assert len(cagri) == 2

    dwg_mod.donusum_onbellegini_ac(True)
    try:
        raporlar = []
        for _ in range(3):
            owner, out, rep = dwg_mod.acadsharp_dxf_hazirla(source)
            assert Path(out).is_file() and len(ezdxf.readfile(out).modelspace()) == 1
            raporlar.append(rep)
            owner.cleanup()
        assert len(cagri) == 3                      # one conversion for three reads
        assert raporlar[0] == raporlar[1] == raporlar[2]
        source.write_bytes(b"second")               # other bytes: converted again
        owner, _out, _rep = dwg_mod.acadsharp_dxf_hazirla(source)
        owner.cleanup()
        assert len(cagri) == 4
        # the checks on the converted output still run on a reused conversion
        _mock_acadsharp_conversion(monkeypatch, [], {"LINE": 1})
        source.write_bytes(b"third")
        for _ in range(2):
            with pytest.raises(DwgDonusumHatasi, match="modelspace geometrik nesne türü sayısı azaldı"):
                dwg_mod.acadsharp_dxf_hazirla(source)
    finally:
        dwg_mod.donusum_onbellegini_ac(False)
    assert dwg_mod._DONUSUM_ONBELLEGI["dizin"] is None


def test_stored_conversion_is_dropped_when_tampered_reader_changes_or_source_races(tmp_path, monkeypatch):
    source = tmp_path / "source.dwg"
    source.write_bytes(b"first")
    _mock_acadsharp_conversion(monkeypatch, ["LINE"], {"LINE": 1})
    asil = dwg_mod.subprocess.run
    cagri = []
    yaris = {"acik": False}

    def run(command, **kw):
        cagri.append(command[0])
        if yaris["acik"]:
            source.write_bytes(b"rewritten while the reader ran")
        return asil(command, **kw)
    monkeypatch.setattr(dwg_mod.subprocess, "run", run)

    def oku():
        owner, _out, _rep = dwg_mod.acadsharp_dxf_hazirla(source)
        owner.cleanup()

    dwg_mod.donusum_onbellegini_ac(True)
    try:
        oku(); oku()
        assert len(cagri) == 1
        saklanan = Path(dwg_mod._DONUSUM_ONBELLEGI["dizin"].name)
        with (saklanan / "converted.dxf").open("ab") as f:      # stored file altered on disk
            f.write(b"\n")
        oku()
        assert len(cagri) == 2 and not saklanan.exists()          # converted again, old store removed
        monkeypatch.setattr(dwg_mod, "_acadsharp_command", lambda: ["other-reader"])
        oku()
        assert cagri[-1] == "other-reader" and len(cagri) == 3    # another reader never reuses
        yaris["acik"] = True
        source.write_bytes(b"second")
        oku()
        assert len(cagri) == 4
        assert dwg_mod._DONUSUM_ONBELLEGI["sha"] != dwg_mod._donusum_anahtari(source, ["other-reader", "convert"])
        yaris["acik"] = False
        oku()
        assert len(cagri) == 5                                    # the raced conversion was not stored
        son = Path(dwg_mod._DONUSUM_ONBELLEGI["dizin"].name)
    finally:
        dwg_mod.donusum_onbellegini_ac(False)
    assert not son.exists() and dwg_mod._DONUSUM_ONBELLEGI["dizin"] is None
