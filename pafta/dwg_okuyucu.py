"""Opt-in, temporary DWG-to-DXF conversion adapters."""

from __future__ import annotations

import json
import os
from collections import Counter
from pathlib import Path
import platform
import shutil
import subprocess
import tempfile
import threading
import time

import ezdxf

from pafta.dxf_onfiltre import dxf_oku_ayiklayarak
from pafta.alt_surec import pencere_secenekleri
from pafta.dil import _m, _mf
from pafta.hata import KRITIK_HATALAR as _KRITIK_HATALAR, yutulan_hata as _yutulan_hata


class DwgDonusumHatasi(RuntimeError):
    """Conversion could not be completed without unresolved critical notices."""


def _rid() -> str:
    system = platform.system().lower()
    machine = platform.machine().lower()
    arch = {"arm64": "arm64", "aarch64": "arm64", "x86_64": "x64", "amd64": "x64"}.get(machine)
    if system == "darwin":
        return f"osx-{arch}" if arch else ""
    if system == "windows":
        return f"win-{arch}" if arch else ""
    if system == "linux":
        return f"linux-{arch}" if arch else ""
    return ""


def _acadsharp_command() -> list[str]:
    configured = os.environ.get("PAFTA_ACADSHARP_READER")
    candidates = [Path(configured)] if configured else []
    rid = _rid()
    if rid:
        name = "PaftaDwgReader.exe" if rid.startswith("win-") else "PaftaDwgReader"
        candidates.append(Path(__file__).resolve().parent / "dwg_sidecar" / "publish" / rid / name)
    candidates.append(Path(__file__).resolve().parent / "dwg_sidecar" / "bin" / "Release" / "net10.0" / "PaftaDwgReader.dll")

    for candidate in candidates:
        if candidate.is_file():
            if candidate.suffix.lower() == ".dll":
                dotnet = shutil.which("dotnet")
                if not dotnet:
                    raise DwgDonusumHatasi(_m("ACadSharp yan süreci DLL olarak bulundu ancak .NET 10 runtime bulunamadı"))
                return [dotnet, str(candidate)]
            if os.access(candidate, os.X_OK):
                return [str(candidate)]
            raise DwgDonusumHatasi(_mf("ACadSharp yan süreci çalıştırılabilir değil: {0}", candidate))

    if configured:
        raise DwgDonusumHatasi(_mf("PAFTA_ACADSHARP_READER dosyası bulunamadı: {0}", configured))
    raise DwgDonusumHatasi(
        _m("İsteğe bağlı ACadSharp yan süreci bulunamadı. Araç paketini derleyin veya "
        "PAFTA_ACADSHARP_READER ile çalıştırılabilir dosya/DLL yolunu belirtin.")
    )


def acadsharp_dxf_hazirla(kaynak: str | Path, timeout: int = 600, cancel_event=None):
    """Convert one DWG to a private temporary DXF and return its owner and report."""
    owner, output, report, _parsed = acadsharp_belge_hazirla(kaynak, timeout, cancel_event)
    return owner, output, report


# Opt-in reuse of the sidecar's output for a source file with the same bytes
# (docs section 80). A sheet that stops at the unit decision is analysed
# again after the user's choice, and each analysis converted the same DWG
# anew. Only the conversion is reused: its report, the inventory checks, the
# parse and the source/output comparison all run again on the same bytes.
# Validity of a stored conversion (docs section 81.3): same source bytes AND same reader
# command; the stored file's own digest is checked again before each reuse; nothing is
# stored when the source changed while the reader was running. One entry; a lock guards
# the bookkeeping because analyses may run on worker threads.
_DONUSUM_ONBELLEGI = {"acik": False, "dizin": None, "sha": None, "kayit": None, "cikti_sha": None}
_DONUSUM_KILIDI = threading.Lock()


def donusum_onbellegini_ac(acik: bool = True) -> None:
    """Reuse the last DWG conversion within this process when the source bytes are identical."""
    with _DONUSUM_KILIDI:
        _DONUSUM_ONBELLEGI["acik"] = bool(acik)
        if not acik:
            _donusum_onbellegini_bosalt()


