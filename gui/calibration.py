"""Local calibration records and explicit drawing-dimension suggestions.

Dimension-derived values are proposals only. This module never applies them
to a drawing and never treats drawing metadata as independent physical proof.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import json
import math
import os
from pathlib import Path
import tempfile
from typing import Any, Iterable

from gui.dil import _t, _tf


@dataclass(frozen=True)
class DimensionSuggestion:
    handle: str
    layer: str
    style: str
    dimlfac: float | None
    point_a: tuple[float, float, float]
    point_b: tuple[float, float, float]
    raw_distance: float | None
    measured_distance: float | None
    geometry_matches_measurement: bool | None
    candidate_distance: float | None
    candidate_scale: float | None
    displayed_text: str | None
    override_text: str | None
    status: str
    group: int | None = None
    dimtype: int | None = None
    calibration_point_a: tuple[float, float, float] | None = None
    calibration_point_b: tuple[float, float, float] | None = None
    source_coordinates: str = "WCS"
    source_point_a: tuple[float, float, float] | None = None
    source_point_b: tuple[float, float, float] | None = None
    dimlfac_effective: float | None = None
    region_scope: str = "UNSCOPED"

    @property
    def source(self) -> str:
        if self.dimlfac is None:
            return _tf("DIMENSION {0}; layer {1}; unresolved DIMLFAC", self.handle, self.layer)
        override = _tf("; text override {0!r}", self.override_text) if self.override_text else ""
        factor = (_tf("DIMLFAC={0:g} (effective modelspace factor {1:g})", self.dimlfac, self.dimlfac_effective)
                  if self.dimlfac_effective is not None and self.dimlfac_effective != self.dimlfac
                  else f"DIMLFAC={self.dimlfac:g}")
        return (_tf("DIMENSION {0}; layer {1}; style {2}; {3}{4}; drawing-derived proposal only", self.handle, self.layer, self.style, factor, override))


def source_sha256(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def dimension_suggestions(doc: Any, region=None) -> tuple[DimensionSuggestion, ...]:
    """Read modelspace DIMENSION definitions without silently dropping bad ones.

    The raw-versus-computed measurement comparison is only a numeric screening
    inherited from prior calibration extraction; it is not a physical tolerance.
    """
    suggestions: list[DimensionSuggestion] = []
    try:
        dimensions = doc.modelspace().query("DIMENSION")
    except Exception:
        return ()
    for dim in dimensions:
        handle = str(dim.dxf.get("handle", "")) or _t("(handle unavailable)")
        layer = str(dim.dxf.get("layer", "0"))
        style_name = str(dim.dxf.get("dimstyle", ""))
        override = dim.dxf.get("text")
        override = str(override) if override not in (None, "", "<>") else None
        displayed_text = None
        factor = None
        dimtype = None
        source_a = source_b = (0.0, 0.0, 0.0)
        region_scope = _dimension_region_scope(dim, region)
        try:
            dimtype = int(dim.dimtype)
            a = dim.dxf.defpoint2
            b = dim.dxf.defpoint3
            source_a = (float(a.x), float(a.y), float(a.z))
            source_b = (float(b.x), float(b.y), float(b.z))
            if not all(math.isfinite(v) for v in (*source_a, *source_b)):
                raise ValueError(_t("non-finite WCS definition point"))

            # DIMENSION defpoint2/3 are WCS coordinates. For rotated/linear
            # dimensions the angle defines a direction in the dimension OCS;
            # transform that direction to WCS, but never transform the WCS
            # witness points a second time. Aligned dimensions use WCS distance.
            # Other types describe different quantities and are not lengths.
            if dimtype not in (0, 1):
                suggestions.append(DimensionSuggestion(
                    handle, layer, style_name, None, source_a, source_b,
                    None, None, None, None, None, None, override,
                    f"UNSUPPORTED_DIMENSION_TYPE_{dimtype}", dimtype=dimtype,
                    source_coordinates=_t("DXF definition points; type unsupported"),
                    region_scope=region_scope,
                ))
                continue

            measurement = float(dim.get_measurement())
            if dimtype == 0:
                from ezdxf.math import Vec3

                ocs = dim.ocs()
                angle = math.radians(float(dim.dxf.get("angle", 0.0)))
                wcs_a, wcs_b = Vec3(source_a), Vec3(source_b)
                direction_ocs = Vec3(math.cos(angle), math.sin(angle), 0.0)
                direction = (
                    direction_ocs if ocs.uz == (0, 0, 1)
                    else ocs.to_wcs(direction_ocs)
                )
                delta = wcs_b - wcs_a
                signed_projection = delta.dot(direction)
                raw = abs(signed_projection)
                projected_a = wcs_a
                projected_b = wcs_a + direction * raw
                point_a = tuple(float(v) for v in wcs_a)
                point_b = tuple(float(v) for v in wcs_b)
                calibration_a = tuple(float(v) for v in projected_a)
                calibration_b = tuple(float(v) for v in projected_b)
                coordinate_basis = _t("WCS witness points projected along OCS dimension direction")
            else:
                point_a, point_b = source_a, source_b
                raw = math.dist(point_a, point_b)
                calibration_a, calibration_b = point_a, point_b
                coordinate_basis = _t("WCS aligned definition points")

            if not all(math.isfinite(v) for v in (*point_a, *point_b, *calibration_a,
                                                   *calibration_b, raw, measurement)):
                raise ValueError(_t("non-finite dimension measurement or projected point"))
            region_scope = _dimension_region_scope(
                dim, region, calibration_points=(calibration_a, calibration_b)
            )
            measurement = float(dim.get_measurement())
            for virtual in dim.virtual_entities():
                if virtual.dxftype() in {"TEXT", "MTEXT"}:
                    if virtual.dxftype() == "MTEXT":
                        displayed_text = virtual.plain_text()
                    else:
                        displayed_text = str(virtual.dxf.get("text", ""))
                    break
            override_style = dim.override()
            factor = float(override_style.get("dimlfac", 1.0))
            if not all(math.isfinite(v) for v in (raw, measurement, factor)) or raw <= 0 or measurement <= 0:
                raise ValueError(_t("non-positive or non-finite dimension data"))
            if factor < 0:
                # Autodesk DIMLFAC negative values are paper-space-only; for
                # modelspace dimensions the effective factor is 1.0.
                effective_factor = 1.0
                dimlfac_status = "NEGATIVE_DIMLFAC_MODELSPACE_USES_1"
            elif factor == 0:
                raise ValueError(_t("zero DIMLFAC cannot produce a usable length proposal"))
            else:
                effective_factor = factor
                dimlfac_status = None
            candidate = measurement * effective_factor
            scale = raw / candidate
            if not math.isfinite(candidate) or candidate <= 0 or not math.isfinite(scale) or scale <= 0:
                raise ValueError(_t("unrepresentable dimension scale proposal"))
            status = "OVERRIDE_REVIEW" if override else "PROPOSAL"
            geometry_match = math.isclose(raw, measurement, rel_tol=1e-8, abs_tol=1e-12)
            if not geometry_match and override:
                status = "GEOMETRY_MISMATCH_WITH_TEXT_OVERRIDE"
            elif not geometry_match:
                status = "GEOMETRY_MISMATCH"
            elif dimlfac_status:
                status = dimlfac_status
            suggestions.append(DimensionSuggestion(
                handle, layer, style_name, factor, point_a, point_b, raw,
                measurement, geometry_match, candidate, scale, displayed_text,
                override, status, dimtype=dimtype,
                calibration_point_a=calibration_a, calibration_point_b=calibration_b,
                source_coordinates=coordinate_basis,
                source_point_a=source_a, source_point_b=source_b,
                dimlfac_effective=effective_factor,
                region_scope=region_scope,
            ))
        except Exception as exc:
            suggestions.append(DimensionSuggestion(
                handle, layer, style_name, factor, source_a, source_b,
                None, None, None, None, None, None, override,
                f"UNRESOLVED: {type(exc).__name__}: {exc}", dimtype=dimtype,
                source_coordinates=_t("original definition points retained"),
                region_scope=region_scope,
            ))
    return _group_scales(suggestions)


def _dimension_region_scope(dim: Any, region, calibration_points=None) -> str:
    """Classify a dimension's own WCS definition geometry against a plan region."""
    if region is None:
        return "UNSCOPED"
    try:
        xmin, ymin, xmax, ymax = (float(value) for value in region)
        if not all(math.isfinite(value) for value in (xmin, ymin, xmax, ymax)) or xmax <= xmin or ymax <= ymin:
            return "UNKNOWN"
        if calibration_points is not None:
            if len(calibration_points) != 2:
                return "UNKNOWN"
            xy_points = [(float(point[0]), float(point[1])) for point in calibration_points]
            if not all(math.isfinite(value) for point in xy_points for value in point):
                return "UNKNOWN"
            return "IN_SCOPE" if all(
                xmin <= x <= xmax and ymin <= y <= ymax for x, y in xy_points
            ) else "OUT_OF_SCOPE"
        points = {}
        for name in ("defpoint", "defpoint2", "defpoint3"):
            point = dim.dxf.get(name)
            if point is None:
                continue
            # DIMENSION definition points are already WCS per DXF/ezdxf.
            x, y = float(point.x), float(point.y)
            if not math.isfinite(x) or not math.isfinite(y):
                continue
            points[name] = (x, y)
        if not points:
            return "UNKNOWN"
        # Calibration uses the measured witness points, so both must be inside
        # the selected region. A nearby dimension-line anchor or text alone
        # cannot make an off-region span local.
        endpoints = (points.get("defpoint2"), points.get("defpoint3"))
        if all(point is not None for point in endpoints):
            return "IN_SCOPE" if all(
                xmin <= x <= xmax and ymin <= y <= ymax for x, y in endpoints
            ) else "OUT_OF_SCOPE"
        anchor = points.get("defpoint")
        if anchor is None:
            return "UNKNOWN"
        x, y = anchor
        return "IN_SCOPE" if xmin <= x <= xmax and ymin <= y <= ymax else "OUT_OF_SCOPE"
    except (AttributeError, TypeError, ValueError, OverflowError):
        return "UNKNOWN"


