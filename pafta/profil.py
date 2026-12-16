"""Region-local drawing conventions and source-to-analysis coverage.

The records here are observations, not labels of physical structural members.
They preserve source handles so an engineer can review what the analyzers did
and did not consume.
"""

from __future__ import annotations

import math
import re
from collections import Counter, defaultdict, deque

from ezdxf import bbox

from pafta.baglam import (
    line_intersects_box,
    dimension_scale_contexts, normalize_source_text,
    section_direction_marker_evidence, source_text_context,
)
from pafta.geometri import blok_olaylari, kaynak_geometrisi, metin_wcs_noktasi, ortak_sinir_kutusu, segment_poligon_mesafesi, temas_sayisal_toleransi
from pafta.hata import Bulgu
from pafta.dil import _m, _mf
from pafta.onbellek import yuva
from pafta.hata import KRITIK_HATALAR as _KRITIK_HATALAR, yutulan_hata as _yutulan_hata


_GEOMETRY_TYPES = {
    "LINE", "LWPOLYLINE", "POLYLINE", "CIRCLE", "ARC", "HATCH",
    "ELLIPSE", "SPLINE", "SOLID", "TRACE", "3DFACE", "INSERT",
}
_SUPPORTED_ROLE_TYPES = {
    "KOLON": {"LINE", "LWPOLYLINE", "POLYLINE", "CIRCLE", "HATCH", "INSERT"},
    "KIRIS": {"LINE", "LWPOLYLINE", "POLYLINE", "INSERT"},
    "PERDE": {"LINE", "LWPOLYLINE", "POLYLINE", "HATCH", "INSERT"},
    "AKS": {"LINE", "LWPOLYLINE", "POLYLINE", "INSERT"},
}

_REVIEW_ONLY_ROLE_TYPES = {
    "KIRIS": {"HATCH"},
}


def _extent(entity, geo=None):
    try:
        if entity.dxftype() == "LINE":
            # Same floats ezdxf returns for a line (min/max of its two end
            # points), without its general machinery: ~60 % of the entities
            # on real sheets are lines and this runs for each, twice.
            a, b = entity.dxf.start, entity.dxf.end
            result = (float(min(a.x, b.x)), float(min(a.y, b.y)),
                      float(max(a.x, b.x)), float(max(a.y, b.y)))
            return result if all(math.isfinite(x) for x in result) else None
        value = ortak_sinir_kutusu(entity, geo)
        if not value.has_data:
            return None
        result = tuple(float(x) for x in (
            value.extmin.x, value.extmin.y, value.extmax.x, value.extmax.y
        ))
        return result if all(math.isfinite(x) for x in result) else None
    except _KRITIK_HATALAR:
        raise
    except Exception:
        return None


def _region_relation(extent, region):
    if extent is None or region is None:
        return "SINIR_HESAPLANAMADI" if extent is None else "BOLGE_YOK"
    x0, y0, x1, y1 = extent
    a, b, c, d = region
    if x1 < a or x0 > c or y1 < b or y0 > d:
        return "BOLGE_DISI"
    if x0 >= a and y0 >= b and x1 <= c and y1 <= d:
        return "TAM_ICERIDE"
    return "BOLGE_SINIRINI_KESIYOR"


def _saved_layer_state(doc, layer_name):
    """Describe DXF saved visibility; it is distinct from the GUI's live toggle."""
    try:
        layer = doc.layers.get(layer_name)
        color = int(layer.dxf.get("color", 7))
        flags = int(layer.dxf.get("flags", 0))
        return {
            "saved_layer_off": color < 0,
            "saved_layer_frozen": bool(flags & 1),
            "saved_layer_locked": bool(flags & 4),
        }
    except (AttributeError, KeyError, TypeError, ValueError):
        return {"saved_layer_off": None, "saved_layer_frozen": None,
                "saved_layer_locked": None}


def _entity_occurrences(doc):
    """Yield modelspace and block-child observations from the shared block walker.

    ``(entity, layer, source_handle, insert_chain, kind, extra)``: block children
    come in WCS with the handle of the entity in its block definition, the
    effective layer and the chain of references; ``extra`` holds
    ``placement_chain`` when a reference on the path is a MINSERT (one entry
    per reference: ``"r<row>:c<column>"`` or None) and ``clip_state`` when one
    is clipped (pafta.kirpma class). Both are absent otherwise, so records of
    drawings without arrays and clips keep their shape.
    """
    from pafta.bolge import EkMetinliKaynakBelge
    from pafta import blok_gezgini as bg

    try:
        modelspace = (doc.source_modelspace() if isinstance(doc, EkMetinliKaynakBelge)
                      else doc.modelspace())
    except (AttributeError, TypeError):
        return
    geo = kaynak_geometrisi(doc)
    bos = {}

    def ek(olay):
        if not any(olay.yerlesim) and getattr(olay, "kirpma", None) is None:
            return bos
        alan = {}
        if any(olay.yerlesim):
            alan["placement_chain"] = [None if h is None else f"r{h[0]}:c{h[1]}" for h in olay.yerlesim]
        if getattr(olay, "kirpma", None) is not None:
            alan["clip_state"] = olay.kirpma
        return alan

    for entity in modelspace:
        if entity.dxftype() != "INSERT":
            source = entity.origin_of_copy or entity
            yield entity, str(entity.dxf.get("layer", "0")), str(source.dxf.get("handle", "")), [], "SOURCE_ENTITY", bos
            continue
        try:
            # Whole-sheet inventory: read the shared table, never add to it.
            olaylar = bg.ortak_olaylar(entity, geo, kaydet=False)
        except _KRITIK_HATALAR:
            raise
        except Exception:  # noqa: BLE001 - the reference stays in the count; a failed expansion is not an empty block
            yield entity, str(entity.dxf.get("layer", "0")), str(entity.dxf.get("handle", "")), [], "INSERT_CONTAINER", bos
            continue
        for olay in olaylar:
            if isinstance(olay, bg.Kap):
                yield olay.nesne, olay.katman, olay.kaynak_handle, list(olay.zincir), "INSERT_CONTAINER", ek(olay)
            elif isinstance(olay, bg.Yaprak) and olay.tur not in ("ATTRIB", "ATTDEF"):
                yield olay.nesne, olay.katman, olay.kaynak_handle, list(olay.zincir), "BLOCK_CHILD", ek(olay)


def _entity_occurrences_eski(doc):
    """Yield modelspace and renderable block-child observations like the GUI.

    Child paths are attributed to the child entity's source handle and effective
    layer. A virtual entity with no reliable source child mapping is explicitly
    marked as such rather than inventing an identity.
    """
    from pafta.bolge import AZAMI_INSERT_DERINLIGI, EkMetinliKaynakBelge

    try:
        # The annotation view adds WCS lookup copies of existing block texts.
        # Count the original INSERT children once in the source inventory.
        modelspace = (doc.source_modelspace() if isinstance(doc, EkMetinliKaynakBelge)
                      else doc.modelspace())
    except (AttributeError, TypeError):
        return

    geo = kaynak_geometrisi(doc)

    def visit(entity, inherited_layer=None, chain=(), depth=0, stack=()):
        typ = entity.dxftype()
        layer = str(entity.dxf.get("layer", inherited_layer or "0"))
        if layer == "0" and inherited_layer:
            layer = inherited_layer
        source = entity.origin_of_copy or entity
        handle = str(source.dxf.get("handle", ""))
        if typ != "INSERT":
            yield entity, layer, handle, list(chain), "SOURCE_ENTITY"
            return
        yield entity, layer, handle, list(chain), "INSERT_CONTAINER"
        # The same nesting limit as the region builder: the inventory must not
        # stop (silently) at a depth the analysis still reads.
        if depth >= AZAMI_INSERT_DERINLIGI:
            return
        try:
            block_name = str(entity.dxf.name)
            if block_name in stack:
                return
            placements = list(entity.multi_insert()) if entity.mcount > 1 else [entity]
            next_chain = chain + ((handle,) if handle else ())
            for placement in placements:
                virtual_children = list(blok_olaylari(placement, geo))
                for virtual in virtual_children:
                    source_child = virtual.origin_of_copy
                    if source_child is not None:
                        # Keep source attributes/identity but use transformed bounds.
                        proxy = virtual
                        child_layer = str(source_child.dxf.get("layer", "0"))
                        effective = layer if child_layer == "0" else child_layer
                        source_handle = str(source_child.dxf.get("handle", ""))
                        if virtual.dxftype() == "INSERT":
                            yield from visit(virtual, effective, next_chain, depth + 1,
                                             stack + (block_name,))
                        else:
                            yield proxy, effective, source_handle, list(next_chain), "BLOCK_CHILD"
                    else:
                        yield virtual, layer, "", list(next_chain), "BLOCK_CHILD_ID_UNRESOLVED"
        except _KRITIK_HATALAR:
            raise
        except Exception:
            # The root INSERT remains in the queue; failed expansion is not a
            # successful empty block.
            return

    for entity in modelspace:
        yield from visit(entity)


def _entity_text(entity):
    try:
        if entity.dxftype() == "TEXT":
            return str(entity.dxf.text)
        if entity.dxftype() == "MTEXT":
            return str(entity.plain_text())
    except _KRITIK_HATALAR:
        raise
    except Exception:
        pass
    return ""


def _simple_source_geometry(entity):
    """Return raw WCS geometry only when its representation is unambiguous."""
    try:
        kind = entity.dxftype()
        if kind == "LINE":
            return {"type": kind, "start": [float(v) for v in entity.dxf.start],
                    "end": [float(v) for v in entity.dxf.end]}
        if kind == "CIRCLE":
            return {"type": kind, "center": [float(v) for v in entity.dxf.center],
                    "radius": float(entity.dxf.radius)}
        if kind == "LWPOLYLINE":
            points = list(entity.vertices_in_wcs())
            return {"type": kind, "vertices": [[float(v) for v in point] for point in points],
                    "closed": bool(entity.closed)}
        if kind == "POLYLINE" and entity.is_2d_polyline:
            points = list(entity.vertices_in_wcs())
            return {"type": kind, "vertices": [[float(v) for v in point] for point in points],
                    "closed": bool(entity.is_closed)}
        if kind == "HATCH":
            from pafta.perde import _duz_kapali_noktalari
            points = _duz_kapali_noktalari(entity)
            if points:
                return {"type": kind, "boundary_vertices_wcs": [list(map(float, p)) for p in points],
                        "closed": True}
        if kind == "ARC":
            return {"type": kind, "center": [float(v) for v in entity.dxf.center],
                    "radius": float(entity.dxf.radius),
                    "start_angle": float(entity.dxf.start_angle),
                    "end_angle": float(entity.dxf.end_angle)}
    except _KRITIK_HATALAR:
        raise
    except Exception:
        return None
    return None


def _context_annotation_record(entity, layer, handle, insert_chain, context, text):
    """Keep a drawing heading as proximity evidence, never as a hard label."""
    try:
        point = metin_wcs_noktasi(entity)
        xy = [float(point.x), float(point.y)]
        height = float(entity.dxf.get("height", 0.0)) if entity.dxftype() == "TEXT" else float(
            entity.dxf.get("char_height", 0.0)
        )
        if not all(math.isfinite(value) for value in (*xy, height)):
            return None
        normalized = normalize_source_text(text)
        scale = re.search(r"(?:O|Ö)\s*[:=]?\s*1\s*/\s*(\d+(?:[.,]\d+)?)", normalized)
        return {
            "source_handle": str(handle or ""),
            "entity_type": entity.dxftype(),
            "layer": str(layer),
            "insert_wcs_raw": xy,
            "text_height_raw": height if height > 0 else None,
            "source_text": str(text),
            "normalized_text": normalized,
            "context_hint": context,
            "scale_notation_observed": ("1/" + scale.group(1).replace(",", ".")) if scale else None,
            "insert_chain": list(insert_chain),
            "is_drawing_region_boundary": False,
            "physical_scale_inferred": False,
        }
    except (AttributeError, TypeError, ValueError, OverflowError, ArithmeticError):
        return None


def _candidate_point(record):
    for name in ("merkez", "center", "geometri_merkezi"):
        value = record.get(name)
        if isinstance(value, (tuple, list)) and len(value) >= 2:
            try:
                point = (float(value[0]), float(value[1]))
                if all(math.isfinite(component) for component in point):
                    return point
            except (TypeError, ValueError, OverflowError):
                pass
    geometry = record.get("geometri")
    if isinstance(geometry, (tuple, list)) and len(geometry) >= 2:
        try:
            a, b = geometry[0], geometry[-1]
            point = ((float(a[0]) + float(b[0])) / 2.0,
                     (float(a[1]) + float(b[1])) / 2.0)
            if all(math.isfinite(component) for component in point):
                return point
        except (TypeError, ValueError, IndexError, OverflowError):
            pass
    return None


