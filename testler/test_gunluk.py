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


# ---- Beta 3 independent audit L2
def test_ev_klasorunun_kisa_windows_yazimi_da_gizlenir(monkeypatch):
    from gui import gunluk
    monkeypatch.setattr(gunluk.Path, "home", classmethod(lambda cls: gunluk.Path("/Users/uzun.kullanici")))
    monkeypatch.setattr(gunluk, "_kisa_yol", lambda yol: "/Users/UZUNKU~1" if yol == "/Users/uzun.kullanici" else None)
    metin = gunluk.ev_gizle("a /Users/UZUNKU~1/AppData/x.py b /Users/uzun.kullanici/y")
    assert metin == "a ~/AppData/x.py b ~/y"
    assert "UZUNKU" not in metin and "uzun.kullanici" not in metin


def test_acik_cizimin_klasoru_de_gizlenir(monkeypatch):
    from gui import gunluk
    monkeypatch.setattr(gunluk, "_ACIK_DOSYALAR", [])
    gunluk.acik_dosya_bildir("/srv/projeler/Musteri Ornek AS/kat1.dxf")
    metin = gunluk.gizle("cannot write '/srv/projeler/Musteri Ornek AS/kat1.analysis.dxf'; read /srv/projeler/Musteri Ornek AS/kat1.dxf")
    assert "Musteri" not in metin
    assert metin == "cannot write '<drawing-folder>/kat1.analysis.dxf'; read <drawing>"
