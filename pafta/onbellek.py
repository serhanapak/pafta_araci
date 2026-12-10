"""Analysis-scoped home for the engine's working caches (docs section 83.1).

The engines keep a few single-slot caches (candidate boxes, prepared carrier
outlines, cap coordinate arrays, region proposals). Kept at module level they
outlive the analysis that filled them and are shared by every thread.
``analiz_baglami()`` opens a private store for one analysis: inside it
``yuva(name, default)`` returns that analysis's own container. The store is
emptied when the block ends, however it ends (return, error, cancellation), or,
when an owner object supplied it, when that owner is closed.
The store lives in a ``ContextVar``: analyses running at the same time in
different threads or tasks never see each other's entries.

Outside such a block ``yuva`` returns the caller's module-level default, so
code that calls an engine function directly behaves exactly as before.
Caching never decides a result: every user validates its entry by identity
and rebuilds on a miss.
"""
from __future__ import annotations

import contextlib
import contextvars

_ETKIN: contextvars.ContextVar = contextvars.ContextVar("sca_analiz_onbellegi", default=None)


@contextlib.contextmanager
def analiz_baglami(depo: dict | None = None):
    """Private cache store for the analysis run inside the block; nested blocks share the outer one.

    Without ``depo`` the store is emptied when the block ends. An owner that
    runs several passes over one drawing (clean, then axes) passes its own
    dict: entries then survive between its passes and the owner empties the
    dict when it is closed.
    """
    if _ETKIN.get() is not None:
        yield _ETKIN.get()
        return
    sahipli = depo is not None
    depo = depo if sahipli else {}
    jeton = _ETKIN.set(depo)
    try:
        yield depo
    finally:
        _ETKIN.reset(jeton)
        if not sahipli:
            depo.clear()


def yuva(ad: str, varsayilan, uret=dict):
    """This analysis's container for cache ``ad``; ``varsayilan`` when no analysis block is open."""
    depo = _ETKIN.get()
    if depo is None:
        return varsayilan
    kap = depo.get(ad)
    if kap is None:
        kap = depo[ad] = uret()
    return kap


def etkin_mi() -> bool:
    return _ETKIN.get() is not None
