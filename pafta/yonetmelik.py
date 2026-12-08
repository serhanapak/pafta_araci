"""Design-code profiles: the code clauses the geometric prescreen refers to.

The engine never decides code compliance. A profile only supplies the
geometric thresholds of the clauses it cites and the citation itself:

* the wall definition by long side / thickness of a plan section, and
* the minimum column cross-section dimension of the highest ductility level.

TBDY 2018 is the default. EN 1998-1:2004 is experimental: its clauses were
read from the published text of BS EN 1998-1:2004 (no National Annex: none of
the clauses used here is a Nationally Determined Parameter), but there is no
European ground-truth sheet yet. Clauses that need the storey height, the
design axial force or the moment distribution (e.g. EN 1998-1 5.4.1.2.2 and
5.4.1.2.3 b_wo >= h_s/20) cannot be evaluated from a plan sheet and are not
used.

The active profile is a context variable: ``KatPaftasi`` makes its profile
active while it analyses, so the classification helpers need no extra
argument and two analyses in different threads do not interfere.
"""
from __future__ import annotations

import contextlib
import contextvars
from dataclasses import dataclass

from pafta.dil import _m


@dataclass(frozen=True)
class YonetmelikProfili:
    kod: str
    ad: str
    kisa_ad: str
    # Wall definition: long side / thickness compared with ``perde_orani``.
    perde_orani: float
    # True: "at least" (the threshold itself is a wall); False: "greater than".
    perde_esik_dahil: bool
    perde_referansi: str
    # Minimum column dimension (rectangle short side / circle diameter), cm.
    kolon_min_dikdortgen_cm: float
    kolon_min_dairesel_cm: float
    kolon_referansi: str
    deneysel: bool

    def gorunen_ad(self) -> str:
        """Short name for messages, explained in the active language.

        Turkish keeps the bare abbreviation; other languages say what TBDY is
        and use their own name for the Eurocode ("Eurokod 8", "Eurocodice 8").
        """
        if self.kod == "TBDY2018":
            return _m("TBDY")
        return _m("EN 1998-1")


TBDY_2018 = YonetmelikProfili(
    kod="TBDY2018",
    ad="TBDY 2018 (Türkiye Bina Deprem Yönetmeliği)",
    kisa_ad="TBDY",
    perde_orani=6.0,
    perde_esik_dahil=True,       # 7.6.1.2: "en az altı"
    perde_referansi="TBDY 2018 7.6.1.2",
    kolon_min_dikdortgen_cm=30.0,
    kolon_min_dairesel_cm=35.0,
    kolon_referansi="TBDY 2018 7.3.1.1",
    deneysel=False,
)

EN_1998_1 = YonetmelikProfili(
    kod="EN1998-1",
    ad="EN 1998-1:2004 (Eurocode 8)",
    kisa_ad="EN 1998-1",
    perde_orani=4.0,
    perde_esik_dahil=False,      # 5.1.2 wall: "length to thickness ratio of greater than 4"
    perde_referansi="EN 1998-1:2004 5.1.2",
    # 5.5.1.2.2(1)P (DCH): "The minimum cross-sectional dimension of primary
    # seismic columns shall be not less than 250 mm." DCM (5.4.1.2.2) has no
    # fixed value, so the prescreen cites the DCH clause only.
    kolon_min_dikdortgen_cm=25.0,
    kolon_min_dairesel_cm=25.0,
    kolon_referansi="EN 1998-1:2004 5.5.1.2.2",
    deneysel=True,
)

PROFILLER = {p.kod: p for p in (TBDY_2018, EN_1998_1)}
VARSAYILAN = TBDY_2018

_AKTIF: contextvars.ContextVar[YonetmelikProfili] = contextvars.ContextVar(
    "sca_yonetmelik_profili", default=VARSAYILAN)


def profil_al(deger: str | YonetmelikProfili | None) -> YonetmelikProfili:
    """Profile from its code (case-insensitive) or the default for None."""
    if deger is None:
        return VARSAYILAN
    if isinstance(deger, YonetmelikProfili):
        return deger
    for kod, profil in PROFILLER.items():
        if str(deger).strip().upper() == kod.upper():
            return profil
    raise ValueError(f"unknown design code profile: {deger!r} (choose {', '.join(PROFILLER)})")


def aktif() -> YonetmelikProfili:
    return _AKTIF.get()


@contextlib.contextmanager
def etkin(profil: str | YonetmelikProfili | None):
    """Make a profile active for the duration of an analysis."""
    token = _AKTIF.set(profil_al(profil))
    try:
        yield _AKTIF.get()
    finally:
        _AKTIF.reset(token)


def perde_oran_ifadesi(profil: YonetmelikProfili | None = None) -> str:
    """The wall-ratio condition in words, as used in classification reasons."""
    p = profil or aktif()
    if p is TBDY_2018:
        return _m("en az 6")
    return _m("4'ten büyük (EN 1998-1:2004 5.1.2)")


def perde_oran_alti_ifadesi(profil: YonetmelikProfili | None = None) -> str:
    """The failed wall-ratio condition in words."""
    p = profil or aktif()
    if p is TBDY_2018:
        return _m("6'nın altında")
    return _m("4 veya altında (EN 1998-1:2004 5.1.2)")
