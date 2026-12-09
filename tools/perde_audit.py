"""Deterministic lab for the wall engine (``pafta.perde.perdeleri_isle``).

Every scenario is a small synthetic drawing whose expected wall records follow
from the parameters used to draw it, not from the engine. Families:

- ``open_pair``: one labelled wall drawn as two open LINE faces, any angle.
- ``open_pair_diagonal``: the same on an exact 45/135/225/315 degree diagonal.
- ``open_pair_level``: the same, level, one face one float step off level.
- ``closed``: a closed LWPOLYLINE or HATCH rectangle; ratios around the wall
  threshold of the default code profile (6.0, band 0.001).
- ``cross_representation``: LWPOLYLINE and HATCH on one boundary are one wall
  with both sources; two equal LWPOLYLINEs stay two walls.
- ``block``: the rectangle inside a block, placed by INSERT and MINSERT with
  rotation, uniform scale and mirroring.
- ``shared_layer``: a shared column/wall layer; every source of one boundary
  is reported once.
- ``crowd``: many lines and rectangles with exact repeats. No expectation;
  used with ``--baseline`` to compare an older engine file field by field.

Example: python -m tools.perde_audit --output /tmp/perde-audit
No customer drawings are read. Synthetic agreement is not real-sheet accuracy.
"""
from __future__ import annotations

import argparse
import dataclasses
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import random
import sys
import time
from collections import Counter

import ezdxf

from pafta import perde as product
from pafta.birim import Ayar

WALL, TEXT, SHARED = "PERDE", "YAZI", "DUSEY"
THRESHOLD, BAND = 6.0, 0.001  # default profile: TBDY 2018, band counted as 6.0
RATIOS = (4.0, 5.9, 5.99, 5.9985, 5.9995, 6.0, 6.0005, 6.5, 10.0)
FAMILIES = {
    "open_pair": "labelled open LINE pair at any angle",
    "open_pair_diagonal": "labelled open LINE pair on an exact diagonal",
    "open_pair_level": "labelled level open LINE pair, one face one float step off level",
    "closed": "closed rectangle, ratios around the wall threshold",
    "cross_representation": "LWPOLYLINE and HATCH on one boundary; equal twins",
    "block": "rectangle in a block placed by INSERT and MINSERT",
    "shared_layer": "shared column/wall layer, sources of one boundary",
    "crowd": "many entities with exact repeats (baseline comparison only)",
}


def wall_class(ratio: float) -> str:
    return "PERDE_ADAYI" if ratio >= THRESHOLD - BAND else "BELIRSIZ"


def _placer(angle: float, offset):
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return lambda x, y: (c * x - s * y + offset[0], s * x + c * y + offset[1])


def _rectangle(thickness, length, place, rng):
    points = [place(0, 0), place(length, 0), place(length, thickness), place(0, thickness)]
    start = rng.randrange(4)
    points = points[start:] + points[:start]
    return points[::-1] if rng.getrandbits(1) else points


def _hatch(msp, points, layer):
    hatch = msp.add_hatch(dxfattribs={"layer": layer})
    hatch.paths.add_polyline_path(points, is_closed=True)
    return hatch


def _open_pair(msp, rng, params, angle):
    thickness = rng.choice((20, 25, 30, 35, 40))
    length = rng.randint(100, 12 * thickness)
    offset = (rng.uniform(-5000, 5000), rng.uniform(-5000, 5000))
    place = _placer(angle, offset)
    params.update(thickness=thickness, length=length, angle=angle, offset=offset)
    for face in (0.0, float(thickness)):
        a, b = place(0.0, face), place(float(length), face)
        if rng.getrandbits(1):
            a, b = b, a
        msp.add_line(a, b, dxfattribs={"layer": WALL})
    msp.add_text(f"PB{rng.randint(1, 99)} {thickness}/{length}", dxfattribs={
        "layer": TEXT, "height": 8, "insert": place(length * 0.4, thickness * 0.3)})
    return {"walls": [("LINE_PAIR", thickness, length, wall_class(length / thickness), None)]}


def _open_pair_level(msp, rng, params):
    thickness = rng.choice((20, 25, 30, 35, 40))
    length = rng.randint(100, 12 * thickness)
    params.update(thickness=thickness, length=length)
    # One end of one face is the next float below its level: a direction a
    # hair under zero degrees, far inside the 0.25 degree parallel tolerance.
    lower_end = math.nextafter(float(thickness), 0.0) if rng.getrandbits(1) else float(thickness)
    faces = [((0.0, 0.0), (float(length), math.nextafter(0.0, -1.0) if lower_end == thickness else 0.0)),
             ((0.0, float(thickness)), (float(length), lower_end))]
    for a, b in faces:
        if rng.getrandbits(1):
            a, b = b, a
        msp.add_line(a, b, dxfattribs={"layer": WALL})
    msp.add_text(f"PB{rng.randint(1, 99)} {thickness}/{length}", dxfattribs={
        "layer": TEXT, "height": 8, "insert": (length * 0.4, thickness * 0.3)})
    return {"walls": [("LINE_PAIR", thickness, length, wall_class(length / thickness), None)]}


