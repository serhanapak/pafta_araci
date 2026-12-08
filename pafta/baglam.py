"""Source-geometric context evidence shared by structural analyzers.

Context findings describe what groups of CAD entities resemble. They are not
physical-element labels and never delete source geometry.
"""

from __future__ import annotations

from pafta.geometri import metin_wcs_noktasi
import math
import re
from collections import deque
from collections import defaultdict

from ezdxf import bbox
from pafta.dil import _m, _mf


def normalize_source_text(value: object) -> str:
    """Normalize CAD annotation text without discarding the source record."""
    value = str(value or "").replace("\\P", " ").replace("\\~", " ")
    value = value.replace("i\u0307", "i")
    return " ".join(value.upper().split())


def source_text_context(value: object) -> str | None:
    """Return a broad context hint from a source annotation."""
    text = normalize_source_text(value)
    if not text:
        return None
    if any(token in text for token in (
        "ETRIYE", "ETRİYE", "CIROZ", "ÇİROZ", "DONATI", "ARMATUR",
        "ARMATÜR", "REBAR", "REINFORC", "STIRRUP", "CROSS TIE", "CROSS-TIE",
    )):
        return "DONATI_DETAYI"
    if any(token in text for token in ("MERDIVEN", "MERDİVEN", "STAIR", "ESCALERA", "TREPP")):
        return "MERDIVEN"
    if re.search(r"\bHATIL\b", text):
        return "HATIL"
    if re.search(r"\b(SECTION|KES[İI]T|DETAY|DETAIL)(I|İ|LAR[Iİ])?\b", text):
        return "KESIT_VEYA_DETAY"
    if any(token in text for token in ("KALIP PLANI", "FLOOR PLAN", "STRUCTURAL PLAN", "KAT PLANI")):
        return "KAT_PLANI_NOTU"
    return None


