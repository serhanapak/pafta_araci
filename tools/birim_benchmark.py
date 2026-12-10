"""Compare old/new unit evidence grouping on identical synthetic column DXFs.

Each algorithm runs sequentially in a fresh process. The old path is the
unchanged linear fallback, not a historical checkout with unrelated changes.
Example: .venv/bin/python tools/birim_benchmark.py --output /tmp/sca-unit-run
"""
import argparse
import cProfile
from dataclasses import asdict
import hashlib
import json
import os
from pathlib import Path
import platform
import pstats
import signal
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def save(path, value):
    Path(path).write_text(json.dumps(value, indent=2, ensure_ascii=False), encoding="utf-8")


def generate(path, count):
    import ezdxf
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 5
    doc.layers.new("KOLON")
    for i in range(count):
        x, y = (i % 100) * 600., (i // 100) * 600.
        doc.modelspace().add_lwpolyline(
            [(x, y), (x + 40, y), (x + 40, y + 40), (x, y + 40)],
            close=True, dxfattribs={"layer": "KOLON"})
    doc.saveas(path)


def worker(directory, algorithm, profile):
    from pafta import birim
    from pafta.kat import KatPaftasi
    source, output = directory / "columns.dxf", directory / "result.dxf"
    before = sha(source)
    implementation = (birim._kanit_sayilari_dogrusal if algorithm == "old"
                      else birim._kanit_sayilari)
    evidence_calls = []

    def count(evidence):
        start = time.perf_counter()
        result = implementation(evidence)
        evidence_calls.append({"wall_s": time.perf_counter() - start, "counts": result})
        return result

    birim._kanit_sayilari = count
    stages = []
    stage_start, active = None, None

    def stage(key):
        nonlocal stage_start, active
        now = time.perf_counter()
        if active is not None:
            stages.append({"stage": active, "wall_s": now - stage_start})
        stage_start, active = now, key
        save(directory / f"{algorithm}-progress.json", {"active": key, "completed": stages})

    profiler = cProfile.Profile() if profile else None
    cpu_start, start = time.process_time(), time.perf_counter()
    try:
        if profiler:
            profiler.enable()
        with KatPaftasi(source, birim_zorla="cm", kapsam_onayli=True, ilerleme=stage) as drawing:
            unit_result = asdict(drawing.birim_sonucu)
            report = drawing.temizle(output)
        stage("done")
    finally:
        if profiler:
            profiler.disable()
        if sha(source) != before:
            raise RuntimeError("Source DXF changed")
    elapsed, cpu = time.perf_counter() - start, time.process_time() - cpu_start
    # Both workers use the same source/output paths: no fields are removed.
    report_bytes = report.to_json().encode("utf-8")
    (directory / f"{algorithm}-report.json").write_bytes(report_bytes)
    result = {"algorithm": algorithm, "profiled": profile, "wall_s": elapsed,
              "self_cpu_s": cpu, "mean_cpu_percent_one_core_100": 100 * cpu / elapsed,
              "source_sha256": before, "source_unchanged": sha(source) == before,
              "report_sha256": hashlib.sha256(report_bytes).hexdigest(),
              "evidence_calls": evidence_calls, "unit_result": unit_result, "stages": stages,
              "columns": report.kolon_sayisi}
    try:
        import resource
        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        result["peak_self_rss_bytes"] = int(peak if sys.platform == "darwin" else peak * 1024)
    except ImportError:
        result["peak_self_rss_bytes"] = None
    if profiler:
        profiler.dump_stats(str(directory / f"{algorithm}.pstats"))
        result["exact_comparisons"] = sum(value[1] for key, value in pstats.Stats(profiler).stats.items()
                                          if key[2] == "_ayni_fiziksel_geometri")
    save(directory / f"{algorithm}.json", result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--sizes", nargs="+", type=int, default=[1000, 5000, 10000, 25000])
    parser.add_argument("--timeout", type=float, default=1800)
    parser.add_argument("--profile", action="store_true", help="Use a separate run; profiler changes timings")
    parser.add_argument("--worker", choices=["old", "new"], help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.worker:
        worker(args.output, args.worker, args.profile)
        return
    if min(args.sizes) <= 0 or args.timeout <= 0:
        parser.error("Sizes and timeout must be positive")
    args.output.mkdir(parents=True, exist_ok=False)
    manifest = {"python": sys.version, "platform": platform.platform(),
                "logical_cpus": os.cpu_count(), "profiled": args.profile,
                "unit_source_sha256": sha(ROOT / "pafta" / "birim.py"),
                "tool_sha256": sha(__file__), "timeout_s": args.timeout,
                "workload": "40x40 cm closed LWPOLYLINE, grid spacing 600, KOLON layer, INSUNITS=5",
                "scope": "KatPaftasi constructor + temizle; forced cm, confirmed whole plan; no aks_uret",
                "cases": []}
    save(args.output / "manifest.json", manifest)
    for count in args.sizes:
        case = args.output / str(count)
        case.mkdir()
        generate(case / "columns.dxf", count)
        original_sha = sha(case / "columns.dxf")
        statuses = {}
        for algorithm in ("old", "new"):
            command = [sys.executable, str(Path(__file__).resolve()), "--output", str(case),
                       "--worker", algorithm]
            if args.profile:
                command.append("--profile")
            with (case / f"{algorithm}.log").open("w") as log:
                process = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT,
                                           start_new_session=os.name != "nt")
                try:
                    statuses[algorithm] = process.wait(timeout=args.timeout)
                except subprocess.TimeoutExpired:
                    if os.name == "nt":
                        subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"],
                                       capture_output=True, timeout=10, check=False)
                    else:
                        try:
                            os.killpg(process.pid, signal.SIGKILL)
                        except ProcessLookupError:
                            pass
                    process.wait()
                    statuses[algorithm] = "timeout"
            if sha(case / "columns.dxf") != original_sha:
                raise RuntimeError("Source changed")
            print(json.dumps({"size": count, "algorithm": algorithm, "exit": statuses[algorithm]}), flush=True)
        record = {"size": count, "statuses": statuses, "source_sha_unchanged": True}
        if all(statuses[a] == 0 for a in ("old", "new")):
            old, new = [json.loads((case / f"{a}.json").read_text(encoding="utf-8")) for a in ("old", "new")]
            record.update(report_equal=old["report_sha256"] == new["report_sha256"],
                          unit_equal=old["unit_result"] == new["unit_result"],
                          old_s=old["wall_s"], new_s=new["wall_s"])
        manifest["cases"].append(record)
        save(args.output / "manifest.json", manifest)
        print(json.dumps(record), flush=True)


if __name__ == "__main__":
    main()