def _donusum_onbellegini_bosalt() -> None:
    dizin = _DONUSUM_ONBELLEGI["dizin"]
    _DONUSUM_ONBELLEGI.update(dizin=None, sha=None, kayit=None, cikti_sha=None)
    if dizin is not None:
        dizin.cleanup()


def _dosya_ozeti(yol: Path, on_ek: bytes = b"") -> str:
    import hashlib
    ozet = hashlib.sha256(on_ek)
    with yol.open("rb") as f:
        for parca in iter(lambda: f.read(1 << 20), b""):
            ozet.update(parca)
    return ozet.hexdigest()


def _donusum_anahtari(source: Path, command=()) -> str:
    """Source bytes plus the reader command (without the per-call paths)."""
    return _dosya_ozeti(source, json.dumps(list(command)).encode("utf-8") + b"\0")


class _SaklananSurec:
    def __init__(self, stdout, stderr, returncode):
        self.stdout, self.stderr, self.returncode = stdout, stderr, returncode


def _onbellekten_donusum(kaynak_sha, output: Path):
    if kaynak_sha is None:
        return None
    with _DONUSUM_KILIDI:
        if _DONUSUM_ONBELLEGI["sha"] != kaynak_sha:
            return None
        saklanan = Path(_DONUSUM_ONBELLEGI["dizin"].name) / "converted.dxf"
        try:
            shutil.copyfile(saklanan, output)
            # A stored file that no longer is what the reader wrote is never used.
            if _dosya_ozeti(output) != _DONUSUM_ONBELLEGI["cikti_sha"]:
                output.unlink()
                _donusum_onbellegini_bosalt()
                return None
        except OSError:
            return None
        return _SaklananSurec(*_DONUSUM_ONBELLEGI["kayit"])


def _donusumu_sakla(kaynak_sha, process, output: Path, source: Path = None, command=()) -> None:
    if (kaynak_sha is None or isinstance(process, _SaklananSurec) or process.returncode != 0
            or not output.is_file() or output.stat().st_size == 0):
        return
    try:
        # The key was taken before the reader ran: a source rewritten meanwhile
        # would bind old bytes to a conversion of new ones.
        if source is not None and _donusum_anahtari(source, command) != kaynak_sha:
            return
        dizin = tempfile.TemporaryDirectory(prefix="pafta-acadsharp-onbellek-", ignore_cleanup_errors=True)
        hedef = Path(dizin.name) / "converted.dxf"
        shutil.copyfile(output, hedef)
        cikti_sha = _dosya_ozeti(hedef)
    except OSError:
        return
    with _DONUSUM_KILIDI:
        if not _DONUSUM_ONBELLEGI["acik"]:
            dizin.cleanup()
            return
        _donusum_onbellegini_bosalt()       # one sheet at a time: bounded disk use
        _DONUSUM_ONBELLEGI.update(dizin=dizin, sha=kaynak_sha, cikti_sha=cikti_sha,
                                  kayit=(process.stdout, process.stderr, process.returncode))


