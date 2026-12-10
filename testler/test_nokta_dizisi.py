"""Compact storage of glyph control points keeps the exact values (docs §72)."""
import math
import random

from pafta.kiris import _NoktaDizisi, _text_kiris_eksen_araliklari


def test_same_doubles_same_order():
    rng = random.Random(7)
    noktalar = [(rng.uniform(-1e7, 1e7), rng.uniform(-1e-7, 1e7), 0.0) for _ in range(500)] + [(0.1 + 0.2, -0.0, 1e-320)]
    d = _NoktaDizisi(noktalar)
    assert len(d) == len(noktalar) and list(d) == noktalar and d == noktalar and d[-1] == noktalar[-1]
    assert d[2:5] == noktalar[2:5] and d != noktalar[:-1]
    assert all(math.copysign(1, a[1]) == math.copysign(1, b[1]) for a, b in zip(d, noktalar))


def test_projection_is_bit_identical():
    rng = random.Random(11)
    for _ in range(200):
        noktalar = [(rng.uniform(-5e5, 5e5), rng.uniform(-5e5, 5e5), 0.0) for _ in range(rng.randint(1, 60))]
        a = rng.uniform(0, math.tau)
        p, u, n = (rng.uniform(-1e5, 1e5), rng.uniform(-1e5, 1e5)), (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        assert _text_kiris_eksen_araliklari(_NoktaDizisi(noktalar), p, u, n) == _text_kiris_eksen_araliklari(noktalar, p, u, n)


def test_empty():
    assert len(_NoktaDizisi([])) == 0 and list(_NoktaDizisi([])) == []