def dimension_scale_contexts(doc, region):
    """Return local DIMENSION/DIMLFAC evidence without treating it as scale truth.

    The values are source drawing metadata and displayed-dimension hypotheses.
    They are deliberately not converted into a physical calibration.
    """
    if doc is None:
        return []
    try:
        dimensions = doc.modelspace().query("DIMENSION")
    except (AttributeError, TypeError):
        return []
    bounds = tuple(map(float, region)) if region is not None else None
    if bounds is not None and (
        len(bounds) != 4 or not all(math.isfinite(value) for value in bounds)
        or bounds[2] < bounds[0] or bounds[3] < bounds[1]
    ):
        return []
    grouped = defaultdict(list)
    for entity in dimensions:
        try:
            raw_points = [entity.dxf.get(name) for name in ("defpoint", "defpoint2", "defpoint3")]
            raw_xy = [
                (float(point.x), float(point.y))
                if hasattr(point, "x") and hasattr(point, "y")
                else (float(point[0]), float(point[1]))
                for point in raw_points if point is not None
            ]
            if not raw_xy or not all(math.isfinite(v) for point in raw_xy for v in point):
                continue
            # DIMENSION definition points (codes 10/13/14) are WCS fields.
            # Keep them in that basis; applying entity.ocs() here moves them
            # a second time and can assign the dimension to the wrong region.
            wcs_points = list(raw_xy)
            extent = _dimension_wcs_extent(entity)
            if bounds is not None:
                if extent is not None:
                    if (extent[2] < bounds[0] or extent[0] > bounds[2]
                            or extent[3] < bounds[1] or extent[1] > bounds[3]):
                        continue
                elif not any(
                    bounds[0] <= p[0] <= bounds[2] and bounds[1] <= p[1] <= bounds[3]
                    for p in wcs_points
                ):
                    # If the dimension's rendered extent cannot be resolved,
                    # retain only the conservative witness-point fallback.
                    continue
            dimtype = int(entity.dxf.get("dimtype", 0)) & 0x0F
            measurement = float(entity.get_measurement())
            if dimtype not in (0, 1) or not math.isfinite(measurement) or measurement <= 0:
                continue
            override = entity.override()
            overrides = getattr(override, "dimstyle_attribs", {}) or {}
            style_name = str(entity.dxf.get("dimstyle", "") or "")
            try:
                style = doc.dimstyles.get(style_name)
            except (AttributeError, KeyError, TypeError):
                style = None
            try:
                style_factor = float(style.dxf.get("dimlfac", 1.0)) if style is not None else None
            except (AttributeError, TypeError, ValueError, OverflowError):
                style_factor = None
            raw_override = overrides.get("dimlfac")
            try:
                factor = float(raw_override if raw_override is not None else style_factor)
            except (TypeError, ValueError, OverflowError):
                factor = None
            if factor is None or not math.isfinite(factor) or factor <= 0:
                factor_status = (
                    "GECERSIZ_DIMLFAC" if raw_override is not None or style_factor is not None
                    else "DIMSTYLE_BULUNAMADI"
                )
                factor = None
                display_value = None
            else:
                factor_status = "NESNE_OVERRIDE" if raw_override is not None else "DIMSTYLE"
                display_value = measurement * factor
            displayed_text, displayed_source = _dimension_display_text(entity)
            displayed_number = _parse_displayed_dimension_number(displayed_text)
            precision = overrides.get("dimdec")
            if precision is None and style is not None:
                precision = style.dxf.get("dimdec", 0)
            try:
                precision = max(0, min(12, int(precision or 0)))
            except (TypeError, ValueError, OverflowError):
                precision = 0
            if display_value is not None and not math.isfinite(display_value):
                display_value = None
            if displayed_number is None or display_value is None:
                display_status = "GORUNEN_OLCU_KARSILASTIRILAMADI"
            else:
                # A displayed value is rounded to the configured decimal
                # precision. This tolerance reflects display rounding only;
                # it is not a physical calibration tolerance.
                rounding = 0.5 * (10.0 ** -precision)
                numeric_floor = max(math.ulp(max(abs(displayed_number), abs(display_value), 1.0)) * 8, 1e-12)
                display_status = (
                    "GEOMETRI_DIMLFAC_GORUNEN_OLCU_TUTARLI"
                    if abs(displayed_number - display_value) <= rounding + numeric_floor
                    else "GEOMETRI_DIMLFAC_GORUNEN_OLCU_CELISKILI"
                )
            item = {
                "handle": str(entity.dxf.get("handle", "")),
                "layer": str(entity.dxf.get("layer", "")),
                "dimension_type": dimtype,
                "dimstyle": style_name,
                "raw_measurement": measurement,
                "definition_points_raw": [list(point) for point in raw_xy],
                "definition_points_wcs_raw": [list(point) for point in wcs_points],
                "wcs_extent_raw": list(extent) if extent is not None else None,
                "effective_dimlfac": factor if factor is not None and math.isfinite(factor) else None,
                "dimlfac_source": factor_status,
                "dimstyle_dimlfac": style_factor if style_factor is not None and math.isfinite(style_factor) else None,
                "display_value_from_dimlfac": display_value,
                "source_text_override": str(entity.dxf.get("text", "") or ""),
                "displayed_text": displayed_text,
                "displayed_text_source": displayed_source,
                "displayed_numeric_value": displayed_number,
                "display_precision_decimals": precision,
                "display_consistency_status": display_status,
                "interpretation": "CIZIM_ICI_DXFDIM_OLCEK_IPUCU_FIZIKSEL_KANIT_DEGIL",
            }
            # Layer is retained as a context feature, never as proof of a
            # physical scale. Dimensions on one style/factor can describe
            # separate plan and detail clusters, including different layers.
            key = (item["dimstyle"], item["effective_dimlfac"], item["layer"])
            grouped[key].append(item)
        except (AttributeError, TypeError, ValueError, OverflowError, ArithmeticError):
            continue
    # TEXT/MTEXT scans dominate this reporting path on dense modelspaces.
    # Build observations once and reuse them for the overall DIMENSION group
    # and its local clusters; this does not change scale or membership.
    annotation_observations = _source_context_annotation_observations(doc)
    result = []
    for (style_name, factor, layer_name), items in sorted(
        grouped.items(), key=lambda row: (row[0][0], row[0][1] or 0, row[0][2].casefold())
    ):
        coords = [point for item in items
                  for point in item.get("definition_points_wcs_raw", item["definition_points_raw"])]
        extent = [min(p[0] for p in coords), min(p[1] for p in coords),
                  max(p[0] for p in coords), max(p[1] for p in coords)]
        local_clusters = _dimension_spatial_clusters(items, annotation_observations)
        result.append({
            "dimstyle": style_name,
            "layer": layer_name,
            "effective_dimlfac": factor,
            "dimension_count": len(items),
            "override_count": sum(item["dimlfac_source"] == "NESNE_OVERRIDE" for item in items),
            "wcs_extent_raw": extent,
            "spatial_dimension_clusters": local_clusters,
            "drawing_context_annotations": _context_annotations_for_box(annotation_observations, extent),
            "dimensions": items,
            "display_conflict_count": sum(
                item["display_consistency_status"] == "GEOMETRI_DIMLFAC_GORUNEN_OLCU_CELISKILI"
                for item in items
            ),
            "display_unresolved_count": sum(
                item["display_consistency_status"] == "GORUNEN_OLCU_KARSILASTIRILAMADI"
                for item in items
            ),
            "display_consistency_status": (
                "GEOMETRY_DIMLFAC_DISPLAY_CONFLICT"
                if any(item["display_consistency_status"] == "GEOMETRI_DIMLFAC_GORUNEN_OLCU_CELISKILI" for item in items)
                else "DISPLAY_VALUES_UNRESOLVED"
                if any(item["display_consistency_status"] == "GORUNEN_OLCU_KARSILASTIRILAMADI" for item in items)
                else "GEOMETRY_DIMLFAC_DISPLAY_CONSISTENT"
            ),
            "physical_scale_inferred": False,
        })
    distinct = sorted({item["effective_dimlfac"] for item in result if item["effective_dimlfac"] is not None})
    mixed = len(distinct) > 1 and distinct[-1] / distinct[0] > 1.000001
    if mixed:
        for item in result:
            item["status"] = "BOLGEDE_FARKLI_DIMLFAC_BAGLAMLARI"
            item["warning"] = _m("DIMLFAC farkı tek başına fiziksel ölçeği kanıtlamaz; seçili bölgede ayrı ölçü bağlamları bulunabilir.")
    return result


