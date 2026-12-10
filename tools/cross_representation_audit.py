"""Deterministic audit of scale evidence split across representations.

Run: .venv/bin/python -m tools.cross_representation_audit --output <new directory> --count 11000
     [--baseline <older etiket_olcek.py>] [--experiment]

Every scenario is passed to the PRODUCT function
``pafta.etiket_olcek.etiket_olcek_onerisi`` itself. ``--baseline`` runs an older
copy of the module on the same drawings, ``--experiment`` runs the combined
stream of ``tools.mixed_scale_audit`` for comparison; neither is the product.

Why another generator: ``tools.mixed_scale_audit.scenario_extended`` gives every
shape a closed representation, so a rival group can never be hidden in LINE
rectangles and the product and the combined-stream experiment cannot differ
there. Here the rival group is drawn partly or wholly with four separate LINEs.

The expected value of a family is stated by its parameters, not derived from
the product. ``enlarged_detail`` repeats the contract of the existing regression
``test_polyline_onerisi_varken_cizgi_dikdortgenleri_karismaz``;
``enlarged_detail_codeless`` is the product's own rule and shows its limit;
``line_only_unsupported`` has no agreed expectation and is only measured.

Outputs are private synthetic evidence; each run requires a new output
directory. Synthetic agreement is not evidence about real drawings.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import random
import sys
import time

import ezdxf

from pafta import etiket_olcek as urun

SUPPORTED = (2000, 2500, 5000, 7500, 10000)
UNSUPPORTED = (1000, 1250, 1500, 3000, 6000, 12000)
# Section sizes in cm (short, long). The second pool shares no size with the first.
MAIN_SIZES = tuple((a, b) for a in (25, 30, 40, 50) for b in (60, 70, 80, 90))
OTHER_SIZES = tuple((a, b) for a in (35, 45) for b in (100, 110, 120))
ELIGIBLE_LAYERS = ("COLUMN_DET3", "PENC3", "COLUMN")
DETAIL_LAYERS = ("DETAY", "KESIT", "SEC_CONTORNOS")

# family -> (what it shows, whether its expectation is independent of the product rule)
FAMILIES = {
    "single_scale": ("no second group; LINE twins of the plan columns only", "independent"),
    "independent_mixed": ("other element codes, >=5 positions, fewer than 5 of them closed", "independent"),
    "independent_other_size": ("LINE only, sizes that no plan label states, no codes", "independent"),
    "enlarged_detail": ("LINE only, drawn larger, the plan columns' own labels", "regression contract"),
    "enlarged_detail_codeless": ("as above but a label on one or both sides has no code", "product rule"),
    "reduced_copy": ("LINE only, the plan columns' own labels, drawn smaller", "independent"),
    "below_threshold": ("other element codes, at most 4 positions over both representations", "independent"),
    "detail_layer": ("other element codes on a section/detail layer", "independent"),
    "line_leader_mixed": ("LINE plan; rival 1-4 closed plus 1-4 LINE, together >=5", "independent"),
    "line_leader_below_threshold": ("LINE plan; rival at most 4 positions", "independent"),
    "line_only_unsupported": ("LINE only at a nonstandard scale; no agreed expectation", "measurement"),
}
FAMILY_NAMES = tuple(FAMILIES)


def _points(x, y, a, b, scale, angle):
    c, s = math.cos(angle), math.sin(angle)
    return [(x + (u * c - v * s) / scale, y + (u * s + v * c) / scale)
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


def _label(code, size):
    text = f"({size[0]}/{size[1]})"
    return f"{code} {text}" if code else text


def _place(msp, rng, *, index, origin, scale, layer, kinds, size, text):
    """One labelled section; every representation uses the same four corners."""
    angle = rng.uniform(0, math.tau)
    x, y = origin + index * 4.0, origin + (index % 3) * 5.0
    pts = _points(x, y, size[0], size[1], scale, angle)
    for kind in kinds:
        _add_repr(msp, pts, layer, kind)
    cx, cy = sum(p[0] for p in pts) / 4, sum(p[1] for p in pts) / 4
    msp.add_text(text, dxfattribs={"insert": (cx, cy), "height": 10 / scale})


def _split(rng, total, max_closed):
    """Representation of each rival shape: at most ``max_closed`` closed, the rest LINE."""
    closed = rng.randint(0, min(max_closed, total))
    kinds = [rng.choice(("pline", "hatch")) for _ in range(closed)] + ["line"] * (total - closed)
    rng.shuffle(kinds)
    return kinds


def scenario(seed: int, family: str | None = None):
    """Return (doc, params, expected). ``expected`` is None for measurement families."""
    rng = random.Random(seed)
    family = family or FAMILY_NAMES[seed % len(FAMILY_NAMES)]
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 0
    msp = doc.modelspace()

    line_leader = family.startswith("line_leader")
    if family in ("enlarged_detail", "enlarged_detail_codeless"):
        main_scale = rng.choice(SUPPORTED[1:])   # a larger drawing scale must exist
    elif family == "reduced_copy":
        main_scale = rng.choice(SUPPORTED[:-1])  # a smaller drawing scale must exist
    else:
        main_scale = rng.choice(SUPPORTED)
    main_count = rng.randint(5, 14)
    main_layer = "PENC4" if line_leader else rng.choice(("COLUMN", "PILAR_RECT", "TER"))

    # Which side carries an element code. Only the codeless family leaves one out.
    main_coded, rival_coded = True, True
    if family == "enlarged_detail_codeless":
        main_coded, rival_coded = rng.choice(((False, False), (True, False), (False, True)))
    elif family == "independent_other_size":
        main_coded, rival_coded = False, False

    main = []
    for i in range(main_count):
        size = rng.choice(MAIN_SIZES)
        if line_leader:
            kinds = ("line",)
        else:
            closed = rng.choice(("pline", "hatch"))
            kinds = [closed]
            if rng.random() < 0.25:
                kinds.append("hatch" if closed == "pline" else "pline")
            if rng.random() < 0.5:
                kinds.append("line")
        code = f"S{i + 1}" if main_coded else ""
        _place(msp, rng, index=i, origin=0.0, scale=main_scale, layer=main_layer,
               kinds=kinds, size=size, text=_label(code, size))
        main.append((code, size))

    rival_scale = rival_layer = None
    rival_kinds: list[str] = []
    conflict = False
    others = tuple(s for s in SUPPORTED if s != main_scale)
    if family == "independent_mixed":
        rival_scale, rival_layer = rng.choice(others), rng.choice(ELIGIBLE_LAYERS)
        rival_kinds = _split(rng, rng.randint(5, 12), max_closed=4)
        rival = [(f"D{i + 1}", rng.choice(MAIN_SIZES)) for i in range(len(rival_kinds))]
        conflict = True
    elif family == "independent_other_size":
        rival_scale, rival_layer = rng.choice(others), rng.choice(ELIGIBLE_LAYERS)
        rival_kinds = ["line"] * rng.randint(5, 12)
        rival = [("", rng.choice(OTHER_SIZES)) for _ in rival_kinds]
        conflict = True
    elif family in ("enlarged_detail", "enlarged_detail_codeless", "reduced_copy"):
        enlarged = family != "reduced_copy"
        rival_scale = rng.choice(tuple(s for s in SUPPORTED if (s < main_scale) == enlarged and s != main_scale))
        rival_layer = rng.choice(ELIGIBLE_LAYERS)
        detailed = rng.sample(range(main_count), rng.randint(5, main_count))
        rival_kinds = ["line"] * len(detailed)
        rival = [((main[i][0] or f"S{i + 1}") if rival_coded else "", main[i][1]) for i in detailed]
        conflict = not enlarged
    elif family == "below_threshold":
        rival_scale, rival_layer = rng.choice(others), rng.choice(ELIGIBLE_LAYERS)
        rival_kinds = _split(rng, rng.randint(1, 4), max_closed=4)
        rival = [(f"D{i + 1}", rng.choice(MAIN_SIZES)) for i in range(len(rival_kinds))]
    elif family == "detail_layer":
        rival_scale, rival_layer = rng.choice(others), rng.choice(DETAIL_LAYERS)
        rival_kinds = [rng.choice(("pline", "hatch", "line")) for _ in range(rng.randint(5, 20))]
        rival = [(f"D{i + 1}", rng.choice(MAIN_SIZES)) for i in range(len(rival_kinds))]
    elif family == "line_leader_mixed":
        rival_scale, rival_layer = rng.choice(others), rng.choice(ELIGIBLE_LAYERS)
        closed, lines = rng.randint(1, 4), rng.randint(1, 4)
        if closed + lines < 5:
            lines = 5 - closed
        rival_kinds = [rng.choice(("pline", "hatch")) for _ in range(closed)] + ["line"] * lines
        rng.shuffle(rival_kinds)
        rival = [(f"D{i + 1}", rng.choice(MAIN_SIZES)) for i in range(len(rival_kinds))]
        conflict = True
    elif family == "line_leader_below_threshold":
        rival_scale, rival_layer = rng.choice(others), rng.choice(ELIGIBLE_LAYERS)
        rival_kinds = _split(rng, rng.randint(1, 4), max_closed=4)
        rival = [(f"D{i + 1}", rng.choice(MAIN_SIZES)) for i in range(len(rival_kinds))]
    elif family == "line_only_unsupported":
        rival_scale, rival_layer = rng.choice(UNSUPPORTED), rng.choice(ELIGIBLE_LAYERS)
        rival_kinds = ["line"] * rng.randint(5, 12)
        rival = [(f"D{i + 1}", rng.choice(MAIN_SIZES)) for i in range(len(rival_kinds))]
    else:
        rival = []

    for i, ((code, size), kind) in enumerate(zip(rival, rival_kinds)):
        _place(msp, rng, index=i, origin=1000.0, scale=rival_scale, layer=rival_layer,
               kinds=(kind,), size=size, text=_label(code, size))

    if FAMILIES[family][1] == "measurement":
        expected = None
    elif conflict:
        expected = dict(durum="CELISKILI", cm_per_birim=None)
    else:
        expected = dict(durum="ONERI", cm_per_birim=float(main_scale))
    params = dict(seed=seed, family=family, main_scale=main_scale, main_count=main_count,
                  main_layer=main_layer, main_coded=main_coded, rival_scale=rival_scale,
                  rival_layer=rival_layer, rival_coded=rival_coded,
                  rival_closed=sum(k != "line" for k in rival_kinds),
                  rival_line=sum(k == "line" for k in rival_kinds))
    return doc, params, expected


def _outcome(result):
    return dict(durum=result.durum, cm_per_birim=result.cm_per_birim)


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def run(output: Path, count: int, seed_start: int, baseline_path: Path | None, experiment: bool):
    output.mkdir(parents=True, exist_ok=False)
    root = Path(__file__).resolve().parents[1]
    sources = {"product_engine": root / "pafta/etiket_olcek.py", "generator": Path(__file__)}
    algorithms = {"product": urun.etiket_olcek_onerisi}
    if baseline_path is not None:
        sources["baseline_engine"] = baseline_path
        algorithms["baseline"] = _load(baseline_path, "capraz_temsil_baseline").etiket_olcek_onerisi
    if experiment:
        from tools import mixed_scale_audit
        sources["experiment"] = Path(mixed_scale_audit.__file__)
        algorithms["experiment"] = lambda doc: mixed_scale_audit._candidate(doc)[0]
    hashes = {name: hashlib.sha256(path.read_bytes()).hexdigest() for name, path in sources.items()}

    table = {family: {name: Counter() for name in algorithms} for family in FAMILY_NAMES}
    agree = {family: {name: 0 for name in algorithms} for family in FAMILY_NAMES}
    totals = Counter()
    saved = 0
    started = time.perf_counter()
    with (output / "results.jsonl").open("w") as stream:
        for seed in range(seed_start, seed_start + count):
            doc, params, expected = scenario(seed)
            family = params["family"]
            totals[family] += 1
            row = dict(seed=seed, parameters=params, expected=expected)
            for name, function in algorithms.items():
                outcome = _outcome(function(doc))
                row[name] = outcome
                table[family][name][outcome["durum"]] += 1
                agree[family][name] += expected is not None and outcome == expected
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")
            if expected is not None and row["product"] != expected and saved < 50:
                doc.saveas(output / f"difference_{seed:07d}.dxf")
                saved += 1
    summary = dict(
        count=count, seed_range=[seed_start, seed_start + count - 1],
        families={family: dict(what=FAMILIES[family][0], expectation=FAMILIES[family][1],
                               scenarios=totals[family],
                               agrees_with_expected=(None if FAMILIES[family][1] == "measurement"
                                                     else agree[family]),
                               outcomes={name: dict(c) for name, c in table[family].items()})
                  for family in FAMILY_NAMES},
        product_disagreements=sum(totals[f] - agree[f]["product"] for f in FAMILY_NAMES
                                  if FAMILIES[f][1] != "measurement"),
        seconds=round(time.perf_counter() - started, 2), sha256=hashes,
        notes=dict(product="pafta.etiket_olcek.etiket_olcek_onerisi called directly",
                   baseline="older module copy, comparison only",
                   experiment="tools.mixed_scale_audit._candidate (combined stream), comparison only",
                   limits="synthetic drawings; expectations are the generator's assumptions"))
    (output / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(summary, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--count", type=int, default=2200)
    parser.add_argument("--seed-start", type=int, default=400000)
    parser.add_argument("--baseline", type=Path, help="older etiket_olcek.py to run on the same drawings")
    parser.add_argument("--experiment", action="store_true", help="also run the combined-stream experiment")
    args = parser.parse_args()
    run(args.output, args.count, args.seed_start, args.baseline, args.experiment)


if __name__ == "__main__":
    main()
