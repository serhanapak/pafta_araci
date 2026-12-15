"""Beam pairing: fragments of beam faces merged into rails, rails paired into beams.

Moved out of ``pafta/kiris.py`` unchanged (docs/teknik_denetim_20261206.md
section 83.5, step 7). ``pafta.kiris`` re-exports every name defined here, so
existing callers and the golden record (``tools/kiris_altin_kayit.py``) keep
reading them from there. This module imports nothing from ``pafta.kiris``.
"""
import math
from bisect import bisect_left, bisect_right
from collections import defaultdict
import time

from pafta.hata import AnalizIptalEdildi
from pafta.geometri import genislik_sinirlari, koordinat_buyuklugu
from pafta.dil import _m
from pafta.onbellek import yuva
from pafta import iz as _iz


def _iz_liste(value):
    return value if isinstance(value, (list, tuple)) else (value,)


def _iz_grup(durum, *indexes):
    """Source and analysis handles and end points of merged groups (tracing only)."""
    handles, points = [], []
    for index in indexes:
        group = durum.groups[index]
        for k in group[2]:
            for h in (*_iz_liste(durum.handles[k]), *_iz_liste(durum.analysis_handles[k])):
                if h and h not in handles:
                    handles.append(h)
        points.extend((group[0], group[1]))
    return handles, points


_KAPAK_DIZI_ONBELLEGI: dict = {}


def _kapak_yakini_on_elemesi(lines, cap, margin):
    """Indices of lines that may lie within ``margin`` of a cap point, ascending.

    Speed only (1 058 calls x every support line on G02): numpy distance
    with a 1e-6 relative slack; the caller repeats the exact test.
    """
    import numpy as np

    if not lines:
        return []
    key = id(lines)
    onbellek = yuva("kiris.kapak_dizi", _KAPAK_DIZI_ONBELLEGI)
    cached = onbellek.get(key)
    if cached is None or cached[0] is not lines:
        coords = np.array([(a[0], a[1], b[0], b[1]) for a, b, _h, _l in lines], dtype=float).reshape(-1, 4)
        cached = (lines, coords, ~np.isfinite(coords).all(axis=1))
        onbellek.clear()
        onbellek[key] = cached
    _lines, coords, nonfinite = cached
    ax, ay, bx, by = coords[:, 0], coords[:, 1], coords[:, 2], coords[:, 3]
    vx, vy = bx - ax, by - ay
    length2 = vx * vx + vy * vy
    keep = nonfinite.copy()
    scale = 1.0 + max(abs(c) for point in cap for c in point)
    with np.errstate(invalid="ignore", divide="ignore", over="ignore"):
        for point in cap:
            px, py = point[0] - ax, point[1] - ay
            t = np.where(length2 <= 0, 0.0, np.clip((px * vx + py * vy) / np.where(length2 <= 0, 1.0, length2), 0.0, 1.0))
            keep |= np.hypot(px - t * vx, py - t * vy) <= margin * (1 + 1e-6) + 1e-6 * scale
    return np.flatnonzero(keep).tolist()


class _EslestirmeDurumu:
    """Inputs and shared working state of one _parcalari_ve_ciftleri_bul call.

    The fields after the inputs are filled in by the function in its own
    order; ``groups`` is replaced once, when fragments have been merged.
    """
    __slots__ = (
        # inputs
        "cizgiler", "handles", "ayar", "merkezler", "analysis_handles", "destek_cizgileri",
        "cizgi_katmanlari", "iptal_kontrol", "kaynak_kiris_etiketleri",
        # tolerances, width limits, fragment groups, grid origin
        "groups", "tol", "en_min", "en_max", "origin_x", "origin_y",
        # support line grids and the per-call caches
        "support_endpoint_grid", "support_endpoint_cell", "support_lines_by_handle",
        "support_label_cache", "crossing_width_cache", "parsed_width_labels", "label_index",
        "local_id_cache", "witness_grid_state", "peer_midpoint_grid", "peer_groups_cache",
        "parsed_fragment_labels",
        # pair edges and the endpoint cap index
        "pair_edges", "touching", "contained_section_supported_edges",
        "cap_cell", "cap_grid", "cap_always", "edge_order",
        # speed-only indexes: column centres on a grid, labels parsed with their anchors
        "center_index", "parsed_anchor_labels", "width_indexes",
    )

    def __init__(self, cizgiler, handles, ayar, merkezler, analysis_handles, destek_cizgileri,
                 cizgi_katmanlari, iptal_kontrol, kaynak_kiris_etiketleri):
        self.cizgiler = cizgiler
        self.handles = handles
        self.ayar = ayar
        self.merkezler = merkezler
        self.analysis_handles = analysis_handles
        self.destek_cizgileri = destek_cizgileri
        self.cizgi_katmanlari = cizgi_katmanlari
        self.iptal_kontrol = iptal_kontrol
        self.kaynak_kiris_etiketleri = kaynak_kiris_etiketleri


def _eslestirme_geometry(p, q):
    length = math.dist(p, q)
    if not math.isfinite(length) or length <= 0:
        return None, length
    u = ((q[0]-p[0])/length, (q[1]-p[1])/length)
    return u, length


_PROJECTION_ULPS = 16

def _uzunluk_hatasi(*points):
    """Local floating-point budget in drawing units, never a sheet-wide tolerance.

    Endpoints are stored as doubles. Subtraction, normalisation and the two
    products of a projection contribute several more roundings. Use the
    same 16-ULP envelope as genislik_sinirlari, at this pair's scale.
    """
    return _PROJECTION_ULPS * math.ulp(max(abs(c) for point in points for c in point))


# Relative allowance of the overlap ratio, dimensionless: the same 1e-12 of the length
# that geometri.segment_poligon_mesafesi allows for a crossing. The ULP budget above
# covers the rounding of this computation only; coordinates also carry the rounding
# of how they were produced (a scaled or moved drawing), which can exceed it. A pair
# exactly at the 4/5 boundary then fell on either side depending on the distance of
# the drawing from the origin (real sheet K100, ten times around the region centre:
# 0.7999999999997868). A relative allowance does not depend on scale or position.
_ORTUSME_GORELI_PAY = 1e-12


def _ortusme_orani(overlap, span, noise):
    # Test the inclusive 4/5 boundary in length units, before division.
    # All later selection stages must see the same decision.
    if abs(5 * overlap - 4 * span) <= 5 * max(noise, _ORTUSME_GORELI_PAY * abs(span)):
        return 0.8
    return overlap / span


def _eslestirme_relation(durum, a, b, allow_fragment_direction_tolerance=False, *, pair=False):
    tol = durum.tol
    p,q,_=a; r,s,_=b; u, la=_eslestirme_geometry(p,q); v,lb=_eslestirme_geometry(r,s)
    if u is None or v is None:
        return None
    # Segmented CAD boundaries can acquire a small direction difference
    # when endpoints are rounded independently. Bound that allowance by
    # the physical endpoint tolerance over the shorter compared span;
    # retain a one-degree ceiling so unrelated crossing/nearby lines do
    # not become a pair merely because a fragment is short.
    angular_sine = math.sin(math.radians(0.25))
    if allow_fragment_direction_tolerance:
        angular_sine = min(
            math.sin(math.radians(1.0)),
            max(angular_sine, min(1.0, 2.0 * tol / max(min(la, lb), tol))),
        )
    noise = _uzunluk_hatasi(p, q, r, s)
    sine = abs(u[0]*v[1]-u[1]*v[0])
    # Direction uncertainty scales inversely with the shorter segment.
    if sine * min(la, lb) > angular_sine * min(la, lb) + noise:
        return None
    if pair:
        # A boundary pair is unordered. Its end spread must pass in BOTH
        # reference frames (length times |sin delta|). Fragment/rail queries
        # below deliberately measure a particular span on a particular rail.
        if sine * max(la, lb) > tol + noise:
            return None
        if sine > 0:
            # Align directions before taking the internal bisector. Project
            # both spans onto it. The difference of the two face midpoints
            # is formed from local differences, without adding large WCS values.
            if u[0]*v[0] + u[1]*v[1] < 0:
                r, s = s, r
                v = -v[0], -v[1]
            x, y = u[0]+v[0], u[1]+v[1]
            norm = math.hypot(x, y)
            x, y = x/norm, y/norm
            dx, dy = r[0]-p[0], r[1]-p[1]
            ex, ey = s[0]-q[0], s[1]-q[1]
            width = ((dy+ey)*x - (dx+ex)*y) / 2
            a_len = (q[0]-p[0])*x + (q[1]-p[1])*y
            b_len = (s[0]-r[0])*x + (s[1]-r[1])*y
            return (x, y), a_len, b_len, width, dx*x + dy*y, a_len + ex*x + ey*y
    n=(-u[1],u[0]); perp=lambda t:(t[0]-p[0])*n[0]+(t[1]-p[1])*n[1]
    d1,d2=perp(r),perp(s)
    if abs(d1 - d2) > tol + noise:
        return None
    t1=(r[0]-p[0])*u[0]+(r[1]-p[1])*u[1]
    t2=(s[0]-p[0])*u[0]+(s[1]-p[1])*u[1]
    lo,hi=sorted((t1,t2))
    return u,la,lb,(d1+d2)/2,lo,hi


def _cift_baslangici(group, u):
    """Foot of the first endpoint on the line through its midpoint parallel to u."""
    p, q, _ = group
    shift = ((q[1]-p[1])*u[0] - (q[0]-p[0])*u[1]) / 2
    return p[0]-shift*u[1], p[1]+shift*u[0]


def _eslestirme_labels_near(rows, xs, p, q, envelope):
    margin = envelope * 1.01 + 1e-9 * max(1.0, abs(p[0]), abs(q[0]), abs(p[1]), abs(q[1]))
    x0, x1 = min(p[0], q[0]) - margin, max(p[0], q[0]) + margin
    y0, y1 = min(p[1], q[1]) - margin, max(p[1], q[1]) + margin
    for row in rows[bisect_left(xs, x0):bisect_right(xs, x1)]:
        if y0 <= row[1] <= y1:
            yield row


def _eslestirme_label_fields(label):
    """Insertion point, section widths and text height of a source label; None if unreadable.

    The parse shared by the three section-note readers below. Each reader
    applies its own validity test to the result.
    """
    try:
        point = tuple(float(value) for value in label.get("wcs", ()))
        dimensions = label.get("section_dimensions_ham") or (
            label.get("section_width_ham", 0.0),
        )
        section_widths = [float(value) for value in dimensions if value is not None]
        height = max(0.0, float(label.get("height", 0.0) or 0.0))
    except (TypeError, ValueError, OverflowError):
        return None
    return point, section_widths, height


def _eslestirme_width_index(rows, widths_at):
    """Index of label rows by stated width: (sorted widths, their row positions, rows always tried).

    ``widths_at`` is the position of the width list inside a row. A row with
    a width that is not finite cannot be ordered and is always tried.
    """
    pairs, always = [], []
    for position, row in enumerate(rows):
        widths = row[widths_at]
        if all(math.isfinite(value) for value in widths):
            pairs.extend((value, position) for value in widths)
        else:
            always.append(position)
    pairs.sort()
    return [value for value, _ in pairs], [position for _, position in pairs], always


def _eslestirme_rows_stating_width(indexes, key, rows, target, allowance):
    """Rows that can state a width within ``allowance`` of ``target``, in their original order.

    Speed only: a superset. The caller still applies its exact width test to
    every row returned; rows left out state only finite widths farther from
    the target than the allowance plus a relative margin of 1e-9. The index
    of ``rows`` (width list at position 2) is kept in ``indexes[key]``; a
    short list is returned as it is.
    """
    if len(rows) < 32 or not (math.isfinite(target) and math.isfinite(allowance)):
        return rows
    index = indexes.get(key)
    if index is None:
        index = indexes[key] = _eslestirme_width_index(rows, 2)
    keys, positions, always = index
    margin = allowance + 1e-9 * max(1.0, abs(target), abs(allowance))
    found = set(positions[bisect_left(keys, target - margin):bisect_right(keys, target + margin)])
    found.update(always)
    if len(found) == len(rows):
        return rows
    return [rows[position] for position in sorted(found)]


def _eslestirme_endpoint_caps(durum, i,j,rel):
    groups = durum.groups
    u,la,_,_,_,_=rel
    p,q,_=groups[i]; r,s,_=groups[j]
    tr=(r[0]-p[0])*u[0]+(r[1]-p[1])*u[1]
    ts=(s[0]-p[0])*u[0]+(s[1]-p[1])*u[1]
    low,high=(r,s) if tr<=ts else (s,r)
    return ((p,low),(q,high))


def _eslestirme_connected_caps(durum, a,b):
    tol = durum.tol
    return min(
        max(math.dist(a[0],b[0]),math.dist(a[1],b[1])),
        max(math.dist(a[0],b[1]),math.dist(a[1],b[0])),
    ) <= tol


