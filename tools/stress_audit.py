"""Synthetic CPU/RSS/stage audit; never accepts an external CAD input.

Run from the repository: .venv/bin/python tools/stress_audit.py --output /tmp/sca-stress
Results measure this workload, not real drawing accuracy. cProfile is optional
because instrumentation changes timings. Each size runs in a fresh process;
--repeat runs consecutive analyses in one process after one read per analysis.
"""
from __future__ import annotations

import argparse
import cProfile
import gc
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import pstats
import signal
import subprocess
import sys
import time
import weakref
from concurrent.futures import ThreadPoolExecutor

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, ensure_ascii=False), encoding="utf-8")


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def memory():
    from gui.donanim import surec_bellegi
    current = surec_bellegi()
    try:
        import resource
        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        peak = int(peak if sys.platform == "darwin" else peak * 1024)
    except ImportError:
        peak = None
    return {"rss_bytes": current, "process_lifetime_peak_rss_bytes": peak}


def children_cpu():
    try:
        import resource
        usage = resource.getrusage(resource.RUSAGE_CHILDREN)
        return usage.ru_utime + usage.ru_stime
    except ImportError:
        return None


def generate(path, count):
    """Every 100 objects: 2 columns, 1 wall, 2 beam faces, 1 nested INSERT,
    94 unrelated LINEs. Count is modelspace only; each INSERT adds one leaf.
    Cells are spatially separate. No labels or uncertain unit inference.
    """
    import ezdxf
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 5  # cm, also explicitly confirmed at analysis
    for layer in ("KOLON", "KIRIS", "PERDE", "AUX"):
        doc.layers.new(layer)

    def rectangle(layout, x, y, width, height, layer):
        layout.add_lwpolyline([(x, y), (x + width, y), (x + width, y + height),
                              (x, y + height)], close=True, dxfattribs={"layer": layer})

    leaf = doc.blocks.new("SYNTH_COLUMN")
    rectangle(leaf, 0, 0, 40, 40, "KOLON")
    container = doc.blocks.new("SYNTH_CONTAINER")
    container.add_blockref("SYNTH_COLUMN", (0, 0))
    msp = doc.modelspace()
    for index in range(math.ceil(count / 100)):
        x, y = (index % 100) * 2000, (index // 100) * 2000
        rectangle(msp, x, y, 40, 40, "KOLON")
        rectangle(msp, x + 600, y, 40, 40, "KOLON")
        rectangle(msp, x, y + 800, 30, 240, "PERDE")
        for offset in (5, 35):
            msp.add_line((x + 40, y + offset), (x + 600, y + offset),
                         dxfattribs={"layer": "KIRIS"})
        msp.add_blockref("SYNTH_CONTAINER", (x + 1000, y), dxfattribs={"layer": "KOLON"})
        for item in range(94):
            msp.add_line((x + item * 5, y + 1300), (x + item * 5 + 2, y + 1302),
                         dxfattribs={"layer": "AUX"})
    while len(msp) > count:
        msp.delete_entity(msp[-1])
    doc.saveas(path)
    return {"modelspace_entities": len(msp), "cells": math.ceil(count / 100),
            "sha256": digest(path), "bytes": Path(path).stat().st_size}


def profile_summary(profiler):
    stats = pstats.Stats(profiler)
    functions = []
    groups = {name: {"self_s": 0.0, "calls": 0} for name in
              ("kolon", "kiris", "perde", "blok_bolge", "ezdxf", "other")}
    for (filename, line, name), (primitive, calls, own, total, _callers) in stats.stats.items():
        path = Path(filename)
        stem = path.stem
        group = ("kolon" if stem == "kolon" else "kiris" if stem.startswith("kiris") else
                 "perde" if stem.startswith("perde") else "blok_bolge" if stem in
                 {"blok", "bolge"} else "ezdxf" if "ezdxf" in path.parts else "other")
        groups[group]["self_s"] += own
        groups[group]["calls"] += calls
        if "pafta" in path.parts or "ezdxf" in path.parts:
            functions.append({"function": f"{path.name}:{line}:{name}", "calls": calls,
                              "self_s": own, "cumulative_s": total})
    return {"exclusive_module_groups": groups,
            "top_cumulative": sorted(functions, key=lambda item: -item["cumulative_s"])[:40]}


def analyze(source, output, repeats, profile, trace_heap=False, release_memory=False):
    from pafta.kat import KatPaftasi
    original = digest(source)
    results = []
    documents = []
    heap_baseline = None
    if trace_heap:
        import tracemalloc
        tracemalloc.start(1)
    # One output path reused deliberately: it makes full normalized report
    # hashes comparable across repetitions and independent workers.
    for number in range(repeats):
        stages = []
        active = None
        stage_wall = stage_cpu = None

        def stage(key):
            nonlocal active, stage_wall, stage_cpu
            now, cpu = time.perf_counter(), time.process_time()
            if active is not None:
                stages.append({"stage": active, "wall_s": now - stage_wall,
                               "self_cpu_s": cpu - stage_cpu, **memory()})
            active, stage_wall, stage_cpu = key, now, cpu
            # Leave useful evidence even if an outer timeout kills this job.
            write_json(output / "progress.json", {"iteration": number, "active": key, "stages": stages})

        profiler = cProfile.Profile() if profile else None
        gc.collect()
        before = memory()
        cpu_start, child_start, start = time.process_time(), children_cpu(), time.perf_counter()
        try:
            if profiler:
                profiler.enable()
            with KatPaftasi(source, kapsam_onayli=True, birim_zorla="cm", ilerleme=stage) as drawing:
                documents.extend([weakref.ref(drawing.doc), weakref.ref(drawing.kaynak_doc)])
                report = drawing.temizle(output / "clean.dxf")
                # Keep the first report before aks_uret updates son_rapor.
                clean = report.to_dict()
                axes = drawing.aks_uret(output / "axes.dxf").to_dict()
            stage("done")
        finally:
            if profiler:
                profiler.disable()
            source_safe = digest(source) == original
            if not source_safe:
                raise RuntimeError("Synthetic source changed")
        elapsed = time.perf_counter() - start
        cpu_elapsed = time.process_time() - cpu_start
        child_end = children_cpu()
        normalized = json.dumps([clean, axes], sort_keys=True, ensure_ascii=False)
        normalized = normalized.replace(str(source), "SYNTHETIC_SOURCE").replace(str(output), "SYNTHETIC_OUTPUT")
        signature = hashlib.sha256(normalized.encode("utf-8")).hexdigest()
        item = {"iteration": number, "wall_s": elapsed, "self_cpu_s": cpu_elapsed,
                "mean_self_cpu_percent_one_core_100": cpu_elapsed / elapsed * 100,
                "reaped_children_cpu_s": None if child_end is None else child_end - child_start,
                "source_sha_unchanged": source_safe, "normalized_report_sha256": signature,
                "before": before, "after": memory(), "stages": stages,
                "counts": {key: clean.get(key) for key in
                           ("kolon_sayisi", "kiris_sayisi", "perde_sayisi", "dikey_sinif_sayilari")}}
        if profiler:
            profiler.dump_stats(str(output / f"profile-{number}.pstats"))
            item["profile"] = profile_summary(profiler)
        del drawing, report, clean, axes, normalized
        gc.collect()
        item["after_gc"] = memory()
        item["analysis_documents_alive_after_gc"] = sum(ref() is not None for ref in documents)
        if release_memory:
            from gui.donanim import bellegi_birak
            bellegi_birak()
            item["after_allocator_relief"] = memory()
        if trace_heap:
            snapshot = tracemalloc.take_snapshot()
            item["traced_current_bytes"], item["traced_peak_bytes"] = tracemalloc.get_traced_memory()
            if heap_baseline is None:
                heap_baseline = snapshot
            item["heap_growth_since_first_gc"] = [
                {"location": str(stat.traceback), "bytes_diff": stat.size_diff,
                 "count_diff": stat.count_diff}
                for stat in snapshot.compare_to(heap_baseline, "lineno")[:15]]
        results.append(item)
        write_json(output / "result.json", {"status": "completed", "profiled": profile,
                   "repeats": results, "consistent": (len({r["normalized_report_sha256"] for r in results}) == 1
                                                        if len(results) > 1 else None)})


def invoke(arguments, output, timeout):
    output.mkdir(parents=True, exist_ok=True)
    command = [sys.executable, str(Path(__file__).resolve()), *arguments]
    with (output / "stdout.log").open("w") as stdout, (output / "stderr.log").open("w") as stderr:
        child = subprocess.Popen(command, stdout=stdout, stderr=stderr,
                                 start_new_session=os.name != "nt")
        try:
            code = child.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            if os.name == "nt":
                subprocess.run(["taskkill", "/PID", str(child.pid), "/T", "/F"],
                               capture_output=True, timeout=10, check=False)
            else:
                os.killpg(child.pid, signal.SIGKILL)
            child.wait()
            code = "timeout"
    return code


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--sizes", nargs="+", type=int, default=[10000, 50000, 100000, 500000])
    parser.add_argument("--repeat", type=int, default=2)
    parser.add_argument("--timeout", type=float, default=300)
    parser.add_argument("--profile", action="store_true")
    parser.add_argument("--trace-heap", action="store_true", help="Separate diagnostic run; changes memory and timings")
    parser.add_argument("--release-memory", action="store_true", help="Diagnose allocator retention with the existing GUI helper")
    parser.add_argument("--jobs", type=int, default=1, help="Separate processes, synthetic inputs only")
    parser.add_argument("--serial", action="store_true", help="Run the requested jobs sequentially for comparison")
    parser.add_argument("--worker", choices=["generate", "analyze"], help=argparse.SUPPRESS)
    parser.add_argument("--source", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if min(*args.sizes, args.repeat, args.jobs) <= 0:
        parser.error("Sizes, repeat and jobs must be positive")
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error("Timeout must be finite and positive")
    if args.worker == "generate":
        write_json(args.output / "fixture.json", generate(args.source, args.sizes[0]))
        return
    if args.worker == "analyze":
        analyze(args.source, args.output, args.repeat, args.profile, args.trace_heap, args.release_memory)
        return
    # A new run directory prevents accidental replacement of any old input.
    args.output.mkdir(parents=True, exist_ok=False)
    metadata = {"python": sys.version, "platform": platform.platform(), "logical_cpus": os.cpu_count(),
                "jobs": args.jobs, "serial": args.serial, "profiled": args.profile,
                "heap_traced": args.trace_heap, "release_memory": args.release_memory,
                "timeout_s": args.timeout,
                "rss_scope": "analysis process only; lifetime peak excludes generator and helper children",
                "cpu_scope": "self average; reaped child CPU reported separately, not a peak",
                "workload": "Per 100 modelspace entities: 2 columns, 1 wall, 2 beam faces, 1 nested INSERT, 94 AUX LINEs",
                "source_code_sha256": {str(p.relative_to(ROOT)): digest(p) for p in
                                       [*sorted((ROOT / "pafta").glob("*.py")), Path(__file__).resolve()]}, "cases": []}
    write_json(args.output / "manifest.json", metadata)
    for count in args.sizes:
        case = args.output / str(count)
        case.mkdir()
        source = case / "synthetic.dxf"
        code = invoke(["--worker", "generate", "--source", str(source), "--output", str(case),
                       "--sizes", str(count)], case / "generation", args.timeout)
        if code != 0:
            metadata["cases"].append({"size": count, "generation_status": code})
            write_json(args.output / "manifest.json", metadata)
            continue
        before = digest(source)

        def run_job(job):
            directory = case / f"analysis-{job}"
            arguments = ["--worker", "analyze", "--source", str(source), "--output", str(directory),
                         "--repeat", str(args.repeat)]
            if args.profile:
                arguments.append("--profile")
            if args.trace_heap:
                arguments.append("--trace-heap")
            if args.release_memory:
                arguments.append("--release-memory")
            return {"job": job, "exit": invoke(arguments, directory, args.timeout)}

        started = time.perf_counter()
        with ThreadPoolExecutor(max_workers=1 if args.serial else args.jobs) as executor:
            jobs = list(executor.map(run_job, range(args.jobs)))
        record = {"size": count, "jobs": jobs, "batch_wall_s": time.perf_counter() - started,
                  "source_sha_unchanged": digest(source) == before}
        signatures = []
        for job in jobs:
            result_file = case / f"analysis-{job['job']}" / "result.json"
            if job["exit"] == 0 and result_file.exists():
                signatures.extend(item["normalized_report_sha256"] for item in
                                  json.loads(result_file.read_text(encoding="utf-8"))["repeats"])
        record["cross_job_consistent"] = (len(set(signatures)) == 1
                                          if len(signatures) == args.jobs * args.repeat and len(signatures) > 1 else None)
        metadata["cases"].append(record)
        write_json(args.output / "manifest.json", metadata)
        print(json.dumps(record), flush=True)


if __name__ == "__main__":
    main()
