"""Exercise the *built* windowed executable's filter worker without fallback."""
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import ezdxf


def kontrol(executable: str) -> None:
    with tempfile.TemporaryDirectory(prefix="sca-filter-smoke-") as folder:
        root = Path(folder)
        source, target, report = root / "input.dxf", root / "filtered.dxf", root / "result.json"
        doc = ezdxf.new("R2010")
        doc.modelspace().add_line((0, 0), (100, 0))
        unused = doc.blocks.new("UNUSED_DEMO")
        for i in range(400):
            unused.add_line((i, 0), (i, 10))
        doc.saveas(source)
        before = hashlib.sha256(source.read_bytes()).digest()
        result = subprocess.run(
            [executable, "--onfiltre", str(source), str(target), str(report), "PAFTA_ARACI"],
            capture_output=True, text=True, timeout=120,
        )
        if result.returncode:
            raise RuntimeError(f"Packaged filter worker exited {result.returncode}")
        data = json.loads(report.read_text(encoding="utf-8"))
        assert data["uygulandi"] and "UNUSED_DEMO" in data["cikarilan_ornek"]
        filtered = ezdxf.readfile(target)
        assert "UNUSED_DEMO" not in filtered.blocks
        assert len(filtered.modelspace()) == 1
        assert hashlib.sha256(source.read_bytes()).digest() == before
        print("Packaged filter worker: OK (no fallback, source unchanged)")


if __name__ == "__main__":
    kontrol(str(Path(sys.argv[1]).resolve()))
