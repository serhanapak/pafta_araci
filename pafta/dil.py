"""Language of the engine's messages (reasons, findings, console report).

The Turkish text in the engine source is the canonical message and the
default, so JSON reports, the command line and the tests are unchanged.
``SCA_MOTOR_DILI`` (read at import) or ``dil_ayarla`` selects another
language; its catalogue maps the Turkish source text to the translation.
A message missing from a catalogue falls back to English, then Turkish.
The desktop interface sets the engine language to its own before it imports
the engine, because a few messages are module-level constants.
Codes (``PERDE_ADAYI``, finding codes, field names) are never translated.
"""
from __future__ import annotations

import importlib
import os

# German has no engine catalogue yet; its messages fall back to English.
DILLER = ("tr", "en", "de")
_KATALOG_MODULU = {"en": "pafta.dil_en"}

MOTOR_DILI = os.environ.get("SCA_MOTOR_DILI", "tr").strip().lower()
if MOTOR_DILI not in DILLER:
    MOTOR_DILI = "tr"


def dil_ayarla(dil: str) -> None:
    """Select the engine language for messages produced from now on."""
    global MOTOR_DILI
    if dil not in DILLER:
        raise ValueError(f"unsupported engine language: {dil}")
    MOTOR_DILI = dil


def katalog(dil: str) -> dict[str, str]:
    """Turkish source text -> translation for one language ({} for tr)."""
    modul = _KATALOG_MODULU.get(dil)
    if modul is None:
        return {}
    ad = modul.rsplit(".", 1)[1].upper().replace("DIL_", "")
    return getattr(importlib.import_module(modul), ad)


def _m(metin: str) -> str:
    """Translate one fixed engine message."""
    if MOTOR_DILI == "tr":
        return metin
    ceviri = katalog(MOTOR_DILI).get(metin)
    if ceviri is None and MOTOR_DILI != "en":
        ceviri = katalog("en").get(metin)
    return metin if ceviri is None else ceviri


def _mf(sablon: str, *degerler) -> str:
    """Translate a template, then fill its positional placeholders."""
    return _m(sablon).format(*degerler)