def _eslestirme_label_supports_width(durum, first_index, second_index, rel, width):
    """Allow a measured narrow pair only when local section text confirms it.

    This does not promote an NB/KB/K label to a beam by itself. The two
    source rails must already form a unique parallel pair, and the
    section width encoded by a nearby source label must agree with their
    measured spacing in raw WCS units.
    """
    cizgi_katmanlari = durum.cizgi_katmanlari
    kaynak_kiris_etiketleri = durum.kaynak_kiris_etiketleri
    groups = durum.groups
    tol = durum.tol
    parsed_width_labels = durum.parsed_width_labels
    if not kaynak_kiris_etiketleri or not cizgi_katmanlari:
        return False
    first_sources, second_sources = groups[first_index][2], groups[second_index][2]
    if not first_sources or not second_sources:
        return False
    first_layer = cizgi_katmanlari[first_sources[0]]
    second_layer = cizgi_katmanlari[second_sources[0]]
    if not first_layer or first_layer.casefold() != second_layer.casefold():
        return False
    u, first_length, _, signed_offset, lo, hi = rel
    run_start, run_end = max(0.0, lo), min(first_length, hi)
    if run_end <= run_start:
        return False
    p = _cift_baslangici(groups[first_index], u)
    normal = (-u[1], u[0])
    center_offset = signed_offset / 2.0
    # The label fields below depend on the label only: parsed once and
    # grouped by layer (G02: 279 741 calls re-parsed every label).
    if not parsed_width_labels:
        for label in kaynak_kiris_etiketleri:
            layer_key = str(label.get("layer", "")).casefold()
            fields = _eslestirme_label_fields(label)
            if fields is None:
                continue
            point, section_widths, text_height = fields
            if (len(point) < 2 or not all(math.isfinite(value) for value in point[:2])
                    or not section_widths or not all(math.isfinite(value) and value > 0
                                                     for value in section_widths)):
                continue
            parsed_width_labels.setdefault(layer_key, []).append(
                (label, point, section_widths, text_height))
        parsed_width_labels.setdefault(None, [])  # marks the cache as built
    # Only labels stating this width can pass (20 million width tests on a
    # dense synthetic sheet); the exact test below is unchanged.
    rows = _eslestirme_rows_stating_width(
        durum.width_indexes, ("width", first_layer.casefold()),
        parsed_width_labels.get(first_layer.casefold(), ()), width, max(tol, 1e-9))
    for label, point, section_widths, text_height in rows:
        if min(abs(section_width - width) for section_width in section_widths) > max(tol, 1e-9):
            continue
        reach = max(text_height / 2.0, tol)
        noktalar = [point]
        orta = label.get("wcs_orta")
        if orta is not None and len(orta) >= 2 and all(math.isfinite(float(v)) for v in orta[:2]):
            noktalar.append((float(orta[0]), float(orta[1])))
        for q in noktalar:
            dx, dy = q[0] - p[0], q[1] - p[1]
            station = dx * u[0] + dy * u[1]
            lateral = dx * normal[0] + dy * normal[1]
            if (run_start - reach <= station <= run_end + reach
                    and abs(lateral - center_offset) <= reach):
                return True
    return False


def _eslestirme_section_labels_for_support(durum, handle):
    """Cache section labels whose text corridor touches one source rail."""
    kaynak_kiris_etiketleri = durum.kaynak_kiris_etiketleri
    tol = durum.tol
    support_lines_by_handle = durum.support_lines_by_handle
    support_label_cache = durum.support_label_cache
    key = str(handle)
    if key in support_label_cache:
        return support_label_cache[key]
    line = support_lines_by_handle.get(key)
    found = {}
    if line is not None:
        start, end, layer = line
        dx, dy = end[0] - start[0], end[1] - start[1]
        length = math.hypot(dx, dy)
        if length > tol:
            ux, uy = dx / length, dy / length
            for item in kaynak_kiris_etiketleri or ():
                if str(item.get("layer", "")).casefold() != layer.casefold():
                    continue
                point, identity = item.get("wcs"), item.get("identity")
                try:
                    width = float(item.get("section_width_ham", 0.0) or 0.0)
                    height = max(0.0, float(item.get("height", 0.0) or 0.0))
                    point = (float(point[0]), float(point[1])) if point else None
                except (TypeError, ValueError, IndexError, OverflowError):
                    continue
                if (not identity or point is None or not math.isfinite(width)
                        or width <= 0 or not all(math.isfinite(value) for value in point)):
                    continue
                vx, vy = point[0] - start[0], point[1] - start[1]
                station = vx * ux + vy * uy
                lateral = abs(vx * -uy + vy * ux)
                reach = max(width, height, tol)
                if -reach <= station <= length + reach and lateral <= reach:
                    found[str(identity).casefold()] = width
    support_label_cache[key] = found
    return found


def _eslestirme_labels_for_layer(durum, layer):
    kaynak_kiris_etiketleri = durum.kaynak_kiris_etiketleri
    label_index = durum.label_index
    key = str(layer).casefold()
    cached = label_index.get(key)
    if cached is None:
        rows = []
        for item in kaynak_kiris_etiketleri or ():
            if str(item.get("layer", "")).casefold() != key:
                continue
            point, identity = item.get("wcs"), item.get("identity")
            if not point or not identity:
                continue
            rows.append((
                point[0], point[1], str(identity).casefold(),
                max(0.0, float(item.get("height", 0.0) or 0.0)),
                float(item.get("section_width_ham", 0.0) or 0.0),
            ))
        rows.sort(key=lambda row: row[0])
        cached = (
            rows, [row[0] for row in rows],
            max((row[3] for row in rows), default=0.0),
            max((row[4] for row in rows), default=0.0),
        )
        label_index[key] = cached
    return cached


def _eslestirme_section_label_supports_partial_span(durum, i, j, rel):
    """Return true for a contained, width-labelled boundary interruption.

    The test is the one _eslestirme_section_supports_contained_fragment_pair
    applies (same width band, containment, layer and label corridor); this
    function used to repeat it while parsing every label on every call.
    """
    return _eslestirme_section_supports_contained_fragment_pair(durum, i, j, rel)


def _eslestirme_section_supports_contained_fragment_pair(durum, i, j, rel):
    """A unique dimensioned tag may support unequal, partially broken rails.

    The shorter rail must be fully contained in the longer rail's projected
    span. The section note must match the rail separation and lie within
    one section width of the overlap corridor. This recovers interrupted
    inclined boundaries without accepting arbitrary short parallel lines.
    """
    cizgi_katmanlari = durum.cizgi_katmanlari
    kaynak_kiris_etiketleri = durum.kaynak_kiris_etiketleri
    groups = durum.groups
    tol = durum.tol
    en_min = durum.en_min
    en_max = durum.en_max
    parsed_fragment_labels = durum.parsed_fragment_labels
    u, la, lb, signed_width, lo, hi = rel
    width = abs(signed_width)
    overlap = min(la, hi) - max(0.0, lo)
    if (not en_min <= width <= en_max
            or overlap < min(la, lb) - tol):
        return False
    if not cizgi_katmanlari:
        return False
    first_source = groups[i][2][0]
    second_source = groups[j][2][0]
    if cizgi_katmanlari[first_source].casefold() != cizgi_katmanlari[second_source].casefold():
        return False
    layer = cizgi_katmanlari[first_source]
    p = _cift_baslangici(groups[i], u)
    normal = (-u[1], u[0])
    run_start, run_end = max(0.0, lo), min(la, hi)
    identities = set()
    # Label fields depend on the label only: parsed once, grouped by layer.
    if not parsed_fragment_labels:
        for label in kaynak_kiris_etiketleri or ():
            layer_key = str(label.get("layer", "")).casefold()
            fields = _eslestirme_label_fields(label)
            if fields is None:
                continue
            point, section_widths, height = fields
            if len(point) < 2 or not all(math.isfinite(value) for value in point[:2]) or not section_widths:
                continue
            parsed_fragment_labels.setdefault(layer_key, []).append((label, point, section_widths, height))
        parsed_fragment_labels.setdefault(None, [])  # marks the cache as built
    rows = _eslestirme_rows_stating_width(
        durum.width_indexes, ("fragment", layer.casefold()),
        parsed_fragment_labels.get(layer.casefold(), ()), width, tol)
    for label, point, section_widths, height in rows:
        if min(abs(value - width) for value in section_widths) > tol:
            continue
        delta = (point[0] - p[0], point[1] - p[1])
        station = delta[0] * u[0] + delta[1] * u[1]
        lateral = delta[0] * normal[0] + delta[1] * normal[1]
        if (run_start - width <= station <= run_end + width
                and abs(lateral - signed_width / 2.0) <= max(height / 2.0, tol) + tol):
            identities.add(str(label.get("identity") or label.get("handle") or "").casefold())
    return len(identities) == 1


# A beam boundary may be interrupted at a T-joint. Accept a continuation
# only when perpendicular source lines attach at both gap ends and form a
# unique same-side, parallel branch pair across the gap. Their spans may
# differ when adjacent members terminate them at different stations.
def _eslestirme_t_birlesiminde_sinir_devami(durum, first_index, second_index):
    handles = durum.handles
    ayar = durum.ayar
    destek_cizgileri = durum.destek_cizgileri
    cizgi_katmanlari = durum.cizgi_katmanlari
    groups = durum.groups
    tol = durum.tol
    en_min = durum.en_min
    en_max = durum.en_max
    origin_x = durum.origin_x
    origin_y = durum.origin_y
    support_endpoint_grid = durum.support_endpoint_grid
    support_endpoint_cell = durum.support_endpoint_cell
    support_lines_by_handle = durum.support_lines_by_handle
    crossing_width_cache = durum.crossing_width_cache
    if not cizgi_katmanlari or not destek_cizgileri:
        return False
    first_group, second_group = groups[first_index], groups[second_index]
    first_layer = cizgi_katmanlari[first_group[2][0]]
    second_layer = cizgi_katmanlari[second_group[2][0]]
    if not first_layer or first_layer.casefold() != second_layer.casefold():
        return False
    rel = _eslestirme_relation(durum, first_group, second_group)
    if rel is None:
        return False
    u, first_length, _, perpendicular_offset, lo, hi = rel
    # A topological witness at the projected endpoints is only valid if
    # both candidate fragments lie on the same boundary. Without this
    # check a branch that belongs to another parallel beam can make a
    # distant outline appear to continue through the junction.
    if abs(perpendicular_offset) > tol:
        return False
    if lo > first_length + tol:
        gap_start = (first_group[0][0] + u[0] * first_length,
                     first_group[0][1] + u[1] * first_length)
        gap_end = (first_group[0][0] + u[0] * lo,
                   first_group[0][1] + u[1] * lo)
    elif hi < -tol:
        gap_start = (first_group[0][0] + u[0] * hi,
                     first_group[0][1] + u[1] * hi)
        gap_end = first_group[0]
    else:
        return False
    gap_width = math.dist(gap_start, gap_end)
    if not en_min <= gap_width <= en_max:
        return False

    def attached(point, search_radius=tol):
        cx = math.floor((point[0] - origin_x) / support_endpoint_cell)
        cy = math.floor((point[1] - origin_y) / support_endpoint_cell)
        found = {}
        for gx in range(cx - 1, cx + 2):
            for gy in range(cy - 1, cy + 2):
                for a, b, handle, endpoint_index, layer in support_endpoint_grid.get((gx, gy), ()):
                    if layer.casefold() != first_layer.casefold():
                        continue
                    endpoint = a if endpoint_index == 0 else b
                    if math.dist(endpoint, point) <= search_radius:
                        free = b if endpoint_index == 0 else a
                        # A finite anchor does not make an infinite direction
                        # a witness. Neither it nor its ULP is a length.
                        if not all(math.isfinite(value) for value in free[:2]):
                            continue
                        found[(handle, endpoint_index)] = (endpoint, free, handle)
        return tuple(found.values())

    # At a real T joint, the intersecting member can have a different
    # stated width from the interrupted member. Its two boundary rails
    # may therefore miss the interrupted rail endpoints by the difference
    # between those widths. Resolve that bounded allowance only when one
    # unique source label with a section note is geometrically associated
    # with both crossing rails. The label remains contextual evidence; it
    # does not confirm a physical beam or change the unit-safety status.
    def shared_crossing_section_width(first_handle, second_handle):
        key = (first_handle, second_handle)
        if key not in crossing_width_cache:
            crossing_width_cache[key] = _shared_crossing_section_width(first_handle, second_handle)
        return crossing_width_cache[key]

    def _shared_crossing_section_width(first_handle, second_handle):
        first_line = support_lines_by_handle.get(str(first_handle))
        second_line = support_lines_by_handle.get(str(second_handle))
        if first_line is None or second_line is None:
            return None
        if first_line[2].casefold() != second_line[2].casefold():
            return None

        first_labels = _eslestirme_section_labels_for_support(durum, first_handle)
        second_labels = _eslestirme_section_labels_for_support(durum, second_handle)
        shared = set(first_labels) & set(second_labels)
        if len(shared) != 1:
            return None
        first_width = first_labels[next(iter(shared))]
        second_width = second_labels[next(iter(shared))]
        if abs(first_width - second_width) > tol:
            return None
        return first_width

    # Query only the local cross-section envelope; exact endpoint distances
    # are checked below using either the strict tolerance or the unique
    # label-derived width-difference allowance.
    search_radius = min(gap_width / 2, ayar.kiris_en_max / 2) + _uzunluk_hatasi(gap_start, gap_end)
    first_arms = attached(gap_start, search_radius)
    second_arms = attached(gap_end, search_radius)
    if not first_arms or not second_arms:
        return False
    normal = (-u[1], u[0])
    angle_limit = math.sin(math.radians(0.25))
    candidate_handles = {
        str(handle) for group_index in (first_index, second_index)
        for source_index in groups[group_index][2]
        for handle in handles[source_index] if handle
    }
    witnesses = set()
    parallel_cos = math.cos(math.radians(0.25))
    # Per second arm, the values that do not depend on the first arm
    # (same expressions as before, computed once instead of per pair).
    second_data = []
    for second_anchor, second_free, second_handle in second_arms:
        if second_handle in candidate_handles:
            continue
        second_vector = (second_free[0] - second_anchor[0], second_free[1] - second_anchor[1])
        second_length = math.hypot(*second_vector)
        if second_length <= tol:
            continue
        second_unit = (second_vector[0] / second_length, second_vector[1] / second_length)
        if abs(second_unit[0] * u[0] + second_unit[1] * u[1]) > angle_limit:
            continue
        depth_b = ((second_free[0] - gap_end[0]) * normal[0]
                   + (second_free[1] - gap_end[1]) * normal[1])
        second_data.append((second_anchor, second_free, second_handle, second_length, second_unit, depth_b))
    for first_anchor, first_free, first_handle in first_arms:
        if first_handle in candidate_handles:
            continue
        first_vector = (first_free[0] - first_anchor[0], first_free[1] - first_anchor[1])
        first_length = math.hypot(*first_vector)
        if first_length <= tol:
            continue
        first_unit = (first_vector[0] / first_length, first_vector[1] / first_length)
        if abs(first_unit[0] * u[0] + first_unit[1] * u[1]) > angle_limit:
            continue
        depth_a = ((first_free[0] - gap_start[0]) * normal[0]
                   + (first_free[1] - gap_start[1]) * normal[1])
        for second_anchor, second_free, second_handle, second_length, second_unit, depth_b in second_data:
            if second_handle == first_handle:
                continue
            # The tests that do not depend on the allowance run first; all
            # tests are side-effect free conjunctions, so the order does
            # not change the outcome (only the cost on dense sheets).
            if (abs(first_unit[0] * second_unit[0] + first_unit[1] * second_unit[1])
                    < parallel_cos):
                continue
            if depth_a * depth_b <= 0:
                continue
            connector_width = shared_crossing_section_width(first_handle, second_handle)
            endpoint_allowance = tol
            if connector_width is not None:
                endpoint_allowance = min(
                    search_radius,
                    tol + abs(connector_width - gap_width),
                )
            endpoint_allowance += _uzunluk_hatasi(gap_start, gap_end, first_free, second_free)
            if (math.dist(first_anchor, gap_start) > endpoint_allowance
                    or math.dist(second_anchor, gap_end) > endpoint_allowance):
                continue
            station_a = ((first_free[0] - gap_start[0]) * u[0]
                         + (first_free[1] - gap_start[1]) * u[1])
            station_b = ((second_free[0] - gap_start[0]) * u[0]
                         + (second_free[1] - gap_start[1]) * u[1])
            if (depth_a * depth_b <= 0
                    or abs(station_a) > endpoint_allowance
                    or abs(station_b - gap_width) > endpoint_allowance):
                continue
            pair_handles = tuple(sorted((first_handle, second_handle)))
            # At some beam-to-beam T joints, the continuation boundary is
            # interrupted by the two boundaries of the crossing beam.
            # Those boundaries can have different spans because they end
            # at different adjacent members. Their shared evidence is the
            # endpoint topology: both meet the same collinear boundary,
            # are parallel to one another, lie on the same side, and their
            # separation is exactly the bounded gap. Requiring equal arm
            # lengths or a shared far cap rejects this valid junction.
            if min(first_length, second_length) + tol >= gap_width:
                witnesses.add(pair_handles)
    return len(witnesses) == 1


