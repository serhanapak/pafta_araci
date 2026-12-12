"""Deterministic, synthetic scale-conflict lab; no customer data required.

Run: .venv/bin/python -m tools.scale_audit --output /tmp/sca-scale-run
Each run creates a new directory; existing evidence is never overwritten.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import random
import time

import ezdxf
from pafta.etiket_olcek import etiket_olcek_onerisi


def add_group(doc, *, seed, count, scale, layer, kind, offset=0, copies=1):
    rng = random.Random(seed)
    msp = doc.modelspace()
    for i in range(count):
        a, b = rng.choice((30, 40, 50)), rng.choice((60, 70, 90))
        angle = rng.uniform(0, math.tau)
        c, s = math.cos(angle), math.sin(angle)
        x, y = offset + i * 2, offset
        pts = [(x + (u*c-v*s)/scale, y + (u*s+v*c)/scale)
               for u, v in ((0, 0), (a, 0), (a, b), (0, b))]
        for _ in range(copies):
            if kind == 'pline':
                msp.add_lwpolyline(pts, close=True, dxfattribs={'layer': layer})
            elif kind == 'hatch':
                msp.add_hatch(dxfattribs={'layer': layer}).paths.add_polyline_path(pts, is_closed=True)
            elif kind == 'line':
                for p, q in zip(pts, pts[1:] + pts[:1]):
                    msp.add_line(p, q, dxfattribs={'layer': layer})
            else:
                raise ValueError(kind)
        msp.add_text(f'S{i+1} ({a}/{b})', dxfattribs={
            'insert': (sum(p[0] for p in pts)/4, sum(p[1] for p in pts)/4),
            'height': 10/scale})


def scenario(seed=0, count=30, layer='COLUMN', kind='pline', minority=5,
             scale=2500, main_scale=5000, copies=1):
    doc = ezdxf.new()
    doc.header['$INSUNITS'] = 0
    add_group(doc, seed=seed, count=minority, scale=main_scale,
              layer='COLUMN', kind=kind, copies=copies)
    add_group(doc, seed=seed+1, count=count, scale=scale,
              layer=layer, kind=kind, offset=1000, copies=copies)
    return doc


def cases():
    for kind in ('pline', 'hatch', 'line'):
        for layer in ('COLUMN', 'COLUMN_DET3', 'PENC3', 'DETAY', 'KESIT'):
            for count in (0, 4, 5, 11, 30, 100):
                for scale in (2000, 2500, 5000, 7500, 10000):
                    p = dict(seed=86, count=count, layer=layer, kind=kind, scale=scale)
                    conflict = count >= 5 and scale != 5000 and layer not in ('DETAY', 'KESIT')
                    yield p, {'durum': 'CELISKILI' if conflict else 'ONERI',
                              'cm_per_birim': None if conflict else 5000.0}


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    root = Path(__file__).resolve().parents[1]
    hashes = {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in sorted((root/'pafta').glob('*.py'))}
    totals = Counter()
    start = time.perf_counter()
    with (args.output/'results.jsonl').open('w') as stream:
        for index, (params, expected) in enumerate(cases()):
            t = time.perf_counter()
            doc = scenario(**params)
            result = etiket_olcek_onerisi(doc).ozet()
            ok = all(result[k] == v for k, v in expected.items())
            category = 'PASS' if ok else ('WRONG_SCALE' if result['durum'] == 'ONERI' else 'UNEXPECTED_STOP')
            totals[category] += 1
            sample = None
            if not ok:
                sample = f'failure_{index:04d}.dxf'
                doc.saveas(args.output/sample)
            stream.write(json.dumps(dict(seed=params['seed'], parameters=params,
                expected=expected, actual=result, category=category,
                seconds=time.perf_counter()-t, sample=sample), ensure_ascii=False)+'\n')
    summary = dict(counts=totals, seconds=time.perf_counter()-start, engine_sha256=hashes,
                   generator_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (args.output/'summary.json').write_text(json.dumps(summary, indent=2))
    print(json.dumps(dict(counts=totals, seconds=summary['seconds'])))


if __name__ == '__main__':
    main()