def _closed(msp, rng, params):
    thickness, ratio = rng.choice((20, 25, 30, 40)), rng.choice(RATIOS)
    kind = rng.choice(("LWPOLYLINE", "HATCH"))
    angle, offset = rng.uniform(0, 360), (rng.uniform(-5000, 5000), rng.uniform(-5000, 5000))
    params.update(thickness=thickness, ratio=ratio, kind=kind, angle=angle, offset=offset)
    points = _rectangle(thickness, thickness * ratio, _placer(angle, offset), rng)
    if kind == "HATCH":
        _hatch(msp, points, WALL)
    else:
        msp.add_lwpolyline(points, close=True, dxfattribs={"layer": WALL})
    return {"walls": [(kind, thickness, thickness * ratio, wall_class(ratio), [kind])]}


def _cross_representation(msp, rng, params):
    thickness, ratio = rng.choice((20, 25, 30, 40)), rng.choice((4.0, 6.0, 8.0))
    variant = rng.choice(("pline+hatch", "hatch+pline", "twins"))
    angle, offset = rng.uniform(0, 360), (rng.uniform(-5000, 5000), rng.uniform(-5000, 5000))
    params.update(thickness=thickness, ratio=ratio, variant=variant, angle=angle, offset=offset)
    place, length = _placer(angle, offset), thickness * ratio
    shape = lambda: _rectangle(thickness, length, place, rng)
    cls = wall_class(ratio)
    if variant == "twins":
        for _ in range(2):
            msp.add_lwpolyline(shape(), close=True, dxfattribs={"layer": WALL})
        return {"walls": [("LWPOLYLINE", thickness, length, cls, ["LWPOLYLINE"])] * 2}
    for kind in variant.split("+"):
        if kind == "hatch":
            _hatch(msp, shape(), WALL)
        else:
            msp.add_lwpolyline(shape(), close=True, dxfattribs={"layer": WALL})
    first = "LWPOLYLINE" if variant.startswith("pline") else "HATCH"
    return {"walls": [(first, thickness, length, cls, ["HATCH", "LWPOLYLINE"])]}


def _block(doc, msp, rng, params):
    thickness, ratio = rng.choice((20, 25, 30, 40)), rng.choice((4.0, 6.0, 8.0))
    child_layer = rng.choice(("0", WALL))
    block = doc.blocks.new("W")
    block.add_lwpolyline(_rectangle(thickness, thickness * ratio, _placer(0.0, (0.0, 0.0)), rng),
                         close=True, dxfattribs={"layer": child_layer})
    placements, walls = [], []
    for index in range(rng.randint(1, 3)):
        scale = rng.choice((0.5, 1.0, 2.0))
        mirror = bool(rng.getrandbits(1))
        rows, cols = (1, 1) if index else (rng.randint(1, 2), rng.randint(2, 3))
        attribs = {"layer": WALL, "rotation": rng.uniform(0, 360),
                   "xscale": -scale if mirror else scale, "yscale": scale}
        if rows * cols > 1:
            attribs.update(row_count=rows, column_count=cols, row_spacing=3000.0, column_spacing=4000.0)
        msp.add_blockref("W", (index * 40000.0 + rng.uniform(-500, 500), rng.uniform(-500, 500)),
                         dxfattribs=attribs)
        placements.append({"scale": scale, "mirror": mirror, "rows": rows, "cols": cols})
        walls += [("LWPOLYLINE", thickness * scale, thickness * ratio * scale, wall_class(ratio),
                   ["LWPOLYLINE"])] * (rows * cols)
    params.update(thickness=thickness, ratio=ratio, child_layer=child_layer, placements=placements)
    return {"walls": walls, "placements_distinct": True}


