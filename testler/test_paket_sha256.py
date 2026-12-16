import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "paketleme"))
import sha256_dogrula as s  # noqa: E402


def _dosyalar(tmp_path):
    a = tmp_path / "SCA-v0.2.2-beta.3-win-x64-setup.exe"
    b = tmp_path / "SCA-macos-arm64.zip"
    a.write_bytes(b"setup" * 1000)
    b.write_bytes(b"\x00zip")
    return a, b


def test_olustur_ve_dogrula(tmp_path):
    a, b = _dosyalar(tmp_path)
    liste = tmp_path / "SHA256SUMS.txt"
    metin = s.olustur(liste, [b, a])
    # sorted by file name
    assert metin == (f"{hashlib.sha256(b.read_bytes()).hexdigest()}  {b.name}\n"
                     f"{hashlib.sha256(a.read_bytes()).hexdigest()}  {a.name}\n")
    assert s.dogrula(liste) == [(b.name, "OK"), (a.name, "OK")]
    assert s.main(["dogrula", str(liste)]) == 0


def test_degisen_ve_eksik_dosya(tmp_path):
    a, b = _dosyalar(tmp_path)
    liste = tmp_path / "SHA256SUMS.txt"
    s.olustur(liste, [a, b])
    a.write_bytes(b"tampered")
    b.unlink()
    assert dict(s.dogrula(liste)) == {a.name: "FAILED", b.name: "MISSING"}
    assert s.main(["dogrula", str(liste)]) == 1


@pytest.mark.parametrize("satir", [
    "0" * 64 + "  ../evil.exe",
    "0" * 64 + "  sub/a.exe",
    "0" * 64 + "  C:\\a.exe",
    "abc  a.exe",
    "",
])
def test_bozuk_liste_reddedilir(tmp_path, satir):
    liste = tmp_path / "SHA256SUMS.txt"
    liste.write_text(satir + "\n", encoding="utf-8")
    assert s.main(["dogrula", str(liste)]) == 2


def test_windows_bicimi_okunur(tmp_path):
    a, _ = _dosyalar(tmp_path)
    liste = tmp_path / "SHA256SUMS.txt"
    # PowerShell Set-Content: BOM-less ASCII, CRLF, upper-case hex is also accepted
    liste.write_bytes(f"{s.ozet(a).upper()} *{a.name}\r\n".encode("ascii"))
    assert s.dogrula(liste) == [(a.name, "OK")]


@pytest.mark.skipif(shutil.which("shasum") is None, reason="shasum not available")
def test_shasum_ile_uyumlu(tmp_path):
    a, b = _dosyalar(tmp_path)
    s.olustur(tmp_path / "SHA256SUMS.txt", [a, b])
    env = os.environ.copy()
    if os.name == "nt" and not env.get("ComSpec"):
        env["ComSpec"] = os.environ.get("SystemRoot", r"C:\Windows") + r"\System32\cmd.exe"
    r = subprocess.run(["shasum", "-a", "256", "-c", "SHA256SUMS.txt"], cwd=tmp_path,
                       capture_output=True, text=True, env=env)
    assert r.returncode == 0, r.stdout + r.stderr
