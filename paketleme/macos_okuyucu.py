"""Bundle an app-local .NET runtime already installed on the build Mac.

No download or SDK is included. The copied runtime lets the reader run on a
Mac without .NET installed; its licences travel with it. CI may alternatively
use the existing self-contained dotnet publish recipe.
"""
import argparse
import json
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepared-reader", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if sys.platform != "darwin":
        parser.error("Run on the target macOS architecture")
    dotnet = shutil.which("dotnet")
    if not dotnet:
        parser.error("An installed .NET 10 runtime is required on the build Mac")
    dotnet = Path(dotnet).resolve()
    root = Path(__file__).resolve().parents[1]
    arch = {"arm64": "arm64", "x86_64": "x64"}[platform.machine()]
    destination = args.output or root / "pafta/dwg_sidecar/publish" / f"osx-{arch}"
    if destination.exists():
        parser.error("Output already exists; use a new output directory")
    with tempfile.TemporaryDirectory(prefix="sca-dotnet-publish-") as temp:
        prepared = args.prepared_reader or Path(temp)
        if args.prepared_reader is None:
            subprocess.run([str(dotnet), "publish", str(root / "pafta/dwg_sidecar/PaftaDwgReader.csproj"),
                            "-c", "Release", "--no-restore", "-p:UseAppHost=false", "-o", str(prepared)], check=True)
        config = json.loads((prepared / "PaftaDwgReader.runtimeconfig.json").read_text())
        major = config["runtimeOptions"]["framework"]["version"].split(".")[0]
        versions = [p for p in (dotnet.parent / "shared/Microsoft.NETCore.App").iterdir()
                    if p.is_dir() and p.name.split(".")[0] == major and "-" not in p.name]
        runtime = max(versions, key=lambda p: tuple(map(int, p.name.split("."))))
        fxr = dotnet.parent / "host/fxr" / runtime.name
        if not fxr.is_dir():
            parser.error("Matching hostfxr not found")
        destination.mkdir(parents=True)
        for p in prepared.iterdir():
            if p.suffix in (".dll", ".json"):
                shutil.copy2(p, destination / p.name)
        bundled = destination / "runtime"
        bundled.mkdir()
        shutil.copy2(dotnet, bundled / "dotnet")
        shutil.copytree(runtime, bundled / "shared/Microsoft.NETCore.App" / runtime.name, symlinks=True)
        shutil.copytree(fxr, bundled / "host/fxr" / fxr.name, symlinks=True)
        for name in ("LICENSE.txt", "ThirdPartyNotices.txt"):
            shutil.copy2(dotnet.parent / name, bundled / name)
        launcher = destination / "PaftaDwgReader"
        launcher.write_text('''#!/bin/sh
set -eu
reader_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
export DOTNET_ROOT="$reader_dir/runtime"
export DOTNET_MULTILEVEL_LOOKUP=0
exec "$DOTNET_ROOT/dotnet" "$reader_dir/PaftaDwgReader.dll" "$@"
''')
        launcher.chmod(0o755)
        (destination / "runtime-manifest.json").write_text(json.dumps({
            "mode": "app-local-runtime", "rid": f"osx-{arch}", "runtime_version": runtime.name,
            "requires_system_dotnet": False, "contains_sdk": False}, indent=2))
    print(f"DWG reader and app-local .NET {runtime.name}: {destination}")


if __name__ == "__main__":
    main()