def _eslestirme_ayri_kiris_etiketi_olan_parcalar(durum, first_index, second_index):
    """Do not bridge a T-gap when each span carries a distinct local beam ID.

    This is a conservative split cue: it prevents one boundary rail from
    joining two separately labelled members. It never creates a beam or
    upgrades an otherwise uncertain candidate.
    """
    ayar = durum.ayar
    cizgi_katmanlari = durum.cizgi_katmanlari
    kaynak_kiris_etiketleri = durum.kaynak_kiris_etiketleri
    groups = durum.groups
    tol = durum.tol
    en_min = durum.en_min
    en_max = durum.en_max
    origin_x = durum.origin_x
    origin_y = durum.origin_y
    local_id_cache = durum.local_id_cache
    peer_midpoint_grid = durum.peer_midpoint_grid
    peer_groups_cache = durum.peer_groups_cache
    labels = kaynak_kiris_etiketleri or ()
    if not labels or not cizgi_katmanlari:
        return False

    def local_ids(group_index):
        p, q, _ = groups[group_index]
        layer_index = groups[group_index][2][0]
        layer = (cizgi_katmanlari[layer_index]
                 if layer_index < len(cizgi_katmanlari) else "")
        key = ("id", tuple(p), tuple(q), str(layer).casefold())
        if key in local_id_cache:
            return local_id_cache[key]
        u, length = _eslestirme_geometry(p, q)
        if u is None:
            return set()
        rows, xs, max_height, _ = _eslestirme_labels_for_layer(durum, layer)
        ids = set()
        for x, y, identity, height, _ in _eslestirme_labels_near(rows, xs, p, q, 2 * max(max_height, tol)):
            dx, dy = x - p[0], y - p[1]
            station = dx * u[0] + dy * u[1]
            perpendicular = abs(dx * -u[1] + dy * u[0])
            # Use the text's own height as the association envelope. A
            # beam-width-sized search would attach labels from crossing
            # or adjacent members to unrelated boundary fragments.
            noise = _uzunluk_hatasi(p, q, (x, y))
            if (-height - noise <= station <= length + height + noise
                    and perpendicular <= max(height, tol) + noise):
                ids.add(identity)
        local_id_cache[key] = ids
        return ids

    first_ids, second_ids = local_ids(first_index), local_ids(second_index)
    same_label_pair = bool(first_ids and first_ids == second_ids)
    # If one unique source beam identity independently touches both
    # interrupted spans, retain them as separate geometric segments.
    # The common label is useful for a later segment relation, but it is
    # not evidence that the CAD boundary fragments themselves should be
    # collapsed into one line (notably at T-junctions where stations and
    # span lengths differ).
    # At a beam-to-beam T joint, one boundary can be interrupted by the
    # crossing member while the opposite boundary overlaps. A K/KZ label
    # with a written section width may still sit between both spans, too
    # far from one rail for text-height-only anchoring. Use that stated
    # section width solely to preserve the source fragments as separate
    # segments; it does not match the label or establish a physical beam.
    def local_section_ids(group_index):
        p, q, _ = groups[group_index]
        u, length = _eslestirme_geometry(p, q)
        if u is None:
            return set()
        layer_index = groups[group_index][2][0]
        layer = (cizgi_katmanlari[layer_index]
                 if cizgi_katmanlari and layer_index < len(cizgi_katmanlari) else "")
        key = ("kesit", tuple(p), tuple(q), str(layer).casefold())
        if key in local_id_cache:
            return local_id_cache[key]
        rows, xs, _, max_reach = _eslestirme_labels_for_layer(durum, layer)
        identities = set()
        for x, y, identity, _, reach in _eslestirme_labels_near(rows, xs, p, q, 2 * max(max_reach, 0.0)):
            if reach <= 0:
                continue
            dx, dy = x-p[0], y-p[1]
            station = dx*u[0] + dy*u[1]
            lateral = abs(dx*-u[1] + dy*u[0])
            reach += _uzunluk_hatasi(p, q, (x, y))
            if -reach <= station <= length+reach and lateral <= reach:
                identities.add(identity)
        local_id_cache[key] = identities
        return identities

    first_section_ids = local_section_ids(first_index)
    second_section_ids = local_section_ids(second_index)
    if first_section_ids and first_section_ids == second_section_ids:
        return True
    if first_ids and second_ids and first_ids.isdisjoint(second_ids):
        return True

    # A beam label commonly sits between the two boundary rails. If each
    # interrupted rail has its own coextensive parallel companion and the
    # companions carry different local beam IDs, the rail fragments are
    # separate members even when perpendicular T-joint lines touch only
    # one side. Require a unique companion on both spans; ambiguous CAD
    # layouts remain available for manual review.
    def local_peer_groups(group_index):
        cached = peer_groups_cache.get(group_index)
        if cached is None:
            cached = peer_groups_cache[group_index] = tuple(_local_peer_groups(group_index))
        return cached

    def _local_peer_groups(group_index):
        p, q, _ = groups[group_index]
        u, length = _eslestirme_geometry(p, q)
        if u is None:
            return []
        midpoint = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        cell = max(ayar.kiris_en_max, tol, 1e-12)
        cx, cy = math.floor((midpoint[0] - origin_x) / cell), math.floor((midpoint[1] - origin_y) / cell)
        nearby = set()
        for gx in range(cx - 1, cx + 2):
            for gy in range(cy - 1, cy + 2):
                nearby.update(peer_midpoint_grid.get((gx, gy), ()))
        layer_index = groups[group_index][2][0]
        layer = (cizgi_katmanlari[layer_index]
                 if cizgi_katmanlari and layer_index < len(cizgi_katmanlari) else "")
        peers = []
        for other in nearby:
            if other == group_index:
                continue
            other_layer_index = groups[other][2][0]
            other_layer = (cizgi_katmanlari[other_layer_index]
                           if cizgi_katmanlari and other_layer_index < len(cizgi_katmanlari) else "")
            if not layer or layer.casefold() != other_layer.casefold():
                continue
            rel = _eslestirme_relation(durum, groups[group_index], groups[other])
            if rel is None:
                continue
            peer_u, la, lb, offset, lo, hi = rel
            if (abs(peer_u[0] * u[1] - peer_u[1] * u[0]) > math.sin(math.radians(.25))
                    or not en_min <= abs(offset) <= en_max):
                continue
            overlap = min(la, hi) - max(0.0, lo)
            noise = _uzunluk_hatasi(*groups[group_index][:2], *groups[other][:2])
            if _ortusme_orani(overlap, max(la, lb), noise) >= .8:
                peers.append(other)
        return peers

    # A common source label keeps separately pairable beam spans apart
    # (for example, both sides of a beam-to-beam T joint). If neither
    # fragment has its own parallel rail, the label alone is not enough
    # to reject a boundary continuation; transverse topology must still
    # independently support it in t_birlesiminde_sinir_devami().
    if same_label_pair and (local_peer_groups(first_index) or local_peer_groups(second_index)):
        return True

    first_peers, second_peers = local_peer_groups(first_index), local_peer_groups(second_index)
    if len(first_peers) != 1 or len(second_peers) != 1 or first_peers[0] == second_peers[0]:
        return False
    peer_first_ids, peer_second_ids = local_ids(first_peers[0]), local_ids(second_peers[0])
    return bool(peer_first_ids and peer_second_ids and peer_first_ids.isdisjoint(peer_second_ids))


def _eslestirme_witness_groups_near(durum, point, reach):
    """Indices of groups whose bounding box comes within reach of point."""
    ayar = durum.ayar
    groups = durum.groups
    tol = durum.tol
    witness_grid_state = durum.witness_grid_state
    if witness_grid_state.get("groups") is not groups:
        witness_grid_state.clear()
        cell = max(4.0 * ayar.kiris_en_max, 4.0 * tol, 1e-12)
        grid, wide, boxes = {}, [], []
        for index, (a, b, _) in enumerate(groups):
            box = (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))
            boxes.append(box)
            if not all(math.isfinite(value / cell) for value in box):
                wide.append(index)
                continue
            gx0, gy0 = math.floor(box[0] / cell), math.floor(box[1] / cell)
            gx1, gy1 = math.floor(box[2] / cell), math.floor(box[3] / cell)
            if (gx1 - gx0 + 1) * (gy1 - gy0 + 1) > 4096:
                wide.append(index)
                continue
            for gx in range(gx0, gx1 + 1):
                for gy in range(gy0, gy1 + 1):
                    grid.setdefault((gx, gy), []).append(index)
        witness_grid_state.update(groups=groups, cell=cell, grid=grid, wide=wide, boxes=boxes)
    cell, grid, boxes = witness_grid_state["cell"], witness_grid_state["grid"], witness_grid_state["boxes"]
    margin = reach + 1e-9 * max(abs(point[0]), abs(point[1]), 1.0)
    x0, y0, x1, y1 = point[0] - margin, point[1] - margin, point[0] + margin, point[1] + margin
    found = set(witness_grid_state["wide"])
    # A query spanning many cells (huge coordinates) or a non-finite one
    # scans all boxes; the box test below gives the same answer.
    if not all(math.isfinite(value / cell) for value in (x0, y0, x1, y1)) or (
            (math.floor(x1 / cell) - math.floor(x0 / cell) + 1)
            * (math.floor(y1 / cell) - math.floor(y0 / cell) + 1) > 4096):
        found = set(range(len(boxes)))
    else:
        for gx in range(math.floor(x0 / cell), math.floor(x1 / cell) + 1):
            for gy in range(math.floor(y0 / cell), math.floor(y1 / cell) + 1):
                found.update(grid.get((gx, gy), ()))
    return sorted(index for index in found
                  if boxes[index][0] <= x1 and boxes[index][2] >= x0
                  and boxes[index][1] <= y1 and boxes[index][3] >= y0)


def _eslestirme_anchor_labels(durum, layer):
    """Labels of one layer parsed once: (label, anchors, section widths, text height).

    Anchors are the insertion point and, when present, the text body centre.
    A label whose fields cannot be read, or that states no width, is left
    out, as the reader below left it out on every call.
    """
    parsed = durum.parsed_anchor_labels
    if parsed is None:
        parsed = durum.parsed_anchor_labels = {}
        for label in durum.kaynak_kiris_etiketleri or ():
            layer_key = str(label.get("layer", "")).casefold()
            try:
                anchors = [tuple(float(value) for value in label.get("wcs", ()))]
                if label.get("wcs_orta") is not None:
                    anchors.append(tuple(float(value) for value in label["wcs_orta"]))
                dimensions = label.get("section_dimensions_ham") or (
                    label.get("section_width_ham", 0.0),
                )
                section_widths = [float(value) for value in dimensions if value is not None]
                height = max(0.0, float(label.get("height", 0.0) or 0.0))
            except (TypeError, ValueError, OverflowError):
                continue
            if section_widths:
                parsed.setdefault(layer_key, []).append((label, anchors, section_widths, height))
    return parsed.get(str(layer).casefold(), ())


