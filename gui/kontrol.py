"""The user's own check marks on analysis results (correct / wrong).

Stored locally, per drawing content (SHA-256 of the source file) and per
result key (overlay category + source handle). No file name, path or drawing
content is written, so the store reveals nothing about the project; it only
lets the same marks reappear when the same drawing is analysed again and
gives a reviewed list that can later serve as ground truth.
"""
from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path

DOGRU = "dogru"
YANLIS = "yanlis"
DURUMLAR = (DOGRU, YANLIS)
_SURUM = 1


def yedek_veri_dizini() -> Path:
    """Per-user data folder when Qt reports none (Windows, macOS, Linux/XDG)."""
    import sys

    ad = "Structural CAD Analyzer"
    if sys.platform == "win32":
        kok = os.environ.get("APPDATA") or str(Path.home() / "AppData" / "Roaming")
        return Path(kok) / ad
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / ad
    return Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share") / ad


def varsayilan_yol() -> Path:
    """Next to the settings file when it is redirected (tests), else app data."""
    ayar = os.environ.get("SCA_AYAR_DOSYASI")
    if ayar:
        return Path(ayar).with_name("kontroller.json")
    from PySide6.QtCore import QStandardPaths

    base = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppLocalDataLocation)
    if not base:
        base = str(yedek_veri_dizini())
    return Path(base) / "kontroller.json"


def anahtar(kategori: str, handle: str) -> str:
    return f"{kategori}|{handle}"


class KontrolDeposu:
    """Check marks keyed by drawing SHA-256, then by result key."""

    def __init__(self, yol: Path | None = None):
        self.yol = Path(yol) if yol is not None else varsayilan_yol()
        self._veri: dict[str, dict[str, str]] = {}
        self._yukle()

    def _yukle(self) -> None:
        try:
            ham = json.loads(self.yol.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return
        if not isinstance(ham, dict) or ham.get("surum") != _SURUM:
            return
        cizimler = ham.get("cizimler")
        if not isinstance(cizimler, dict):
            return
        for ozet, isaretler in cizimler.items():
            if isinstance(ozet, str) and isinstance(isaretler, dict):
                temiz = {str(k): v for k, v in isaretler.items() if v in DURUMLAR}
                if temiz:
                    self._veri[ozet] = temiz

    def isaretler(self, ozet: str | None) -> dict[str, str]:
        return dict(self._veri.get(ozet or "", {}))

    def isaretle(self, ozet: str | None, kategori: str, handle: str, durum: str | None) -> None:
        """Set (DOGRU / YANLIS) or clear (None) one mark and save at once."""
        if not ozet or not handle:
            return
        if durum is not None and durum not in DURUMLAR:
            raise ValueError(f"unknown check state: {durum}")
        isaretler = self._veri.setdefault(ozet, {})
        if durum is None:
            isaretler.pop(anahtar(kategori, handle), None)
            if not isaretler:
                self._veri.pop(ozet, None)
        else:
            isaretler[anahtar(kategori, handle)] = durum
        self._kaydet()

    def _kaydet(self) -> None:
        self.yol.parent.mkdir(parents=True, exist_ok=True)
        veri = json.dumps({"surum": _SURUM, "cizimler": self._veri}, ensure_ascii=False,
                          indent=1, sort_keys=True)
        # Write a temporary file and replace, so a crash never leaves half a store.
        fd, gecici = tempfile.mkstemp(prefix=".kontroller-", dir=self.yol.parent)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as dosya:
                dosya.write(veri)
            os.replace(gecici, self.yol)
        except BaseException:
            Path(gecici).unlink(missing_ok=True)
            raise
