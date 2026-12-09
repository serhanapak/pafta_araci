"""Windows-only test executed by the frozen GUI EXE, using synthetic inputs."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys


def kontrol(python_console: str, drawing: str, output: str) -> int:
    from pafta.alt_surec import pencere_secenekleri
    from pafta.dwg_okuyucu import acadsharp_belge_hazirla, DwgDonusumHatasi
    target = Path(output)
    target.mkdir(parents=True, exist_ok=True)
    evidence = {"frozen": bool(getattr(sys, "frozen", False)), "platform": sys.platform}
    try:
        assert evidence["frozen"] and sys.platform == "win32"
        # python.exe has the console subsystem, just like the DWG reader.
        # Query its real console handle, rather than trusting the launch flag.
        code = ("import ctypes,json,sys; "
                "ctypes.windll.kernel32.GetConsoleWindow.restype=ctypes.c_void_p; "
                "print(json.dumps({'console':ctypes.windll.kernel32.GetConsoleWindow()})); "
                "print('stderr-sentinel',file=sys.stderr); sys.exit(7)")
        result = subprocess.run([python_console, "-c", code], capture_output=True, text=True,
                                timeout=30, check=False, **pencere_secenekleri())
        assert result.returncode == 7 and "stderr-sentinel" in result.stderr
        assert json.loads(result.stdout)["console"] is None, "Helper received a console"
        evidence["console_handle"] = None
        evidence["stdout_stderr_exit_code"] = "passed"
        try:
            subprocess.run([python_console, "-c", "import time; time.sleep(30)"],
                           capture_output=True, text=True, timeout=0.5, check=False,
                           **pencere_secenekleri())
        except subprocess.TimeoutExpired:
            evidence["timeout"] = "passed"
        else:
            raise AssertionError("Helper deadline did not fire")
        source = Path(drawing)
        before = hashlib.sha256(source.read_bytes()).digest()
        owner, converted, report, doc = acadsharp_belge_hazirla(source)
        try:
            assert converted.is_file() and len(doc.modelspace()) == 12
            assert report["status"] in ("converted", "converted_with_warnings")
            assert not report["critical_modelspace_geometry_losses"]
            evidence["bundled_dwg_conversion"] = "passed"
        finally:
            owner.cleanup()
        assert hashlib.sha256(source.read_bytes()).digest() == before
        invalid = target / "invalid.dwg"
        invalid.write_bytes(b"synthetic invalid DWG")
        try:
            acadsharp_belge_hazirla(invalid)
        except DwgDonusumHatasi:
            evidence["reader_error_propagation"] = "passed"
        else:
            raise AssertionError("Invalid DWG was accepted")
        evidence["status"] = "passed"
    except Exception as exc:
        evidence.update(status="failed", error=f"{type(exc).__name__}: {exc}")
    (target / "helper-process.json").write_text(json.dumps(evidence, indent=2), encoding="utf-8")
    return 0 if evidence["status"] == "passed" else 1