def _eslestirme_section_supported_fragment_continuation(durum, first_index, second_index):
    """Join a short collinear interruption only when a labelled rail pair proves it.

    This is deliberately stricter than a generic distance merge: the two
    fragments must lie on one boundary, a second parallel source rail must
    cover their combined span at a legal section width, and one local
    section label must agree with that width and corridor.
    """
    ayar = durum.ayar
    cizgi_katmanlari = durum.cizgi_katmanlari
    kaynak_kiris_etiketleri = durum.kaynak_kiris_etiketleri
    groups = durum.groups
    tol = durum.tol
    en_min = durum.en_min
    en_max = durum.en_max
    if not (kaynak_kiris_etiketleri and cizgi_katmanlari):
        return False
    first, second = groups[first_index], groups[second_index]
    first_layer_index, second_layer_index = first[2][0], second[2][0]
    first_layer = cizgi_katmanlari[first_layer_index]
    if not first_layer or first_layer.casefold() != cizgi_katmanlari[second_layer_index].casefold():
        return False
    rel_fragments = _eslestirme_relation(durum, first, second, allow_fragment_direction_tolerance=True)
    if rel_fragments is None:
        return False
    u, first_length, _, offset, lo, hi = rel_fragments
    if abs(offset) > tol:
        return False
    gap = max(lo - first_length, -hi, 0.0)
    overlap = min(first_length, hi) - max(0.0, lo)
    if not tol < gap <= en_max or overlap > tol:
        return False

    p = first[0]
    normal = (-u[1], u[0])
    fragment_stations = [
        (point[0] - p[0]) * u[0] + (point[1] - p[1]) * u[1]
        for group in (first, second) for point in group[:2]
    ]
    span_low, span_high = min(fragment_stations), max(fragment_stations)
    span_length = span_high - span_low
    if span_length <= tol:
        return False

    witnesses = set()
    # Every call scanned every group (G02: 64 764 calls, 55 s). A witness
    # covers the span to within tol and both of its endpoints lie within
    # kiris_en_max + tol / 2 of the fragment line, so it passes within
    # kiris_en_max + 2 * tol of the span's first point. Only groups whose
    # box reaches that neighbourhood are tested; the exact tests below
    # are unchanged and the witness count does not depend on order.
    start_point = (p[0] + u[0] * span_low, p[1] + u[1] * span_low)
    for other_index in _eslestirme_witness_groups_near(durum, start_point, ayar.kiris_en_max + 3 * tol):
        other = groups[other_index]
        if other_index in (first_index, second_index):
            continue
        other_layer_index = other[2][0]
        if (other_layer_index >= len(cizgi_katmanlari)
                or cizgi_katmanlari[other_layer_index].casefold() != first_layer.casefold()):
            continue
        first_rel = _eslestirme_relation(durum, first, other, allow_fragment_direction_tolerance=True)
        second_rel = _eslestirme_relation(durum, second, other, allow_fragment_direction_tolerance=True)
        if first_rel is None or second_rel is None:
            continue
        if not (en_min <= abs(first_rel[3]) <= en_max
                and en_min <= abs(second_rel[3]) <= en_max
                and abs(abs(first_rel[3]) - abs(second_rel[3])) <= tol):
            continue
        other_u, other_length = _eslestirme_geometry(other[0], other[1])
        if other_u is None:
            continue
        other_stations = [
            (point[0] - p[0]) * u[0] + (point[1] - p[1]) * u[1]
            for point in other[:2]
        ]
        other_low, other_high = min(other_stations), max(other_stations)
        covered = max(0.0, min(span_high, other_high) - max(span_low, other_low))
        if covered < span_length - tol:
            continue

        # Test the label against the complete fragment envelope, not each
        # short fragment separately. Text may sit beside the beam end that
        # caused the CAD boundary to be broken.
        width = (abs(first_rel[3]) + abs(second_rel[3])) / 2.0
        identities = set()
        # The label may sit anywhere along the witness rail, which spans
        # the whole member: a ribbed slab breaks one boundary at every
        # rib (P001), so most gaps lie far from the label. The rail must
        # still carry exactly one section identity, so a rail running
        # through two labelled members never bridges a gap. The text body
        # centre is tried as well as the baseline insertion point.
        rail_low, rail_high = min(span_low, other_low), max(span_high, other_high)
        rows = _eslestirme_rows_stating_width(
            durum.width_indexes, ("anchor", first_layer.casefold()),
            _eslestirme_anchor_labels(durum, first_layer), width, tol)
        for label, anchors, section_widths, height in rows:
            if min(abs(section_width - width) for section_width in section_widths) > tol:
                continue
            corridor = max(height / 2.0, tol)
            for point in anchors:
                if len(point) < 2 or not all(math.isfinite(value) for value in point[:2]):
                    continue
                delta = (point[0] - p[0], point[1] - p[1])
                station = delta[0] * u[0] + delta[1] * u[1]
                lateral = delta[0] * normal[0] + delta[1] * normal[1]
                if (rail_low - width <= station <= rail_high + width
                        and abs(lateral - first_rel[3] / 2.0) <= corridor):
                    identities.add(str(label.get("identity") or label.get("handle") or "").casefold())
                    break
        if len(identities) == 1:
            witnesses.add(other_index)
    return len(witnesses) == 1


def _eslestirme_t_birlesim_kapagi_destekli(durum, cap, layer, candidate_handles):
    """Accept an asymmetric beam end only on two distinct joint boundaries."""
    destek_cizgileri = durum.destek_cizgileri
    tol = durum.tol
    en_min = durum.en_min
    en_max = durum.en_max
    witnesses = set()
    lines = destek_cizgileri or ()
    # A witness needs cap[0] on one line and cap[1] on the other (within
    # tol along and across), so only lines within sqrt(2)*tol of a cap
    # point can take part. Checking all line pairs was O(N^2) per call
    # (13.5 s each on G02); the exact tests below are unchanged.
    margin = 1.5 * tol + 1e-9 * max(1.0, *(abs(c) for point in cap for c in point))

    def near_cap(start, end):
        vx, vy = end[0]-start[0], end[1]-start[1]
        length2 = vx*vx + vy*vy
        for point in cap:
            px, py = point[0]-start[0], point[1]-start[1]
            t = 0.0 if length2 <= 0 else max(0.0, min(1.0, (px*vx + py*vy) / length2))
            if math.hypot(px - t*vx, py - t*vy) <= margin:
                return True
        return False

    nearby = [index for index in _kapak_yakini_on_elemesi(lines, cap, margin)
              if near_cap(lines[index][0], lines[index][1])]
    for position, first_index in enumerate(nearby):
        first = lines[first_index]
        a, b, first_handle, first_layer = first
        if first_layer.casefold() != layer.casefold() or first_handle in candidate_handles:
            continue
        first_vector = (b[0]-a[0], b[1]-a[1])
        first_length = math.hypot(*first_vector)
        if first_length <= tol:
            continue
        first_unit = (first_vector[0]/first_length, first_vector[1]/first_length)
        first_normal = (-first_unit[1], first_unit[0])
        for second in (lines[index] for index in nearby[position+1:]):
            c, d, second_handle, second_layer = second
            if (second_layer.casefold() != layer.casefold()
                    or second_handle in candidate_handles or first_handle == second_handle):
                continue
            second_vector = (d[0]-c[0], d[1]-c[1])
            second_length = math.hypot(*second_vector)
            if second_length <= tol:
                continue
            second_unit = (second_vector[0]/second_length, second_vector[1]/second_length)
            if abs(first_unit[0]*second_unit[0] + first_unit[1]*second_unit[1]) < math.cos(math.radians(.25)):
                continue
            # Align endpoint correspondence before comparing the two
            # boundary spacings. DXF LINE direction is arbitrary; a
            # reversed host segment must not invalidate the same T joint.
            if first_unit[0]*second_unit[0] + first_unit[1]*second_unit[1] < 0:
                c, d = d, c
                second_vector = (d[0]-c[0], d[1]-c[1])
                second_unit = (-second_unit[0], -second_unit[1])
            spacing = abs((c[0]-a[0])*first_normal[0] + (c[1]-a[1])*first_normal[1])
            endpoint_spacing = abs((d[0]-b[0])*first_normal[0] + (d[1]-b[1])*first_normal[1])
            if (not en_min <= spacing <= en_max
                    or abs(spacing-endpoint_spacing) > tol):
                continue
            host_vector = second_vector
            host_length2 = host_vector[0]**2 + host_vector[1]**2
            if host_length2 <= tol*tol:
                continue
            def on_segment(point, start, end, vector, length2):
                rel = (point[0]-start[0], point[1]-start[1])
                station = (rel[0]*vector[0] + rel[1]*vector[1]) / length2
                projection = (start[0]+station*vector[0], start[1]+station*vector[1])
                return (-tol <= station*math.sqrt(length2) <= math.sqrt(length2)+tol
                        and math.dist(point, projection) <= tol)
            first_hit = all(on_segment(point, a, b, first_vector, first_length**2) for point in cap)
            second_hit = all(on_segment(point, c, d, host_vector, host_length2) for point in cap)
            split_hit = (
                on_segment(cap[0], a, b, first_vector, first_length**2)
                and on_segment(cap[1], c, d, host_vector, host_length2)
            ) or (
                on_segment(cap[1], a, b, first_vector, first_length**2)
                and on_segment(cap[0], c, d, host_vector, host_length2)
            )
            if split_hit and not (first_hit or second_hit):
                witnesses.add(tuple(sorted((first_handle, second_handle))))
    return len(witnesses) == 1


def _eslestirme_cap_tek_kolonla_geometrik_destekli(durum, cap):
    """A cap whose two boundary endpoints lie at one detected column."""
    # Same single-column test as _eslestirme_supported_center, which returns the column.
    return _eslestirme_supported_center(durum, cap) is not None


def _eslestirme_candidate_group_pairs(durum):
    """Angle/normal-offset broad phase; exact relation tests remain authoritative.

    A face is filed under its angle bin and the offset of its midpoint along
    that BIN's fixed normal, and a later face is looked up in each nearby bin
    with its own midpoint projected on that same normal. Both offsets of a
    compared pair therefore use one direction, and their difference is the
    projection of the vector between the two midpoints: it depends on where
    the faces are relative to each other, never on how far they are from the
    drawing origin. (Projecting each face on its own normal made two faces
    d radians apart differ by about d x their distance from the origin, so a
    pair the exact test accepts was never compared far from the origin.)
    """
    ayar = durum.ayar
    groups = durum.groups
    tol = durum.tol
    # A bin exactly as wide as the inclusive limit can skip a pair when
    # angles round to opposite sides of two consecutive bin boundaries.
    angle_bins = math.ceil(math.pi / math.radians(0.25)) - 1
    angle_step = math.pi / angle_bins
    offset_step = max(ayar.kiris_en_max + 2 * tol, 1e-9)
    bin_normals = {}

    def bin_normal(angle_bin):
        normal = bin_normals.get(angle_bin)
        if normal is None:
            centre = (angle_bin + 0.5) * angle_step
            normal = bin_normals[angle_bin] = (-math.sin(centre), math.cos(centre))
        return normal

    buckets = {}
    for index, (p, q, _) in enumerate(groups):
        u, length = _eslestirme_geometry(p, q)
        if u is None or length <= 0:
            continue
        angle = math.atan2(u[1], u[0]) % math.pi
        angle_bin = min(angle_bins - 1, int(angle / angle_step))
        midpoint = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)

        def offset_bin_on(bin_):
            normal = bin_normal(bin_)
            return math.floor((midpoint[0] * normal[0] + midpoint[1] * normal[1]) / offset_step)

        # Keep the established ±0.25° neighborhood for ordinary lines.
        # Fragment groups may inspect a wider broad-phase band, but they
        # still need the endpoint-tolerance angular test, section spacing,
        # overlap and label evidence before they can pair.
        for angle_neighbor in {(angle_bin + delta) % angle_bins for delta in range(-4, 5)}:
            offset_bin = offset_bin_on(angle_neighbor)
            for offset_neighbor in range(offset_bin - 2, offset_bin + 3):
                for other in buckets.get((angle_neighbor, offset_neighbor), ()):
                    angle_distance = abs(angle_neighbor - angle_bin)
                    angle_distance = min(angle_distance, angle_bins - angle_distance)
                    if (angle_distance > 1
                            and len(groups[other][2]) == 1
                            and len(groups[index][2]) == 1):
                        continue
                    yield other, index
        buckets.setdefault((angle_bin, offset_bin_on(angle_bin)), []).append(index)


def _eslestirme_touching_count(durum, edge):
    touching = durum.touching
    contained_section_supported_edges = durum.contained_section_supported_edges
    a, b = edge
    if a == b:
        return touching[a]
    both = sum(1 for candidate in ((a, b), (b, a)) if candidate in contained_section_supported_edges)
    return touching[a] + touching[b] - both


def _eslestirme_center_index(merkezler, radius):
    """Column centres bucketed in cells of one search radius, or False.

    Speed only. False means "test every centre", which is what happens for
    anything out of the ordinary: a radius that is not a positive finite
    number, a centre that is not a pair of finite numbers, or coordinates so
    large that a cell falls below a millionth of their resolution margin.
    """
    if not (math.isfinite(radius) and radius > 0):
        return False
    largest = 0.0
    for center in merkezler:
        if not (isinstance(center, (tuple, list)) and len(center) == 2
                and isinstance(center[0], (int, float)) and isinstance(center[1], (int, float))
                and math.isfinite(center[0]) and math.isfinite(center[1])):
            return False
        largest = max(largest, abs(center[0]), abs(center[1]))
    if largest >= radius * 2.0 ** 30:
        return False
    grid = {}
    for center in merkezler:
        grid.setdefault((math.floor(center[0] / radius), math.floor(center[1] / radius)), []).append(center)
    return grid


def _eslestirme_centers_near(durum, point, radius):
    """Centres that can lie within ``radius`` of ``point``: a superset, in no particular order.

    A centre within the radius differs from the point by at most the radius
    in x and in y, so its cell is at most one cell beyond the cells of
    point - radius and point + radius (the extra cell absorbs rounding).
    """
    merkezler = durum.merkezler
    index = durum.center_index
    if index is None:
        index = durum.center_index = _eslestirme_center_index(merkezler, radius)
    if (index is False or len(point) != 2
            or not (math.isfinite(point[0]) and math.isfinite(point[1]))):
        return merkezler
    found = []
    y0, y1 = math.floor((point[1] - radius) / radius) - 1, math.floor((point[1] + radius) / radius) + 1
    for gx in range(math.floor((point[0] - radius) / radius) - 1, math.floor((point[0] + radius) / radius) + 2):
        for gy in range(y0, y1 + 1):
            cell = index.get((gx, gy))
            if cell:
                found.extend(cell)
    return found


def _eslestirme_supported_center(durum, cap):
    ayar = durum.ayar
    tol = durum.tol
    radius=ayar.kiris_en_max/2+tol
    # Every centre was tested on every call (27 406 calls x 2 659 centres on a
    # dense synthetic sheet). The exact test below is unchanged; only centres
    # that cannot pass its first half are left out.
    matches={tuple(c) for c in _eslestirme_centers_near(durum, cap[0], radius)
             if max(math.dist(cap[0],c),math.dist(cap[1],c))<=radius}
    return next(iter(matches)) if len(matches)==1 else None


