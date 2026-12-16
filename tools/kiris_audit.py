"""Deterministic lab for fragmented beam-boundary pairing.

Default run checks 5,000 synthetic MODE-1 cases and writes JSONL plus only
failing DXFs. Example: python -m tools.kiris_audit --output /tmp/kiris-audit
No customer drawings are read.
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


# Fixed Kaggle reproductions: the two boundaries split at independent points.
PINNED = {
    86: {"length": 854.0681551730262, "width": 30.0, "angle": 3.494709892618933,
         "splits": (0.50, 0.55)},
    116: {"length": 874.9502720077124, "width": 20.0, "angle": 3.4320244326775695,
          "splits": (0.25, 0.30)},
}


def make_case(seed: int, *, random_case: bool = False):
    if seed in PINNED and not random_case:
        params = dict(PINNED[seed])
    else:
        rng = random.Random(seed)
        length = rng.uniform(300.0, 1000.0)
        width = rng.choice((20, 25, 30, 35, 40, 50))
        angle = rng.uniform(-math.pi, math.pi)
        split_a, split_b = rng.uniform(.25, .75), rng.uniform(.25, .75)
        params = {"length": length, "width": float(width), "angle": angle,
                  "splits": (split_a, split_b)}
    length, width, angle = params["length"], params["width"], params["angle"]
    ux, uy = math.cos(angle), math.sin(angle)
    nx, ny = -uy, ux

    def point(station, offset):
        return (ux * station + nx * offset, uy * station + ny * offset)

    segments = []
    for offset, split in zip((0.0, width), params["splits"]):
        segments.extend(((point(0.0, offset), point(length * split, offset)),
                         (point(length * split, offset), point(length, offset))))
    # Keep source ordering stable while reversing selected DXF line directions.
    rng = random.Random(seed ^ 0x5CA003)
    segments = [(b, a) if rng.getrandbits(1) else (a, b) for a, b in segments]
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    entities = [msp.add_line(a, b, dxfattribs={"layer": "BEAM"}) for a, b in segments]
    handles = [entity.dxf.handle for entity in entities]
    center = (point(0.0, width / 2), point(length, width / 2))
    return doc, segments, handles, center, params


def analyze(seed: int, *, random_case: bool = False):
    doc, segments, handles, expected_axis, params = make_case(seed, random_case=random_case)
    start = time.perf_counter()
    result = kirisleri_isle(doc, doc.modelspace(), ["BEAM"], [], Ayar.olustur("cm"), duzelt=False)
    elapsed = time.perf_counter() - start
    target = set(handles)
    all_candidates = result.guvenilir_adaylar + result.belirsiz_adaylar
    matches = [candidate for candidate in all_candidates
               if set(candidate.get("kaynak_handle", ())) == target]
    error = None
    if len(matches) == 1:
        axis = matches[0]["geometri"]
        direct = max(math.dist(axis[0], expected_axis[0]), math.dist(axis[1], expected_axis[1]))
        reverse = max(math.dist(axis[0], expected_axis[1]), math.dist(axis[1], expected_axis[0]))
        error = min(direct, reverse)
    candidate = matches[0] if len(matches) == 1 else None
    paired_spacing = None
    if candidate and error is not None and error <= 1e-6:
        ux, uy = math.cos(params["angle"]), math.sin(params["angle"])
        nx, ny = -uy, ux
        offsets = [point[0] * nx + point[1] * ny
                   for segment in segments for point in segment]
        paired_spacing = max(offsets) - min(offsets)
    category = "PASS" if (error is not None and error <= 1e-6
                           and result.eksenler) else (
        "WRONG_AXIS" if matches else "MISSING_PAIR")
    return {
        "seed": seed, "parameters": params, "expected_axis": expected_axis,
        "actual_axes": result.eksenler, "expected_handles": sorted(target),
        "actual_sources": [c.get("kaynak_handle", []) for c in all_candidates],
        "remaining_groups": result.tek_cizgiler,
        "centerline_error": error, "section_width_cm": params["width"],
        "paired_rail_spacing": paired_spacing,
        "confidence": candidate.get("guven") if candidate else None,
        "classification": candidate.get("geometri_turu") if candidate else None,
        "geometry_evidence": candidate.get("kanitlar", {}).get("geometri", {}).get("durum") if candidate else None,
        "label_context": candidate.get("kanitlar", {}).get("kaynak_etiket", {}).get("durum") if candidate else None,
        "physical_beam_verified": candidate.get("kanitlar", {}).get("fiziksel_kiris_dogrulandi") if candidate else None,
        "category": category, "seconds": elapsed, "document": doc,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--count", type=int, default=5000)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    root = Path(__file__).resolve().parents[1]
    hashes = {name: hashlib.sha256((root / name).read_bytes()).hexdigest()
              for name in ("pafta/kiris.py", "pafta/birim.py", "tools/kiris_audit.py")}
    counts = Counter()
    started = time.perf_counter()
    with (args.output / "results.jsonl").open("w") as stream:
        for i in range(args.count):
            seed = (86, 116)[i] if i < 2 else i
            case = analyze(seed, random_case=i >= 2)
            counts[case["category"]] += 1
            document = case.pop("document")
            case["engine_sha256"] = hashes.copy()
            sample = None
            if case["category"] != "PASS":
                sample = f"failure_{i:05d}.dxf"
                document.saveas(args.output / sample)
            case["failure_dxf"] = sample
            stream.write(json.dumps(case, ensure_ascii=False) + "\n")
    summary = {"seed_policy": "pinned 86/116 then index seed", "scenario_count": args.count,
               "counts": dict(counts), "seconds": time.perf_counter() - started,
               "engine_sha256": hashes}
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps({"counts": dict(counts), "seconds": summary["seconds"]}))


if __name__ == "__main__":
    main()
