"""Opt-in algorithm tracing (off by default).

Why: when an element is found wrongly or not at all, the question is at which
stage the first wrong decision was made (reading the source entity, the block
transform, candidate selection, pairing, context, classification). The report
only shows the end result; a trace shows the path.

Contract:
- Off unless a caller wraps an analysis in ``izle(Izleyici(...))``. With no
  tracer the cost at a call site is one ContextVar lookup (``etkin()``), done
  once per function, not per candidate.
- Recording never changes a decision, a report field or the order of work.
  A call site only reads values the engine has already computed.
- Only targeted items are kept: by source handle, by a WCS box, by engine.
  Without any target everything is kept up to ``azami_kayit`` records, and the
  tracer says it was truncated. Big sheets therefore never hold every
  candidate in memory unless asked to.
- Values are copied as plain data (numbers, strings, tuples) at record time;
  no CAD entity or document is kept alive by a trace.

A record is a dict:
    motor     engine: "kiris", "kolon", "perde", "aks", "birim", "bolge", "kume", "etiket", "gezgin",
              "ortusme"
    asama     stage name inside the engine (stable identifiers, see each engine)
    karar     what happened: "aday", "elendi", "gecti", "eslesti", "siniflandi", ...
    handles   source handles involved (tuple of str)
    zincir    block placement chain when known
    geometri  coordinates (WCS, drawing units) when known
    kosul     the condition applied, as text ("genislik <= kiris_en_max")
    olculen   the measured value(s)
    esik      the threshold(s) or tolerance(s) used
    neden     reason code (the engine's own code where one exists)
    ek        anything else, plain data
"""
from __future__ import annotations

import math
from contextlib import contextmanager
from contextvars import ContextVar

_IZ: ContextVar = ContextVar("sca_algoritma_izi", default=None)


def _duz(deger, derinlik=0):
    """Plain, detached copy of ``deger`` (no CAD objects, bounded depth)."""
    if deger is None or isinstance(deger, (bool, int, str)):
        return deger
    if isinstance(deger, float):
        return deger if math.isfinite(deger) else repr(deger)
    if derinlik > 6:
        return repr(deger)[:200]
    if isinstance(deger, dict):
        return {str(k): _duz(v, derinlik + 1) for k, v in deger.items()}
    if isinstance(deger, (list, tuple, set, frozenset)):
        ogeler = sorted(deger, key=repr) if isinstance(deger, (set, frozenset)) else deger
        return [_duz(v, derinlik + 1) for v in ogeler]
    for ad in ("x", "y"):
        if not hasattr(deger, ad):
            break
    else:                                   # Vec2/Vec3-like
        return [_duz(float(deger.x)), _duz(float(deger.y))]
    if hasattr(deger, "dxf") and hasattr(deger, "dxftype"):
        return {"tur": deger.dxftype(), "handle": str(deger.dxf.get("handle", "") or "")}
    return repr(deger)[:200]


class Izleyici:
    """Collects trace records for the targeted items of one analysis."""

    def __init__(self, handles=None, kutu=None, motorlar=None, azami_kayit=200_000):
        self.handles = frozenset(str(h).upper() for h in handles) if handles else None
        self.kutu = tuple(float(v) for v in kutu) if kutu else None   # (x0, y0, x1, y1), WCS
        self.motorlar = frozenset(motorlar) if motorlar else None
        self.azami_kayit = int(azami_kayit)
        self.kayitlar = []
        self.kesildi = False

    # -- targeting -------------------------------------------------------
    def motor_izlenir(self, motor) -> bool:
        return self.motorlar is None or motor in self.motorlar

    def ilgili(self, motor, handles=(), noktalar=()) -> bool:
        """True when a record about these handles/points would be kept."""
        if not self.motor_izlenir(motor):
            return False
        if self.handles is None and self.kutu is None:
            return True
        if self.handles is not None:
            for h in handles or ():
                if str(h).upper() in self.handles:
                    return True
        if self.kutu is not None:
            x0, y0, x1, y1 = self.kutu
            for p in noktalar or ():
                try:
                    x, y = float(p[0]), float(p[1])
                except (TypeError, ValueError, IndexError):
                    continue
                if x0 <= x <= x1 and y0 <= y <= y1:
                    return True
        return False

    # -- recording -------------------------------------------------------
    def kaydet(self, motor, asama, karar, *, handles=(), noktalar=(), zincir=None, geometri=None,
               kosul=None, olculen=None, esik=None, neden=None, ek=None, **diger) -> None:
        if not self.ilgili(motor, handles, noktalar or _noktalar(geometri)):
            return
        if len(self.kayitlar) >= self.azami_kayit:
            self.kesildi = True
            return
        kayit = {"sira": len(self.kayitlar), "motor": motor, "asama": asama, "karar": karar,
                 "handles": [str(h) for h in handles or ()]}
        for ad, deger in (("zincir", zincir), ("geometri", geometri), ("kosul", kosul),
                          ("olculen", olculen), ("esik", esik), ("neden", neden)):
            if deger is not None:
                kayit[ad] = _duz(deger)
        ek = {**(ek or {}), **diger}
        if ek:
            kayit["ek"] = _duz(ek)
        self.kayitlar.append(kayit)

    def ozet(self) -> dict:
        return {"kayit": len(self.kayitlar), "kesildi": self.kesildi,
                "hedef": {"handles": sorted(self.handles) if self.handles else None,
                          "kutu": list(self.kutu) if self.kutu else None,
                          "motorlar": sorted(self.motorlar) if self.motorlar else None},
                "kayitlar": self.kayitlar}

    def ilk_eleme(self, handle):
        """The first record that discards an item carrying ``handle`` (where it was lost), or None."""
        h = str(handle).upper()
        for kayit in self.kayitlar:
            if kayit["karar"] == "elendi" and h in (x.upper() for x in kayit["handles"]):
                return kayit
        return None


def _noktalar(geometri):
    """Points of a geometry value for box targeting: a point, a segment, a list of points."""
    if geometri is None:
        return ()
    try:
        if len(geometri) >= 2 and isinstance(geometri[0], (int, float)):
            return (geometri,)
        return tuple(p for p in geometri if p is not None and len(p) >= 2)
    except TypeError:
        return ()


def etkin():
    """The active tracer, or None (the normal case). Call once per function, not per item."""
    return _IZ.get()


def kaydet(motor, asama, karar, **alanlar) -> None:
    """Record into the active tracer, if any. For call sites outside hot loops."""
    iz = _IZ.get()
    if iz is not None:
        iz.kaydet(motor, asama, karar, **alanlar)


@contextmanager
def izle(izleyici: Izleyici):
    """Trace everything run inside the ``with`` block into ``izleyici``."""
    jeton = _IZ.set(izleyici)
    try:
        yield izleyici
    finally:
        _IZ.reset(jeton)
