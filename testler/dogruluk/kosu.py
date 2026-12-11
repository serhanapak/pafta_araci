"""Run SCA through its normal entry, as the desktop worker does (gui/app.py).

``KatPaftasi(...)`` -> ``temizle(output)`` -> ``aks_uret(axis_output)`` on
the same object; the source SHA-256 is compared before and after.
"""
from __future__ import annotations

import hashlib
from pathlib import Path


def sha256(yol) -> str:
    return hashlib.sha256(Path(yol).read_bytes()).hexdigest()


def analiz(yol, cikis_dizini, *, kapsam_onayli: bool = True, birim_zorla: str | None = None,
           yonetmelik: str | None = None):
    from pafta.kat import KatPaftasi

    yol = Path(yol)
    cikis_dizini = Path(cikis_dizini)
    cikis_dizini.mkdir(parents=True, exist_ok=True)
    once = sha256(yol)
    with KatPaftasi(str(yol), kapsam_onayli=kapsam_onayli, birim_zorla=birim_zorla,
                    yonetmelik=yonetmelik) as pafta:
        pafta.temizle(str(cikis_dizini / f"{yol.stem}_out.dxf"))
        rapor = pafta.aks_uret(str(cikis_dizini / f"{yol.stem}_aks.dxf"))
    if sha256(yol) != once:
        raise AssertionError(f"source drawing changed: {yol}")
    return rapor


def ciz_ve_analiz(doc, ad, dizin, **kw):
    dizin = Path(dizin)
    dizin.mkdir(parents=True, exist_ok=True)
    yol = dizin / f"{ad}.dxf"
    doc.saveas(yol)
    return analiz(yol, dizin, **kw)
