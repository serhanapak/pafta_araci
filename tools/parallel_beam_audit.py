"""Deterministic lab for parallel beams and rib fields (SCA-004).

Every scenario draws members as two LINE faces each and runs the product
(``pafta.kiris.kirisleri_isle``). Per member it records whether the product
reports a reliable or an uncertain candidate, and compares that with the rule
the product is meant to apply (docs §61):

    An unlabelled pair is held back as "repeated narrow line field" when the
    chain of parallel line positions around it, in which every gap could
    itself be a member (gap <= largest admissible member width), has at least
    eight positions and at least three gaps equal to the pair's own width.
    The chain is followed for six member widths to either side of the pair.

The expectation is computed here from the drawing parameters, with the
rule's constants copied rather than imported: a change of the product rule
shows up as a disagreement. Families:

- ``mode3``: four unlabelled beams at 300 cm (the reported SCA-004 family;
  the Kaggle generator is not in this repository, seeds are not its seeds).
- ``spacing``: four to eight unlabelled beams, axis spacing 150-600 cm.
- ``few``: two or three unlabelled beams.
- ``labelled`` / ``one_unlabelled``: mode3 with beam tags inside the strips.
- ``rib_field``: four to ten ribs 12-20 cm wide, clear gap 30-75 cm, lengths
  stepped by up to 10 % so that the product pairs them. All are held back.
- ``rib_field_few``: two or three such ribs: below the rule's minimum.
- ``beams_beside_field``: a rib field and two wide beams more than a member
  width away: ribs held back, beams reliable.
- ``mixed_gaps``: six to fourteen ribs whose clear gaps are drawn one by one
  between 40 and 120 cm, so that gaps wider than a member cut the row into
  groups of every size; only groups of four or more are held back.
- ``min_width_field``: measurement only. Two to ten ribs exactly 10 cm wide,
  the smallest admissible member width. The width limits are compared without
  a tolerance, so rounding of rotated coordinates decides whether such a rib
  is paired at all; the family records how often, and how often the gap
  between two ribs is reported as a reliable candidate instead.

The rib families test the product's own rule on drawings built for it; they
are not independent evidence that a real rib field looks like this. In a
dense field the product may leave a rib's faces unpaired (two single lines,
uncertain). That is recorded as ``UNPAIRED``: held back, outside the rule.
What must never happen there is a reliable candidate, from a rib or from the
gap between two ribs.

Example: python -m tools.parallel_beam_audit --output /tmp/parallel-beams
No customer drawings are read. Synthetic agreement is not real-sheet accuracy.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import random
import time
from collections import Counter

import ezdxf

from pafta.birim import Ayar
from pafta.kiris import kirisleri_isle


WIDTHS = (20, 25, 30, 35, 40, 50)
RIB_WIDTHS = (12, 15, 20)
FAMILIES = {
    "mode3": "four unlabelled beams, axis spacing 300 cm (the reported family)",
    "spacing": "four to eight unlabelled beams, axis spacing 150-600 cm",
    "few": "two or three unlabelled beams, axis spacing 150-600 cm",
    "labelled": "mode3 with a beam tag inside every beam strip",
    "one_unlabelled": "mode3 with a beam tag inside every strip but one inner beam",
    "rib_field": "four to ten ribs, clear gap 30-75 cm, stepped lengths",
    "rib_field_few": "two or three ribs, clear gap 30-75 cm, stepped lengths",
    "beams_beside_field": "rib field with two wide beams more than a member width away",
    "mixed_gaps": "six to fourteen ribs, every clear gap drawn between 40 and 120 cm",
    "min_width_field": "measurement: two to ten ribs exactly at the 10 cm width limit",
}
MEASUREMENT_FAMILIES = ("min_width_field",)
LAYER = "BEAM"
# Constants of the rule being modelled; copied from the product on purpose.
MEMBER_LIMIT_CM = 80.0   # Ayar.kiris_en_max for centimetre drawings
_CHAIN_STEPS = 6
_MIN_POSITIONS = 8
_MIN_WIDTH_GAPS = 3
_PITCH_TOLERANCE = 0.08
_MIN_OVERLAP = 0.85


def _ribs(rng, count, width=None, gap_range=None):
    width = float(rng.choice(RIB_WIDTHS)) if width is None else width
    clear = rng.uniform(30.0, 75.0)
    length = rng.uniform(300.0, 600.0)
    step = 0.10 * length / max(count - 1, 1) * rng.choice((-1.0, 1.0))
    base = length if step > 0 else length - step * (count - 1)
    ribs, offset = [], 0.0
    for index in range(count):
        ribs.append({"offset": offset, "width": width, "start": 0.0,
                     "length": base + step * index, "labelled": False, "kind": "rib"})
        offset += width + (clear if gap_range is None else rng.uniform(*gap_range))
    return ribs


def parameters(seed: int, family: str) -> dict:
    """Members of one scenario in local coordinates (cm): offset, width, start, length."""
    rng = random.Random(seed)
    angle = rng.uniform(-math.pi, math.pi)
    if family == "min_width_field":
        return {"family": family, "angle": angle, "beams": _ribs(rng, rng.randint(2, 10), 10.0)}
    if family == "mixed_gaps":
        return {"family": family, "angle": angle,
                "beams": _ribs(rng, rng.randint(6, 14), gap_range=(40.0, 120.0))}
    if family in ("rib_field", "rib_field_few", "beams_beside_field"):
        count = rng.randint(2, 3) if family == "rib_field_few" else rng.randint(4, 10)
        beams = _ribs(rng, count)
        if family == "beams_beside_field":
            width = float(rng.choice((30, 40, 50)))
            edge = beams[-1]["offset"] + beams[-1]["width"]
            length = min(beam["length"] for beam in beams)
            for _ in range(2):
                edge += rng.uniform(100.0, 300.0)
                beams.append({"offset": edge, "width": width, "start": 0.0, "length": length,
                              "labelled": False, "kind": "beam"})
                edge += width
        return {"family": family, "angle": angle, "beams": beams}
    width = float(rng.choice(WIDTHS))
    length = rng.uniform(300.0, 1000.0)
    count, spacing = 4, 300.0
    if family == "spacing":
        count, spacing = rng.randint(4, 8), rng.uniform(150.0, 600.0)
    elif family == "few":
        count, spacing = rng.randint(2, 3), rng.uniform(150.0, 600.0)
    labelled = set(range(count)) if family in ("labelled", "one_unlabelled") else set()
    if family == "one_unlabelled":
        labelled.discard(rng.choice((1, 2)))
    beams = [{"offset": index * spacing, "width": width, "start": 0.0, "length": length,
              "labelled": index in labelled, "kind": "beam"} for index in range(count)]
    return {"family": family, "angle": angle, "beams": beams}


def scenario(seed: int, family: str = "mode3"):
    """Return (document, parameters, members); a member is (face handles, axis)."""
    if family not in FAMILIES:
        raise ValueError(f"unknown family: {family}")
    params = parameters(seed, family)
    angle = params["angle"]
    ux, uy = math.cos(angle), math.sin(angle)
    nx, ny = -uy, ux

    def point(station, offset):
        return (ux * station + nx * offset, uy * station + ny * offset)

    rng = random.Random(seed ^ 0x5CA004)
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    # A tag is written so that it reads left to right, as a drafter would.
    text_angle = math.degrees(angle)
    while text_angle > 90.0:
        text_angle -= 180.0
    while text_angle <= -90.0:
        text_angle += 180.0
    members = []
    for index, beam in enumerate(params["beams"]):
        base, width = beam["offset"], beam["width"]
        start, end = beam["start"], beam["start"] + beam["length"]
        handles = []
        for offset in (base, base + width):
            a, b = point(start, offset), point(end, offset)
            if rng.getrandbits(1):
                a, b = b, a
            handles.append(msp.add_line(a, b, dxfattribs={"layer": LAYER}).dxf.handle)
        if beam["labelled"]:
            msp.add_text(f"K{101 + index} ({int(width)}/60)", dxfattribs={
                "layer": LAYER, "height": min(12.0, width * 0.4),
                "insert": point((start + end) / 2.0, base + width / 2.0),
                "rotation": text_angle,
            })
        members.append((handles, (point(start, base + width / 2.0),
                                  point(end, base + width / 2.0))))
    return doc, params, members


def expected_uncertain(params: dict, index: int, tolerance: float) -> bool:
    """The chain rule for one member, from the drawing parameters alone."""
    beams = params["beams"]
    me = beams[index]
    if me["labelled"]:
        return False
    lines = []
    for beam in beams:
        overlap = (min(me["start"] + me["length"], beam["start"] + beam["length"])
                   - max(me["start"], beam["start"]))
        if overlap >= _MIN_OVERLAP * me["length"]:
            lines += [beam["offset"], beam["offset"] + beam["width"]]
    width = me["width"]
    pitch = max(tolerance * 2.0, width * _PITCH_TOLERANCE)
    limit = MEMBER_LIMIT_CM + tolerance
    middle = me["offset"] + width / 2.0
    reach = width / 2.0 + _CHAIN_STEPS * limit
    lines = sorted(value for value in lines if abs(value - middle) <= reach)
    first, last = lines.index(me["offset"]), lines.index(me["offset"] + width)
    while first > 0 and lines[first] - lines[first - 1] <= limit:
        first -= 1
    while last + 1 < len(lines) and lines[last + 1] - lines[last] <= limit:
        last += 1
    chain = lines[first:last + 1]
    gaps = [b - a for a, b in zip(chain, chain[1:])]
    return (len(chain) >= _MIN_POSITIONS
            and sum(abs(gap - width) <= pitch for gap in gaps) >= _MIN_WIDTH_GAPS)


def analyze(seed: int, family: str = "mode3") -> dict:
    doc, params, members = scenario(seed, family)
    ayar = Ayar.olustur("cm")
    started = time.perf_counter()
    result = kirisleri_isle(doc, doc.modelspace(), [LAYER], [], ayar, duzelt=False,
                            kaynak_doc=doc, analiz_bolgesi=(-1e7, -1e7, 1e7, 1e7))
    seconds = time.perf_counter() - started
    reliable, uncertain = result.guvenilir_adaylar, result.belirsiz_adaylar
    targets = [set(handles) for handles, _axis in members]
    # A reliable candidate that is not exactly one drawn member.
    foreign_reliable = [c for c in reliable if set(c.get("kaynak_handle", ())) not in targets]
    foreign_handles = {handle for c in foreign_reliable for handle in c.get("kaynak_handle", ())}
    rows = []
    for index, (handles, axis) in enumerate(members):
        target = targets[index]
        found = [("RELIABLE", c) for c in reliable if set(c.get("kaynak_handle", ())) == target]
        found += [("UNCERTAIN", c) for c in uncertain if set(c.get("kaynak_handle", ())) == target]
        kind = params["beams"][index]["kind"]
        row = {"index": index, "kind": kind, "status": "MISSING",
               "contextual_class": None, "label_status": None, "axis_error": None,
               "expected_uncertain": expected_uncertain(params, index, ayar.tol_uc)}
        if len(found) == 1:
            status, candidate = found[0]
            p, q = candidate["geometri"]
            row["status"] = status
            row["contextual_class"] = candidate.get("baglamsal_sinif")
            row["label_status"] = candidate.get("kanitlar", {}).get("kaynak_etiket", {}).get("durum")
            row["axis_error"] = min(max(math.dist(p, axis[0]), math.dist(q, axis[1])),
                                    max(math.dist(p, axis[1]), math.dist(q, axis[0])))
        elif found:
            row["status"] = "DUPLICATE"
        elif kind == "rib" and not target & foreign_handles:
            row["status"] = "UNPAIRED"
        rows.append(row)
    paired = [row for row in rows if row["status"] in ("RELIABLE", "UNCERTAIN")]
    geometry_ok = (not foreign_reliable
                   and all(row["status"] in ("RELIABLE", "UNCERTAIN", "UNPAIRED") for row in rows)
                   and all(row["axis_error"] <= 1e-6 for row in paired))
    held_back = ("UNCERTAIN", "UNPAIRED")
    if not geometry_ok:
        category = "GEOMETRY_FAILURE"
    elif all(row["status"] == "RELIABLE" for row in rows):
        category = "ALL_RELIABLE"
    elif all(row["status"] in held_back for row in rows):
        category = "ALL_HELD_BACK"
    else:
        category = "MIXED_CLASSES"
    return {
        "seed": seed, "parameters": params, "beams": rows,
        "foreign_reliable": len(foreign_reliable), "category": category,
        "uncertain_beams": sum(row["status"] == "UNCERTAIN" for row in rows),
        "unpaired_ribs": sum(row["status"] == "UNPAIRED" for row in rows),
        "reliable_ribs": sum(row["kind"] == "rib" and row["status"] == "RELIABLE" for row in rows),
        # The rule speaks about paired candidates only.
        "rule_agrees": geometry_ok and all(
            (row["status"] == "UNCERTAIN") == row["expected_uncertain"] for row in paired),
        "seconds": seconds, "document": doc,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--count", type=int, default=1000, help="scenarios per family")
    parser.add_argument("--seed-start", type=int, default=500000)
    parser.add_argument("--family", action="append", choices=sorted(FAMILIES))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    root = Path(__file__).resolve().parents[1]
    hashes = {name: hashlib.sha256((root / name).read_bytes()).hexdigest()
              for name in ("pafta/kiris.py", "pafta/birim.py", "tools/parallel_beam_audit.py")}
    families = args.family or list(FAMILIES)
    summary = {"seed_start": args.seed_start, "count_per_family": args.count,
               "engine_sha256": hashes, "families": {}}
    started = time.perf_counter()
    with (args.output / "results.jsonl").open("w") as stream:
        for family in families:
            order = list(FAMILIES).index(family)
            counts, totals = Counter(), Counter()
            uncertain_beams = agreements = saved = 0
            for i in range(args.count):
                seed = args.seed_start + order * args.count + i
                case = analyze(seed, family)
                document = case.pop("document")
                counts[case["category"]] += 1
                uncertain_beams += case["uncertain_beams"]
                agreements += case["rule_agrees"]
                for key in ("unpaired_ribs", "reliable_ribs", "foreign_reliable"):
                    totals[key] += case[key]
                sample = None
                if not case["rule_agrees"] and saved < 20:
                    saved += 1
                    sample = f"{family}_{seed}.dxf"
                    document.saveas(args.output / sample)
                case["sample_dxf"] = sample
                stream.write(json.dumps(case, ensure_ascii=False) + "\n")
            summary["families"][family] = {
                "description": FAMILIES[family], "scenarios": args.count,
                "categories": dict(counts), "uncertain_beams": uncertain_beams,
                "rule_agreements": agreements, **{key: totals[key] for key in (
                    "unpaired_ribs", "reliable_ribs", "foreign_reliable")},
            }
    summary["seconds"] = time.perf_counter() - started
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False))
    print(json.dumps({name: {key: data[key] for key in (
        "categories", "uncertain_beams", "rule_agreements", "unpaired_ribs",
        "reliable_ribs", "foreign_reliable")}
                      for name, data in summary["families"].items()}, indent=1))


if __name__ == "__main__":
    main()