def _eslestirme_cap_candidates(durum, point):
    pair_edges = durum.pair_edges
    cap_cell = durum.cap_cell
    cap_grid = durum.cap_grid
    cap_always = durum.cap_always
    edge_order = durum.edge_order
    if cap_cell is None or not (math.isfinite(point[0]) and math.isfinite(point[1])):
        return pair_edges
    cx,cy=math.floor(point[0]/cap_cell),math.floor(point[1]/cap_cell)
    found=set(cap_always)
    for gx in (cx-1,cx,cx+1):
        for gy in (cy-1,cy,cy+1):
            found|=cap_grid.get((gx,gy),set())
    return sorted(found,key=edge_order.__getitem__)


def _eslestirme_endpoint_candidates(durum, check_cancel):
    """Index pairs whose endpoints lie within the endpoint tolerance grid."""
    groups = durum.groups
    tol = durum.tol
    origin_x = durum.origin_x
    origin_y = durum.origin_y
    endpoint_grid = {}
    indexed = True
    for index, (p, q, _) in enumerate(groups):
        if index % 128 == 0:
            check_cancel()
        for point in (p, q):
            rx, ry = (point[0] - origin_x) / tol, (point[1] - origin_y) / tol
            if not math.isfinite(rx) or not math.isfinite(ry):
                indexed = False
                break
            cell = (math.floor(rx), math.floor(ry))
            endpoint_grid.setdefault(cell, []).append(index)
        if not indexed:
            break

    candidate_pairs = set()
    if indexed:
        for index, (p, q, _) in enumerate(groups):
            if index % 128 == 0:
                check_cancel()
            for point in (p, q):
                cx = math.floor((point[0] - origin_x) / tol)
                cy = math.floor((point[1] - origin_y) / tol)
                for gx in range(cx - 2, cx + 3):
                    for gy in range(cy - 2, cy + 3):
                        for other in endpoint_grid.get((gx, gy), ()):
                            if other > index:
                                candidate_pairs.add((index, other))
    else:
        candidate_pairs = {(i, j) for i in range(len(groups)) for j in range(i + 1, len(groups))}
    return candidate_pairs


def _eslestirme_index_support_lines(durum):
    """Fill the support line table and its beam-width endpoint grid."""
    ayar = durum.ayar
    destek_cizgileri = durum.destek_cizgileri
    tol = durum.tol
    origin_x = durum.origin_x
    origin_y = durum.origin_y
    support_endpoint_grid = durum.support_endpoint_grid = {}
    # The T-joint search can use a bounded attachment envelope up to half a
    # beam width. A width-sized endpoint grid keeps that query local without
    # changing the exact geometric test applied to each returned endpoint.
    support_endpoint_cell = durum.support_endpoint_cell = max(ayar.kiris_en_max, tol, 1e-12)
    support_lines_by_handle = durum.support_lines_by_handle = {}
    for a, b, handle, layer in destek_cizgileri or ():
        if not handle:
            continue
        support_lines_by_handle[str(handle)] = (a, b, str(layer))
        for endpoint_index, point in enumerate((a, b)):
            if not all(math.isfinite(float(value)) for value in point[:2]):
                continue
            cell = (math.floor((point[0] - origin_x) / support_endpoint_cell),
                    math.floor((point[1] - origin_y) / support_endpoint_cell))
            support_endpoint_grid.setdefault(cell, []).append((a, b, str(handle), endpoint_index, str(layer)))


def _parca_boyu(group):
    return math.dist(group[0], group[1])


def _eslestirme_bridge_gaps(durum, find, union, check_cancel):
    """Join fragments across evidenced gaps; return the beam-width endpoint pairs tried."""
    ayar = durum.ayar
    cizgi_katmanlari = durum.cizgi_katmanlari
    groups = durum.groups
    tol = durum.tol
    origin_x = durum.origin_x
    origin_y = durum.origin_y
    # The gap search is spatially bounded by the largest admissible physical
    # beam width. Exact angle, offset and topology checks above decide merges.
    gap_cell = max(ayar.kiris_en_max, tol, 1e-12)
    gap_grid = {}
    peer_midpoint_grid = durum.peer_midpoint_grid = {}
    # Parallel companions of a fragment depend only on the fragment list and this grid,
    # which stay fixed until the merged groups replace them: computed once per fragment.
    durum.peer_groups_cache = {}
    for index, (p, q, _) in enumerate(groups):
        midpoint = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        cell = max(ayar.kiris_en_max, tol, 1e-12)
        midpoint_cell = (math.floor((midpoint[0] - origin_x) / cell),
                         math.floor((midpoint[1] - origin_y) / cell))
        peer_midpoint_grid.setdefault(midpoint_cell, []).append(index)
        for endpoint_index, point in enumerate((p, q)):
            cell = (math.floor((point[0] - origin_x) / gap_cell),
                    math.floor((point[1] - origin_y) / gap_cell))
            gap_grid.setdefault(cell, []).append((index, endpoint_index))
    gap_candidates = set()
    for index, (p, q, _) in enumerate(groups):
        for point in (p, q):
            cx = math.floor((point[0] - origin_x) / gap_cell)
            cy = math.floor((point[1] - origin_y) / gap_cell)
            for gx in range(cx - 1, cx + 2):
                for gy in range(cy - 1, cy + 2):
                    for other, _ in gap_grid.get((gx, gy), ()):
                        if other > index:
                            gap_candidates.add((index, other))
    iz_ = _iz.etkin()
    for candidate_index, (i, j) in enumerate(sorted(gap_candidates)):
        if candidate_index % 128 == 0:
            check_cancel()
        if find(i) == find(j):
            continue
        # Use the longer observed baseline for the gap and its witnesses.
        # Extrapolating the shorter fragment amplifies CAD rounding error.
        if _parca_boyu(groups[i]) < _parca_boyu(groups[j]):
            i, j = j, i
        if not _eslestirme_ayri_kiris_etiketi_olan_parcalar(durum, i, j):
            # Same short-circuit order as the one condition it was; split only
            # so the trace can name the rule that joined the pieces.
            t_joint = _eslestirme_t_birlesiminde_sinir_devami(durum, i, j)
            if t_joint or _eslestirme_section_supported_fragment_continuation(durum, i, j):
                union(i, j)
                if iz_ is not None:
                    hs, pts = _iz_grup(durum, i, j)
                    if iz_.ilgili("kiris", hs, pts):
                        iz_.kaydet("kiris", "parca_kopru", "birlesti", handles=hs, geometri=pts,
                                   kosul=("T birleşiminde sınır devamı" if t_joint
                                          else "kesit notu destekli parça devamı"),
                                   neden="T_BIRLESIMI_SINIR_DEVAMI" if t_joint else "KESIT_NOTU_DESTEKLI_DEVAM",
                                   esik={"tol": tol, "kiris_en_max": ayar.kiris_en_max})
            elif iz_ is not None:
                hs, pts = _iz_grup(durum, i, j)
                if iz_.ilgili("kiris", hs, pts):
                    iz_.kaydet("kiris", "parca_kopru", "birlesmedi", handles=hs, geometri=pts,
                               kosul="T birleşiminde sınır devamı veya kesit notu destekli devam",
                               neden="KOPRU_KANITI_YOK", esik={"tol": tol})
        elif iz_ is not None:
            hs, pts = _iz_grup(durum, i, j)
            if iz_.ilgili("kiris", hs, pts):
                iz_.kaydet("kiris", "parca_kopru", "birlesmedi", handles=hs, geometri=pts,
                           kosul="parçalarda ayrı kiriş etiketi yok", neden="AYRI_KIRIS_ETIKETLI_PARCALAR")

    # A gap bridged above may hold another collinear piece of the same
    # boundary: at a ribbed slab the T-joint rule joins every second pocket
    # end across the rib walls, leaving the ones between as a second,
    # interleaved chain (P001 KB11). A same-layer piece on the bridged line
    # and inside its span is part of that boundary (docs §40).
    bridged = {}
    for index in range(len(groups)):
        bridged.setdefault(find(index), []).append(index)
    midpoint_cell = max(ayar.kiris_en_max, tol, 1e-12)
    for members in [m for m in bridged.values() if len(m) > 1]:
        first = max((groups[k] for k in members), key=_parca_boyu)
        u, _ = _eslestirme_geometry(first[0], first[1])
        if u is None or not cizgi_katmanlari:
            continue
        layer = cizgi_katmanlari[first[2][0]]
        if not layer:
            continue
        p = first[0]
        stations = [(point[0] - p[0]) * u[0] + (point[1] - p[1]) * u[1]
                    for index in members for point in groups[index][:2]]
        low, high = min(stations), max(stations)
        root = find(members[0])
        steps = max(1, int((high - low) / midpoint_cell) + 1)
        seen = set()
        for step in range(steps + 1):
            station = low + (high - low) * step / steps
            point = (p[0] + u[0] * station, p[1] + u[1] * station)
            cx = math.floor((point[0] - origin_x) / midpoint_cell)
            cy = math.floor((point[1] - origin_y) / midpoint_cell)
            for gx in range(cx - 1, cx + 2):
                for gy in range(cy - 1, cy + 2):
                    for other in peer_midpoint_grid.get((gx, gy), ()):
                        if other in seen or find(other) == root:
                            continue
                        seen.add(other)
                        if cizgi_katmanlari[groups[other][2][0]].casefold() != layer.casefold():
                            continue
                        rel = _eslestirme_relation(durum, first, groups[other])
                        if rel is None or abs(rel[3]) > tol:
                            continue
                        if rel[4] >= low - tol and rel[5] <= high + tol:
                            union(members[0], other)
                            root = find(members[0])
                            if iz_ is not None:
                                hs, pts = _iz_grup(durum, members[0], other)
                                if iz_.ilgili("kiris", hs, pts):
                                    iz_.kaydet("kiris", "parca_kopru", "birlesti", handles=hs, geometri=pts,
                                               kosul="aynı katman, köprülenen hat üzerinde ve açıklığı içinde",
                                               olculen={"ofset": rel[3], "istasyon": [rel[4], rel[5]]},
                                               esik={"tol": tol, "aciklik": [low, high]},
                                               neden="KOPRULU_HAT_UZERINDE_PARCA")
    return gap_candidates