def _shared_layer(msp, rng, params):
    variant = rng.choice(("rectangle", "compound", "line_loop"))
    angle = rng.choice((0.0, 90.0, 180.0, 270.0, rng.uniform(0, 360)))
    offset = (rng.uniform(-5000, 5000), rng.uniform(-5000, 5000))
    place = _placer(angle, offset)
    params.update(variant=variant, angle=angle, offset=offset)
    if variant == "rectangle":
        thickness = rng.choice((25, 30))
        points = [place(0, 0), place(thickness * 8, 0), place(thickness * 8, thickness), place(0, thickness)]
        kind, types = "ORTAK_DUSEY_KATMAN_DIKDORTGEN_PERDE_GEOMETRISI", {"LWPOLYLINE": 1, "HATCH": 1}
    else:
        points = [place(0, 0), place(300, 0), place(300, 30), place(30, 30), place(30, 200), place(0, 200)]
        kind, types = "ORTAK_DUSEY_KATMAN_BILESIK_KESIT", {"LWPOLYLINE": 1, "HATCH": 1}
    if variant == "line_loop":
        for a, b in zip(points, points[1:] + points[:1]):
            msp.add_line(a, b, dxfattribs={"layer": SHARED})
        _hatch(msp, points, "0")
        kind, types = "SECILI_KATMAN_LINE_DONGUSU_BILESIK_DUSEY_KESIT", {"LINE": 6, "HATCH": 1}
    else:
        msp.add_lwpolyline(points, close=True, dxfattribs={"layer": SHARED})
        _hatch(msp, points, SHARED)
    return {"walls": [], "candidates": [(kind, types)], "shared": True}


def _crowd(msp, rng, params):
    count = params["entities"] = 240
    made = []
    for _ in range(count):
        if made and rng.random() < 0.2:  # exact repeat, same or other representation
            kind, data = rng.choice(made)
            kind = rng.choice(("LWPOLYLINE", "HATCH")) if kind != "LINE" else "LINE"
        else:
            angle = rng.choice((0.0, 90.0, 45.0, 135.0, rng.uniform(0, 360)))
            place = _placer(angle, (rng.uniform(-4000, 4000), rng.uniform(-4000, 4000)))
            if rng.random() < 0.6:
                kind, data = "LINE", (place(0, 0), place(rng.uniform(90, 600), 0))
            else:
                kind = rng.choice(("LWPOLYLINE", "HATCH"))
                data = _rectangle(rng.choice((20, 25, 30)), rng.uniform(60, 400), place, rng)
        made.append((kind, data))
        if kind == "LINE":
            msp.add_line(data[0], data[1], dxfattribs={"layer": WALL})
        elif kind == "HATCH":
            _hatch(msp, data, WALL)
        else:
            msp.add_lwpolyline(data, close=True, dxfattribs={"layer": WALL})
    return None


def scenario(seed: int, family: str):
    """Return (document, parameters, expectation); expectation None = no oracle."""
    if family not in FAMILIES:
        raise ValueError(f"unknown family: {family}")
    rng = random.Random(seed)
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    params = {"family": family}
    if family == "open_pair":
        expected = _open_pair(msp, rng, params, rng.uniform(0, 360))
    elif family == "open_pair_diagonal":
        expected = _open_pair(msp, rng, params, rng.choice((45.0, 135.0, 225.0, 315.0)))
    elif family == "open_pair_level":
        expected = _open_pair_level(msp, rng, params)
    elif family == "closed":
        expected = _closed(msp, rng, params)
    elif family == "cross_representation":
        expected = _cross_representation(msp, rng, params)
    elif family == "block":
        expected = _block(doc, msp, rng, params)
    elif family == "shared_layer":
        expected = _shared_layer(msp, rng, params)
    else:
        expected = _crowd(msp, rng, params)
    return doc, params, expected


def run(doc, expected=None, engine=product):
    shared = bool(expected and expected.get("shared"))
    return engine.perdeleri_isle(doc, doc.modelspace(), [] if shared else [WALL], Ayar.olustur("cm"),
                                 duzelt=False, ortak_katmanlar=[SHARED] if shared else None)


def check(result, expected) -> list[str]:
    """Disagreements between the engine result and the drawn parameters."""
    problems = []
    remaining = list(result.perdeler)
    for kind, thickness, length, cls, types in expected["walls"]:
        for item in remaining:
            if (item.tur == kind and item.geometri_dogrulandi and item.sinif == cls
                    and abs(item.kalinlik - thickness) <= 1e-6 * max(1.0, thickness)
                    and abs(item.uzunluk - length) <= 1e-6 * max(1.0, length)
                    and (types is None or sorted(str(rel.get("entity_turu")) for rel in item.kaynak_iliskileri) == types)):
                remaining.remove(item)
                break
        else:
            problems.append(f"missing wall {kind} {thickness}x{length} {cls} {types}")
    if remaining:
        problems.append("unexpected records: " + ", ".join(
            f"{item.tur}/{item.sinif}/{item.kalinlik:.6g}x{item.uzunluk:.6g}" for item in remaining))
    if expected.get("placements_distinct"):
        keys = [(item.kaynak_insert_handle, item.yerlesim_kimligi) for item in result.perdeler]
        if len(set(keys)) != len(keys) or not all(key[0] for key in keys):
            problems.append("placement identity missing or repeated")
    if "candidates" in expected:
        got = sorted((c.get("aday_turu"), sorted(Counter(str(rel.get("entity_turu")) for rel in c.get("kaynak_iliskileri", ())).items()))
                     for c in result.geometrik_adaylar)
        want = sorted((kind, sorted(types.items())) for kind, types in expected["candidates"])
        if got != want:
            problems.append(f"shared-layer candidates {got} != {want}")
    return problems