def _attach_context_proximity(records, annotations):
    """Attach nearest annotation context for review; do not alter decisions."""
    counts = Counter()
    for record in records or ():
        point = _candidate_point(record)
        if point is None or not annotations:
            continue
        nearest = min(
            annotations,
            key=lambda item: math.dist(point, item["insert_wcs_raw"]),
        )
        distance = math.dist(point, nearest["insert_wcs_raw"])
        height = nearest.get("text_height_raw")
        hint = {
            "context_hint": nearest["context_hint"],
            "annotation_handle": nearest["source_handle"],
            "annotation_text": nearest["source_text"],
            "annotation_wcs_raw": list(nearest["insert_wcs_raw"]),
            "distance_raw": distance,
            "distance_over_text_height": distance / height if height else None,
            "scale_notation_observed": nearest.get("scale_notation_observed"),
            "association_basis": "NEAREST_SEMANTIC_ANNOTATION_ONLY",
            "drawing_region_membership_verified": False,
            "element_decision_changed": False,
            "algorithm_prediction_is_ground_truth": False,
        }
        record["drawing_context_observation"] = hint
        counts[(nearest["context_hint"], nearest["source_text"])] += 1
    return [
        {"context_hint": context, "annotation_text": text, "nearest_candidate_count": count,
         "association_is_region_assignment": False,
         "physical_scale_inferred": False}
        for (context, text), count in sorted(counts.items())
    ]


def _source_handles(records):
    found = set()
    for record in records or ():
        if not isinstance(record, dict):
            continue
        for key in ("handle", "kaynak_handle", "kaynak_handleleri", "kaynak_handlelar"):
            value = record.get(key)
            if isinstance(value, (list, tuple, set)):
                found.update(str(item) for item in value if item)
            elif value:
                found.add(str(value))
        for relation in record.get("kaynak_iliskileri", ()) or ():
            if isinstance(relation, dict) and relation.get("kaynak_handle"):
                found.add(str(relation["kaynak_handle"]))
    return found


def _entity_layer_name(entity):
    """Return a DXF layer only when the handle resolves to a layer-bearing entity."""
    namespace = getattr(entity, "dxf", None)
    if namespace is None:
        return None
    try:
        value = namespace.get("layer", None)
    except _KRITIK_HATALAR:
        raise
    except Exception:
        # EntityDB can contain non-graphical records and R12 upgrade helpers;
        # an unavailable layer is provenance uncertainty, not an analysis error.
        return None
    return str(value) if value is not None else None


def _attach_role_selection_evidence(doc, report, selected_roles):
    """Attach explicit role-selection provenance without forcing a member class."""
    normalized = {str(role).upper(): value for role, value in (selected_roles or {}).items()}
    role_layers = {role: {str(layer).casefold() for layer in values}
                   for role, values in report.katmanlar.items()}
    groups = {
        "KOLON": list(report.dikey_elemanlar or ()) + list(report.geometrik_perde_adaylari or ()),
        "KIRIS": list(report.kiris_adaylari or ()),
        "PERDE": list(report.geometrik_perde_adaylari or ()),
        "AKS": list(getattr(report, "kaynak_akslar", ()) or ())
              + list(report.kaynak_aks_adaylari or ()) + list(report.tahmini_akslar or ()),
    }
    for role, records in groups.items():
        selected = role in normalized
        for item in records:
            layers = set()
            for handle in _source_handles([item]):
                entity = doc.entitydb.get(handle) if doc is not None and hasattr(doc, "entitydb") else None
                if entity is not None:
                    layer = _entity_layer_name(entity)
                    if layer is not None:
                        layers.add(layer)
            matched_layers = sorted(layer for layer in layers if layer.casefold() in role_layers.get(role, set()))
            item["role_selection_evidence"] = {
                "role": role,
                "selection_source": "KULLANICI_SECIMI" if selected else "OTOMATIK_KATMAN_TANIMA",
                "selected_layers": list(report.katmanlar.get(role, ()) or ()),
                "source_layers_resolved_from_handles": sorted(layers),
                "matching_selected_role_layers": matched_layers,
                "supports_selected_analysis_role": bool(matched_layers),
                "selection_is_physical_member_truth": False,
                "algorithm_prediction_is_ground_truth": False,
            }


def _hatch_fact(entity):
    try:
        path_types = [type(path).__name__ for path in entity.paths]
        boundary_count = sum(len(getattr(path, "vertices", ())) or len(getattr(path, "edges", ()))
                             for path in entity.paths)
        return {
            "pattern_name": str(entity.dxf.get("pattern_name", "")),
            "solid_fill": bool(entity.dxf.get("solid_fill", 0)),
            "pattern_scale": float(entity.dxf.get("pattern_scale", 1.0)),
            "pattern_angle_deg": float(entity.dxf.get("pattern_angle", 0.0)),
            "path_types": path_types,
            "boundary_element_count": boundary_count,
            "pattern_is_physical_evidence": False,
        }
    except (AttributeError, TypeError, ValueError, OverflowError):
        return {"pattern_metadata_status": "OKUNAMADI", "pattern_is_physical_evidence": False}


def _box_gap(point, box):
    x, y = point
    dx = max(box[0] - x, 0.0, x - box[2])
    dy = max(box[1] - y, 0.0, y - box[3])
    return math.hypot(dx, dy)


def _cell_component_groups(occupied, anchors, anchor_components):
    """Per cell: (component, union box, member boxes) for the gap query below."""
    groups = {}
    for key, indices in occupied.items():
        by_component = defaultdict(list)
        for anchor_index in indices:
            component_index = anchor_components.get(anchor_index)
            if component_index is not None:
                by_component[component_index].append(anchors[anchor_index]["extent"])
        groups[key] = [
            (component_index,
             (min(b[0] for b in boxes), min(b[1] for b in boxes),
              max(b[2] for b in boxes), max(b[3] for b in boxes)),
             boxes)
            for component_index, boxes in by_component.items()
        ]
    return groups


def _nearest_component_gaps(point, occupied, anchors, anchor_components, cell, origin,
                            max_search_cells, ambiguity_distance, max_anchor_radius,
                            component_count, cell_groups=None):
    """Find nearby source components with one shared expanding-grid query.

    With ``cell_groups`` the member boxes of one component in one cell are
    skipped when the gap to their union box already cannot beat that
    component's best gap; the minima, and so the result, are unchanged.
    """
    if cell_groups is None:
        cell_groups = _cell_component_groups(occupied, anchors, anchor_components)
    x, y = point
    ix = math.floor((x - origin[0]) / cell)
    iy = math.floor((y - origin[1]) / cell)
    best_by_component = {}
    certified = False
    for radius in range(max_search_cells + 1):
        for dx in range(-radius, radius + 1):
            for dy in range(-radius, radius + 1):
                if radius and abs(dx) != radius and abs(dy) != radius:
                    continue
                for component_index, union, boxes in cell_groups.get((ix + dx, iy + dy), ()):
                    best = best_by_component.get(component_index, math.inf)
                    if _box_gap(point, union) >= best:
                        continue
                    for box in boxes:
                        gap = _box_gap(point, box)
                        if gap < best:
                            best = gap
                    best_by_component[component_index] = best
        if best_by_component:
            left, bottom = origin[0] + (ix - radius) * cell, origin[1] + (iy - radius) * cell
            right, top = origin[0] + (ix + radius + 1) * cell, origin[1] + (iy + radius + 1) * cell
            outside_lower_bound = min(x - left, right - x, y - bottom, top - y) - max_anchor_radius
            best_gap = min(best_by_component.values())
            if best_gap + ambiguity_distance < outside_lower_bound:
                certified = True
                break
    ranked = sorted((gap, index) for index, gap in best_by_component.items())
    if component_count == 1 and ranked:
        certified = True
    return ranked, certified


def _split_sparse_corridors(cells, occupied, *, depth=0):
    """Split connected occupancy islands at a narrow, sparsely populated corridor.

    This is a geometric proposal, not proof of drawing membership.  Keeping
    corridor cells on their respective sides retains their source objects for
    later ambiguity checks.  Requiring substantial occupied support on both
    sides avoids splitting a small annotation tail from a drawing.
    """
    if depth >= 4 or len(cells) < 20:
        return [cells]
    best = None
    for axis in (0, 1):
        counts = Counter()
        for key in cells:
            counts[key[axis]] += len(occupied[key])
        lo, hi = min(counts), max(counts)
        if hi - lo < 8:
            continue
        peak = max(counts.values())
        total = sum(counts.values())
        left = 0
        for position in range(lo, hi):
            left += counts[position]
            right = total - left
            if left < total * 0.18 or right < total * 0.18:
                continue
            if position - lo < 3 or hi - position < 3:
                continue
            density = min(counts[position], counts[position + 1])
            if density > max(1, peak * 0.08):
                continue
            # Prefer the clearest corridor; balance breaks equal-density ties.
            score = (density / peak, -min(left, right) / total)
            if best is None or score < best[0]:
                best = (score, axis, position)
    if best is None:
        return [cells]
    _, axis, position = best
    left = [key for key in cells if key[axis] <= position]
    right = [key for key in cells if key[axis] > position]
    return (_split_sparse_corridors(left, occupied, depth=depth + 1)
            + _split_sparse_corridors(right, occupied, depth=depth + 1))


