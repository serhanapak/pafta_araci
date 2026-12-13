"""Exploded dimension observations for review, never automatic calibration.

The extractor recognizes a conservative graphic pattern (two extension-like
lines, a dimension baseline that may be split around its text, and a nearby
numeric annotation).  It reports scale hypotheses for explicit unit choices;
it does not select a unit, apply DIMLFAC, or open the physical-scale gate.
"""

from __future__ import annotations

from bisect import bisect_right
from collections import defaultdict
from dataclasses import asdict, dataclass
import math
import re

import numpy as np

from ezdxf import bbox
from pafta.dil import _m, _mf


_NUMBER = re.compile(
    r"^\s*([+-]?(?:\d+(?:[.,]\d*)?|[.,]\d+)(?:[Ee][+-]?\d+)?)\s*"
    r"(MM|CM|METERS?|METRES?|M|INCH(?:ES)?|IN|\")?\s*$", re.IGNORECASE
)
_UNIT_TO_CM = {
    "MM": 0.1, "CM": 1.0, "M": 100.0, "METER": 100.0,
    "METERS": 100.0, "METRE": 100.0, "METRES": 100.0,
    "IN": 2.54, "INCH": 2.54, "INCHES": 2.54, '"': 2.54,
}
_INSUNITS_TO_RAW_PER_CM = {
    1: 1.0 / 2.54,  # inch
    2: 1.0 / 30.48,  # foot
    4: 10.0,  # millimetre
    5: 1.0,  # centimetre
    6: 0.01,  # metre
    10: 1.0 / 91.44,  # yard
    14: 0.1,  # decimetre
}
_INSUNITS_UNIT_NAME = {1: "inch", 2: "ft", 4: "mm", 5: "cm", 6: "m", 10: "yd", 14: "dm"}


@dataclass(frozen=True)
class ExplodedDimensionEvidence:
    text_handle: str
    text_layer: str
    raw_text: str
    displayed_value: float
    displayed_unit: str | None
    text_wcs: tuple[float, float]
    witness_handles: tuple[str, str]
    baseline_handles: tuple[str, ...]
    involved_layers: tuple[str, ...]
    raw_projected_distance: float
    dimension_direction: tuple[float, float]
    unit_scale_hypotheses_raw_per_cm: dict[str, float]
    text_insert_wcs: tuple[float, float, float]
    text_wcs_bounds: tuple[float, float, float, float]
    text_height_raw: float
    witness_segments_wcs: tuple[dict, dict]
    baseline_segments_wcs: tuple[dict, ...]
    geometric_match_score: float
    alternative_match_count: int
    best_alternative_score: float | None
    alternative_matches: tuple[dict, ...]
    review_classification: str
    scale_hypothesis_intervals_raw_per_cm: dict[str, tuple[float, float]]
    scale_hypothesis_group_ids: dict[str, int]
    semantic_context_handles: tuple[str, ...]
    evidence_kind: str = "EXPLODED_DIMENSION_GRAPHIC_HYPOTHESIS"
    physical_scale_verified: bool = False