def canonical(result) -> str:
    """Every reported field as text, for an exact old/new comparison."""
    return json.dumps({
        "perdeler": [dataclasses.asdict(item) for item in result.perdeler],
        "eksenler": result.eksenler,
        "bulgular": [dataclasses.asdict(item) if dataclasses.is_dataclass(item) else repr(item)
                     for item in result.bulgular],
        "geometrik_adaylar": result.geometrik_adaylar,
    }, sort_keys=True, default=repr, ensure_ascii=False)


def load_engine(path: Path):
    spec = importlib.util.spec_from_file_location("pafta_perde_baseline", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--count", type=int, default=500, help="scenarios per family")
    parser.add_argument("--seed-start", type=int, default=600000)
    parser.add_argument("--family", action="append", choices=sorted(FAMILIES))
    parser.add_argument("--baseline", type=Path, help="older copy of pafta/perde.py to compare")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    root = Path(__file__).resolve().parents[1]
    hashes = {name: hashlib.sha256((root / name).read_bytes()).hexdigest()
              for name in ("pafta/perde.py", "pafta/birim.py", "tools/perde_audit.py")}
    baseline = load_engine(args.baseline) if args.baseline else None
    if baseline:
        hashes["baseline"] = hashlib.sha256(args.baseline.read_bytes()).hexdigest()
    summary = {"seed_start": args.seed_start, "count_per_family": args.count,
               "engine_sha256": hashes, "families": {}}
    started = time.perf_counter()
    with (args.output / "results.jsonl").open("w") as stream:
        for order, family in enumerate(args.family or list(FAMILIES)):
            counts, saved, seconds, old_seconds = Counter(), 0, 0.0, 0.0
            for i in range(args.count):
                seed = args.seed_start + order * 100000 + i
                doc, params, expected = scenario(seed, family)
                t0 = time.perf_counter()
                result = run(doc, expected)
                seconds += time.perf_counter() - t0
                problems = check(result, expected) if expected is not None else []
                row = {"seed": seed, "parameters": params, "problems": problems,
                       "records": len(result.perdeler),
                       "classes": dict(Counter(item.sinif for item in result.perdeler))}
                if expected is not None:
                    counts["agree" if not problems else "disagree"] += 1
                    # A verified boundary reported uncertain without the ratio finding.
                    explained = {b.handle for b in result.bulgular if b.kod == "PERDE_ORAN_YETERSIZ"}
                    row["uncertain_without_ratio_finding"] = sum(
                        item.geometri_dogrulandi and item.sinif == "BELIRSIZ" and item.handle not in explained
                        for item in result.perdeler)
                    counts["uncertain_without_ratio_finding"] += row["uncertain_without_ratio_finding"]
                if baseline:
                    t0 = time.perf_counter()
                    old = run(doc, expected, baseline)
                    old_seconds += time.perf_counter() - t0
                    row["baseline_identical"] = canonical(old) == canonical(result)
                    counts["baseline_identical" if row["baseline_identical"] else "baseline_different"] += 1
                    if expected is not None:
                        counts["baseline_agree" if not check(old, expected) else "baseline_disagree"] += 1
                if problems and saved < 20:
                    saved += 1
                    row["sample_dxf"] = f"{family}_{seed}.dxf"
                    doc.saveas(args.output / row["sample_dxf"])
                stream.write(json.dumps(row, ensure_ascii=False) + "\n")
            summary["families"][family] = {"description": FAMILIES[family], "scenarios": args.count,
                                           "counts": dict(counts), "seconds": seconds,
                                           "baseline_seconds": old_seconds if baseline else None}
    summary["seconds"] = time.perf_counter() - started
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False))
    print(json.dumps({name: data["counts"] for name, data in summary["families"].items()}, indent=1))


if __name__ == "__main__":
    main()