_DISPLAY_NUMBER = re.compile(
    r"^\s*([+-]?(?:\d+(?:[.,]\d*)?|[.,]\d+)(?:[Ee][+-]?\d+)?)\s*(?:MM|CM|M|IN|INCH|\\\"|\")?\s*$",
    re.IGNORECASE,
)


def _dimension_display_text(entity):
    """Read the visible dimension text while retaining its raw override."""
    raw = str(entity.dxf.get("text", "") or "").strip()
    if raw and raw not in {"<>", "None"} and "<>" not in raw:
        # A literal override is what the drawing shows; preserve formatting
        # codes in provenance, but parse only the plain text where possible.
        return _plain_dimension_text(raw), "ENTITY_TEXT_OVERRIDE"
    try:
        for virtual in entity.virtual_entities():
            if virtual.dxftype() == "MTEXT":
                return _plain_dimension_text(virtual.plain_text()), "RENDERED_DIMENSION_BLOCK"
            if virtual.dxftype() == "TEXT":
                return _plain_dimension_text(virtual.dxf.get("text", "")), "RENDERED_DIMENSION_BLOCK"
    except (AttributeError, TypeError, ValueError, OverflowError, ArithmeticError):
        pass
    return raw or None, "UNAVAILABLE"


def _plain_dimension_text(value):
    text = str(value or "").replace("\\P", " ").replace("\\X", " ").replace("\\~", " ")
    # ezdxf MTEXT plain_text() normally handles these; this fallback only
    # removes common formatting wrappers and does not invent a numeric value.
    text = re.sub(r"\\[A-Za-z][^;]*;", "", text)
    text = re.sub(r"\{([^{}]*)\}", r"\1", text)
    return " ".join(text.split())


def _parse_displayed_dimension_number(value):
    if value is None:
        return None
    match = _DISPLAY_NUMBER.fullmatch(_plain_dimension_text(value))
    if match is None:
        return None
    token = match.group(1)
    if "," in token and "." not in token:
        token = token.replace(",", ".")
    elif "," in token:
        # Ambiguous locale/thousands formatting is retained as unresolved.
        return None
    try:
        number = float(token)
    except ValueError:
        return None
    return number if math.isfinite(number) else None


def _dimension_wcs_extent(entity):
    """Return the rendered DIMENSION extent in WCS when ezdxf can resolve it.

    Dimension definition points are witness geometry, but the dimension line,
    arrows and text can extend outside a selected plan.  Region *context*
    therefore uses the rendered extent when available; this does not make the
    dimension a physical calibration reference.  Witness points remain stored
    separately for the stricter calibration-scope gate.
    """
    try:
        virtual = list(entity.virtual_entities())
        if virtual:
            result = bbox.extents(virtual, fast=False)
            if result.has_data:
                extent = (float(result.extmin.x), float(result.extmin.y),
                          float(result.extmax.x), float(result.extmax.y))
                if all(math.isfinite(value) for value in extent):
                    return extent
    except (AttributeError, TypeError, ValueError, OverflowError, ArithmeticError):
        pass
    try:
        converted = []
        for name in ("defpoint", "defpoint2", "defpoint3"):
            point = entity.dxf.get(name)
            if point is None:
                continue
            # DIMENSION definition points are stored in WCS.
            xy = (float(point.x), float(point.y))
            if all(math.isfinite(value) for value in xy):
                converted.append(xy)
        if converted:
            return (min(point[0] for point in converted), min(point[1] for point in converted),
                    max(point[0] for point in converted), max(point[1] for point in converted))
    except (AttributeError, TypeError, ValueError, OverflowError, ArithmeticError):
        pass
    return None