def exploded_dimension_evidence(doc, region=None, iptal_kontrol=None) -> dict:
    """Extract conservative exploded-measurement candidates from modelspace.

    `region` is a WCS (xmin, ymin, xmax, ymax) tuple.  Candidate scale values
    are intentionally hypotheses: unitless text yields separate mm/cm/m
    interpretations, while explicit inch text remains outside the analyzer's
    supported physical-unit gate.

    ``iptal_kontrol`` is polled between texts: on a whole-drawing region of a
    large sheet this search is the longest step before the column pass.
    """
    try:
        msp = doc.modelspace()
    except (AttributeError, TypeError):
        return _empty("MODELSPACE_UNAVAILABLE")
    bounds = _valid_region(region)
    if region is not None and bounds is None:
        return _empty("INVALID_REGION")

    texts = []
    for entity in msp.query("TEXT MTEXT"):
        try:
            raw = (str(entity.dxf.text) if entity.dxftype() == "TEXT"
                   else str(entity.plain_text()))
            parsed = _parse_value(raw)
            if parsed is None or parsed[0] <= 0:
                continue
            ext = bbox.extents([entity], fast=True)
            if ext.has_data:
                x = (float(ext.extmin.x) + float(ext.extmax.x)) / 2
                y = (float(ext.extmin.y) + float(ext.extmax.y)) / 2
                text_width = max(0.0, float(ext.extmax.x) - float(ext.extmin.x))
                text_bounds = (float(ext.extmin.x), float(ext.extmin.y),
                               float(ext.extmax.x), float(ext.extmax.y))
            else:
                point = entity.ocs().to_wcs(entity.dxf.insert)
                x, y = float(point.x), float(point.y)
                text_width = 0.0
                text_bounds = (x, y, x, y)
            insert = entity.ocs().to_wcs(entity.dxf.insert)
            insert_wcs = (float(insert.x), float(insert.y), float(insert.z))
            height = float(entity.dxf.get("height", 0.0) if entity.dxftype() == "TEXT"
                           else entity.dxf.get("char_height", 0.0))
            if not all(math.isfinite(v) for v in (*insert_wcs, *text_bounds, x, y, height)) or height <= 0:
                continue
            if bounds and not (bounds[0] <= x <= bounds[2] and bounds[1] <= y <= bounds[3]):
                continue
            value, unit = parsed
            texts.append((entity, raw, value, unit, (x, y), height, text_width,
                          insert_wcs, text_bounds))
        except (AttributeError, TypeError, ValueError, OverflowError, ArithmeticError):
            continue

    if not texts:
        return _empty("NO_NUMERIC_TEXT")

    heights = sorted(item[5] for item in texts)
    cell = max(heights[len(heights) // 2] * 16.0, 1e-12)
    lines = []
    cells: dict[tuple[int, int], list[int]] = defaultdict(list)
    oversized = []
    for line in msp.query("LINE"):
        try:
            a = (float(line.dxf.start.x), float(line.dxf.start.y))
            b = (float(line.dxf.end.x), float(line.dxf.end.y))
            if not all(math.isfinite(v) for v in (*a, *b)):
                continue
            if bounds and (max(a[0], b[0]) < bounds[0] or min(a[0], b[0]) > bounds[2]
                           or max(a[1], b[1]) < bounds[1] or min(a[1], b[1]) > bounds[3]):
                continue
            index = len(lines)
            item = {"entity": line, "a": a, "b": b,
                    "start_wcs": (float(line.dxf.start.x), float(line.dxf.start.y), float(line.dxf.start.z)),
                    "end_wcs": (float(line.dxf.end.x), float(line.dxf.end.y), float(line.dxf.end.z)),
                    "layer": str(line.dxf.get("layer", "0")),
                    "handle": str(line.dxf.get("handle", "")),
                    "length": math.dist(a, b)}
            if item["length"] <= 0:
                continue
            lines.append(item)
            ix0, ix1 = math.floor(min(a[0], b[0]) / cell), math.floor(max(a[0], b[0]) / cell)
            iy0, iy1 = math.floor(min(a[1], b[1]) / cell), math.floor(max(a[1], b[1]) / cell)
            if (ix1 - ix0 + 1) * (iy1 - iy0 + 1) > 64:
                oversized.append(index)
            else:
                for ix in range(ix0, ix1 + 1):
                    for iy in range(iy0, iy1 + 1):
                        cells[(ix, iy)].append(index)
        except (AttributeError, TypeError, ValueError, OverflowError, ArithmeticError):
            continue

    evidence = []
    axis_index = _axis_label_index(texts)
    for sira, (text, raw, value, unit, (tx, ty), height, text_width, insert_wcs, text_bounds) in enumerate(texts):
        if sira % 32 == 0 and iptal_kontrol is not None and iptal_kontrol():
            from pafta.hata import AnalizIptalEdildi
            raise AnalizIptalEdildi(_m("Analiz kullanıcı tarafından iptal edildi"))
        # Search radius follows the annotation scale, not a physical-unit or
        # drawing-specific constant. Geometry must still form a full dimension
        # pattern below, so nearby structure lines alone are insufficient.
        radius = height * 48.0
        query = ((tx - radius) / cell, (tx + radius) / cell, (ty - radius) / cell, (ty + radius) / cell)
        if not all(math.isfinite(value) for value in query):
            continue  # no finite search window: no dimension evidence for this text
        ix0, ix1 = math.floor(query[0]), math.floor(query[1])
        iy0, iy1 = math.floor(query[2]), math.floor(query[3])
        if (ix1 - ix0 + 1) * (iy1 - iy0 + 1) > 4096:
            # Huge text height: scan all lines (the box test below decides).
            local_ids = set(range(len(lines)))
        else:
            local_ids = set(oversized)
            for ix in range(ix0, ix1 + 1):
                for iy in range(iy0, iy1 + 1):
                    local_ids.update(cells.get((ix, iy), ()))
        candidates = [lines[i] for i in local_ids
                      if _bbox_intersects(lines[i], tx - radius, ty - radius, tx + radius, ty + radius)
                      and lines[i]["length"] <= 2.0 * radius
                      and _distance_point_segment((tx, ty), lines[i]) <= radius]
        found = _match_dimension_pattern(candidates, (tx, ty), height, text_width)
        if found is None:
            continue
        # Only a text that forms a dimension needs its axis-label context.
        axis_context = _axis_label_sequence_context(
            (text, raw, value, unit, (tx, ty), height, text_width, insert_wcs, text_bounds),
            texts, axis_index,
        )
        witness, baseline, distance, direction, score, alternatives = found
        if distance <= 0 or not math.isfinite(distance):
            continue
        units = (_normalized_unit(unit),) if unit else ("mm", "cm", "m", "inch")
        hypotheses = {}
        intervals = {}
        decimals = _display_decimal_places(raw)
        rounding = 0.5 * (10.0 ** -min(decimals, 12))
        for assumption in units:
            cm = _UNIT_TO_CM.get("INCH" if assumption == "inch" else assumption.upper())
            if cm:
                coefficient = distance / (value * cm)
                if math.isfinite(coefficient) and coefficient > 0:
                    hypotheses[assumption] = coefficient
                    low_value = max(value - rounding, value * 1e-12)
                    high_value = value + rounding
                    intervals[assumption] = (distance / (high_value * cm),
                                             distance / (low_value * cm))
        def segment_record(line):
            return {"handle": line["handle"], "layer": line["layer"],
                    "start_wcs": line["start_wcs"], "end_wcs": line["end_wcs"]}
        alternative_score = alternatives[0][0] if alternatives else None
        alternative_records = tuple({
            "score": candidate[0],
            "witness_segments_wcs": tuple(segment_record(line) for line in candidate[1]),
            "baseline_segments_wcs": tuple(segment_record(line) for line in candidate[2]),
            "raw_projected_distance": candidate[3],
            "dimension_direction": candidate[4],
            "source_geometry_signature": (
                tuple(line["handle"] for line in candidate[1]),
                tuple(line["handle"] for line in candidate[2]),
            ),
        } for candidate in alternatives)
        review_classification = (
            "LIKELY_AXIS_LABEL_CONTEXT_REVIEW" if axis_context else
            "AMBIGUOUS_COMPETING_GEOMETRY"
            if alternative_score is not None and alternative_score <= score + 0.15
            else "UNREVIEWED_GEOMETRIC_CANDIDATE"
        )
        evidence.append(ExplodedDimensionEvidence(
            text_handle=str(text.dxf.get("handle", "")),
            text_layer=str(text.dxf.get("layer", "0")), raw_text=raw,
            displayed_value=value, displayed_unit=unit,
            text_wcs=(tx, ty),
            witness_handles=(witness[0]["handle"], witness[1]["handle"]),
            baseline_handles=tuple(line["handle"] for line in baseline),
            involved_layers=tuple(sorted({witness[0]["layer"], witness[1]["layer"],
                                          *(line["layer"] for line in baseline)})),
            raw_projected_distance=distance, dimension_direction=direction,
            unit_scale_hypotheses_raw_per_cm=hypotheses,
            text_insert_wcs=insert_wcs, text_wcs_bounds=text_bounds,
            text_height_raw=height,
            witness_segments_wcs=tuple(segment_record(line) for line in witness),
            baseline_segments_wcs=tuple(segment_record(line) for line in baseline),
            geometric_match_score=score,
            alternative_match_count=len(alternatives),
            best_alternative_score=alternative_score,
            alternative_matches=alternative_records,
            review_classification=review_classification,
            scale_hypothesis_intervals_raw_per_cm=intervals,
            scale_hypothesis_group_ids={},
            semantic_context_handles=axis_context,
        ))

    shared_geometry = defaultdict(list)
    for item in evidence:
        shared_geometry[_source_geometry_signature(item)].append(item.text_handle)
    evidence = [
        ExplodedDimensionEvidence(**{
            **asdict(item),
            "review_classification": (
                item.review_classification
                if item.review_classification == "LIKELY_AXIS_LABEL_CONTEXT_REVIEW"
                else "AMBIGUOUS_SHARED_SOURCE_GEOMETRY"
                if len(set(shared_geometry[_source_geometry_signature(item)])) > 1
                else item.review_classification
            ),
        })
        for item in evidence
    ]
    scale_groups = _scale_hypothesis_groups(evidence)
    group_ids = {}
    for group in scale_groups:
        for member in group["members"]:
            group_ids[(member["text_handle"], group["unit_assumption"])] = group["group_id"]
    evidence = [
        ExplodedDimensionEvidence(**{
            **asdict(item),
            "scale_hypothesis_group_ids": {
                unit: group_ids[(item.text_handle, unit)]
                for unit in item.scale_hypothesis_intervals_raw_per_cm
                if (item.text_handle, unit) in group_ids
            },
        })
        for item in evidence
    ]

    return {
        "status": "CANDIDATES_ONLY" if evidence else "NO_CONFIRMED_GRAPHIC_PATTERN",
        "candidate_count": len(evidence),
        "evidence": [asdict(item) for item in evidence],
        "scale_hypothesis_groups": scale_groups,
        "scale_grouping_note": (
            _m("Groups use overlapping text-rounding intervals and distinct source geometry. "
            "No mean is calculated; grouping is review support only, not calibration.")
        ),
        "physical_scale_inferred": False,
        "physical_scale_verified": False,
        "unit_selection": None,
        "dimlfac_used_as_scale": False,
        "title_scale_used_as_scale": False,
        "insunits_code": _insunits_code(doc),
        "insunits_interpretation": _insunits_interpretation(doc, evidence),
        "dimlfac_metadata": _dimlfac_metadata(doc),
        "interpretation": (
            _m("Exploded line/text geometry creates drawing-internal scale hypotheses only. "
            "Independent physical references and region verification are still required.")
        ),
    }


_TOPLU_ESIK = 48  # nearby lines from which the array pre-filter pays off


def _match_dimension_pattern(lines, text, height, text_width=0.0):
    """Find two parallel extension lines and their possibly split baseline."""
    tx, ty = text
    minimum = height * 0.5
    # Angles are geometric recognition tolerances, independent of CAD scale.
    parallel_cos = math.cos(math.radians(7.0))
    perpendicular_sin = math.sin(math.radians(12.0))
    matches = {}
    # With many nearby lines the partner tests run as array arithmetic first.
    # The arrays repeat the scalar expressions below operation by operation
    # (IEEE double either way), and every surviving pair still goes through
    # the scalar code, so the result is the same as the plain double loop.
    toplu = len(lines) >= _TOPLU_ESIK
    if toplu:
        l_ax = np.array([line["a"][0] for line in lines], dtype=float)
        l_ay = np.array([line["a"][1] for line in lines], dtype=float)
        l_bx = np.array([line["b"][0] for line in lines], dtype=float)
        l_by = np.array([line["b"][1] for line in lines], dtype=float)
        l_len = np.array([line["length"] for line in lines], dtype=float)
        l_dx = (l_bx - l_ax) / l_len
        l_dy = (l_by - l_ay) / l_len
        l_mx = (l_ax + l_bx) / 2
        l_my = (l_ay + l_by) / 2
        l_uzun = l_len >= minimum
    for i, first in enumerate(lines):
        if first["length"] < minimum:
            continue
        fdx = (first["b"][0] - first["a"][0]) / first["length"]
        fdy = (first["b"][1] - first["a"][1]) / first["length"]
        fmid = ((first["a"][0] + first["b"][0]) / 2,
                (first["a"][1] + first["b"][1]) / 2)
        # Every pair accepted below has |text_n - mid_n| <= 5h and
        # normal_gap <= 4h, and mid_n differs from this line's own midpoint
        # projection by half the normal gap: the text must project within 7h
        # of this line's midpoint, whatever the partner is. The allowance
        # covers rounding of the projections at large coordinates.
        own_n = tx * fdx + ty * fdy - (fmid[0] * fdx + fmid[1] * fdy)
        if abs(own_n) > height * 7.0 + 1e-9 * (
                height + abs(tx) + abs(ty) + abs(fmid[0]) + abs(fmid[1])):
            continue
        if toplu:
            ux, uy = -fdy, fdx
            d0, d1 = l_mx[i + 1:] - fmid[0], l_my[i + 1:] - fmid[1]
            span = np.abs(d0 * ux + d1 * uy)
            center_s = ((fmid[0] + l_mx[i + 1:]) / 2) * ux + ((fmid[1] + l_my[i + 1:]) / 2) * uy
            mid_n = (fmid[0] + l_mx[i + 1:]) / 2 * fdx + (fmid[1] + l_my[i + 1:]) / 2 * fdy
            uygun = (l_uzun[i + 1:]
                     & ~(np.abs(fdx * l_dx[i + 1:] + fdy * l_dy[i + 1:]) < parallel_cos)
                     & ~((span < height * 2.0) | (np.abs(d0 * fdx + d1 * fdy) > height * 4.0))
                     & ~((np.abs((tx * ux + ty * uy) - center_s) > span * 0.55)
                         | (np.abs((tx * fdx + ty * fdy) - mid_n) > height * 5.0)))
            partners = [lines[i + 1 + int(j)] for j in np.flatnonzero(uygun)]
        else:
            partners = lines[i + 1:]
        for second in partners:
            if second["length"] < minimum:
                continue
            sdx = (second["b"][0] - second["a"][0]) / second["length"]
            sdy = (second["b"][1] - second["a"][1]) / second["length"]
            if abs(fdx * sdx + fdy * sdy) < parallel_cos:
                continue
            smid = ((second["a"][0] + second["b"][0]) / 2,
                    (second["a"][1] + second["b"][1]) / 2)
            # Dimension axis is perpendicular to the extension lines.
            ux, uy = -fdy, fdx
            delta = (smid[0] - fmid[0], smid[1] - fmid[1])
            span = abs(delta[0] * ux + delta[1] * uy)
            normal_gap = abs(delta[0] * fdx + delta[1] * fdy)
            if span < height * 2.0 or normal_gap > height * 4.0:
                continue
            center_s = ((fmid[0] + smid[0]) / 2) * ux + ((fmid[1] + smid[1]) / 2) * uy
            text_s = tx * ux + ty * uy
            text_n = tx * fdx + ty * fdy
            mid_n = (fmid[0] + smid[0]) / 2 * fdx + (fmid[1] + smid[1]) / 2 * fdy
            if abs(text_s - center_s) > span * 0.55 or abs(text_n - mid_n) > height * 5.0:
                continue
            low_s, high_s = sorted((fmid[0] * ux + fmid[1] * uy,
                                    smid[0] * ux + smid[1] * uy))
            text_margin = max(height * 0.5, text_width * 0.5)
            if text_s < low_s - text_margin or text_s > high_s + text_margin:
                continue
            # Both proposed witness lines must actually cross the common
            # dimension-baseline band; parallel nearby structural edges alone
            # do not form a dimension witness pair.
            if not (_projection_contains(first, fdx, fdy, mid_n, height * 1.5)
                    and _projection_contains(second, fdx, fdy, mid_n, height * 1.5)):
                continue
            baseline_candidates = []
            intervals = []
            if toplu:
                # Same three tests as the loop body, as a pre-filter.
                orta_n = ((l_ax * fdx + l_ay * fdy) + (l_bx * fdx + l_by * fdy)) / 2
                a_s, b_s = l_ax * ux + l_ay * uy, l_bx * ux + l_by * uy
                ortusme = np.maximum(0.0, np.minimum(np.maximum(a_s, b_s), high_s)
                                     - np.maximum(np.minimum(a_s, b_s), low_s))
                havuz = [lines[int(j)] for j in np.flatnonzero(
                    ~(np.abs(l_dx * ux + l_dy * uy) < parallel_cos)
                    & ~(np.abs(orta_n - mid_n) > height * 1.25) & (ortusme > 0))]
            else:
                havuz = lines
            for line in havuz:
                length = line["length"]
                dx = (line["b"][0] - line["a"][0]) / length
                dy = (line["b"][1] - line["a"][1]) / length
                if abs(dx * ux + dy * uy) < parallel_cos:
                    continue
                na = line["a"][0] * fdx + line["a"][1] * fdy
                nb = line["b"][0] * fdx + line["b"][1] * fdy
                if abs((na + nb) / 2 - mid_n) > height * 1.25:
                    continue
                a_s, b_s = line["a"][0] * ux + line["a"][1] * uy, line["b"][0] * ux + line["b"][1] * uy
                lo, hi = sorted((a_s, b_s))
                overlap = max(0.0, min(hi, high_s) - max(lo, low_s))
                if overlap > 0:
                    interval = (max(lo, low_s), min(hi, high_s))
                    baseline_candidates.append((line, interval))
                    intervals.append(interval)
            gap_allowance = max(height * 3.0, text_width * 0.5 + height * 2.0, 1e-12)
            baseline = _minimal_baseline(
                baseline_candidates, low_s, high_s, text_s, height * 1.5, gap_allowance
            )
            if not baseline:
                continue
            selected_intervals = [interval for _, interval in baseline]
            covered = _interval_coverage(selected_intervals)
            # The baseline can be split around the annotation, but the graphic
            # must cover a substantial part of the span and reach both ends.
            if covered < max(span * 0.55, span - gap_allowance * 2.0):
                continue
            if not _reaches_both_ends(selected_intervals, low_s, high_s, height * 1.5):
                continue
            distance = span
            score = (
                abs(text_s - center_s) / span
                + abs(text_n - mid_n) / max(height, 1e-12)
                + (1 - covered / span)
                + 0.5 * span / max(height * 48.0, 1e-12)
            )
            direction = (ux, uy) if delta[0] * ux + delta[1] * uy >= 0 else (-ux, -uy)
            baseline_lines = tuple(line for line, _ in baseline)
            witness_lines = tuple(sorted((first, second), key=lambda x: x["handle"]))
            baseline_lines = tuple(sorted(baseline_lines, key=lambda x: x["handle"]))
            signature = (tuple(line["handle"] for line in witness_lines),
                         tuple(line["handle"] for line in baseline_lines))
            candidate = (score, witness_lines, baseline_lines, distance, direction)
            if signature not in matches or score < matches[signature][0]:
                matches[signature] = candidate
    if not matches:
        return None
    ordered = sorted(matches.values(), key=lambda item: (item[0],
                    tuple(line["handle"] for line in item[1]),
                    tuple(line["handle"] for line in item[2])))
    score, witnesses, baseline, distance, direction = ordered[0]
    return witnesses, baseline, distance, direction, score, tuple(ordered[1:])


def _display_decimal_places(raw):
    token = _NUMBER.fullmatch(_plain_number(raw))
    if not token:
        return 0
    numeric = token.group(1).replace(",", ".")
    return len(numeric.split(".", 1)[1]) if "." in numeric else 0


def _source_geometry_signature(item):
    return (tuple(sorted(item.witness_handles)), tuple(sorted(item.baseline_handles)))


def _scale_hypothesis_groups(evidence):
    """Group overlapping displayed-value intervals without averaging scales."""
    grouped = defaultdict(list)
    for item in evidence:
        if item.review_classification == "LIKELY_AXIS_LABEL_CONTEXT_REVIEW":
            continue
        signature = _source_geometry_signature(item)
        for unit, interval in item.scale_hypothesis_intervals_raw_per_cm.items():
            grouped[unit].append({
                "unit_assumption": unit,
                "interval_raw_per_cm": interval,
                "candidate_raw_per_cm": item.unit_scale_hypotheses_raw_per_cm[unit],
                "text_handle": item.text_handle,
                "raw_text": item.raw_text,
                "text_wcs": item.text_wcs,
                "source_geometry_signature": signature,
            })
    result = []
    group_id = 0
    for unit, candidates in sorted(grouped.items()):
        candidates.sort(key=lambda item: (item["interval_raw_per_cm"][0],
                                          item["interval_raw_per_cm"][1], item["text_handle"]))
        clusters = []
        for candidate in candidates:
            low, high = candidate["interval_raw_per_cm"]
            compatible = [cluster for cluster in clusters
                          if max(cluster["common_interval_raw_per_cm"][0], low)
                          <= min(cluster["common_interval_raw_per_cm"][1], high)]
            if not compatible:
                clusters.append({"common_interval_raw_per_cm": (low, high), "members": [candidate]})
                continue
            # A common intersection avoids transitive A~B~C scale chaining.
            cluster = min(compatible, key=lambda item: len(item["members"]))
            cluster["common_interval_raw_per_cm"] = (
                max(cluster["common_interval_raw_per_cm"][0], low),
                min(cluster["common_interval_raw_per_cm"][1], high),
            )
            cluster["members"].append(candidate)
        for cluster in clusters:
            signatures = {member["source_geometry_signature"] for member in cluster["members"]}
            result.append({
                "group_id": group_id,
                "unit_assumption": unit,
                "common_interval_raw_per_cm": cluster["common_interval_raw_per_cm"],
                "candidate_count": len(cluster["members"]),
                "independent_source_geometry_count": len(signatures),
                "text_handles": sorted({member["text_handle"] for member in cluster["members"]}),
                "members": cluster["members"],
                "status": "REVIEW_GROUP_ONLY",
                "physical_scale_inferred": False,
            })
            group_id += 1
    return result


def _axis_label_index(texts):
    """Axis-label token of every text, parsed once and grouped by kind.

    The context test below compares one label with every other label of the
    same kind; parsing each text again for each candidate was quadratic in
    the number of texts (two thirds of this module's time on a large sheet).
    Items keep the order of ``texts``.
    """
    groups = {}
    for item in texts:
        value = _axis_label_token(item[1])
        if value is not None:
            groups.setdefault(value[0], []).append((item, value))
    return {kind: (pairs,
                   np.array([item[5] for item, _ in pairs], dtype=float),
                   np.array([item[4][0] for item, _ in pairs], dtype=float),
                   np.array([item[4][1] for item, _ in pairs], dtype=float))
            for kind, pairs in groups.items()}


def _axis_label_sequence_context(candidate, texts, axis_index=None):
    """Flag single-token labels embedded in a geometric axis-name sequence.

    This is a review warning, not a categorical rejection: a short numeric
    dimension can still be real, but a run such as 1, 2, 3, 4 along a plan edge
    is more plausibly axis annotation than a measured distance.
    """
    token = _axis_label_token(candidate[1])
    if token is None:
        return ()
    candidate_entity, *_ = candidate
    cx, cy = candidate[4]
    ch = max(candidate[5], 1e-12)
    if axis_index is None:
        axis_index = _axis_label_index(texts)
    if token[0] not in axis_index:
        return ()
    pairs, heights, xs, ys = axis_index[token[0]]
    sizes = np.maximum(ch, heights)
    similar = ~(np.abs(heights - ch) > sizes * 0.5)  # peers: same kind, similar height
    if int(np.count_nonzero(similar)) < 4:
        return ()
    peer_handles = set()
    for axis in (0, 1):
        cross = 1 - axis
        on_line = similar & (np.abs((ys if axis == 0 else xs) - (cx, cy)[cross]) <= sizes * 2.0)
        aligned = [(str(pairs[j][0][0].dxf.get("handle", "")), pairs[j][1], pairs[j][0][4],
                    max(ch, pairs[j][0][5])) for j in map(int, np.flatnonzero(on_line))]
        aligned.sort(key=lambda item: (item[2][axis], item[0]))
        components = []
        for item in aligned:
            if not components or item[2][axis] - components[-1][-1][2][axis] > max(item[3], components[-1][-1][3]) * 40.0:
                components.append([item])
            else:
                components[-1].append(item)
        for component in components:
            if len(component) < 4:
                continue
            ordered_tokens = [item[1] for item in component]
            for start in range(max(1, len(ordered_tokens) - 3)):
                run = ordered_tokens[start:start + 4]
                if len(run) < 4:
                    continue
                bases = [value[1] for value in run]
                if all(0 <= bases[index + 1] - bases[index] <= 1 for index in range(3)):
                    peer_handles.update(item[0] for item in component)
                    break
    return tuple(sorted(peer_handles))


def _axis_label_token(raw):
    text = str(raw).strip().upper().replace("′", "'").replace("’", "'")
    match = re.fullmatch(r"(\d{1,2}|[A-Z])('?)", text)
    if not match:
        return None
    base = match.group(1)
    kind = "number" if base.isdigit() else "letter"
    value = int(base) if base.isdigit() else ord(base) - ord("A")
    return kind, value, bool(match.group(2))


def _interval_coverage(intervals):
    if not intervals:
        return 0.0
    ordered = sorted(intervals)
    total = 0.0
    lo, hi = ordered[0]
    for a, b in ordered[1:]:
        if a <= hi:
            hi = max(hi, b)
        else:
            total += hi - lo
            lo, hi = a, b
    return total + hi - lo


def _reaches_both_ends(intervals, low, high, tolerance):
    if not intervals:
        return False
    return min(a for a, _ in intervals) <= low + tolerance and max(b for _, b in intervals) >= high - tolerance


def _minimal_baseline(candidates, low, high, text_s, endpoint_tolerance, gap_allowance):
    """Choose the shortest connected baseline chain on both sides of text.

    Dense structural drawings often have many collinear edges near dimensions.
    Keeping every coincident edge in the witness inflated evidence and created
    accidental matches. The greedy interval cover is deterministic and uses
    only projected overlap, not CAD layer names or colors.
    """
    if not candidates:
        return ()
    left_target = max(low, text_s - gap_allowance)
    right_target = min(high, text_s + gap_allowance)
    selected = {}

    cursor = low
    while cursor < left_target - endpoint_tolerance:
        eligible = [(line, interval) for line, interval in candidates
                    if interval[0] <= cursor + endpoint_tolerance
                    and interval[1] > cursor + 1e-12]
        if not eligible:
            return ()
        line, interval = max(eligible, key=lambda item: (item[1][1], -item[1][0], item[0]["handle"]))
        selected[line["handle"]] = (line, interval)
        cursor = interval[1]

    cursor = high
    while cursor > right_target + endpoint_tolerance:
        eligible = [(line, interval) for line, interval in candidates
                    if interval[1] >= cursor - endpoint_tolerance
                    and interval[0] < cursor - 1e-12]
        if not eligible:
            return ()
        line, interval = min(eligible, key=lambda item: (item[1][0], -item[1][1], item[0]["handle"]))
        selected[line["handle"]] = (line, interval)
        cursor = interval[0]
    return tuple(sorted(selected.values(), key=lambda item: (item[1][0], item[1][1], item[0]["handle"])))


def _bbox_intersects(line, xmin, ymin, xmax, ymax):
    a, b = line["a"], line["b"]
    return not (max(a[0], b[0]) < xmin or min(a[0], b[0]) > xmax
                or max(a[1], b[1]) < ymin or min(a[1], b[1]) > ymax)


def _distance_point_segment(point, line):
    ax, ay = line["a"]
    bx, by = line["b"]
    px, py = point
    dx, dy = bx - ax, by - ay
    denominator = dx * dx + dy * dy
    if denominator <= 0:
        return math.dist(point, (ax, ay))
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / denominator))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def _projection_contains(line, ux, uy, target, tolerance):
    first = line["a"][0] * ux + line["a"][1] * uy
    second = line["b"][0] * ux + line["b"][1] * uy
    return min(first, second) - tolerance <= target <= max(first, second) + tolerance


