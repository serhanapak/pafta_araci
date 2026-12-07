"""Local error log: unhandled exceptions and hard crashes go to a file.

Nothing is sent anywhere. Paths of the opened drawing are replaced with a
placeholder and the home folder with "~", so a log can be attached to a bug
report without revealing the project or the customer.
"""
from __future__ import annotations

import datetime as _dt
import faulthandler
import os
import sys
import threading
import traceback
from pathlib import Path

from gui import kontrol

_ACIK_DOSYALAR: list[str] = []
_COKME_DOSYASI = None  # kept open for faulthandler
_KURULDU = False
_EN_FAZLA_BAYT = 1_000_000


def gunluk_dizini() -> Path:
    """Next to the settings file when it is redirected (tests), else app data."""
    ayar = os.environ.get("SCA_AYAR_DOSYASI")
    if ayar:
        return Path(ayar).with_name("gunluk")
    return kontrol.varsayilan_yol().with_name("gunluk")


def acik_dosya_bildir(yol: str | os.PathLike | None) -> None:
    """Remember the open drawing's path so it never appears in the log."""
    if yol:
        metin = str(yol)
        if metin not in _ACIK_DOSYALAR:
            _ACIK_DOSYALAR.append(metin)


def gizle(metin: str) -> str:
    """Drawing paths and names -> <drawing>; home folder -> ~."""
    for yol in sorted(_ACIK_DOSYALAR, key=len, reverse=True):
        metin = metin.replace(yol, "<drawing>")
        ad = Path(yol).name
        if ad:
            metin = metin.replace(ad, "<drawing>")
    ev = str(Path.home())
    if ev and ev not in ("/", "\\"):
        metin = metin.replace(ev, "~")
    return metin


def _yaz(baslik: str, govde: str) -> None:
    try:
        dizin = gunluk_dizini()
        dizin.mkdir(parents=True, exist_ok=True)
        hedef = dizin / "hatalar.log"
        if hedef.exists() and hedef.stat().st_size > _EN_FAZLA_BAYT:
            hedef.replace(dizin / "hatalar.1.log")
        zaman = _dt.datetime.now().isoformat(timespec="seconds")
        with hedef.open("a", encoding="utf-8") as dosya:
            dosya.write(f"=== {zaman} {baslik}\n{gizle(govde)}\n")
    except OSError:
        pass  # a log must never cause a second error


def istisna_yaz(tur, deger, iz, *, nerede: str = "main thread") -> None:
    govde = "".join(traceback.format_exception(tur, deger, iz))
    _yaz(f"unhandled exception ({nerede}), Python {sys.version.split()[0]}, {sys.platform}", govde)


def kur() -> Path:
    """Install the hooks once; returns the log folder."""
    global _COKME_DOSYASI, _KURULDU
    dizin = gunluk_dizini()
    if _KURULDU:
        return dizin
    _KURULDU = True
    onceki = sys.excepthook

    def ana_kanca(tur, deger, iz):
        istisna_yaz(tur, deger, iz)
        onceki(tur, deger, iz)

    def is_parcacigi_kancasi(args):
        istisna_yaz(args.exc_type, args.exc_value, args.exc_traceback,
                    nerede=f"thread {getattr(args.thread, 'name', '?')}")

    sys.excepthook = ana_kanca
    threading.excepthook = is_parcacigi_kancasi
    try:
        dizin.mkdir(parents=True, exist_ok=True)
        # Hard crashes (segfault, abort) cannot run Python code; faulthandler
        # writes the Python stack of every thread to this file instead.
        _COKME_DOSYASI = (dizin / "cokme.log").open("a", encoding="utf-8")
        faulthandler.enable(file=_COKME_DOSYASI, all_threads=True)
    except OSError:
        _COKME_DOSYASI = None
    return dizin
