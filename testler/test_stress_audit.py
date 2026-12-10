"""Check the synthetic audit's entity count and full-report repeatability."""
import importlib.util
import json
from pathlib import Path

import ezdxf


def test_synthetic_audit_counts_source_hash_and_repeated_reports(tmp_path):
    spec = importlib.util.spec_from_file_location(
        "stress_audit", Path(__file__).resolve().parents[1] / "tools" / "stress_audit.py")
    audit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(audit)
    source = tmp_path / "synthetic.dxf"
    generated = audit.generate(source, 300)
    assert generated["modelspace_entities"] == 300
    assert len(ezdxf.readfile(source).modelspace()) == 300
    output = tmp_path / "analysis"
    output.mkdir()
    audit.analyze(source, output, 2, False)
    result = json.loads((output / "result.json").read_text(encoding="utf-8"))
    assert result["consistent"]
    assert len(result["repeats"]) == 2
    assert audit.digest(source) == generated["sha256"]
    for item in result["repeats"]:
        assert item["source_sha_unchanged"]
        assert item["counts"]["kolon_sayisi"] == 9
        assert item["counts"]["kiris_sayisi"] == 3
        assert item["counts"]["perde_sayisi"] == 3