def acadsharp_belge_hazirla(kaynak: str | Path, timeout: int = 600, cancel_event=None,
                           yabanci_xdata_atla: bool = False):
    """Like :func:`acadsharp_dxf_hazirla`, also returning the parsed document.

    The converted DXF is parsed once for validation; that read-only parse is
    returned so callers do not parse the same file a second time (on large
    sheets the parse dominates load time).
    """
    source = Path(kaynak).expanduser().resolve()
    if not source.is_file():
        raise FileNotFoundError(_mf("DWG dosyası bulunamadı: {0}", source))
    # Find the reader before creating the private folder: a missing reader used to leave the
    # folder to the garbage collector (a ResourceWarning naming the temporary path).
    reader = _acadsharp_command()
    owner = tempfile.TemporaryDirectory(prefix="pafta-acadsharp-")
    output = Path(owner.name) / "converted.dxf"
    command = [*reader, "convert", str(source), str(output)]
    kaynak_sha = None
    if _DONUSUM_ONBELLEGI["acik"]:
        try:
            kaynak_sha = _donusum_anahtari(source, command[:-2])
        except OSError:
            kaynak_sha = None       # the source cannot be hashed: convert without the cache
    process = _onbellekten_donusum(kaynak_sha, output)
    try:
        if process is not None:
            pass
        elif cancel_event is None:
            process = subprocess.run(command, capture_output=True, text=True, timeout=timeout, check=False,
                                     **pencere_secenekleri())
        else:
            process = _run_cancellable_reader(command, timeout, cancel_event)
    except (OSError, subprocess.TimeoutExpired, DwgDonusumHatasi) as exc:
        owner.cleanup()
        if isinstance(exc, DwgDonusumHatasi):
            raise
        raise DwgDonusumHatasi(_mf("ACadSharp yan süreci çalıştırılamadı: {0}", exc)) from exc
    _donusumu_sakla(kaynak_sha, process, output, source, command[:-2])

    try:
        result = json.loads(process.stdout)
        if not isinstance(result, dict):
            raise ValueError("Reader JSON must be an object")
        notices = result.get("notices")
        if notices is None:
            notices = []
        if not isinstance(notices, list) or any(not isinstance(n, dict) for n in notices):
            raise ValueError("Reader notices must be a list of objects")
    except (ValueError, TypeError) as exc:
        owner.cleanup()
        detail = process.stderr.strip() or process.stdout.strip() or _m("yan süreç rapor üretmedi")
        raise DwgDonusumHatasi(_mf("ACadSharp yan süreç sonucu okunamadı: {0}", detail)) from exc

    blocking = [n for n in notices if str(n.get("type", "")).lower() == "error"]
    if process.returncode != 0 or result.get("status") != "converted" or blocking:
        owner.cleanup()
        lines = [_mf("ACadSharp DWG dönüştürmesi güvenli biçimde tamamlanmadı (exit={0}).", process.returncode)]
        if result.get("error"):
            lines.append(str(result["error"]))
        lines.extend(f"{n.get('type', 'Notice')}: {n.get('message', '')}" for n in notices[:30])
        if len(notices) > 30:
            lines.append(_mf("… {0} ek okuyucu bildirimi", len(notices) - 30))
        if process.stderr.strip():
            lines.append(process.stderr.strip()[:4000])
        raise DwgDonusumHatasi("\n".join(lines))

    # Sidecar payloads are versioned because an older compiled executable can
    # emit "converted" while omitting the source inventory required to check
    # entity-type losses. Never silently downgrade that check to total counts.
    protocol = result.get("protocolVersion")
    source_types_raw = result.get("modelspaceTypeCounts")
    source_block_types_raw = result.get("blockEntityTypeCounts")
    block_definition_count = result.get("blockDefinitionCount")
    source_count = result.get("entityCount")
    inventory_error = None
    if protocol != 1:
        inventory_error = _mf("reader protocolVersion={0!r}; required version is 1", protocol)
    elif not isinstance(source_types_raw, dict) or not isinstance(source_block_types_raw, dict):
        inventory_error = _m("source modelspace/block entity type inventories are missing")
    elif not isinstance(block_definition_count, int) or block_definition_count < 0:
        inventory_error = _m("blockDefinitionCount is missing or invalid")
    elif not isinstance(source_count, int) or source_count < 0:
        inventory_error = _m("entityCount is missing or invalid")
    else:
        for inventory_name, inventory in (("modelspaceTypeCounts", source_types_raw),
                                          ("blockEntityTypeCounts", source_block_types_raw)):
            if any(not isinstance(key, str) or not key.strip()
                   or not isinstance(value, int) or value < 0
                   for key, value in inventory.items()):
                inventory_error = _mf("{0} contains invalid entity counts", inventory_name)
                break
        if inventory_error is None and sum(source_types_raw.values()) != source_count:
            inventory_error = _m("modelspaceTypeCounts does not reconcile with entityCount")
    if inventory_error:
        owner.cleanup()
        raise DwgDonusumHatasi(
            _m("ACadSharp yan süreci eski veya tutarsız envanter protokolü üretti; "
            "tür bazlı kaynak/çıktı karşılaştırması yapılamadığı için dönüşüm reddedildi: ")
            + inventory_error
        )

    if not output.is_file() or output.stat().st_size == 0:
        owner.cleanup()
        raise DwgDonusumHatasi(_m("ACadSharp dönüşüm raporu başarılı olsa da geçerli çıktı dosyası yok"))
    try:
        # Validate independently with the same DXF parser used by analysis.
        # Unreachable block definitions are dropped before parsing; their
        # entity inventory is still counted at tag level for the comparison.
        parsed, prefilter = dxf_oku_ayiklayarak(output, owner.name,
                                                yabanci_xdata_atla=yabanci_xdata_atla)
    except _KRITIK_HATALAR:
        raise
    except Exception as exc:
        owner.cleanup()
        raise DwgDonusumHatasi(_mf("ACadSharp DXF çıktısı ezdxf tarafından okunamadı: {0}", exc)) from exc

    source_types = {str(key).upper(): value for key, value in source_types_raw.items()}
    output_types = Counter(entity.dxftype().upper() for entity in parsed.modelspace())
    output_block_types = Counter(
        entity.dxftype().upper()
        for block in parsed.blocks
        if block.name.casefold() not in {"*model_space", "*paper_space"}
        for entity in block
        if entity.dxftype() not in {"ENDBLK"}
    )
    output_block_definition_count = sum(
        1 for block in parsed.blocks
        if block.name.casefold() not in {"*model_space", "*paper_space"}
    )
    if prefilter.cikarilan_blok:
        output_block_types = Counter(prefilter.blok_tur_sayilari)
        output_block_definition_count = prefilter.blok_tanimi_sayisi
    source_block_types = {str(key).upper(): value for key, value in source_block_types_raw.items()}
    critical_geometry_types = {
        "LINE", "LWPOLYLINE", "POLYLINE", "CIRCLE", "ARC", "ELLIPSE",
        "SPLINE", "INSERT", "HATCH", "SOLID", "TRACE", "3DFACE",
    }
    type_differences = []
    critical_losses = []
    for entity_type in sorted(set(source_types) | set(output_types)):
        expected_count = source_types.get(entity_type, 0)
        actual_count = output_types.get(entity_type, 0)
        if expected_count == actual_count:
            continue
        difference = {"scope": "MODELSPACE", "entity_type": entity_type,
                      "source_count": expected_count, "converted_count": actual_count,
                      "delta": actual_count - expected_count}
        type_differences.append(difference)
        if entity_type in critical_geometry_types and actual_count < expected_count:
            critical_losses.append(difference)
    for entity_type in sorted(set(source_block_types) | set(output_block_types)):
        expected_count = source_block_types.get(entity_type, 0)
        actual_count = output_block_types.get(entity_type, 0)
        if expected_count == actual_count:
            continue
        difference = {"scope": "BLOCK_DEFINITIONS_AGGREGATE", "entity_type": entity_type,
                      "source_count": expected_count, "converted_count": actual_count,
                      "delta": actual_count - expected_count}
        type_differences.append(difference)
        if entity_type in critical_geometry_types and actual_count < expected_count:
            critical_losses.append(difference)
    block_definition_difference = output_block_definition_count - block_definition_count
    if block_definition_difference < 0:
        critical_losses.append({
            "scope": "BLOCK_DEFINITION_COUNT",
            "source_count": block_definition_count,
            "converted_count": output_block_definition_count,
            "delta": block_definition_difference,
        })
    if critical_losses:
        owner.cleanup()
        raise DwgDonusumHatasi(
            _m("ACadSharp dönüşümünde modelspace geometrik nesne türü sayısı azaldı veya blok geometrik envanteri azaldı; "
            "çıktı analiz için reddedildi. Modelspace/blok tür-adet eşleşmesi tam geometrik eşdeğerlik kanıtlamaz. ")
            + json.dumps(critical_losses, ensure_ascii=False, sort_keys=True)
        )

    converted_insunits = parsed.header.get("$INSUNITS", 0)
    source_insunits = result.get("insunits")
    if source_insunits is not None and int(converted_insunits) != int(source_insunits):
        owner.cleanup()
        raise DwgDonusumHatasi(
            _mf("ACadSharp birim başlığı tutarsız: DWG INSUNITS={0}, üretilen DXF INSUNITS={1}; analiz yapılmadı.", source_insunits, converted_insunits)
        )

    warning_counts: dict[str, int] = {}
    warning_samples: dict[str, str] = {}
    warning_details: dict[tuple[str, str], int] = {}
    for notice in notices:
        key = str(notice.get("type") or "Notice")
        message = str(notice.get("message") or "")
        warning_counts[key] = warning_counts.get(key, 0) + 1
        warning_samples.setdefault(key, message)
        warning_details[(key, message)] = warning_details.get((key, message), 0) + 1
    converted_measurement = parsed.header.get("$MEASUREMENT")
    source_measurement = result.get("measurement")
    if source_measurement is not None and converted_measurement is not None and int(source_measurement) != int(converted_measurement):
        key = "HeaderMetadata"
        message = (
            _mf("MEASUREMENT başlığı farklı: DWG={0}, üretilen DXF={1}; fiziksel birim kararı değildir.", source_measurement, converted_measurement)
        )
        warning_counts[key] = warning_counts.get(key, 0) + 1
        warning_samples.setdefault(key, message)
        warning_details[(key, message)] = warning_details.get((key, message), 0) + 1
    report = {
        "reader": "ACadSharp",
        "reader_protocol_version": protocol,
        "source_commit": "d7fd6b0",
        "source_project_version": "3.8.37",
        "status": "converted_with_warnings" if warning_counts else "converted",
        "dwg_version": result.get("dwgVersion"),
        "source_insunits": source_insunits,
        "insunits": converted_insunits,
        "source_measurement": source_measurement,
        "measurement": converted_measurement,
        "entity_count": result.get("entityCount"),
        "layer_count": result.get("layerCount"),
        "block_count": result.get("blockCount"),
        "dxf_entity_count": len(parsed.modelspace()),
        "source_modelspace_entity_type_counts": source_types,
        "dxf_modelspace_entity_type_counts": dict(sorted(output_types.items())),
        "source_block_definition_count": block_definition_count,
        "source_block_entity_type_counts": source_block_types,
        "dxf_block_definition_count": output_block_definition_count,
        "block_definition_count_difference": block_definition_difference,
        "dxf_block_entity_type_counts": dict(sorted(output_block_types.items())),
        "comparable_entity_type_differences": type_differences,
        "critical_modelspace_geometry_losses": critical_losses,
        "geometry_equivalence": "PARTIAL_COUNTS_ONLY",
        "entity_count_scope_note": (
            _m("Per-type modelspace and aggregate block-definition inventories are compared. A lower count for "
            "recognized geometric types blocks conversion. Aggregate counts do not prove per-block identity, "
            "coordinate, topology, INSERT-transform, or full DWG/DXF equivalence.")
        ),
        "dxf_header_insunits": parsed.header.get("$INSUNITS", 0),
        "warning_counts": warning_counts,
        "warning_samples": warning_samples,
        "warning_details": [
            {"type": kind, "message": message, "count": count}
            for (kind, message), count in sorted(warning_details.items())
        ],
        "warning_count": len(notices),
        "requires_review": True,
        "output_bytes": output.stat().st_size,
        "unused_block_prefilter": prefilter.ozet(),
    }
    return owner, output, report, parsed


def _run_cancellable_reader(command, timeout, cancel_event):
    """Run the reader with bounded polling so a load cancellation can stop it."""
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               **pencere_secenekleri())
    deadline = time.monotonic() + timeout
    try:
        while True:
            if cancel_event.is_set():
                process.terminate()
                try:
                    stdout, stderr = process.communicate(timeout=3)
                except subprocess.TimeoutExpired:
                    process.kill()
                    stdout, stderr = process.communicate()
                raise DwgDonusumHatasi(_m("Analiz kullanıcı tarafından iptal edildi"))
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                process.kill()
                stdout, stderr = process.communicate()
                raise subprocess.TimeoutExpired(command, timeout, output=stdout, stderr=stderr)
            try:
                stdout, stderr = process.communicate(timeout=min(0.1, remaining))
                break
            except subprocess.TimeoutExpired:
                continue
    except BaseException:
        if process.poll() is None:
            process.kill()
            process.communicate()
        raise
    return subprocess.CompletedProcess(
        command, process.returncode,
        stdout.decode("utf-8", errors="replace"),
        stderr.decode("utf-8", errors="replace"),
    )