def _drawing_region_proposals(doc, *, max_regions=200, max_handles=120):
    """Suggest spatial drawing groups without assigning analysis membership.

    The modelspace occupancy grid is deliberately a review aid. It uses source
    extents and local entity scale to find spatially separated groups; it does
    not crop geometry, classify a member, select a unit, or calibrate a region.
    Very long entities are retained as bridge observations but do not join two
    otherwise separate groups by their midpoint.
    """
    geo = kaynak_geometrisi(doc)
    try:
        modelspace = doc.modelspace()
    except (AttributeError, TypeError):
        return {"proposals": [], "unassigned_context_annotations": [],
                "status": "MODELSPACE_UNAVAILABLE", "analysis_membership_changed": False}

    entries = []
    annotations = []
    structural_labels = []
    dimensions = []
    for entity in modelspace:
        kind = entity.dxftype()
        # A text's box only decides whether the text is skipped; it is
        # computed below, and only for a text that would be recorded (the
        # box of a text is the costliest one: 39 840 texts, 1.2 s on G02).
        yazi = kind in {"TEXT", "MTEXT"} and kind not in _GEOMETRY_TYPES
        extent = None if yazi else _extent(entity, geo)
        if extent is None and not yazi:
            continue
        layer = str(entity.dxf.get("layer", "0"))
        handle = str(entity.dxf.get("handle", ""))
        if kind in _GEOMETRY_TYPES:
            x0, y0, x1, y1 = extent
            size = math.hypot(x1 - x0, y1 - y0)
            if math.isfinite(size) and size > 0:
                entries.append({"entity": entity, "extent": extent, "size": size,
                                "handle": handle, "layer": layer, "kind": kind})
        elif kind in {"TEXT", "MTEXT"}:
            try:
                raw = _entity_text(entity)
                context = source_text_context(raw)
                normalized = normalize_source_text(raw)
                label_match = re.match(r"^\s*(KZ|MK|K|SZ|S|P)\s*[-–]?\s*(\d+)(?:\b|\s|\()", normalized)
            except _KRITIK_HATALAR:
                raise
            except Exception:
                # A text without a box used to be skipped before it was read.
                if _extent(entity, geo) is None:
                    continue
                raise
            if (label_match or context) and _extent(entity, geo) is None:
                continue
            if label_match:
                family = "BEAM" if label_match.group(1) in {"K", "KZ", "MK"} else "VERTICAL"
                try:
                    point = metin_wcs_noktasi(entity)
                    structural_labels.append({
                        "handle": handle, "entity_type": kind, "layer": layer,
                        "source_text": raw, "normalized_label": normalized,
                        "family": family, "point": [float(point.x), float(point.y)],
                        "height_raw": float(entity.dxf.get(
                            "height" if kind == "TEXT" else "char_height", 0.0
                        )),
                        "membership_verified": False,
                    })
                except (AttributeError, TypeError, ValueError, OverflowError):
                    pass
            if context:
                try:
                    point = metin_wcs_noktasi(entity)
                    height = float(entity.dxf.get(
                        "height" if kind == "TEXT" else "char_height", 0.0
                    ))
                    annotations.append({
                        "handle": handle, "entity_type": kind, "layer": layer,
                        "text": raw, "context": context,
                        "point": [float(point.x), float(point.y)],
                        "height_raw": height if math.isfinite(height) and height > 0 else None,
                    })
                except (AttributeError, TypeError, ValueError, OverflowError):
                    continue
        elif kind == "DIMENSION":
            dimensions.append({"handle": handle, "extent": extent,
                               "dimstyle": str(entity.dxf.get("dimstyle", "")),
                               "layer": layer})

    if not entries:
        return {"proposals": [], "unassigned_context_annotations": annotations,
                "status": "NO_GEOMETRY", "analysis_membership_changed": False}

    # Resolve the source DIMENSION inventory once. Re-scanning all dimensions
    # and context annotations for every spatial proposal made multi-region
    # sheets scale roughly with (proposal count × drawing size), and risked
    # yielding slightly different local evidence for sibling proposals.
    # Per-proposal filtering below still uses each rendered WCS extent; no
    # scale is inferred or applied.
    global_dimension_scale_contexts = dimension_scale_contexts(doc, None)

    min_x = min(item["extent"][0] for item in entries)
    min_y = min(item["extent"][1] for item in entries)
    max_x = max(item["extent"][2] for item in entries)
    max_y = max(item["extent"][3] for item in entries)
    diagonal = math.hypot(max_x - min_x, max_y - min_y)
    sorted_sizes = sorted(item["size"] for item in entries)
    typical_size = sorted_sizes[int((len(sorted_sizes) - 1) * 0.90)]
    # A bounded data-derived cell size avoids both raw-unit constants and a
    # single large annotation/detail entity collapsing the entire drawing.
    cell = min(max(typical_size * 1.75, diagonal / 500.0), diagonal / 20.0)
    if not math.isfinite(cell) or cell <= 0:
        return {"proposals": [], "unassigned_context_annotations": annotations,
                "status": "INVALID_SPATIAL_SCALE", "analysis_membership_changed": False}

    bridge_limit = max(typical_size * 8.0, diagonal * 0.12)
    anchors = []
    bridges = []
    for item in entries:
        cx = (item["extent"][0] + item["extent"][2]) * 0.5
        cy = (item["extent"][1] + item["extent"][3]) * 0.5
        item["center"] = (cx, cy)
        if item["size"] > bridge_limit:
            bridges.append(item)
        else:
            anchors.append(item)
    if not anchors:
        anchors, bridges = entries, []

    # Sparse occupancy graph: O(n + occupied cells), avoiding pairwise
    # comparison of dense CAD entities. Eight-neighbour adjacency makes cell
    # boundary placement less brittle; the result remains an unverified proposal.
    occupied = defaultdict(list)
    for index, item in enumerate(anchors):
        ix = math.floor((item["center"][0] - min_x) / cell)
        iy = math.floor((item["center"][1] - min_y) / cell)
        occupied[(ix, iy)].append(index)
    unvisited = set(occupied)
    cell_components = []
    while unvisited:
        seed = unvisited.pop()
        queue = deque([seed])
        component = [seed]
        while queue:
            ix, iy = queue.popleft()
            for nx in range(ix - 1, ix + 2):
                for ny in range(iy - 1, iy + 2):
                    neighbour = (nx, ny)
                    if neighbour in unvisited:
                        unvisited.remove(neighbour)
                        queue.append(neighbour)
                        component.append(neighbour)
        cell_components.append(component)

    coarse_groups = []
    for cell_keys in cell_components:
        indices = [index for key in cell_keys for index in occupied[key]]
        group = [anchors[index] for index in indices]
        if len(group) < 4:
            continue
        box = [min(item["extent"][0] for item in group),
               min(item["extent"][1] for item in group),
               max(item["extent"][2] for item in group),
               max(item["extent"][3] for item in group)]
        coarse_groups.append({"items": group, "box": box, "cell_keys": cell_keys})
    coarse_groups.sort(key=lambda item: (item["box"][1], item["box"][0],
                                         item["box"][3], item["box"][2]))

    # Preserve the coarse occupancy islands as parent observations. Corridor
    # splitting may suggest useful child windows, but replacing the parent
    # group made a large plan appear to be several unrelated drawings. The
    # hierarchy is still review-only and never defines analysis membership.
    components = []
    for parent_index, parent in enumerate(coarse_groups):
        parent_id = f"spatial-parent-{parent_index + 1:03d}"
        child_cells = _split_sparse_corridors(parent["cell_keys"], occupied)
        retained_children = []
        for child_index, cells in enumerate(child_cells):
            indices = [index for key in cells for index in occupied[key]]
            group = [anchors[index] for index in indices]
            if len(group) < 4:
                continue
            box = [min(item["extent"][0] for item in group),
                   min(item["extent"][1] for item in group),
                   max(item["extent"][2] for item in group),
                   max(item["extent"][3] for item in group)]
            retained_children.append({
                "items": group, "box": box, "parent_id": parent_id,
                "parent_box": parent["box"], "child_index": child_index,
                "cell_keys": cells,
            })
        for child_index, component in enumerate(retained_children):
            component["child_index"] = child_index
            component["sibling_count"] = len(retained_children)
            components.append(component)

    components.sort(key=lambda item: (item["box"][1], item["box"][0],
                                      item["box"][3], item["box"][2]))
    anchor_components = {}
    for component_index, component in enumerate(components):
        for key in component["cell_keys"]:
            for anchor_index in occupied[key]:
                anchor_components[anchor_index] = component_index
    max_anchor_radius = max((
        0.5 * math.hypot(item["extent"][2] - item["extent"][0],
                         item["extent"][3] - item["extent"][1])
        for item in anchors
    ), default=0.0)
    for bridge in bridges:
        bridge["candidate_component_ids"] = [
            index for index, component in enumerate(components)
            if _region_relation(bridge["extent"], component["box"]) != "BOLGE_DISI"
        ]

    cell_groups = _cell_component_groups(occupied, anchors, anchor_components)
    attached_annotations = defaultdict(list)
    attached_structural_labels = defaultdict(list)
    unassigned = []
    proximity_search_limit = math.ceil(max(cell * 8.0, diagonal * 0.015) / cell) + 2
    for annotation in annotations:
        point = tuple(annotation["point"])
        height = annotation.get("height_raw") or 0.0
        max_gap = max(cell * 8.0, height * 25.0, diagonal * 0.015)
        coordinate_scale = max(1.0, *(abs(value) for value in point))
        ambiguity_distance = max(
            float(height) * 0.5, cell * 0.05, math.ulp(coordinate_scale) * 32
        )
        ranked, certified = _nearest_component_gaps(
            point, occupied, anchors, anchor_components, cell, (min_x, min_y),
            proximity_search_limit, ambiguity_distance, max_anchor_radius, len(components),
            cell_groups,
        )
        if not ranked or ranked[0][0] > max_gap:
            unassigned.append({**annotation, "association": "UNASSIGNED_CONTEXT",
                               "region_membership_verified": False})
            continue
        if not certified:
            unassigned.append({**annotation, "association": "NEAREST_GROUP_UNPROVEN",
                               "region_membership_verified": False})
            continue
        ambiguous = len(ranked) > 1 and ranked[1][0] - ranked[0][0] <= ambiguity_distance
        targets = ([index for gap, index in ranked if gap <= ranked[0][0] + ambiguity_distance]
                   if ambiguous else [ranked[0][1]])
        for index in targets:
            attached_annotations[index].append({
                **annotation,
                "association": "AMBIGUOUS_NEAR_MULTIPLE_GROUPS" if ambiguous else "NEAREST_GROUP_ONLY",
                "distance_to_group_raw": ranked[0][0],
                "region_membership_verified": False,
            })
        if ambiguous:
            unassigned.append({**annotation, "association": "AMBIGUOUS_NEAR_MULTIPLE_GROUPS",
                               "candidate_region_indices": targets,
                               "region_membership_verified": False})

    for label in structural_labels:
        point = tuple(label["point"])
        max_gap = max(cell * 8.0, diagonal * 0.015)
        coordinate_scale = max(1.0, *(abs(value) for value in point))
        ambiguity_distance = max(
            float(label.get("height_raw") or 0.0) * 0.5,
            cell * 0.05,
            math.ulp(coordinate_scale) * 32,
        )
        ranked, certified = _nearest_component_gaps(
            point, occupied, anchors, anchor_components, cell, (min_x, min_y),
            proximity_search_limit, ambiguity_distance, max_anchor_radius, len(components),
            cell_groups,
        )
        if not ranked or ranked[0][0] > max_gap or not certified:
            continue
        ambiguous = len(ranked) > 1 and ranked[1][0] - ranked[0][0] <= ambiguity_distance
        targets = ([index for gap, index in ranked if gap <= ranked[0][0] + ambiguity_distance]
                   if ambiguous else [ranked[0][1]])
        for index in targets:
            attached_structural_labels[index].append({
                **label,
                "association": "AMBIGUOUS_NEAR_MULTIPLE_GROUPS" if ambiguous else "NEAREST_GROUP_ONLY",
                "distance_to_group_raw": ranked[0][0],
            })

    proposals = []
    for index, component in enumerate(components[:max_regions]):
        group = component["items"]
        ann = attached_annotations.get(index, [])
        contexts = sorted({item["context"] for item in ann})
        local_labels = attached_structural_labels.get(index, [])
        label_families = Counter(item["family"] for item in local_labels)
        plan_heading = bool({"KAT_PLANI_NOTU", "YAPI_KALIP_PLANI"} & set(contexts))
        detail_contexts = sorted({"KESIT_VEYA_DETAY", "MERDIVEN", "DONATI_DETAYI", "HATIL"} & set(contexts))
        plan_label_families = (
            label_families["BEAM"] >= 2 and label_families["VERTICAL"] >= 2
        )
        plan_evidence = plan_heading or plan_label_families
        detail_evidence = bool(detail_contexts)
        # A section/detail title can sit inside, or immediately beside, a
        # cluster that also contains structural labels.  Treating the title
        # as the sole truth used to label that whole cluster as a section and
        # hide the mixed drawing context from the reviewer.  Keep both kinds
        # of evidence explicit; membership remains an unverified proposal.
        if plan_evidence and detail_evidence:
            kind = "KARISIK_VEYA_CELISKILI_BAGLAM"
        elif len(contexts) > 1:
            kind = "KARISIK_VEYA_CELISKILI_BAGLAM"
        elif plan_evidence:
            kind = contexts[0] if plan_heading and len(contexts) == 1 else "KAT_PLANI_ADAYI"
        elif detail_evidence and len(contexts) == 1:
            kind = contexts[0]
        elif len(contexts) == 1:
            kind = contexts[0]
        else:
            kind = "BAGLAM_BELIRSIZ"
        local_box = component["box"]
        pad = cell * 2.0
        expanded = [local_box[0] - pad, local_box[1] - pad,
                    local_box[2] + pad, local_box[3] + pad]
        local_dims = [item for item in dimensions
                      if _region_relation(item["extent"], expanded) != "BOLGE_DISI"]
        local_scale_contexts = []
        local_dimension_cluster_count = 0
        local_dimension_cluster_handles = []
        for scale_context in global_dimension_scale_contexts:
            dimensions_in_context = [
                item for item in scale_context.get("dimensions", ())
                if (item.get("wcs_extent_raw") is not None
                    and _region_relation(item["wcs_extent_raw"], local_box) != "BOLGE_DISI")
            ]
            if not dimensions_in_context:
                continue
            local_dimension_handles = {item.get("handle") for item in dimensions_in_context}
            clusters = [
                cluster for cluster in scale_context.get("spatial_dimension_clusters", ())
                if local_dimension_handles.intersection(cluster.get("source_dimension_handles", ()))
            ]
            local_dimension_cluster_count += len(clusters)
            local_dimension_cluster_handles.extend(
                handle for cluster in clusters
                for handle in cluster.get("source_dimension_handles", ())
            )
            local_scale_contexts.append({
                "dimstyle": scale_context.get("dimstyle"),
                "effective_dimlfac": scale_context.get("effective_dimlfac"),
                "dimension_count": len(dimensions_in_context),
                "display_conflict_count": sum(
                    item.get("display_consistency_status") == "GEOMETRI_DIMLFAC_GORUNEN_OLCU_CELISKILI"
                    for item in dimensions_in_context
                ),
                "display_consistent_count": sum(
                    item.get("display_consistency_status") == "GEOMETRI_DIMLFAC_GORUNEN_OLCU_TUTARLI"
                    for item in dimensions_in_context
                ),
                "display_unresolved_count": sum(
                    item.get("display_consistency_status") == "GORUNEN_OLCU_KARSILASTIRILAMADI"
                    for item in dimensions_in_context
                ),
                "display_consistency_status": (
                    "GEOMETRY_DIMLFAC_DISPLAY_CONFLICT"
                    if any(item.get("display_consistency_status") == "GEOMETRI_DIMLFAC_GORUNEN_OLCU_CELISKILI" for item in dimensions_in_context)
                    else "DISPLAY_VALUES_UNRESOLVED"
                    if any(item.get("display_consistency_status") == "GORUNEN_OLCU_KARSILASTIRILAMADI" for item in dimensions_in_context)
                    else "GEOMETRY_DIMLFAC_DISPLAY_CONSISTENT"
                ),
                "override_count": sum(item.get("dimlfac_source") == "NESNE_OVERRIDE"
                                       for item in dimensions_in_context),
                "wcs_extent_raw": [
                    min(item["wcs_extent_raw"][0] for item in dimensions_in_context),
                    min(item["wcs_extent_raw"][1] for item in dimensions_in_context),
                    max(item["wcs_extent_raw"][2] for item in dimensions_in_context),
                    max(item["wcs_extent_raw"][3] for item in dimensions_in_context),
                ],
                "drawing_context_annotations": [
                    annotation for annotation in scale_context.get("drawing_context_annotations", ())
                    if (local_box[0] <= float(annotation.get("point", [math.inf, math.inf])[0]) <= local_box[2]
                        and local_box[1] <= float(annotation.get("point", [math.inf, math.inf])[1]) <= local_box[3])
                ],
                "dimension_references": [{
                    name: item.get(name) for name in (
                        "handle", "layer", "dimension_type", "dimstyle", "raw_measurement",
                        "definition_points_raw", "effective_dimlfac", "dimlfac_source",
                        "source_text_override", "displayed_text", "displayed_text_source",
                        "displayed_numeric_value", "display_consistency_status",
                    )
                } for item in dimensions_in_context[:200]],
                "dimension_references_truncated": len(dimensions_in_context) > 200,
                "interpretation": "BOLGE_ICI_DXF_OLCEK_IPUCU_FIZIKSEL_KALIBRASYON_DEGIL",
                "mixed_dimlfac_contexts": False,
                "physical_scale_inferred": False,
            })
        types = Counter(item["kind"] for item in group)
        layers = Counter(item["layer"] for item in group)
        handle_values = sorted({item["handle"] for item in group if item["handle"]})
        local_factors = {item.get("effective_dimlfac") for item in local_scale_contexts
                         if item.get("effective_dimlfac") is not None}
        scale_conflict = len(local_factors) > 1
        dimension_display_conflict = any(
            context.get("display_conflict_count", 0) > 0
            for context in local_scale_contexts
        )
        bridge_records = []
        for bridge in bridges:
            if index in bridge.get("candidate_component_ids", ()):
                bridge_records.append({"source_handle": bridge["handle"],
                                       "entity_type": bridge["kind"],
                                       "shared_by_multiple_components": len(bridge["candidate_component_ids"]) > 1})
        plan_annotations = [item for item in ann
                            if item.get("context") in {"KAT_PLANI_NOTU", "YAPI_KALIP_PLANI"}]
        detail_annotations = [item for item in ann
                              if item.get("context") in {"KESIT_VEYA_DETAY", "MERDIVEN",
                                                         "DONATI_DETAYI", "HATIL"}]
        plan_title_is_local = bool(plan_annotations) and all(
            item.get("association") == "NEAREST_GROUP_ONLY" for item in plan_annotations
        )
        labels_are_local = bool(local_labels) and all(
            item.get("association") == "NEAREST_GROUP_ONLY" for item in local_labels
        )
        dimension_count = sum(int(item.get("dimension_count", 0)) for item in local_scale_contexts)
        display_consistent_dimension_count = sum(
            context.get("display_consistent_count", 0) for context in local_scale_contexts
        )
        # Region kind and physical scale are separate decisions. A unique
        # plan title plus local beam/vertical label families can identify a
        # plan region even when its dimensions are unresolved or contradictory;
        # those dimension states continue to block calibration below.
        plan_membership_support = (
            plan_title_is_local and labels_are_local and plan_label_families
            and not detail_evidence
        )
        detail_title_is_local = bool(detail_annotations) and all(
            item.get("association") == "NEAREST_GROUP_ONLY" for item in detail_annotations
        )
        detail_membership_support = (
            detail_title_is_local and not plan_evidence
            and labels_are_local and len(local_labels) >= 2
            and len(types) >= 2
        )
        if plan_membership_support:
            membership_status = "ALGORITHMIC_MAIN_PLAN_MEMBERSHIP_ASSIGNED"
            membership_reasons = ["LOCAL_PLAN_HEADING", "MULTIPLE_BEAM_AND_VERTICAL_LABELS",
                                  "HETEROGENEOUS_SOURCE_GEOMETRY",
                                  "REGIONAL_SCALE_EVALUATED_SEPARATELY"]
            membership_type = "MAIN_PLAN"
        elif detail_membership_support:
            membership_status = "ALGORITHMIC_DETAIL_MEMBERSHIP_ASSIGNED"
            membership_reasons = ["LOCAL_DETAIL_HEADING", "LOCAL_STRUCTURAL_LABELS",
                                  "MULTIPLE_SOURCE_ENTITY_TYPES",
                                  "REGIONAL_SCALE_EVALUATED_SEPARATELY"]
            membership_type = kind
        else:
            membership_status = (
                "CONFLICTING_EVIDENCE_UNASSIGNED" if plan_evidence and detail_evidence
                else "INSUFFICIENT_CORROBORATING_EVIDENCE"
            )
            membership_reasons = (
                ["PLAN_AND_DETAIL_EVIDENCE_CONFLICT"] if plan_evidence and detail_evidence
                else ["REQUIRES_MORE_INDEPENDENT_LOCAL_EVIDENCE"]
            )
            membership_type = None
        proposals.append({
            "proposal_id": f"spatial-{index + 1:03d}",
            "coarse_parent_group_id": component["parent_id"],
            "corridor_child_index": component["child_index"],
            "corridor_sibling_count": component["sibling_count"],
            "parent_wcs_extent_raw": component["parent_box"],
            "hierarchy_is_review_only": True,
            "wcs_extent_raw": local_box,
            "suggested_context": kind,
            "context_evidence": ann,
            "structural_label_evidence": local_labels[:max_handles],
            "structural_label_count": len(local_labels),
            "structural_label_family_counts": dict(label_families),
            "structural_label_evidence_is_region_membership": False,
            "region_type_hypotheses": {
                "main_plan_candidate": {
                    "score": (int(plan_heading) + int(label_families["BEAM"] >= 2)
                              + int(label_families["VERTICAL"] >= 2)),
                    "support": ((["PLAN_HEADING"] if plan_heading else [])
                                + [name for name, count in label_families.items() if count >= 2]),
                },
                "detail_or_section_candidate": {
                    "score": int(bool(detail_contexts)),
                    "support": detail_contexts,
                },
                "classification_status": (
                    "CONFLICTING_PLAN_AND_DETAIL_EVIDENCE"
                    if plan_evidence and detail_evidence else
                    "PLAN_CANDIDATE_ONLY" if plan_evidence else
                    "DETAIL_OR_SECTION_CANDIDATE_ONLY" if detail_evidence else
                    "INSUFFICIENT_CONTEXT_EVIDENCE"
                ),
                "classification_reason": (
                    _m("Plan başlığı/taşıyıcı etiket aileleri ile kesit/detay başlığı aynı mekânsal bileşende; otomatik üyelik güvenli değil")
                    if plan_evidence and detail_evidence else
                    _m("Plan başlığı veya iki yapısal etiket ailesi yalnız öneri düzeyinde plan kanıtı sağlıyor")
                    if plan_evidence else
                    _m("Kesit/detay bağlam yazısı var; plan üyeliği ve eleman tekrar ilişkisi doğrulanmadı")
                    if detail_evidence else
                    _m("Bölge türü için yeterli bağımsız bağlam kanıtı yok")
                ),
                "membership_verified": False,
                "physical_scale_inferred": False,
            },
            "algorithmic_membership": {
                "status": membership_status,
                "region_type": membership_type,
                "source_geometry_handles": handle_values,
                "supporting_context_handles": sorted({
                    item.get("handle", "") for item in (*ann, *local_labels)
                    if item.get("handle")
                }),
                "supporting_dimension_handles": sorted({
                    ref.get("handle", "")
                    for context in local_scale_contexts
                    for ref in context.get("dimension_references", ())
                    if ref.get("handle")
                }),
                "evidence": membership_reasons,
                "is_human_verified": False,
                "changes_analysis_membership": False,
                "physical_scale_inferred": False,
            },
            "source_entity_count": len(group),
            "source_entity_type_counts": dict(sorted(types.items())),
            "source_layer_counts": dict(sorted(layers.items(), key=lambda pair: pair[0].casefold())),
            "source_handles_sample": handle_values[:max_handles],
            "source_handles": handle_values,
            "source_handle_count": len(handle_values),
            "source_handles_truncated": len(handle_values) > max_handles,
            "manual_review": {
                "autocad_zoom_window_command": (
                    "(command \"_.ZOOM\" \"_W\" "
                    f"\"{local_box[0]:.12g},{local_box[1]:.12g}\" "
                    f"\"{local_box[2]:.12g},{local_box[3]:.12g}\")"
                ),
                "autocad_select_sample_command": _selection_command(handle_values[:max_handles]),
                "selected_handle_count": min(len(handle_values), max_handles),
                "selection_is_sample_only": len(handle_values) > max_handles,
                "source_drawing_modified": False,
            },
            "dimensions_intersecting_expanded_extent": len(local_dims),
            "dimension_styles": dict(Counter(item["dimstyle"] for item in local_dims)),
            "local_dimension_scale_hypotheses": local_scale_contexts,
            "local_dimension_scale_conflict": scale_conflict,
            "local_dimension_display_conflict": dimension_display_conflict,
            "regional_calibration_status": (
                "CONFLICTING_LOCAL_DIMLFAC_REQUIRES_SUBREGION_OR_USER_SELECTION"
                if scale_conflict else
                "CONFLICTING_DIMENSION_GEOMETRY_DIMLFAC_AND_DISPLAY_REQUIRES_REVIEW"
                if dimension_display_conflict else
                "MULTIPLE_SPATIAL_DIMENSION_CLUSTERS_REQUIRE_LOCAL_ASSOCIATION"
                if local_dimension_cluster_count > 1 else
                "DXF_HINT_ONLY_NOT_PHYSICAL_CALIBRATION"
                if local_scale_contexts else "NO_LOCAL_DIMENSION_HINT"
            ),
            "local_dimension_cluster_count": local_dimension_cluster_count,
            "local_dimension_cluster_handles": sorted(set(local_dimension_cluster_handles)),
            "local_dimension_clusters_are_physical_calibrations": False,
            "local_scale_is_physical_calibration": False,
            "long_geometry_bridge_observations": bridge_records,
            "spatial_cell_size_raw": cell,
            "corridor_split_is_unverified": True,
            "evidence_strength": "LOW" if not ann or any(
                item["association"] != "NEAREST_GROUP_ONLY" for item in ann
            ) else "MEDIUM",
            "classification_is_suggestion_only": True,
            "region_membership_verified": False,
            "analysis_region_changed": False,
            "physical_scale_inferred": False,
            "algorithm_prediction_is_ground_truth": False,
        })
    # A semantic match cannot decide which drawing owns geometry in an
    # overlapping pair of spatial envelopes. Downgrade both memberships and
    # retain all source handles for explicit region selection.
    for left_index, left in enumerate(proposals):
        lx0, ly0, lx1, ly1 = left["wcs_extent_raw"]
        for right in proposals[left_index + 1:]:
            rx0, ry0, rx1, ry1 = right["wcs_extent_raw"]
            overlap = min(lx1, rx1) > max(lx0, rx0) and min(ly1, ry1) > max(ly0, ry0)
            if not overlap:
                continue
            for proposal in (left, right):
                membership = proposal["algorithmic_membership"]
                if membership["status"].startswith("ALGORITHMIC_"):
                    membership["status"] = "OVERLAPPING_REGION_ENVELOPES_UNASSIGNED"
                    membership["region_type"] = None
                    membership["evidence"] = membership["evidence"] + ["OVERLAPPING_SPATIAL_PROPOSAL"]
    return {
        "status": "SPATIAL_GROUP_PROPOSALS",
        "proposals": proposals,
        "unassigned_context_annotations": unassigned,
        "proposal_count": len(proposals),
        "coarse_parent_groups": [{
            "group_id": f"spatial-parent-{index + 1:03d}",
            "wcs_extent_raw": item["box"],
            "source_entity_count": len(item["items"]),
            "source_handle_count": len({entry["handle"] for entry in item["items"] if entry["handle"]}),
            "source_handles_sample": sorted({entry["handle"] for entry in item["items"] if entry["handle"]})[:max_handles],
            "source_handles_truncated": len({entry["handle"] for entry in item["items"] if entry["handle"]}) > max_handles,
            "child_proposal_ids": [proposal["proposal_id"] for proposal in proposals
                                   if proposal["coarse_parent_group_id"] == f"spatial-parent-{index + 1:03d}"],
            "membership_verified": False,
            "analysis_membership_changed": False,
        } for index, item in enumerate(coarse_groups)],
        "source_modelspace_geometry_count": len(entries),
        "spatial_anchor_count": len(anchors),
        "occupancy_component_count_before_corridor_splits": len(cell_components),
        "long_bridge_observation_count": len(bridges),
        "omitted_component_count": max(0, len(components) - max_regions),
        "spatial_cell_size_raw": cell,
        "spatial_scale_estimator": "MODELSPACE_GEOMETRY_EXTENT_Q90",
        "method": "ADAPTIVE_EXTENT_GRID_WITH_SPARSE_CORRIDOR_SPLITS_AND_SEMANTIC_EVIDENCE",
        "automatic_partition_applied": False,
        "automatic_memberships_created": sum(
            proposal["algorithmic_membership"]["status"].startswith("ALGORITHMIC_")
            for proposal in proposals
        ),
        "algorithmic_membership_does_not_change_analysis": True,
        "analysis_membership_changed": False,
        "physical_scale_inferred": False,
        "limitation": _m("Mekânsal bileşenler yalnız öneridir; kesişen/uzun geometri, yakın başlıksız çizimler ve blok içi üyelik insan veya açık bölge seçimi gerektirebilir."),
    }