def _eslestirme_merge_fragments(durum, candidate_pairs, gap_candidates, find, union, check_cancel):
    """Join touching and duplicate fragments; return one group per joined component."""
    ayar = durum.ayar
    merkezler = durum.merkezler
    cizgi_katmanlari = durum.cizgi_katmanlari
    groups = durum.groups
    tol = durum.tol
    # Overlapping rails are found through the beam-width endpoint grid too:
    # at a T joint the rail opposite the crossing member is often drawn as
    # two LINEs that overlap by the crossing width, so their endpoints are a
    # beam width apart rather than coincident (P047). The exact tests below
    # still decide; for touching or gapped pairs nothing changes because they
    # require gap <= tol, which the tolerance grid already found.
    iz_ = _iz.etkin()
    for candidate_index, (i, j) in enumerate(sorted(candidate_pairs | gap_candidates)):
        if candidate_index % 128 == 0:
            check_cancel()
        if _parca_boyu(groups[i]) < _parca_boyu(groups[j]):
            i, j = j, i
        rel = _eslestirme_relation(durum, groups[i], groups[j])
        if rel is None:
            if iz_ is not None:
                hs, pts = _iz_grup(durum, i, j)
                if iz_.ilgili("kiris", hs, pts):
                    iz_.kaydet("kiris", "parca_birlestirme", "birlesmedi", handles=hs, geometri=pts,
                               kosul="|sin(açı farkı)| <= sin(0,25°) ve iki ucun dik uzaklık farkı <= tol",
                               esik={"tol": tol}, neden="ESDOGRULTULU_DEGIL")
            continue
        u, la, _, d, lo, hi = rel
        gap = max(lo - la, -hi, 0)
        overlap = min(la, hi) - max(0, lo)
        noise = _uzunluk_hatasi(*groups[i][:2], *groups[j][:2])
        if overlap > tol + noise:
            # Some CAD exports keep a short boundary fragment on top of a
            # longer source LINE. It is a duplicate *boundary observation*,
            # not a second beam rail. Consolidate only a nearly coincident,
            # same-layer overlap with a shared endpoint; retain every source
            # handle. A section label on each span can still keep genuinely
            # separate members apart. Cross-layer geometry is deliberately
            # excluded here; layer agreement alone is not beam evidence.
            first_sources, second_sources = groups[i][2], groups[j][2]
            first_layer = (cizgi_katmanlari[first_sources[0]]
                           if cizgi_katmanlari and first_sources else "")
            second_layer = (cizgi_katmanlari[second_sources[0]]
                            if cizgi_katmanlari and second_sources else "")
            duplicate_tolerance = max(tol * 0.1, 1e-12) + noise
            if first_layer and first_layer.casefold() == second_layer.casefold():
                p, q, _ = groups[i]
                r, s, _ = groups[j]
                length_a = math.dist(p, q)
                length_b = math.dist(r, s)
                if length_a > 0 and length_b > 0:
                    # ``direction`` is a unit vector from geometry(); its
                    # cross product with the point delta already has length
                    # units and is the perpendicular distance. Dividing by
                    # the segment length again collapses distances for long
                    # lines and can merge the beam's opposite rails.
                    point_line_distance = lambda point, start, direction: abs(
                        (point[0] - start[0]) * direction[1]
                        - (point[1] - start[1]) * direction[0]
                    )
                    coincident = max(
                        point_line_distance(r, p, u),
                        point_line_distance(s, p, u),
                        point_line_distance(p, r, _eslestirme_geometry(r, s)[0]),
                        point_line_distance(q, r, _eslestirme_geometry(r, s)[0]),
                    ) <= duplicate_tolerance
                    shared_endpoint = min(
                        math.dist(a, b) for a in (p, q) for b in (r, s)
                    ) <= duplicate_tolerance
                    # Coincident rails overlapping by at most one beam width
                    # without a shared endpoint are the far rail of a T
                    # joint, split where the crossing member frames in. A
                    # longer partial overlap stays as it was: two separate
                    # observations that need other evidence.
                    joint_overlap = (
                        not shared_endpoint
                        and overlap <= ayar.kiris_en_max + tol
                        and overlap < min(length_a, length_b) - tol
                    )
                    if (coincident and (shared_endpoint or joint_overlap)
                            and not _eslestirme_ayri_kiris_etiketi_olan_parcalar(durum, i, j)):
                        union(i, j)
                        if iz_ is not None:
                            hs, pts = _iz_grup(durum, i, j)
                            if iz_.ilgili("kiris", hs, pts):
                                iz_.kaydet("kiris", "parca_birlestirme", "birlesti", handles=hs, geometri=pts,
                                           kosul="aynı katman, çakışık ve (ortak uç veya birleşim örtüşmesi <= kiris_en_max + tol)",
                                           olculen={"ortusme": overlap, "ortak_uc": shared_endpoint,
                                                    "birlesim_ortusmesi": joint_overlap},
                                           esik={"cakisma_tol": duplicate_tolerance, "kiris_en_max": ayar.kiris_en_max,
                                                 "tol": tol},
                                           neden="CAKISIK_KOPYA_PARCA")
                        continue
                    if iz_ is not None:
                        hs, pts = _iz_grup(durum, i, j)
                        if iz_.ilgili("kiris", hs, pts):
                            iz_.kaydet("kiris", "parca_birlestirme", "birlesmedi", handles=hs, geometri=pts,
                                       kosul="aynı katman, çakışık ve (ortak uç veya birleşim örtüşmesi <= kiris_en_max + tol), ayrı kiriş etiketi yok",
                                       olculen={"ortusme": overlap, "cakisik": coincident, "ortak_uc": shared_endpoint,
                                                "birlesim_ortusmesi": joint_overlap},
                                       esik={"cakisma_tol": duplicate_tolerance, "tol": tol},
                                       neden="ORTUSEN_PARCA_KOPYA_DEGIL")
                    continue
            if iz_ is not None:
                hs, pts = _iz_grup(durum, i, j)
                if iz_.ilgili("kiris", hs, pts):
                    iz_.kaydet("kiris", "parca_birlestirme", "birlesmedi", handles=hs, geometri=pts,
                               kosul="örtüşen parçalar aynı katmanda ve boyları > 0", olculen={"ortusme": overlap},
                               esik={"tol": tol}, neden="ORTUSEN_PARCA_FARKLI_KATMAN_VEYA_SIFIR_BOY")
            continue
        if abs(d) > tol + noise or gap > tol + noise:
            if iz_ is not None:
                hs, pts = _iz_grup(durum, i, j)
                if iz_.ilgili("kiris", hs, pts):
                    iz_.kaydet("kiris", "parca_birlestirme", "birlesmedi", handles=hs, geometri=pts,
                               kosul="|ofset| <= tol ve uç boşluğu <= tol", olculen={"ofset": d, "bosluk": gap},
                               esik={"tol": tol}, neden="UC_UCA_DEGIL")
            continue
        # The physical joint is at the nearer cap even when a sub-tolerance
        # fragment falls entirely inside the longer boundary.
        joint = groups[i][1] if abs(lo - la) < abs(hi) else groups[i][0]
        if any(math.dist(joint, c) <= ayar.kiris_en_max / 2 + tol + noise for c in merkezler):
            if iz_ is not None:
                hs, pts = _iz_grup(durum, i, j)
                if iz_.ilgili("kiris", hs, pts):
                    iz_.kaydet("kiris", "parca_birlestirme", "birlesmedi", handles=hs, geometri=pts,
                               kosul="birleşim noktası kolon merkezine > kiris_en_max/2 + tol",
                               olculen={"birlesim": joint,
                                        "en_yakin_merkez_uzakligi": min(math.dist(joint, c) for c in merkezler)},
                               esik={"sinir": ayar.kiris_en_max / 2 + tol}, neden="BIRLESIM_KOLON_YAKININDA")
            continue
        union(i, j)
        if iz_ is not None:
            hs, pts = _iz_grup(durum, i, j)
            if iz_.ilgili("kiris", hs, pts):
                iz_.kaydet("kiris", "parca_birlestirme", "birlesti", handles=hs, geometri=pts,
                           kosul="|ofset| <= tol ve uç boşluğu <= tol, birleşim kolon yakınında değil",
                           olculen={"ofset": d, "bosluk": gap}, esik={"tol": tol}, neden="UC_UCA_DEVAM")

    components = {}
    for index in range(len(groups)):
        if index % 128 == 0:
            check_cancel()
        components.setdefault(find(index), []).append(index)
    merged_groups = []
    for members in components.values():
        members.sort()
        first = max((groups[k] for k in members), key=_parca_boyu)
        u, _ = _eslestirme_geometry(first[0], first[1])
        if u is None:
            merged_groups.append(first)
            continue
        p = first[0]
        stations = [((point[0] - p[0]) * u[0] + (point[1] - p[1]) * u[1])
                    for index in members for point in groups[index][:2]]
        low, high = min(stations), max(stations)
        sources = [source for index in members for source in groups[index][2]]
        merged_groups.append(((p[0] + low * u[0], p[1] + low * u[1]),
                             (p[0] + high * u[0], p[1] + high * u[1]), sources))
        if iz_ is not None and len(members) > 1:
            hs, pts = _iz_grup(durum, *members)
            if iz_.ilgili("kiris", hs, pts):
                iz_.kaydet("kiris", "birlesik_grup", "aday", handles=hs,
                           geometri=list(merged_groups[-1][:2]),
                           olculen={"parca_sayisi": len(members), "uzunluk": high - low},
                           ek={"grup_sirasi": len(merged_groups) - 1})
    return merged_groups


def _eslestirme_build_pair_edges(durum, check_cancel):
    """Fill pair_edges with every admissible parallel pair of merged groups."""
    handles = durum.handles
    cizgi_katmanlari = durum.cizgi_katmanlari
    groups = durum.groups
    tol = durum.tol
    en_max = durum.en_max
    pair_edges = durum.pair_edges
    # Conservative first-face prefilter. The final frame can differ by
    # half the inter-face angle. Leave room for the allowed end spread
    # and the projection of a cap (at most 1 degree of relative tilt).
    margin = 2 * tol + en_max * math.sin(math.radians(1.0))
    outer_width = en_max + margin
    geometries = [_eslestirme_geometry(p, q) for p, q, _ in groups]
    magnitudes = [max(abs(p[0]), abs(p[1]), abs(q[0]), abs(q[1])) for p, q, _ in groups]
    largest_coordinate = max(magnitudes, default=0.0)
    widest_cap_limit = max(en_max, tol*2)
    widest_cap_limit += widest_cap_limit * 1e-4 + math.ulp(largest_coordinate) * 64
    iz_ = _iz.etkin()

    def red(i, j, kosul, neden, olculen=None, esik=None):
        # tracing only: one rejected pair of merged groups
        hs, pts = _iz_grup(durum, i, j)
        if iz_.ilgili("kiris", hs, pts):
            iz_.kaydet("kiris", "cift_kenari", "cift_reddedildi", handles=hs, geometri=pts,
                       kosul=kosul, olculen=olculen, esik=esik, neden=neden)

    for candidate_index, (i, j) in enumerate(_eslestirme_candidate_group_pairs(durum)):
        if candidate_index % 128 == 0:
            check_cancel()
        u, la = geometries[i]
        other_u, lb = geometries[j]
        if u is None or other_u is None:
            continue
        # Below 4/5 a shorter face cannot cover the longer one. These
        # supported partial spans have an intrinsic reference: the long
        # rail. Measure only the observed short span on it, never extrapolate
        # the slope of a short fragment across a much longer common rail.
        coordinate_scale = max(magnitudes[i], magnitudes[j])
        noise = _PROJECTION_ULPS * math.ulp(coordinate_scale)
        partial = _ortusme_orani(min(la, lb), max(la, lb), noise) < 0.8
        if partial and la < lb:
            i, j = j, i
            u, other_u = other_u, u
            la, lb = lb, la
        sine = abs(u[0]*other_u[1] - u[1]*other_u[0])
        pre_width = outer_width if sine and not partial else durum.en_max
        pre_cap = widest_cap_limit + (margin if sine and not partial else 0)
        p = groups[i][0]; r = groups[j][0]; s = groups[j][1]
        rx = r[0]-p[0]; ry = r[1]-p[1]; sx = s[0]-p[0]; sy = s[1]-p[1]
        d1 = rx*-u[1]+ry*u[0]; d2 = sx*-u[1]+sy*u[0]
        if (d1 > pre_width and d2 > pre_width) or (d1 < -pre_width and d2 < -pre_width):
            if iz_ is not None:
                red(i, j, "en az bir ucun dik uzaklığı <= en_max (ön eleme)", "GENISLIK_UST_SINIRI_ASILDI",
                    {"uc_ofsetleri": [d1, d2]}, {"en_max": pre_width})
            continue
        t1 = rx*u[0]+ry*u[1]; t2 = sx*u[0]+sy*u[1]
        lo, hi = (t1, t2) if t1 <= t2 else (t2, t1)
        if abs(lo) > pre_cap and abs(hi-la) > pre_cap:
            if iz_ is not None:
                red(i, j, "en az bir uç kaydırması <= en geniş kapak sınırı (ön eleme)", "UCLAR_KAYDIRILMIS",
                    {"uc_kaydirmalari": [abs(lo), abs(hi - la)]}, {"en_genis_kapak_siniri": pre_cap})
            continue
        fragmented_pair = len(groups[i][2]) > 1 or len(groups[j][2]) > 1
        rel = _eslestirme_relation(
            durum, groups[i], groups[j], allow_fragment_direction_tolerance=fragmented_pair, pair=not partial)
        if rel is None:
            if iz_ is not None:
                a, b = _eslestirme_geometry(groups[i][0], groups[i][1])[0], _eslestirme_geometry(groups[j][0], groups[j][1])[0]
                capraz = abs(a[0]*b[1]-a[1]*b[0]) if a is not None and b is not None else None
                ofset = None
                if a is not None:
                    n = (-a[1], a[0]); p0 = groups[i][0]
                    ofset = [(t[0]-p0[0])*n[0]+(t[1]-p0[1])*n[1] for t in groups[j][:2]]
                red(i, j, "|sin(açı farkı)| <= sin(0,25°) (parçalı çiftte <= 1°'ye kadar uç toleransı) ve iki ucun dik uzaklık farkı <= tol",
                    "PARALEL_DEGIL",
                    {"aci_farki_derece": math.degrees(math.asin(min(1.0, capraz))) if capraz is not None else None,
                     "uc_ofsetleri": ofset, "yanal_fark": sine * (lb if partial else max(la, lb))},
                    {"aci_derece": 0.25, "parcali_cift": fragmented_pair, "tol": tol})
            continue
        if (fragmented_pair
                and sine * min(la, lb) > math.sin(math.radians(0.25)) * min(la, lb) + noise
                and not _eslestirme_section_label_supports_partial_span(durum, i, j, rel)):
            if iz_ is not None:
                red(i, j, "parçalı çiftte açı farkı <= 0,25° veya kesit notu kısmi açıklığı destekliyor",
                    "PARCALI_CIFT_ACI_KESIT_NOTUSUZ",
                    {"aci_farki_derece": math.degrees(math.asin(min(1.0, sine)))},
                    {"aci_derece": 0.25})
            continue
        u,la,lb,d,lo,hi=rel; width=abs(d)
        overlap=min(la,hi)-max(0,lo)
        # An unrelated distant entity must not widen this pair's limits.
        en_min, en_max = genislik_sinirlari(durum.ayar.kiris_en_min, durum.ayar.kiris_en_max, coordinate_scale)
        if width > en_max:
            if iz_ is not None:
                red(i, j, "genislik <= kiris_en_max", "GENISLIK_UST_SINIRI_ASILDI",
                    {"genislik": width}, {"en_max": en_max})
            continue
        if width < en_min and not _eslestirme_label_supports_width(durum, i, j, rel, width):
            if iz_ is not None:
                red(i, j, "genislik >= kiris_en_min veya kesit notu bu genişliği belirtiyor",
                    "GENISLIK_ALT_SINIRIN_ALTINDA", {"genislik": width}, {"en_min": en_min})
            continue
        cap_limit=max(width,tol*2)
        # Rails whose ends are staggered by exactly the beam width sit on the
        # "<=" boundary; float noise (4e-14 relative on K100) decided the pair
        # only after scaling the drawing x10. Same relative band as eksen_uzat.
        cap_limit += cap_limit * 1e-4 + math.ulp(coordinate_scale) * 64
        cap_offsets=(abs(lo), abs(hi-la))
        if max(cap_offsets)>cap_limit:
            if min(cap_offsets)>cap_limit:
                if iz_ is not None:
                    red(i, j, "en az bir uç kaydırması <= kapak sınırı (max(genislik, 2 tol))",
                        "IKI_UC_KAYDIRILMIS", {"uc_kaydirmalari": list(cap_offsets), "genislik": width},
                        {"kapak_siniri": cap_limit})
                continue
            caps=_eslestirme_endpoint_caps(durum, i, j, rel)
            mismatched=0 if cap_offsets[0]>cap_limit else 1
            layer = (cizgi_katmanlari[groups[i][2][0]]
                     if cizgi_katmanlari and groups[i][2][0] < len(cizgi_katmanlari) else "")
            candidate_handles = {
                handle for index in groups[i][2] + groups[j][2]
                for handle in handles[index] if handle
            }
            section_cap = _eslestirme_section_label_supports_partial_span(durum, i, j, rel)
            if not (_eslestirme_t_birlesim_kapagi_destekli(durum, caps[mismatched], layer, candidate_handles)
                    or _eslestirme_cap_tek_kolonla_geometrik_destekli(durum, caps[mismatched])
                    or section_cap):
                if iz_ is not None:
                    red(i, j, "uç kaydırması <= kapak sınırı veya kaydırılan uç T birleşimi / tek kolon / kesit notuyla destekli",
                        "KAYDIRILMIS_UC_DESTEKSIZ", {"uc_kaydirmalari": list(cap_offsets), "genislik": width},
                        {"kapak_siniri": cap_limit})
                continue
        ratio = _ortusme_orani(overlap, max(la, lb), noise)
        # The exception handles unequal boundary lengths, not partial
        # overlaps: the shorter boundary must be contained within tolerance.
        if ratio < .8 and overlap < min(la, lb) - tol - noise:
            if iz_ is not None:
                red(i, j, "ortusme/max(boy) >= 0,8 veya kısa sınır uzun sınırın içinde",
                    "ORTUSME_YETERSIZ", {"ortusme_orani": ratio, "ortusme": overlap, "boylar": [la, lb]},
                    {"oran": 0.8, "tol": tol})
            continue
        pair_edges[(i,j)]=(rel,ratio)
        if iz_ is not None:
            hs, pts = _iz_grup(durum, i, j)
            if iz_.ilgili("kiris", hs, pts):
                iz_.kaydet("kiris", "cift_kenari", "cift_kabul", handles=hs, geometri=pts,
                           kosul="paralel, en_min <= genislik <= en_max, uçlar hizalı/destekli, örtüşme yeterli",
                           olculen={"genislik": width, "ortusme_orani": ratio, "uc_kaydirmalari": list(cap_offsets)},
                           esik={"en_min": en_min, "en_max": en_max, "kapak_siniri": cap_limit, "oran": 0.8})


