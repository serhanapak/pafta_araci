"""Seeded random case generators and error-bound helpers shared by the oracle tests.

Generators only use ``random.Random`` (stdlib); every test prints its seed and
parameters on failure so a case can be replayed with the same seed.
"""
from __future__ import annotations

import math
import types
from fractions import Fraction

U = 2.0 ** -53                    # unit roundoff of binary64

# Coordinate offsets: origin, building-scale, survey-scale and far-away drawings, both signs.
OFSETLER = (0.0, 0.0, 1e2, -3e3, 1e5, -2.5e5, 1e6, -7e6, 1e7, 1e8, -1e8)
# Feature sizes: sub-millimetre to kilometres in any unit.
BOYUTLAR = (1e-6, 1e-3, 0.05, 1.0, 30.0, 1e3, 1e5)


def yildiz(rng, n, merkez=(0.0, 0.0), r0=1.0, r1=10.0):
    """Simple counter-clockwise star polygon: angle gaps < pi, so the centre is
    strictly inside and every ray from it meets the ring once."""
    acilar = [2 * math.pi * (i + rng.uniform(0, 0.4)) / n for i in range(n)]
    return [(merkez[0] + (r := rng.uniform(r0, r1)) * math.cos(t), merkez[1] + r * math.sin(t))
            for t in acilar]


def ofset(rng):
    return rng.choice(OFSETLER) * rng.uniform(0.5, 1.0), rng.choice(OFSETLER) * rng.uniform(0.5, 1.0)


def buyukluk(*noktalar) -> float:
    """Largest absolute coordinate of the given 2D/3D points (at least 1 ULP-relevant scale)."""
    return max((abs(float(c)) for p in noktalar for c in p), default=0.0)


def ic_fonksiyon(dis, ad):
    """A closure-free nested function of ``dis`` rebuilt from its code object.

    Some measurement helpers of the engine are defined inside larger
    functions; their code is compiled once and stored as a constant of the
    enclosing function, so it can be called exactly as the engine calls it.
    """
    for c in dis.__code__.co_consts:
        if isinstance(c, types.CodeType) and c.co_name == ad:
            if c.co_freevars:
                raise LookupError(f"{dis.__name__}.{ad} uses closure variables {c.co_freevars}")
            return types.FunctionType(c, dis.__globals__, ad)
    raise LookupError(f"{dis.__name__} has no nested function {ad!r} any more")


def fr(x) -> Fraction:
    return Fraction(x)