def _attach_region_proposal_observations(records, proposal_report):
    """Associate source objects with groups; envelopes alone never assert membership."""
    proposals = (proposal_report or {}).get("proposals", ())
    # handle -> indices of proposals listing it; replaces records x proposals
    # set intersections (G02: 267 324 calls, 21 s). Proposal order is kept.
    proposals_by_handle = {}
    for index, proposal in enumerate(proposals):
        for handle in proposal.get("source_handles", ()):
            proposals_by_handle.setdefault(handle, []).append(index)
    for record in records or ():
        if not isinstance(record, dict):
            continue
        point = _candidate_point(record)
        matches = []
        handles = _source_handles([record])
        if handles:
            indices = set()
            for handle in handles:
                indices.update(proposals_by_handle.get(handle, ()))
            matches = [proposals[index] for index in sorted(indices)]
        if not matches and not handles and point is not None:
            for proposal in proposals:
                x0, y0, x1, y1 = proposal["wcs_extent_raw"]
                if x0 <= point[0] <= x1 and y0 <= point[1] <= y1:
                    matches.append(proposal)
        contexts = sorted({item["suggested_context"] for item in matches})
        memberships = [item.get("algorithmic_membership", {}) for item in matches]
        assigned_memberships = [item for proposal, item in zip(matches, memberships)
                                if str(item.get("status", "")).startswith("ALGORITHMIC_")
                                and (not item.get("member_source_handles")
                                     or handles.intersection(item.get("member_source_handles", ())))]
        record["spatial_region_observation"] = {
            "status": (
                "UNIQUE_SPATIAL_PROPOSAL" if len(matches) == 1 and handles else
                "ENVELOPE_ONLY_UNCERTAIN" if len(matches) == 1 else
                "AMBIGUOUS_OVERLAPPING_PROPOSALS" if matches else
                "OUTSIDE_OR_UNKNOWN"
            ),
            "candidate_region_ids": [item["proposal_id"] for item in matches],
            "suggested_contexts": contexts,
            "evidence_basis": ("SOURCE_HANDLE_INTERSECTION" if handles else
                               "CANDIDATE_CENTER_WITHIN_SPATIAL_ENVELOPE_UNCERTAIN"),
            "region_membership_verified": False,
            "algorithmic_membership_status": (
                assigned_memberships[0].get("status")
                if len(matches) == 1 and len(assigned_memberships) == 1
                else "AMBIGUOUS_OR_UNASSIGNED"
            ),
            "algorithmic_region_type": (
                assigned_memberships[0].get("region_type")
                if len(matches) == 1 and len(assigned_memberships) == 1 else None
            ),
            "element_decision_changed": False,
            "physical_scale_inferred": False,
            "algorithm_prediction_is_ground_truth": False,
        }