def _dimension_spatial_clusters(dimensions, annotation_observations):
    """Group nearby dimension observations for review, without scale inference.

    The neighborhood is derived from the group's median raw dimension span.
    This only provides spatially local evidence; it does not establish that
    dimensions belong to a plan, share a real-world scale, or are independent
    physical references.
    """
    if not dimensions:
        return []
    spans = sorted(float(item["raw_measurement"]) for item in dimensions
                   if math.isfinite(float(item.get("raw_measurement", 0.0)))
                   and float(item.get("raw_measurement", 0.0)) > 0)
    if not spans:
        return []
    median_span = spans[len(spans) // 2]
    points = []
    for index, item in enumerate(dimensions):
        definitions = item.get("definition_points_wcs_raw", item.get("definition_points_raw")) or ()
        measured = definitions[1:3] if len(definitions) >= 3 else definitions
        if not measured:
            continue
        point = (sum(float(value[0]) for value in measured) / len(measured),
                 sum(float(value[1]) for value in measured) / len(measured))
        points.append((index, point))
    if not points:
        return []
    coordinate_scale = max(1.0, *(abs(value) for _, point in points for value in point))
    cell = max(median_span * 8.0, math.ulp(coordinate_scale) * 32)
    buckets = defaultdict(list)
    for index, point in points:
        buckets[(math.floor(point[0] / cell), math.floor(point[1] / cell))].append(index)
    unvisited = set(buckets)
    components = []
    while unvisited:
        seed = unvisited.pop()
        queue = deque([seed])
        cells = [seed]
        while queue:
            x, y = queue.popleft()
            for nx in range(x - 1, x + 2):
                for ny in range(y - 1, y + 2):
                    neighbor = (nx, ny)
                    if neighbor in unvisited:
                        unvisited.remove(neighbor)
                        queue.append(neighbor)
                        cells.append(neighbor)
        components.extend(_split_sparse_dimension_cells(cells, buckets))

    groups = []
    for cells in components:
        selected = [dimensions[index] for index in sorted(
            index for key in cells for index in buckets[key]
        )]
        coords = [point for item in selected for point in item.get("definition_points_raw", ())]
        if not coords:
            continue
        bounds = [min(point[0] for point in coords), min(point[1] for point in coords),
                  max(point[0] for point in coords), max(point[1] for point in coords)]
        groups.append({
            "source_dimension_handles": sorted(item.get("handle", "") for item in selected
                                                if item.get("handle")),
            "dimension_count": len(selected),
            "raw_measurement_range": [min(item["raw_measurement"] for item in selected),
                                      max(item["raw_measurement"] for item in selected)],
            "wcs_extent_raw": bounds,
            "nearby_context_annotations": _context_annotations_for_box(annotation_observations, bounds),
            "spatial_neighborhood_raw": cell,
            "membership_verified": False,
            "physical_scale_inferred": False,
            "independent_physical_evidence": False,
        })
    groups.sort(key=lambda item: (item["wcs_extent_raw"][1], item["wcs_extent_raw"][0]))
    return groups


def _split_sparse_dimension_cells(cells, buckets, *, depth=0):
    """Split dimension observations only at a complete sparse cell corridor.

    This prevents a chain of dimensions from one drawing from automatically
    joining a nearby detail group. Both sides need repeated observations and
    all handles remain represented. Resulting clusters are review-only.
    """
    if depth >= 4 or len(cells) < 6:
        return [cells]
    best = None
    total = sum(len(buckets[key]) for key in cells)
    for axis in (0, 1):
        counts = defaultdict(int)
        for key in cells:
            counts[key[axis]] += len(buckets[key])
        lo, hi = min(counts), max(counts)
        if hi - lo < 4:
            continue
        for position in range(lo + 1, hi - 1):
            # An empty pair of adjacent cells is a stronger separator than a
            # low-count cell and avoids cutting through a sparse dimension run.
            if counts[position] or counts[position + 1]:
                continue
            left = [key for key in cells if key[axis] < position]
            right = [key for key in cells if key[axis] > position + 1]
            left_count = sum(len(buckets[key]) for key in left)
            right_count = total - left_count
            if left_count < 2 or right_count < 2:
                continue
            if min(left_count, right_count) < total * 0.18:
                continue
            score = (abs(left_count - right_count) / total, axis, position)
            if best is None or score < best[0]:
                best = (score, axis, position, left, right)
    if best is None:
        return [cells]
    _, _, _, left, right = best
    return (_split_sparse_dimension_cells(left, buckets, depth=depth + 1)
            + _split_sparse_dimension_cells(right, buckets, depth=depth + 1))


def section_direction_marker_evidence(doc, region=None, layers=None):
    """Find letter + arrowhead + direction-line symbol candidates.

    This is a symbol-context observation only. It does not promote or remove
    source axes, and it does not require a particular balloon polygon.
    Geometry tolerances are relative to the observed arrowhead arm lengths,
    with only a floating-point endpoint floor.
    """
    if doc is None:
        return []
    try:
        modelspace = doc.modelspace()
    except (AttributeError, TypeError):
        return []
    allowed = {str(name).casefold() for name in (layers or ())}
    bounds = tuple(map(float, region)) if region is not None else None
    lines = []
    labels = []
    for entity in modelspace:
        kind = entity.dxftype()
        layer = str(entity.dxf.get("layer", ""))
        if allowed and layer.casefold() not in allowed:
            continue
        if kind == "LINE":
            try:
                a = (float(entity.dxf.start.x), float(entity.dxf.start.y))
                b = (float(entity.dxf.end.x), float(entity.dxf.end.y))
                length = math.dist(a, b)
            except (AttributeError, TypeError, ValueError, OverflowError):
                continue
            if length <= 0 or not math.isfinite(length):
                continue
            if bounds is not None and not all(
                bounds[0] <= p[0] <= bounds[2] and bounds[1] <= p[1] <= bounds[3]
                for p in (a, b)
            ):
                continue
            lines.append({"handle": str(entity.dxf.get("handle", "")), "layer": layer,
                          "a": a, "b": b, "length": length})
        elif kind in ("TEXT", "MTEXT"):
            try:
                raw = entity.dxf.text if kind == "TEXT" else entity.plain_text()
                text = normalize_source_text(raw)
                if not re.fullmatch(r"[A-ZÇĞİÖŞÜ]", text):
                    continue
                point = metin_wcs_noktasi(entity)
                xy = (float(point.x), float(point.y))
                height = float(entity.dxf.get("height", 0.0)) if kind == "TEXT" else float(
                    entity.dxf.get("char_height", 0.0)
                )
            except (AttributeError, TypeError, ValueError, OverflowError):
                continue
            if not all(math.isfinite(v) for v in (*xy, height)):
                continue
            if bounds is not None and not (bounds[0] <= xy[0] <= bounds[2]
                                           and bounds[1] <= xy[1] <= bounds[3]):
                continue
            labels.append({"handle": str(entity.dxf.get("handle", "")), "layer": layer,
                           "text": text, "point": xy, "height": height})

    observations = []
    for first_index, first in enumerate(lines):
        for second in lines[first_index + 1:]:
            if not 0.65 <= first["length"] / second["length"] <= 1.55:
                continue
            scale = max(*(abs(v) for p in (first["a"], first["b"], second["a"], second["b"]) for v in p), 1.0)
            endpoint_eps = 64.0 * math.ulp(scale)
            shared = [(a, b) for a in (first["a"], first["b"])
                      for b in (second["a"], second["b"])
                      if math.dist(a, b) <= endpoint_eps]
            if not shared:
                continue
            vertex = tuple((shared[0][0][i] + shared[0][1][i]) / 2.0 for i in range(2))
            free_first = first["b"] if math.dist(first["a"], vertex) <= endpoint_eps else first["a"]
            free_second = second["b"] if math.dist(second["a"], vertex) <= endpoint_eps else second["a"]
            va = (free_first[0] - vertex[0], free_first[1] - vertex[1])
            vb = (free_second[0] - vertex[0], free_second[1] - vertex[1])
            cosine = (va[0]*vb[0] + va[1]*vb[1]) / (first["length"] * second["length"])
            cosine = max(-1.0, min(1.0, cosine))
            angle = math.degrees(math.acos(cosine))
            if not 20.0 <= angle <= 160.0:
                continue
            arm = min(first["length"], second["length"])
            local_lines = [line for line in lines if line not in (first, second)
                           and line["length"] >= 3.0 * arm
                           and min(math.dist(line["a"], free_first), math.dist(line["b"], free_first),
                                   math.dist(line["a"], free_second), math.dist(line["b"], free_second))
                               <= 0.25 * arm]
            if not local_lines:
                continue
            nearby_labels = [label for label in labels
                             if math.dist(label["point"], vertex)
                             <= max(0.75 * arm, 2.0 * label["height"])]
            if len(nearby_labels) != 1:
                continue
            label = nearby_labels[0]
            observations.append({
                "status": "SECTION_DIRECTION_MARKER_CANDIDATE",
                "source_handles": sorted({first["handle"], second["handle"],
                                           *(line["handle"] for line in local_lines), label["handle"]}),
                "arrowhead_handles": sorted((first["handle"], second["handle"])),
                "direction_line_handles": sorted(line["handle"] for line in local_lines),
                "label_handle": label["handle"],
                "label": label["text"],
                "vertex_wcs_raw": list(vertex),
                "arrow_angle_deg": angle,
                "evidence": ["SINGLE_LETTER_LABEL", "TWO_ARM_ARROWHEAD", "CONTINUATION_OR_DIRECTION_LINE"],
                "hexagonal_bubble_required": False,
                "source_axis": False,
                "source_geometry_removed": False,
                "physical_class_verified": False,
            })
    unique = {}
    for item in observations:
        key = (item["label_handle"], tuple(item["arrowhead_handles"]))
        unique.setdefault(key, item)
    return list(unique.values())


def _entity_xy(entity):
    try:
        if entity.dxftype() == "CIRCLE":
            point = entity.ocs().to_wcs(entity.dxf.center)
        elif entity.dxftype() == "TEXT":
            point = entity.dxf.insert
            if entity.dxf.get("halign", 0) or entity.dxf.get("valign", 0):
                point = entity.dxf.get("align_point", point)
            point = entity.ocs().to_wcs(point)
        elif entity.dxftype() == "MTEXT":
            point = metin_wcs_noktasi(entity)
        else:
            return None
        result = (float(point.x), float(point.y))
        return result if all(math.isfinite(value) for value in result) else None
    except (AttributeError, TypeError, ValueError, ArithmeticError):
        return None


def _cluster_circles(doc, seed_xy, seed_radius, layer):
    circles = []
    for entity in doc.modelspace().query("CIRCLE"):
        if str(entity.dxf.get("layer", "")).casefold() != str(layer).casefold():
            continue
        center = _entity_xy(entity)
        try:
            radius = float(entity.dxf.radius)
        except (AttributeError, TypeError, ValueError):
            continue
        if center is not None and math.isfinite(radius) and radius > 0:
            circles.append((entity, center, radius))
    if not circles:
        return []
    start = min(range(len(circles)), key=lambda i: math.dist(circles[i][1], seed_xy))
    if math.dist(circles[start][1], seed_xy) > max(seed_radius, circles[start][2]) * 1e-5:
        return []
    queue, found = deque((start,)), {start}
    while queue:
        current = circles[queue.popleft()]
        for index, other in enumerate(circles):
            if index in found:
                continue
            # Relative to the observed symbol radius; no drawing-unit constant.
            if math.dist(current[1], other[1]) <= 13.0 * max(current[2], other[2]):
                found.add(index)
                queue.append(index)
    return [circles[index] for index in sorted(found)]


def _levels(values, tolerance):
    groups = []
    for value in sorted(values):
        if not groups or abs(value - groups[-1][-1]) > tolerance:
            groups.append([value])
        else:
            groups[-1].append(value)
    return [sum(group) / len(group) for group in groups]


def _grid_evidence(circles):
    if len(circles) < 4:
        return None
    radii = sorted(item[2] for item in circles)
    radius = radii[len(radii) // 2]
    xs = _levels([item[1][0] for item in circles], max(radius * 0.35, 1e-12))
    ys = _levels([item[1][1] for item in circles], max(radius * 0.35, 1e-12))
    if len(xs) < 2 or len(ys) < 2:
        return None
    dx, dy = [b-a for a, b in zip(xs, xs[1:])], [b-a for a, b in zip(ys, ys[1:])]
    if min(dx + dy) <= 2.5 * radius:
        return None
    occupancy = len(circles) / (len(xs) * len(ys))
    if occupancy < 0.55:
        return None
    return {"rows": len(ys), "columns": len(xs), "occupancy": occupancy,
            "median_radius_raw": radius, "x_spacing_raw": dx, "y_spacing_raw": dy}


def _enclosure_handles(doc, circles):
    xs, ys = [x[1][0] for x in circles], [x[1][1] for x in circles]
    radius = sorted(x[2] for x in circles)[len(circles) // 2]
    x0, x1, y0, y1 = min(xs)-radius, max(xs)+radius, min(ys)-radius, max(ys)+radius
    tolerance = max(radius * 1.75, 1e-12)
    sides = {"left": [], "right": [], "bottom": [], "top": []}
    for entity in doc.modelspace().query("LINE"):
        try:
            a, b = entity.dxf.start, entity.dxf.end
            ax, ay, bx, by = map(float, (a.x, a.y, b.x, b.y))
        except (AttributeError, TypeError, ValueError):
            continue
        if not all(math.isfinite(v) for v in (ax, ay, bx, by)):
            continue
        if abs(ax-bx) <= tolerance:
            lo, hi = sorted((ay, by))
            if hi <= y0 or lo >= y1:
                continue
            if abs((ax+bx)/2-x0) <= tolerance:
                sides["left"].append((max(lo,y0), min(hi,y1), entity.dxf.handle))
            if abs((ax+bx)/2-x1) <= tolerance:
                sides["right"].append((max(lo,y0), min(hi,y1), entity.dxf.handle))
        elif abs(ay-by) <= tolerance:
            lo, hi = sorted((ax, bx))
            if hi <= x0 or lo >= x1:
                continue
            if abs((ay+by)/2-y0) <= tolerance:
                sides["bottom"].append((max(lo,x0), min(hi,x1), entity.dxf.handle))
            if abs((ay+by)/2-y1) <= tolerance:
                sides["top"].append((max(lo,x0), min(hi,x1), entity.dxf.handle))
    handles = set()
    for side, intervals in sides.items():
        if not intervals:
            continue
        intervals.sort()
        merged, lo, hi = [], intervals[0][0], intervals[0][1]
        side_handles = {intervals[0][2]}
        for next_lo, next_hi, handle in intervals[1:]:
            if next_lo <= hi + tolerance:
                hi = max(hi, next_hi)
                side_handles.add(handle)
            else:
                merged.append((lo, hi, side_handles))
                lo, hi, side_handles = next_lo, next_hi, {handle}
        merged.append((lo, hi, side_handles))
        covered = sum(end-start for start, end, _ in merged)
        required = (y1-y0) if side in ("left", "right") else (x1-x0)
        if required > 0 and covered/required >= 0.7:
            handles.update(handle for _, _, ids in merged for handle in ids)
    return sorted(handles) if all(sides.values()) else []


def rebar_circle_detail_evidence(doc, center, radius, layer, cache=None):
    """Recognize a bar-symbol group inside an enclosure plus detail annotation.

    Circle diameter alone never suppresses a possible column.
    """
    try:
        center = (float(center[0]), float(center[1]))
        radius = float(radius)
    except (TypeError, ValueError, IndexError):
        return None
    if not all(math.isfinite(v) for v in (*center, radius)) or radius <= 0:
        return None
    cache_key = (str(layer).casefold(), center)
    if cache is not None and cache_key in cache:
        return cache[cache_key]
    circles = _cluster_circles(doc, center, radius, layer)
    grid = _grid_evidence(circles)
    enclosure = _enclosure_handles(doc, circles) if grid else []
    if not grid or not enclosure:
        if cache is not None:
            cache[cache_key] = None
        return None
    xs, ys = [x[1][0] for x in circles], [x[1][1] for x in circles]
    r = grid["median_radius_raw"]
    x0, x1, y0, y1 = min(xs)-r, max(xs)+r, min(ys)-r, max(ys)+r
    diagonal = math.hypot(x1-x0, y1-y0)
    headings = []
    for entity in doc.modelspace().query("TEXT MTEXT"):
        text = entity.dxf.text if entity.dxftype() == "TEXT" else entity.plain_text()
        if source_text_context(text) != "DONATI_DETAYI":
            continue
        point = _entity_xy(entity)
        if point is None:
            continue
        dx, dy = max(x0-point[0], 0.0, point[0]-x1), max(y0-point[1], 0.0, point[1]-y1)
        distance = math.hypot(dx, dy)
        if distance <= 3.0 * diagonal:
            headings.append({"handle": str(entity.dxf.get("handle", "")),
                             "layer": str(entity.dxf.get("layer", "")),
                             "text": str(text), "wcs": list(point),
                             "distance_to_group_raw": distance})
    if not headings:
        if cache is not None:
            cache[cache_key] = None
        return None
    headings.sort(key=lambda item: (item["distance_to_group_raw"], item["handle"]))
    evidence = {
        "durum": "DONATI_DETAYI_GEOMETRI_ADAYI",
        "circle_handles": sorted(str(item[0].dxf.get("handle", "")) for item in circles),
        "outline_line_handles": enclosure,
        "detail_heading_evidence": headings,
        "regular_grid": grid,
        "gerekce": (
            _m("Daireler düzenli çok-satırlı bir kafes oluşturuyor, kapalı sınırlarla çevrili "
            "ve yakındaki kaynak yazı donatı/etriye/çiroz detay bağlamını belirtiyor. "
            "Aday kolon sayımından çıkarıldı; kaynak nesneler silinmedi.")
        ),
    }
    if cache is not None:
        for _, circle_center, _ in circles:
            cache[(str(layer).casefold(), circle_center)] = evidence
    return evidence


def rebar_detail_evidence_near_box(doc, box, layer, cache=None):
    """Find a complete rebar-symbol group geometrically contained by a section box."""
    x0, y0, x1, y1 = map(float, box)
    for circle in doc.modelspace().query("CIRCLE"):
        if str(circle.dxf.get("layer", "")).casefold() != str(layer).casefold():
            continue
        center = _entity_xy(circle)
        try:
            radius = float(circle.dxf.radius)
        except (TypeError, ValueError):
            continue
        if center is None or not math.isfinite(radius) or radius <= 0:
            continue
        if not (x0-radius <= center[0] <= x1+radius and y0-radius <= center[1] <= y1+radius):
            continue
        evidence = rebar_circle_detail_evidence(doc, center, radius, layer, cache=cache)
        if not evidence:
            continue
        members = [doc.entitydb.get(handle) for handle in evidence["circle_handles"]]
        points = [(_entity_xy(member), float(member.dxf.radius)) for member in members if member is not None]
        if not points:
            continue
        gx0 = min(point[0]-r for point, r in points)
        gy0 = min(point[1]-r for point, r in points)
        gx1 = max(point[0]+r for point, r in points)
        gy1 = max(point[1]+r for point, r in points)
        overlap = max(0.0, min(x1, gx1)-max(x0, gx0)) * max(0.0, min(y1, gy1)-max(y0, gy0))
        group_area = max(0.0, gx1-gx0) * max(0.0, gy1-gy0)
        if group_area > 0 and overlap / group_area >= 0.7:
            return evidence
    return None


def line_intersects_box(points, box, tolerance=0.0):
    """Test a finite 2D segment against an expanded axis-aligned box."""
    if not points or len(points) < 2:
        return False
    try:
        (x0, y0), (x1, y1) = points[0], points[-1]
        bx0, by0, bx1, by1, tolerance = map(float, (*box, tolerance))
        x0, y0, x1, y1 = map(float, (x0, y0, x1, y1))
    except (TypeError, ValueError):
        return False
    bx0, by0, bx1, by1 = bx0-tolerance, by0-tolerance, bx1+tolerance, by1+tolerance
    dx, dy = x1-x0, y1-y0
    low, high = 0.0, 1.0
    for p, q in zip((-dx, dx, -dy, dy),
                    (x0-bx0, bx1-x0, y0-by0, by1-y0)):
        if p == 0:
            if q < 0:
                return False
            continue
        value = q/p
        if p < 0:
            low = max(low, value)
        else:
            high = min(high, value)
        if low > high:
            return False
    return True


def source_context_annotations_near_box(doc, box, observations=None):
    """Return source annotation facts near a geometric envelope, without deciding type.

    ``observations`` from ``source_context_annotation_observations(doc)`` may be
    passed when many boxes are queried against one unchanged document; the
    texts are then read and classified once instead of once per box.
    """
    if observations is None:
        observations = _source_context_annotation_observations(doc)
    return _context_annotations_for_box(observations, box)


def source_context_annotation_observations(doc):
    return _source_context_annotation_observations(doc)


def _source_context_annotation_observations(doc):
    """Read qualifying modelspace annotations once for spatial association."""
    try:
        entities = doc.modelspace().query("TEXT MTEXT")
    except (AttributeError, TypeError):
        return []
    observations = []
    for entity in entities:
        try:
            text = entity.dxf.text if entity.dxftype() == "TEXT" else entity.plain_text()
            kind = source_text_context(text)
            if kind is None:
                continue
            point = _entity_xy(entity)
            if point is None:
                continue
            observations.append({
                "context": kind, "handle": str(entity.dxf.get("handle", "")),
                "layer": str(entity.dxf.get("layer", "")), "source_text": str(text),
                "wcs": list(point),
            })
        except (AttributeError, TypeError, ValueError, ArithmeticError):
            continue
    return observations


def _context_annotations_for_box(observations, box):
    try:
        x0, y0, x1, y1 = map(float, box)
    except (TypeError, ValueError):
        return []
    diagonal = math.hypot(x1-x0, y1-y0)
    if not math.isfinite(diagonal) or diagonal <= 0:
        return []
    evidence = []
    for annotation in observations:
        point = annotation["wcs"]
        dx, dy = max(x0-point[0], 0.0, point[0]-x1), max(y0-point[1], 0.0, point[1]-y1)
        distance = math.hypot(dx, dy)
        if distance <= 3.0 * diagonal:
            evidence.append({
                **annotation, "wcs": list(point), "distance_to_geometry_raw": distance,
            })
    return sorted(evidence, key=lambda item: (item["distance_to_geometry_raw"], item["handle"]))
