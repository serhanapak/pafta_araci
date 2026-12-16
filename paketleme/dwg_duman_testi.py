"""Validate the bundled DWG adapter against the synthetic DWG fixture only.

This smoke test is not a general DWG compatibility or real-drawing validator.
"""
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
        if not result["reader_is_bundled"]:
            raise RuntimeError("The configured reader path is not the bundled publish reader")
        owner, dxf, report, doc = acadsharp_belge_hazirla(source)
        try:
            entity_count = len(doc.modelspace())
            if entity_count != 12:
                raise RuntimeError(
                    f"Synthetic DWG fixture must contain 12 modelspace entities; found {entity_count}"
                )
            losses = report.get("critical_modelspace_geometry_losses", [])
            if losses:
                raise RuntimeError(f"Synthetic fixture reported critical geometry losses: {losses}")
            result.update(status="passed", entities=12, reader_status=report["status"],
                          source_unchanged=hashlib.sha256(source.read_bytes()).digest() == before)
            if not result["source_unchanged"]:
                raise RuntimeError("The synthetic DWG source changed during conversion")
        finally:
            owner.cleanup()
    except Exception as exc:
        result.update(status="failed", error=f"{type(exc).__name__}: {exc}")
    (target / "dwg.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return 0 if result["status"] == "passed" else 1