def _assign_structural_plan_memberships(proposal_report, report, role_summary,
                                        selected_roles, region):
    """Assign only a source-handle-backed connected plan network to a proposal.

    Dense drawing sheets can make nearest-text-to-component assignment
    ambiguous. Here labels are first linked by the element analyzers, then
    beam/vertical source handles form a bipartite contact graph. A source axis
    set or an unambiguous local plan title is required before assigning a main
    plan context. This classifies membership metadata only; it never expands
    the user-selected analysis region, calibrates it, or changes geometry.
    """
    if not proposal_report or not region or not selected_roles:
        return
    explicit = {
        role for role in ("KOLON", "KIRIS")
        if selected_roles.get(role)
    }
    if explicit != {"KOLON", "KIRIS"}:
        return

    vertical_records = [item for item in (report.dikey_elemanlar or ())
                        if isinstance(item, dict)]
    beam_records = [item for item in (report.kiris_adaylari or ())
                    if isinstance(item, dict) and item.get("guven") == "GEOMETRIK"]
    source_axes = [item for item in (getattr(report, "kaynak_akslar", ()) or ())
                   if isinstance(item, dict)]

    def member_handles(item):
        return _source_handles([item])

    def axis_is_inside(axis, box):
        try:
            coordinate = float(axis["koordinat"])
            start, end = sorted((float(axis["baslangic"]), float(axis["bitis"])))
            if not all(math.isfinite(value) for value in (coordinate, start, end)):
                return False
            if str(axis.get("yon", "")).upper() in {"D", "V", "VERTICAL"}:
                return box[0] <= coordinate <= box[2] and box[1] <= start and end <= box[3]
            if str(axis.get("yon", "")).upper() in {"Y", "H", "HORIZONTAL"}:
                return box[1] <= coordinate <= box[3] and box[0] <= start and end <= box[2]
        except (KeyError, TypeError, ValueError, OverflowError):
            return False
        return False

    for proposal in proposal_report.get("proposals", ()):
        box = proposal.get("wcs_extent_raw")
        if not box or _region_relation(box, region) == "BOLGE_DISI":
            continue
        source = set(proposal.get("source_handles", ()))
        verticals = [(index, item, member_handles(item)) for index, item in enumerate(vertical_records)]
        verticals = [(index, item, handles) for index, item, handles in verticals if handles & source]
        beams = [(index, item, member_handles(item)) for index, item in enumerate(beam_records)]
        beams = [(index, item, handles) for index, item, handles in beams if handles & source]
        labelled_verticals = {
            index for index, item, _ in verticals
            if (item.get("kaynak_semantik_kaniti") or {}).get("etiket")
        }
        labelled_beams = {
            index for index, item, _ in beams
            if (item.get("kanitlar", {}).get("kaynak_etiket") or {}).get("durum") == "KAYNAKTA_ESLESTI"
        }
        if len(labelled_verticals) < 3 or len(labelled_beams) < 3:
            continue

        # Build the connected bipartite graph from actual outline-contact
        # records. A center-point or nearest-label association is insufficient.
        beam_by_handles = {index: handles for index, _, handles in beams}
        vertical_beam_edges = set()
        for vertical_index, item, _ in verticals:
            for contact in item.get("tasiyici_baglanti_kanitlari", ()):
                contact_handles = set(str(value) for value in contact.get("kaynak_handleleri", ()) if value)
                if not contact_handles:
                    continue
                for beam_index, beam_handles in beam_by_handles.items():
                    if contact_handles & beam_handles:
                        vertical_beam_edges.add((vertical_index, beam_index))
        adjacency = defaultdict(set)
        for vertical_index, beam_index in vertical_beam_edges:
            adjacency[("V", vertical_index)].add(("B", beam_index))
            adjacency[("B", beam_index)].add(("V", vertical_index))
        largest = set()
        visited = set()
        for node in adjacency:
            if node in visited:
                continue
            component = set()
            stack = [node]
            while stack:
                current = stack.pop()
                if current in component:
                    continue
                component.add(current)
                visited.add(current)
                stack.extend(adjacency[current] - component)
            if len(component) > len(largest):
                largest = component
        connected_verticals = {index for kind, index in largest if kind == "V"}
        connected_beams = {index for kind, index in largest if kind == "B"}
        connected_labels_v = connected_verticals & labelled_verticals
        connected_labels_b = connected_beams & labelled_beams
        if len(connected_labels_v) < 3 or len(connected_labels_b) < 3:
            continue

        axes = [axis for axis in source_axes if axis_is_inside(axis, box)]
        plan_titles = [item for item in proposal.get("context_evidence", ())
                       if item.get("context") in {"KAT_PLANI_NOTU", "YAPI_KALIP_PLANI"}
                       and item.get("association") == "NEAREST_GROUP_ONLY"]
        detail_titles = [item for item in proposal.get("context_evidence", ())
                         if item.get("context") in {"KESIT_VEYA_DETAY", "MERDIVEN",
                                                     "DONATI_DETAYI", "HATIL"}
                         and item.get("association") == "NEAREST_GROUP_ONLY"]
        if detail_titles and not plan_titles:
            continue
        if len(axes) < 2 and not plan_titles:
            continue

        selected_geometry_handles = set()
        for index, item, handles in verticals:
            if index in connected_labels_v:
                selected_geometry_handles.update(handles)
        for index, item, handles in beams:
            if index in connected_labels_b:
                selected_geometry_handles.update(handles)
        support_handles = set()
        for index, item, _ in verticals:
            if index in connected_labels_v:
                evidence = item.get("kaynak_semantik_kaniti") or {}
                if evidence.get("etiket_handle"):
                    support_handles.add(str(evidence["etiket_handle"]))
        for index, item, _ in beams:
            if index in connected_labels_b:
                label = item.get("kanitlar", {}).get("kaynak_etiket", {})
                if label.get("kaynak_handle"):
                    support_handles.add(str(label["kaynak_handle"]))
        axis_handles = {str(handle) for axis in axes
                        for handle in axis.get("kaynak_handlelar", ()) if handle}
        support_handles.update(axis_handles)
        proposal["algorithmic_membership"] = {
            "status": "ALGORITHMIC_MAIN_PLAN_MEMBERSHIP_ASSIGNED",
            "region_type": "MAIN_PLAN",
            "source_geometry_handles": sorted(source),
            "member_source_handles": sorted(selected_geometry_handles),
            "supporting_context_handles": sorted(support_handles),
            "supporting_dimension_handles": [],
            "evidence": [
                "EXPLICIT_COLUMN_AND_BEAM_ROLE_SELECTION",
                "UNIQUE_PLAN_LABELS_LINKED_TO_SOURCE_GEOMETRY",
                "CONNECTED_BEAM_TO_VERTICAL_OUTLINE_GRAPH",
                "SOURCE_AXIS_REFERENCES_OR_LOCAL_PLAN_HEADING",
            ],
            "evidence_counts": {
                "connected_labelled_verticals": len(connected_labels_v),
                "connected_labelled_beams": len(connected_labels_b),
                "source_axis_references": len(axes),
                "connected_source_pairs": len(vertical_beam_edges),
            },
            "is_human_verified": False,
            "changes_analysis_membership": False,
            "physical_scale_inferred": False,
            "algorithm_prediction_is_ground_truth": False,
        }
        proposal["suggested_context"] = "MAIN_PLAN"

    proposal_report["automatic_memberships_created"] = sum(
        str(proposal.get("algorithmic_membership", {}).get("status", "")).startswith("ALGORITHMIC_")
        for proposal in proposal_report.get("proposals", ())
    )


_BOLGE_ONERI_ONBELLEGI = {}


def _onbellekli_bolge_onerileri(doc):
    """``_drawing_region_proposals`` once per unchanged source document.

    The proposals describe the whole modelspace and do not depend on the
    analysed region or report, yet the GUI's clean and axis passes each
    rebuilt them (G02 plan: about half of the axis pass). The key holds the
    document identity and its entity counts, so an added or deleted entity
    recomputes; callers get a deep copy and cannot alter the cached value.
    """
    import copy
    import weakref

    from pafta.onbellek import _SALT_OKUNUR, belge_kalici_sonuc
    if getattr(doc, _SALT_OKUNUR, False):
        # Kept on the read-only document between analyses (pafta.onbellek).
        return belge_kalici_sonuc(doc, "profil.bolge_oneri", _drawing_region_proposals)
    try:
        key = (id(doc), len(doc.entitydb), len(doc.modelspace()))
    except (AttributeError, TypeError):
        return _drawing_region_proposals(doc)
    cached = yuva("profil.bolge_oneri", _BOLGE_ONERI_ONBELLEGI)
    ref = cached.get("ref")
    if cached.get("key") == key and ref is not None and ref() is doc:
        return copy.deepcopy(cached["value"])
    value = _drawing_region_proposals(doc)
    cached.clear()
    try:
        cached.update(key=key, ref=weakref.ref(doc), value=value)
    except TypeError:
        return value
    return copy.deepcopy(value)


