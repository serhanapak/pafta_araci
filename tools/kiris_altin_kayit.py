"""Golden record of ``pafta.kiris._parcalari_ve_ciftleri_bul`` (docs §83.5, step 0).

The function is called directly with seeded random synthetic inputs. For
every input a SHA-256 digest of everything the function returns is kept:
the five outputs (axes, sources, remaining groups, matched fragment count,
analysis sources), the counters it writes to ``_olcum``, the number of
cancellation polls, or the type and text of the exception it raises. Floats
enter the digest as ``float.hex()``: the comparison is bit exact.

The record exists to show that a refactoring step leaves the function
unchanged. It says nothing about whether the outputs are right, and synthetic
agreement is not real-sheet accuracy. The digests depend on the platform's
``math`` library; a record is compared on the machine that wrote it.

Scenes are assembled from features that reach the function's stages:
parallel pairs, fragmented rails (touching, overlapping, T-joint gaps with
crossing arms, gaps bridged by a section note), narrow pairs with a width
note, staggered ends (column or host-beam cap), rails shared by beams in
line, competing triples, corner frames with column centres, rib fields,
duplicate boundary fragments, inclined fragments and noise lines; labelled
and unlabelled, in cm/mm/m drawings, rotated and moved.

    python -m tools.kiris_altin_kayit --yaz            # write the record
    python -m tools.kiris_altin_kayit --karsilastir    # recompute and compare
    python -m tools.kiris_altin_kayit --ek             # the targeted inputs (additional record)
    python -m tools.kiris_altin_kayit --buyuk          # 200 larger scenes, function and whole engine

No customer drawings are read.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import random
import sys
import time

# Run as a script, the tool must still read THIS tree's engine (not an installed copy).
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pafta.birim import Ayar
from pafta.hata import AnalizIptalEdildi
from pafta import kiris as _kiris

KAYIT = Path(__file__).with_name("kiris_altin_kayit.sha256")
ADET = 3000
TOHUM = 20261211
WIDTHS = (20.0, 25.0, 30.0, 35.0, 40.0, 50.0, 60.0)
LAYERS = ("BEAM", "KIRIS", "S-BEAM")


class _Sahne:
    """Lines, labels and column centres of one scene, in local centimetres."""

    def __init__(self, rng):
        self.rng = rng
        self.lines = []      # (p, q, layer, is_candidate)
        self.labels = []
        self.centers = []
        self.sayac = 0

    def line(self, p, q, layer, candidate=True):
        self.lines.append((p, q, layer, candidate))

    def label(self, at, layer, width=None, depth=50.0, family="K", height=None, identity=None):
        rng = self.rng
        self.sayac += 1
        name = identity or f"{family}{100 + self.sayac}"
        height = rng.choice((8.0, 12.0, 15.0, 20.0)) if height is None else height
        item = {
            "identity": name if family in ("K", "KZ") else "",
            "label_identity": name,
            "handle": f"T{self.sayac:X}",
            "layer": layer if rng.random() > 0.1 else layer.lower(),
            "wcs": at,
            "height": height,
            "section_width_ham": 0.0 if width is None else width,
            "section_dimensions_ham": None if width is None else [width, depth],
        }
        style = rng.random()
        if style < 0.6:
            item["wcs_orta"] = (at[0] + rng.uniform(-10, 10), at[1] + height / 2.0)
        elif style < 0.8:
            item["wcs_orta"] = None
        self.labels.append(item)
        return name


def _pair(s, x, y, length, width, layer):
    s.line((x, y), (x + length, y), layer)
    s.line((x, y + width), (x + length, y + width), layer)


def _f_plain(s, x, y, layer):
    rng = s.rng
    width, length = rng.choice(WIDTHS), rng.uniform(200.0, 700.0)
    _pair(s, x, y, length, width, layer)
    if rng.random() < 0.5:
        s.label((x + rng.uniform(0.2, 0.8) * length, y + width / 2.0), layer,
                width if rng.random() < 0.7 else None)
    if rng.random() < 0.5:
        s.centers.append((x, y + width / 2.0))
        s.centers.append((x + length, y + width / 2.0))


def _f_fragments(s, x, y, layer):
    """One rail cut into pieces that touch, leave a hair gap or overlap."""
    rng = s.rng
    width, length = rng.choice(WIDTHS), rng.uniform(300.0, 800.0)
    s.line((x, y + width), (x + length, y + width), layer)
    cuts = sorted(rng.uniform(0.1, 0.9) * length for _ in range(rng.randint(1, 3)))
    start = 0.0
    for cut in cuts + [length]:
        slack = rng.choice((0.0, 0.0, 0.4, 0.9, 1.5, -0.5, -3.0)) if cut < length else 0.0
        s.line((x + start, y), (x + cut - slack, y), layer)
        if cut < length and rng.random() < 0.2:
            s.centers.append((x + cut, y + rng.uniform(-20.0, 20.0)))
        start = cut
    if rng.random() < 0.4:
        s.label((x + length / 2.0, y + width / 2.0), layer, width)


def _f_t_joint(s, x, y, layer):
    """Near rail interrupted by a crossing member whose two faces attach."""
    rng = s.rng
    width, length = rng.choice(WIDTHS), rng.uniform(400.0, 900.0)
    gap = rng.choice(WIDTHS)
    at = rng.uniform(0.25, 0.65) * length
    stated = gap if rng.random() < 0.6 else rng.choice(WIDTHS)
    shift = (stated - gap) / 2.0 if rng.random() < 0.5 else 0.0
    s.line((x, y), (x + at, y), layer)
    s.line((x + at + gap, y), (x + length, y), layer)
    arm_layer = layer if rng.random() < 0.85 else rng.choice(LAYERS)
    arms = rng.random()
    first_len, second_len = rng.uniform(60.0, 300.0), rng.uniform(60.0, 300.0)
    if arms < 0.85:
        s.line((x + at - shift, y), (x + at - shift, y - first_len), arm_layer,
               candidate=rng.random() < 0.8)
    if arms > 0.1:
        # Mostly a parallel arm on the same side; sometimes opposite or slanted.
        turn = rng.random()
        end = (x + at + gap + shift, y - second_len)
        if turn < 0.08:
            end = (end[0], y + second_len)
        elif turn < 0.16:
            end = (end[0] + rng.choice((-1.0, 1.0)) * 0.2 * second_len, end[1])
        s.line((x + at + gap + shift, y), end, arm_layer, candidate=rng.random() < 0.8)
    far = rng.random()
    if far < 0.5:
        s.line((x, y + width), (x + length, y + width), layer)
    elif far < 0.8:
        # Far rail drawn as two lines overlapping by the crossing width.
        s.line((x, y + width), (x + at + gap, y + width), layer)
        s.line((x + at, y + width), (x + length, y + width), layer)
    else:
        s.line((x, y + width), (x + at, y + width), layer)
        s.line((x + at + gap, y + width), (x + length, y + width), layer)
    tags = rng.random()
    if tags < 0.3:
        s.label((x + at / 2.0, y + width / 2.0), layer, width if rng.random() < 0.5 else None)
        s.label((x + (at + gap + length) / 2.0, y + width / 2.0), layer,
                width if rng.random() < 0.5 else None)
    elif tags < 0.5:
        name = s.label((x + at / 2.0, y + width / 2.0), layer, width)
        s.label((x + (at + gap + length) / 2.0, y + width / 2.0), layer, width, identity=name)
    elif tags < 0.6:
        s.label((x + at / 2.0, y + rng.uniform(1.0, 6.0)), layer, None, height=8.0)
        s.label((x + (at + gap + length) / 2.0, y + rng.uniform(1.0, 6.0)), layer, None, height=8.0)
    if rng.random() < 0.5:
        s.label((x + at + gap / 2.0, y - rng.uniform(5.0, 50.0)), arm_layer, stated)


def _f_section_gap(s, x, y, layer):
    """Ribbed-slab boundary: gaps bridged only by a witness rail and a section note."""
    rng = s.rng
    width, length = rng.choice(WIDTHS), rng.uniform(300.0, 900.0)
    s.line((x, y + width), (x + length, y + width), layer)
    start = 0.0
    for _ in range(rng.randint(1, 4)):
        end = start + rng.uniform(40.0, 200.0)
        if end >= length - 20.0:
            break
        s.line((x + start, y), (x + end, y), layer)
        start = end + rng.choice((5.0, 10.0, 12.0, 20.0, 40.0, 79.0, 85.0))
    if start < length:
        s.line((x + start, y), (x + length, y), layer)
    for _ in range(rng.choice((0, 1, 1, 1, 2))):
        s.label((x + rng.uniform(0.05, 0.95) * length, y + width / 2.0 + rng.uniform(-3.0, 3.0)),
                layer, width if rng.random() < 0.8 else rng.choice(WIDTHS),
                family=rng.choice(("K", "KB", "NB")))


def _f_narrow(s, x, y, layer):
    rng = s.rng
    width, length = rng.choice((4.0, 6.0, 8.0, 9.5, 10.0, 80.0, 82.0)), rng.uniform(150.0, 500.0)
    _pair(s, x, y, length, width, layer)
    if rng.random() < 0.7:
        s.label((x + rng.uniform(0.1, 0.9) * length, y + width / 2.0), layer,
                width if rng.random() < 0.8 else 25.0, family=rng.choice(("K", "NB")))


def _f_staggered(s, x, y, layer):
    """One end staggered beyond the beam width: column, host beam or note decides."""
    rng = s.rng
    width, length = rng.choice(WIDTHS), rng.uniform(300.0, 700.0)
    stagger = rng.choice((width, width + 0.004, width * 1.2, 45.0, 70.0, 120.0))
    s.line((x, y), (x + length, y), layer)
    s.line((x + stagger, y + width), (x + length, y + width), layer)
    kind = rng.random()
    if kind < 0.3:
        s.centers.append((x + stagger / 2.0, y + width / 2.0))
    elif kind < 0.65:
        host = layer if rng.random() < 0.85 else rng.choice(LAYERS)
        s.line((x, y - rng.uniform(50.0, 200.0)), (x, y + rng.uniform(100.0, 300.0)), host,
               candidate=rng.random() < 0.7)
        low, high = y - rng.uniform(50.0, 200.0), y + rng.uniform(100.0, 300.0)
        if rng.random() < 0.5:
            low, high = high, low
        s.line((x + stagger, low), (x + stagger, high), host, candidate=rng.random() < 0.7)
    elif kind < 0.85:
        s.label((x + stagger + rng.uniform(10.0, 100.0), y + width / 2.0), layer, width)


def _f_shared_rail(s, x, y, layer):
    """One long rail with a partner per beam in line (docs §40)."""
    rng = s.rng
    width = rng.choice(WIDTHS)
    count = rng.randint(2, 4)
    station = 0.0
    for _ in range(count):
        span = rng.uniform(150.0, 400.0)
        s.line((x + station, y + width), (x + station + span, y + width), layer)
        if rng.random() < 0.85:
            s.label((x + station + span / 2.0, y + width / 2.0), layer,
                    width if rng.random() < 0.85 else None, family=rng.choice(("K", "KB")))
        station += span + rng.choice((0.0, 10.0, 20.0, 30.0))
    s.line((x, y), (x + station, y), layer)
    if rng.random() < 0.3:
        s.line((x, y - width), (x + rng.uniform(100.0, station), y - width), layer)


def _f_triple(s, x, y, layer):
    rng = s.rng
    length = rng.uniform(250.0, 600.0)
    first, second = rng.choice(WIDTHS), rng.choice(WIDTHS)
    for offset in (0.0, first, first + second):
        s.line((x + rng.choice((0.0, 0.0, 15.0)), y + offset),
               (x + length - rng.choice((0.0, 0.0, 25.0)), y + offset), layer)
    for _ in range(rng.choice((0, 1, 1, 2))):
        strip = rng.random() < 0.5
        s.label((x + rng.uniform(0.1, 0.9) * length,
                 y + (first / 2.0 if strip else first + second / 2.0)), layer,
                first if strip else second)


def _f_corner(s, x, y, layer):
    """Two members meeting at a corner; unequal rails, column centres at the ends."""
    rng = s.rng
    width = rng.choice(WIDTHS)
    a, b = rng.uniform(250.0, 600.0), rng.uniform(250.0, 600.0)
    inner = rng.choice((width, width, 0.5 * a, 0.3 * a))
    s.line((x, y), (x + a, y), layer)
    s.line((x, y + width), (x + a - inner, y + width), layer)
    s.line((x + a, y), (x + a, y + b), layer)
    s.line((x + a - width, y + width), (x + a - width, y + b), layer)
    if rng.random() < 0.8:
        s.centers.append((x, y + width / 2.0))
    if rng.random() < 0.8:
        s.centers.append((x + a - width / 2.0, y + b))
    if rng.random() < 0.3:
        s.centers.append((x + a - width / 2.0, y + width / 2.0))
    if rng.random() < 0.3:
        s.label((x + a / 3.0, y + width / 2.0), layer, width)


def _f_frame(s, x, y, layer):
    """Short-rail members chained at right angles between column centres."""
    rng = s.rng
    width = rng.choice(WIDTHS)
    a, b = rng.uniform(300.0, 600.0), rng.uniform(300.0, 600.0)
    cut = rng.uniform(0.3, 0.75)
    # Horizontal member: full outer rail, inner rail covering only part of it.
    s.line((x, y), (x + a, y), layer)
    s.line((x, y + width), (x + cut * a, y + width), layer)
    # Vertical member starting at the horizontal member's far end.
    s.line((x + a, y), (x + a, y + b), layer)
    s.line((x + a - width, y + (1 - cut) * b), (x + a - width, y + b), layer)
    s.centers.append((x, y + width / 2.0))
    s.centers.append((x + a - width / 2.0, y + b))
    if rng.random() < 0.5:
        s.centers.append((x + a - width / 2.0, y + width / 2.0))


def _f_ribs(s, x, y, layer):
    rng = s.rng
    width, clear = rng.choice((12.0, 15.0, 20.0)), rng.uniform(30.0, 75.0)
    length, offset = rng.uniform(250.0, 500.0), 0.0
    for index in range(rng.randint(3, 9)):
        step = rng.uniform(-0.05, 0.05) * length
        _pair(s, x + step, y + offset, length, width, layer)
        offset += width + clear
        if rng.random() < 0.2:
            s.label((x + length / 2.0, y + offset - clear - width / 2.0), layer, width, family="NB")


def _f_duplicate(s, x, y, layer):
    """A short boundary fragment drawn on top of a longer rail."""
    rng = s.rng
    width, length = rng.choice(WIDTHS), rng.uniform(250.0, 600.0)
    _pair(s, x, y, length, width, layer)
    part = rng.uniform(0.1, 0.9) * length
    kind = rng.random()
    if kind < 0.4:
        s.line((x, y), (x + part, y), layer)
    elif kind < 0.6:
        s.line((x + length, y), (x + length - part, y), layer if rng.random() < 0.8 else "OTHER")
    elif kind < 0.8:
        s.line((x + part / 2.0, y + rng.choice((0.0, 0.05, 0.5))), (x + part, y), layer)
    else:
        s.line((x - 30.0, y), (x + rng.choice((20.0, 60.0, 100.0)), y), layer)
    if rng.random() < 0.3:
        s.label((x + part / 2.0, y + width / 2.0), layer, width)
        s.label((x + (part + length) / 2.0, y + width / 2.0), layer, width)


def _f_inclined(s, x, y, layer):
    """Inclined member whose one rail is broken and independently rounded."""
    rng = s.rng
    width, length = rng.choice(WIDTHS), rng.uniform(250.0, 600.0)
    angle = math.radians(rng.uniform(5.0, 40.0))
    c, si = math.cos(angle), math.sin(angle)
    grid = rng.choice((0.0, 0.1, 0.5, 1.0))

    def at(t, n):
        px, py = x + t * c - n * si, y + t * si + n * c
        if grid:
            px, py = round(px / grid) * grid, round(py / grid) * grid
        return (px, py)

    s.line(at(0.0, width), at(length, width), layer)
    start = 0.0
    pieces = rng.randint(1, 4)
    for index in range(pieces):
        end = length if index == pieces - 1 else start + rng.uniform(0.15, 0.4) * length
        end = min(end, length)
        s.line(at(start, 0.0), at(end, 0.0), layer)
        if end >= length:
            break
        start = end + rng.choice((0.0, 0.0, 6.0, 15.0, 30.0))
    if rng.random() < 0.7:
        s.label(at(rng.uniform(0.1, 0.9) * length, width / 2.0), layer, width)


def _f_noise(s, x, y, layer):
    rng = s.rng
    for _ in range(rng.randint(1, 6)):
        p = (x + rng.uniform(0.0, 600.0), y + rng.uniform(0.0, 300.0))
        kind = rng.random()
        if kind < 0.1:
            q = p
        elif kind < 0.5:
            q = (p[0] + rng.uniform(-300.0, 300.0), p[1])
        else:
            q = (p[0] + rng.uniform(-300.0, 300.0), p[1] + rng.uniform(-300.0, 300.0))
        s.line(p, q, rng.choice((layer, layer, "OTHER", "")), candidate=rng.random() < 0.8)
    if rng.random() < 0.3:
        s.label((x + rng.uniform(0.0, 600.0), y + rng.uniform(0.0, 300.0)), layer,
                rng.choice((None, 25.0)))


FEATURES = (
    _f_plain, _f_fragments, _f_t_joint, _f_t_joint, _f_section_gap, _f_section_gap,
    _f_narrow, _f_staggered, _f_staggered, _f_shared_rail, _f_shared_rail, _f_triple,
    _f_corner, _f_frame, _f_frame, _f_ribs, _f_duplicate, _f_inclined, _f_inclined, _f_noise,
)


class _Poll:
    def __init__(self, stop_after=None):
        self.calls, self.stop_after = 0, stop_after

    def __call__(self):
        self.calls += 1
        return self.stop_after is not None and self.calls > self.stop_after


def girdi(index: int, tohum: int = TOHUM):
    """Positional and keyword arguments of one synthetic call."""
    rng = random.Random(tohum * 1_000_003 + index)
    scene = _Sahne(rng)
    main_layer = rng.choice(LAYERS)
    slots = [(col * 1100.0, row * 700.0) for row in range(3) for col in range(3)]
    rng.shuffle(slots)
    for position in range(rng.randint(1, 6)):
        x, y = slots[position]
        if rng.random() < 0.12 and position:
            # Now and then a feature is dropped onto the previous one.
            x, y = slots[position - 1][0] + rng.uniform(-60.0, 60.0), slots[position - 1][1] + rng.uniform(-60.0, 60.0)
        layer = main_layer if rng.random() < 0.85 else rng.choice(LAYERS)
        rng.choice(FEATURES)(scene, x, y, layer)

    unit = rng.choice(("cm", "cm", "cm", "mm", "m"))
    factor = {"cm": 1.0, "mm": 10.0, "m": 0.01}[unit]
    angle = rng.choice((0.0, 0.0, 90.0, 180.0, 270.0, rng.uniform(-180.0, 180.0)))
    c, si = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    if angle in (0.0, 90.0, 180.0, 270.0):
        c, si = float(round(c)), float(round(si))
    move = rng.choice(((0.0, 0.0), (0.0, 0.0), (1234.567, -987.654),
                       (250000.3, 410000.7), (-3.1e6, 2.7e6)))
    digits = rng.choice((None, None, 6, 3))

    def tr(point):
        px = (point[0] * c - point[1] * si) * factor + move[0]
        py = (point[0] * si + point[1] * c) * factor + move[1]
        if digits is not None:
            px, py = round(px, digits), round(py, digits)
        return (px, py)

    order = list(range(len(scene.lines)))
    rng.shuffle(order)
    cizgiler, handles, analysis, layers, supports = [], [], [], [], []
    with_analysis = rng.random() < 0.5
    for number, line_index in enumerate(order):
        p, q, layer, candidate = scene.lines[line_index]
        p, q = tr(p), tr(q)
        if rng.random() < 0.3:
            p, q = q, p
        handle = f"{0x100 + number:X}"
        if rng.random() < 0.95:
            supports.append((p, q, handle, layer))
        if not candidate:
            continue
        cizgiler.append((p, q))
        handles.append([handle] if rng.random() < 0.93 else [handle, f"D{number:X}"])
        analysis.append([f"A{number:X}"])
        layers.append(layer)
    labels = []
    for item in scene.labels:
        item = dict(item)
        item["wcs"] = tr(item["wcs"])
        if item.get("wcs_orta") is not None:
            item["wcs_orta"] = tr(item["wcs_orta"])
        item["height"] *= factor
        item["section_width_ham"] *= factor
        if item["section_dimensions_ham"] is not None:
            item["section_dimensions_ham"] = [value * factor for value in item["section_dimensions_ham"]]
        labels.append(item)
    centers = [tr(point) for point in scene.centers]

    special = rng.random()
    if special < 0.01 and cizgiler:
        # Non-finite coordinate: the grid fallbacks or the raised error are recorded.
        victim = rng.randrange(len(cizgiler))
        cizgiler[victim] = (cizgiler[victim][0], (rng.choice((math.inf, math.nan)), cizgiler[victim][1][1]))
    elif special < 0.02 and labels:
        labels[rng.randrange(len(labels))]["wcs"] = (math.nan, 0.0)
    elif special < 0.03 and labels:
        labels[rng.randrange(len(labels))]["height"] = "x"

    kwargs = {}
    context = rng.random()
    if context < 0.88:
        kwargs.update(destek_cizgileri=supports, cizgi_katmanlari=layers,
                      kaynak_kiris_etiketleri=labels)
    elif context < 0.92:
        kwargs.update(cizgi_katmanlari=layers, kaynak_kiris_etiketleri=labels)
    elif context < 0.96:
        kwargs.update(destek_cizgileri=supports, cizgi_katmanlari=layers)
    if with_analysis:
        kwargs["analysis_handles"] = analysis
    poll = None
    if rng.random() < 0.5:
        poll = _Poll(rng.randint(0, 6) if rng.random() < 0.06 else None)
        kwargs["iptal_kontrol"] = poll
    if rng.random() < 0.3:
        kwargs["_olcum"] = {}
    return (cizgiler, handles, Ayar.olustur(unit), centers), kwargs, poll


def _kanonik(value):
    if isinstance(value, float):
        return value.hex()
    if isinstance(value, (list, tuple)):
        return [_kanonik(item) for item in value]
    if isinstance(value, (str, int)) or value is None:
        return value
    raise TypeError(type(value).__name__)


_SURE = [0.0]   # seconds spent inside the function, completed calls only


def ozet(index: int, tohum: int = TOHUM):
    """Digest of one call and a coarse outcome class (not stored)."""
    return _cagri_ozeti(*girdi(index, tohum))


def _cagri_ozeti(args, kwargs, poll):
    started = time.perf_counter()
    try:
        axes, sources, remaining, matched, analysis_sources = _kiris._parcalari_ve_ciftleri_bul(
            *args, **kwargs)
    except AnalizIptalEdildi:
        record, outcome = {"iptal": poll.calls}, "cancelled"
    except Exception as error:  # the raised error is part of the recorded behaviour
        record, outcome = {"hata": type(error).__name__, "metin": str(error)}, "error"
    else:
        _SURE[0] += time.perf_counter() - started
        record = {
            "axes": _kanonik(axes), "sources": _kanonik(sources),
            "remaining": _kanonik(remaining), "matched": matched,
            "analysis_sources": _kanonik(analysis_sources),
        }
        outcome = "pairs" if axes else "no_pairs"
        measured = kwargs.get("_olcum")
        if measured is not None:
            record["olcum"] = {
                "anahtarlar": sorted(measured),
                "geometrik_cift_adedi": measured.get("geometrik_cift_adedi"),
                "birlesmis_parca_grubu": measured.get("birlesmis_parca_grubu"),
            }
        if poll is not None:
            record["yoklama"] = poll.calls
    text = json.dumps(record, sort_keys=True, ensure_ascii=True, allow_nan=True)
    return hashlib.sha256(text.encode("ascii")).hexdigest(), outcome


# --- Additional record: targeted inputs for statements no seeded input reaches ---
#
# The 3,000 seeded inputs leave 28 statements of the pairing code unexecuted.
# Each input below is built by hand to execute one or more of them (the tests
# in testler/test_kiris_eslestirme_hedefli.py assert that with an opcode
# trace). Their digests are kept in a second file, written by the ORIGINAL,
# undivided function (commit fc437ae); the 3,000-input record is not touched.

EK_KAYIT = Path(__file__).with_name("kiris_altin_kayit_ek.sha256")


def _ek_sahne(lines, labels=(), centers=(), unit_ayar=None, supports_extra=(), with_supports=True,
              with_layers=True):
    """Arguments from ``lines`` = (p, q, handle, layer, is_candidate) in drawing order."""
    cizgiler, handles, layers, supports = [], [], [], []
    for p, q, handle, layer, candidate in lines:
        supports.append((p, q, handle, layer))
        if candidate:
            cizgiler.append((p, q))
            handles.append([handle])
            layers.append(layer)
    supports.extend(supports_extra)
    kwargs = {"_olcum": {}}
    if with_supports:
        kwargs["destek_cizgileri"] = supports
    if with_layers:
        kwargs["cizgi_katmanlari"] = layers
    if labels:
        kwargs["kaynak_kiris_etiketleri"] = [dict(label) for label in labels]
    return (cizgiler, handles, unit_ayar or Ayar.olustur("cm"), list(centers)), kwargs, None


def _ek_etiket(name, at, width, layer="BEAM", height=10.0, **extra):
    label = {"identity": name, "label_identity": name, "handle": f"T-{name}-{width}", "layer": layer,
             "wcs": at, "height": height, "section_width_ham": width,
             "section_dimensions_ham": [width, 50.0]}
    label.update(extra)
    return label


def _ek_t_birlesimi(first_arm=((300.0, 0.0), (300.0, -200.0), "A1", "BEAM"),
                    second_arm=((350.0, 0.0), (350.0, -200.0), "A2", "BEAM"), **more):
    """A rail broken by a 50 cm crossing member whose two faces attach at the gap ends.

    Unchanged, the T-joint rule joins the two rail pieces and the beam is paired
    over its whole length (0..700).
    """
    lines = [
        ((0.0, 0.0), (300.0, 0.0), "R1", "BEAM", True),
        ((350.0, 0.0), (700.0, 0.0), "R2", "BEAM", True),
        ((0.0, 30.0), (700.0, 30.0), "R3", "BEAM", True),
        (*first_arm, False),
        (*second_arm, False),
    ]
    return _ek_sahne(lines, **more)


def _ek_egik_kol(x, length, degrees):
    """Crossing arm from (x, 0) downwards, leaning ``degrees`` from the perpendicular."""
    lean = math.radians(degrees)
    return ((x, 0.0), (x - length * math.sin(lean), -length * math.cos(lean)))


def _ek_kademeli(extra_lines):
    """Rails whose left ends are staggered by 60 cm; the staggered cap needs a witness."""
    lines = [
        ((0.0, 0.0), (500.0, 0.0), "R1", "BEAM", True),
        ((60.0, 30.0), (500.0, 30.0), "R2", "BEAM", True),
        *extra_lines,
    ]
    return _ek_sahne(lines)


def _ek_sonsuz_tolerans():
    import dataclasses
    ayar = dataclasses.replace(Ayar.olustur("cm"), tol_uc=math.inf)
    lines = [((0.0, 0.0), (300.0, 0.0), "R1", "BEAM", True),
             ((0.0, 30.0), (300.0, 30.0), "R2", "BEAM", True)]
    return _ek_sahne(lines, centers=[(0.0, 15.0)], unit_ayar=ayar, with_supports=False, with_layers=False)


def _ek_dev_koordinat_kucuk_olcek():
    """Explicit calibration of 1e-6 raw units per cm and coordinates near 1e305.

    The witness grid cell is then 3.2e-4 raw units and coordinate / cell is not
    finite. The two pieces lie on the line x = y, the only direction whose
    distance to the origin stays representable.
    """
    from pafta.birim import OlcekModeli
    ayar = Ayar.olustur("cm", OlcekModeli.acik_kalibrasyon("cm", 1e-6))
    big = 1e305
    step = math.ulp(big)
    at = lambda k: (big + k * step, big + k * step)
    lines = [(at(0), at(100), "R1", "BEAM", True), (at(101), at(200), "R2", "BEAM", True)]
    label = _ek_etiket("K1", at(50), 3e-5, height=1e-5)
    return _ek_sahne(lines, labels=[label], unit_ayar=ayar)


def _ek_ortak_ray_egik_es():
    """A 1000 cm rail whose 100 cm partner leans 0.2 degrees; a third line beside the partner.

    Seen from the short partner the long rail's ends are 3.5 cm apart in
    offset, so the relation read in that direction does not exist.
    """
    rise = 100.0 * math.sin(math.radians(0.2))
    run = 100.0 * math.cos(math.radians(0.2))
    lines = [
        ((0.0, 0.0), (1000.0, 0.0), "A", "BEAM", True),
        ((0.0, 30.0), (run, 30.0 + rise), "B", "BEAM", True),
        ((0.0, 60.0), (run, 60.0 + rise), "G", "BEAM", True),
    ]
    return _ek_sahne(lines, labels=[_ek_etiket("K1", (50.0, 15.0), 30.0)])


EK_GIRDILER = {
    # the unchanged T joint: none of the targeted statements run (control)
    "t_birlesimi_duz": _ek_t_birlesimi,
    # a second support line carries the first arm's handle on another layer
    "t_kol_handle_baska_katmanda": lambda: _ek_t_birlesimi(
        supports_extra=[((5000.0, 5000.0), (5100.0, 5000.0), "A1", "OTHER")]),
    # one identity written twice with different widths, one note beside each arm
    "t_kol_etiket_genislikleri_farkli": lambda: _ek_t_birlesimi(
        labels=[_ek_etiket("K1", (285.0, -100.0), 25.0), _ek_etiket("K1", (372.0, -100.0), 40.0)]),
    # both arms carry the same handle
    "t_iki_kol_ayni_handle": lambda: _ek_t_birlesimi(
        first_arm=((300.0, 0.0), (300.0, -200.0), "A", "BEAM"),
        second_arm=((350.0, 0.0), (350.0, -200.0), "A", "BEAM")),
    # arms leaning 0.2 degrees to opposite sides: each perpendicular enough, not parallel to each other
    "t_kollar_paralel_degil": lambda: _ek_t_birlesimi(
        first_arm=(*_ek_egik_kol(300.0, 200.0, 0.2), "A1", "BEAM"),
        second_arm=(*_ek_egik_kol(350.0, 200.0, -0.2), "A2", "BEAM")),
    # parallel arms leaning 0.2 degrees over 400 cm: the free ends leave the gap stations by 1.4 cm
    "t_kol_ucu_istasyon_disinda": lambda: _ek_t_birlesimi(
        first_arm=(*_ek_egik_kol(300.0, 400.0, 0.2), "A1", "BEAM"),
        second_arm=(*_ek_egik_kol(350.0, 400.0, 0.2), "A2", "BEAM")),
    # support line without a handle; support line with a non-finite end
    "destek_handle_bos": lambda: _ek_t_birlesimi(
        supports_extra=[((300.0, 0.0), (300.0, 200.0), "", "BEAM"), ((350.0, 0.0), (350.0, 200.0), None, "BEAM")]),
    "destek_ucu_sonlu_degil": lambda: _ek_t_birlesimi(
        supports_extra=[((300.0, 0.0), (math.inf, 200.0), "N1", "BEAM"), ((math.nan, 0.0), (350.0, 200.0), "N2", "BEAM")]),
    # a 300 m diagonal covers more than 4096 witness grid cells
    "tanik_genis_kutu": lambda: _ek_sahne(
        [((0.0, 0.0), (300.0, 0.0), "R1", "BEAM", True), ((0.0, 30.0), (300.0, 30.0), "R2", "BEAM", True),
         ((0.0, 1000.0), (30000.0, 31000.0), "D1", "BEAM", True)],
        labels=[_ek_etiket("K1", (150.0, 15.0), 30.0)]),
    # coordinates near 1e14: the query margin (1e-9 of the coordinate) spans more than 4096 cells
    "tanik_genis_sorgu": lambda: _ek_sahne(
        [((1e14, 1e14), (1e14 + 300.0, 1e14), "R1", "BEAM", True),
         ((1e14, 1e14 + 30.0), (1e14 + 300.0, 1e14 + 30.0), "R2", "BEAM", True),
         ((1e14, 1e14 + 500.0), (1e14 + 300.0, 1e14 + 500.0), "S1", "BEAM", True)],
        labels=[_ek_etiket("K1", (1e14 + 150.0, 1e14 + 15.0), 30.0)]),
    "tanik_sonlu_olmayan_hucre": _ek_dev_koordinat_kucuk_olcek,
    # staggered cap: a support line shorter than the tolerance beside the cap, alone
    "kapak_kisa_ilk_cizgi": lambda: _ek_kademeli([((0.0, 0.2), (0.5, 0.2), "T", "BEAM", False)]),
    # staggered cap between two host faces, with such a short line listed between them
    "kapak_kisa_ikinci_cizgi": lambda: _ek_kademeli([
        ((0.0, -100.0), (0.0, 200.0), "H1", "BEAM", False),
        ((0.0, 0.2), (0.5, 0.2), "T", "BEAM", False),
        ((60.0, -100.0), (60.0, 200.0), "H2", "BEAM", False)]),
    # two beams in line meeting at a column
    "ayni_dogrultuda_iki_kiris": lambda: _ek_sahne(
        [((0.0, 0.0), (300.0, 0.0), "R1", "BEAM", True), ((0.0, 30.0), (300.0, 30.0), "R2", "BEAM", True),
         ((300.0, 0.0), (600.0, 0.0), "R3", "BEAM", True), ((300.0, 30.0), (600.0, 30.0), "R4", "BEAM", True)],
        centers=[(0.0, 15.0), (300.0, 15.0), (600.0, 15.0)]),
    # endpoint tolerance that is not finite (no Ayar.olustur call produces one)
    "tolerans_sonsuz": _ek_sonsuz_tolerans,
    "ortak_ray_esin_iliskisi_yok": _ek_ortak_ray_egik_es,
    # shared rail: the note has no insertion point, only a text body centre
    "ortak_ray_etiket_noktasi_bos": lambda: _ek_sahne(
        [((0.0, 0.0), (1000.0, 0.0), "R", "BEAM", True), ((0.0, 30.0), (100.0, 30.0), "G", "BEAM", True)],
        labels=[_ek_etiket("K1", (), 30.0, wcs_orta=(50.0, 15.0))]),
}


def ek_ozet(name: str):
    """Digest and outcome class of one targeted input."""
    return _cagri_ozeti(*EK_GIRDILER[name]())


def ek_kayit(kayit: Path = EK_KAYIT):
    rows = (line.split() for line in kayit.read_text(encoding="ascii").splitlines()
            if line and not line.startswith("#"))
    return {name: digest for name, digest in rows}


def _ek_main(yaz: bool, kayit: Path) -> int:
    digests = {name: ek_ozet(name) for name in EK_GIRDILER}
    summary = ", ".join(f"{name}={outcome}" for name, (_digest, outcome) in digests.items())
    if yaz:
        header = f"# kiris_altin_kayit additional record, {len(digests)} targeted inputs\n"
        kayit.write_text(header + "".join(f"{name} {digest}\n" for name, (digest, _o) in digests.items()),
                         encoding="ascii")
        print(f"{len(digests)} targeted inputs written to {kayit.name} ({summary})")
        return 0
    recorded = ek_kayit(kayit)
    different = sorted(name for name in set(recorded) | set(digests)
                       if recorded.get(name) != digests.get(name, (None,))[0])
    for name in different:
        print(f"targeted input {name}: differs")
    print(f"{len(digests)} targeted inputs, {len(different)} differences ({summary})")
    return 1 if different else 0


# --- Larger scenes: the same features on a wide grid (profiling and old/new equality) ---

BUYUK_TOHUM = 20261212


def buyuk_sahne(index: int, ozellik: int, tohum: int = BUYUK_TOHUM):
    """A scene of ``ozellik`` features on a square grid of slots, in local centimetres.

    Returns ``(scene, main_layer, rng)``; the scene holds lines, labels and
    column centres as ``_Sahne`` does. Dense on purpose: every slot is used
    and one feature in eight is dropped onto its neighbour.
    """
    rng = random.Random(tohum * 1_000_003 + index)
    scene = _Sahne(rng)
    main_layer = rng.choice(LAYERS)
    side = max(1, math.isqrt(ozellik - 1) + 1)
    slots = [(col * 1100.0, row * 700.0) for row in range(side) for col in range(side)]
    rng.shuffle(slots)
    for position in range(ozellik):
        x, y = slots[position]
        if rng.random() < 0.12 and position:
            x, y = slots[position - 1][0] + rng.uniform(-60.0, 60.0), slots[position - 1][1] + rng.uniform(-60.0, 60.0)
        layer = main_layer if rng.random() < 0.85 else rng.choice(LAYERS)
        rng.choice(FEATURES)(scene, x, y, layer)
    return scene, main_layer, rng


def buyuk_girdi(index: int, ozellik: int, tohum: int = BUYUK_TOHUM):
    """Arguments of one direct call of the pairing function on a larger scene (finite input only)."""
    scene, _main_layer, rng = buyuk_sahne(index, ozellik, tohum)
    unit = rng.choice(("cm", "cm", "mm", "m"))
    factor = {"cm": 1.0, "mm": 10.0, "m": 0.01}[unit]
    angle = rng.choice((0.0, 0.0, 90.0, rng.uniform(-180.0, 180.0)))
    c, si = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    if angle in (0.0, 90.0):
        c, si = float(round(c)), float(round(si))
    move = rng.choice(((0.0, 0.0), (1234.567, -987.654), (250000.3, 410000.7)))

    def tr(point):
        return ((point[0] * c - point[1] * si) * factor + move[0],
                (point[0] * si + point[1] * c) * factor + move[1])

    order = list(range(len(scene.lines)))
    rng.shuffle(order)
    cizgiler, handles, analysis, layers, supports = [], [], [], [], []
    for number, line_index in enumerate(order):
        p, q, layer, candidate = scene.lines[line_index]
        p, q = tr(p), tr(q)
        if rng.random() < 0.3:
            p, q = q, p
        handle = f"{0x100 + number:X}"
        supports.append((p, q, handle, layer))
        if not candidate:
            continue
        cizgiler.append((p, q))
        handles.append([handle])
        analysis.append([f"A{number:X}"])
        layers.append(layer)
    labels = []
    for item in scene.labels:
        item = dict(item)
        item["wcs"] = tr(item["wcs"])
        if item.get("wcs_orta") is not None:
            item["wcs_orta"] = tr(item["wcs_orta"])
        item["height"] *= factor
        item["section_width_ham"] *= factor
        if item["section_dimensions_ham"] is not None:
            item["section_dimensions_ham"] = [value * factor for value in item["section_dimensions_ham"]]
        labels.append(item)
    centers = [tr(point) for point in scene.centers]
    kwargs = {"destek_cizgileri": supports, "cizgi_katmanlari": layers, "kaynak_kiris_etiketleri": labels,
              "analysis_handles": analysis, "_olcum": {}}
    return (cizgiler, handles, Ayar.olustur(unit), centers), kwargs, None


def buyuk_cizim(index: int, ozellik: int, tohum: int = BUYUK_TOHUM):
    """The larger scene as a DXF document: ``(doc, beam_layers, column_centres)`` in centimetres.

    Lines become LINE entities on their layer (non-candidate lines included),
    labels become TEXT such as ``K101 25/50`` on the member's layer.
    """
    import ezdxf

    scene, _main_layer, rng = buyuk_sahne(index, ozellik, tohum)
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    order = list(range(len(scene.lines)))
    rng.shuffle(order)
    for line_index in order:
        p, q, layer, _candidate = scene.lines[line_index]
        if rng.random() < 0.3:
            p, q = q, p
        msp.add_line(p, q, dxfattribs={"layer": layer or "0"})
    for item in scene.labels:
        text = item["label_identity"]
        if item["section_dimensions_ham"] is not None:
            width, depth = item["section_dimensions_ham"]
            text += f" {width:g}/{depth:g}"
        msp.add_text(text, dxfattribs={"layer": item["layer"], "height": item["height"],
                                       "insert": item["wcs"]})
    return doc, list(LAYERS), list(scene.centers)


# Record of the larger scenes: complete outputs of the pairing function called
# directly, and of the whole beam engine on the scene as a DXF document. It is
# written before an optimization and compared after it (old/new equality).

BUYUK_KAYIT = Path(__file__).with_name("kiris_altin_kayit_buyuk.sha256")
BUYUK_ADET = 200


def buyuk_eslestirme_ozeti(index: int):
    """Digest of the pairing function on larger scene ``index`` (40 to 160 features)."""
    return _cagri_ozeti(*buyuk_girdi(index, 40 + 30 * (index % 5)))[0]


def _motor_kanonik(value):
    if isinstance(value, float):
        return value.hex()
    if isinstance(value, (str, int)) or value is None:
        return value
    if isinstance(value, (list, tuple)):
        return [_motor_kanonik(item) for item in value]
    if isinstance(value, dict):
        return {str(key): _motor_kanonik(item) for key, item in sorted(value.items(), key=lambda kv: str(kv[0]))}
    if isinstance(value, (set, frozenset)):
        return sorted(json.dumps(_motor_kanonik(item), sort_keys=True) for item in value)
    if hasattr(value, "__dataclass_fields__"):
        return {name: _motor_kanonik(getattr(value, name)) for name in value.__dataclass_fields__}
    raise TypeError(type(value).__name__)


def buyuk_motor_ozeti(index: int):
    """Digest of everything ``kirisleri_isle`` returns for larger scene ``index`` (16 to 40 features)."""
    from pafta.dil import dil_baglami

    doc, layers, centers = buyuk_cizim(index, 16 + 8 * (index % 4))
    with dil_baglami("tr"):
        result = _kiris.kirisleri_isle(doc, doc.modelspace(), layers, centers, Ayar.olustur("cm"),
                                       duzelt=False)
    text = json.dumps(_motor_kanonik(result), sort_keys=True, ensure_ascii=True, allow_nan=True)
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def buyuk_ozetler(adet: int = BUYUK_ADET):
    rows = {}
    for index in range(adet):
        rows[f"eslestirme-{index}"] = buyuk_eslestirme_ozeti(index)
        rows[f"motor-{index}"] = buyuk_motor_ozeti(index)
    return rows


def _buyuk_main(yaz: bool, kayit: Path) -> int:
    started = time.perf_counter()
    rows = buyuk_ozetler()
    elapsed = f"{time.perf_counter() - started:.1f} s"
    if yaz:
        header = f"# kiris_altin_kayit larger scenes tohum={BUYUK_TOHUM} adet={BUYUK_ADET}\n"
        kayit.write_text(header + "".join(f"{name} {digest}\n" for name, digest in rows.items()),
                         encoding="ascii")
        print(f"{len(rows)} larger-scene digests written to {kayit.name}; {elapsed}")
        return 0
    recorded = ek_kayit(kayit)
    different = [name for name in rows if recorded.get(name) != rows[name]]
    for name in different[:50]:
        print(f"larger scene {name}: differs")
    print(f"{len(rows)} larger-scene digests, {len(different)} differences; {elapsed}")
    return 1 if different or len(recorded) != len(rows) else 0


def hesapla(adet: int = ADET, tohum: int = TOHUM):
    digests, outcomes = [], {}
    for index in range(adet):
        digest, outcome = ozet(index, tohum)
        digests.append(digest)
        outcomes[outcome] = outcomes.get(outcome, 0) + 1
    return digests, outcomes


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--yaz", action="store_true", help="write the record file")
    mode.add_argument("--karsilastir", action="store_true",
                      help="recompute and report every difference from the record file")
    mode.add_argument("--ek", action="store_true",
                      help="recompute the targeted inputs and compare with the additional record")
    mode.add_argument("--ek-yaz", action="store_true", help="write the additional record file")
    mode.add_argument("--buyuk", action="store_true",
                      help="recompute the larger scenes and compare with their record")
    mode.add_argument("--buyuk-yaz", action="store_true", help="write the larger-scene record file")
    parser.add_argument("--kayit", type=Path, default=None)
    options = parser.parse_args(argv)
    if options.buyuk or options.buyuk_yaz:
        return _buyuk_main(options.buyuk_yaz, options.kayit or BUYUK_KAYIT)
    if options.ek or options.ek_yaz:
        return _ek_main(options.ek_yaz, options.kayit or EK_KAYIT)
    options.kayit = options.kayit or KAYIT

    started = time.perf_counter()
    digests, outcomes = hesapla()
    elapsed = time.perf_counter() - started
    summary = ", ".join(f"{key}={outcomes[key]}" for key in sorted(outcomes))
    elapsed = f"{elapsed:.2f} s, of which {_SURE[0]:.3f} s inside the function"
    if options.yaz:
        header = f"# kiris_altin_kayit tohum={TOHUM} adet={ADET}\n"
        options.kayit.write_text(header + "\n".join(digests) + "\n", encoding="ascii")
        print(f"{len(digests)} inputs written to {options.kayit.name} ({summary}); {elapsed}")
        return 0
    lines = options.kayit.read_text(encoding="ascii").splitlines()
    recorded = [line for line in lines if line and not line.startswith("#")]
    different = [index for index, (old, new) in enumerate(zip(recorded, digests)) if old != new]
    if len(recorded) != len(digests):
        print(f"record holds {len(recorded)} digests, {len(digests)} were computed")
    for index in different[:50]:
        print(f"input {index}: differs")
    print(f"{len(digests)} inputs, {len(different)} differences ({summary}); {elapsed}")
    return 0 if not different and len(recorded) == len(digests) else 1


if __name__ == "__main__":
    sys.exit(main())