def _parse_value(text):
    value = str(text or "").replace("\\P", " ").replace("\\~", " ").strip()
    value = re.sub(r"\\[A-Za-z][^;]*;", "", value)
    value = re.sub(r"\{([^{}]*)\}", r"\1", value).strip()
    match = _NUMBER.fullmatch(value)
    if not match:
        return None
    number_text, unit = match.groups()
    if "," in number_text and "." in number_text:
        return None
    try:
        number = float(number_text.replace(",", "."))
    except ValueError:
        return None
    if not math.isfinite(number):
        return None
    return number, unit.upper() if unit else None


def _normalized_unit(unit):
    if unit in {"IN", "INCH", "INCHES", '"'}:
        return "inch"
    return unit.lower()


def _valid_region(region):
    if region is None:
        return None
    try:
        values = tuple(float(value) for value in region)
    except (TypeError, ValueError, OverflowError):
        return None
    if len(values) != 4 or not all(math.isfinite(value) for value in values):
        return None
    if values[0] > values[2] or values[1] > values[3]:
        return None
    return values


def _empty(status):
    return {
        "status": status, "candidate_count": 0, "evidence": [],
        "physical_scale_inferred": False, "physical_scale_verified": False,
        "unit_selection": None, "dimlfac_used_as_scale": False,
        "title_scale_used_as_scale": False,
        "insunits_code": None, "insunits_interpretation": "NOT_EVALUATED",
        "interpretation": _m("No physical scale is inferred from this observation."),
    }