def build_region_profile(doc, region, report, selected_roles=None, *, record_limit=3000):
    """Summarize selected-layer geometry visible in the source and consumed by analysis.

    A displayed entity absent from a result is recorded as a review candidate,
    never silently promoted to an element. Region-excluded entities are kept
    separate from in-region misses. Explicit user role selections are reported
    as classification context, not as a physical truth label.
    """
    geo = kaynak_geometrisi(doc)
    selected_roles = {str(key).upper(): value for key, value in (selected_roles or {}).items()}
    role_layers = {
        "KOLON": list(report.katmanlar.get("KOLON", ()) or ()),
        "KIRIS": list(report.katmanlar.get("KIRIS", ()) or ()),
        "PERDE": list(report.katmanlar.get("PERDE", ()) or ()),
        "AKS": list(report.katmanlar.get("AKS", ()) or ()),
    }
    _attach_role_selection_evidence(doc, report, selected_roles)
    result_records = {
        "KOLON": list(report.dikey_elemanlar or ()) + list(report.geometrik_perde_adaylari or ()),
        "PERDE": list(report.geometrik_perde_adaylari or ()),
        "KIRIS": list(report.kiris_adaylari or ()),
        "AKS": list(getattr(report, "kaynak_akslar", ()) or ())
        + list(report.kaynak_aks_adaylari or ()),
    }
    recognized = {role: _source_handles(records) for role, records in result_records.items()}
    by_role_layer = defaultdict(Counter)
    outside_role_layer = defaultdict(Counter)
    role_handles_in_region = defaultdict(set)
    unmatched = []
    boundary_crossing = []
    outside_samples = []
    unselected_role_counts = defaultdict(Counter)
    unselected_role_samples = []
    hatches = []
    text_patterns = Counter()
    context_counts = Counter()
    context_annotations = []
    renderable_geometry_count = 0
    in_region_geometry_count = 0
    renderer_unresolved_insert_count = 0
    trace_records = (getattr(report, "bolge_nesneleri", None) or {}).get("izlenebilirlik", ())
    trace_by_handle = {}
    for trace in trace_records:
        handle = str(trace.get("kaynak_handle") or "")
        if handle:
            trace_by_handle.setdefault(handle, trace)
    context_layer_names = sorted({
        str(layer) for role in ("KOLON", "AKS")
        for layer in role_layers.get(role, ())
    })
    section_markers = section_direction_marker_evidence(
        doc, region, context_layer_names
    ) if context_layer_names else []
    contextual_exclusions = {}
    for finding in getattr(report, "bulgular", ()) or ():
        code = str(getattr(finding, "kod", ""))
        detail = getattr(finding, "detay", None) or {}
        if code == "KOLON_DONATI_DETAYI_BELIRSIZ":
            handles = detail.get("circle_handles", ())
            category = "DONATI_KESITI_BAGLAMINDA_KOLON_SAYILMADI"
        elif code in {"KIRIS_KAPALI_AKS_SEMBOLU", "KIRIS_TEKRAR_EDEN_ACIK_CEVRIM_BELIRSIZ"}:
            handles = detail.get("kaynak_handleleri", detail.get("cevrim_handleleri", ()))
            category = "AKS_SEMBOLU_VEYA_TEKRARLAYAN_CIZIM_TOPOLOJISI"
        else:
            handles = ()
            category = ""
        for value in handles:
            contextual_exclusions.setdefault(str(value), []).append({
                "finding_code": code,
                "category": category,
                "finding_handle": str(getattr(finding, "handle", "") or ""),
            })
    for marker in section_markers:
        for value in marker["source_handles"]:
            contextual_exclusions.setdefault(str(value), []).append({
                "finding_code": marker["status"],
                "category": "KESIT_YONU_SEMBOLU_ADAYI",
                "finding_handle": marker["label_handle"],
            })
    selected_by_role = {
        role: {str(name).casefold() for name in names}
        for role, names in role_layers.items()
    }

    for entity, layer, handle, insert_chain, occurrence_kind, occurrence_extra in _entity_occurrences(doc):
        typ = entity.dxftype()
        if occurrence_kind == "INSERT_CONTAINER":
            renderer_unresolved_insert_count += 1
            continue
        raw_text = _entity_text(entity)
        if raw_text:
            normalized = normalize_source_text(raw_text)
            context = source_text_context(raw_text)
            if context:
                context_counts[context] += 1
                if region is None or _region_relation(_extent(entity, geo), region) != "BOLGE_DISI":
                    annotation = _context_annotation_record(
                        entity, layer, handle, insert_chain, context, raw_text
                    )
                    if annotation is not None:
                        context_annotations.append(annotation)
            if re.fullmatch(r"[A-ZÇĞİÖŞÜ]{1,4}\s*\d{1,5}", normalized):
                prefix = re.match(r"[A-ZÇĞİÖŞÜ]+", normalized)
                if prefix:
                    text_patterns[f"ETIKET:{prefix.group(0)}"] += 1
            if re.fullmatch(r"\(?\s*\d+(?:[.,]\d+)?\s*[/xX×]\s*\d+(?:[.,]\d+)?\s*\)?", normalized):
                text_patterns["KESIT_NOTU"] += 1
        if typ not in _GEOMETRY_TYPES:
            continue
        renderable_geometry_count += 1
        extent = _extent(entity, geo)
        relation = _region_relation(extent, region)
        if relation in ("TAM_ICERIDE", "BOLGE_SINIRINI_KESIYOR", "BOLGE_YOK"):
            in_region_geometry_count += 1
        if relation != "BOLGE_DISI":
            entity_invisible = bool(entity.dxf.get("invisible", 0))
            matching_roles = [
                role for role, layers in selected_by_role.items()
                if layer.casefold() in layers
            ]
            if not matching_roles:
                unselected_role_counts[layer][typ] += 1
                if len(unselected_role_samples) < min(record_limit, 1000):
                    unselected_role_samples.append({
                        "source_handle": handle,
                        "entity_type": typ,
                        "source_layer": layer,
                        "region_relation": relation,
                        "wcs_extent_raw": list(extent) if extent else None,
                        "wcs_geometry_raw": _simple_source_geometry(entity),
                        "insert_chain": list(insert_chain), **occurrence_extra,
                        "saved_layer_state": _saved_layer_state(doc, layer),
                        "entity_invisible_flag": entity_invisible,
                        "source_is_gui_render_input": True,
                        "analysis_stage": "ANALIZ_KATMAN_ROLUNE_SECILMEDI",
                        "analysis_role": None,
                        "review_status": "INCELENMEDI",
                        "algorithm_prediction_is_ground_truth": False,
                    })
        if typ == "HATCH" and relation != "BOLGE_DISI":
            hatches.append({
                "source_handle": handle, "layer": layer, "wcs_extent_raw": list(extent) if extent else None,
                **_hatch_fact(entity),
            })
        for role, layers in role_layers.items():
            if layer.casefold() not in selected_by_role[role]:
                continue
            if relation == "BOLGE_DISI":
                outside_role_layer[(role, layer)][typ] += 1
                if handle and len(outside_samples) < 100:
                    outside_samples.append({
                        "role": role, "source_handle": handle, "entity_type": typ,
                        "source_layer": layer, "wcs_extent_raw": list(extent) if extent else None,
                        "insert_chain": list(insert_chain), **occurrence_extra,
                        "reason": "FULLY_OUTSIDE_SELECTED_ANALYSIS_REGION",
                    })
                # A source object elsewhere in the drawing is not a missed
                # member in this analysis region. Retain only aggregate counts
                # and bounded examples; don't flood the human review queue.
                continue
            else:
                by_role_layer[(role, layer)][typ] += 1
                if handle:
                    role_handles_in_region[role].add(handle)
            if occurrence_kind == "BLOCK_CHILD_ID_UNRESOLVED":
                if len(unmatched) < record_limit:
                    unmatched.append({
                        "role": role, "source_handle": "", "entity_type": typ,
                        "source_layer": layer, "region_relation": relation,
                        "render_scope": "GUI_BLOK_ICI_GECICI_GEOMETRI_KAYNAGI_ESLESTIRILEMEDI",
                        "analysis_scope": "KAYNAK_KIMLIGI_ESLESMEDI",
                        "stage_hypothesis": "BLOK_ICI_KAYNAK_KIMLIGI_ESLESTIRILEMEDI",
                        "wcs_extent_raw": list(extent) if extent else None,
                        "wcs_geometry_raw": None,
                        "insert_chain": list(insert_chain), **occurrence_extra,
                        "review_status": "INCELENMEDI",
                        "algorithm_prediction_is_ground_truth": False,
                    })
                continue
            if not handle or handle in recognized[role]:
                continue
            if len(unmatched) < record_limit:
                supported = typ in _SUPPORTED_ROLE_TYPES[role]
                trace = trace_by_handle.get(handle)
                saved_state = _saved_layer_state(doc, layer)
                entity_invisible = bool(entity.dxf.get("invisible", 0))
                source_context = contextual_exclusions.get(handle, [])
                if relation == "BOLGE_SINIRINI_KESIYOR":
                    reason = "TAM_ICERME_BOLGE_FILTRESI"
                elif source_context:
                    reason = source_context[0]["category"]
                elif trace and trace.get("neden") != "alindi":
                    reason = trace.get("neden")
                elif occurrence_kind == "BLOCK_CHILD":
                    reason = "INSERT_ICI_GEOMETRI_ANALIZ_DOKUMANINDA_KORUNMUS_FAKAT_ADAYLA_ESLESMEMIS"
                elif entity_invisible:
                    reason = "KAYNAK_ENTITY_INVISIBLE_FLAG"
                elif not supported:
                    reason = "SECILI_ROLDE_DESTEKLENMEYEN_ENTITY_TURU"
                elif typ == "HATCH" and role == "KIRIS":
                    reason = "KIRIS_HATCH_SINIRI_INCELEMEDE_KORUNDU"
                else:
                    reason = "GEOMETRI_BIRLESTIRME_VEYA_ROL_ICI_SINIFLANDIRMA_ASAMASINDA_ESLESMEDI"
                unmatched.append({
                    "role": role, "source_handle": handle, "entity_type": typ,
                    "source_layer": layer, "region_relation": relation,
                    "render_scope": "GUI_KAYNAK_GEOMETRI_GIRDILERINDE",
                    "analysis_scope": ("DESTEKLENIYOR" if supported else
                                       "YALNIZ_INCELEME" if typ in _REVIEW_ONLY_ROLE_TYPES.get(role, set()) else
                                       "DESTEKLENMIYOR"),
                    "stage_hypothesis": reason,
                    "wcs_extent_raw": list(extent) if extent else None,
                    "wcs_geometry_raw": _simple_source_geometry(entity),
                    "insert_chain": list(insert_chain), **occurrence_extra,
                    "saved_layer_state": saved_state,
                    "entity_invisible_flag": entity_invisible,
                    "contextual_source_findings": source_context,
                    "review_status": "INCELENMEDI",
                    "algorithm_prediction_is_ground_truth": False,
                })
                if relation == "BOLGE_SINIRINI_KESIYOR" and len(boundary_crossing) < record_limit:
                    boundary_crossing.append({
                        "role": role, "source_handle": handle, "entity_type": typ,
                        "source_layer": layer, "wcs_extent_raw": list(extent) if extent else None,
                        "source_geometry_raw": _simple_source_geometry(entity),
                        "stage": "BOLGE_TAM_ICERME_POLITIKASI",
                        "source_handle_is_render_input": True,
                        "analysis_entity_imported": False,
                        "review_status": "INCELENMEDI",
                    })

    role_summary = {}
    for role in role_layers:
        unmatched_count = sum(1 for item in unmatched if item.get("role") == role)
        stage_counts = Counter(item.get("stage_hypothesis") for item in unmatched
                               if item.get("role") == role)
        recognized_in_region = role_handles_in_region[role] & recognized[role]
        role_summary[role] = {
            "selected_layers": role_layers[role],
            "selection_source": "KULLANICI_SECIMI" if role in selected_roles else "OTOMATIK_KATMAN_TANIMA",
            "selection_is_supporting_context_not_physical_truth": True,
            "entity_type_counts_by_layer": {
                layer: dict(counts) for (item_role, layer), counts in sorted(by_role_layer.items())
                if item_role == role
            },
            "recognized_source_handle_count": len(recognized[role]),
            "source_handle_count_intersecting_region": len(role_handles_in_region[role]),
            "source_handles_matched_to_analysis_records_in_region": len(recognized_in_region),
            "source_geometry_review_count_in_region": unmatched_count,
            "source_geometry_review_stage_counts": dict(stage_counts),
        }

    verticals = list(report.dikey_elemanlar or ())
    compound = list(report.geometrik_perde_adaylari or ())
    candidate_contexts = {
        "vertical_candidates": _attach_context_proximity(verticals + compound, context_annotations),
        "beam_candidates": _attach_context_proximity(report.kiris_adaylari or (), context_annotations),
        "source_axes": _attach_context_proximity(
            list(getattr(report, "kaynak_akslar", ()) or ())
            + list(report.kaynak_aks_adaylari or ()), context_annotations
        ),
    }
    context_types = sorted({item["context_hint"] for item in context_annotations})
    plan_contexts = {"KAT_PLANI_NOTU", "YAPI_KALIP_PLANI"} & set(context_types)
    secondary_contexts = {
        "MERDIVEN", "DONATI_DETAYI", "KESIT_VEYA_DETAY", "HATIL"
    } & set(context_types)
    mixed_context = bool(plan_contexts and secondary_contexts)
    secondary_context_present = bool(secondary_contexts)
    region_proposals = _onbellekli_bolge_onerileri(doc)
    _assign_structural_plan_memberships(
        region_proposals, report, role_summary, selected_roles, region
    )
    context_records = (
        list(report.dikey_elemanlar or ())
        + list(report.geometrik_perde_adaylari or ())
        + list(report.kiris_adaylari or ())
        + list(getattr(report, "kaynak_akslar", ()) or ())
        + list(report.kaynak_aks_adaylari or ())
        + list(report.tahmini_akslar or ())
    )
    _attach_region_proposal_observations(context_records, region_proposals)
    profile = {
        "schema": "sca.region_profile.v1",
        "region_wcs_raw": list(region) if region is not None else None,
        "classification": "SOURCE_GEOMETRY_OBSERVATION_NOT_GROUND_TRUTH",
        "gui_source_input_entity_occurrences": renderable_geometry_count,
        "geometry_intersecting_or_inside_region": in_region_geometry_count,
        "gui_visibility_and_analysis_role_selection_are_separate": True,
        "gui_visibility_note": _m("GUI kaynak görünürlüğü katman görünürlüğü ayarından; analiz girdisi ayrı rol seçimi ve WCS bölge politikasından belirlenir."),
        "insert_container_count": renderer_unresolved_insert_count,
        "role_coverage": role_summary,
        "out_of_region_role_entity_type_counts": {
            f"{role}:{layer}": dict(counts)
            for (role, layer), counts in sorted(outside_role_layer.items())
        },
        "out_of_region_source_samples": outside_samples,
        "in_region_source_not_selected_for_analysis": {
            "entity_type_counts_by_layer": {
                layer: dict(counts)
                for layer, counts in sorted(unselected_role_counts.items(), key=lambda item: item[0].casefold())
            },
            "records": unselected_role_samples,
            "records_truncated": sum(sum(counts.values()) for counts in unselected_role_counts.values()) > len(unselected_role_samples),
            "interpretation": "KAYNAK_GORUNTU_GIRDISI_OLABILIR_FAKAT_HICBIR_ANALIZ_ROLUNE_SECILMEMIS; BU FIZIKSEL_TUR KARARI DEGILDIR",
        },
        "boundary_crossing_role_review_queue": boundary_crossing,
        "hatch_observations": hatches[:record_limit],
        "hatch_pattern_counts": dict(Counter(item.get("pattern_name", "") for item in hatches)),
        "source_annotation_context_counts": dict(context_counts),
        "source_drawing_context_annotations": context_annotations,
        "section_direction_marker_candidates": section_markers,
        "section_direction_marker_candidate_count": len(section_markers),
        "source_context_types_in_selected_region": context_types,
        "selected_region_contains_plan_and_secondary_context_hints": mixed_context,
        "candidate_context_proximity_summary": candidate_contexts,
        "context_proximity_is_not_region_membership": True,
        "automatic_plan_detail_partition_applied": False,
        "automatic_drawing_region_proposals": region_proposals,
        "mixed_context_policy": (
            _m("Bağlam başlıkları bölgesel profil ve mekânsal bölge önerilerinde kanıt olarak raporlanır."
            " Yakınlık tek başına üyelik veya eleman türü değildir; motor bölgeyi otomatik daraltmaz.")
        ),
        "source_label_and_section_note_patterns": dict(text_patterns),
        "vertical_geometry_representation_counts": dict(Counter(item.get("geometri_turu", "COMPOUND_CANDIDATE") for item in verticals + compound)),
        "beam_label_prefix_counts": dict(Counter(
            re.match(r"K(?:Z)?", str(item.get("etiket", "")).upper()).group(0)
            for item in report.kiris_adaylari or ()
            if re.match(r"K(?:Z)?", str(item.get("etiket", "")).upper())
        )),
        "unmatched_source_geometry_review_queue": unmatched,
        "review_queue_truncated": len(unmatched) >= record_limit,
        "user_verified_labels": [],
        "automatic_predictions_marked_verified": False,
    }
    if secondary_context_present:
        report.bulgular.append(Bulgu(
            "BOLGE_KARISIK_CIZIM_BAGLAMI", "UYARI",
            _m("Seçili analiz bölgesinde kesit/detay/merdiven/donatı bağlamı başlığı bulundu. "
            "Bu geometri otomatik olarak ana plan elemanı veya aynı kalibrasyon alanı sayılmadı; "
            "başlık ve WCS bağlamını inceleyip plan ile detayları ayrı analiz edin."),
            detay={
                "region_wcs_raw": list(region) if region is not None else None,
                "context_types": context_types,
                "plan_context_also_present": mixed_context,
                "dimension_scale_context_count": len(getattr(report, "bolgesel_olcek_baglamlari", ()) or ()),
                "automatic_partition_applied": False,
                "physical_scale_inferred": False,
            },
        ))
    report.bolgesel_cizim_profili = profile
    report.manuel_inceleme_kuyrugu = build_manual_review_queue(report)
    return profile