def _eslestirme_resolve_conflicts(durum, options):
    """Add each group's pairing options; return the groups claimed by section evidence."""
    groups = durum.groups
    pair_edges = durum.pair_edges
    # A local section note may resolve a competing rail assignment at any
    # otherwise admissible beam width, but only when the note matches the
    # measured spacing and its anchor lies inside that strip. This evidence
    # cannot override a second equally supported edge or validate a physical
    # beam/scale.
    section_supported_edges = {
        edge for edge, (rel, _) in pair_edges.items()
        if _eslestirme_label_supports_width(durum, edge[0], edge[1], rel, abs(rel[3]))
    }

    contained_section_supported_edges = durum.contained_section_supported_edges = {
        edge for edge, (rel, _) in pair_edges.items()
        if _eslestirme_section_supports_contained_fragment_pair(durum, edge[0], edge[1], rel)
    }
    section_supported_by_group = [[] for _ in groups]
    for edge in section_supported_edges:
        i, j = edge
        section_supported_by_group[i].append(edge)
        section_supported_by_group[j].append(edge)
    preferred_section_edges = {
        edge for edge in section_supported_edges
        if (len(section_supported_by_group[edge[0]]) == 1
            and len(section_supported_by_group[edge[1]]) == 1)
    }
    # Number of contained edges touching edge (a, b), by inclusion-exclusion
    # over node degrees: touches(a) + touches(b) - touches(a and b). Same
    # count as summing over all edges, without the edges x edges loop.
    touching = durum.touching = defaultdict(int)
    for candidate in contained_section_supported_edges:
        for node in set(candidate):
            touching[node] += 1
    preferred_fragment_edges = {
        edge for edge in contained_section_supported_edges
        if _eslestirme_touching_count(durum, edge) == 1
    }
    preferred_section_edges |= preferred_fragment_edges
    preferred_section_groups = {
        index for edge in preferred_section_edges for index in edge
    }
    iz_ = _iz.etkin()
    for (i, j), (rel, ratio) in pair_edges.items():
        if ratio < .8 or i in preferred_section_groups or j in preferred_section_groups:
            if iz_ is not None and (i, j) not in preferred_section_edges:
                hs, pts = _iz_grup(durum, i, j)
                if iz_.ilgili("kiris", hs, pts):
                    iz_.kaydet("kiris", "cakisma_cozumu", "secenek_degil", handles=hs, geometri=pts,
                               kosul="ortusme_orani >= 0,8 ve iki grup da kesit notuyla tercih edilen başka bir çiftte değil",
                               olculen={"ortusme_orani": ratio,
                                        "kesit_notu_tercihli_grupta": i in preferred_section_groups or j in preferred_section_groups},
                               esik={"oran": 0.8},
                               neden="ORTUSME_ORANI_DUSUK" if ratio < .8 else "KESIT_NOTU_BASKA_CIFTI_TERCIH_ETTI")
            continue
        options[i].append((j, rel));options[j].append((i, rel))
        if iz_ is not None:
            hs, pts = _iz_grup(durum, i, j)
            if iz_.ilgili("kiris", hs, pts):
                iz_.kaydet("kiris", "cakisma_cozumu", "secenek", handles=hs, geometri=pts,
                           olculen={"ortusme_orani": ratio, "genislik": abs(rel[3])}, neden="CIFT_SECENEGI")
    for i, j in preferred_section_edges:
        rel, ratio = pair_edges[(i, j)]
        if ratio >= .8 or (i, j) in preferred_fragment_edges:
            options[i].append((j, rel));options[j].append((i, rel))
            if iz_ is not None:
                hs, pts = _iz_grup(durum, i, j)
                if iz_.ilgili("kiris", hs, pts):
                    iz_.kaydet("kiris", "cakisma_cozumu", "secenek", handles=hs, geometri=pts,
                               kosul="kesit notu bu genişliği tek çift için belirtiyor",
                               olculen={"ortusme_orani": ratio, "genislik": abs(rel[3])},
                               neden="KESIT_NOTU_TERCIHLI_CIFT")
        elif iz_ is not None:
            hs, pts = _iz_grup(durum, i, j)
            if iz_.ilgili("kiris", hs, pts):
                iz_.kaydet("kiris", "cakisma_cozumu", "secenek_degil", handles=hs, geometri=pts,
                           kosul="kesit notu tercihli çiftte ortusme_orani >= 0,8 veya içerilen parça çifti",
                           olculen={"ortusme_orani": ratio}, esik={"oran": 0.8},
                           neden="KESIT_NOTU_TERCIHLI_CIFT_ORTUSMESI_DUSUK")
    return preferred_section_groups


def _eslestirme_add_reciprocal_cap_options(durum, options, check_cancel):
    """Add the under-80 % pairs joined reciprocally between two column-supported caps."""
    tol = durum.tol
    pair_edges = durum.pair_edges
    # Under-80 pairs are admitted only as a unique, reciprocal orthogonal
    # connection between two endpoint caps independently supported by columns.
    witnesses={key:set() for key in pair_edges}
    # Spatial index of every edge's endpoint caps. connected_caps needs a
    # point of the other cap within tol of far_cap[0], so only caps with a
    # point in the 3x3 cells around it can connect (cell = tol). Caps with
    # non-finite coordinates are always candidates, and a non-finite query
    # scans every edge, as before. witnesses is a set: order is irrelevant.
    all_caps={edge:_eslestirme_endpoint_caps(durum, edge[0],edge[1],rel) for edge,(rel,_) in pair_edges.items()}
    cap_cell=durum.cap_cell=tol if tol>0 and math.isfinite(tol) else None
    cap_grid=durum.cap_grid={}; cap_always=durum.cap_always=set()
    for edge,edge_caps in all_caps.items():
        for edge_cap in edge_caps:
            for point in edge_cap:
                if cap_cell is None or not (math.isfinite(point[0]) and math.isfinite(point[1])):
                    cap_always.add(edge); continue
                cap_grid.setdefault((math.floor(point[0]/cap_cell),math.floor(point[1]/cap_cell)),set()).add(edge)
    edge_order=durum.edge_order={edge:index for index,edge in enumerate(pair_edges)}

    for edge_index, (edge, (rel, _)) in enumerate(pair_edges.items()):
        if edge_index % 64 == 0:
            check_cancel()
        i,j=edge; caps=all_caps[edge]; u=rel[0]
        for cap_index,cap in enumerate(caps):
            near_center=_eslestirme_supported_center(durum, cap)
            if near_center is None: continue
            far_cap=caps[1-cap_index]
            for other in _eslestirme_cap_candidates(durum, far_cap[0]):
                other_rel=pair_edges[other][0]
                if other==edge or set(edge)&set(other): continue
                k,l=other; v=other_rel[0]
                if abs(u[0]*v[0]+u[1]*v[1])>math.sin(math.radians(.25)): continue
                if abs(abs(rel[3])-abs(other_rel[3]))>tol: continue
                other_caps=all_caps[other]
                for other_cap_index,other_cap in enumerate(other_caps):
                    if not _eslestirme_connected_caps(durum, far_cap,other_cap): continue
                    far_center=_eslestirme_supported_center(durum, other_caps[1-other_cap_index])
                    if far_center is None or math.dist(near_center,far_center)<=max(abs(rel[3]),abs(other_rel[3])):
                        continue
                    witnesses[edge].add((other,cap_index,other_cap_index,near_center,far_center))

    iz_ = _iz.etkin()
    for edge,(rel,ratio) in pair_edges.items():
        if ratio>=.8 or len(witnesses[edge])!=1: continue
        other,cap_index,other_cap_index,near_center,far_center=next(iter(witnesses[edge]))
        reverse=witnesses.get(other,set())
        reverse_witness=next(iter(reverse)) if len(reverse)==1 else None
        if (reverse_witness is not None and reverse_witness[0]==edge
                and reverse_witness[3]==far_center and reverse_witness[4]==near_center):
            i,j=edge
            options[i].append((j,rel));options[j].append((i,rel))
            if iz_ is not None:
                hs, pts = _iz_grup(durum, i, j)
                if iz_.ilgili("kiris", hs, pts):
                    iz_.kaydet("kiris", "karsilikli_kapak", "secenek", handles=hs, geometri=pts,
                               kosul="ortusme_orani < 0,8 ama iki kolon destekli uç arasında tekil ve karşılıklı dik bağlantı",
                               olculen={"ortusme_orani": ratio, "kolon_merkezleri": [near_center, far_center]},
                               neden="KARSILIKLI_KOLON_KAPAGI")


def _cift_ekseni(first, rel):
    """Use the face that defined the stations even if selection visits its mate first."""
    u, length, _, d, lo, hi = rel
    p = _cift_baslangici(first, u)

    def point(t):
        return p[0]+u[0]*t-u[1]*d/2, p[1]+u[1]*t+u[0]*d/2
    return point(max(0, lo)), point(min(length, hi))


def _eslestirme_select_pairs(durum, options, preferred_section_groups):
    """Choose the pairs and build their axes and source handle lists."""
    handles = durum.handles
    analysis_handles = durum.analysis_handles
    groups = durum.groups
    tol = durum.tol
    pair_edges = durum.pair_edges
    # A complete, equal-span boundary pair is stronger than partial-overlap
    # alternatives that merely happen to fall inside the beam-width band.
    # Keep this preference deliberately narrow: both endpoints must have one
    # and only one fully coextensive partner. Competing equal-span pairs remain
    # ambiguous, and partial pairs still use the reciprocal/support rules.
    coextensive = {}
    for edge, (rel, _) in pair_edges.items():
        _, la, lb, _, lo, hi = rel
        limit = tol + _uzunluk_hatasi(*groups[edge[0]][:2], *groups[edge[1]][:2])
        if max(abs(la - lb), abs(lo), abs(hi - la)) <= limit:
            coextensive[edge] = rel
    coextensive_by_group = [[] for _ in groups]
    for edge, rel in coextensive.items():
        i, j = edge
        coextensive_by_group[i].append((j, rel))
        coextensive_by_group[j].append((i, rel))
    preferred_pairs = []
    for (i, j), rel in coextensive.items():
        if (len(coextensive_by_group[i]) == 1
                and len(coextensive_by_group[j]) == 1
                and i not in preferred_section_groups
                and j not in preferred_section_groups):
            preferred_pairs.append((i, j, rel))

    iz_ = _iz.etkin()

    def alternatives(index):
        # tracing only: the pairing options a group had, by partner handles
        return [{"es_handles": _iz_grup(durum, other)[0], "genislik": abs(other_rel[3])}
                for other, other_rel in options[index]]

    paired=set(); axes=[]; sources=[]; analysis_sources=[]
    for i, j, rel in preferred_pairs:
        axes.append(_cift_ekseni(groups[i], rel))
        sources.append([h for k in groups[i][2]+groups[j][2] for h in handles[k]])
        analysis_sources.append([h for k in groups[i][2]+groups[j][2] for h in analysis_handles[k]])
        paired.update((i,j))
        if iz_ is not None:
            hs, pts = _iz_grup(durum, i, j)
            if iz_.ilgili("kiris", hs, pts):
                iz_.kaydet("kiris", "cift_secimi", "eslesti", handles=hs, geometri=list(axes[-1]),
                           kosul="iki sınır boyca tam örtüşüyor ve her birinin tek tam örtüşen eşi var",
                           olculen={"genislik": abs(rel[3])}, neden="TAM_ORTUSEN_TEKIL_CIFT",
                           ek={"secenekler_i": alternatives(i), "secenekler_j": alternatives(j)})
    for i, candidates in enumerate(options):
        if i in paired:
            continue
        if len(candidates)!=1:
            if iz_ is not None:
                hs, pts = _iz_grup(durum, i)
                if iz_.ilgili("kiris", hs, pts):
                    iz_.kaydet("kiris", "cift_secimi", "cift_secilmedi", handles=hs, geometri=pts,
                               kosul="grubun tam bir çift seçeneği var", olculen={"secenek_sayisi": len(candidates)},
                               esik={"secenek_sayisi": 1},
                               neden="CIFT_SECENEGI_YOK" if not candidates else "BIRDEN_FAZLA_CIFT_SECENEGI",
                               ek={"secenekler": alternatives(i)})
            continue
        j,rel=candidates[0]
        if j in paired or len(options[j])!=1:
            if iz_ is not None:
                hs, pts = _iz_grup(durum, i, j)
                if iz_.ilgili("kiris", hs, pts):
                    iz_.kaydet("kiris", "cift_secimi", "cift_secilmedi", handles=hs, geometri=pts,
                               kosul="eşin de tek seçeneği var ve eş başka çiftte değil",
                               olculen={"es_eslesmis": j in paired, "es_secenek_sayisi": len(options[j])},
                               neden="ES_BASKA_CIFTTE" if j in paired else "ESIN_BIRDEN_FAZLA_SECENEGI",
                               ek={"es_secenekleri": alternatives(j)})
            continue
        axes.append(_cift_ekseni(groups[i] if (i, j) in pair_edges else groups[j], rel))
        sources.append([h for k in groups[i][2]+groups[j][2] for h in handles[k]])
        analysis_sources.append([h for k in groups[i][2]+groups[j][2] for h in analysis_handles[k]])
        paired.update((i,j))
        if iz_ is not None:
            hs, pts = _iz_grup(durum, i, j)
            if iz_.ilgili("kiris", hs, pts):
                iz_.kaydet("kiris", "cift_secimi", "eslesti", handles=hs, geometri=list(axes[-1]),
                           kosul="iki grubun da tek seçeneği birbiri", olculen={"genislik": abs(rel[3])},
                           neden="TEKIL_KARSILIKLI_SECENEK")
    return paired, axes, sources, analysis_sources


