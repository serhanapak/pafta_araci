"""Validate the bundled DWG adapter from the frozen app, on a synthetic DWG."""
import hashlib
import json
from pathlib import Path


def kontrol(source: str, output: str) -> int:
    from pafta.dwg_okuyucu import acadsharp_belge_hazirla, _acadsharp_command
    target = Path(output)
    target.mkdir(parents=True, exist_ok=True)
    source = Path(source)
    result = {}
    try:
        before = hashlib.sha256(source.read_bytes()).digest()
        result["reader_is_bundled"] = "publish" in str(Path(_acadsharp_command()[0]))
        assert result["reader_is_bundled"]
        owner, dxf, report, doc = acadsharp_belge_hazirla(source)
        try:
            assert len(doc.modelspace()) == 12
            assert not report["critical_modelspace_geometry_losses"]
            result.update(status="passed", entities=12, reader_status=report["status"],
                          source_unchanged=hashlib.sha256(source.read_bytes()).digest() == before)
            assert result["source_unchanged"]
        finally:
            owner.cleanup()
    except Exception as exc:
        result.update(status="failed", error=f"{type(exc).__name__}: {exc}")
    (target / "dwg.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return 0 if result["status"] == "passed" else 1