def _selection_command(handles):
    values = list(dict.fromkeys(str(handle) for handle in handles if handle))
    if not values:
        return ""
    expression = '(ssadd (handent "{}"))'.format(values[0])
    for handle in values[1:]:
        expression = '(ssadd (handent "{}") {})'.format(handle, expression)
    return _mf("(sssetfirst nil {0})", expression)


def build_manual_review_queue(report, *, limit=2000):
    """Create a machine-readable review queue with truth fields left empty."""
    import os
    records = []
    drawing = os.path.basename(str(report.dosya_adi or ""))

    def add(kind, handles, wcs, decision, reason, priority):
        if isinstance(handles, str):
            handles = [handles]
        handles = list(dict.fromkeys(str(handle) for handle in handles if handle))
        if len(records) >= limit or not handles:
            return
        records.append({
            "schema": "sca.engineering_review.v1",
            "drawing": drawing,
            "candidate_type": kind,
            "source_handles": handles,
            "wcs_geometry_raw": wcs,
            "algorithm_decision": decision,
            "algorithm_reason": reason,
            "review_priority": priority,
            "review_status": "INCELENMEDI",
            "human_verified_member_type": None,
            "human_engineering_note": None,
            "reviewer": None,
            "review_date": None,
            "algorithm_prediction_is_ground_truth": False,
            "autocad_selection_command": _selection_command(handles),
        })

    for item in report.dikey_elemanlar or ():
        carrier = item.get("dikey_tasiyici_kaniti") or {}
        if item.get("sinif") in ("BELIRSIZ", "SINIRDA_BELIRSIZ") or carrier.get("guven") != "YUKSEK_PAFTA_ICI_TASIYICI_KANITI":
            add("DUSEY_ELEMAN_ADAYI", item.get("kaynak_handleleri") or [item.get("kaynak_handle") or item.get("handle")],
                item.get("geometri_noktalari") or item.get("merkez"), item.get("sinif"),
                item.get("gerekce", "Sınıflandırma veya taşıyıcı kanıtı insan incelemesi gerektiriyor"), "YUKSEK")
    for item in report.geometrik_perde_adaylari or ():
        carrier = item.get("dikey_tasiyici_kaniti") or {}
        if carrier.get("guven") != "YUKSEK_PAFTA_ICI_TASIYICI_KANITI":
            add("BILESIK_DUSEY_GEOMETRI_ADAYI", item.get("kaynak_handleleri") or [item.get("kaynak_handle")],
                item.get("koseler"), item.get("sinif", "FIZIKSEL_TUR_BELIRSIZ"),
                item.get("gerekce", "Bileşik kontur düşey taşıyıcı adayı; fiziksel tür açık"), "YUKSEK")
    for item in report.kiris_adaylari or ():
        evidence = item.get("kanitlar", {}).get("geometri", {})
        if evidence.get("durum") != "GEOMETRIK_CIFT" or item.get("guven") in ("BELIRSIZ", "DUSUK"):
            add("KIRIS_GEOMETRI_ADAYI", item.get("kaynak_handle", ()) or item.get("kaynak_handleleri", ()), item.get("geometri"),
                evidence.get("durum", item.get("guven", "BELIRSIZ")),
                item.get("gerekce") or evidence.get("gerekce", "Kiriş geometrisi veya etiketi belirsiz"), "NORMAL")
    for item in report.bolgesel_cizim_profili.get("unmatched_source_geometry_review_queue", ()) if report.bolgesel_cizim_profili else ():
        if item.get("region_relation") == "BOLGE_SINIRINI_KESIYOR":
            continue
        add(item.get("role", "KAYNAK_GEOMETRI"), [item.get("source_handle")],
            item.get("wcs_geometry_raw") or item.get("wcs_extent_raw"),
            item.get("stage_hypothesis"), item.get("stage_hypothesis", "Seçili roldeki kaynak geometri analiz kaydıyla eşleşmedi"),
            "YUKSEK")
    for item in report.bolgesel_cizim_profili.get("boundary_crossing_role_review_queue", ()) if report.bolgesel_cizim_profili else ():
        add(item.get("role", "KAYNAK_GEOMETRI"), [item.get("source_handle")],
            item.get("source_geometry_raw") or item.get("wcs_extent_raw"),
            item.get("stage"), _m("Nesne analiz penceresini kesiyor; tam içerme politikası nedeniyle kaynak geometrisi analize kopyalanmadı."),
            "NORMAL")
    return {
        "schema": "sca.manual_reference_dataset.v1",
        "drawing": drawing,
        "analysis_region_wcs_raw": list(report.analiz_bolgesi) if report.analiz_bolgesi else None,
        "records": records,
        "human_reference_records": 0,
        "automatic_predictions_marked_verified": False,
        "note": _m("Boş insan doğrulama alanları yalnız proje sahibinin incelemesinden sonra doldurulabilir."),
        "truncated": len(records) >= limit,
    }


def _point_on_segment(point, a, b, eps):
    cross = (point[0]-a[0])*(b[1]-a[1]) - (point[1]-a[1])*(b[0]-a[0])
    if abs(cross) > eps:
        return False
    return (min(a[0], b[0])-eps <= point[0] <= max(a[0], b[0])+eps and
            min(a[1], b[1])-eps <= point[1] <= max(a[1], b[1])+eps)


def _same_ring(first, second):
    if len(first) != len(second) or len(first) < 3:
        return False
    span = max(1.0, *(abs(value) for point in first + second for value in point[:2]))
    eps = span * 1e-10
    a = [(float(p[0]), float(p[1])) for p in first]
    b = [(float(p[0]), float(p[1])) for p in second]
    for start in range(len(b)):
        for step in (1, -1):
            if all(math.dist(a[i], b[(start + step*i) % len(b)]) <= eps for i in range(len(a))):
                return True
    return False


def _point_in_ring(point, ring):
    x, y = point
    inside = False
    for index, a in enumerate(ring):
        b = ring[(index + 1) % len(ring)]
        if (a[1] > y) != (b[1] > y):
            crossing = a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1])
            if x < crossing:
                inside = not inside
    return inside


def _segments_intersect(a, b, c, d, eps):
    def orient(p, q, r):
        return (q[0]-p[0])*(r[1]-p[1]) - (q[1]-p[1])*(r[0]-p[0])
    o1, o2, o3, o4 = orient(a, b, c), orient(a, b, d), orient(c, d, a), orient(c, d, b)
    if ((o1 > eps and o2 < -eps) or (o1 < -eps and o2 > eps)) and \
       ((o3 > eps and o4 < -eps) or (o3 < -eps and o4 > eps)):
        return True
    return ((abs(o1) <= eps and min(a[0], b[0])-eps <= c[0] <= max(a[0], b[0])+eps
             and min(a[1], b[1])-eps <= c[1] <= max(a[1], b[1])+eps) or
            (abs(o2) <= eps and min(a[0], b[0])-eps <= d[0] <= max(a[0], b[0])+eps
             and min(a[1], b[1])-eps <= d[1] <= max(a[1], b[1])+eps) or
            (abs(o3) <= eps and min(c[0], d[0])-eps <= a[0] <= max(c[0], d[0])+eps
             and min(c[1], d[1])-eps <= a[1] <= max(c[1], d[1])+eps) or
            (abs(o4) <= eps and min(c[0], d[0])-eps <= b[0] <= max(c[0], d[0])+eps
             and min(c[1], d[1])-eps <= b[1] <= max(c[1], d[1])+eps))


_KIRIS_KUTU_ONBELLEGI = [None, None]


