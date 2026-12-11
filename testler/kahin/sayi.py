"""Exact and high-precision numbers for the oracle (no pafta, no ezdxf).

Error bounds (``HASSASIYET`` = 60 significant decimal digits):

* ``karekok``: Newton's iteration y <- (y + x/y)/2 started above the root
  decreases monotonically to it; it stops when a step changes y by less than
  10**-(HASSASIYET-5) relative, so the result is within about 10**-(HASSASIYET-6)
  relative of the true root (checked against ``Decimal.sqrt`` in the tests).
* ``pi``: Machin, pi = 16 atan(1/5) - 4 atan(1/239); each arctangent series is
  alternating with decreasing terms, so the remainder is below the first
  omitted term; terms are summed until they are below 10**-(HASSASIYET+5).
* ``sin_derece``/``cos_derece``: the angle in degrees is reduced EXACTLY (as a
  Fraction) to [-180, 180], converted with the decimal pi and summed by Taylor
  until the term is below 10**-(HASSASIYET+5); for |x| <= pi the terms decrease
  from k >= 2 on and alternate, so the remainder is below the last term.
  Multiples of 90 degrees are returned exactly (0, 1, -1) as the definition
  requires.

All results are well below 1e-50 relative/absolute error, i.e. more than 30
orders of magnitude below a double's ULP: for comparisons with SCA's floats
the oracle is exact.
"""
from __future__ import annotations

import math
from decimal import Decimal, localcontext
from fractions import Fraction

HASSASIYET = 60
_PI_ONBELLEK: dict = {}


def kesir(x) -> Fraction:
    """Exact rational value of a finite float/int/Fraction/Decimal; ValueError otherwise."""
    if isinstance(x, Fraction):
        return x
    if isinstance(x, float) and not math.isfinite(x):
        raise ValueError("sonlu olmayan sayi")
    if isinstance(x, Decimal) and not x.is_finite():
        raise ValueError("sonlu olmayan sayi")
    return Fraction(x)


def ondalik(x) -> Decimal:
    x = kesir(x)
    with localcontext() as ctx:
        ctx.prec = HASSASIYET + 10
        return Decimal(x.numerator) / Decimal(x.denominator)


def karekok(x) -> Decimal:
    """Square root of a non-negative number by Newton's iteration (see module doc)."""
    x = ondalik(x)
    if x < 0:
        raise ValueError("negatif karekok")
    if x == 0:
        return Decimal(0)
    with localcontext() as ctx:
        ctx.prec = HASSASIYET + 10
        # Start above the root: 10**ceil((adjusted+1)/2) >= sqrt(x).
        y = Decimal(10) ** ((x.adjusted() + 2) // 2 + 1)
        esik = Decimal(10) ** -(HASSASIYET - 5)
        for _ in range(10_000):
            yeni = (y + x / y) / 2
            if abs(yeni - y) <= esik * yeni:
                return +yeni
            y = yeni
    raise ArithmeticError("Newton yakinsamadi")


def karekok_kesir(x) -> Fraction:
    return Fraction(karekok(x))


def _atan_ters(n: int) -> Decimal:
    """atan(1/n) by its alternating series."""
    with localcontext() as ctx:
        ctx.prec = HASSASIYET + 15
        x = Decimal(1) / n
        x2 = x * x
        terim, toplam, k = x, Decimal(0), 0
        esik = Decimal(10) ** -(HASSASIYET + 5)
        while abs(terim) / (2 * k + 1) > esik:
            toplam += (terim / (2 * k + 1)) * (1 if k % 2 == 0 else -1)
            terim *= x2
            k += 1
        return toplam


def pi() -> Decimal:
    if "pi" not in _PI_ONBELLEK:
        with localcontext() as ctx:
            ctx.prec = HASSASIYET + 15
            _PI_ONBELLEK["pi"] = 16 * _atan_ters(5) - 4 * _atan_ters(239)
    return _PI_ONBELLEK["pi"]


def _derece_indir(derece) -> Fraction:
    d = kesir(derece) % 360
    if d > 180:
        d -= 360
    return d


def _taylor(rad: Decimal, baslangic_k: int) -> Decimal:
    """sum_{k} (-1)^j rad^k / k! for k = baslangic_k, baslangic_k + 2, ..."""
    with localcontext() as ctx:
        ctx.prec = HASSASIYET + 15
        terim = Decimal(1)
        for i in range(1, baslangic_k + 1):
            terim = terim * rad / i
        toplam, k, isaret = Decimal(0), baslangic_k, 1
        esik = Decimal(10) ** -(HASSASIYET + 5)
        while True:
            toplam += isaret * terim
            terim = terim * rad * rad / ((k + 1) * (k + 2))
            k += 2
            isaret = -isaret
            if abs(terim) < esik and k > 4:
                return toplam


def sin_derece(derece) -> Fraction:
    d = _derece_indir(derece)
    if d % 90 == 0:
        return Fraction({0: 0, 90: 1, -90: -1, 180: 0, -180: 0}[int(d)])
    with localcontext() as ctx:
        ctx.prec = HASSASIYET + 15
        rad = ondalik(d) * pi() / 180
    return Fraction(_taylor(rad, 1))


def cos_derece(derece) -> Fraction:
    d = _derece_indir(derece)
    if d % 90 == 0:
        return Fraction({0: 1, 90: 0, -90: 0, 180: -1, -180: -1}[int(d)])
    with localcontext() as ctx:
        ctx.prec = HASSASIYET + 15
        rad = ondalik(d) * pi() / 180
    return Fraction(_taylor(rad, 0))


U = Fraction(1, 2 ** 53)          # unit roundoff of binary64


def ulp(x: float) -> Fraction:
    return Fraction(math.ulp(abs(float(x))))


def mutlak_fark(a, b) -> Fraction:
    return abs(kesir(a) - kesir(b))