def block_dimension_count(doc: Any) -> int:
    """Count block-contained DIMENSION definitions excluded from modelspace proposals."""
    total = 0
    try:
        for block in doc.blocks:
            total += sum(1 for entity in block if entity.dxftype() == "DIMENSION")
    except Exception:
        return total
    # Definitions dropped before parsing (pafta.dxf_onfiltre) still count.
    return total + int(getattr(doc, "_ayiklanan_blok_tur_sayilari", {}).get("DIMENSION", 0))


def _group_scales(items: Iterable[DimensionSuggestion]) -> tuple[DimensionSuggestion, ...]:
    """Group only numerically equivalent scale proposals; not an engineering tolerance."""
    original = tuple(items)
    valid = sorted((item for item in original if item.candidate_scale is not None),
                   key=lambda item: item.candidate_scale)
    groups: list[list[DimensionSuggestion]] = []
    for item in valid:
        if not groups:
            groups.append([item])
            continue
        anchor = groups[-1][0].candidate_scale
        scale = item.candidate_scale
        tolerance = max(8.0 * math.ulp(anchor), 8.0 * math.ulp(scale),
                        1e-12 * max(abs(anchor), abs(scale)))
        if abs(scale - anchor) <= tolerance:
            groups[-1].append(item)
        else:
            groups.append([item])
    group_by_handle = {
        item.handle: index + 1
        for index, group in enumerate(groups)
        for item in group
    }
    return tuple(
        DimensionSuggestion(**{**asdict(item), "group": group_by_handle.get(item.handle)})
        for item in original
    )