def _kiris_kutulari(beam_candidates):
    """Centreline boxes of all beams, built once per candidate list.

    Used only to skip beams that cannot pass the exact box test below; a
    beam that is not a valid finite segment gets an infinite box and is
    left to the exact code path, which skips it as before.
    """
    onbellek = yuva("profil.kiris_kutu", _KIRIS_KUTU_ONBELLEGI, lambda: [None, None])
    if onbellek[0] is beam_candidates:
        return onbellek[1]
    import numpy as np
    beams = list(beam_candidates or ())
    boxes = np.empty((len(beams), 5))
    for index, beam in enumerate(beams):
        try:
            geometry = beam.get("geometri")
            (x0, y0), (x1, y1) = ((float(geometry[0][0]), float(geometry[0][1])),
                                  (float(geometry[1][0]), float(geometry[1][1])))
            width = beam.get("kanitlar", {}).get("kesit_notu", {}).get("geometrik_genislik_ham")
            try:
                half = float(width) / 2
                half = half if math.isfinite(half) and half > 0 else 0.0
            except (TypeError, ValueError, OverflowError):
                half = 0.0
            row = (min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), half)
            boxes[index] = row if all(math.isfinite(v) for v in row) else (-np.inf, -np.inf, np.inf, np.inf, 0.0)
        except _KRITIK_HATALAR:
            raise
        except Exception:  # noqa: BLE001 - anything odd goes to the exact path
            boxes[index] = (-np.inf, -np.inf, np.inf, np.inf, 0.0)
    onbellek[:] = [beam_candidates, (beams, boxes)]
    return beams, boxes


def _beam_polygon_links(polygon, beam_candidates):
    if len(polygon) < 3:
        return []
    links = []
    # Both depend on the polygon only; computed once per polygon instead of
    # once per beam. A centreline farther than the reporting limit from the
    # polygon's bounding box is farther still from the polygon, so its exact
    # distance is not computed (G02 profile §38).
    coordinate_scale = max(1.0, *(abs(float(value)) for point in polygon for value in point[:2]))
    tolerance = temas_sayisal_toleransi(coordinate_scale)
    try:
        xs = [float(point[0]) for point in polygon]
        ys = [float(point[1]) for point in polygon]
        polygon_box = ((min(xs), min(ys), max(xs), max(ys))
                       if all(math.isfinite(value) for value in xs + ys) else None)
    except (TypeError, ValueError, IndexError):
        polygon_box = None
    box_margin = 4 * tolerance + 1e-9 * coordinate_scale
    candidates = beam_candidates or ()
    if polygon_box is not None and candidates:
        # Conservative prefilter: a segment meeting the box expanded by
        # (half width + tolerance + margin) has a bounding box that overlaps
        # it; relative slack covers rounding. The exact test follows.
        import numpy as np
        beams, boxes = _kiris_kutulari(candidates)
        reach = (boxes[:, 4] + tolerance + box_margin) * (1 + 1e-9) + 1e-9 * coordinate_scale
        keep = ((boxes[:, 0] - reach <= polygon_box[2]) & (boxes[:, 2] + reach >= polygon_box[0])
                & (boxes[:, 1] - reach <= polygon_box[3]) & (boxes[:, 3] + reach >= polygon_box[1]))
        candidates = [beams[index] for index in np.flatnonzero(keep)]
    for beam in candidates:
        geometry = beam.get("geometri")
        if not isinstance(geometry, (tuple, list)) or len(geometry) != 2:
            continue
        try:
            a = (float(geometry[0][0]), float(geometry[0][1]))
            b = (float(geometry[1][0]), float(geometry[1][1]))
        except (TypeError, ValueError, IndexError, OverflowError):
            continue
        if not all(math.isfinite(value) for value in (*a, *b)) or a == b:
            continue
        section = beam.get("kanitlar", {}).get("kesit_notu", {})
        try:
            width = float(section.get("geometrik_genislik_ham"))
            half_width = width / 2 if math.isfinite(width) and width > 0 else None
        except (TypeError, ValueError, OverflowError):
            half_width = None
        limit = (half_width or 0.0) + tolerance
        if (polygon_box is not None and math.isfinite(limit)
                and not line_intersects_box((a, b), polygon_box, limit + box_margin)):
            continue
        gap = segment_poligon_mesafesi((a, b), polygon)
        if gap is None:
            continue
        if gap <= tolerance:
            relation = "CENTERLINE_TOUCHES_VERIFIED_CONTOUR"
        elif half_width is not None and gap <= half_width + tolerance:
            relation = "MEASURED_WIDTH_ENVELOPE_NEAR_VERIFIED_CONTOUR"
        else:
            continue
        evidence = beam.get("kanitlar", {}).get("geometri", {})
        links.append({
            "kaynak_handleleri": list(beam.get("kaynak_handle", ()) or ()),
            "etiket": evidence.get("etiket") or beam.get("etiket"),
            "durum": evidence.get("durum", ""),
            "geometri_wcs": [list(a), list(b)],
            "outline_gap_raw": gap,
            "beam_half_width_raw": half_width,
            "relation": relation,
            "physical_support_verified": False,
        })
    return links


def _record_source_ring(doc, item):
    direct = (item.get("geometri_noktalari") or item.get("koseler")
              or item.get("source_contour_wcs_raw") or [])
    if len(direct) >= 3:
        return [(float(point[0]), float(point[1])) for point in direct]
    handles = list(item.get("kaynak_handleleri") or ())
    if item.get("kaynak_handle"):
        handles.insert(0, item["kaynak_handle"])
    if item.get("handle"):
        handles.insert(0, item["handle"])
    entities = []
    seen = set()
    for handle in handles:
        key = str(handle)
        if key in seen:
            continue
        seen.add(key)
        entity = doc.entitydb.get(key) if doc is not None and hasattr(doc, "entitydb") else None
        if entity is not None:
            entities.append(entity)
    if len(entities) == 1 and entities[0].dxftype() in ("LWPOLYLINE", "HATCH"):
        try:
            from pafta.perde import _duz_kapali_noktalari
            points = _duz_kapali_noktalari(entities[0])
            if points and len(points) >= 3:
                return points
        except _KRITIK_HATALAR:
            raise
        except Exception:
            return []
    line_entities = [entity for entity in entities if entity.dxftype() == "LINE"]
    if len(line_entities) >= 4:
        edges = []
        incident = defaultdict(list)
        for entity in line_entities:
            try:
                a = tuple(float(value) for value in entity.dxf.start)
                b = tuple(float(value) for value in entity.dxf.end)
            except (TypeError, ValueError, OverflowError):
                continue
            if len(a) != 3 or len(b) != 3 or a == b or not all(math.isfinite(v) for v in (*a, *b)):
                continue
            edges.append((a, b))
            incident[a].append(len(edges)-1)
            incident[b].append(len(edges)-1)
        nodes = {point for edge in edges for point in edge}
        if len(edges) == len(nodes) and len({point[2] for point in nodes}) == 1 and all(
            len(incident[node]) == 2 for node in nodes
        ):
            start, current = min(nodes), min(nodes)
            result, used = [], set()
            for _ in edges:
                choices = [index for index in incident[current] if index not in used]
                if len(choices) == 2 and not used:
                    choices = [min(choices)]
                if len(choices) != 1:
                    return []
                index = choices[0]
                a, b = edges[index]
                result.append((current[0], current[1]))
                current = b if current == a else a
                used.add(index)
            if current == start and len(used) == len(edges):
                return result
    return []


def link_hatch_and_carrier_evidence(doc, verticals, compound_candidates, beam_candidates,
                                    selected_roles=None):
    """Join exact HATCH boundary provenance to contours and rate carrier evidence separately.

    HATCH style never determines member type. A closed contour, source tag/detail,
    exact matching hatch boundary, and beam topology are independent evidence
    categories. The resulting confidence is about structural-carrier likelihood
    within the drawing, not a physical or code-compliance determination.
    """
    yuva("profil.kiris_kutu", _KIRIS_KUTU_ONBELLEGI, lambda: [None, None])[:] = [None, None]  # beam boxes are rebuilt per call
    selected_roles = selected_roles or {}
    selected_vertical_layers = {
        str(layer).casefold()
        for role in ("KOLON", "PERDE")
        for layer in (selected_roles.get(role) or ())
    }
    hatches = []
    try:
        from pafta.perde import _duz_kapali_noktalari
        for hatch in doc.modelspace().query("HATCH"):
            points = _duz_kapali_noktalari(hatch)
            if points and len(points) >= 3:
                hatches.append((hatch, points))
    except _KRITIK_HATALAR:
        raise
    except Exception as _hata:
        _yutulan_hata("profil.link_hatch_and_carrier_evidence", _hata)
        hatches = []

    candidates = list(verticals or ()) + list(compound_candidates or ())
    hatch_profiles = Counter()
    for item in candidates:
        polygon = _record_source_ring(doc, item)
        if polygon and not item.get("geometri_noktalari") and not item.get("koseler"):
            item["source_contour_wcs_raw"] = [list(point) for point in polygon]
        same = []
        source_handles = {
            str(value) for value in ([item.get("handle"), item.get("kaynak_handle")]
                                     + list(item.get("kaynak_handleleri") or ())) if value
        }
        if polygon:
            for hatch, points in hatches:
                if _same_ring(polygon, points):
                    fact = {"handle": str(hatch.dxf.get("handle", "")),
                            "layer": str(hatch.dxf.get("layer", "0")), **_hatch_fact(hatch),
                            "boundary_match": "EXACT_CYCLIC_OR_REVERSED_VERTEX_MATCH",
                            "physical_type_verified": False}
                    if fact["handle"] in source_handles:
                        fact["relation"] = "SAME_SOURCE_ENTITY_REPRESENTATION"
                    else:
                        fact["relation"] = "INDEPENDENT_SOURCE_ENTITY_SAME_BOUNDARY"
                        same.append(fact)
                        hatch_profiles[(fact["layer"], fact.get("pattern_name", ""),
                                        tuple(fact.get("path_types", ())))] += 1
        if same:
            item["hatch_boundary_evidence"] = same
        elif item.get("geometrik_sekil") or item.get("geometrik_sinif"):
            item.setdefault("hatch_boundary_evidence", [])

        semantic = item.get("kaynak_semantik_kaniti") or {}
        source_label = bool(semantic.get("plan_etiketi") or semantic.get("etiket") or item.get("etiket_adayi"))
        detail = bool(semantic.get("detay_basliklari"))
        connections = item.get("tasiyici_baglanti_kanitlari") or []
        if not connections and polygon:
            connections = _beam_polygon_links(polygon, beam_candidates)
            if connections:
                item["tasiyici_baglanti_kanitlari"] = connections
        geometry_kind = str(item.get("geometrik_sekil") or item.get("geometrik_sinif") or "")
        closed_geometry = bool(polygon) or geometry_kind in {"DIKDORTGEN", "L", "T", "U", "BILESIK"}
        selected_layer = str(item.get("katman", "")).casefold() in selected_vertical_layers
        evidence_categories = {
            "closed_or_resolved_contour": closed_geometry,
            "matching_hatch_boundary": bool(same),
            "local_source_element_label": source_label,
            "matching_detail_heading": detail,
            "beam_connection_candidates": len(connections),
            "user_selected_vertical_layer": selected_layer,
        }
        independent = sum(bool(value) for key, value in evidence_categories.items()
                          if key != "beam_connection_candidates") + (1 if len(connections) else 0)
        points = ((2 if closed_geometry else 0) + (2 if same else 0) + (1 if source_label else 0)
                  + (2 if detail else 0) + min(2, len(connections)) + (1 if selected_layer else 0))
        if points >= 6 and independent >= 3:
            confidence = "YUKSEK_PAFTA_ICI_TASIYICI_KANITI"
        elif points >= 3 and independent >= 2:
            confidence = "ORTA_PAFTA_ICI_TASIYICI_ADAYI"
        else:
            confidence = "DUSUK_VEYA_YETERSIZ_KANIT"
        item["dikey_tasiyici_kaniti"] = {
            "guven": confidence,
            "puan": points,
            "bagimsiz_kanit_kategorisi_sayisi": independent,
            "kanit_kategorileri": evidence_categories,
            "yorum": _m("Bu alan düşey taşıyıcı olma olasılığını kaynak pafta içi kanıtlarla ifade eder; kolon/perde türünü, fiziksel doğrulamayı veya yönetmelik uygunluğunu belirlemez."),
            "algorithm_prediction_is_ground_truth": False,
            "user_verified": False,
        }
    return {
        "matched_hatch_signature_counts": [
            {"layer": layer, "pattern_name": pattern, "path_types": list(path_types), "count": count}
            for (layer, pattern, path_types), count in sorted(hatch_profiles.items())
        ],
        "physical_type_inferred_from_hatch_pattern": False,
        "evidence_model": "CONTOUR_HATCH_LABEL_DETAIL_BEAM_TOPOLOGY_SEPARATE_CATEGORIES",
        "selected_layer_role_is_physical_truth": False,
    }