def _insunits_code(doc):
    try:
        value = int(doc.header.get("$INSUNITS", 0))
        return value if value >= 0 else None
    except (AttributeError, TypeError, ValueError, OverflowError):
        return None


def _insunits_interpretation(doc, evidence):
    """Compare observations to header units without accepting either as truth."""
    code = _insunits_code(doc)
    expected = _INSUNITS_TO_RAW_PER_CM.get(code)
    if expected is None:
        return {
            "status": "UNSUPPORTED_OR_UNSET_HEADER",
            "expected_raw_per_cm": None,
            "candidate_comparisons": [],
            "physical_scale_inferred": False,
        }
    comparisons = []
    for item in evidence:
        explicit = _normalized_unit(item.displayed_unit) if item.displayed_unit else None
        assumption = explicit or _INSUNITS_UNIT_NAME.get(code)
        coefficient = item.unit_scale_hypotheses_raw_per_cm.get(assumption or "")
        if coefficient is None:
            continue
        relative = abs(coefficient - expected) / expected
        # Display rounding provides an annotation-specific uncertainty bound;
        # it is not a scale-selection tolerance or physical verification.
        token = _NUMBER.fullmatch(_plain_number(item.raw_text))
        if token:
            numeric = token.group(1)
            decimals = len(numeric.replace("+", "").replace("-", "").split(".")[-1]) if "." in numeric else 0
            resolution = 0.5 * 10.0 ** -min(decimals, 12)
        else:
            resolution = 0.5
        relative_rounding = resolution / max(abs(item.displayed_value), 1e-12)
        tolerance = max(relative_rounding, 1e-5)
        comparisons.append({
            "text_handle": item.text_handle,
            "annotation_unit_basis": "EXPLICIT_TEXT_UNIT" if explicit else "HEADER_UNIT_HYPOTHESIS",
            "assumed_annotation_unit": assumption,
            "candidate_raw_per_cm": coefficient,
            "header_expected_raw_per_cm": expected,
            "relative_difference": relative,
            "display_rounding_relative_bound": relative_rounding,
            "status": "CANDIDATE_COMPATIBLE_WITH_HEADER"
            if relative <= tolerance else "CANDIDATE_CONFLICTS_WITH_HEADER",
            "physical_scale_inferred": False,
        })
    compatible = sum(item["status"] == "CANDIDATE_COMPATIBLE_WITH_HEADER" for item in comparisons)
    conflicting = sum(item["status"] == "CANDIDATE_CONFLICTS_WITH_HEADER" for item in comparisons)
    return {
        "status": "MIXED_GRAPHIC_EVIDENCE" if compatible and conflicting
        else "GRAPHIC_CANDIDATES_COMPATIBLE" if compatible
        else "GRAPHIC_CANDIDATES_CONFLICT" if conflicting
        else "NO_COMPARABLE_GRAPHIC_CANDIDATE",
        "expected_raw_per_cm": expected,
        "candidate_comparisons": comparisons,
        "interpretation": (
            _m("INSUNITS is a metadata hypothesis. Candidate comparisons can expose local agreement or conflict, "
            "but cannot establish whether the header or the exploded annotation is physically correct.")
        ),
        "physical_scale_inferred": False,
    }


def _dimlfac_metadata(doc):
    """Expose styles as metadata context without applying them to line/text pairs."""
    result = []
    try:
        for style in doc.dimstyles:
            try:
                value = float(style.dxf.get("dimlfac", 1.0))
            except (TypeError, ValueError, OverflowError):
                value = None
            result.append({
                "style": str(style.dxf.get("name", "")),
                "dimlfac": value if value is not None and math.isfinite(value) else None,
                "used_for_exploded_measurement_scale": False,
            })
    except (AttributeError, TypeError):
        return []
    return result


def _plain_number(raw):
    text = str(raw or "").replace("\\P", " ").replace("\\~", " ").strip()
    return re.sub(r"\\[A-Za-z][^;]*;", "", text)