def _parcalari_ve_ciftleri_bul(cizgiler, handles, ayar, merkezler, analysis_handles=None,
                               destek_cizgileri=None, cizgi_katmanlari=None, _olcum=None,
                               iptal_kontrol=None, kaynak_kiris_etiketleri=None):
    """Yalnız kısa uç boşluğu olan eş doğrultulu parçaları ve tekil çiftleri bul."""
    def check_cancel():
        if iptal_kontrol is not None and iptal_kontrol():
            raise AnalizIptalEdildi(_m("Kiriş parçaları işlenirken analiz iptal edildi"))

    analysis_handles = analysis_handles if analysis_handles is not None else handles
    durum = _EslestirmeDurumu(cizgiler, handles, ayar, merkezler, analysis_handles,
                              destek_cizgileri, cizgi_katmanlari, iptal_kontrol,
                              kaynak_kiris_etiketleri)
    durum.groups = [(p, q, [i]) for i, (p, q) in enumerate(durum.cizgiler)]
    durum.tol = max(durum.ayar.tol_uc, 1e-9)
    # Width limits with a floating-point allowance only (pafta.geometri).
    durum.en_min, durum.en_max = genislik_sinirlari(
        durum.ayar.kiris_en_min, durum.ayar.kiris_en_max,
        koordinat_buyuklugu(point for line in durum.cizgiler for point in line))
    merge_started = time.perf_counter() if _olcum is not None else None

    durum.parsed_width_labels = {}
    durum.parsed_fragment_labels = {}
    durum.parsed_anchor_labels = None
    durum.width_indexes = {}
    durum.center_index = None

    # Adjacent fragments can only merge when an endpoint of each segment is
    # nearby. Index endpoints rather than repeatedly comparing and rebuilding
    # every growing group. A local fallback handles extreme coordinate/tol
    # ratios that cannot be safely represented as finite grid indices.
    parent = list(range(len(durum.groups)))
    def find(index):
        while parent[index] != index:
            parent[index] = parent[parent[index]]
            index = parent[index]
        return index
    def union(first, second):
        a, b = find(first), find(second)
        if a != b:
            parent[max(a, b)] = min(a, b)
    durum.origin_x = min((min(p[0], q[0]) for p, q, _ in durum.groups), default=0.0)
    durum.origin_y = min((min(p[1], q[1]) for p, q, _ in durum.groups), default=0.0)
    candidate_pairs = _eslestirme_endpoint_candidates(durum, check_cancel)

    _eslestirme_index_support_lines(durum)

    durum.support_label_cache = {}
    # A pure function of two rail handles (rails and labels do not change
    # during pairing); 56 million repeated calls on a dense 10k-entity sheet.
    durum.crossing_width_cache = {}

    # Source beam labels indexed once per layer and sorted by x. On large
    # sheets (G02) every fragment pair scanned every label, repeatedly for the
    # same fragment: 174 of 197 profiled seconds. The bisect window is only a
    # conservative prefilter; each label still passes the original test.
    durum.label_index = {}

    durum.local_id_cache = {}

    durum.witness_grid_state = {}

    gap_candidates = _eslestirme_bridge_gaps(durum, find, union, check_cancel)

    merged_groups = _eslestirme_merge_fragments(
        durum, candidate_pairs, gap_candidates, find, union, check_cancel)
    durum.groups = merged_groups
    if _olcum is not None:
        _olcum["parca_birlestirme_s"] = time.perf_counter() - merge_started
        pair_started = time.perf_counter()
    options=[[] for _ in durum.groups]
    durum.pair_edges={}

    _eslestirme_build_pair_edges(durum, check_cancel)

    preferred_section_groups = _eslestirme_resolve_conflicts(durum, options)

    _eslestirme_add_reciprocal_cap_options(durum, options, check_cancel)

    paired, axes, sources, analysis_sources = _eslestirme_select_pairs(
        durum, options, preferred_section_groups)
    # A boundary shared by two beams in line (ribbed slab, P001 KB10/KB11) is
    # one long rail with a partner per beam, but each group takes a single
    # partner above. An unpaired group may still pair with the free part of
    # such a rail when exactly one section label of the gap width sits in the
    # strip between them and the rail's existing partners do not overlap it.
    if durum.kaynak_kiris_etiketleri and durum.cizgi_katmanlari:
        _shared_rail_pairs(durum.groups, durum.handles, durum.analysis_handles, paired, axes, sources,
                           analysis_sources, durum, durum.ayar, durum.tol, durum.cizgi_katmanlari,
                           durum.kaynak_kiris_etiketleri)
    remaining=[g for i,g in enumerate(durum.groups) if i not in paired]
    iz_ = _iz.etkin()
    if iz_ is not None:
        for index in range(len(durum.groups)):
            if index in paired:
                continue
            hs, pts = _iz_grup(durum, index)
            if iz_.ilgili("kiris", hs, pts):
                iz_.kaydet("kiris", "eslestirme_sonu", "elendi", handles=hs, geometri=pts,
                           kosul="grup bir kiriş çiftine girdi", neden="KIRIS_TEK_CIZGI_BELIRSIZ",
                           ek={"not": "eşsiz sınır tek çizgi BELIRSIZ adayı olur; nedenler önceki "
                                      "cift_kenari / cakisma_cozumu / cift_secimi kayıtlarında"})
    if _olcum is not None:
        _olcum["kirs_eslestirme_s"] = time.perf_counter() - pair_started
        _olcum["geometrik_cift_adedi"] = len(axes)
        _olcum["birlesmis_parca_grubu"] = len(durum.groups)
    return axes, sources, remaining, sum(len(durum.groups[i][2]) for i in paired), analysis_sources


def _shared_rail_pairs(groups, handles, analysis_handles, paired, axes, sources,
                       analysis_sources, durum, ayar, tol, layers, labels):
    """Pair an unpaired boundary with the free span of a shared rail (docs §40).

    Narrow on purpose: same layer, parallel at a legal beam width, the group
    lies on the rail for at least 80 % of its own length, the rail's existing
    partners do not overlap that span, and exactly one section label whose
    width matches sits in the strip between them. Exactly one such rail.
    """
    def layer_of(index):
        k = groups[index][2][0]
        return layers[k].casefold() if k < len(layers) and layers[k] else ""

    def stations_on(rail, other):
        rel = _eslestirme_relation(durum, groups[rail], groups[other], allow_fragment_direction_tolerance=True)
        if rel is None:
            return None
        u, la, lb, d, lo, hi = rel
        return rel, min(lo, hi), max(lo, hi)

    # Existing partners per group, from the pairs already made.
    partner_spans = {}
    handle_group = {}
    for index, group in enumerate(groups):
        for k in group[2]:
            for h in handles[k] if isinstance(handles[k], (list, tuple)) else (handles[k],):
                handle_group[h] = index
    for pair_sources in sources:
        members = sorted({handle_group[h] for h in pair_sources if h in handle_group})
        if len(members) == 2:
            a, b = members
            partner_spans.setdefault(a, []).append(b)
            partner_spans.setdefault(b, []).append(a)

    label_rows = []
    for label in labels:
        try:
            anchors = [tuple(float(v) for v in label.get("wcs", ()))]
            if label.get("wcs_orta") is not None:
                anchors.append(tuple(float(v) for v in label["wcs_orta"]))
            widths = [float(v) for v in (label.get("section_dimensions_ham")
                                         or (label.get("section_width_ham", 0.0),)) if v]
            height = max(0.0, float(label.get("height", 0.0) or 0.0))
        except (TypeError, ValueError, OverflowError):
            continue
        if widths:
            label_rows.append((str(label.get("layer", "")).casefold(), anchors, widths, height,
                               str(label.get("label_identity") or label.get("identity")
                                   or label.get("handle") or "").casefold()))
    if not label_rows:
        return
    # Rows per layer, in their original order, with an index by stated width:
    # every (group, rail) candidate tested every label of the sheet.
    rows_by_layer = {}
    for row in label_rows:
        rows_by_layer.setdefault(row[0], []).append(row)
    width_index_by_layer = {}

    unpaired = [i for i in range(len(groups)) if i not in paired]
    new_pairs = []
    iz_ = _iz.etkin()
    for g in unpaired:
        layer = layer_of(g)
        if not layer:
            continue
        found = []
        a, b, _ = groups[g]
        middle = ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
        # A rail covering 80 % of the group covers its middle, so it passes
        # within one beam width of that point: only those groups are tried.
        for r in _eslestirme_witness_groups_near(durum, middle, ayar.kiris_en_max + 3 * tol):
            if r == g or layer_of(r) != layer:
                continue
            got = stations_on(r, g)
            if got is None:
                continue
            rel, g_lo, g_hi = got
            u, la, lb, d, lo, hi = rel
            en_min, en_max = genislik_sinirlari(
                ayar.kiris_en_min, ayar.kiris_en_max, koordinat_buyuklugu((a, b, *groups[r][:2])))
            if not en_min <= abs(d) <= en_max:
                continue
            start, end = max(0.0, g_lo), min(la, g_hi)
            if _ortusme_orani(end - start, lb, _uzunluk_hatasi(a, b, *groups[r][:2])) < 0.8:
                continue
            blocked = False
            for other in partner_spans.get(r, ()):
                other_got = stations_on(r, other)
                if other_got is None:
                    continue
                _, o_lo, o_hi = other_got
                if min(end, o_hi) - max(start, o_lo) > tol:
                    blocked = True
                    break
            if blocked:
                continue
            p = groups[r][0]
            normal = (-u[1], u[0])
            ids = set()
            rows = _eslestirme_rows_stating_width(
                width_index_by_layer, layer, rows_by_layer.get(layer, ()), abs(d), tol)
            for lab_layer, anchors, widths, height, ident in rows:
                if lab_layer != layer or min(abs(w - abs(d)) for w in widths) > tol:
                    continue
                for point in anchors:
                    if len(point) < 2:
                        continue
                    dx, dy = point[0] - p[0], point[1] - p[1]
                    station = dx * u[0] + dy * u[1]
                    lateral = dx * normal[0] + dy * normal[1]
                    # One beam width of slack along the member, as for the
                    # fragment witness above: a tag starting just before the
                    # first pocket end still writes its body over the strip.
                    if (start - abs(d) <= station <= end + abs(d)
                            and abs(lateral - d / 2.0) <= max(height / 2.0, tol) + tol):
                        ids.add(ident)
                        break
            if len(ids) == 1:
                found.append((r, rel, start, end))
        if len(found) != 1:
            if iz_ is not None and found:
                hs, pts = _iz_grup(durum, g)
                if iz_.ilgili("kiris", hs, pts):
                    iz_.kaydet("kiris", "ortak_ray", "cift_secilmedi", handles=hs, geometri=pts,
                               kosul="tam bir ortak ray (aynı katman, yasal genişlik, %80 örtüşme, şeritte tek kesit notu)",
                               olculen={"ray_sayisi": len(found)}, esik={"ray_sayisi": 1},
                               neden="BIRDEN_FAZLA_ORTAK_RAY",
                               ek={"raylar": [_iz_grup(durum, item[0])[0] for item in found]})
            continue
        new_pairs.append((g, *found[0]))
    # A span claimed by two different partners has no unique assignment.
    # Resolve the whole set before emitting anything: a first-wins loop
    # silently selects a different beam when the file order is reversed.
    rail_spans = defaultdict(list)
    for g, r, _, start, end in new_pairs:
        rail_spans[r].append((start, end, g))
    conflicts = set()
    for r, spans in rail_spans.items():
        limit = tol + _uzunluk_hatasi(*groups[r][:2])
        furthest = None
        for start, end, g in sorted(spans):
            if end - start <= limit:
                continue
            if furthest is not None and furthest[0] - start > limit:
                conflicts.update((g, furthest[1]))
            if furthest is None or end > furthest[0]:
                furthest = end, g
    for g, r, rel, start, end in new_pairs:
        if g in conflicts:
            if iz_ is not None:
                hs, pts = _iz_grup(durum, r, g)
                if iz_.ilgili("kiris", hs, pts):
                    iz_.kaydet("kiris", "ortak_ray", "cift_secilmedi", handles=hs, geometri=pts,
                               neden="ORTAK_RAY_CAKISAN_ACIKLIK", olculen={"aciklik": [start, end]})
            continue
        u, la, lb, d, lo, hi = rel
        p = groups[r][0]
        n = (-u[1], u[0])
        axes.append(((p[0] + u[0] * start + n[0] * d / 2, p[1] + u[1] * start + n[1] * d / 2),
                     (p[0] + u[0] * end + n[0] * d / 2, p[1] + u[1] * end + n[1] * d / 2)))
        sources.append([h for k in groups[r][2] + groups[g][2] for h in handles[k]])
        analysis_sources.append([h for k in groups[r][2] + groups[g][2] for h in analysis_handles[k]])
        paired.add(g)
        if iz_ is not None:
            hs, pts = _iz_grup(durum, r, g)
            if iz_.ilgili("kiris", hs, pts):
                en_min, en_max = genislik_sinirlari(
                    ayar.kiris_en_min, ayar.kiris_en_max, koordinat_buyuklugu((*groups[g][:2], *groups[r][:2])))
                iz_.kaydet("kiris", "ortak_ray", "eslesti", handles=hs, geometri=list(axes[-1]),
                           kosul="eşsiz grup, ortak rayın serbest açıklığıyla; şeritte genişliği tutan tek kesit notu",
                           olculen={"genislik": abs(d), "aciklik": [start, end]}, esik={"en_min": en_min, "en_max": en_max},
                           neden="ORTAK_RAY_SERBEST_ACIKLIGI")
        paired.add(r)
