"""Deterministic mixed-representation scale evidence audit.

Run: .venv/bin/python -m tools.mixed_scale_audit --output dogrulama/sca002_20261209/run500 --count 500
Outputs are private synthetic evidence; each run requires a new output directory.
"""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import replace
import hashlib
import json
import math
from pathlib import Path
import random
import time

import ezdxf
from pafta import etiket_olcek as current


SUPPORTED = (2000, 2500, 5000, 7500, 10000)
UNSUPPORTED = 1000
UNSUPPORTED_SCALES = (1000, 1250, 1500, 3000, 6000, 12000)


def _points(x, y, a, b, scale, angle):
    c, s = math.cos(angle), math.sin(angle)
    return [(x + (u*c-v*s)/scale, y + (u*s+v*c)/scale)
            for u, v in ((0, 0), (a, 0), (a, b), (0, b))]


def _add_repr(msp, pts, layer, kind):
    if kind == "pline":
        msp.add_lwpolyline(pts, close=True, dxfattribs={"layer": layer})
    elif kind == "hatch":
        msp.add_hatch(dxfattribs={"layer": layer}).paths.add_polyline_path(pts, is_closed=True)
    elif kind == "line":
        for p, q in zip(pts, pts[1:] + pts[:1]):
            msp.add_line(p, q, dxfattribs={"layer": layer})
    else:
        raise ValueError(kind)


def scenario(seed: int):
    rng = random.Random(seed)
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 0
    msp = doc.modelspace()
    main_scale = rng.choice(SUPPORTED + (UNSUPPORTED,))
    mode = seed % 5
    main = []
    for i in range(12):
        a, b = rng.choice((25, 30, 40, 50)), rng.choice((60, 70, 80, 90))
        if a > b:
            a, b = b, a
        angle = rng.uniform(0, math.tau)
        x, y = i * 4.0, (i % 3) * 5.0
        pts = _points(x, y, a, b, main_scale, angle)
        # Every plan column has multiple representations. Their order and
        # type coverage vary, but all describe the same physical geometry.
        kinds = (("pline", "hatch", "line") if (i + seed) % 3 == 0 else
                 ("pline", "hatch") if (i + seed) % 3 == 1 else
                 ("pline", "line"))
        for kind in kinds:
            _add_repr(msp, pts, "COLUMN", kind)
        cx, cy = sum(p[0] for p in pts)/4, sum(p[1] for p in pts)/4
        msp.add_text(f"S{i+1} ({a}/{b})", dxfattribs={"insert": (cx, cy), "height": 10/main_scale})
        main.append({"id": i, "label": f"S{i+1}", "scale": main_scale, "types": kinds})

    # In three fifths of cases add a competing, independently labelled detail
    # group. COLUMN_DET3 is intentionally column-like and eligible; DETAY is
    # intentionally excluded by the production detail-layer guard.
    detail_count = 0
    detail_scale = None
    detail_layer = None
    if mode in (0, 1, 2):
        detail_count = (5, 8, 20)[mode]
        detail_scale = rng.choice(tuple(s for s in SUPPORTED if s != main_scale)) if main_scale in SUPPORTED else rng.choice(SUPPORTED)
        detail_layer = "COLUMN_DET3" if mode in (0, 1) else "DETAY"
        for i in range(detail_count):
            a, b = rng.choice((25, 30, 40, 50)), rng.choice((60, 70, 80, 90))
            if a > b:
                a, b = b, a
            angle = rng.uniform(0, math.tau)
            pts = _points(1000 + i*4, 1000 + (i%4)*5, a, b, detail_scale, angle)
            kind = rng.choice(("pline", "hatch", "line"))
            _add_repr(msp, pts, detail_layer, kind)
            cx, cy = sum(p[0] for p in pts)/4, sum(p[1] for p in pts)/4
            msp.add_text(f"D{i+1} ({a}/{b})", dxfattribs={"insert": (cx, cy), "height": 10/detail_scale})
    expected_status = "YETERSIZ" if main_scale == UNSUPPORTED else "ONERI"
    expected_scale = None if main_scale == UNSUPPORTED else float(main_scale)
    # A qualifying competing COLUMN_DET3 group should force conflict once it
    # independently supports at least MIN_ESLESME. DETAY is filtered.
    if detail_count >= current.MIN_ESLESME and detail_layer == "COLUMN_DET3" and main_scale != UNSUPPORTED:
        expected_status, expected_scale = "CELISKILI", None
    params = dict(seed=seed, main_scale=main_scale, mode=mode,
                  detail_count=detail_count, detail_scale=detail_scale,
                  detail_layer=detail_layer, main_count=12)
    expected = dict(durum=expected_status, cm_per_birim=expected_scale)
    return doc, params, expected, main


