"""Local error log: written on unhandled errors, drawing paths hidden."""
import sys
from pathlib import Path

from gui import gunluk


def test_unhandled_error_is_logged_without_the_drawing_path(monkeypatch, tmp_path):
    monkeypatch.setenv("SCA_AYAR_DOSYASI", str(tmp_path / "ayar.ini"))
    cizim = tmp_path / "MUSTERI ADA 5 STATIK.dwg"
    gunluk.acik_dosya_bildir(cizim)
    try:
        raise RuntimeError(f"cannot read {cizim}")
    except RuntimeError:
        gunluk.istisna_yaz(*sys.exc_info())
    metin = (tmp_path / "gunluk" / "hatalar.log").read_text(encoding="utf-8")
    assert "RuntimeError" in metin and "<drawing>" in metin
    assert "MUSTERI" not in metin and "STATIK" not in metin


def test_hide_replaces_home_folder():
    ev = str(Path.home())
    assert gunluk.gizle(ev + "/x.py").startswith("~")