class CalibrationStore:
    """Atomic app-local store keyed by canonical source path and content hash."""

    VERSION = 1

    def __init__(self, path: str | Path):
        self.path = Path(path)

    def _read(self) -> dict:
        if not self.path.exists():
            return {"version": self.VERSION, "records": []}
        with self.path.open("r", encoding="utf-8") as stream:
            data = json.load(stream)
        if not isinstance(data, dict) or data.get("version") != self.VERSION or not isinstance(data.get("records"), list):
            raise ValueError(_t("Calibration store has an unsupported or invalid format"))
        for record in data["records"]:
            if not isinstance(record, dict):
                raise ValueError(_t("Calibration store contains a non-object record"))
            digest = record.get("sha256")
            if (not isinstance(record.get("source_path"), str) or not record["source_path"]
                    or not isinstance(digest, str) or len(digest) != 64
                    or any(char not in "0123456789abcdef" for char in digest.lower())
                    or record.get("unit") not in {"mm", "cm", "m"}
                    or not isinstance(record.get("references"), list)):
                raise ValueError(_t("Calibration store contains an invalid source record"))
            if "analysis_region" in record:
                self._region_value(record["analysis_region"])
            for reference in record["references"]:
                if not isinstance(reference, dict):
                    raise ValueError(_t("Calibration store contains a non-object reference"))
                if not {"point_a", "point_b", "physical_distance", "unit", "source"}.issubset(reference):
                    raise ValueError(_t("Calibration store reference is missing required fields"))
                if reference.get("source_type", "KULLANICI_GIRISI") not in {
                    "KULLANICI_GIRISI", "CIZIM_ICI_DIMENSION", "BAGIMSIZ_FIZIKSEL",
                    "KULLANICI_DOGRULAMALI_PROJE_OLCUSU"
                }:
                    raise ValueError(_t("Calibration store reference has an unsupported source type"))
                if reference.get("unit") not in {"mm", "cm", "m"} or not isinstance(reference.get("source"), str) or not reference["source"].strip():
                    raise ValueError(_t("Calibration store reference has invalid unit or source provenance"))
                for point_name in ("point_a", "point_b"):
                    point = reference.get(point_name)
                    if (not isinstance(point, list) or len(point) not in (2, 3)
                            or any(not isinstance(value, (int, float)) or not math.isfinite(value)
                                   for value in point)):
                        raise ValueError(_t("Calibration store reference has invalid WCS coordinates"))
                physical = reference.get("physical_distance")
                uncertainty = reference.get("uncertainty")
                if not isinstance(physical, (int, float)) or not math.isfinite(physical) or physical <= 0:
                    raise ValueError(_t("Calibration store reference has invalid physical distance"))
                if uncertainty is not None and (
                    not isinstance(uncertainty, (int, float)) or not math.isfinite(uncertainty)
                    or uncertainty < 0 or uncertainty >= physical
                ):
                    raise ValueError(_t("Calibration store reference has invalid uncertainty"))
                attested = reference.get("physical_verification_attested", False)
                if not isinstance(attested, bool):
                    raise ValueError(_t("Calibration store physical-verification flag is invalid"))
                if attested and reference.get("source_type", "KULLANICI_GIRISI") != "BAGIMSIZ_FIZIKSEL":
                    raise ValueError(_t("Calibration store physical-evidence metadata conflicts"))
                self._validate_reference_record(reference, record["unit"])
        return data

    @staticmethod
    def _validate_reference_record(reference: dict, target_unit: str) -> None:
        from pafta.kalibrasyon import KalibrasyonReferansi, kalibrasyon_hesapla

        try:
            item = KalibrasyonReferansi(
                tuple(reference["point_a"]), tuple(reference["point_b"]),
                reference["physical_distance"], reference["unit"], reference["source"],
                reference.get("uncertainty"), reference.get("reference_id"),
                reference.get("source_type", "KULLANICI_GIRISI"),
                reference.get("physical_verification_attested", False),
            )
            kalibrasyon_hesapla((item,), target_unit)
        except (KeyError, TypeError, ValueError, OverflowError) as exc:
            raise ValueError(_tf("Calibration store contains an invalid reference: {0}", exc)) from exc

    @staticmethod
    def _region_value(region):
        if region is None:
            return None
        values = [float(value) for value in region]
        if (len(values) != 4 or not all(math.isfinite(value) for value in values)
                or values[2] <= values[0] or values[3] <= values[1]):
            raise ValueError(_t("Calibration analysis region must be finite WCS bounds"))
        return values

    def matching(self, source_path: str | Path, digest: str, region=None) -> dict | None:
        identity = str(Path(source_path).expanduser().resolve())
        region_value = self._region_value(region)
        return next((record for record in self._read()["records"]
                     if record.get("source_path") == identity and record.get("sha256") == digest
                     and self._region_value(record.get("analysis_region")) == region_value
                     and self._references_in_region(record.get("references", ()), region_value)), None)

    @staticmethod
    def _references_in_region(references, region):
        if region is None:
            return True
        xmin, ymin, xmax, ymax = region
        return all(xmin <= point[0] <= xmax and ymin <= point[1] <= ymax
                   for reference in references
                   for point in (reference["point_a"], reference["point_b"]))

    def has_stale_record(self, source_path: str | Path, digest: str, region=None) -> bool:
        identity = str(Path(source_path).expanduser().resolve())
        region_value = self._region_value(region)
        records = self._read()["records"]
        if any(record.get("source_path") == identity and record.get("sha256") == digest
               and self._region_value(record.get("analysis_region")) == region_value
               for record in records):
            return False
        return any(record.get("source_path") == identity and record.get("sha256") != digest
                   and self._region_value(record.get("analysis_region")) == region_value
                   for record in records)

    def has_other_region_record(self, source_path: str | Path, digest: str, region=None) -> bool:
        """Report same-file calibrations scoped elsewhere without applying them."""
        identity = str(Path(source_path).expanduser().resolve())
        region_value = self._region_value(region)
        return any(
            record.get("source_path") == identity and record.get("sha256") == digest
            and self._region_value(record.get("analysis_region")) != region_value
            for record in self._read()["records"]
        )

    def save(self, source_path: str | Path, digest: str, unit: str,
             references: Iterable[Any], region=None) -> None:
        if len(digest) != 64 or any(char not in "0123456789abcdef" for char in digest.lower()):
            raise ValueError(_t("A valid SHA-256 digest is required"))
        identity = str(Path(source_path).expanduser().resolve())
        region_value = self._region_value(region)
        refs = []
        for ref in references:
            from pafta.kalibrasyon import kalibrasyon_hesapla
            kalibrasyon_hesapla((ref,), unit)
            refs.append({
                "point_a": list(ref.nokta_a), "point_b": list(ref.nokta_b),
                "physical_distance": ref.fiziksel_mesafe, "unit": ref.birim,
                "source": ref.kaynak, "uncertainty": ref.belirsizlik,
                "reference_id": ref.referans_kimligi,
                "source_type": ref.kaynak_turu,
                "physical_verification_attested": ref.fiziksel_olarak_dogrulandigi_beyan_edildi,
            })
        if not self._references_in_region(refs, region_value):
            raise ValueError(_t("Calibration reference endpoints must lie inside the selected WCS region"))
        record = {"source_path": identity, "sha256": digest, "unit": unit,
                  "references": refs}
        if region_value is not None:
            record["analysis_region"] = region_value
        data = self._read()
        records = [item for item in data["records"]
                   if not (item.get("source_path") == identity and item.get("sha256") == digest
                           and self._region_value(item.get("analysis_region")) == region_value)]
        records.append(record)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fd, temp_name = tempfile.mkstemp(prefix=f".{self.path.name}.", suffix=".tmp", dir=self.path.parent)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as stream:
                json.dump({"version": self.VERSION, "records": records}, stream,
                          ensure_ascii=False, allow_nan=False, indent=2)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temp_name, self.path)
        except BaseException:
            try:
                os.unlink(temp_name)
            except OSError:
                pass
            raise
