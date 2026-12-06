import os
import subprocess
import sys
from pathlib import Path

# The test process may run on macOS without an AppKit session. Select Qt's
# headless backend before any test module can create QApplication; the actual
# desktop application continues to use the native Cocoa platform.
os.environ["QT_QPA_PLATFORM"] = "offscreen"

import pytest

KOK = Path(__file__).resolve().parent


def _betik_calistir(betik, cwd, *arg):
    # Betiği (kök dizin veya testler/ altındaki yardımcı) verilen dizinde
    # çalıştırır; DXF çıktıları cwd'ye yazılır.
    yol = KOK / betik if (KOK / betik).exists() else KOK / "testler" / betik
    r = subprocess.run(
        [sys.executable, str(yol), *arg],
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={**os.environ, "PYTHONIOENCODING": "utf-8",
             "PYTHONPATH": os.pathsep.join(filter(None, [str(KOK), os.environ.get("PYTHONPATH")]))},
    )
    assert r.returncode == 0, f"{betik} hata verdi (çıkış kodu {r.returncode}):\n{r.stderr}"
    return r.stdout


@pytest.fixture(scope="session")
def calistir():
    return _betik_calistir