def _random_group(msp, rng, *, count, scale, layer, offset, prefix, main_group):
    used = []
    grid_step = rng.uniform(2.5, 7.0)
    for i in range(count):
        short = rng.choice((25, 30, 35, 40, 50, 60, 70))
        long = rng.choice(tuple(v for v in (60, 70, 80, 90, 100, 120, 150, 200, 250, 300)
                                if short <= v <= 12*short))
        angle = rng.uniform(-math.pi, math.pi)
        x = offset + (i % 8) * grid_step + rng.uniform(-0.08, 0.08) * grid_step
        y = offset + (i // 8) * grid_step + rng.uniform(-0.08, 0.08) * grid_step
        pts = _points(x, y, long, short, scale, angle)
        closed = rng.choice(("pline", "hatch"))
        kinds = [closed]
        if rng.random() < 0.28:
            kinds.append("hatch" if closed == "pline" else "pline")
        if main_group or rng.random() < 0.78:
            kinds.append("line")
        for kind in kinds:
            _add_repr(msp, pts, layer, kind)
        cx, cy = sum(p[0] for p in pts)/4, sum(p[1] for p in pts)/4
        label = f"{prefix}{i+1} ({long}/{short})"
        msp.add_text(label, dxfattribs={"insert": (cx, cy), "height": 10/scale})
        used.append({"label": f"{prefix}{i+1}", "scale": scale, "types": kinds,
                     "center": [round(cx, 9), round(cy, 9)]})
    return used


def scenario_extended(seed: int):
    """Fresh, broader parameter distribution for the independent 10k audit."""
    rng = random.Random(seed)
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 0
    msp = doc.modelspace()
    main_scale = rng.choice(SUPPORTED + UNSUPPORTED_SCALES)
    main_count = rng.randint(5, 30)
    main_layer = rng.choice(("COLUMN", "PILAR_RECT", "PENC3", "COLUMN_DET3"))
    main_offset = rng.choice((-5000.0, -1000.0, 0.0, 250.0, 5000.0))
    main = _random_group(msp, rng, count=main_count, scale=main_scale,
                         layer=main_layer, offset=main_offset, prefix="M", main_group=True)

    detail_count = rng.choices((0, 1, 4, 5, 6, 10, 20, 40, 75, 100),
                               weights=(12, 7, 7, 7, 7, 12, 16, 14, 10, 8), k=1)[0]
    detail_layer = None
    detail_scale = None
    detail = []
    if detail_count:
        detail_layer = rng.choice(("COLUMN_DET3", "PENC3", "COLUMN", "PILAR_RECT", "DETAY", "KESIT", "SEC_CONTORNOS"))
        candidates = SUPPORTED + UNSUPPORTED_SCALES
        detail_scale = rng.choice(tuple(v for v in candidates if v != main_scale))
        detail_offset = main_offset + rng.choice((-1, 1)) * rng.uniform(800.0, 20000.0)
        detail = _random_group(msp, rng, count=detail_count, scale=detail_scale,
                               layer=detail_layer, offset=detail_offset, prefix="D", main_group=False)

    eligible_detail = bool(detail_count and not (current.kesit_detay_katmani_mi(detail_layer)
                           and "KOLON" not in current._siniflandir(detail_layer)))
    supported_groups = []
    unsupported_groups = []
    for label, scale, eligible, number in (("main", main_scale, True, main_count),
                                            ("detail", detail_scale, eligible_detail, detail_count)):
        if not eligible or number < current.MIN_ESLESME:
            continue
        (supported_groups if scale in SUPPORTED else unsupported_groups).append((label, scale, number))
    supported_scales = {scale for _, scale, _ in supported_groups}
    if len(supported_scales) >= 2:
        expected = dict(durum="CELISKILI", cm_per_birim=None)
    elif unsupported_groups:
        # A strong, independent nonstandard cluster is an uncertainty veto,
        # not a supported scale and not a supported-scale conflict.
        expected = dict(durum="YETERSIZ", cm_per_birim=None)
    elif supported_groups:
        expected = dict(durum="ONERI", cm_per_birim=float(supported_groups[0][1]))
    else:
        expected = dict(durum="YETERSIZ", cm_per_birim=None)
    params = dict(seed=seed, extended=True, main_scale=main_scale,
        main_count=main_count, main_layer=main_layer, main_offset=main_offset,
        detail_count=detail_count, detail_scale=detail_scale,
        detail_layer=detail_layer, detail_eligible=eligible_detail,
        detail_representation_counts=dict(Counter(kind for item in detail for kind in item["types"])),
        main_representation_counts=dict(Counter(kind for item in main for kind in item["types"])))
    return doc, params, expected, main


def _candidate(doc):
    msp = doc.modelspace()
    combined = list(current._sekiller(msp)) + list(current._cizgi_sekilleri(msp))
    result = current._oneri(msp, combined)
    unsupported = _unsupported_closed_evidence(msp)
    # An unsupported, independently repeated closed-geometry scale is not a
    # valid suggestion and is not called a supported-scale conflict. It is a
    # veto on a competing LINE-derived proposal: preserve YETERSIZ so the
    # supported detail group cannot become a global recommendation.
    if result.durum == "ONERI" and unsupported:
        strongest = max(unsupported, key=lambda item: item["count"])
        result = current.EtiketOlcekOnerisi("YETERSIZ", eslesme_adedi=strongest["count"])
    # Experimental reporting only: collapse same-scale observations at a
    # physical center before converting the result into calibration refs.
    if result.durum == "ONERI":
        unique = {}
        for e in result.eslesmeler:
            key = (round((e.xmin+e.xmax)/2, 9), round((e.ymin+e.ymax)/2, 9), e.cm_per_birim)
            unique.setdefault(key, e)
        matches = tuple(unique.values())
        result = replace(result, eslesmeler=matches)
    return result, len(combined), unsupported


def _unsupported_closed_evidence(msp):
    """Find repeated nonstandard ratios as uncertainty evidence, never as scale.

    Matching mirrors the production section-size, aspect, distance and label
    constraints. The output deliberately carries no accepted cm/unit value.
    """
    labels = list(current._etiketler(msp))
    if not labels:
        return []
    shapes = []
    for layer, kind, x0, y0, x1, y1, edges, _reference in current._sekiller(msp):
        if current._en_boy_siniri_asildi(edges, (x0, y0, x1, y1)):
            continue
        if current.kesit_detay_katmani_mi(layer) and "KOLON" not in current._siniflandir(layer):
            continue
        shapes.append((layer, (x0+x1)/2, (y0+y1)/2, edges))
    observations = []
    for layer, cx, cy, edges in shapes:
        long_side, short_side = max(edges), min(edges)
        candidates = []
        for lx, ly, long_cm, short_cm, label in labels:
            distance = math.dist((cx, cy), (lx, ly))
            if distance > current._ARAMA_KATSAYISI * long_side:
                continue
            r1, r2 = long_cm/long_side, short_cm/short_side
            if abs(r1-r2)/max(r1, r2) > current._ORAN_TOLERANSI:
                continue
            candidates.append((distance, (r1+r2)/2, label))
        if not candidates:
            continue
        _distance, ratio, label = min(candidates)
        if current._standart_olcege_oturt(ratio) is not None:
            continue
        observations.append((round(cx, 9), round(cy, 9), ratio, layer, label))
    # Collapse exact duplicate closed representations before counting support.
    by_location = {}
    for x, y, ratio, layer, label in observations:
        by_location.setdefault((x, y), []).append((ratio, layer, label))
    observations = []
    for (x, y), values in by_location.items():
        ratios = sorted(v[0] for v in values)
        ratio = ratios[len(ratios)//2]
        layer, label = values[0][1:]
        observations.append((x, y, ratio, layer, label))
    clusters = []
    for observation in sorted(observations, key=lambda item: item[2]):
        placed = False
        for cluster in clusters:
            center = sorted(item[2] for item in cluster)[len(cluster)//2]
            if abs(observation[2]-center)/center <= current._ORAN_TOLERANSI:
                cluster.append(observation)
                placed = True
                break
        if not placed:
            clusters.append([observation])
    return [dict(count=len(cluster), ratio_cm_per_unit=None,
                 layers=sorted({item[3] for item in cluster}),
                 evidence_centers=[[item[0], item[1]] for item in cluster])
            for cluster in clusters if len(cluster) >= current.MIN_ESLESME]


def _category(result, expected):
    if result.durum == "CELISKILI":
        return "CONFLICT"
    if result.durum == "YETERSIZ":
        return "INSUFFICIENT"
    return "CORRECT" if result.cm_per_birim == expected["cm_per_birim"] else "WRONG_SCALE"


def _unique_count(matches):
    return len({(round((e.xmin+e.xmax)/2, 9), round((e.ymin+e.ymax)/2, 9), e.cm_per_birim) for e in matches})


def _main_coverage(matches):
    return len({e.etiket.split(" ", 1)[0] for e in matches
                if e.etiket.startswith(("S", "M"))})


def run(output: Path, count: int, extended: bool = False, seed_start: int = 300000):
    output.mkdir(parents=True, exist_ok=False)
    root = Path(__file__).resolve().parents[1]
    baseline_path = root / "dogrulama/sca002_20261209/etiket_olcek_before.py"
    if not baseline_path.exists():
        raise FileNotFoundError(f"baseline source missing: {baseline_path}")
    import importlib.util
    spec = importlib.util.spec_from_file_location("sca002_baseline", baseline_path)
    baseline = importlib.util.module_from_spec(spec)
    import sys
    sys.modules[spec.name] = baseline
    spec.loader.exec_module(baseline)
    hashes = {name: hashlib.sha256(path.read_bytes()).hexdigest() for name, path in {
        "baseline_engine": baseline_path, "candidate_engine": root/"pafta/etiket_olcek.py",
        "generator": Path(__file__),
    }.items()}
    totals = {"old": Counter(), "new": Counter()}
    coverage = {"old": Counter(), "new": Counter()}
    duplicate_evidence = {"old": 0, "new": 0}
    started = time.perf_counter()
    with (output/"results.jsonl").open("w") as stream:
        seeds = range(seed_start, seed_start+count) if extended else range(count)
        for seed in seeds:
            t = time.perf_counter()
            doc, params, expected, main = scenario_extended(seed) if extended else scenario(seed)
            old = baseline.etiket_olcek_onerisi(doc)
            new, input_shape_count, unsupported = _candidate(doc)
            old_cat, new_cat = _category(old, expected), _category(new, expected)
            totals["old"][old_cat] += 1
            totals["new"][new_cat] += 1
            old_unique, new_unique = _unique_count(old.eslesmeler), _unique_count(new.eslesmeler)
            old_coverage, new_coverage = _main_coverage(old.eslesmeler), _main_coverage(new.eslesmeler)
            coverage["old"][old_coverage] += 1
            coverage["new"][new_coverage] += 1
            duplicate_evidence["old"] += max(0, len(old.eslesmeler)-old_unique)
            duplicate_evidence["new"] += max(0, len(new.eslesmeler)-new_unique)
            closed = current._oneri(doc.modelspace(), current._sekiller(doc.modelspace()))
            lines = current._oneri(doc.modelspace(), current._cizgi_sekilleri(doc.modelspace()))
            shape_types = Counter(s[1] for s in list(current._sekiller(doc.modelspace())) + list(current._cizgi_sekilleri(doc.modelspace())))
            row = dict(seed=seed, parameters=params, expected=expected,
                old=dict(result=old.ozet(), category=old_cat, matched_refs=len(old.eslesmeler),
                         unique_observations=old_unique, main_column_coverage=old_coverage),
                new=dict(result=new.ozet(), category=new_cat, matched_refs=len(new.eslesmeler),
                         unique_observations=new_unique, main_column_coverage=new_coverage,
                         input_shape_count=input_shape_count, unsupported_closed_evidence=unsupported),
                stream_diagnostics={"closed": closed.ozet(), "line": lines.ozet(),
                                    "shape_types": dict(shape_types)},
                coverage_main_columns={"old": old_coverage, "new": new_coverage},
                duplicate_evidence={"old": max(0, len(old.eslesmeler)-old_unique),
                                    "new": max(0, len(new.eslesmeler)-new_unique)},
                seconds=time.perf_counter()-t)
            stream.write(json.dumps(row, ensure_ascii=False)+"\n")
            expected_cat = {"CELISKILI": "CONFLICT", "YETERSIZ": "INSUFFICIENT"}.get(
                expected["durum"], "CORRECT")
            if (old_cat != new_cat or old.durum != new.durum or old.cm_per_birim != new.cm_per_birim
                    or new_cat != expected_cat):
                doc.saveas(output/f"difference_{seed:05d}.dxf")
    summary = dict(count=count, extended=extended, seed_range=[seed_start, seed_start+count-1] if extended else [0, count-1],
        counts={k: dict(v) for k,v in totals.items()},
        coverage_main_columns={k: {str(i): v.get(i,0) for i in range(max(v, default=0)+1)}
                               for k,v in coverage.items()},
        selected_duplicate_evidence=duplicate_evidence,
        seconds=time.perf_counter()-started, sha256=hashes,
        notes={"coverage": "unique selected main labels (S in original profile, M in extended profile); detail labels excluded; conflict results expose no calibration refs",
               "duplicate_evidence": "duplicate selected refs beyond unique WCS center + scale; count after ONERI only",
               "candidate": "combined stream; >=MIN_ESLESME same-scale unsupported closed observations veto a global ONERI as YETERSIZ; unsupported ratio is never returned as cm/unit; selected refs are deduplicated"})
    (output/"summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False)+"\n")
    print(json.dumps(summary, ensure_ascii=False))


def main():
    p = argparse.ArgumentParser(__doc__)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--count", type=int, default=500)
    p.add_argument("--extended", action="store_true", help="use a new, varied seed/parameter distribution")
    p.add_argument("--seed-start", type=int, default=300000, help="first seed when --extended is used")
    args = p.parse_args()
    run(args.output, args.count, args.extended, args.seed_start)


if __name__ == "__main__":
    main()
