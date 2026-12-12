"""The interval-overlap search of the section-context step visits members exactly like the
former scan of every remaining member (docs §77)."""
import random

import pytest

from pafta.kiris import _ortusen_aralik_bulucu


def _eski(intervals):
    remaining = set(range(len(intervals)))
    out = []
    while remaining:
        stack = [remaining.pop()]
        component = []
        while stack:
            index = stack.pop()
            component.append(index)
            lo, hi = intervals[index]
            adjacent = [o for o in remaining if max(lo, intervals[o][0]) <= min(hi, intervals[o][1])]
            for o in adjacent:
                remaining.remove(o)
                stack.append(o)
        out.append(component)
    return out


def _yeni(intervals):
    find = _ortusen_aralik_bulucu(intervals)
    taken = [False] * len(intervals)
    out = []
    for root in range(len(intervals)):
        if taken[root]:
            continue
        taken[root] = True
        find(root, *intervals[root], None)
        stack = [root]
        component = []
        while stack:
            index = stack.pop()
            component.append(index)
            adjacent = []
            find(None, *intervals[index], adjacent)
            adjacent.sort()
            for o in adjacent:
                taken[o] = True
                stack.append(o)
        out.append(component)
    return out


@pytest.mark.parametrize("seed", range(300))
def test_same_components_in_the_same_order(seed):
    rng = random.Random(seed)
    n = rng.choice((0, 1, 2, 3, 5, 17, 64, 65, 200))
    grid = rng.choice((None, 1.0, 5.0))       # a grid gives touching ends and duplicates
    intervals = []
    for _ in range(n):
        a = rng.uniform(-1000, 1000)
        b = a + rng.choice((0.0, rng.uniform(0, 30), rng.uniform(0, 400)))
        if grid:
            a, b = round(a / grid) * grid, round(b / grid) * grid
        intervals.append((a, b))
    assert _yeni(intervals) == _eski(intervals)
