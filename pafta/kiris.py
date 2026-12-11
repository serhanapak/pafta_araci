import math
from bisect import bisect_left, bisect_right
from collections import defaultdict
import re
import statistics
import time
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from ezdxf import bbox as ezdxf_bbox
from ezdxf.addons import text2path
from ezdxf.fonts import fonts as ezdxf_fonts
# A machine without any TrueType font (bare Wine bottle, minimal Linux server)
# cannot measure glyphs: the label envelope is then unknown, as for any other
# unmeasurable text, instead of the whole analysis stopping.
from ezdxf.fonts.font_manager import FontNotFoundError
from pafta.hata import AnalizIptalEdildi, Bulgu
from pafta.isaret import appid_tanimla, isaretle, uretilenleri_temizle, ISARET_KIRIS_EKSEN
from pafta.geometri import (
    genislik_sinirlari, koordinat_buyuklugu, metin_sorgusu, metin_wcs_noktasi, mtext_duz_metni,
    ortogonal_poligon_ozellikleri)
from pafta.baglam import source_text_context
from pafta.ortak import (
    katmandakiler,
    kose_listesi,
    kose_listesi_wcs,
    eksen_uzat,
    EKSEN_KATMAN,
)
from pafta.dil import _m, _mf
from pafta.onbellek import yuva
from pafta import yonetmelik as _yonetmelik
from pafta import blok_gezgini as _bg

# Block report of the direct path (KIRIS_INSERT_TEMSILI_INCELENMEDI): every
# definition under a reference is walked (no depth limit, as before), nothing
# is left out for being invisible or clipped, and every reference is announced
# so that its own scale factors can be read.
_BLOK_RAPORU = _bg.Politika(azami_derinlik=10 ** 9, gorunmezleri_atla=False, kirpilmisi_atla=False,
                            referanslari_bildir=True, kopyasiz=True,
                            turler=frozenset({"LINE", "LWPOLYLINE", "POLYLINE", "HATCH"}))


@dataclass
class KirisAnalizSonucu:
    cizgiler: list[tuple[tuple[float, float], tuple[float, float]]] = field(default_factory=list)
    eksenler: list[tuple[tuple[float, float], tuple[float, float]]] = field(default_factory=list)
    tek_cizgiler: list[tuple[tuple[float, float], tuple[float, float]]] = field(default_factory=list)
    nihai_kirisler: list[tuple[tuple[float, float], tuple[float, float]]] = field(default_factory=list)
    eslesen_cizgi_sayisi: int = 0
    yakalanan_uc_sayisi: int = 0
    cakisik_silinen_sayisi: int = 0
    sifir_boy_silinen_sayisi: int = 0
    kolon_disi_uc_sayisi: int = 0
    egik_kiris_sayisi: int = 0
    bulgular: list[Bulgu] = field(default_factory=list)
    guvenilir_adaylar: list[dict] = field(default_factory=list)
    belirsiz_adaylar: list[dict] = field(default_factory=list)
    aks_sembolleri: list[dict] = field(default_factory=list)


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
        "local_id_cache", "witness_grid_state", "peer_midpoint_grid", "parsed_fragment_labels",
        # pair edges and the endpoint cap index
        "pair_edges", "touching", "contained_section_supported_edges",
        "cap_cell", "cap_grid", "cap_always", "edge_order",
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


def _eslestirme_relation(durum, a, b, allow_fragment_direction_tolerance=False):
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
    if abs(u[0]*v[1]-u[1]*v[0]) > angular_sine:
        return None
    n=(-u[1],u[0]); perp=lambda t:(t[0]-p[0])*n[0]+(t[1]-p[1])*n[1]
    d1,d2=perp(r),perp(s)
    if abs(d1-d2)>tol:
        return None
    t1=(r[0]-p[0])*u[0]+(r[1]-p[1])*u[1]
    t2=(s[0]-p[0])*u[0]+(s[1]-p[1])*u[1]
    lo,hi=sorted((t1,t2))
    return u,la,lb,(d1+d2)/2,lo,hi


def _eslestirme_labels_near(rows, xs, p, q, envelope):
    margin = envelope * 1.01 + 1e-9 * max(1.0, abs(p[0]), abs(q[0]), abs(p[1]), abs(q[1]))
    x0, x1 = min(p[0], q[0]) - margin, max(p[0], q[0]) + margin
    y0, y1 = min(p[1], q[1]) - margin, max(p[1], q[1]) + margin
    for row in rows[bisect_left(xs, x0):bisect_right(xs, x1)]:
        if y0 <= row[1] <= y1:
            yield row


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
    p = groups[first_index][0]
    normal = (-u[1], u[0])
    center_offset = signed_offset / 2.0
    # The label fields below depend on the label only: parsed once and
    # grouped by layer (G02: 279 741 calls re-parsed every label).
    if not parsed_width_labels:
        for label in kaynak_kiris_etiketleri:
            layer_key = str(label.get("layer", "")).casefold()
            try:
                point = tuple(float(value) for value in label.get("wcs", ()))
                dimensions = label.get("section_dimensions_ham") or (
                    label.get("section_width_ham", 0.0),
                )
                section_widths = tuple(float(value) for value in dimensions if value is not None)
                text_height = max(0.0, float(label.get("height", 0.0) or 0.0))
            except (TypeError, ValueError, OverflowError):
                continue
            if (len(point) < 2 or not all(math.isfinite(value) for value in point[:2])
                    or not section_widths or not all(math.isfinite(value) and value > 0
                                                     for value in section_widths)):
                continue
            parsed_width_labels.setdefault(layer_key, []).append(
                (label, point, section_widths, text_height))
        parsed_width_labels.setdefault(None, [])  # marks the cache as built
    for label, point, section_widths, text_height in parsed_width_labels.get(first_layer.casefold(), ()):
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
    """Return true for a contained, width-labelled boundary interruption."""
    cizgi_katmanlari = durum.cizgi_katmanlari
    kaynak_kiris_etiketleri = durum.kaynak_kiris_etiketleri
    groups = durum.groups
    tol = durum.tol
    en_min = durum.en_min
    en_max = durum.en_max
    u, la, lb, signed_width, lo, hi = rel
    width = abs(signed_width)
    overlap = min(la, hi) - max(0.0, lo)
    if (not en_min <= width <= en_max
            or overlap < min(la, lb) - tol or not cizgi_katmanlari):
        return False
    first_source, second_source = groups[i][2][0], groups[j][2][0]
    layer = cizgi_katmanlari[first_source]
    if cizgi_katmanlari[second_source].casefold() != layer.casefold():
        return False
    p, normal = groups[i][0], (-u[1], u[0])
    run_start, run_end = max(0.0, lo), min(la, hi)
    identities = set()
    for label in kaynak_kiris_etiketleri or ():
        if str(label.get("layer", "")).casefold() != layer.casefold():
            continue
        try:
            point = tuple(float(value) for value in label.get("wcs", ()))
            dimensions = label.get("section_dimensions_ham") or (
                label.get("section_width_ham", 0.0),
            )
            widths = [float(value) for value in dimensions if value is not None]
            height = max(0.0, float(label.get("height", 0.0) or 0.0))
        except (TypeError, ValueError, OverflowError):
            continue
        if (len(point) < 2 or not all(math.isfinite(value) for value in point[:2])
                or not widths or min(abs(value - width) for value in widths) > tol):
            continue
        dx, dy = point[0] - p[0], point[1] - p[1]
        station = dx * u[0] + dy * u[1]
        lateral = dx * normal[0] + dy * normal[1]
        if (run_start - width <= station <= run_end + width
                and abs(lateral - signed_width / 2.0) <= max(height / 2.0, tol) + tol):
            identities.add(str(label.get("identity") or label.get("handle") or "").casefold())
    return len(identities) == 1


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
    p = groups[i][0]
    normal = (-u[1], u[0])
    run_start, run_end = max(0.0, lo), min(la, hi)
    identities = set()
    # Label fields depend on the label only: parsed once, grouped by layer.
    if not parsed_fragment_labels:
        for label in kaynak_kiris_etiketleri or ():
            layer_key = str(label.get("layer", "")).casefold()
            try:
                point = tuple(float(value) for value in label.get("wcs", ()))
                dimensions = label.get("section_dimensions_ham") or (
                    label.get("section_width_ham", 0.0),
                )
                section_widths = [float(value) for value in dimensions if value is not None]
                height = max(0.0, float(label.get("height", 0.0) or 0.0))
            except (TypeError, ValueError, OverflowError):
                continue
            if len(point) < 2 or not all(math.isfinite(value) for value in point[:2]) or not section_widths:
                continue
            parsed_fragment_labels.setdefault(layer_key, []).append((label, point, section_widths, height))
        parsed_fragment_labels.setdefault(None, [])  # marks the cache as built
    for label, point, section_widths, height in parsed_fragment_labels.get(layer.casefold(), ()):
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
    search_radius = min(gap_width / 2, ayar.kiris_en_max / 2)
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
            if (-height <= station <= length + height
                    and perpendicular <= max(height, tol)):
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
            if overlap >= .8 * max(la, lb):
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
        for label in kaynak_kiris_etiketleri:
            if str(label.get("layer", "")).casefold() != first_layer.casefold():
                continue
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
            if (not section_widths
                    or min(abs(section_width - width) for section_width in section_widths) > tol):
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
    ayar = durum.ayar
    merkezler = durum.merkezler
    tol = durum.tol
    radius = ayar.kiris_en_max / 2 + tol
    matches = {
        tuple(center) for center in merkezler
        if max(math.dist(cap[0], center), math.dist(cap[1], center)) <= radius
    }
    return len(matches) == 1


def _eslestirme_candidate_group_pairs(durum):
    """Angle/normal-offset broad phase; exact relation tests remain authoritative."""
    ayar = durum.ayar
    groups = durum.groups
    tol = durum.tol
    angle_step = math.radians(0.25)
    angle_bins = max(1, math.ceil(math.pi / angle_step))
    offset_step = max(ayar.kiris_en_max + 2 * tol, 1e-9)
    buckets = {}
    for index, (p, q, _) in enumerate(groups):
        u, length = _eslestirme_geometry(p, q)
        if u is None or length <= 0:
            continue
        angle = math.atan2(u[1], u[0]) % math.pi
        angle_bin = min(angle_bins - 1, int(angle / angle_step))
        normal = (-u[1], u[0])
        midpoint = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        # The normal is sign-ambiguous because a CAD line is unoriented.
        # Absolute projection gives both endpoint orders the same bucket
        # without a tolerance that can flip at near-horizontal/vertical
        # slopes. Exact signed distance is still checked by relation().
        offset = abs(midpoint[0] * normal[0] + midpoint[1] * normal[1])
        offset_bin = math.floor(offset / offset_step)
        # Keep the established ±0.25° neighborhood for ordinary lines.
        # Fragment groups may inspect a wider broad-phase band, but they
        # still need the endpoint-tolerance angular test, section spacing,
        # overlap and label evidence before they can pair.
        for angle_neighbor in {(angle_bin + delta) % angle_bins for delta in range(-4, 5)}:
            for offset_neighbor in range(offset_bin - 2, offset_bin + 3):
                for other in buckets.get((angle_neighbor, offset_neighbor), ()):
                    angle_distance = abs(angle_neighbor - angle_bin)
                    angle_distance = min(angle_distance, angle_bins - angle_distance)
                    if (angle_distance > 1
                            and len(groups[other][2]) == 1
                            and len(groups[index][2]) == 1):
                        continue
                    yield other, index
        buckets.setdefault((angle_bin, offset_bin), []).append(index)


def _eslestirme_touching_count(durum, edge):
    touching = durum.touching
    contained_section_supported_edges = durum.contained_section_supported_edges
    a, b = edge
    if a == b:
        return touching[a]
    both = sum(1 for candidate in ((a, b), (b, a)) if candidate in contained_section_supported_edges)
    return touching[a] + touching[b] - both


def _eslestirme_supported_center(durum, cap):
    ayar = durum.ayar
    merkezler = durum.merkezler
    tol = durum.tol
    radius=ayar.kiris_en_max/2+tol
    matches={tuple(c) for c in merkezler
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
    for candidate_index, (i, j) in enumerate(sorted(gap_candidates)):
        if candidate_index % 128 == 0:
            check_cancel()
        if (find(i) != find(j)
                and not _eslestirme_ayri_kiris_etiketi_olan_parcalar(durum, i, j)
                and (_eslestirme_t_birlesiminde_sinir_devami(durum, i, j)
                     or _eslestirme_section_supported_fragment_continuation(durum, i, j))):
            union(i, j)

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
        first = groups[members[0]]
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
    for candidate_index, (i, j) in enumerate(sorted(candidate_pairs | gap_candidates)):
        if candidate_index % 128 == 0:
            check_cancel()
        rel = _eslestirme_relation(durum, groups[i], groups[j])
        if rel is None:
            continue
        u, la, _, d, lo, hi = rel
        gap = max(lo - la, -hi, 0)
        overlap = min(la, hi) - max(0, lo)
        if overlap > tol:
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
            duplicate_tolerance = max(tol * 0.1, 1e-12)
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
            continue
        if abs(d) > tol or gap > tol:
            continue
        joint = groups[i][1] if lo >= la - tol else groups[i][0]
        if any(math.dist(joint, c) <= ayar.kiris_en_max / 2 + tol for c in merkezler):
            continue
        union(i, j)

    components = {}
    for index in range(len(groups)):
        if index % 128 == 0:
            check_cancel()
        components.setdefault(find(index), []).append(index)
    merged_groups = []
    for members in components.values():
        members.sort()
        first = groups[members[0]]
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
    return merged_groups


def _eslestirme_build_pair_edges(durum, check_cancel):
    """Fill pair_edges with every admissible parallel pair of merged groups."""
    handles = durum.handles
    cizgi_katmanlari = durum.cizgi_katmanlari
    groups = durum.groups
    tol = durum.tol
    en_min = durum.en_min
    en_max = durum.en_max
    pair_edges = durum.pair_edges
    for candidate_index, (i, j) in enumerate(_eslestirme_candidate_group_pairs(durum)):
        if candidate_index % 128 == 0:
            check_cancel()
        fragmented_pair = len(groups[i][2]) > 1 or len(groups[j][2]) > 1
        rel = _eslestirme_relation(durum, groups[i], groups[j], allow_fragment_direction_tolerance=fragmented_pair)
        if rel is None:
            continue
        other_u, _ = _eslestirme_geometry(groups[j][0], groups[j][1])
        if (fragmented_pair and other_u is not None
                and abs(rel[0][0] * other_u[1] - rel[0][1] * other_u[0])
                    > math.sin(math.radians(0.25))
                and not _eslestirme_section_label_supports_partial_span(durum, i, j, rel)):
            continue
        u,la,lb,d,lo,hi=rel; width=abs(d)
        overlap=min(la,hi)-max(0,lo)
        if width > en_max:
            continue
        if width < en_min and not _eslestirme_label_supports_width(durum, i, j, rel, width):
            continue
        cap_limit=max(width,tol*2)
        # Rails whose ends are staggered by exactly the beam width sit on the
        # "<=" boundary; float noise (4e-14 relative on K100) decided the pair
        # only after scaling the drawing x10. Same relative band as eksen_uzat.
        coordinate_scale = max(abs(c) for point in (*groups[i][:2], *groups[j][:2]) for c in point)
        cap_limit += cap_limit * 1e-4 + math.ulp(coordinate_scale) * 64
        cap_offsets=(abs(lo), abs(hi-la))
        if max(cap_offsets)>cap_limit:
            if min(cap_offsets)>cap_limit:
                continue
            p,q,_=groups[i]; r,s,_=groups[j]
            tr=(r[0]-p[0])*u[0]+(r[1]-p[1])*u[1]
            ts=(s[0]-p[0])*u[0]+(s[1]-p[1])*u[1]
            low,high=(r,s) if tr<=ts else (s,r)
            caps=((p,low),(q,high))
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
                continue
        ratio=overlap/max(la,lb)
        # The exception handles unequal boundary lengths, not partial
        # overlaps: the shorter boundary must be contained within tolerance.
        if ratio<.8 and overlap<min(la,lb)-tol: continue
        pair_edges[(i,j)]=(rel,ratio)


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

    durum.parsed_fragment_labels = {}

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
    for (i, j), (rel, ratio) in pair_edges.items():
        if ratio < .8 or i in preferred_section_groups or j in preferred_section_groups:
            continue
        options[i].append((j, rel));options[j].append((i, rel))
    for i, j in preferred_section_edges:
        rel, ratio = pair_edges[(i, j)]
        if ratio >= .8 or (i, j) in preferred_fragment_edges:
            options[i].append((j, rel));options[j].append((i, rel))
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

    for edge,(rel,ratio) in pair_edges.items():
        if ratio>=.8 or len(witnesses[edge])!=1: continue
        other,cap_index,other_cap_index,near_center,far_center=next(iter(witnesses[edge]))
        reverse=witnesses.get(other,set())
        reverse_witness=next(iter(reverse)) if len(reverse)==1 else None
        if (reverse_witness is not None and reverse_witness[0]==edge
                and reverse_witness[3]==far_center and reverse_witness[4]==near_center):
            i,j=edge
            options[i].append((j,rel));options[j].append((i,rel))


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
        if (abs(la - lb) <= tol and abs(lo) <= tol
                and abs(hi - la) <= tol):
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

    paired=set(); axes=[]; sources=[]; analysis_sources=[]
    for i, j, rel in preferred_pairs:
        u,la,lb,d,lo,hi=rel; p=groups[i][0]; n=(-u[1],u[0]); start=max(0,lo); end=min(la,hi)
        axes.append(((p[0]+u[0]*start+n[0]*d/2,p[1]+u[1]*start+n[1]*d/2),(p[0]+u[0]*end+n[0]*d/2,p[1]+u[1]*end+n[1]*d/2)))
        sources.append([h for k in groups[i][2]+groups[j][2] for h in handles[k]])
        analysis_sources.append([h for k in groups[i][2]+groups[j][2] for h in analysis_handles[k]])
        paired.update((i,j))
    for i, candidates in enumerate(options):
        if i in paired:
            continue
        if len(candidates)!=1: continue
        j,rel=candidates[0]
        if j in paired or len(options[j])!=1: continue
        u,la,lb,d,lo,hi=rel; p=groups[i][0]; n=(-u[1],u[0]); start=max(0,lo); end=min(la,hi)
        axes.append(((p[0]+u[0]*start+n[0]*d/2,p[1]+u[1]*start+n[1]*d/2),(p[0]+u[0]*end+n[0]*d/2,p[1]+u[1]*end+n[1]*d/2)))
        sources.append([h for k in groups[i][2]+groups[j][2] for h in handles[k]])
        analysis_sources.append([h for k in groups[i][2]+groups[j][2] for h in analysis_handles[k]])
        paired.update((i,j))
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
    en_min, en_max = genislik_sinirlari(
        ayar.kiris_en_min, ayar.kiris_en_max,
        koordinat_buyuklugu(point for group in groups for point in group[:2]))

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

    unpaired = [i for i in range(len(groups)) if i not in paired]
    new_pairs = []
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
            if not en_min <= abs(d) <= en_max:
                continue
            start, end = max(0.0, g_lo), min(la, g_hi)
            if end - start < 0.8 * lb:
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
            for lab_layer, anchors, widths, height, ident in label_rows:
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
            continue
        new_pairs.append((g, *found[0]))
    used = set()
    rail_spans = {}
    for g, r, rel, start, end in new_pairs:
        # Two new partners never share one stretch of the same rail.
        if g in used or any(min(end, b) - max(start, a) > tol for a, b in rail_spans.get(r, ())):
            continue
        used.add(g)
        rail_spans.setdefault(r, []).append((start, end))
        u, la, lb, d, lo, hi = rel
        p = groups[r][0]
        n = (-u[1], u[0])
        axes.append(((p[0] + u[0] * start + n[0] * d / 2, p[1] + u[1] * start + n[1] * d / 2),
                     (p[0] + u[0] * end + n[0] * d / 2, p[1] + u[1] * end + n[1] * d / 2)))
        sources.append([h for k in groups[r][2] + groups[g][2] for h in handles[k]])
        analysis_sources.append([h for k in groups[r][2] + groups[g][2] for h in analysis_handles[k]])
        paired.add(g)
        paired.add(r)


def cizgi_acisi(p1, p2):
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    return math.degrees(math.atan2(dy, dx)) % 180


def _kapali_dikdortgen_poliline_ekseni(entity):
    """Resolve a closed, straight rectangular LWPOLYLINE as plan geometry.

    Dimensions and axis are geometric evidence only. OCS vertices are
    transformed to WCS before measurement; unsupported curves and tilted
    planes are rejected instead of approximated by a bounding box.
    """
    try:
        kind = entity.dxftype()
        if kind == "LWPOLYLINE":
            closed = bool(entity.closed)
            vertices = list(entity.get_points("xyb"))
            elevation = entity.dxf.get("elevation", 0.0)
            elevation = float(elevation.z if hasattr(elevation, "z") else elevation)
        elif kind == "POLYLINE" and entity.is_2d_polyline:
            closed = bool(entity.is_closed)
            vertices = [
                (float(vertex.dxf.location.x), float(vertex.dxf.location.y),
                 float(vertex.dxf.get("bulge", 0.0)))
                for vertex in entity.vertices
            ]
            elevation = float(entity.dxf.elevation.z)
        else:
            return None
        if not closed:
            return None
        if len(vertices) < 4 or any(
            not all(math.isfinite(float(value)) for value in vertex[:3])
            or abs(float(vertex[2])) > 1e-12
            for vertex in vertices
        ):
            return None
        ocs = entity.ocs()
        points3 = [ocs.to_wcs((float(v[0]), float(v[1]), elevation)) for v in vertices]
        if not all(math.isfinite(value) for point in points3 for value in point):
            return None
        extent = max(1.0, *(math.dist(points3[0], point) for point in points3))
        if max(point.z for point in points3) - min(point.z for point in points3) > extent * 1e-10:
            return None
        points = [(float(point.x), float(point.y)) for point in points3]
        shape = ortogonal_poligon_ozellikleri(points, kapali=True)
        if shape is None or shape["sekil"] != "DIKDORTGEN":
            return None
        u_size, v_size = shape["yerel_boyutlar"]
        width, length = min(u_size, v_size), max(u_size, v_size)
        if not all(math.isfinite(value) and value > 0 for value in (width, length)):
            return None
        center = (sum(point[0] for point in points) / len(points),
                  sum(point[1] for point in points) / len(points))
        angle = math.radians(shape["donus_acisi_derece"])
        axis = (math.cos(angle), math.sin(angle))
        half = length / 2.0
        start = (center[0] - axis[0] * half, center[1] - axis[1] * half)
        end = (center[0] + axis[0] * half, center[1] + axis[1] * half)
        return {
            "eksen": (start, end), "merkez": center,
            "genislik_ham": width, "uzunluk_ham": length,
            "donus_acisi_derece": shape["donus_acisi_derece"],
            "geometri_noktalari": tuple(points),
        }
    except (ArithmeticError, TypeError, ValueError, AttributeError, IndexError):
        return None


def _acik_iki_nokta_poliline_wcs(entity):
    """Resolve only a straight, planar two-vertex open polyline as one edge."""
    try:
        kind = entity.dxftype()
        if kind == "LWPOLYLINE":
            if entity.closed:
                return None
            vertices = list(entity.get_points("xyb"))
            elevation = entity.dxf.get("elevation", 0.0)
            elevation = float(elevation.z if hasattr(elevation, "z") else elevation)
        elif kind == "POLYLINE" and entity.is_2d_polyline:
            if entity.is_closed:
                return None
            vertices = [
                (float(vertex.dxf.location.x), float(vertex.dxf.location.y),
                 float(vertex.dxf.get("bulge", 0.0)))
                for vertex in entity.vertices
            ]
            elevation = float(entity.dxf.elevation.z)
        else:
            return None
        if len(vertices) != 2 or any(
            not all(math.isfinite(float(value)) for value in vertex[:3])
            or abs(float(vertex[2])) > 1e-12 for vertex in vertices
        ):
            return None
        extrusion = tuple(float(value) for value in entity.dxf.get("extrusion", (0, 0, 1)))
        if (len(extrusion) != 3 or not all(math.isfinite(value) for value in extrusion)
                or abs(extrusion[0]) > 1e-10 or abs(extrusion[1]) > 1e-10
                or abs(abs(extrusion[2]) - 1.0) > 1e-10):
            return None
        ocs = entity.ocs()
        points = [ocs.to_wcs((float(v[0]), float(v[1]), elevation)) for v in vertices]
        if not all(math.isfinite(value) for point in points for value in point):
            return None
        if abs(points[0].z - points[1].z) > max(1.0, math.dist(points[0], points[1])) * 1e-10:
            return None
        start, end = (float(points[0].x), float(points[0].y)), (float(points[1].x), float(points[1].y))
        return (start, end) if start != end else None
    except (ArithmeticError, TypeError, ValueError, AttributeError, IndexError):
        return None


# Written beam section notes such as "K101 30/60" follow Turkish structural
# drafting practice: centimetres, independent of the drawing's unit. Comparing
# them in the analysis unit made the same beam match in a cm drawing but not
# in an identical mm drawing (2026-12-06 metamorphic scale test).
KESIT_NOTU_BIRIMI = "cm"
_KZ_ETIKETI_TR = re.compile(r"(?<![\w])(?P<aile>KB|NB|KZ|K)\s*-?\s*0*(?P<numara>\d{1,3})(?!\d)", re.IGNORECASE)
# EN 1998-1 profile only (experimental, no European ground truth yet): the
# beam families of Italian (T = trave), Spanish (V = viga) and Swedish
# (B = balk) offices, besides the Turkish ones. The default TBDY profile keeps
# the Turkish families alone, so Turkish results cannot change.
_KZ_ETIKETI_AB = re.compile(r"(?<![\w])(?P<aile>KB|NB|KZ|K|T|V|B)\s*-?\s*0*(?P<numara>\d{1,3})(?!\d)",
                            re.IGNORECASE)


def _avrupa_etiketleri():
    return _yonetmelik.aktif().kod == "EN1998-1"


class _KirisEtiketDeseni:
    """``search`` with the label families of the active design-code profile."""

    def search(self, text):
        return (_KZ_ETIKETI_AB if _avrupa_etiketleri() else _KZ_ETIKETI_TR).search(text)


_KZ_ETIKETI = _KirisEtiketDeseni()


def _kesit_notu_birimi(text):
    """Unit of a written section note such as "30/60" or "300x600".

    Turkish practice writes centimetres. Under the EN 1998-1 profile a note
    whose smaller dimension is at least 100 is read as millimetres (Swedish
    offices write "300x600"; a 100 cm wide beam written in cm is not
    expected on these plans). The written precision is kept in that unit.
    """
    if not _avrupa_etiketleri():
        return KESIT_NOTU_BIRIMI
    olculer = _etiket_olculeri(str(text or ""))
    if olculer and min(olculer) >= 100:
        return "mm"
    return KESIT_NOTU_BIRIMI
_KESIT_NOTU = re.compile(r"\(?\s*(\d+(?:[.,]\d+)?)\s*[/xX×]\s*(\d+(?:[.,]\d+)?)\s*\)?")


def _kiris_etiket_kimligi(match):
    """Normalize supported beam-label families without inferring element type."""
    family = match.group("aile").upper()
    number = int(match.group("numara"))
    if family in {"KZ", "KB", "NB"}:
        return f"{family}{number:02d}"
    if family in {"T", "V", "B"}:
        return f"{family}{number}"
    return f"K{number}"


def _etiket_konumu(entity):
    """Return WCS insertion point for direct modelspace text entities."""
    try:
        if entity.dxftype() == "MTEXT":
            normal = tuple(float(value) for value in entity.dxf.get("extrusion", (0, 0, 1)))
            if (len(normal) != 3 or not all(math.isfinite(value) for value in normal)
                    or abs(normal[0]) > 1e-9 or abs(normal[1]) > 1e-9
                    or abs(abs(normal[2]) - 1) > 1e-9):
                return None
            # DXF stores the MTEXT insertion point in WCS. Mirrored text
            # (e.g. exploded from a mirrored block) has extrusion (0,0,-1);
            # an OCS conversion would move it to the opposite side.
            return tuple(entity.dxf.insert)[:2]
        point = entity.dxf.insert
        if entity.dxftype() == "TEXT" and (entity.dxf.get("halign", 0) or entity.dxf.get("valign", 0)):
            if not entity.dxf.hasattr("align_point"):
                return None
            point = entity.dxf.align_point
        return tuple(entity.ocs().to_wcs(point))[:2]
    except (AttributeError, TypeError, ValueError):
        return None


def _etiket_govde_ortasi(entity, point, height):
    """Insertion point moved half a text height along the text's up direction.

    Only for baseline-anchored TEXT (no alignment) and MTEXT with a bottom
    attachment; otherwise None (the anchor is not the baseline).
    """
    try:
        if not (math.isfinite(height) and height > 0):
            return None
        if entity.dxftype() == "TEXT":
            if entity.dxf.get("halign", 0) or entity.dxf.get("valign", 0):
                return None
            aci = math.radians(float(entity.dxf.get("rotation", 0.0) or 0.0))
            if entity.dxf.get("extrusion", (0, 0, 1))[2] < 0:
                return None
        else:
            if int(entity.dxf.get("attachment_point", 1)) not in (7, 8, 9):
                return None
            aci = math.radians(float(entity.dxf.get("rotation", 0.0) or 0.0))
        yukari = (-math.sin(aci), math.cos(aci))
        return (float(point[0]) + yukari[0] * height / 2.0, float(point[1]) + yukari[1] * height / 2.0)
    except (AttributeError, TypeError, ValueError):
        return None


def _etiket_acisi(entity):
    try:
        extrusion = entity.dxf.get("extrusion", (0, 0, 1))
        if (abs(float(extrusion[0])) > 1e-9 or abs(float(extrusion[1])) > 1e-9
                or abs(abs(float(extrusion[2])) - 1) > 1e-9):
            return None
        direction = entity.dxf.get("text_direction") if entity.dxftype() == "MTEXT" else None
        if direction is not None and math.hypot(float(direction[0]), float(direction[1])) > 1e-12:
            angle = math.degrees(math.atan2(float(direction[1]), float(direction[0])))
        else:
            angle = float(entity.dxf.get("rotation", 0.0))
            if float(extrusion[2]) < 0:
                # OCS x-axis of a (0,0,-1) plane is -WCS x: WCS angle = 180° - θ.
                angle = 180.0 - angle
        return angle % 180
    except (AttributeError, TypeError, ValueError, IndexError):
        return None


def _etiket_metni(entity):
    try:
        return mtext_duz_metni(entity) if entity.dxftype() == "MTEXT" else str(entity.dxf.text)
    except (AttributeError, TypeError):
        return ""


def _etiket_olculeri(text):
    match = _KESIT_NOTU.search(text.replace(",", "."))
    if not match:
        return None
    return tuple(sorted((float(match.group(1)), float(match.group(2)))))


def _etiket_olculeri_yazim_sirasi(text):
    """Keep the source order of section dimensions as separate evidence."""
    match = _KESIT_NOTU.search(text.replace(",", "."))
    if not match:
        return None
    return tuple(float(value) for value in match.groups())


def _kesit_notu_onbasamak(text):
    """Return the written precision of the smaller section dimension.

    This describes only the text representation; it is not a CAD or
    engineering measurement tolerance.
    """
    match = _KESIT_NOTU.search(text)
    if not match:
        return None
    values = [float(value.replace(",", ".")) for value in match.groups()]
    token = match.group(1 if values[0] <= values[1] else 2)
    separator = "," if "," in token else "."
    return len(token.split(separator, 1)[1]) if separator in token else 0


def _kesit_notu_kaniti(label, geometric_width, olcek_modeli=None):
    note = label.get("kesit_notu")
    note_width = note[0] if note else None
    if note_width is None:
        return {
            "durum": "OLCU_NOTU_YOK",
            "gerekce": _m("Kaynak KZ etiketinde kesit ölçüsü notu bulunmuyor."),
        }

    raw_width = geometric_width
    comparison_width = (
        olcek_modeli.uzunluk_hamdan_fiziksele(raw_width, _kesit_notu_birimi(label.get("metin", "")))
        if olcek_modeli is not None else raw_width
    )
    precision = label.get("kesit_notu_onbasamak", 0)
    difference = abs(note_width - comparison_width)
    all_dimensions = label.get("kesit_notu_yazim_sirasi") or note
    alternative_matches = []
    if all_dimensions:
        source_text = str(label.get("metin", ""))
        source_dimensions = _KESIT_NOTU.search(source_text.replace(",", "."))
        for index, value in enumerate(all_dimensions):
            value = float(value)
            token = (source_dimensions.group(index + 1)
                     if source_dimensions and index < len(source_dimensions.groups())
                     else str(value))
            decimals = len(token.split(".", 1)[1]) if "." in token else 0
            display_half_step = Decimal(5).scaleb(-(decimals + 1))
            if abs(Decimal(str(value)) - Decimal(str(comparison_width))) <= display_half_step:
                alternative_matches.append(value)
    if note_width == comparison_width:
        status = "SAYISAL_TAM_UYUM"
        reason = _m("Not değeri ile geometrik genişlik sayısal olarak aynı; bu tek başına fiziksel ölçüyü doğrulamaz.")
    else:
        # This interval is derived from the written decimal precision. It is
        # only a display-resolution category, never a measurement tolerance.
        half_display_step = Decimal(5).scaleb(-(precision + 1))
        decimal_difference = abs(Decimal(str(note_width)) - Decimal(str(comparison_width)))
    if note_width != comparison_width and decimal_difference <= half_display_step:
        status = "YAZIM_HASSASIYETINDE_BELIRSIZ"
        reason = (
            _m("Fark, notun yazım hassasiyetinden türeyen yarım basamak aralığındadır; "
            "farkın yuvarlama, çizim hassasiyeti veya farklı ölçüm tanımından kaynaklandığı belirlenemiyor.")
        )
    elif note_width != comparison_width:
        status = "YAZIM_HASSASIYETINDE_UYUSMAZ"
        reason = (
            _m("Fark, notun yazım hassasiyetinden türeyen yarım basamak aralığını aşıyor; "
            "bu farkın tasarım uyuşmazlığı olup olmadığı ayrıca doğrulanmadı.")
        )
    return {
        "durum": status,
        "not_genisligi": note_width,
        "geometrik_genislik": comparison_width,
        "geometrik_genislik_ham": raw_width,
        "geometrik_olcu_birimi": "HAM_CAD_BIRIMI",
        "karsilastirma_birimi": olcek_modeli.birim if olcek_modeli is not None else None,
        "mutlak_fark": difference,
        "not_ondalik_basamak": precision,
        "gosterim_yarim_araligi": float(Decimal(5).scaleb(-(precision + 1))),
        "yazim_sirasi_olculer": list(all_dimensions) if all_dimensions else [],
        "alternatif_boyut_uyumu": {
            "durum": "OLCULERDEN_BIRIYLE_SAYISAL_UYUM_YON_BELIRSIZ"
            if alternative_matches else "DIGER_BOYUTLA_SAYISAL_UYUM_YOK",
            "eslesen_degerler": alternative_matches,
            "geometrik_genislik_fiziksel_kesit_genisligi_olarak_dogrulanmadi": True,
            "gerekce": (
                _m("Geometrik aralık yazılı iki kesit boyutundan biriyle sayısal olarak uyuşuyor;"
                " çizim yönü ve kesit eksenleri doğrulanmadığı için bunun genişlik olduğu çıkarılamaz.")
                if alternative_matches else
                _m("Geometrik aralık, yazılı iki kesit boyutundan hiçbiriyle bu sayısal karşılaştırmada uyuşmuyor.")
            ),
        },
        "gerekce": reason,
    }


def _etiket_boyutu_geometriyle_uyusuyor(label, geometric_width, olcek_modeli=None):
    """Check whether either written section dimension supports a measured gap.

    The note's dimension order does not establish which local axis the paired
    boundaries represent. This is therefore association evidence only; it
    neither validates the scale nor identifies a physical beam width.
    """
    text = str(label.get("metin", ""))
    match = _KESIT_NOTU.search(text)
    if match is None:
        return {"matches": False, "reason": "NO_WRITTEN_SECTION_DIMENSION"}
    try:
        measured = (olcek_modeli.uzunluk_hamdan_fiziksele(float(geometric_width), _kesit_notu_birimi(text))
                    if olcek_modeli is not None else float(geometric_width))
        measured_decimal = Decimal(str(measured))
    except (AttributeError, TypeError, ValueError, ArithmeticError):
        return {"matches": False, "reason": "GEOMETRIC_WIDTH_UNAVAILABLE"}
    dimensions = []
    for index, token in enumerate(match.groups()):
        normalized = token.replace(",", ".")
        try:
            value = Decimal(normalized)
        except InvalidOperation:
            continue
        decimals = len(normalized.split(".", 1)[1]) if "." in normalized else 0
        half_step = Decimal(5).scaleb(-(decimals + 1))
        difference = abs(value - measured_decimal)
        dimensions.append({
            "dimension_index": index,
            "written_value": float(value),
            "written_decimal_places": decimals,
            "geometric_measure": float(measured_decimal),
            "difference": float(difference),
            "display_half_step": float(half_step),
            "matches_at_written_precision": difference <= half_step,
        })
    return {
        "matches": any(item["matches_at_written_precision"] for item in dimensions),
        "dimensions": dimensions,
        "dimension_axis_is_known": False,
        "scale_is_physically_validated": False,
    }


def _text_aabb_wcs(entity):
    """Keep the legacy WCS AABB as a diagnostic/API compatibility field."""
    if entity.dxftype() != "TEXT":
        return None
    try:
        box = ezdxf_bbox.extents([entity], fast=False)
        if not box.has_data:
            return None
        values = (box.extmin.x, box.extmin.y, box.extmax.x, box.extmax.y)
        if not all(math.isfinite(float(value)) for value in values):
            return None
        return [float(value) for value in values]
    except (AttributeError, TypeError, ValueError, ZeroDivisionError):
        return None


def _text_yonlu_kutu_wcs(entity):
    """Text body rectangle in the text's own direction, as four WCS corners.

    The WCS AABB of a rotated label is inflated (a 30° label's AABB covers
    the neighbouring beam strip), so adjacency tests on it depend on the
    plan's orientation. The text is rotated into its own frame about its
    insertion point, measured there, and the corners rotated back. For an
    unrotated label this equals the AABB corners exactly.
    """
    if entity.dxftype() != "TEXT":
        return None
    angle = _etiket_acisi(entity)
    aabb = _text_aabb_wcs(entity)
    if angle is None or aabb is None:
        return None
    if angle == 0.0:
        x0, y0, x1, y1 = aabb
        return [(x0, y0, 0.0), (x1, y0, 0.0), (x1, y1, 0.0), (x0, y1, 0.0)]
    try:
        from ezdxf.math import Matrix44
        pivot = metin_wcs_noktasi(entity)
        to_local = Matrix44.chain(
            Matrix44.translate(-pivot.x, -pivot.y, 0.0),
            Matrix44.z_rotate(-math.radians(angle)),
            Matrix44.translate(pivot.x, pivot.y, 0.0),
        )
        local = entity.copy()
        local.transform(to_local)
        box = ezdxf_bbox.extents([local], fast=False)
        if not box.has_data:
            return None
        x0, y0, x1, y1 = box.extmin.x, box.extmin.y, box.extmax.x, box.extmax.y
        back = to_local.copy()
        back.inverse()
        corners = [tuple(back.transform((x, y, 0.0))) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        if not all(math.isfinite(float(v)) for c in corners for v in c[:2]):
            return None
        return [(float(c[0]), float(c[1]), 0.0) for c in corners]
    except (AttributeError, TypeError, ValueError, ZeroDivisionError):
        return None


# Glyph paths of a text string at its origin, before placement. A sheet
# repeats the same strings many times (G02: 12 977 envelope requests, 2 864
# distinct strings); rendering glyphs dominated the label stage. Placement is
# applied per entity, exactly as text2path.make_path_from_entity does.
_YEREL_METIN_YOLLARI: dict = {}
_YEREL_METIN_YOLU_SINIRI = 50_000
# Memory bound besides the entry count: total path commands kept (each holds
# up to three points). A single very long string is rendered but not kept.
_YEREL_METIN_KOMUT_BUTCESI = 4_000_000
_YEREL_METIN_TEK_YOL_SINIRI = 100_000
_yerel_metin_komut = 0


def _text_yolu_wcs(entity):
    """``text2path.make_path_from_entity`` with the unplaced path cached."""
    text = entity.plain_text()
    face = ezdxf_fonts.get_font_face(entity.font_name())
    size = entity.dxf.height
    align = entity.get_align_enum()
    length = entity.fit_length()
    key = (text, face, size, align, length)
    local = _YEREL_METIN_YOLLARI.get(key)
    if local is None:
        global _yerel_metin_komut
        local = text2path.make_path_from_str(text, face, size=size, align=align, length=length)
        komut = len(local)
        if komut <= _YEREL_METIN_TEK_YOL_SINIRI:
            if (len(_YEREL_METIN_YOLLARI) >= _YEREL_METIN_YOLU_SINIRI
                    or _yerel_metin_komut + komut > _YEREL_METIN_KOMUT_BUTCESI):
                _YEREL_METIN_YOLLARI.clear()
                _yerel_metin_komut = 0
            _YEREL_METIN_YOLLARI[key] = local
            _yerel_metin_komut += komut
    # transform() returns a new path; the cached one is never modified.
    return local.transform(entity.wcs_transformation_matrix())


class _NoktaDizisi:
    """Read-only sequence of (x, y, z) float triples in one flat array of doubles.

    A sheet's texts yield millions of glyph control points (G02: 394 MB as a
    list of tuples of floats, the largest single item at peak). The values are
    the same doubles; only the storage differs. Compares equal to any sequence
    of the same triples.
    """
    __slots__ = ("_v",)

    def __init__(self, noktalar):
        from array import array
        self._v = array("d")
        for x, y, z in noktalar:
            self._v.extend((x, y, z))

    def __len__(self):
        return len(self._v) // 3

    def __iter__(self):
        v = self._v
        return zip(v[0::3], v[1::3], v[2::3])

    def __getitem__(self, i):
        if isinstance(i, slice):
            return [self[j] for j in range(*i.indices(len(self)))]
        if i < 0:
            i += len(self)
        if not 0 <= i < len(self):
            raise IndexError(i)
        return tuple(self._v[3 * i:3 * i + 3])

    def __eq__(self, other):
        try:
            return len(self) == len(other) and all(tuple(a) == tuple(b) for a, b in zip(self, other))
        except TypeError:
            return NotImplemented

    __hash__ = None

    def __repr__(self):
        return f"_NoktaDizisi({list(self)!r})"


def _text_kontrol_zarfi_wcs(entity):
    """Return an approximate WCS glyph-control envelope for direct TEXT.

    ezdxf's text2path applies the TEXT placement matrix (alignment, rotation,
    width factor, oblique, mirroring and OCS-to-WCS conversion). The returned
    control-vertex envelope is a conservative font approximation, not an
    exact glyph outline or an engineering measurement. Unsupported or invalid
    transformations stay unresolved instead of falling back to a WCS AABB.
    """
    if entity.dxftype() != "TEXT":
        return None
    try:
        dxf = entity.dxf
        numeric = (
            float(dxf.get("height")), float(dxf.get("width", 1.0)),
            float(dxf.get("rotation", 0.0)), float(dxf.get("oblique", 0.0)),
        )
        if not all(math.isfinite(value) for value in numeric):
            return None
        height, width, _, oblique = numeric
        if height <= 0 or width <= 0 or abs(oblique) >= 90:
            return None
        extrusion = tuple(float(value) for value in dxf.get("extrusion", (0, 0, 1)))
        if len(extrusion) != 3 or not all(math.isfinite(value) for value in extrusion):
            return None
        # Plan analysis supports only text in a horizontal plane. Inclined
        # OCS text is intentionally left unresolved by this review geometry.
        if abs(extrusion[0]) > 1e-9 or abs(extrusion[1]) > 1e-9 or abs(abs(extrusion[2]) - 1) > 1e-9:
            return None
        path = _text_yolu_wcs(entity)
        vertices = list(path.control_vertices())
        if not vertices:
            return None
        points = [(float(v.x), float(v.y), float(v.z)) for v in vertices]
        if not all(math.isfinite(value) for point in points for value in point):
            return None
        xs = [point[0] for point in points]
        ys = [point[1] for point in points]
        font_face = ezdxf_fonts.get_font_face(entity.font_name())
        resolved_font = ezdxf_fonts.font_manager.find_font_name(font_face)
        return {
            "kontrol_noktalari_wcs": _NoktaDizisi(points),
            "aabb_wcs": [min(xs), min(ys), max(xs), max(ys)],
            "yontem": "EZDXF_TEXTPATH_KONTROL_ZARFI_YAKLASIK",
            "font_adi": str(font_face.filename),
            "cozumlenen_font_adi": str(resolved_font),
        }
    except (AttributeError, TypeError, ValueError, ZeroDivisionError, ArithmeticError,
            KeyError, IndexError, OSError, AssertionError, FontNotFoundError):
        return None


def _text_kiris_eksen_araliklari(points, p, u, n):
    """Project approximate WCS text control vertices onto beam axes."""
    stations, offsets = [], []
    for x, y, _ in points:
        rx, ry = x - p[0], y - p[1]
        stations.append(rx * u[0] + ry * u[1])
        offsets.append(rx * n[0] + ry * n[1])
    if not stations or not all(math.isfinite(value) for value in stations + offsets):
        return None
    return [min(stations), max(stations)], [min(offsets), max(offsets)]


def _ayrik_kesit_notu_adaylarini_bagla(candidates, source_doc, frames, widths, olcek_modeli):
    """Attach a detached section-note hint to one unique label/body candidate.

    Some plan sets draw a beam identity and its section note as adjacent TEXT
    entities. Both bodies must intersect the same candidate corridor, the note
    width must agree with its measured boundary spacing, and the label body
    must already have a unique second-stage geometric recommendation. The
    result remains an unverified candidate relation.
    """
    if source_doc is None:
        return
    notes = []
    beam_labels = []
    try:
        entities = metin_sorgusu(source_doc.modelspace(), "TEXT")
    except (AttributeError, TypeError):
        return
    for entity in entities:
        text = str(entity.dxf.get("text", ""))
        if _KZ_ETIKETI.search(text):
            control = _text_kontrol_zarfi_wcs(entity)
            if control:
                beam_labels.append({
                    "entity": entity,
                    "handle": str(entity.dxf.get("handle", "")),
                    "layer": str(entity.dxf.get("layer", "")),
                    "text": text,
                    "control": control,
                    "text_aabb_wcs": _text_aabb_wcs(entity),
                    "height": float(entity.dxf.get("height", 0.0) or 0.0),
                    "angle": _etiket_acisi(entity),
                })
            continue
        section = _etiket_olculeri(text)
        if section is None:
            continue
        control = _text_kontrol_zarfi_wcs(entity)
        if not control:
            continue
        notes.append({
            "entity": entity,
            "handle": str(entity.dxf.get("handle", "")),
            "layer": str(entity.dxf.get("layer", "")),
            "text": text,
            "control": control,
            "section": section,
            "precision": _kesit_notu_onbasamak(text),
            "height": float(entity.dxf.get("height", 0.0) or 0.0),
        })
    if not notes:
        return

    def envelope_gap(first, second):
        a = first["aabb_wcs"]
        b = second["aabb_wcs"]
        dx = max(a[0] - b[2], b[0] - a[2], 0.0)
        dy = max(a[1] - b[3], b[1] - a[3], 0.0)
        return math.hypot(dx, dy)

    # Determine whether each source label body intersects one candidate
    # corridor. This does not convert the body overlap into a strict label
    # match; it is only one independent context signal.
    label_candidate_links = {}
    for label in beam_labels:
        linked = []
        for ci, frame in frames.items():
            if frame[-1].casefold() != label["layer"].casefold():
                continue
            p, u, n, run_start, run_end, half_width, _ = frame
            label_angle = label["angle"]
            if label_angle is None:
                continue
            angle_diff = abs((label_angle - math.degrees(math.atan2(u[1], u[0])) + 90) % 180 - 90)
            if angle_diff > 1.0:
                continue
            label_points = label["control"]["kontrol_noktalari_wcs"]
            # For axis-aligned TEXT, the native WCS extent is a less
            # conservative glyph box than the fallback control envelope.
            # Rotated annotations continue to use their transformed points.
            if label["text_aabb_wcs"] and min(
                abs(label_angle % 90), abs(90 - label_angle % 90)
            ) < 1.0:
                x0, y0, x1, y1 = label["text_aabb_wcs"]
                label_points = ((x0, y0, 0.0), (x1, y0, 0.0),
                                (x1, y1, 0.0), (x0, y1, 0.0))
            projected = _text_kiris_eksen_araliklari(label_points, p, u, n)
            if projected is None:
                continue
            label_run, label_strip = projected
            run_gap = max(run_start - label_run[1], label_run[0] - run_end, 0.0)
            strip_gap = max(-half_width - label_strip[1], label_strip[0] - half_width, 0.0)
            # Keep source text geometry separate from the beam width. A
            # stacked identifier/section note may sit just outside the beam
            # strip while still forming one annotation pair. Half a glyph
            # height bounds only this text association; it does not widen the
            # geometric beam matching tolerance.
            adjacency_limit = 0.5 * label["height"]
            if (run_gap <= 1e-6 and strip_gap <= 1e-6) or (
                run_gap <= 1e-6 and 1e-6 < strip_gap <= adjacency_limit
            ):
                linked.append(ci)
        label_candidate_links[label["handle"]] = linked

    for ci, candidate in enumerate(candidates):
        tag = candidate.get("kanitlar", {}).get("kaynak_etiket", {})
        if tag.get("durum") not in {"BELIRSIZ", "KAYNAKTA_ESLESTI"}:
            continue
        frame = frames.get(ci)
        if frame is None:
            continue
        p, u, n, run_start, run_end, half_width, layer = frame
        geometric_width = widths.get(ci, 0.0)
        if geometric_width <= 0:
            continue
        linked_labels = [label for label in beam_labels
                         if label["layer"].casefold() == layer.casefold()
                         and label_candidate_links.get(label["handle"]) == [ci]]
        if tag.get("durum") == "KAYNAKTA_ESLESTI":
            linked_labels = [label for label in linked_labels
                             if label["handle"] == str(tag.get("kaynak_handle", ""))]
        if len(linked_labels) != 1:
            continue
        label = linked_labels[0]
        label_handle = label["handle"]
        if label["height"] <= 0:
            continue

        # Text height is used only to describe typographic adjacency, not a
        # drawing or engineering acceptance tolerance.
        adjacent_label_notes = []
        for note in notes:
            if note["layer"].casefold() != layer.casefold():
                continue
            limit = label["height"] + note["height"]
            gap = envelope_gap(label["control"], note["control"])
            if limit > 0 and gap <= limit:
                adjacent_label_notes.append((note, gap, limit))
        if not adjacent_label_notes:
            continue

        compatible = []
        for note in notes:
            if note["layer"].casefold() != layer.casefold():
                continue
            if not any(note["handle"] == adjacent[0]["handle"]
                       for adjacent in adjacent_label_notes):
                continue
            fake_label = {"kesit_notu": note["section"],
                          "kesit_notu_onbasamak": note["precision"] or 0}
            section_evidence = _kesit_notu_kaniti(fake_label, geometric_width, olcek_modeli)
            if section_evidence["durum"] not in {
                "SAYISAL_TAM_UYUM", "YAZIM_HASSASIYETINDE_BELIRSIZ",
            }:
                continue
            intervals = _text_kiris_eksen_araliklari(
                note["control"]["kontrol_noktalari_wcs"], p, u, n
            )
            if intervals is None:
                continue
            note_run, note_strip = intervals
            if min(run_end, note_run[1]) <= max(run_start, note_run[0]):
                continue
            if min(half_width, note_strip[1]) <= max(-half_width, note_strip[0]):
                continue

            compatible.append((note, section_evidence))

        if len(compatible) != 1:
            continue
        note, section_evidence = compatible[0]
        candidate.setdefault("kanitlar", {})["kaynak_etiket_adayi"] = {
            "durum": "TEKIL_ETIKET_GOVDESI_VE_KESIT_NOTU_KORIDOR_ILISKISI",
            "etiket": _KZ_ETIKETI.search(label["text"]).group(0),
            "etiket_kaynak_handle": label_handle,
            "etiket_katman": layer,
            "etiket_govde_kesisen_aday_sayisi": 1,
            "ayrik_kesit_notu": {
                "handle": note["handle"], "metin": note["text"],
                "katman": note["layer"],
                "kesit_olculeri": list(note["section"]),
                "section_evidence": section_evidence,
                "etiket_metin_araligi_ham": next(
                    value[1] for value in adjacent_label_notes
                    if value[0]["handle"] == note["handle"]
                ),
                "metin_yukseklikleri_toplami_ham": next(
                    value[2] for value in adjacent_label_notes
                    if value[0]["handle"] == note["handle"]
                ),
            },
            "geometrik_kaynak_handlelari": list(candidate.get("kaynak_handle", [])),
            "iliski_dogrulanmadi": True,
            "fiziksel_kiris_dogrulandi": False,
            "gerekce": _m("Tekil K etiketi gövdesi ve aynı koridorda ölçülen sınır aralığıyla uyumlu ayrı kesit notu bulundu; kaynak çizgi ve metin ilişkisi inceleme adayıdır, fiziksel kiriş doğrulanmadı."),
        }
        if tag.get("durum") == "KAYNAKTA_ESLESTI" and _etiket_olculeri(label["text"]) is None:
            candidate["kanitlar"]["kesit_notu"] = {
                **section_evidence,
                "durum": "AYRI_TEXT_KESIT_NOTU_ADAYI",
                "kaynak_text_handle": note["handle"],
                "kaynak_metin": note["text"],
                "kesit_olculeri": list(note["section"]),
                "kaynak_katman": note["layer"],
                "etiket_text_handle": label_handle,
                "fiziksel_olcu_dogrulandi": False,
            }


def _ikinci_asama_etiket_kaniti(candidates, labels, frames, label_edges, region, source_doc, analysis_unit):
    """Add non-authoritative body-overlap suggestions without altering matches."""
    def native(value):
        if isinstance(value, dict):
            return {key: native(item) for key, item in value.items()}
        if isinstance(value, (list, tuple)):
            return [native(item) for item in value]
        scalar = getattr(value, "item", None)
        if callable(scalar):
            try:
                return native(scalar())
            except (TypeError, ValueError):
                pass
        if isinstance(value, float) and not math.isfinite(value):
            return None
        return value

    header_map = {4: "mm", 5: "cm", 6: "m"}
    try:
        raw_units = int(source_doc.header.get("$INSUNITS", 0))
    except (AttributeError, TypeError, ValueError):
        raw_units = None
    header_unit = header_map.get(raw_units)
    unit_context = {
        "secili_analiz_birimi": analysis_unit,
        "baslik_insunits_kodu": raw_units,
        "tanimli_baslik_birimi": header_unit,
        "baslik_birim_celiskisi": (header_unit != analysis_unit) if header_unit else None,
        "koordinat_bazisi": "HAM_DXF_BIRIMI",
        "fiziksel_yorum": "YAPILMADI",
    }
    assigned_labels = {li for li, cis in label_edges.items() if len(cis) == 1}
    proposed_by_label = {}
    proximity_by_label = {}
    proximity_by_candidate = {}
    for ci, candidate in enumerate(candidates):
        tag = candidate.setdefault("kanitlar", {}).setdefault("kaynak_etiket", {})
        if candidate.get("geometri_turu") == "KAPALI_AKS_BALONU_CEVRIMI":
            tag["ikinci_asama"] = {"durum": "UYGULANMAZ_SEMBOL_CEVRIMI", "oneriler": []}
            continue
        if tag.get("durum") in ("KAYNAKTA_ESLESTI", "KAYNAKTA_SEGMENT_GRUBUYLA_ESLESTI"):
            tag["ikinci_asama"] = {"durum": "KESIN_ESLESME_KORUNDU", "oneriler": []}
            continue
        frame = frames.get(ci)
        suggestions = []
        if frame is not None and region is not None:
            p, u, n, run_start, run_end, half_width, layer = frame
            beam_angle = math.degrees(math.atan2(u[1], u[0])) % 180
            for li, label in enumerate(labels):
                if li in assigned_labels or label.get("entity_type") != "TEXT":
                    continue
                if label.get("katman") != layer or label.get("aci") is None:
                    continue
                point = label.get("koordinat")
                text_geometry = label.get("text_kontrol_zarfi_wcs")
                if point is None or text_geometry is None:
                    continue
                angle_diff = abs((label["aci"] - beam_angle + 90) % 180 - 90)
                if angle_diff > 1.0:
                    continue
                aabb = text_geometry["aabb_wcs"]
                xmin, ymin, xmax, ymax = aabb
                intervals = _text_kiris_eksen_araliklari(text_geometry["kontrol_noktalari_wcs"], p, u, n)
                if intervals is None:
                    continue
                s_interval, d_interval = intervals
                station_gap = max(run_start - s_interval[1], 0.0, s_interval[0] - run_end)
                strip_gap = max(-half_width - d_interval[1], 0.0, d_interval[0] - half_width)
                corridor_gap = math.hypot(station_gap, strip_gap)
                height = label.get("yukseklik")
                normalized_gap = corridor_gap / height if isinstance(height, (int, float)) and math.isfinite(height) and height > 0 else None
                # Keep the established anchor-in-region rule for the strict
                # matcher; this review pass requires only body/window overlap.
                if not (xmax >= region[0] and xmin <= region[2] and ymax >= region[1] and ymin <= region[3]):
                    continue
                proximity = {
                    "durum": "DENEYSEL_YAKINLIK_DIAGNOSTIGI",
                    "esik_uygulandi": False,
                    "yorum": _m("Yalnız inceleme metriği; etiket eşleşmesi veya fiziksel kiriş kanıtı değildir."),
                    "etiket_kaynak_handle": label["kaynak_handle"],
                    "etiket": label["etiket"],
                    "kaynak_line_handlelari": list(candidate.get("kaynak_handle", [])),
                    "metin_ankraji_wcs": list(point),
                    "metin_yuksekligi_ham": height,
                    "metin_fontu": label.get("font_adi"),
                    "metin_font_cozumu": text_geometry.get("cozumlenen_font_adi"),
                    "metin_genislik_carpani": label.get("genislik_carpani"),
                    "metin_donus_acisi": label.get("aci"),
                    "metin_oblique_acisi": label.get("oblique"),
                    "metin_yansitma_bayraklari": label.get("text_generation_flag"),
                    "metin_hizalama": label.get("hizalama"),
                    "text_govdesi_aabb_wcs_legacy": label.get("text_aabb_wcs"),
                    "text_govdesi_kontrol_zarfi_aabb_wcs": list(aabb),
                    "koridora_enine_bosluk_ham": strip_gap,
                    "koridora_boyuna_bosluk_ham": station_gap,
                    "koridora_en_kisa_bosluk_ham": corridor_gap,
                    "bosluk_yukseklige_orani": normalized_gap,
                    "yon_farki_derece": angle_diff,
                    "text_govdesi_boyuna_araligi_ham": s_interval,
                    "text_govdesi_dik_araligi_ham": d_interval,
                    "alternatif_aday_kaynak_line_handlelari": [],
                    "birim_bazisi": "HAM_DXF_BIRIMI",
                    "birim_baglam": dict(unit_context),
                }
                proximity = native(proximity)
                suggestions_proximity = proximity_by_label.setdefault(li, [])
                suggestions_proximity.append((ci, proximity))
                proximity_by_candidate.setdefault(ci, []).append(proximity)
                # Proximity measurements are diagnostic only; no distance
                # threshold is used to add a second-stage recommendation.
                if station_gap > 0 or strip_gap > 0:
                    continue
                rx, ry = point[0]-p[0], point[1]-p[1]
                station, signed_offset = rx*u[0] + ry*u[1], rx*n[0] + ry*n[1]
                long_excess = max(run_start-station, 0.0, station-run_end)
                strip_excess = max(abs(signed_offset)-half_width, 0.0)
                item = {
                    "durum": "ONERI_BELIRSIZ",
                    "etiket": label["etiket"], "etiket_kaynak_handle": label["kaynak_handle"],
                    "etiket_metin": label["metin"], "etiket_katman": label["katman"],
                    "kaynak_line_handlelari": list(candidate.get("kaynak_handle", [])),
                    "metin_ankraji_wcs": list(point),
                    "text_govdesi_aabb_wcs": label.get("text_aabb_wcs"),
                    "text_govdesi_kontrol_zarfi_aabb_wcs": list(aabb),
                    "text_bbox_yontemi": text_geometry["yontem"],
                    "metin_yuksekligi_ham": label.get("yukseklik"),
                    "metin_fontu": label.get("font_adi"),
                    "metin_genislik_carpani": label.get("genislik_carpani"),
                    "metin_donus_acisi": label.get("aci"),
                    "metin_oblique_acisi": label.get("oblique"),
                    "metin_yansitma_bayraklari": label.get("text_generation_flag"),
                    "metin_hizalama": label.get("hizalama"),
                    "yon_farki_derece": angle_diff,
                    "kesit_notu": label.get("kesit_notu"),
                    "kesit_notu_eslesme_kararinda_kullanildi": False,
                    "aday_ekseni_baslangic_wcs": [p[0]+u[0]*run_start, p[1]+u[1]*run_start],
                    "aday_ekseni_bitis_wcs": [p[0]+u[0]*run_end, p[1]+u[1]*run_end],
                    "aday_boyuna_araligi_ham": [run_start, run_end],
                    "serit_yari_genisligi_ham": half_width,
                    "text_govdesi_boyuna_araligi_ham": s_interval,
                    "text_govdesi_dik_araligi_ham": d_interval,
                    "text_govdesi_koridora_en_kisa_bosluk_ham": corridor_gap,
                    "text_govdesi_bosluk_yukseklige_orani": normalized_gap,
                    "text_govdesi_seritle_kesisiyor": True,
                    "ankraj_dik_farki_ham": abs(signed_offset),
                    "ankraj_serit_farki_ham": strip_excess,
                    "boyuna_ankraj_farki_ham": long_excess,
                    "text_ankraji_serit_disinda": bool(strip_excess > 0),
                    "text_ankraji_boyuna_sinir_disinda": bool(long_excess > 0),
                    "iliski_dogrulanmadi": True, "fiziksel_kiris_dogrulandi": False,
                    "birim_baglam": dict(unit_context),
                }
                item = native(item)
                suggestions.append(item)
                proposed_by_label.setdefault(li, []).append((ci, item))
        diagnostics = proximity_by_candidate.get(ci, [])
        diagnostics.sort(key=lambda item: (item["koridora_en_kisa_bosluk_ham"], item["etiket_kaynak_handle"]))
        tag["ikinci_asama"] = {
            "durum": "ONERI_BELIRSIZ" if suggestions else "ONERI_YOK",
            "oneriler": suggestions,
            "yakinlik_diagnostigi": diagnostics,
            "yakinlik_yontemi": _m("EZDXF_TEXT2PATH_WCS_KONTROL_ZARFI; esiksiz deneysel inceleme metriği"),
            "kapsam": _m("Modelspace TEXT; font konturu yaklaşık; INSERT/MTEXT/XCLIP ilişkileri çözümlenmedi."),
        }
    for entries in proposed_by_label.values():
        if len(entries) < 2:
            continue
        alternatives = [list(candidates[ci].get("kaynak_handle", [])) for ci, _ in entries]
        for _, item in entries:
            item["durum"] = "BIRDEN_COK_ADAY_BELIRSIZ"
            item["aday_eslesme_sayisi"] = len(entries)
            item["alternatif_aday_kaynak_line_handlelari"] = alternatives
    for entries in proximity_by_label.values():
        overlapping = [(ci, item) for ci, item in entries
                       if item["koridora_en_kisa_bosluk_ham"] == 0]
        for ci, item in entries:
            item["govde_zarfi_kesisen_aday_sayisi"] = len(overlapping)
            item["alternatif_aday_kaynak_line_handlelari"] = (
                [list(candidates[other_ci].get("kaynak_handle", []))
                 for other_ci, _ in overlapping if other_ci != ci]
                if len(overlapping) > 1 else []
            )
            item["diger_degerlendirilen_adaylar"] = [
                {
                    "kaynak_line_handlelari": list(candidates[other_ci].get("kaynak_handle", [])),
                    "koridora_en_kisa_bosluk_ham": other_item["koridora_en_kisa_bosluk_ham"],
                    "bosluk_yukseklige_orani": other_item["bosluk_yukseklige_orani"],
                    "govde_zarfi_kesisiyor": other_item["koridora_en_kisa_bosluk_ham"] == 0,
                }
                for other_ci, other_item in entries if other_ci != ci
            ]


class _WcsKaynakCozucu:
    """Resolve a source handle to an entity whose coordinates are WCS.

    A direct modelspace entity is returned as is. A handle that belongs to a
    block definition (block coordinates) is resolved only through the region
    document's recorded WCS copy (``_bolge_kaynak_insert``) and only when the
    copy is unique: a block placed several times leaves the handle ambiguous
    and it stays unresolved.
    """

    def __init__(self, source_doc, analysis_doc=None):
        self.source_doc = source_doc
        try:
            self.model_handles = {e.dxf.handle for e in source_doc.modelspace()}
        except (AttributeError, TypeError):
            self.model_handles = set()
        self.analysis_doc = analysis_doc
        flattened = getattr(analysis_doc, "_bolge_kaynak_insert", {}) if analysis_doc is not None else {}
        aliases = getattr(analysis_doc, "_bolge_kaynak_handle", {}) if analysis_doc is not None else {}
        reverse = defaultdict(list)
        for analysis_handle in flattened:
            source_handle = aliases.get(analysis_handle)
            if source_handle:
                reverse[str(source_handle)].append(analysis_handle)
        self.reverse = reverse
        self.flattened = flattened

    def __call__(self, handle):
        """Return (entity, provenance) or (None, reason)."""
        handle = str(handle)
        entity = self.source_doc.entitydb.get(handle)
        if entity is not None and entity.dxf.handle in self.model_handles:
            return entity, "MODELSPACE"
        copies = self.reverse.get(handle, ())
        if len(copies) == 1:
            copy = self.analysis_doc.entitydb.get(copies[0])
            if copy is not None:
                return copy, "INSERT_ZINCIRI_WCS_KOPYASI"
        return None, ("INSERT_KOPYASI_TEKIL_DEGIL" if copies else "MODELSPACE_DISI_VEYA_BULUNAMADI")

    def insert_zinciri(self, entity):
        record = self.flattened.get(entity.dxf.handle)
        return list(record.get("insert_zinciri", ())) if record else []

    def flattened_lines(self, layers):
        if self.analysis_doc is None:
            return []
        return [e for e in self.analysis_doc.modelspace().query("LINE")
                if e.dxf.handle in self.flattened and e.dxf.layer in layers]

    def source_handle(self, entity):
        if entity.dxf.handle in self.flattened:
            return str(getattr(self.analysis_doc, "_bolge_kaynak_handle", {}).get(entity.dxf.handle, ""))
        return entity.dxf.handle


def _kaynak_etiket_eslesmeleri(candidates, source_doc, katmanlar, region=None,
                              analysis_unit=None, olcek_modeli=None,
                              geometric_tolerance=0.0, analysis_doc=None):
    """Conservative source-label association; unsupported provenance stays unknown.

    A label is associated only when both its source text and all beam boundary
    lines are direct modelspace entities on the same selected beam layer, or
    a jointly verified shared-axis boundary, the text direction follows the
    beam, and the relationship is one-to-one. Normally the text
    insertion lies in the beam strip/run. Drafting conventions that put the
    insertion just beyond a fragmented end may use the transformed text-body
    envelope only when that envelope overlaps the beam and a written section
    dimension agrees with the measured raw width under the caller's scale
    hypothesis. That association evidence does not validate the scale or the
    physical beam.
    Boundary lines from a block definition are used only through their unique
    recorded WCS copy in ``analysis_doc`` (see ``_WcsKaynakCozucu``).
    """
    resolve = _WcsKaynakCozucu(source_doc, analysis_doc)
    try:
        source_msp = source_doc.modelspace()
        model_handles = {e.dxf.handle for e in source_msp}
    except (AttributeError, TypeError):
        model_handles = set()
        source_msp = None

    labels = []
    if source_msp is not None:
        for entity in metin_sorgusu(source_msp):
            text = _etiket_metni(entity)
            match = _KZ_ETIKETI.search(text)
            if not match:
                continue
            handle = str(entity.dxf.get("handle", ""))
            point = _etiket_konumu(entity)
            angle = _etiket_acisi(entity)
            point_is_finite = (
                point is not None
                and all(math.isfinite(float(value)) for value in point)
            )
            if angle is not None and not math.isfinite(float(angle)):
                angle = None
            anchor_in_region = point_is_finite and region is not None and (
                region[0] <= point[0] <= region[2] and region[1] <= point[1] <= region[3]
            )
            try:
                height = float(entity.dxf.get("height")) if entity.dxftype() == "TEXT" else None
                width_factor = float(entity.dxf.get("width", 1.0)) if entity.dxftype() == "TEXT" else None
            except (TypeError, ValueError):
                height = width_factor = None
            if entity.dxftype() == "TEXT":
                halign, valign = entity.dxf.get("halign", 0), entity.dxf.get("valign", 0)
            else:
                halign, valign = None, None
            labels.append({
                "etiket": _kiris_etiket_kimligi(match),
                "etiket_aile": match.group("aile").upper(),
                "metin": text,
                "kaynak_handle": handle,
                "orijinal_kaynak_handle": getattr(entity, "_sca_annotation_source_handle", None) or handle,
                "insert_zinciri": list(getattr(entity, "_sca_annotation_insert_chain", ())),
                "katman": str(entity.dxf.get("layer", "")),
                "koordinat": point,
                "aci": angle,
                "bolge_kapsami_dogrulandi": anchor_in_region,
                "ankraj_bolge_icinde": anchor_in_region,
                "etiket_ankraji_cozulemedi": not point_is_finite,
                "entity_type": entity.dxftype(),
                "text_aabb_wcs": _text_aabb_wcs(entity),
                "text_yonlu_kutu_wcs": _text_yonlu_kutu_wcs(entity),
                "text_kontrol_zarfi_wcs": _text_kontrol_zarfi_wcs(entity),
                "font_adi": entity.font_name() if entity.dxftype() == "TEXT" else None,
                "yukseklik": height,
                "genislik_carpani": width_factor,
                "hizalama": {"yatay": halign, "dusey": valign},
                "oblique": float(entity.dxf.get("oblique", 0.0)) if entity.dxftype() == "TEXT" else None,
                "text_generation_flag": int(entity.dxf.get("text_generation_flag", 0)) if entity.dxftype() == "TEXT" else None,
                "kesit_notu": _etiket_olculeri(text),
                "kesit_notu_yazim_sirasi": _etiket_olculeri_yazim_sirasi(text),
                "kesit_notu_onbasamak": _kesit_notu_onbasamak(text),
                "modelspace": handle in model_handles,
            })

    edges = {}
    # (candidate, label) edges whose anchor lies inside the strip and whose
    # text runs along the member: the strongest positional relation.
    aligned_edges = set()
    candidate_widths = {}
    ret_reasons = {}
    candidate_frames = {}

    def ret_record(code, candidate, label=None, **details):
        """Build rejection evidence without claiming a label association."""
        def json_safe(value):
            if isinstance(value, dict):
                return {key: json_safe(item) for key, item in value.items()}
            if isinstance(value, (list, tuple)):
                return [json_safe(item) for item in value]
            # ezdxf/geometry adapters can expose numpy scalar values. Convert
            # these to ordinary Python scalars for stable JSON serialization.
            item = getattr(value, "item", None)
            if callable(item):
                try:
                    return json_safe(item())
                except (TypeError, ValueError):
                    pass
            return value

        record = {
            "kod": code,
            "iliski_dogrulanmadi": True,
            "kaynak_line_handlelari": list(candidate.get("kaynak_handle", [])),
        }
        if label is not None:
            record.update({
                "incelenen_text_handle": label.get("kaynak_handle", ""),
                "incelenen_etiket": label.get("etiket", ""),
                "incelenen_katman": label.get("katman", ""),
                "incelenen_koordinat": label.get("koordinat"),
            })
        record.update({key: json_safe(value) for key, value in details.items()})
        return record

    for ci, candidate in enumerate(candidates):
        evidence = candidate.get("kanitlar", {})
        tag_evidence = evidence.get("kaynak_etiket", {})
        source_handles = candidate.get("kaynak_handle", [])
        reasons = []
        ret_reasons[ci] = reasons
        if candidate.get("geometri_turu") == "KAPALI_AKS_BALONU_CEVRIMI":
            tag_evidence.update({
                "durum": "UYGULANMAZ_SEMBOL_CEVRIMI",
                "ret_nedenleri": [],
                "gerekce": _m("Aday kaynak topolojisiyle aks-balonu sembolü olarak ayrıldı; KZ kiriş etiketi eşleştirmesi uygulanmadı."),
            })
            continue
        reason = _m("Seçili analiz bağlamında yön, ortak sınır aralığı ve kesit şeridi koşullarını sağlayan tekil kiriş etiketi bulunamadı.")
        if region is None:
            reason = _m("Plan bağlamı için analiz bölgesi belirtilmedi; kaynak etiket eşlemesi belirsiz bırakıldı.")
            reasons.append(ret_record(
                "KAYNAK_BAGLAMI_DOGRULANAMADI", candidate,
                alt_neden="ANALIZ_BOLGESI_YOK",
                gerekce=reason,
            ))
            tag_evidence.update({"durum": "BELIRSIZ", "ret_nedenleri": reasons, "gerekce": reason})
            continue
        eligible = candidate.get("guven") == "GEOMETRIK" and bool(source_handles) and all(source_handles)
        if not eligible:
            reason = _m("Adayın kaynak çift geometrisi veya kaynak handle'ları doğrulanamadı; kaynak KZ ilişkisi kurulmadı.")
            reasons.append(ret_record(
                "KAYNAK_BAGLAMI_DOGRULANAMADI", candidate,
                alt_neden="GEOMETRIK_CIFT_VEYA_HANDLE_DOGRULANAMADI",
                gerekce=reason,
            ))
        entities = []
        if eligible:
            resolved = [resolve(h) for h in source_handles]
            entities = [e for e, _ in resolved]
            eligible = all(
                e is not None and e.dxftype() in ("LINE", "LWPOLYLINE", "POLYLINE")
                for e in entities
            )
            if eligible and any(kind != "MODELSPACE" for _, kind in resolved):
                tag_evidence["sinir_kaynagi"] = "INSERT_ZINCIRI_WCS_KOPYASI"
                tag_evidence["sinir_insert_zincirleri"] = [resolve.insert_zinciri(e) for e in entities]
            if not eligible:
                reason = _m("Kaynak sınır çizgilerinin tamamı doğrudan modelspace geometrisi değil; INSERT bağlamı çözümlenemedi.")
                reasons.append(ret_record(
                    "KAYNAK_BAGLAMI_DOGRULANAMADI", candidate,
                    alt_neden="KAYNAK_LINE_MODELSPACE_DISI_VEYA_BULUNAMADI",
                    gerekce=reason,
                ))
        boundary_segments = []
        if eligible:
            for entity in entities:
                if entity.dxftype() == "LINE":
                    segment = (
                        (float(entity.dxf.start.x), float(entity.dxf.start.y)),
                        (float(entity.dxf.end.x), float(entity.dxf.end.y)),
                    )
                else:
                    segment = _acik_iki_nokta_poliline_wcs(entity)
                if segment is None or any(
                    not math.isfinite(float(value))
                    for point in segment for value in point
                ):
                    eligible = False
                    reason = _m("Kaynak sınırın düzlemsel WCS uçları doğrulanamadı.")
                    break
                boundary_segments.append(segment)
        if eligible:
            layers = {str(e.dxf.get("layer", "")) for e in entities}
            shared = candidate.get("ortak_aks_siniri", {})
            beam_layers = layers.intersection(katmanlar)
            shared_layers = set(shared.get("aks_katmanlari", ()))
            shared_ok = (shared.get("iki_tasiyici_kontur_temasi") is True
                         and len(beam_layers) == 1
                         and layers - beam_layers <= shared_layers
                         and len(entities) == 2)
            eligible = (len(layers) == 1 and next(iter(layers)) in katmanlar) or shared_ok
            if shared_ok:
                layers = beam_layers
            if not eligible:
                reason = _m("Kaynak sınır çizgileri aynı seçili katmanda değil.")
                reasons.append(ret_record(
                    "KAYNAK_BAGLAMI_DOGRULANAMADI", candidate,
                    alt_neden="KAYNAK_LINE_KATMANI_SECILI_DEGIL_VEYA_TUTARSIZ",
                    kaynak_line_katmanlari=sorted(layers),
                    gerekce=reason,
                ))
        try:
            (p, q) = candidate["geometri"]
            source_coordinates = [value for point in (p, q) for value in point[:2]]
            source_coordinates.extend(
                value
                for segment in boundary_segments
                for point in segment
                for value in point
            )
            if not all(math.isfinite(float(value)) for value in source_coordinates):
                raise ValueError(_m("Kaynak geometrisinde sonlu olmayan koordinat var"))
            dx, dy = q[0] - p[0], q[1] - p[1]
            length = math.hypot(dx, dy)
            if length <= 1e-12:
                eligible = False
                reason = _m("Geometrik eksen uzunluğu doğrulanamadı.")
            else:
                u = (dx / length, dy / length)
                n = (-u[1], u[0])
                bounds = []
                for segment in boundary_segments:
                    station_values = []
                    offset_values = []
                    for point in segment:
                        rx, ry = point[0] - p[0], point[1] - p[1]
                        station_values.append(rx * u[0] + ry * u[1])
                        offset_values.append(rx * n[0] + ry * n[1])
                    bounds.append((sum(offset_values) / len(offset_values), min(station_values), max(station_values)))
                # Source fragments can have independently rounded directions.
                # Cluster their offsets within the same endpoint-resolution
                # envelope used by the geometry matcher, while retaining a
                # large separation between opposite beam boundaries.
                coordinate_scale = max(1.0, *(abs(value) for value in source_coordinates))
                offset_epsilon = max(
                    2.0 * max(0.0, float(geometric_tolerance)),
                    math.ulp(coordinate_scale) * 8.0,
                )
                sides = []
                for offset, lo, hi in sorted(bounds):
                    if sides and abs(offset - sides[-1][0]) <= offset_epsilon:
                        count = sides[-1][3] + 1
                        sides[-1] = ((sides[-1][0] * (count - 1) + offset) / count,
                                     min(sides[-1][1], lo), max(sides[-1][2], hi), count)
                    else:
                        sides.append((offset, lo, hi, 1))
                width = abs(sides[-1][0] - sides[0][0]) if len(sides) == 2 else 0.0
                run_start = max(side[1] for side in sides) if len(sides) == 2 else 0.0
                run_end = min(side[2] for side in sides) if len(sides) == 2 else 0.0
                candidate_widths[ci] = width
                if width <= 1e-9 or run_end <= run_start:
                    eligible = False
                    reason = _m("İki kaynak sınır çizgisinin ortak boyuna aralığı ve genişliği doğrulanamadı.")
                elif eligible and len(layers) == 1:
                    candidate_frames[ci] = (p, u, n, run_start, run_end, width / 2, next(iter(layers)))
        except (KeyError, TypeError, ValueError, AttributeError):
            eligible = False
            width = 0.0
            length = 0.0
            u = n = (0.0, 0.0)
            reason = _m("Kaynak geometri etikete göre doğrulanamadı.")

        if not eligible:
            if not reasons:
                reasons.append(ret_record(
                    "KAYNAK_BAGLAMI_DOGRULANAMADI", candidate,
                    alt_neden="KAYNAK_GEOMETRI_DOGRULANAMADI",
                    gerekce=reason,
                ))
            tag_evidence.update({"durum": "BELIRSIZ", "ret_nedenleri": reasons, "gerekce": reason})
            continue

        considered = []
        unresolved_scope_labels = []
        for li, label in enumerate(labels):
            point, angle = label["koordinat"], label["aci"]
            if label["katman"] not in layers:
                continue
            if label.get("etiket_ankraji_cozulemedi"):
                unresolved_scope_labels.append(label)
                continue
            if not label.get("ankraj_bolge_icinde"):
                continue
            if point is None or angle is None:
                considered.append((float("inf"), li, None, None, None, None))
                continue
            rx, ry = point[0] - p[0], point[1] - p[1]
            station = rx * u[0] + ry * u[1]
            offset = abs(rx * n[0] + ry * n[1])
            along_outside = max(run_start - station, 0.0, station - run_end)
            distance = math.hypot(along_outside, offset)
            considered.append((distance, li, point, angle, station, offset))
            angle_diff = abs((angle - math.degrees(math.atan2(u[1], u[0])) + 90) % 180 - 90)
            section_evidence = _etiket_boyutu_geometriyle_uyusuyor(
                label, width, olcek_modeli
            )
            # NB annotations are retained for the separate rib/context path;
            # this relaxed main-beam association must not promote them.
            section_agrees = (label.get("etiket_aile", "").upper() != "NB" and (
                bool(section_evidence.get("matches"))
            ))
            anchor_to_strip = math.hypot(
                along_outside,
                max(offset - width / 2, 0.0),
            )
            # TEXT direction is a drafting choice and is sometimes rotated
            # across the member. Keep it as the normal path, but allow a
            # perpendicular/independently oriented tag when its insertion is
            # already in the measured beam corridor and its written section
            # width exactly supports that corridor. The text never validates
            # the scale or physical member.
            strict_anchor = (
                station >= run_start - 1e-6
                and station <= run_end + 1e-6
                and offset <= width / 2 + 1e-6
            )
            if strict_anchor and angle_diff <= 1.0:
                edges.setdefault(ci, set()).add(li)
                aligned_edges.add((ci, li))
                continue
            # A section label can sit just beyond a clipped/fragmented end.
            # Permit only a half-section-width endpoint neighborhood, and
            # only when the explicit width agrees exactly and the relation is
            # otherwise geometrically unique (enforced by the bipartite
            # ownership check below). This replaces a hard orientation gate
            # with two independent local facts without snapping the label to
            # an arbitrary nearby candidate.
            if (angle_diff > 1.0 and section_agrees
                    and along_outside > 1e-9
                    and offset <= width / 2 + 1e-9
                    and anchor_to_strip <= width / 2 + 1e-9):
                edges.setdefault(ci, set()).add(li)
                label.setdefault("beam_body_adjacency", {})[str(ci)] = {
                    "status": "SECTION_WIDTH_SUPPORTED_ENDPOINT_PROXIMITY",
                    "text_direction_difference_degrees": angle_diff,
                    "anchor_to_measured_beam_strip_raw": anchor_to_strip,
                    "endpoint_extension_limit_raw": width / 2,
                    "section_evidence": section_evidence,
                    "physical_beam_relationship_verified": False,
                    "selected_scale_is_physically_validated": False,
                }
                continue
            # Body overlap alone remains a review hint for an unconnected
            # two-line corridor. A source carrier-outline contact supplies
            # independent topology evidence for that representation too.
            # Existing fragmented-boundary associations remain supported.
            control_box = label.get("text_kontrol_zarfi_wcs")
            carrier_contact = any(
                contact.get("endpoint_inside_or_on_outline")
                and contact.get("carrier_source_handles")
                for contact in evidence.get("uc_destegi", {}).get("kontur_temas_adaylari", ())
            )
            body_context_supported = len(boundary_segments) >= 3 or carrier_contact
            if (angle_diff <= 1.0 and len(boundary_segments) >= 2
                    and body_context_supported and control_box
                    and olcek_modeli is not None and label.get("kesit_notu")):
                projected_body = _text_kiris_eksen_araliklari(
                    control_box.get("kontrol_noktalari_wcs", ()), p, u, n
                )
                note_dimensions = label.get("kesit_notu_yazim_sirasi") or label["kesit_notu"]
                geometric_width = olcek_modeli.uzunluk_hamdan_fiziksele(
                    width, _kesit_notu_birimi(label.get("metin", "")))
                precision = int(label.get("kesit_notu_onbasamak", 0))
                display_half_step = float(Decimal(5).scaleb(-(precision + 1)))
                section_width_matches = any(
                    abs(float(dimension) - geometric_width) <= display_half_step
                    for dimension in note_dimensions
                )
                if projected_body is not None and section_width_matches:
                    body_run, body_strip = projected_body
                    body_overlaps = (
                        body_run[1] >= run_start - 1e-9
                        and body_run[0] <= run_end + 1e-9
                        and body_strip[1] >= -width / 2 - 1e-9
                        and body_strip[0] <= width / 2 + 1e-9
                    )
                    anchor_distance = math.hypot(
                        max(run_start - station, 0.0, station - run_end),
                        max(abs(offset) - width / 2, 0.0),
                    )
                    if body_overlaps and anchor_distance <= width + 1e-9:
                        edges.setdefault(ci, set()).add(li)
                        label.setdefault("beam_body_adjacency", {})[str(ci)] = {
                            "status": "ROTATED_TEXT_BODY_AND_SECTION_WIDTH_SUPPORT",
                            "text_body_overlaps_source_beam_strip": True,
                            "source_carrier_outline_contact_supports_relation": bool(carrier_contact),
                            "section_note_width_matches_under_selected_scale_hypothesis": True,
                            "selected_scale_hypothesis_raw_per_unit": olcek_modeli.ham_birim_per_birim,
                            "selected_scale_is_physically_validated": False,
                            "physical_beam_relationship_verified": False,
                            "association_is_one_to_one_checked": True,
                        }
                        continue
            # Some drafting styles place the insertion point just outside a
            # beam strip while the rendered label body remains adjacent. Use
            # the source text extent and its own height, not an engineering
            # width tolerance; the result still enters the one-to-one graph.
            text_box = label.get("text_aabb_wcs")
            text_height = label.get("yukseklik")
            if (angle_diff <= 1.0 and text_box and label.get("entity_type") == "TEXT"
                    and text_height is not None and text_height > 0):
                x0, y0, x1, y1 = text_box
                body_points = label.get("text_yonlu_kutu_wcs") or (
                    (x0, y0, 0.0), (x1, y0, 0.0), (x1, y1, 0.0), (x0, y1, 0.0))
                projected = _text_kiris_eksen_araliklari(body_points, p, u, n)
                if projected is not None:
                    body_run, body_strip = projected
                    run_gap = max(run_start - body_run[1], body_run[0] - run_end, 0.0)
                    strip_gap = max(-width / 2 - body_strip[1], body_strip[0] - width / 2, 0.0)
                    adjacency_limit = 0.2 * float(text_height)
                    if run_gap <= 1e-6 and 1e-6 < strip_gap <= adjacency_limit:
                        edges.setdefault(ci, set()).add(li)
                        label.setdefault("beam_body_adjacency", {})[str(ci)] = {
                            "status": "TEXT_BODY_ADJACENT_TO_SOURCE_BEAM_STRIP",
                            "body_strip_gap_raw": strip_gap,
                            "typographic_adjacency_limit_raw": adjacency_limit,
                            "limit_basis": "SOURCE_TEXT_HEIGHT_FRACTION",
                            "physical_beam_relationship_verified": False,
                        }

        # Explain the nearest scoped direct-modelspace KZ annotation only.
        # This is diagnostic ranking, not an association and has no acceptance
        # threshold; the established edge conditions above remain unchanged.
        if not edges.get(ci):
            if unresolved_scope_labels:
                reasons.append(ret_record(
                    "KAYNAK_BAGLAMI_DOGRULANAMADI", candidate,
                    alt_neden="ETIKET_ANALIZ_BOLGESINDE_MI_BILINMIYOR",
                    kaynak_text_handlelari=[x["kaynak_handle"] for x in unresolved_scope_labels],
                    gerekce=_m("Aynı katmandaki bazı KZ metinlerinin ankrajı çözülemedi; analiz bölgesi içinde olup olmadıkları belirlenemedi."),
                ))
            if considered:
                _, li, point, angle, station, offset = min(considered, key=lambda x: x[0])
                label = labels[li]
                if point is None or angle is None:
                    reasons.append(ret_record(
                        "KAYNAK_BAGLAMI_DOGRULANAMADI", candidate, label,
                        alt_neden="TEXT_ANKRAJI_VEYA_YONU_COZULMEDI",
                        gerekce=_m("En yakın aynı katman KZ metninin WCS ankrajı veya yönü çözülemedi; ilişki kurulmadı."),
                    ))
                else:
                    angle_diff = abs((angle - math.degrees(math.atan2(u[1], u[0])) + 90) % 180 - 90)
                    failed = []
                    if station < run_start - 1e-6 or station > run_end + 1e-6:
                        failed.append(ret_record(
                            "ETIKET_BOYLAM_DISINDA", candidate, label,
                            istasyon=station, ortak_boy_araligi=[run_start, run_end],
                            boyuna_fark=max(run_start - station, 0.0, station - run_end),
                            gerekce=_m("Etiket ankrajı kaynak sınır çizgilerinin ortak boy aralığının dışında."),
                        ))
                    if offset > width / 2 + 1e-6:
                        failed.append(ret_record(
                            "ETIKET_SERIT_DISINDA", candidate, label,
                            dik_ofset=offset, serit_yarigenisligi=width / 2,
                            serit_farki=offset - width / 2,
                            gerekce=_m("Etiket ankrajının kiriş eksenine dik uzaklığı geometrik şerit yarı genişliğini aşıyor."),
                        ))
                    if angle_diff > 1.0:
                        failed.append(ret_record(
                            "ETIKET_YON_UYUSMAZLIGI", candidate, label,
                            etiket_yon_acisi=angle, kiris_yon_acisi=math.degrees(math.atan2(u[1], u[0])) % 180,
                            yon_farki_derece=angle_diff, izin_verilen_yon_farki_derece=1.0,
                            kesit_genisligi_destegi=_kesit_notu_kaniti(
                                label, candidate_widths.get(ci, 0.0), olcek_modeli
                            ),
                            gerekce=_m("Metin yönü tek başına kullanılmadı; ilişki için eksen içi konum veya ölçüyle desteklenen uç yakınlığı da doğrulanmadı."),
                        ))
                    reasons.extend(failed)
            if not reasons:
                scoped_labels = [label for label in labels if label["katman"] in layers and label.get("ankraj_bolge_icinde")]
                unresolved = [label for label in labels if label["katman"] in layers and label.get("etiket_ankraji_cozulemedi")]
                if unresolved:
                    if not unresolved_scope_labels:
                        reasons.append(ret_record(
                            "KAYNAK_BAGLAMI_DOGRULANAMADI", candidate,
                            alt_neden="ETIKET_ANALIZ_BOLGESINDE_MI_BILINMIYOR",
                            kaynak_text_handlelari=[x["kaynak_handle"] for x in unresolved],
                            gerekce=_m("Aynı katmandaki bazı KZ metinlerinin ankrajı çözülemedi; analiz bölgesi içinde olup olmadıkları belirlenemedi."),
                        ))
                else:
                    reasons.append(ret_record(
                        "ETIKET_ESLESMEDI" if scoped_labels else "ETIKET_BULUNAMADI", candidate,
                        incelenen_katmanlar=sorted(layers),
                        analiz_bolgesi=list(region),
                        kaynak_modelspace_kz_etiket_sayisi=len(scoped_labels),
                        desteklenen_etiket_kapsami=_m("dogrudan_modelspace_TEXT_MTEXT; INSERT_ici_etiketler_eslestirilmez"),
                        gerekce=(_m("Seçili kaynak katman ve analiz bölgesinde doğrudan modelspace KZ etiketi bulunamadı.")
                                  if not scoped_labels else
                                  _m("Aynı katman ve analiz bölgesinde KZ etiketi var; kaynak geometriyle ilişki koşulları doğrulanamadı.")),
                    ))
            elif any(label["katman"] in layers and label.get("bolge_kapsami_dogrulandi") for label in labels):
                # Summary code distinguishes present-but-unmatched labels from
                # the true absence case; detailed geometric rejection codes
                # above remain separate and identify only the nearest text.
                reasons.append(ret_record(
                    "ETIKET_ESLESMEDI", candidate,
                    kaynak_modelspace_kz_etiket_sayisi=sum(
                        label["katman"] in layers and label.get("bolge_kapsami_dogrulandi")
                        for label in labels
                    ),
                    gerekce=_m("Seçili katman ve bölgede KZ etiketleri var, ancak hiçbir ilişki doğrulanmadı."),
                ))

    label_edges = {}
    for ci, lis in edges.items():
        for li in lis:
            label_edges.setdefault(li, set()).add(ci)
    # A tag inside two competing source corridors is ambiguous by position
    # alone. If its written section dimensions match exactly one candidate's
    # measured separation at the note's displayed precision, keep that
    # candidate as the sole association. A lone geometric candidate remains
    # associable even if its section note disagrees: that disagreement is
    # reported separately rather than erasing the drafting relationship.
    for li, owners in tuple(label_edges.items()):
        label = labels[li]
        if len(owners) < 2 or not label.get("kesit_notu"):
            continue
        supported = [
            ci for ci in owners
            if _etiket_boyutu_geometriyle_uyusuyor(
                label, candidate_widths.get(ci, 0.0), olcek_modeli
            ).get("matches")
        ]
        if len(supported) != 1:
            continue
        chosen = supported[0]
        label_edges[li] = {chosen}
        for ci in owners - {chosen}:
            edges[ci].discard(li)
            ret_reasons[ci].append(ret_record(
                "ETIKET_KESIT_BOYUTU_RAKIPLERI_AYIRDI", candidates[ci], label,
                geometrik_genislik_ham=candidate_widths.get(ci),
                yazili_kesit_olculeri=label.get("kesit_notu_yazim_sirasi") or label.get("kesit_notu"),
                secilen_aday_handlelari=list(candidates[chosen].get("kaynak_handle", ())),
                gerekce=(_m("Etiket konumundan birden fazla sınır adayı yarışıyordu; yazılı kesit boyutlarından "
                         "biri yalnız bir adayın geometrik aralığıyla yazım hassasiyetinde uyuştu. "
                         "Bu çizim-içi ilişki fiziksel kiriş doğrulaması değildir.")),
            ))
    # A tag written along one member, with its anchor inside that member's
    # strip, owns that member rather than a perpendicular pair whose end it
    # merely touches (P001 KB10: two rib-pocket walls 50 cm apart end at the
    # beam face beside the tag). Only applied when exactly one owner is
    # aligned; the others joined through end proximity or body overlap.
    for li, owners in tuple(label_edges.items()):
        if len(owners) < 2:
            continue
        aligned = [ci for ci in owners if (ci, li) in aligned_edges]
        if len(aligned) != 1:
            continue
        chosen = aligned[0]
        label = labels[li]
        label_edges[li] = {chosen}
        for ci in owners - {chosen}:
            edges[ci].discard(li)
            ret_reasons[ci].append(ret_record(
                "ETIKET_YONU_VE_SERIDI_RAKIBI_AYIRDI", candidates[ci], label,
                secilen_aday_handlelari=list(candidates[chosen].get("kaynak_handle", ())),
                gerekce=_m("Etiket yalnız bir adayın şeridi içinde ve o adayın doğrultusunda yazılmış; "
                           "bu aday yalnız uç yakınlığıyla ilişkiliydi."),
            ))
    strict_label_owners = {}
    for ci, lis in edges.items():
        for li in lis:
            strict_label_owners.setdefault(li, set()).add(ci)

    # A narrow geometric pair can sit wholly inside a wider, uniquely
    # labelled beam corridor (for example, a rib or an auxiliary line drawn
    # within the beam footprint). Keep its source geometry, but do not report
    # it as a second confident main-beam candidate when the owner label's
    # written section supports only the wider corridor. This is deliberately
    # an ambiguity classification: containment does not prove that the inner
    # pair is a rib, nor that it is physically part of the labelled beam.
    if olcek_modeli is not None:
        for ci, candidate in enumerate(candidates):
            if (candidate.get("guven") != "GEOMETRIK" or edges.get(ci)
                    or ci not in candidate_frames):
                continue
            p, u, n, start, end, half, layer = candidate_frames[ci]
            width = candidate_widths.get(ci, 0.0)
            if width <= 0:
                continue
            candidate_endpoints = (
                (p[0] + u[0] * start, p[1] + u[1] * start),
                (p[0] + u[0] * end, p[1] + u[1] * end),
            )
            coordinate_scale = max(1.0, *(abs(v) for point in candidate_endpoints for v in point))
            epsilon = max(
                2.0 * max(0.0, float(geometric_tolerance)),
                math.ulp(coordinate_scale) * 16.0,
            )
            competing_owners = []
            for li, owner_indices in strict_label_owners.items():
                if len(owner_indices) != 1:
                    continue
                owner_index = next(iter(owner_indices))
                if owner_index == ci or owner_index not in candidate_frames:
                    continue
                owner = candidates[owner_index]
                if owner.get("guven") != "GEOMETRIK":
                    continue
                owner_width = candidate_widths.get(owner_index, 0.0)
                if owner_width <= width:
                    continue
                owner_section = _etiket_boyutu_geometriyle_uyusuyor(
                    labels[li], owner_width, olcek_modeli
                )
                if not owner_section.get("matches"):
                    continue
                if _etiket_boyutu_geometriyle_uyusuyor(
                    labels[li], width, olcek_modeli
                ).get("matches"):
                    continue
                p0, u0, n0, start0, end0, half0, layer0 = candidate_frames[owner_index]
                if layer.casefold() != layer0.casefold():
                    continue
                if abs(u[0] * u0[1] - u[1] * u0[0]) > math.sin(math.radians(1.0)):
                    continue
                owner_start_point = (p0[0] + u0[0] * start0, p0[1] + u0[1] * start0)
                owner_end_point = (p0[0] + u0[0] * end0, p0[1] + u0[1] * end0)
                owner_interval = sorted(
                    (owner_start_point[0] * u[0] + owner_start_point[1] * u[1],
                     owner_end_point[0] * u[0] + owner_end_point[1] * u[1])
                )
                candidate_interval = sorted(
                    (candidate_endpoints[0][0] * u[0] + candidate_endpoints[0][1] * u[1],
                     candidate_endpoints[1][0] * u[0] + candidate_endpoints[1][1] * u[1])
                )
                overlap = min(owner_interval[1], candidate_interval[1]) - max(
                    owner_interval[0], candidate_interval[0]
                )
                shorter_run = min(owner_interval[1] - owner_interval[0],
                                  candidate_interval[1] - candidate_interval[0])
                if overlap <= epsilon or overlap < shorter_run - epsilon:
                    continue
                # Check both ends of the shared interval. A small angular
                # difference can move a long rail outside the wider corridor;
                # testing only its starting point is not containment.
                shared_start = max(owner_interval[0], candidate_interval[0])
                shared_end = min(owner_interval[1], candidate_interval[1])
                p_station = p[0] * u[0] + p[1] * u[1]
                offsets = [abs((p[0] + u[0] * (station - p_station) - p0[0]) * n0[0]
                               + (p[1] + u[1] * (station - p_station) - p0[1]) * n0[1])
                           for station in (shared_start, shared_end)]
                center_offset = max(offsets)
                projected_half = half * abs(n[0] * n0[0] + n[1] * n0[1])
                if center_offset + projected_half > half0 + epsilon:
                    continue
                competing_owners.append((owner_index, li, center_offset, overlap, owner_section))
            if len(competing_owners) != 1:
                continue
            owner_index, li, center_offset, overlap, owner_section = competing_owners[0]
            label = labels[li]
            reason = {
                "durum": "DAHA_GENIS_KESIT_DESTEKLI_KORIDOR_ICINDE_BELIRSIZ_ALT_CIFT",
                "etiket": label["etiket"],
                "etiket_kaynak_handle": label["kaynak_handle"],
                "etiket_sahibi_kaynak_handlelari": list(candidates[owner_index].get("kaynak_handle", [])),
                "aday_kaynak_handlelari": list(candidate.get("kaynak_handle", [])),
                "aday_genisligi_ham": width,
                "etiket_sahibi_genisligi_ham": candidate_widths[owner_index],
                "aday_kesit_boyutuyla_destekleniyor": False,
                "etiket_sahibi_kesit_boyutuyla_destekleniyor": True,
                "ortak_katman": layer,
                "paralellik_geometrik_kontrolu_gecti": True,
                "daha_genis_koridor_icinde_kalma": True,
                "eksenel_ortusme_ham": overlap,
                "merkez_cizgileri_arasi_dik_mesafe_ham": center_offset,
                "siniflandirma": "BELIRSIZ_KIRIS_DISI_GEOMETRI_HIPOTEZI",
                "nervur_oldugu_dogrulanmadi": True,
                "fiziksel_kiris_dogrulandi": False,
                "gerekce": (
                    _m("Bu çizgi çifti, aynı katmandaki daha geniş ve tekil olarak eşleşmiş; "
                    "yazılı kesit boyutlarından biriyle çizim-içi ölçekte desteklenen bir koridorun "
                    "içinde ve onunla paralel/örtüşen konumda. Dar çiftin ana kiriş olduğu veya "
                    "nervür olduğu kanıtlanmadığından geometrisi korunarak belirsiz bırakıldı.")
                ),
            }
            candidate["guven"] = "BELIRSIZ"
            candidate.setdefault("kanitlar", {})["rakip_kesit_destekli_koridor"] = reason
            candidate["kanitlar"].setdefault("kaynak_etiket", {}).setdefault(
                "ret_nedenleri", []
            ).append({"kod": "KESIT_DESTEKLI_GENIS_KORIDOR_ICINDE_ALT_CIFT", **reason})
            candidate["kanitlar"].setdefault("fiziksel_kiris_dogrulandi", False)

    for ci, candidate in enumerate(candidates):
        tag_evidence = candidate["kanitlar"]["kaynak_etiket"]
        if candidate.get("geometri_turu") == "KAPALI_AKS_BALONU_CEVRIMI":
            continue
        lis = edges.get(ci, set())
        if len(lis) == 1:
            li = next(iter(lis))
            if len(label_edges.get(li, set())) == 1:
                label = labels[li]
                tag_evidence.update({
                    "durum": "KAYNAKTA_ESLESTI",
                    "etiket": label["etiket"],
                    "metin": label["metin"],
                    "kaynak_handle": label["orijinal_kaynak_handle"],
                    "katman": label["katman"],
                    "koordinat": label["koordinat"],
                    "insert_zinciri": label["insert_zinciri"],
                    "metin_govdesi_kaniti": label.get("beam_body_adjacency", {}).get(str(ci)),
                    "gerekce": (
                        _m("Kaynak INSERT zincirinden WCS'ye taşınan etikette yön, katman ve tekil eşleşme koşulları sağlandı; ölçek ve fiziksel kiriş doğrulanmış sayılmaz.")
                        if label["insert_zinciri"] else (
                        _m("Aynı kaynak modelspace katmanında tekil eşleşme; etiket ankrajı uç aralığı dışında olduğundan döndürülmüş yazı gövdesi örtüşmesi ve kesit ölçüsü mevcut ölçek hipotezi altında destekleyici kanıt olarak kullanıldı. Ölçek ve fiziksel kiriş doğrulanmış sayılmaz.")
                        if label.get("beam_body_adjacency", {}).get(str(ci))
                        else _m("Aynı kaynak modelspace katmanında; yön, eksen aralığı ve kesit şeridi koşulları sağlandı, eşleşme tekil. Kesit notu ayrı kanıt olarak sınıflandırıldı.")
                        )
                    ),
                    "ret_nedenleri": [],
                })
                candidate["kanitlar"]["kesit_notu"] = _kesit_notu_kaniti(
                    label, candidate_widths[ci], olcek_modeli
                )
                continue
        possible = [labels[li]["kaynak_handle"] for li in lis]
        competing_candidates = set().union(*(label_edges.get(li, set()) for li in lis)) if lis else set()
        if len(lis) > 1 or len(competing_candidates) > 1:
            related_labels = sorted(set(lis).union(*(set(edges.get(other, set())) for other in competing_candidates)))
            reasons = ret_reasons[ci]
            reasons.append(ret_record(
                "BIRDEN_FAZLA_OLASI_ESLESME", candidate,
                incelenen_text_handlelari=[labels[index]["kaynak_handle"] for index in related_labels],
                cakisan_kaynak_line_handlelari=sorted({
                    str(handle)
                    for other in competing_candidates
                    for handle in candidates[other].get("kaynak_handle", [])
                }),
                gerekce=_m("Mevcut geometrik koşulları sağlayan etiket/geometri ilişkisi tekil değil; kaynak etiketi doğrulanmadı."),
            ))
        reason = _m("Birden fazla etiket/geometri olasılığı var; otomatik ilişki kurulmadı.") if possible or len(competing_candidates) > 1 else tag_evidence.get("gerekce", "Tekil bir kaynak pafta etiketi eşleşmesi bulunamadı.")
        tag_evidence.update({"durum": "BELIRSIZ", "olasi_kaynak_handlelar": possible, "ret_nedenleri": ret_reasons[ci], "gerekce": reason})

    # Preserve separate candidate segments while linking a source annotation
    # to a unique, width-compatible continuation around a joint. This is an
    # association hypothesis, not an exact label match or physical-member
    # count. A label may have no strict owner when its anchor sits just outside
    # the common run; in that case geometry, written section, layer and
    # competing segments must jointly yield one unambiguous local group.
    for li, label in enumerate(labels):
        owners = label_edges.get(li, set())
        primary_choices = []
        if len(owners) == 1:
            primary_choices = [(next(iter(owners)), 0.0)]
        elif not owners and label.get("koordinat") is not None and label.get("aci") is not None:
            for ci, frame in candidate_frames.items():
                if ci in edges or candidates[ci].get("guven") != "GEOMETRIK":
                    continue
                p, u, n, start, end, half, layer = frame
                if layer.casefold() != str(label.get("katman", "")).casefold():
                    continue
                width = candidate_widths.get(ci, 0.0)
                if width <= 0:
                    continue
                section = _kesit_notu_kaniti(label, width, olcek_modeli)
                if section.get("durum") == "YAZIM_HASSASIYETINDE_UYUSMAZ":
                    continue
                angle = math.degrees(math.atan2(u[1], u[0]))
                if abs((label["aci"] - angle + 90) % 180 - 90) > 1.0:
                    continue
                dx, dy = label["koordinat"][0]-p[0], label["koordinat"][1]-p[1]
                station = dx*u[0] + dy*u[1]
                lateral = abs(dx*n[0] + dy*n[1])
                gap = max(start-station, 0.0, station-end)
                height = label.get("yukseklik") or 0.0
                distance = math.hypot(gap, lateral)
                if distance <= half + max(0.0, float(height))/2:
                    primary_choices.append((ci, distance))
        if not primary_choices:
            continue
        primary_choices.sort(key=lambda item: (item[1], item[0]))
        if len(primary_choices) > 1 and math.isclose(
            primary_choices[0][1], primary_choices[1][1], rel_tol=1e-12, abs_tol=0.0
        ):
            continue
        primary_index = primary_choices[0][0]
        primary = candidates[primary_index]
        primary_frame = candidate_frames.get(primary_index)
        if primary_frame is None:
            continue
        p0, u0, n0, start0, end0, half0, layer0 = primary_frame
        primary_width = candidate_widths.get(primary_index, 0.0)
        if primary_width <= 0:
            continue
        related = []
        for ci, candidate in enumerate(candidates):
            if ci == primary_index or ci not in candidate_frames:
                continue
            if candidate.get("guven") != "GEOMETRIK" or edges.get(ci):
                continue
            p1, u1, n1, start1, end1, half1, layer1 = candidate_frames[ci]
            if layer1.casefold() != layer0.casefold():
                continue
            if abs(u0[0]*u1[1] - u0[1]*u1[0]) > math.sin(math.radians(1.0)):
                continue
            width1 = candidate_widths.get(ci, 0.0)
            if width1 <= 0:
                continue
            section = _kesit_notu_kaniti(label, width1, olcek_modeli)
            if section.get("durum") == "YAZIM_HASSASIYETINDE_UYUSMAZ":
                continue
            coordinate_scale = max(1.0, *(abs(value) for point in (p0, p1) for value in point))
            epsilon = max(math.ulp(coordinate_scale) * 16, 1e-12)
            lateral = abs((p1[0]-p0[0])*n0[0] + (p1[1]-p0[1])*n0[1])
            # The two member corridors must touch/overlap. This is derived
            # from their measured half widths and does not merge their axes.
            if lateral > half0 + half1 + epsilon:
                continue
            a1 = (p1[0]+u1[0]*start1, p1[1]+u1[1]*start1)
            b1 = (p1[0]+u1[0]*end1, p1[1]+u1[1]*end1)
            projected = [((point[0]-p0[0])*u0[0] + (point[1]-p0[1])*u0[1]) for point in (a1,b1)]
            interval1 = min(projected), max(projected)
            gap = max(start0-interval1[1], interval1[0]-end0, 0.0)
            if gap > max(primary_width, width1) + epsilon:
                continue
            related.append((ci, gap, lateral, section))
        if len(related) != 1:
            continue
        ci, gap, lateral, section = related[0]
        group_id = f"{label['kaynak_handle']}:{primary.get('kaynak_handle', [''])[0]}"
        for member_index in (primary_index, ci):
            member = candidates[member_index]
            group = {
                "durum": "KAYNAK_ETIKETIYLE_ILISKILI_SEGMENT_ADAYI",
                "grup_kimligi": group_id,
                "etiket": label["etiket"],
                "etiket_kaynak_handle": label["kaynak_handle"],
                "segment_sayisi": 2,
                "fiziksel_uye_sayisi_dogrulandi": False,
                "not": _m("Aynı kaynak etiketi, ortak katman, kesit genişliği ve birleşim aralığı uyumlu iki geometrik adayla ilişkilendirildi; segmentler birleştirilmedi ve fiziksel kiriş sayısı doğrulanmadı."),
            }
            member["kaynak_etiket_segment_grubu"] = group
            member.setdefault("kanitlar", {}).setdefault("kaynak_etiket", {}).setdefault(
                "segment_grubu_adayi", {
                    "durum": group["durum"],
                    "etiket": label["etiket"],
                    "etiket_kaynak_handle": label["kaynak_handle"],
                    "segment_grubu": group,
                    "eslesme_kaniti": {
                        "kaynak_handlelari": list(member.get("kaynak_handle", [])),
                        "eksensel_bosluk_ham": gap,
                        "yanal_koridor_farki_ham": lateral,
                        "kesit_notu": section,
                        "fiziksel_kiris_dogrulandi": False,
                    },
                }
            )

    _ikinci_asama_etiket_kaniti(
        candidates, labels, candidate_frames, label_edges, region, source_doc, analysis_unit
    )
    _ayrik_kesit_notu_adaylarini_bagla(
        candidates, source_doc, candidate_frames, candidate_widths, olcek_modeli
    )


def _uc_destegi_kaniti(p, q, centers):
    distances = []
    for endpoint in (p, q):
        nearest = min((math.dist(endpoint, center) for center in centers), default=None)
        distances.append({"uc": tuple(endpoint), "en_yakin_kolon_merkezi_mesafesi": nearest})
    return {
        "durum": "BELIRSIZ",
        "kolon_merkezi_yakinligi": distances,
        "fiziksel_mesnet_dogrulandi": False,
        "gerekce": _m("Kolon merkezi mesafesi sınır geometrisi veya birleşim topolojisi değildir; fiziksel uç desteği doğrulanmadı."),
    }


_TASIYICI_KONTUR_ONBELLEK = {}


def _tasiyici_kontur_temas_kaniti(p, q, tasiyicilar, handle_map=None):
    """Report beam-axis endpoints lying on or inside a source carrier outline.

    This is geometric contact evidence only. It does not infer a support,
    structural adequacy, or a physical beam/column classification.
    """
    def icinde(point, polygon):
        x, y = point
        inside = False
        for a, b in zip(polygon, polygon[1:] + polygon[:1]):
            ax, ay = a[:2]
            bx, by = b[:2]
            if (ay > y) != (by > y):
                crossing_x = (bx - ax) * (y - ay) / (by - ay) + ax
                if x < crossing_x:
                    inside = not inside
        return inside

    def edge_distance(point, polygon):
        best = math.inf
        for a, b in zip(polygon, polygon[1:] + polygon[:1]):
            ax, ay = a[:2]
            bx, by = b[:2]
            dx, dy = bx - ax, by - ay
            length_sq = dx * dx + dy * dy
            if length_sq <= 0:
                best = min(best, math.dist(point, (ax, ay)))
                continue
            t = max(0.0, min(1.0, ((point[0] - ax) * dx + (point[1] - ay) * dy) / length_sq))
            best = min(best, math.dist(point, (ax + t * dx, ay + t * dy)))
        return best

    # Carrier outlines and their tolerances are the same for every beam
    # candidate; G02 recomputed them for 10 340 candidates x all carriers
    # (106 s). A point outside an outline's box widened by its tolerance is
    # neither inside nor within tolerance of it, so it is skipped exactly.
    cache = yuva("kiris.tasiyici_kontur", _TASIYICI_KONTUR_ONBELLEK)
    signature = tuple(id(carrier) for carrier in tasiyicilar or ())
    if cache.get("kaynak") is not tasiyicilar or cache.get("imza") != signature:
        prepared = []
        for carrier in tasiyicilar or ():
            polygon = tuple(getattr(carrier, "geometri_noktalari", ()) or ())
            if len(polygon) < 3:
                continue
            try:
                values = [float(value) for vertex in polygon for value in vertex[:2]]
                if not all(math.isfinite(value) for value in values):
                    continue
                box = getattr(carrier, "kutu", None)
                span = max((box[2] - box[0]), (box[3] - box[1])) if box else 0.0
                numeric_tol = max(math.ulp(max(1.0, *(abs(value) for value in values))) * 16,
                                  math.ulp(max(1.0, span)) * 16)
                xs, ys = values[0::2], values[1::2]
                prepared.append((carrier, polygon, numeric_tol,
                                 (min(xs) - numeric_tol, min(ys) - numeric_tol,
                                  max(xs) + numeric_tol, max(ys) + numeric_tol)))
            except (AttributeError, IndexError, TypeError, ValueError, ZeroDivisionError, OverflowError):
                continue
        cache.clear()
        cache.update(kaynak=tasiyicilar, imza=signature, hazir=prepared)

    contacts = []
    for endpoint_name, point in (("START", p), ("END", q)):
        for carrier, polygon, numeric_tol, (x0, y0, x1, y1) in cache["hazir"]:
            try:
                if not (x0 <= point[0] <= x1 and y0 <= point[1] <= y1):
                    continue
                inside = icinde(point, list(polygon))
                distance = edge_distance(point, list(polygon))
                if not inside and distance > numeric_tol:
                    continue
                mapping = handle_map or {}
                handles = tuple(dict.fromkeys(
                    str(mapping.get(str(handle), handle)) for handle in
                    (getattr(carrier, "kaynak_handleleri", ()) or
                     (getattr(carrier, "kaynak_handle", ""),)) if handle
                ))
                contacts.append({
                    "beam_axis_endpoint": endpoint_name,
                    "endpoint_wcs_raw": tuple(point),
                    "carrier_source_handles": list(handles),
                    "carrier_layer": str(getattr(carrier, "katman", "") or ""),
                    "carrier_geometry_type": str(getattr(carrier, "tur", "")),
                    "endpoint_inside_or_on_outline": bool(inside or distance <= numeric_tol),
                    "outline_distance_raw": 0.0 if inside else distance,
                    "physical_support_verified": False,
                })
            except (AttributeError, IndexError, TypeError, ValueError, ZeroDivisionError, OverflowError):
                continue
    return contacts


def _hucre(pt, boyut):
    x, y = pt[0] / boyut, pt[1] / boyut
    if not (math.isfinite(x) and math.isfinite(y)):
        # NaN never equals a key (nor does NaN + dx), so a non-finite point
        # has no grid neighbours: nothing is within tolerance of it anyway.
        # It used to raise OverflowError (fuzz finding).
        return (float("nan"), float("nan"))
    return (int(math.floor(x)), int(math.floor(y)))


def _izgara_kur(noktalar, boyut):
    izgara: dict[tuple[int, int], list[tuple[float, float]]] = {}
    for pt in noktalar:
        izgara.setdefault(_hucre(pt, boyut), []).append(pt)
    return izgara


def _en_yakin_nokta(pt, izgara, boyut, max_mesafe):
    gx, gy = _hucre(pt, boyut)
    en_iyi = None
    en_d = max_mesafe
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for c in izgara.get((gx + dx, gy + dy), ()):
                d = math.dist(c, pt)
                if d <= en_d:
                    en_d = d
                    en_iyi = c
    return en_iyi


def _nokta_dogru_parcasi_mesafe(p, a, b):
    vx, vy = b[0] - a[0], b[1] - a[1]
    l2 = vx * vx + vy * vy
    if l2 == 0:
        return math.dist(p, a)
    t = max(0.0, min(1.0, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / l2))
    return math.dist(p, (a[0] + t * vx, a[1] + t * vy))


def _perde_segmentleri(msp, perde_katmanlari):
    if not perde_katmanlari:
        return []
    segler = []
    for pl in katmandakiler(msp, "LWPOLYLINE", perde_katmanlari):
        pts = kose_listesi_wcs(pl)
        n = len(pts)
        for i in range(n if pl.closed else n - 1):
            segler.append((pts[i], pts[(i + 1) % n]))
    for l in katmandakiler(msp, "LINE", perde_katmanlari):
        segler.append(((l.dxf.start.x, l.dxf.start.y), (l.dxf.end.x, l.dxf.end.y)))
    return segler


def _kapali_aks_sembolu_cevrimleri(source_doc, katmanlar, analiz_bolgesi=None):
    """Find source LINE cycles shaped and annotated like grid bubbles.

    This is deliberately topological: endpoints must coincide exactly, the
    component must be a simple even-sided closed polygon, opposite sides must
    be parallel and equal in length, and a single grid-like TEXT anchor must
    lie strictly inside it. It does not use a size/aspect-ratio cutoff. The
    result is evidence for a drawing symbol, not a structural classification.
    """
    if source_doc is None:
        return {}
    layers = {str(layer).upper() for layer in katmanlar or ()}
    if not layers:
        return {}
    try:
        source_msp = source_doc.modelspace()
        lines = [entity for entity in source_msp.query("LINE")
                 if str(entity.dxf.get("layer", "")).upper() in layers]
    except (AttributeError, TypeError):
        return {}

    by_handle = {}
    at_endpoint = {}
    for entity in lines:
        handle = str(entity.dxf.get("handle", ""))
        try:
            start = tuple(float(value) for value in entity.dxf.start)
            end = tuple(float(value) for value in entity.dxf.end)
        except (TypeError, ValueError, OverflowError):
            continue
        if (not handle or len(start) != 3 or len(end) != 3
                or not all(math.isfinite(value) for value in (*start, *end))
                or start == end):
            continue
        by_handle[handle] = (entity, start, end)
        at_endpoint.setdefault(start, []).append(handle)
        at_endpoint.setdefault(end, []).append(handle)

    adjacency = {handle: set() for handle in by_handle}
    for incident in at_endpoint.values():
        for handle in incident:
            adjacency[handle].update(other for other in incident if other != handle)

    def point_inside(point, polygon):
        x, y = point
        inside = False
        for index, (x1, y1) in enumerate(polygon):
            x2, y2 = polygon[(index + 1) % len(polygon)]
            cross = (x2 - x1) * (y - y1) - (y2 - y1) * (x - x1)
            if (abs(cross) <= 1e-12 * max(1.0, math.hypot(x2 - x1, y2 - y1))
                    and min(x1, x2) <= x <= max(x1, x2)
                    and min(y1, y2) <= y <= max(y1, y2)):
                return False
            if (y1 > y) != (y2 > y):
                intersection_x = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
                if x < intersection_x:
                    inside = not inside
        return inside

    texts = []
    try:
        for entity in metin_sorgusu(source_msp):
            value = _etiket_metni(entity).strip()
            # Grid labels may contain a prime suffix (for example 4'). Keep
            # these source annotations eligible for the closed-cycle symbol
            # test; otherwise the two opposing edges of that bubble can be
            # mistaken for a short beam pair.
            if not re.fullmatch(r"(?:[A-Za-z]|[0-9]{1,2}(?:['′])?)", value):
                continue
            point = _etiket_konumu(entity)
            if point is None or not all(math.isfinite(float(v)) for v in point):
                continue
            xy = (float(point[0]), float(point[1]))
            texts.append((str(entity.dxf.get("handle", "")), value, xy,
                          str(entity.dxf.get("layer", ""))))
    except (AttributeError, TypeError, ValueError):
        return {}

    detected_cycles = []
    visited = set()
    for first in by_handle:
        if first in visited:
            continue
        stack = [first]
        visited.add(first)
        component = []
        while stack:
            handle = stack.pop()
            component.append(handle)
            for other in adjacency[handle]:
                if other not in visited:
                    visited.add(other)
                    stack.append(other)
        nodes = {point for handle in component for point in by_handle[handle][1:]}
        if len(component) < 6 or len(component) != len(nodes) or len(component) % 2:
            continue
        incident = {node: [handle for handle in at_endpoint[node] if handle in component]
                    for node in nodes}
        if any(len(edges) != 2 for edges in incident.values()):
            continue

        # Deterministically walk the exact endpoint cycle.
        start_node = min(nodes)
        current = start_node
        previous_edge = None
        ordered = []
        used = set()
        for _ in range(len(component)):
            choices = sorted(edge for edge in incident[current]
                             if edge != previous_edge and edge not in used)
            if not choices:
                break
            edge_handle = choices[0]
            entity, a, b = by_handle[edge_handle]
            next_node = b if a == current else a
            ordered.append((float(current[0]), float(current[1])))
            used.add(edge_handle)
            previous_edge, current = edge_handle, next_node
        if current != start_node or used != set(component) or len(ordered) != len(component):
            continue

        # A bubble-like outline has opposite sides in matched, parallel pairs
        # and is convex. This rejects arbitrary closed beam/column outlines.
        vectors = []
        lengths = []
        convex_signs = []
        for index, point in enumerate(ordered):
            following = ordered[(index + 1) % len(ordered)]
            vector = (following[0] - point[0], following[1] - point[1])
            length = math.hypot(*vector)
            if not math.isfinite(length) or length <= 0:
                vectors = []
                break
            vectors.append((vector[0] / length, vector[1] / length))
            lengths.append(length)
            after = ordered[(index + 2) % len(ordered)]
            next_vector = (after[0] - following[0], after[1] - following[1])
            next_length = math.hypot(*next_vector)
            if not math.isfinite(next_length) or next_length <= 0:
                vectors = []
                break
            # Use normalized directions so convexity is invariant to drawing
            # scale (the WCS coordinates may be very small or very large).
            turn = vectors[-1][0] * (next_vector[1] / next_length) - vectors[-1][1] * (next_vector[0] / next_length)
            if abs(turn) > 1e-10:
                convex_signs.append(1 if turn > 0 else -1)
        if not vectors or not convex_signs or len(set(convex_signs)) != 1:
            continue
        opposite = len(ordered) // 2
        matched_sides = True
        for index in range(opposite):
            dot = vectors[index][0] * vectors[index + opposite][0] + vectors[index][1] * vectors[index + opposite][1]
            if (dot > -1.0 + 1e-8
                    or not math.isclose(lengths[index], lengths[index + opposite], rel_tol=1e-6, abs_tol=1e-12)):
                matched_sides = False
                break
        if not matched_sides:
            continue

        embedded = [text for text in texts if point_inside(text[2], ordered)]
        axis_labels = [text for text in embedded if not re.fullmatch(r"KZ?\s*\d+", text[1], re.IGNORECASE)]
        if len(axis_labels) != 1:
            continue
        label_handle, label_text, label_point, label_layer = axis_labels[0]
        evidence = {
            "durum": "KAPALI_ETIKETLI_AKS_SEMBOLU",
            "cevrim_turu": "KAPALI_KONVEKS_COKGEN",
            "kaynak_handlelar": sorted(component),
            "aks_etiketi": label_text,
            "aks_etiketi_handle": label_handle,
            "aks_etiketi_katmani": label_layer,
            "aks_etiketi_wcs": list(label_point),
            "cevrim_wcs_noktalari": [list(point) for point in ordered],
            "gerekce": _m("Kaynak LINE uçları kapalı, konveks ve karşılıklı kenarları eşleşen bir çevrim oluşturuyor; tek karakterli/numaralı yazı çevrimin içinde. Bu kayıt sembol çevrimidir, kiriş değildir."),
        }
        detected_cycles.append(evidence)

    # A repeated grid label in separate closed cycles is independent drawing
    # context for a grid-bubble interpretation. A lone labelled closed shape
    # remains untouched because it could be a structural outline.
    label_cycle_counts = {}
    for evidence in detected_cycles:
        key = evidence["aks_etiketi"].casefold()
        label_cycle_counts.setdefault(key, set()).add(tuple(evidence["kaynak_handlelar"]))
    cycles = {}
    for evidence in detected_cycles:
        key = evidence["aks_etiketi"].casefold()
        if len(label_cycle_counts.get(key, ())) < 2:
            continue
        evidence["tekrarlanan_aks_etiketi_cevrim_sayisi"] = len(label_cycle_counts[key])
        evidence["gerekce"] += (
            _mf(" Aynı aks etiketi kaynak çizimde {0} ayrı kapalı çevrimde tekrar ediyor.", len(label_cycle_counts[key]))
        )
        for handle in evidence["kaynak_handlelar"]:
            cycles[handle] = evidence
    return cycles


def _tekrarlanan_acik_cizim_sembolleri(source_doc, katmanlar, analiz_bolgesi=None,
                                       merkezler=None, tol_uc=0.0):
    """Detect repeated three-edge open frames from exact source LINE topology.

    A motif is only a review warning. It is never removed from the result:
    matched beam candidates are demoted to BELIRSIZ and retain their geometry
    and source handles. There is no absolute length or aspect-ratio cutoff.
    """
    if source_doc is None or not katmanlar:
        return {}
    layers = {str(layer).upper() for layer in katmanlar}
    try:
        entities = [entity for entity in source_doc.modelspace().query("LINE")
                    if str(entity.dxf.get("layer", "")).upper() in layers]
    except (AttributeError, TypeError):
        return {}
    endpoints, records = {}, {}
    for entity in entities:
        handle = str(entity.dxf.get("handle", ""))
        try:
            start = tuple(float(value) for value in entity.dxf.start)[:2]
            end = tuple(float(value) for value in entity.dxf.end)[:2]
        except (TypeError, ValueError, OverflowError):
            continue
        if (not handle or len(start) != 2 or len(end) != 2 or start == end
                or not all(math.isfinite(value) for value in (*start, *end))):
            continue
        records[handle] = (entity, start, end)
        endpoints.setdefault(start, []).append(handle)
        endpoints.setdefault(end, []).append(handle)
    adjacency = {handle: set() for handle in records}
    for incident in endpoints.values():
        for handle in incident:
            adjacency[handle].update(other for other in incident if other != handle)

    region = tuple(float(value) for value in analiz_bolgesi) if analiz_bolgesi is not None else None
    k_label_anchors = []
    try:
        for entity in metin_sorgusu(source_doc.modelspace()):
            if str(entity.dxf.get("layer", "")).upper() not in layers:
                continue
            label = _etiket_metni(entity).strip()
            if not re.match(r"^K\s*[-]?\s*\d+\b", label, re.IGNORECASE):
                continue
            point = _etiket_konumu(entity)
            if point is None or not all(math.isfinite(float(value)) for value in point):
                continue
            point = (float(point[0]), float(point[1]))
            if region is not None and not (region[0] <= point[0] <= region[2]
                                           and region[1] <= point[1] <= region[3]):
                continue
            k_label_anchors.append({"handle": str(entity.dxf.get("handle", "")),
                                    "text": label, "point": point})
    except (AttributeError, TypeError, ValueError):
        k_label_anchors = []
    motifs = []
    visited = set()
    for first in records:
        if first in visited:
            continue
        stack, component = [first], []
        visited.add(first)
        while stack:
            current = stack.pop()
            component.append(current)
            for other in adjacency[current]:
                if other not in visited:
                    visited.add(other)
                    stack.append(other)
        nodes = {point for handle in component for point in records[handle][1:]}
        if len(component) != 3 or len(nodes) != 4:
            continue
        degree = {node: sum(node in records[handle][1:] for handle in component) for node in nodes}
        if sorted(degree.values()) != [1, 1, 2, 2]:
            continue
        # The two degree-2 vertices must share the cap edge. The other two
        # lines are the paired sides that the beam matcher may have accepted.
        shared = [node for node, count in degree.items() if count == 2]
        cap_candidates = [handle for handle in component
                          if records[handle][1] in shared and records[handle][2] in shared]
        if len(cap_candidates) != 1:
            continue
        cap = cap_candidates[0]
        sides = [handle for handle in component if handle != cap]
        (_, a, b), (_, c, d) = (records[handle] for handle in sides)
        va, vb = (b[0]-a[0], b[1]-a[1]), (d[0]-c[0], d[1]-c[1])
        la, lb = math.hypot(*va), math.hypot(*vb)
        if la <= 0 or lb <= 0 or not math.isclose(la, lb, rel_tol=1e-6, abs_tol=1e-12):
            continue
        cross = abs((va[0]*vb[1] - va[1]*vb[0]) / (la*lb))
        dot = abs((va[0]*vb[0] + va[1]*vb[1]) / (la*lb))
        if cross > 1e-6 or dot < 1.0 - 1e-6:
            continue
        cap_entity, ca, cb = records[cap]
        cap_length = math.dist(ca, cb)
        if cap_length <= 0 or not math.isfinite(cap_length):
            continue
        cap_vector = (cb[0]-ca[0], cb[1]-ca[1])
        cap_dot = abs((va[0]*cap_vector[0] + va[1]*cap_vector[1]) / (la*cap_length))
        if cap_dot > 1e-6:
            continue
        center = (sum(point[0] for point in nodes)/4.0, sum(point[1] for point in nodes)/4.0)
        if region is not None and not (region[0] <= center[0] <= region[2] and region[1] <= center[1] <= region[3]):
            continue
        ux, uy = va[0]/la, va[1]/la
        nx, ny = -uy, ux
        origin = a
        side_ranges = []
        side_offsets = []
        for start_point, end_point in ((a, b), (c, d)):
            stations = sorted(((point[0]-origin[0])*ux + (point[1]-origin[1])*uy)
                              for point in (start_point, end_point))
            offsets = [((point[0]-origin[0])*nx + (point[1]-origin[1])*ny)
                       for point in (start_point, end_point)]
            side_ranges.append(stations)
            side_offsets.append(sum(offsets)/2.0)
        start_station = (side_ranges[0][0] + side_ranges[1][0]) / 2.0
        end_station = (side_ranges[0][1] + side_ranges[1][1]) / 2.0
        axis_length = end_station - start_station
        axis_start = (origin[0] + ux*start_station + nx*sum(side_offsets)/2.0,
                      origin[1] + uy*start_station + ny*sum(side_offsets)/2.0)
        axis_end = (origin[0] + ux*end_station + nx*sum(side_offsets)/2.0,
                    origin[1] + uy*end_station + ny*sum(side_offsets)/2.0)
        half_width = abs(side_offsets[1] - side_offsets[0]) / 2.0
        label_hits = []
        for label in k_label_anchors:
            dx, dy = label["point"][0]-axis_start[0], label["point"][1]-axis_start[1]
            station = dx*ux + dy*uy
            offset = abs(dx*nx + dy*ny)
            if -tol_uc <= station <= axis_length + tol_uc and offset <= half_width + tol_uc:
                label_hits.append({"handle": label["handle"], "text": label["text"],
                                   "wcs": list(label["point"]),
                                   "station_ham": station, "offset_ham": offset})
        center_hits = []
        for endpoint in (axis_start, axis_end):
            for column_center in (merkezler or ()):
                distance = math.dist(endpoint, column_center)
                if distance <= tol_uc:
                    center_hits.append({"axis_endpoint_wcs": list(endpoint),
                                        "column_center_wcs": list(column_center),
                                        "distance_ham": distance})
        motifs.append({
            "pair": tuple(sorted(sides)), "cap": cap, "component": sorted(component),
            "center": center, "layer": str(cap_entity.dxf.get("layer", "")),
            "side_length": (la+lb)/2.0, "cap_length": cap_length,
            "cap_to_side_ratio": cap_length/((la+lb)/2.0),
            "parallel_cross": cross, "cap_perpendicular_dot": cap_dot,
            "vertices": [list(point) for point in sorted(nodes)],
            "axis_start": axis_start, "axis_end": axis_end,
            "k_label_hits": label_hits, "column_center_hits": center_hits,
        })
    by_pair = {}
    for motif in motifs:
        peers = [other for other in motifs if other["layer"].casefold() == motif["layer"].casefold()
                 and math.isclose(other["cap_to_side_ratio"], motif["cap_to_side_ratio"],
                                  rel_tol=1e-5, abs_tol=1e-9)]
        if len(peers) < 3 or motif["k_label_hits"] or motif["column_center_hits"]:
            continue
        by_pair[motif["pair"]] = {
            "durum": "TEKRAR_EDEN_ACIK_CEVRIM_TOPOLOJISI",
            "kaynak_handlelar": motif["component"],
            "eslesen_kaynak_cizgileri": list(motif["pair"]),
            "kapatma_cizgisi_handle": motif["cap"],
            "tekrarlanan_motif_sayisi": len(peers),
            "katman": motif["layer"],
            "tepe_noktalari_wcs": motif["vertices"],
            "yan_uzunlugu_ham": motif["side_length"],
            "kapak_uzunlugu_ham": motif["cap_length"],
            "kapak_yan_orani": motif["cap_to_side_ratio"],
            "paralellik_caprasi": motif["parallel_cross"],
            "kapak_diklik_caprasi": motif["cap_perpendicular_dot"],
            "olasi_k_etiketi_ankrajlari": motif["k_label_hits"],
            "kolon_merkezi_yakinliklari": motif["column_center_hits"],
            "gerekce": (_m("Aynı katmanda üç çizgili, açık U-çevrim topolojisi en az üç kez yineleniyor. "
                        "Aday koridorunda K etiketi ankrajı ve uçta kolon merkezi yakınlığı bulunmadı. "
                        "Kaynak çizgi çifti korunarak kesin geometrik kiriş statüsünden belirsiz incelemeye alındı; "
                        "bu topoloji tek başına kiriş olmadığını kanıtlamaz.")),
        }
    return by_pair


def _kaynak_cift_aks_sembolu(handles, cycles, axis, centers, support_radius):
    """Return closed-symbol evidence only when the whole pair is one cycle."""
    source_handles = [str(handle) for handle in handles if handle]
    if len(source_handles) < 2 or not cycles:
        return None
    evidence = [cycles.get(handle) for handle in source_handles]
    if any(item is None for item in evidence):
        return None
    first = evidence[0]
    if any(item["kaynak_handlelar"] != first["kaynak_handlelar"] for item in evidence[1:]):
        return None
    # Keep a candidate if either end also has independent support proximity.
    # This is only a guard against suppressing connected geometry, not proof
    # that a column center is a physical support.
    if any(math.dist(endpoint, center) <= support_radius
           for endpoint in axis for center in centers):
        return None
    return first


def _baglamsal_kaynak_indeksi(msp, selected_layers, tolerance, hatch_doc=None):
    """Build one analysis-region index shared by beam-context checks."""
    layers = {str(layer).casefold() for layer in selected_layers or ()}
    lines = []
    texts = []
    cell_size = max(tolerance * 2, 1e-12)
    endpoints = {}
    try:
        for entity in msp.query("LINE"):
            if str(entity.dxf.get("layer", "")).casefold() not in layers:
                continue
            try:
                a = (float(entity.dxf.start.x), float(entity.dxf.start.y))
                b = (float(entity.dxf.end.x), float(entity.dxf.end.y))
                length = math.dist(a, b)
            except (TypeError, ValueError, AttributeError, OverflowError):
                continue
            if length <= 0 or not math.isfinite(length):
                continue
            record = (entity, a, b, length)
            lines.append(record)
            for point in (a, b):
                cell = (math.floor(point[0] / cell_size), math.floor(point[1] / cell_size))
                endpoints.setdefault(cell, []).append(record)
        for entity in msp.query("TEXT MTEXT"):
            point = _etiket_konumu(entity)
            text = _etiket_metni(entity).strip()
            if point is None or len(point) < 2:
                continue
            try:
                point = (float(point[0]), float(point[1]))
            except (TypeError, ValueError, OverflowError):
                continue
            if all(math.isfinite(value) for value in point):
                texts.append((entity, point, text, source_text_context(text)))
    except (AttributeError, TypeError, ValueError):
        pass
    hatches = []
    try:
        hatch_msp = hatch_doc.modelspace() if hatch_doc is not None else msp
        for hatch in hatch_msp.query("HATCH"):
            paths = []
            # Boundary coordinates are OCS; a mirrored hatch has extrusion (0,0,-1).
            hatch_ocs = hatch.ocs()
            if hatch_ocs.transform:
                hatch_z = hatch.dxf.get("elevation", 0.0)
                hatch_z = float(hatch_z.z if hasattr(hatch_z, "z") else hatch_z)
                wcs_xy = lambda p: tuple(float(v) for v in hatch_ocs.to_wcs((float(p[0]), float(p[1]), hatch_z)).xyz[:2])  # noqa: E731
            else:
                wcs_xy = lambda p: (float(p[0]), float(p[1]))  # noqa: E731
            for path in hatch.paths:
                if hasattr(path, "vertices"):
                    vertices = [wcs_xy(p) for p in path.vertices]
                    closed = bool(getattr(path, "is_closed", False))
                    segments = list(zip(vertices, vertices[1:]))
                    if closed and len(vertices) > 2:
                        segments.append((vertices[-1], vertices[0]))
                else:
                    edges = getattr(path, "edges", ())
                    segments = []
                    for edge in edges:
                        if str(getattr(getattr(edge, "type", None), "name", "LINE")).upper() != "LINE":
                            continue
                        try:
                            a = wcs_xy(tuple(edge.start))
                            b = wcs_xy(tuple(edge.end))
                        except (AttributeError, TypeError, ValueError, IndexError):
                            continue
                        segments.append((a, b))
                    # Edge paths do not expose a closed flag. Verify a closed
                    # endpoint cycle geometrically below rather than assuming.
                    closed = _segments_form_closed_cycle(segments, max(tolerance, 1e-12))
                    vertices = []
                paths.append({
                    "segments": segments,
                    "closed": closed,
                    "vertex_count": len(vertices) if vertices else len(segments),
                    "segment_count": len(segments),
                    "source_boundary_handles": [str(h) for h in
                        (getattr(path, "source_boundary_objects", ()) or ())],
                })
            hatches.append({
                "entity": hatch,
                "handle": str(hatch.dxf.get("handle", "")),
                "handle_is_source": hatch_doc is not None,
                "layer": str(hatch.dxf.get("layer", "")),
                "pattern": str(hatch.dxf.get("pattern_name", "")),
                "paths": paths,
            })
    except (AttributeError, TypeError, ValueError):
        pass
    return {"lines": lines, "texts": texts, "endpoints": endpoints,
            "hatches": hatches, "cell_size": cell_size}


def _segments_form_closed_cycle(segments, tolerance):
    """Return whether line-edge segments form one closed endpoint cycle."""
    if len(segments) < 3:
        return False
    unused = list(segments[1:])
    start, current = segments[0]
    for _ in range(len(segments) - 1):
        match = next((index for index, (a, b) in enumerate(unused)
                      if math.dist(current, a) <= tolerance or math.dist(current, b) <= tolerance), None)
        if match is None:
            return False
        a, b = unused.pop(match)
        current = b if math.dist(current, a) <= tolerance else a
    return not unused and math.dist(current, start) <= tolerance


def _donati_capi_notu_mu(text):
    """Recognize diameter notation in common CAD font encodings."""
    normalized = str(text or "").upper().replace("%%C", "Ø").replace("%%O", "Ø")
    normalized = normalized.replace("\\U+00D8", "Ø").replace("\\U+2205", "Ø")
    return bool(re.search(r"\d+\s*(?:Ø|Φ|Ф|Ƒ)\s*\d+", normalized))


def _donati_detayi_baglam_kaniti(msp, candidate, source_index, tolerance, source_handle):
    """Find an attached triangular hatch plus repeated rebar notes.

    This is a context classification, never deletion of source geometry or a
    physical-element decision. The hatch must share an actual boundary segment
    with the candidate and multiple diameter callouts must be nearby.
    """
    tag = candidate.get("kanitlar", {}).get("kaynak_etiket", {})
    if tag.get("durum") in ("KAYNAKTA_ESLESTI", "KAYNAKTA_SEGMENT_GRUBUYLA_ESLESTI"):
        return None
    analysis_handles = {str(handle) for handle in candidate.get("analiz_handle", []) if handle}
    candidate_lines = []
    # Candidate order, not set order: set iteration of strings changes
    # between runs and made the chosen evidence differ run to run (K100).
    for handle in dict.fromkeys(str(handle) for handle in candidate.get("analiz_handle", []) if handle):
        entity = msp.doc.entitydb.get(handle)
        if entity is None or entity.dxftype() != "LINE":
            continue
        try:
            a = (float(entity.dxf.start.x), float(entity.dxf.start.y))
            b = (float(entity.dxf.end.x), float(entity.dxf.end.y))
        except (AttributeError, TypeError, ValueError, OverflowError):
            continue
        if math.dist(a, b) > 0 and all(math.isfinite(v) for v in (*a, *b)):
            candidate_lines.append((entity, a, b))
    if not candidate_lines:
        return None

    def same_segment(first, second):
        a, b = first
        c, d = second
        return ((math.dist(a, c) <= tolerance and math.dist(b, d) <= tolerance)
                or (math.dist(a, d) <= tolerance and math.dist(b, c) <= tolerance))

    hatch_hits = []
    for hatch_record in source_index.get("hatches", ()):
        for path in hatch_record["paths"]:
            if path["segment_count"] != 3:
                continue
            matching = []
            attached = []
            for line, a, b in candidate_lines:
                if any(same_segment((a, b), edge) for edge in path["segments"]):
                    matching.append(str(line.dxf.get("handle", "")))
                elif any(min(math.dist(point, endpoint) for endpoint in edge) <= tolerance
                         for point in (a, b) for edge in path["segments"]):
                    attached.append(str(line.dxf.get("handle", "")))
            if matching or attached:
                hatch_hits.append({
                    "handle": (hatch_record["handle"] if hatch_record.get("handle_is_source")
                               else source_handle(hatch_record["handle"])),
                    "analysis_handle": hatch_record["handle"],
                    "layer": hatch_record["layer"],
                    "pattern": hatch_record["pattern"],
                    "candidate_boundary_analysis_handles": sorted(set(matching)),
                    "candidate_boundary_endpoint_attaches": sorted(set(attached)),
                    "boundary_handle_overlap": sorted(set(path["source_boundary_handles"])
                                                       & analysis_handles),
                    "three_edge_hatch_path": True,
                    "closed_boundary_cycle": bool(path["closed"]),
                })
    if not hatch_hits:
        return None

    p, q = candidate.get("geometri", (None, None))
    if p is None or q is None:
        return None
    span = math.dist(p, q)
    heights = []
    nearby_rebar = []
    for entity, point, text, context in source_index["texts"]:
        if not _donati_capi_notu_mu(text):
            continue
        distance = _nokta_dogru_parcasi_mesafe(point, p, q)
        try:
            height_attribute = "char_height" if entity.dxftype() == "MTEXT" else "height"
            height = float(entity.dxf.get(height_attribute, 0.0) or 0.0)
        except (TypeError, ValueError, OverflowError):
            height = 0.0
        if height > 0 and math.isfinite(height):
            heights.append(height)
        # The neighborhood follows candidate extent and source text scale. It
        # is a grouping envelope, not a physical length or classification rule.
        search_radius = max(3.0 * span, 3.0 * height, tolerance * 4.0)
        if distance <= search_radius:
            nearby_rebar.append({
                "handle": source_handle(str(entity.dxf.get("handle", ""))),
                "layer": str(entity.dxf.get("layer", "")),
                "text": text,
                "wcs": list(point),
                "distance_to_candidate_raw": distance,
                "text_context": context,
            })
    if len(nearby_rebar) < 2:
        return None
    return {
        "durum": "UCGEN_TARAMA_VE_DONATI_NOTLARIYLA_DETAY_BAGLAMI_ADAYI",
        "hatch_evidence": hatch_hits,
        "reinforcement_annotation_evidence": nearby_rebar,
        "independent_beam_label_present": False,
        "physical_subtype": "BELIRSIZ_BOSLUK_VEYA_DONATI_DETAYI_HIPOTEZI",
        "source_geometry_preserved": True,
        "gerekce": (
            _m("Aday sınırlarından biri üç kenarlı HATCH yoluyla çakışıyor/aynı köşeyi paylaşıyor "
            "(çevrimin kapalı olup olmadığı ayrıca kaydedildi) ve aynı yerel "
            "bölgede birden çok çaplı donatı notu bulunuyor. Bu birleşik kaynak kanıtı ana "
            "plan kirişi kararını desteklemiyor; detayın kesin mühendislik alt türü belirsizdir.")
        ),
    }


def _merdiven_baglam_kaniti(msp, candidate, selected_layers, tolerance, source_handle,
                            source_index=None):
    """Find a repeated stair-riser pattern attached to a candidate boundary.

    This is a context warning, not a beam rejection rule. It requires regularly
    spaced perpendicular lines which terminate on the candidate boundary and
    a nearby stair note or a group of dimension-like numeric annotations.
    Candidate and supporting source entities remain in the result.
    """
    analysis_handles = {str(handle) for handle in candidate.get("analiz_handle", []) if handle}
    boundary_lines = []
    # Candidate order, not set order: set iteration of strings changes
    # between runs and made the chosen evidence differ run to run (K100).
    for handle in dict.fromkeys(str(handle) for handle in candidate.get("analiz_handle", []) if handle):
        entity = msp.doc.entitydb.get(handle)
        if entity is None or entity.dxftype() != "LINE":
            continue
        try:
            a = (float(entity.dxf.start.x), float(entity.dxf.start.y))
            b = (float(entity.dxf.end.x), float(entity.dxf.end.y))
            length = math.dist(a, b)
        except (TypeError, ValueError, AttributeError, OverflowError):
            continue
        if length > 0 and math.isfinite(length):
            boundary_lines.append((entity, a, b, length))
    if not boundary_lines:
        return None

    pair_width = 0.0
    for index, (_, a, b, length) in enumerate(boundary_lines):
        ux, uy = (b[0] - a[0]) / length, (b[1] - a[1]) / length
        normal = (-uy, ux)
        for _, c, d, other_length in boundary_lines[index + 1:]:
            vx, vy = (d[0] - c[0]) / other_length, (d[1] - c[1]) / other_length
            if abs(ux * vy - uy * vx) > math.sin(math.radians(1.0)):
                continue
            offsets = ((c[0] - a[0]) * normal[0] + (c[1] - a[1]) * normal[1],
                       (d[0] - a[0]) * normal[0] + (d[1] - a[1]) * normal[1])
            if abs(offsets[0] - offsets[1]) <= tolerance * 2:
                pair_width = max(pair_width, abs(sum(offsets) / 2.0))

    if source_index is None:
        source_index = _baglamsal_kaynak_indeksi(msp, selected_layers, tolerance)
    all_lines = source_index["lines"]

    boundary_handles = {entity.dxf.handle for entity, *_ in boundary_lines}
    sine_limit = math.sin(math.radians(1.0))

    # Every boundary scanned every source line (G02: 9 599 candidates, 90 s).
    # A riser needs an endpoint within 2 * tolerance of the boundary segment,
    # so that endpoint lies in the boundary's box widened by 2 * tolerance
    # (plus a rounding margin). Lines are taken in source order; the exact
    # tests below are unchanged.
    endpoint_index = source_index.get("_uc_noktasi_indeksi")
    if endpoint_index is None:
        by_x = sorted((point[0], point[1], position)
                      for position, (_, a, b, _) in enumerate(all_lines) for point in (a, b))
        by_y = sorted((point[1], point[0], position)
                      for position, (_, a, b, _) in enumerate(all_lines) for point in (a, b))
        endpoint_index = (by_x, [item[0] for item in by_x], by_y, [item[0] for item in by_y])
        source_index["_uc_noktasi_indeksi"] = endpoint_index
    by_x, keys_x, by_y, keys_y = endpoint_index

    def lines_near(start, end):
        scale = max(abs(start[0]), abs(start[1]), abs(end[0]), abs(end[1]), 1.0)
        reach = tolerance * 2 + max(tolerance, scale) * 1e-9
        x0, x1 = min(start[0], end[0]) - reach, max(start[0], end[0]) + reach
        y0, y1 = min(start[1], end[1]) - reach, max(start[1], end[1]) + reach
        if x1 - x0 <= y1 - y0:
            hits = {position for _, other, position
                    in by_x[bisect_left(keys_x, x0):bisect_right(keys_x, x1)] if y0 <= other <= y1}
        else:
            hits = {position for _, other, position
                    in by_y[bisect_left(keys_y, y0):bisect_right(keys_y, y1)] if x0 <= other <= x1}
        return [all_lines[position] for position in sorted(hits)]

    patterns = []
    for boundary, start, end, boundary_length in boundary_lines:
        ux = (end[0] - start[0]) / boundary_length
        uy = (end[1] - start[1]) / boundary_length
        attached = []
        for rung, a, b, rung_length in lines_near(start, end):
            if rung.dxf.handle in boundary_handles or rung.dxf.handle in analysis_handles:
                continue
            if rung_length <= tolerance:
                continue
            # A short end cap connecting the two stair-flight boundaries is
            # not a step. Genuine repeated risers extend beyond the boundary
            # spacing; keep this comparison relative to the observed pair.
            if pair_width and rung_length <= pair_width * 2:
                continue
            vx, vy = (b[0] - a[0]) / rung_length, (b[1] - a[1]) / rung_length
            if abs(ux * vx + uy * vy) > sine_limit:
                continue
            distances = (_nokta_dogru_parcasi_mesafe(a, start, end),
                         _nokta_dogru_parcasi_mesafe(b, start, end))
            endpoint_index = min(range(2), key=distances.__getitem__)
            if distances[endpoint_index] > tolerance * 2:
                continue
            attached_point = a if endpoint_index == 0 else b
            free_point = b if endpoint_index == 0 else a
            station = ((attached_point[0] - start[0]) * ux
                       + (attached_point[1] - start[1]) * uy)
            if not -tolerance <= station <= boundary_length + tolerance:
                continue
            if _nokta_dogru_parcasi_mesafe(free_point, start, end) <= tolerance * 2:
                continue
            attached.append((station, rung, rung_length))

        # Co-located duplicate source lines are one geometric riser, while all
        # handles remain in the evidence record.
        attached.sort(key=lambda item: item[0])
        unique = []
        for item in attached:
            if unique and abs(item[0] - unique[-1][0]) <= tolerance * 2:
                unique[-1][1].append(item[1])
                unique[-1][2].append(item[2])
            else:
                unique.append([item[0], [item[1]], [item[2]]])
        if len(unique) < 4:
            continue
        stations = [item[0] for item in unique]
        gaps = [b - a for a, b in zip(stations, stations[1:])]
        median_gap = statistics.median(gaps) if gaps else 0.0
        if median_gap <= tolerance:
            continue
        regularity = max(abs(gap - median_gap) for gap in gaps) / median_gap
        coverage = (stations[-1] - stations[0]) / boundary_length
        if regularity > 0.25 or coverage < 0.5:
            continue
        rung_lengths = [value for item in unique for value in item[2]]
        patterns.append({
            "boundary_handle": source_handle(boundary.dxf.handle),
            "riser_handles": sorted({source_handle(rung.dxf.handle)
                                      for item in unique for rung in item[1]}),
            "riser_count": len(unique),
            "boundary_length_raw": boundary_length,
            "station_coverage_ratio": coverage,
            "median_spacing_raw": median_gap,
            "spacing_relative_deviation": regularity,
            "median_riser_length_raw": statistics.median(rung_lengths),
            "boundary_wcs": [list(start), list(end)],
        })
    if not patterns:
        return None

    # A descriptive note is searched in the same local geometry envelope; the
    # search radius scales with observed riser geometry rather than drawing
    # coordinates or a file-specific threshold.
    text_records = source_index["texts"]

    median_riser = statistics.median(p["median_riser_length_raw"] for p in patterns)
    search_radius = max(3 * median_riser, 2 * tolerance)
    note_hits, dimension_hits = [], []
    for entity, point, text, text_context in text_records:
        distance = min(_nokta_dogru_parcasi_mesafe(point, tuple(pattern["boundary_wcs"][0]),
                                                    tuple(pattern["boundary_wcs"][1]))
                       for pattern in patterns)
        if distance > search_radius:
            continue
        record = {"handle": source_handle(entity.dxf.get("handle", "")),
                  "text": text, "layer": str(entity.dxf.get("layer", "")),
                  "wcs": list(point), "distance_to_boundary_raw": distance}
        if text_context == "MERDIVEN":
            note_hits.append(record)
        elif re.fullmatch(r"\s*\d+(?:[.,]\d+)?\s*", text):
            dimension_hits.append(record)
    if not note_hits and len(dimension_hits) < 3:
        return None
    return {
        "durum": "MERDIVEN_BAGLAMI_GUCLU_TOPOLOJIK_ADAY",
        "riser_patterns": patterns,
        "stair_note_evidence": note_hits,
        "dimension_text_evidence": dimension_hits,
        "nearby_context_search_radius_raw": search_radius,
        "physical_element_type": "BELIRSIZ",
        "gerekce": (
            _m("Aday sınırına düzenli aralıklı, yaklaşık dik riser çizgileri bağlanıyor ve "
            "yakın kaynak metin/ölçü merdiven bağlamını destekliyor. Geometri merdivenle "
            "ilişkili inceleme adayıdır; taşıyıcı işlevi ve normal kat kirişi olduğu doğrulanmadı.")
        ),
    }


def _dis_cevre_kontur_kaniti(msp, candidate, selected_layers, tolerance, source_handle,
                             source_index=None):
    """Detect parallel rails that both turn around the same orthogonal corner.

    A single beam end cap is insufficient: the evidence requires a second,
    distinct parallel turn whose continuation is parallel and extends beyond
    the spacing between the rails. This is a review classification only.
    """
    handles = {str(handle) for handle in candidate.get("analiz_handle", []) if handle}
    entities = []
    # Candidate order, not set order: set iteration of strings changes
    # between runs and made the chosen evidence differ run to run (K100).
    for handle in dict.fromkeys(str(handle) for handle in candidate.get("analiz_handle", []) if handle):
        entity = msp.doc.entitydb.get(handle)
        if entity is None or entity.dxftype() != "LINE":
            continue
        try:
            a = (float(entity.dxf.start.x), float(entity.dxf.start.y))
            b = (float(entity.dxf.end.x), float(entity.dxf.end.y))
            length = math.dist(a, b)
        except (TypeError, ValueError, AttributeError, OverflowError):
            continue
        if length > tolerance and math.isfinite(length):
            entities.append((entity, a, b, length))
    if not entities:
        return None

    if source_index is None:
        source_index = _baglamsal_kaynak_indeksi(msp, selected_layers, tolerance)
    all_lines = source_index["lines"]

    def endpoint_records(point):
        size = source_index["cell_size"]
        cell = (math.floor(point[0] / size), math.floor(point[1] / size))
        found = {}
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for record in source_index["endpoints"].get((cell[0] + dx, cell[1] + dy), ()):
                    entity, a, b, _ = record
                    if min(math.dist(point, a), math.dist(point, b)) <= tolerance * 2:
                        found[entity.dxf.handle] = record
        return tuple(found.values())

    # Every rail scanned every source line (G02: 5 058 candidates, 63 s
    # self time). A usable peer overlaps >= 80 % of the longer line along the
    # rail and its corner lies one spacing away from a rail corner, so the
    # spacing and the peer's span are bounded by ~1.25 rail lengths. Lines
    # whose first endpoint is outside the rail box widened by 3 rail lengths
    # cannot pass; the exact tests below are unchanged.
    line_index = source_index.get("_cizgi_x_indeksi")
    if line_index is None:
        ordered = sorted(enumerate(all_lines), key=lambda item: item[1][1][0])
        line_index = (ordered, [item[1][1][0] for item in ordered])
        source_index["_cizgi_x_indeksi"] = line_index
    ordered_lines, ordered_x = line_index

    def nearby_lines(a, b, rail_length):
        reach = 3.0 * rail_length + 10.0 * tolerance
        x0, x1 = min(a[0], b[0]) - reach, max(a[0], b[0]) + reach
        y0, y1 = min(a[1], b[1]) - reach, max(a[1], b[1]) + reach
        # Original order is kept so evidence lists are unchanged.
        hits = [item for item in ordered_lines[bisect_left(ordered_x, x0):bisect_right(ordered_x, x1)]
                if y0 <= item[1][1][1] <= y1]
        hits.sort(key=lambda item: item[0])
        return [record for _, record in hits]

    sine_limit = math.sin(math.radians(1.0))
    witnesses = []
    for rail, a, b, rail_length in entities:
        ux, uy = (b[0] - a[0]) / rail_length, (b[1] - a[1]) / rail_length
        nx, ny = -uy, ux
        for peer, c, d, peer_length in nearby_lines(a, b, rail_length):
            if peer.dxf.handle == rail.dxf.handle:
                continue
            if str(peer.dxf.get("layer", "")).casefold() != str(rail.dxf.get("layer", "")).casefold():
                continue
            vx, vy = (d[0] - c[0]) / peer_length, (d[1] - c[1]) / peer_length
            if abs(ux * vy - uy * vx) > sine_limit:
                continue
            n1 = (c[0] - a[0]) * nx + (c[1] - a[1]) * ny
            n2 = (d[0] - a[0]) * nx + (d[1] - a[1]) * ny
            if max(abs(n1 - n2), abs(n1)) <= tolerance:
                continue
            station_values = [((point[0] - a[0]) * ux + (point[1] - a[1]) * uy)
                              for point in (c, d)]
            overlap = min(rail_length, max(station_values)) - max(0.0, min(station_values))
            # A tiny perpendicular cap or short joint fragment can overlap a
            # long beam boundary completely when normalized only by the short
            # segment. A contour rail must continue over most of both spans.
            if overlap / max(rail_length, peer_length) < 0.8:
                continue
            separation = abs((c[0] - a[0]) * nx + (c[1] - a[1]) * ny)
            if separation <= tolerance:
                continue

            for rail_corner in (a, b):
                rail_station = (rail_corner[0] - a[0]) * ux + (rail_corner[1] - a[1]) * uy
                for peer_corner in (c, d):
                    peer_station = (peer_corner[0] - a[0]) * ux + (peer_corner[1] - a[1]) * uy
                    peer_offset = (peer_corner[0] - a[0]) * nx + (peer_corner[1] - a[1]) * ny
                    if (abs(abs(peer_station - rail_station) - separation) > tolerance * 2
                            or abs(abs(peer_offset) - separation) > tolerance * 2):
                        continue
                    rail_branches = []
                    peer_branches = []
                    endpoint_sources = {record[0].dxf.handle: record
                                        for record in endpoint_records(rail_corner)}
                    endpoint_sources.update({record[0].dxf.handle: record
                                             for record in endpoint_records(peer_corner)})
                    for branch, x, y, branch_length in endpoint_sources.values():
                        if branch.dxf.handle in handles or branch.dxf.handle in {
                            rail.dxf.handle, peer.dxf.handle
                        }:
                            continue
                        if str(branch.dxf.get("layer", "")).casefold() != str(rail.dxf.get("layer", "")).casefold():
                            continue
                        wx, wy = (y[0] - x[0]) / branch_length, (y[1] - x[1]) / branch_length
                        if abs(ux * wx + uy * wy) > sine_limit:
                            continue
                        for branch_corner, target in ((x, rail_corner), (y, rail_corner)):
                            if math.dist(branch_corner, target) <= tolerance * 2:
                                free = y if branch_corner == x else x
                                direction = ((free[0] - target[0]) / branch_length,
                                             (free[1] - target[1]) / branch_length)
                                side = direction[0] * nx + direction[1] * ny
                                if abs(side) >= math.cos(math.radians(1.0)):
                                    rail_branches.append((branch, target, free, side))
                        for branch_corner, target in ((x, peer_corner), (y, peer_corner)):
                            if math.dist(branch_corner, target) <= tolerance * 2:
                                free = y if branch_corner == x else x
                                direction = ((free[0] - target[0]) / branch_length,
                                             (free[1] - target[1]) / branch_length)
                                side = direction[0] * nx + direction[1] * ny
                                if abs(side) >= math.cos(math.radians(1.0)):
                                    peer_branches.append((branch, target, free, side))
                    for first in rail_branches:
                        for second in peer_branches:
                            if first[0].dxf.handle == second[0].dxf.handle or first[3] * second[3] <= 0:
                                continue
                            first_range = sorted(((first[1][0] - a[0]) * nx + (first[1][1] - a[1]) * ny,
                                                  (first[2][0] - a[0]) * nx + (first[2][1] - a[1]) * ny))
                            second_range = sorted(((second[1][0] - a[0]) * nx + (second[1][1] - a[1]) * ny,
                                                   (second[2][0] - a[0]) * nx + (second[2][1] - a[1]) * ny))
                            branch_overlap = min(first_range[1], second_range[1]) - max(first_range[0], second_range[0])
                            if branch_overlap <= separation * 2:
                                continue
                            witnesses.append({
                                "parallel_rail_handles": sorted((source_handle(rail.dxf.handle),
                                                                   source_handle(peer.dxf.handle))),
                                "corner_continuation_handles": sorted((source_handle(first[0].dxf.handle),
                                                                          source_handle(second[0].dxf.handle))),
                                "corner_wcs": [list(rail_corner), list(peer_corner)],
                                "rail_spacing_raw": separation,
                                "rail_overlap_ratio": overlap / max(rail_length, peer_length),
                                "parallel_continuation_overlap_raw": branch_overlap,
                                "same_turn_side": True,
                            })
    if not witnesses:
        return None
    unique = {tuple(item["parallel_rail_handles"] + item["corner_continuation_handles"]): item
              for item in witnesses}
    return {
        "durum": "COKLU_PARALLEL_KONTUR_KOSE_DEVAMI",
        "kaynak_tanigi": list(unique.values()),
        "physical_element_type": "BELIRSIZ",
        "gerekce": (
            _m("Aday çizgisine paralel ikinci kaynak çizgi yüksek örtüşmeyle devam ediyor; "
            "iki çizgi de aynı yönde dönen, birbirine paralel ve aralık boyunca uzayan "
            "köşe kollarına bağlanıyor. Bu çoklu çevre konturu kanıtıdır; çizgilerin "
            "mimari işlevi veya taşıyıcı kiriş olup olmadığı tek başına belirlenemez.")
        ),
    }


def _hatil_baglam_kaniti(candidate, source_index, olcek_modeli, source_handle):
    """Recognize a locally labelled hatil pair without treating it as a floor beam.

    The label must be on the same source layer, the annotation must touch the
    candidate corridor at its own text scale, and its written section width
    must agree at the note's displayed precision. The result is a contextual
    candidate, never a physical-member decision.
    """
    if olcek_modeli is None:
        return None
    tag = candidate.get("kanitlar", {}).get("kaynak_etiket", {})
    if tag.get("durum") in ("KAYNAKTA_ESLESTI", "KAYNAKTA_SEGMENT_GRUBUYLA_ESLESTI"):
        return None
    p, q = candidate.get("geometri", (None, None))
    if p is None or q is None:
        return None
    try:
        p = (float(p[0]), float(p[1])); q = (float(q[0]), float(q[1]))
        length = math.dist(p, q)
        if not math.isfinite(length) or length <= 0:
            return None
        u = ((q[0]-p[0])/length, (q[1]-p[1])/length)
        n = (-u[1], u[0])
    except (TypeError, ValueError, IndexError, OverflowError):
        return None
    source_handles = {str(value) for value in candidate.get("kaynak_handle", []) if value}
    if len(source_handles) < 2:
        return None
    # Without any HATIL note in the region no candidate can match below; the
    # function has no side effects, so returning here changes nothing.
    has_note = source_index.get("_hatil_notu_var")
    if has_note is None:
        has_note = any(context == "HATIL" for *_, context in source_index["texts"])
        source_index["_hatil_notu_var"] = has_note
    if not has_note:
        return None
    def resolved_handle(entity):
        try:
            return str(source_handle(entity.dxf.get("handle", "")) or "")
        except (AttributeError, TypeError, ValueError):
            return ""
    # Resolving every source line's handle for every candidate cost 26 million
    # calls on G02. The map is built once per source_handle function; records
    # are returned in source order, as the old full scan did.
    cached = source_index.get("_cozulmus_handle_haritasi")
    if cached is None or cached[0] is not source_handle:
        by_handle = {}
        for position, record in enumerate(source_index["lines"]):
            by_handle.setdefault(resolved_handle(record[0]), []).append((position, record))
        cached = (source_handle, by_handle)
        source_index["_cozulmus_handle_haritasi"] = cached
    by_handle = cached[1]
    selected = [record for _, record in sorted(
        (item for handle in source_handles for item in by_handle.get(handle, ())),
        key=lambda item: item[0])]
    if len(selected) < 2:
        return None

    # Use the most continuous parallel pair among the candidate's own source
    # lines. Different endpoint lengths are allowed; overlap is measured on
    # the shorter segment instead of requiring equal spans.
    widths = []
    for index, (_, a, b, la) in enumerate(selected):
        ua = ((b[0]-a[0])/la, (b[1]-a[1])/la)
        na = (-ua[1], ua[0])
        for _, c, d, lb in selected[index+1:]:
            ub = ((d[0]-c[0])/lb, (d[1]-c[1])/lb)
            if abs(ua[0]*ub[1]-ua[1]*ub[0]) > math.sin(math.radians(1.0)):
                continue
            offset = abs(((c[0]-a[0])+(d[0]-b[0]))*0.5*na[0]
                         + ((c[1]-a[1])+(d[1]-b[1]))*0.5*na[1])
            if not math.isfinite(offset) or offset <= 0:
                continue
            a0 = (a[0]-p[0])*u[0] + (a[1]-p[1])*u[1]
            a1 = (b[0]-p[0])*u[0] + (b[1]-p[1])*u[1]
            b0 = (c[0]-p[0])*u[0] + (c[1]-p[1])*u[1]
            b1 = (d[0]-p[0])*u[0] + (d[1]-p[1])*u[1]
            overlap = max(0.0, min(max(a0,a1),max(b0,b1))-max(min(a0,a1),min(b0,b1)))
            if overlap / min(la, lb) >= 0.25:
                widths.append((overlap / min(la, lb), offset))
    if not widths:
        return None
    best_overlap = max(item[0] for item in widths)
    best_widths = []
    for overlap, width in widths:
        if not math.isclose(overlap, best_overlap, rel_tol=1e-9, abs_tol=1e-12):
            continue
        if not any(math.isclose(width, prior, rel_tol=0, abs_tol=8 * max(math.ulp(width), math.ulp(prior)))
                   for prior in best_widths):
            best_widths.append(width)
    if not best_widths:
        return None
    width = statistics.median(best_widths)
    layer_names = {str(record[0].dxf.get("layer", "")).casefold() for record in selected}
    if len(layer_names) != 1:
        return None
    matches = []
    for entity, point, text, context in source_index["texts"]:
        if context != "HATIL" or str(entity.dxf.get("layer", "")).casefold() not in layer_names:
            continue
        section = _etiket_olculeri(text)
        if not section:
            continue
        note_record = {"kesit_notu": section, "kesit_notu_onbasamak": _kesit_notu_onbasamak(text)}
        width_evidence = [
            _kesit_notu_kaniti(note_record, candidate_width, olcek_modeli)
            for candidate_width in best_widths
        ]
        if any(evidence["durum"] not in ("SAYISAL_TAM_UYUM", "YAZIM_HASSASIYETINDE_BELIRSIZ")
               for evidence in width_evidence):
            continue
        station = (point[0]-p[0])*u[0] + (point[1]-p[1])*u[1]
        lateral = abs((point[0]-p[0])*n[0] + (point[1]-p[1])*n[1])
        height = float(entity.dxf.get("height", 0.0) or 0.0) if entity.dxftype() == "TEXT" else float(entity.dxf.get("char_height", 0.0) or 0.0)
        # Anchor proximity is scaled by observed section and source text size.
        reach = width / 2.0 + max(height, 0.0)
        if -reach <= station <= length + reach and lateral <= reach:
            distance = math.hypot(max(-station, 0.0, station-length), lateral)
            matches.append((distance, entity, point, text, section, width_evidence))
    if not matches:
        return None
    matches.sort(key=lambda item: (item[0], str(item[1].dxf.get("handle", ""))))
    if len(matches) > 1 and math.isclose(matches[0][0], matches[1][0], rel_tol=0, abs_tol=1e-12):
        return None
    distance, entity, point, text, section, width_evidence = matches[0]
    return {
        "durum": "HATIL_KESIT_NOTU_VE_SINIR_GENISLIGI_UYUMLU_ADAY",
        "kaynak_handle": resolved_handle(entity),
        "katman": str(entity.dxf.get("layer", "")),
        "metin": text, "etiket_wcs": list(point), "etiket_eksene_uzaklik_ham": distance,
        "sinir_kaynak_handlelari": sorted(source_handles), "sinir_genisligi_ham": width,
        "sinir_genislik_alternatifleri_ham": best_widths,
        "kesit_olcusu": list(section), "kesit_uyumu": width_evidence[0],
        "kesit_uyumu_alternatifleri": width_evidence,
        "fiziksel_tur_dogrulandi": False,
        "gerekce": _m("Yerel HATIL kesit notu ve paralel sınır genişliği uyumlu; geometrik kayıt hatıl bağlamı adayıdır, normal kat kirişi veya fiziksel eleman doğrulanmadı."),
    }


def _beam_candidate_width(candidate, msp):
    """Estimate a raw half-width from the candidate's own paired source rails."""
    p, q = candidate.get("geometri", (None, None))
    if p is None or q is None:
        return 0.0
    length = math.dist(p, q)
    if not math.isfinite(length) or length <= 0:
        return 0.0
    ux, uy = (q[0] - p[0]) / length, (q[1] - p[1]) / length
    offsets = []
    for handle in candidate.get("analiz_handle", ()):
        entity = msp.doc.entitydb.get(str(handle))
        # Region-copy/import paths can leave an entity database entry whose
        # DXF namespace is unavailable (for example a partially materialized
        # proxy). It is not usable source geometry for width evidence; skip it
        # rather than crashing the whole drawing analysis.
        if (entity is None or not hasattr(entity, "dxf")
                or not callable(getattr(entity, "dxftype", None))
                or entity.dxftype() != "LINE"):
            continue
        try:
            endpoints = (entity.dxf.start, entity.dxf.end)
        except (AttributeError, TypeError, ValueError):
            continue
        for point in endpoints:
            try:
                value = (float(point.x) - p[0]) * -uy + (float(point.y) - p[1]) * ux
            except (TypeError, ValueError, AttributeError, OverflowError):
                continue
            if math.isfinite(value):
                offsets.append(value)
    if len(offsets) < 2:
        return 0.0
    # Fragments along a boundary can contain endpoints at a branch. The median
    # offset on each side is more robust than a bounding-box half-width.
    negative = [-value for value in offsets if value < 0]
    positive = [value for value in offsets if value > 0]
    widths = []
    if negative:
        widths.append(statistics.median(negative))
    if positive:
        widths.append(statistics.median(positive))
    return max(widths, default=0.0)


def _candidate_source_label(candidate, half_width, tolerance):
    """Return a label only when source geometry gives a unique association."""
    tag = candidate.get("kanitlar", {}).get("kaynak_etiket", {})
    if tag.get("durum") in ("KAYNAKTA_ESLESTI", "KAYNAKTA_SEGMENT_GRUBUYLA_ESLESTI"):
        label = str(tag.get("etiket", "")).strip().upper()
        if label:
            return {"etiket": label, "handle": str(tag.get("kaynak_handle", "")),
                    "association": tag.get("durum"), "section_note": None}
    second = tag.get("ikinci_asama", {})
    suggestions = second.get("oneriler", ())
    if len(suggestions) != 1:
        return None
    suggestion = suggestions[0]
    try:
        body_intersects = bool(suggestion.get("text_govdesi_seritle_kesisiyor"))
        section = tuple(float(value) for value in suggestion.get("kesit_notu", ()))
        outside = abs(float(suggestion.get("boyuna_ankraj_farki_ham", math.inf)))
    except (TypeError, ValueError, OverflowError):
        return None
    if (not body_intersects or len(section) != 2 or not all(math.isfinite(v) and v > 0 for v in section)
            or not math.isfinite(outside) or outside > half_width + tolerance):
        return None
    label = str(suggestion.get("etiket", "")).strip().upper()
    if not label:
        return None
    return {"etiket": label, "handle": str(suggestion.get("etiket_kaynak_handle", "")),
            "association": "TEKIL_ETIKET_GOVDESI_KORIDORLA_KESISEN_SINIR_YAKINI",
            "section_note": list(section)}


def _kiris_kirise_baglanti_kanitlari(candidates, msp, tolerance):
    """Find geometric T/L contacts between labelled beam-boundary candidates.

    The result describes source geometry contact only. It does not assert a
    physical support, load path, or structural adequacy.
    """
    records = []
    for candidate in candidates:
        p, q = candidate.get("geometri", (None, None))
        try:
            p, q = (float(p[0]), float(p[1])), (float(q[0]), float(q[1]))
            length = math.dist(p, q)
        except (TypeError, ValueError, IndexError, OverflowError):
            continue
        if not math.isfinite(length) or length <= 0:
            continue
        half_width = _beam_candidate_width(candidate, msp)
        label = _candidate_source_label(candidate, half_width, tolerance)
        if label is None:
            continue
        records.append({"candidate": candidate, "p": p, "q": q, "length": length,
                        "unit": ((q[0] - p[0]) / length, (q[1] - p[1]) / length),
                        "half_width": half_width, "label": label})

    result = {id(record["candidate"]): [] for record in records}
    for index, first in enumerate(records):
        for second in records[index + 1:]:
            if first["label"]["etiket"] == second["label"]["etiket"]:
                continue
            u, v = first["unit"], second["unit"]
            denominator = u[0] * v[1] - u[1] * v[0]
            if abs(denominator) <= math.sin(math.radians(10.0)):
                continue
            delta = (second["p"][0] - first["p"][0], second["p"][1] - first["p"][1])
            station_first = (delta[0] * v[1] - delta[1] * v[0]) / denominator
            station_second = (delta[0] * u[1] - delta[1] * u[0]) / denominator
            allowance_first = first["half_width"] + tolerance
            allowance_second = second["half_width"] + tolerance
            if not (-allowance_first <= station_first <= first["length"] + allowance_first
                    and -allowance_second <= station_second <= second["length"] + allowance_second):
                continue
            near_first_end = min(abs(station_first), abs(first["length"] - station_first)) <= allowance_first
            near_second_end = min(abs(station_second), abs(second["length"] - station_second)) <= allowance_second
            if near_first_end and near_second_end:
                relation = "L"
            elif near_first_end != near_second_end:
                relation = "T"
            else:
                relation = "CROSSING"
            if relation == "CROSSING":
                continue
            location = (first["p"][0] + station_first * u[0],
                        first["p"][1] + station_first * u[1])
            evidence = {
                "durum": "KIRIS_KIRISE_GEOMETRIK_TEMAS_ADAYI",
                "geometrik_kanit_seviyesi": "ADAY",
                "baglanti_turu": relation,
                "etiketler": [first["label"]["etiket"], second["label"]["etiket"]],
                "etiket_kaynak_handlelari": [first["label"]["handle"], second["label"]["handle"]],
                "kiris_sinir_handlelari": [list(first["candidate"].get("kaynak_handle", ())),
                                            list(second["candidate"].get("kaynak_handle", ()))],
                "temas_konumu_wcs_raw": list(location),
                "temas_konumu_tanimi": "IKI_KIRIS_EKSEN_KESISIMI; KAYNAK_SINIRLARINDAN_TURETILEN_GENISLIK_ZARFLARI_ICINDE",
                "ortak_sinir_fiziksel_olarak_dogrulandi": False,
                "eksen_uzunluk_parametreleri_ham": [station_first, station_second],
                "eksen_uca_yakinlik": [near_first_end, near_second_end],
                "ilk_kiris_yarigenislik_ham": first["half_width"],
                "ikinci_kiris_yarigenislik_ham": second["half_width"],
                "geometrik_tolerans_ham": tolerance,
                "fiziksel_mesnet_dogrulandi": False,
                "statik_yeterlilik_degerlendirildi": False,
                "gerekce": (
                    _m("Farklı etiketli iki kaynak kiriş adayı, sınırlarından türetilen yarı "
                    "genişlik zarfında T/L temas geometrisi gösteriyor. Bu yalnız geometrik "
                    "bağlantıdır; fiziksel mesnet veya statik yeterlilik değildir.")
                ),
            }
            result[id(first["candidate"])].append(evidence)
            result[id(second["candidate"])].append(evidence)
    return result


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


def _paralel_cizgi_on_elemesi(source_index, layer, p, u, normal, midpoint, length, radius, tolerance):
    """Source lines that may pass the repeated-texture tests, in source order.

    Speed only: the old loop tested every source line for every candidate
    (9 599 candidates on G02). This numpy pass drops lines that certainly
    fail the layer, parallelism, overlap or lateral-distance test, with a
    relative margin of 1e-6; the caller still applies the exact tests to
    every line returned, so the result is identical.
    """
    import numpy as np

    records = source_index.get("lines", ())
    cache = source_index.get("_paralel_cizgi_dizisi")
    if cache is None or cache[0] is not records:
        coords = np.array([(a[0], a[1], b[0], b[1]) for _e, a, b, _l in records],
                          dtype=float).reshape(-1, 4)
        by_layer = {}
        for position, (entity, *_rest) in enumerate(records):
            by_layer.setdefault(str(entity.dxf.get("layer", "")).casefold(), []).append(position)
        by_layer = {key: np.array(value, dtype=np.int64) for key, value in by_layer.items()}
        finite = np.isfinite(coords).all(axis=1)
        cache = (records, coords, by_layer, finite)
        source_index["_paralel_cizgi_dizisi"] = cache
    _records, coords, by_layer, finite = cache
    if layer:
        index = by_layer.get(layer.casefold())
        if index is None:
            return []
    else:
        index = np.arange(len(records), dtype=np.int64)
    if not len(index):
        return []
    ax, ay, bx, by = (coords[index, k] for k in range(4))
    vx, vy = bx - ax, by - ay
    with np.errstate(invalid="ignore", divide="ignore", over="ignore"):
        other = np.hypot(vx, vy)
        scale = 1.0 + abs(p[0]) + abs(p[1]) + length + radius
        slack = 1e-6 * scale
        keep = other > tolerance - slack
        cross = np.abs(u[0] * vy - u[1] * vx) / other
        keep &= cross <= math.sin(math.radians(0.25)) * (1 + 1e-6) + 1e-12
        sa = (ax - p[0]) * u[0] + (ay - p[1]) * u[1]
        sb = (bx - p[0]) * u[0] + (by - p[1]) * u[1]
        overlap = np.minimum(length, np.maximum(sa, sb)) - np.maximum(0.0, np.minimum(sa, sb))
        keep &= overlap >= 0.85 * length - slack
        lateral = ((ax + bx) / 2.0 - midpoint[0]) * normal[0] + ((ay + by) / 2.0 - midpoint[1]) * normal[1]
        keep &= np.abs(lateral) <= radius + slack
    # Non-finite coordinates are left to the exact tests, as before.
    keep |= ~finite[index]
    return [records[i] for i in index[keep].tolist()]


# Steps of one member width looked at to either side of a candidate pair. Six
# reach the far face of the fourth pair from the outermost pair of a field,
# which is the smallest field the count thresholds below accept.
_DOKU_ZINCIR_ADIMI = 6


def _tekrarlanan_dar_cizgi_alani_kaniti(candidate, source_index, msp, tolerance,
                                        en_buyuk_eleman_genisligi=None):
    """Recognize a repeated parallel-line texture without calling it a beam.

    A narrow pair is only separated from the main-beam inventory when many
    same-span parallel source lines form a locally repeated pitch and the
    candidate pair itself has that pitch. The raw geometry remains available
    as a low-confidence context record; no source entity is removed.

    ``en_buyuk_eleman_genisligi`` is the largest admissible member width in
    raw units (``Ayar.kiris_en_max``). With it the texture is the chain of
    line positions around the candidate in which every gap could itself be a
    member: a gap wider than any member separates independent members (four
    50 cm beams 3 m apart are not a texture), and equal pairs of one regular
    field get the same answer whether they stand inside it or at its edge
    (docs §61). Without it the older scale-free window of 16 pair widths is
    used, which counts across any gap.
    """
    try:
        p, q = candidate.get("geometri", ())
        handles = [str(value) for value in candidate.get("analiz_handle", ()) if value]
        length = math.dist(p, q)
    except (TypeError, ValueError, IndexError):
        return None
    if not handles or not math.isfinite(length) or length <= tolerance:
        return None
    ux, uy = (q[0] - p[0]) / length, (q[1] - p[1]) / length
    normal = (-uy, ux)
    source_lines = []
    candidate_offsets = []
    layer = None
    for handle in handles:
        entity = msp.doc.entitydb.get(handle)
        if entity is None or entity.dxftype() != "LINE":
            continue
        try:
            a = (float(entity.dxf.start.x), float(entity.dxf.start.y))
            b = (float(entity.dxf.end.x), float(entity.dxf.end.y))
        except (AttributeError, TypeError, ValueError, OverflowError):
            continue
        layer = str(entity.dxf.get("layer", ""))
        candidate_offsets.extend(
            (point[0] - p[0]) * normal[0] + (point[1] - p[1]) * normal[1]
            for point in (a, b)
        )
        source_lines.append((a, b))
    negative = [-value for value in candidate_offsets if value < -tolerance]
    positive = [value for value in candidate_offsets if value > tolerance]
    if not negative or not positive:
        return None
    pair_width = statistics.median(negative) + statistics.median(positive)
    if not math.isfinite(pair_width) or pair_width <= tolerance:
        return None

    # Only inspect the local source layer and a geometry-derived neighborhood.
    midpoint = ((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0)

    def line_positions(reach):
        positions = []
        for entity, a, b, raw_length in _paralel_cizgi_on_elemesi(
                source_index, layer, p, (ux, uy), normal, midpoint, length, reach, tolerance):
            vx, vy = b[0] - a[0], b[1] - a[1]
            other_length = math.hypot(vx, vy)
            if other_length <= tolerance:
                continue
            ou, ov = vx / other_length, vy / other_length
            if abs(ux * ov - uy * ou) > math.sin(math.radians(0.25)):
                continue
            other_stations = [((point[0] - p[0]) * ux + (point[1] - p[1]) * uy)
                              for point in (a, b)]
            low, high = min(other_stations), max(other_stations)
            overlap = max(0.0, min(length, high) - max(0.0, low))
            if overlap < 0.85 * length:
                continue
            lateral = ((a[0] + b[0]) / 2.0 - midpoint[0]) * normal[0] + (
                (a[1] + b[1]) / 2.0 - midpoint[1]
            ) * normal[1]
            if abs(lateral) <= reach:
                positions.append((lateral, str(entity.dxf.get("handle", "")), low, high))
        positions.sort()
        grouped = []
        for offset, handle, low, high in positions:
            if not grouped or abs(offset - grouped[-1][0]) > max(tolerance, pair_width * 0.04):
                grouped.append([offset, {handle} if handle else set(), [(low, high)]])
            else:
                if handle:
                    grouped[-1][1].add(handle)
                grouped[-1][2].append((low, high))
        return grouped

    candidate_handles = set(handles)
    chain_gap = None
    try:
        member_limit = float(en_buyuk_eleman_genisligi)
        if math.isfinite(member_limit) and member_limit > 0.0:
            chain_gap = member_limit + tolerance
    except (TypeError, ValueError):
        chain_gap = None
    if chain_gap is None:
        # The radius scales with the measured pair width rather than drawing units.
        distinct = line_positions(max(pair_width * 16.0, tolerance * 8.0))
    else:
        # Walk outwards from the candidate's own faces while the next gap
        # could itself be a member; the first wider gap ends the texture.
        distinct = line_positions(pair_width / 2.0 + _DOKU_ZINCIR_ADIMI * chain_gap)
        own = [index for index, group in enumerate(distinct) if candidate_handles & group[1]]
        if len(own) < 2:
            return None
        first, last = min(own), max(own)
        while first > 0 and distinct[first][0] - distinct[first - 1][0] <= chain_gap:
            first -= 1
        while last + 1 < len(distinct) and distinct[last + 1][0] - distinct[last][0] <= chain_gap:
            last += 1
        distinct = distinct[first:last + 1]
    if len(distinct) < 8:
        return None
    gaps = [distinct[index + 1][0] - distinct[index][0]
            for index in range(len(distinct) - 1)]
    pitch_tolerance = max(tolerance * 2.0, pair_width * 0.08)
    repeating_pitch = sum(abs(gap - pair_width) <= pitch_tolerance for gap in gaps)
    present = sum(bool(candidate_handles & group[1]) for group in distinct)
    if present < 2 or repeating_pitch < 3:
        return None

    # A rib field can terminate against a sloped main-beam boundary. In that
    # case the parallel rib sides have a shared baseline but different lengths;
    # an equal-length/overlap-only pattern would miss the drafting relationship.
    # Record this as contextual support only, never as proof of a physical rib.
    endpoint_trend = None
    # The trend search below is cubic in the number of positions: it keeps to
    # the 16 pair widths it always looked at, however far the chain reaches.
    trend_reach = max(pair_width * 16.0, tolerance * 8.0)
    centers = [
        (group[0], statistics.median(low for low, _ in group[2]),
         statistics.median(high for _, high in group[2]))
        for group in distinct if abs(group[0]) <= trend_reach
    ]
    for baseline_index, varying_index in ((1, 2), (2, 1)):
        baseline_values = [item[baseline_index] for item in centers]
        endpoint_tolerance = max(tolerance * 4.0, pair_width * 0.15)
        baseline_anchor = statistics.median(baseline_values)
        aligned = [item for item in centers
                   if abs(item[baseline_index] - baseline_anchor) <= endpoint_tolerance]
        if len(aligned) < 5:
            continue
        xs = [item[0] for item in aligned]
        varying_values = [item[varying_index] for item in aligned]
        x_mean = statistics.fmean(xs)
        y_mean = statistics.fmean(varying_values)
        denominator = sum((x - x_mean) ** 2 for x in xs)
        if denominator <= 0:
            continue
        # Local line-consensus is used so a nearby crossing beam endpoint does
        # not hide a real sloped termination family. The support must span
        # several repeated pitches and include at least five line positions.
        best_inliers = []
        for first in range(len(aligned)):
            for second in range(first + 1, len(aligned)):
                dx = xs[second] - xs[first]
                if abs(dx) <= max(tolerance, pair_width * 0.04):
                    continue
                slope_try = (varying_values[second] - varying_values[first]) / dx
                intercept_try = varying_values[first] - slope_try * xs[first]
                inliers = [index for index, (x, y) in enumerate(zip(xs, varying_values))
                           if abs(y - (slope_try * x + intercept_try)) <= endpoint_tolerance]
                if len(inliers) > len(best_inliers):
                    best_inliers = inliers
        if len(best_inliers) < 5:
            continue
        fit_x = [xs[index] for index in best_inliers]
        fit_y = [varying_values[index] for index in best_inliers]
        fit_x_mean = statistics.fmean(fit_x)
        fit_y_mean = statistics.fmean(fit_y)
        fit_denominator = sum((x - fit_x_mean) ** 2 for x in fit_x)
        if fit_denominator <= 0:
            continue
        slope = sum((x - fit_x_mean) * (y - fit_y_mean)
                    for x, y in zip(fit_x, fit_y)) / fit_denominator
        intercept = fit_y_mean - slope * fit_x_mean
        residual = math.sqrt(statistics.fmean(
            (y - (slope * x + intercept)) ** 2 for x, y in zip(fit_x, fit_y)
        ))
        baseline_spread = max(centers[index][baseline_index] for index in best_inliers) - min(
            centers[index][baseline_index] for index in best_inliers
        )
        varying_spread = max(fit_y) - min(fit_y)
        support_span = max(fit_x) - min(fit_x)
        if (baseline_spread <= endpoint_tolerance
                and varying_spread >= pair_width * 0.25
                and support_span >= pair_width * 3.0
                and residual <= endpoint_tolerance):
            endpoint_trend = {
                "durum": "ORTAK_TABAN_EGIK_SINIRDA_FARKLI_UZUNLUKLAR",
                "ortak_uc_spread_ham": baseline_spread,
                "degisen_uc_spread_ham": varying_spread,
                "egik_sinir_egimi": slope,
                "egik_sinir_fit_rms_ham": residual,
                "fit_toleransi_ham": endpoint_tolerance,
                "konum_sayisi": len(best_inliers),
                "prediction_is_ground_truth": False,
                "gerekce": (
                    _m("Tekrarlanan paralel çizgi konumlarının bir ucu ortak tabana, "
                    "diğer uçları yaklaşık doğrusal değişen sınıra oturuyor. Bu, "
                    "eğik taşıyıcı sınırında farklı boyda nervür/ikincil çizgi "
                    "örüntüsünü destekler; tek başına nervür veya fiziksel sınıf kanıtı değildir.")
                ),
            }
            break
    return {
        "durum": "TEKRARLI_DAR_PARALLEL_CIZGI_ALANI",
        "kaynak_cizgi_konum_sayisi": len(distinct),
        "aday_kaynak_konum_sayisi": present,
        "tekrarlanan_aralik_ham": pair_width,
        "tekrarlanan_aralik_adedi": repeating_pitch,
        # Chain rule only: the widest gap inside the chain and the gap that
        # would have ended it (None = scale-free window rule).
        "zincir_en_buyuk_bosluk_ham": max(gaps) if chain_gap is not None else None,
        "zincir_bosluk_siniri_ham": chain_gap,
        "degisken_uzunluklu_egik_sinir_kaniti": endpoint_trend,
        "gerekce": (
            _m("Aday aralığı, aynı analiz katmanında benzer uzunluk/örtüşme taşıyan "
            "çoklu paralel kaynak çizgiler arasında tekrarlanıyor. Bu çizim dokusu "
            "ana kirişten çok tekrarlı dar geometriyi destekliyor; tek başına nervür "
            "veya fiziksel eleman doğrulaması değildir.")
        ),
        "prediction_is_ground_truth": False,
    }


def _ortusen_aralik_bulucu(intervals):
    """Return ``find(remove_only, lo, hi, out)`` over closed intervals.

    ``find(None, lo, hi, out)`` appends to ``out`` and removes every still
    present interval ``(a, b)`` with ``max(lo, a) <= min(hi, b)``;
    ``find(i, lo, hi, None)`` only removes interval ``i``. Each interval is
    reported once, so all queries together cost O(n log n).
    """
    n = len(intervals)
    order = sorted(range(n), key=lambda i: intervals[i][0])
    starts = [intervals[i][0] for i in order]
    position = [0] * n
    for rank, i in enumerate(order):
        position[i] = rank
    size = 1
    while size < max(n, 1):
        size *= 2
    empty = -math.inf
    tree = [empty] * (2 * size)
    for rank, i in enumerate(order):
        tree[size + rank] = intervals[i][1]
    for node in range(size - 1, 0, -1):
        tree[node] = max(tree[2 * node], tree[2 * node + 1])

    def remove(rank):
        node = size + rank
        tree[node] = empty
        node //= 2
        while node:
            value = max(tree[2 * node], tree[2 * node + 1])
            if tree[node] == value:
                break
            tree[node] = value
            node //= 2

    def find(only, lo, hi, out):
        if only is not None:
            remove(position[only])
            return
        # Ranks [0, limit) start at or before ``hi``.
        limit = bisect_right(starts, hi)
        if limit == 0:
            return
        found = []
        stack = [(1, 0, size)]
        while stack:
            node, left, right = stack.pop()
            if left >= limit or not tree[node] >= lo:
                continue
            if right - left == 1:
                found.append(left)
                continue
            middle = (left + right) // 2
            stack.append((2 * node, left, middle))
            stack.append((2 * node + 1, middle, right))
        for rank in found:
            remove(rank)
            out.append(order[rank])

    return find


def _kesit_baglam_kumesi(candidates, source_index, support_centers, selected_layers):
    """Find detached, repeated parallel candidate groups enclosed by a section title.

    This is a contextual region hypothesis, not a physical-member decision.
    It requires a group of unlabelled paired geometries outside the projected
    support-center envelope, overlapping along their common direction, plus a
    section/detail annotation located inside the group envelope. All source
    candidates are retained with provenance for later review.
    """
    if len(support_centers or ()) < 2:
        return {}
    layer_names = {str(layer).casefold() for layer in selected_layers or ()}
    source_lines = {
        str(entity.dxf.get("handle", "")): entity
        for entity, *_ in source_index.get("lines", ())
    }
    support_projections = {}
    eligible = []
    for candidate in candidates:
        if candidate.get("geometri_turu") == "KAPALI_AKS_BALONU_CEVRIMI":
            continue
        if candidate.get("kanitlar", {}).get("kaynak_etiket", {}).get("durum") in (
            "KAYNAKTA_ESLESTI", "KAYNAKTA_SEGMENT_GRUBUYLA_ESLESTI",
        ):
            continue
        geometry = candidate.get("geometri")
        if not isinstance(geometry, (tuple, list)) or len(geometry) < 2:
            continue
        try:
            p = (float(geometry[0][0]), float(geometry[0][1]))
            q = (float(geometry[-1][0]), float(geometry[-1][1]))
            length = math.dist(p, q)
        except (TypeError, ValueError, IndexError, OverflowError):
            continue
        if not math.isfinite(length) or length <= 0:
            continue
        u = ((q[0] - p[0]) / length, (q[1] - p[1]) / length)
        source_entities = [source_lines.get(str(handle))
                           for handle in candidate.get("analiz_handle", ())]
        source_entities = [entity for entity in source_entities if entity is not None]
        if len(source_entities) < 2 or any(
            str(entity.dxf.get("layer", "")).casefold() not in layer_names
            for entity in source_entities
        ):
            continue
        n = (-u[1], u[0])
        # The support projection depends on the direction only; plan beams
        # share a few directions (G02: 2 calls, 17 s in the profile).
        # Signs in the key: -0.0 == 0.0 as a dict key but not in the products.
        projection_key = (u, math.copysign(1.0, u[0]), math.copysign(1.0, u[1]))
        projection = support_projections.get(projection_key)
        if projection is None:
            support_u = [float(point[0]) * u[0] + float(point[1]) * u[1]
                         for point in support_centers]
            support_n = [float(point[0]) * n[0] + float(point[1]) * n[1]
                         for point in support_centers]
            projection = support_projections[projection_key] = (
                all(math.isfinite(value) for value in (*support_u, *support_n)),
                min(support_u), max(support_u), min(support_n), max(support_n))
        supports_finite, support_u_min, support_u_max, support_n_min, support_n_max = projection
        p_u, q_u = (p[0] * u[0] + p[1] * u[1], q[0] * u[0] + q[1] * u[1])
        p_n, q_n = (p[0] * n[0] + p[1] * n[1], q[0] * n[0] + q[1] * n[1])
        if not supports_finite or not all(math.isfinite(value) for value in (p_u, q_u, p_n, q_n)):
            continue
        interval = (min(p_u, q_u), max(p_u, q_u))
        # Both ends beyond the support-center envelope means this candidate is
        # detached in the common axis direction. It may still be a cantilever;
        # only the repeated cluster + section annotation can demote it.
        if interval[1] < support_u_min:
            side = "BASLANGIC_TARAFI"
        elif interval[0] > support_u_max:
            side = "BITIS_TARAFI"
        else:
            continue
        candidate_box = (min(p[0], q[0]), min(p[1], q[1]),
                         max(p[0], q[0]), max(p[1], q[1]))
        eligible.append({
            "candidate": candidate, "u": u, "n": n, "interval": interval,
            "normal_interval": (min(p_n, q_n), max(p_n, q_n)),
            "support_projection": {
                "axis_min": support_u_min, "axis_max": support_u_max,
                "normal_min": support_n_min, "normal_max": support_n_max,
            },
            "side": side, "box": candidate_box,
        })
    if len(eligible) < 3:
        return {}

    result = {}
    sine_limit = math.sin(math.radians(1.0))
    section_annotations = [record for record in source_index.get("texts", ())
                           if record[3] == "KESIT_VEYA_DETAY"]
    # Groups and their connected components depend only on the seed, not on
    # the annotation; only the final envelope test uses the annotation point.
    # Recomputing them per annotation was annotations x seeds x candidates
    # (137 s on G02). Same loop order, so the same evidence wins.
    # Only candidates within 1 degree (mod 180) can join a seed's group, so
    # seeds look at neighbouring 1-degree direction bins (a safe superset);
    # members are visited in the original order. Seeds yielding the same
    # members (with the same flips) share one component computation.
    bin_count = 180
    direction_bins = defaultdict(list)
    for index, item in enumerate(eligible):
        angle = math.degrees(math.atan2(item["u"][1], item["u"][0])) % 180.0
        direction_bins[int(angle) % bin_count].append(index)
    components_by_members = {}
    components_by_direction = {}
    seed_components = []
    for seed in eligible:
        # Identical seed directions and sides select identical members in
        # identical order. Reuse their components without rescanning every
        # candidate; retain seed order for the final evidence assignment.
        direction_key = (seed["u"], seed["side"])
        if direction_key in components_by_direction:
            seed_components.append(components_by_direction[direction_key])
            continue
        group = []
        members = []
        u = seed["u"]
        seed_bin = int(math.degrees(math.atan2(u[1], u[0])) % 180.0) % bin_count
        nearby = sorted({index for delta in (-2, -1, 0, 1, 2)
                         for index in direction_bins.get((seed_bin + delta) % bin_count, ())})
        for index in nearby:
            item = eligible[index]
            v = item["u"]
            if abs(u[0] * v[1] - u[1] * v[0]) > sine_limit:
                continue
            # Express antiparallel candidates in the seed's frame. Their
            # own p->q order is arbitrary (near-vertical lines flip with
            # coordinate noise), which made the result depend on drawing
            # orientation (2026-12-06 metamorphic 90° rotation test).
            flipped = u[0] * v[0] + u[1] * v[1] < 0
            if flipped:
                lo, hi = item["interval"]
                side = {"BASLANGIC_TARAFI": "BITIS_TARAFI",
                        "BITIS_TARAFI": "BASLANGIC_TARAFI"}[item["side"]]
                item = {**item, "interval": (-hi, -lo), "side": side}
            if item["side"] == seed["side"]:
                group.append(item)
                members.append((index, flipped))
        members = tuple(members)
        if members in components_by_members:
            components = components_by_members[members]
            components_by_direction[direction_key] = components
            seed_components.append(components)
            continue
        components = []
        if len(group) >= 3:
            # Partition candidates by a connected overlap of their projected
            # intervals instead of using a drawing-unit distance threshold.
            # Same traversal as the former scan of every remaining member per
            # visited member (quadratic: 3.7 s on G02): smallest remaining
            # index starts a component; the overlapping remaining members are
            # taken in ascending index order. They are found through a
            # max-end tree over the members sorted by interval start.
            intervals = [item["interval"] for item in group]
            overlapping = _ortusen_aralik_bulucu(intervals)
            taken = [False] * len(group)
            for root in range(len(group)):
                if taken[root]:
                    continue
                taken[root] = True
                overlapping(root, *intervals[root], None)
                stack = [root]
                component = []
                while stack:
                    index = stack.pop()
                    component.append(group[index])
                    lo, hi = intervals[index]
                    adjacent = []
                    overlapping(None, lo, hi, adjacent)
                    adjacent.sort()
                    for other in adjacent:
                        taken[other] = True
                        stack.append(other)
                if len(component) < 3:
                    continue
                bbox = (min(item["box"][0] for item in component),
                        min(item["box"][1] for item in component),
                        max(item["box"][2] for item in component),
                        max(item["box"][3] for item in component))
                components.append((component, bbox))
        components_by_members[members] = components
        components_by_direction[direction_key] = components
        seed_components.append(components)

    # Seeds of one direction share one component list, and repeating a list
    # for the same annotation rewrites the same evidence. Each distinct list
    # is visited once, at the place of its last occurrence, so the evidence
    # that used to be written last is still written last (annotations x
    # seeds x components was the cost of this function on G02).
    last_occurrence = {id(components): index
                       for index, components in enumerate(seed_components)}
    distinct_components = [components for index, components in enumerate(seed_components)
                           if components and last_occurrence[id(components)] == index]
    for annotation, point, text, _context in section_annotations:
        px, py = float(point[0]), float(point[1])
        for components in distinct_components:
            for component, (x0, y0, x1, y1) in components:
                if not (x0 <= px <= x1 and y0 <= py <= y1):
                    continue
                handles = sorted({str(handle) for item in component
                                  for handle in item["candidate"].get("kaynak_handle", ()) if handle})
                evidence = {
                    "durum": "TEKRARLI_ESLESMEYEN_CIFT_KUME_KESIT_BAGLAMI_ADAYI",
                    "annotation_handle": str(annotation.dxf.get("handle", "")),
                    "annotation_text": str(text),
                    "annotation_wcs_raw": list(point),
                    "cluster_candidate_count": len(component),
                    "cluster_source_handles": handles,
                    "cluster_bbox_wcs_raw": [x0, y0, x1, y1],
                    "support_projection_by_candidate": [item["support_projection"] for item in component],
                    "association_basis": [
                        "UNLABELLED_PARALLEL_PAIRED_CANDIDATES",
                        "COMMON_DIRECTIONAL_INTERVAL_OVERLAP",
                        "GROUP_OUTSIDE_SUPPORT_CENTER_PROJECTION_ENVELOPE",
                        "SECTION_ANNOTATION_WITHIN_CLUSTER_ENVELOPE",
                    ],
                    "region_membership_verified": False,
                    "physical_element_type": "BELIRSIZ",
                    "algorithm_prediction_is_ground_truth": False,
                    "gerekce": (
                        _m("Birbiriyle yön ve boyuna izdüşüm örtüşmesi gösteren etiketsiz çiftler, "
                        "taşıyıcı merkezlerinin izdüşüm zarfı dışında kümeleniyor; kesit/detay "
                        "başlığı küme zarfında. Kaynak geometriler silinmedi; ana plan kirişi "
                        "oldukları doğrulanmadı.")
                    ),
                }
                for item in component:
                    result[id(item["candidate"])] = evidence
    return result


def _dusey_gorunus_bolgelerini_topla(msp, kaynak_doc):
    """Vertical-view boxes of the analysed drawing and of the whole source sheet (docs section 74)."""
    from pafta.cizim_baglam import dusey_gorunus_bolgeleri
    bolgeler = []
    belgeler = [getattr(msp, "doc", None)]
    kaynak = getattr(kaynak_doc, "_doc", kaynak_doc)
    if kaynak is not None and kaynak is not belgeler[0]:
        belgeler.append(kaynak)
    for belge in belgeler:
        if belge is None:
            continue
        try:
            bolgeler.extend(dusey_gorunus_bolgeleri(belge))
        except Exception:  # noqa: BLE001 - context only lowers confidence; without it nothing changes
            continue
    return bolgeler


def _dusey_gorunus_baglam_kaniti(candidate, bolgeler):
    """The candidate lies wholly inside an elevation or section drawing.

    Column stubs in a beam elevation are two short parallel lines a member
    width apart, exactly like a short beam in plan (docs section 59, 74).
    Length says nothing; the drawing they stand in does. Both ends and the
    middle must be inside the same box.
    """
    try:
        p, q = candidate.get("geometri", ())
        noktalar = ((p[0], p[1]), (q[0], q[1]), ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2))
    except (TypeError, ValueError, IndexError):
        return None
    for b in bolgeler:
        if not b.celiskili and all(b.icinde(x, y) for x, y in noktalar):
            return {
                "durum": "DUSEY_GORUNUS_ICINDE",
                "kanit": b.kanit,
                "bolge_wcs": [b.xmin, b.ymin, b.xmax, b.ymax],
                "bolge_acisi": b.aci,
                "kot_deger_adedi": b.deger_adedi,
                "algorithm_prediction_is_ground_truth": False,
                "gerekce": (_m("Aday, bütün başlıkları kesit ya da görünüş adı olan bir çizimin içinde; kat planı kirişi olduğu doğrulanmadı. Kaynak geometri silinmedi.") if b.kanit == "BASLIK" else _m("Aday, kot işaretleri yükseklikleriyle orantılı duran bir düşey görünüşün (kesit ya da cephe) içinde; kat planı kirişi olduğu doğrulanmadı. Kaynak geometri silinmedi.")),
            }
    return None


def _baglamsal_kiris_siniflandir(msp, reliable, uncertain, selected_layers, tolerance, source_handle, olcek_modeli=None, support_centers=None, kaynak_doc=None, en_buyuk_eleman_genisligi=None):
    """Attach source-context evidence and retain ambiguous non-beam geometry."""
    source_index = _baglamsal_kaynak_indeksi(
        msp, selected_layers, tolerance, hatch_doc=kaynak_doc,
    )
    candidates = list(reliable) + [item for item in uncertain if item not in reliable]
    section_context = _kesit_baglam_kumesi(
        candidates, source_index, support_centers or (), selected_layers,
    )
    junctions_by_candidate = _kiris_kirise_baglanti_kanitlari(candidates, msp, tolerance)
    dusey_bolgeler = _dusey_gorunus_bolgelerini_topla(msp, kaynak_doc) if candidates else []
    demote = []
    for candidate in candidates:
        if candidate.get("geometri_turu") == "KAPALI_AKS_BALONU_CEVRIMI":
            continue
        dusey = _dusey_gorunus_baglam_kaniti(candidate, dusey_bolgeler) if dusey_bolgeler else None
        if dusey and candidate.get("kanitlar", {}).get("kaynak_etiket", {}).get("durum") not in (
                "KAYNAKTA_ESLESTI", "KAYNAKTA_SEGMENT_GRUBUYLA_ESLESTI"):
            # A beam with its own matched tag keeps its class, as in the
            # repeated-line rule: the context lowers confidence in untagged
            # geometry only.
            candidate.setdefault("kanitlar", {})["dusey_gorunus_baglami"] = dusey
            candidate["geometri_turu"] = "KESIT_CIZIMI_GEOMETRISI_BELIRSIZ"
            candidate["baglamsal_sinif"] = "KESIT_BAGLAMI_ADAYI_ANA_PLAN_KIRISI_DEGIL"
            candidate["baglamsal_gerekce"] = dusey["gerekce"]
            candidate["siniflandirma_belirsizlik_gerekcesi"] = dusey["gerekce"]
            candidate["ana_plan_kirisi_adayi"] = False
            candidate["fiziksel_tur"] = "BELIRSIZ"
            candidate["fiziksel_kiris_dogrulandi"] = False
            candidate["algorithm_prediction_is_ground_truth"] = False
            candidate["guven"] = "BELIRSIZ"
            demote.append(candidate)
            continue
        section_evidence = section_context.get(id(candidate))
        if section_evidence:
            candidate.setdefault("kanitlar", {})["baglamsal_geometri"] = section_evidence
            candidate["geometri_turu"] = "KESIT_CIZIMI_GEOMETRISI_BELIRSIZ"
            candidate["baglamsal_sinif"] = "KESIT_BAGLAMI_ADAYI_ANA_PLAN_KIRISI_DEGIL"
            candidate["baglamsal_gerekce"] = section_evidence["gerekce"]
            candidate["siniflandirma_belirsizlik_gerekcesi"] = section_evidence["gerekce"]
            candidate["ana_plan_kirisi_adayi"] = False
            candidate["algorithm_prediction_is_ground_truth"] = False
            candidate["guven"] = "BELIRSIZ"
            demote.append(candidate)
            continue
        detail = _donati_detayi_baglam_kaniti(
            msp, candidate, source_index, tolerance, source_handle,
        )
        if detail:
            candidate.setdefault("kanitlar", {})["donati_detayi_baglam"] = detail
            candidate["geometri_turu"] = "DONATI_DETAYI_GEOMETRISI_BELIRSIZ"
            candidate["baglamsal_sinif"] = "BOSLUK_VEYA_DONATI_DETAYI_HIPOTEZI"
            candidate["baglamsal_gerekce"] = detail["gerekce"]
            candidate["siniflandirma_belirsizlik_gerekcesi"] = detail["gerekce"]
            candidate["ana_plan_kirisi_adayi"] = False
            candidate["fiziksel_tur"] = "BELIRSIZ"
            candidate["fiziksel_kiris_dogrulandi"] = False
            candidate["guven"] = "BELIRSIZ"
            candidate["algorithm_prediction_is_ground_truth"] = False
            demote.append(candidate)
            continue
        repeated = _tekrarlanan_dar_cizgi_alani_kaniti(
            candidate, source_index, msp, tolerance, en_buyuk_eleman_genisligi,
        )
        if repeated:
            tag = candidate.get("kanitlar", {}).get("kaynak_etiket", {})
            unique_beam_tag = tag.get("durum") in (
                "KAYNAKTA_ESLESTI", "KAYNAKTA_SEGMENT_GRUBUYLA_ESLESTI",
            )
            if not unique_beam_tag:
                candidate.setdefault("kanitlar", {})["tekrarlanan_geometri_dokusu"] = repeated
                endpoint_trend = repeated.get("degisken_uzunluklu_egik_sinir_kaniti")
                candidate["geometri_turu"] = (
                    "EGIK_SINIRDA_DEGISKEN_UCLU_NERVUR_DOKUSU_ADAYI"
                    if endpoint_trend else "TEKRARLI_DAR_CIZGI_ALANI_ADAYI"
                )
                candidate["baglamsal_sinif"] = (
                    "NERVUR_GRUBU_ADAYI_ANA_PLAN_KIRISI_DEGIL"
                    if endpoint_trend else "ANA_PLAN_KIRISI_OLARAK_DOGRULANMADI"
                )
                candidate["baglamsal_gerekce"] = repeated["gerekce"]
                candidate["siniflandirma_belirsizlik_gerekcesi"] = repeated["gerekce"]
                candidate["ana_plan_kirisi_adayi"] = False
                candidate["fiziksel_tur"] = "BELIRSIZ"
                candidate["fiziksel_kiris_dogrulandi"] = False
                candidate["baglamsal_sinif_guveni"] = "GEOMETRIK_DOKU_HIPOTEZI"
                candidate["algorithm_prediction_is_ground_truth"] = False
                candidate["guven"] = "BELIRSIZ"
                candidate["algorithm_prediction_is_ground_truth"] = False
                demote.append(candidate)
                continue
        hatil = _hatil_baglam_kaniti(candidate, source_index, olcek_modeli, source_handle)
        if hatil:
            candidate.setdefault("kanitlar", {})["hatil_baglam"] = hatil
            candidate["baglamsal_sinif"] = "HATIL_ADAYI_NORMAL_KAT_KIRISINDEN_AYRI"
            candidate["baglamsal_gerekce"] = hatil["gerekce"]
            candidate["geometri_turu"] = "HATIL_SINIR_CIFTI_ADAYI"
            candidate["ana_plan_kirisi_adayi"] = False
            candidate["siniflandirma_belirsizlik_gerekcesi"] = hatil["gerekce"]
            candidate["fiziksel_tur"] = "BELIRSIZ"
            candidate["guven"] = "BELIRSIZ"
            demote.append(candidate)
            continue
        # Build labelled beam-to-beam junction evidence before applying an
        # external-contour hint. At an L joint, the two member boundaries can
        # turn together and resemble a perimeter contour. A unique source tag
        # (or one intersecting tag body with section note) plus the other
        # labelled beam's geometric contact distinguishes that case.
        candidate_junctions = junctions_by_candidate.get(id(candidate), ())
        l_connections = [item for item in candidate_junctions if item["baglanti_turu"] == "L"]
        if l_connections:
            candidate.setdefault("kanitlar", {})["kiris_kirise_baglanti"] = list(l_connections)
            candidate["geometri_turu"] = "KIRIS_KIRISE_L_BAGLANTI_ADAYI"
            candidate["baglamsal_sinif"] = "KIRIS_KIRISE_L_GEOMETRIK_BAGLANTI"
            candidate["baglamsal_gerekce"] = l_connections[0]["gerekce"]
            candidate["siniflandirma_belirsizlik_gerekcesi"] = None
            candidate["ana_plan_kirisi_adayi"] = True
            candidate["fiziksel_tur"] = "BELIRSIZ"
            candidate["fiziksel_kiris_dogrulandi"] = False
            candidate["guven"] = "GEOMETRIK"
            candidate["algorithm_prediction_is_ground_truth"] = False
            if candidate in uncertain:
                uncertain.remove(candidate)
            if candidate not in reliable:
                reliable.append(candidate)
            continue
        if candidate_junctions:
            candidate.setdefault("kanitlar", {})["kiris_kirise_baglanti"] = list(candidate_junctions)

        stair = _merdiven_baglam_kaniti(
            msp, candidate, selected_layers, tolerance, source_handle, source_index
        )
        contour = None if stair else _dis_cevre_kontur_kaniti(
            msp, candidate, selected_layers, tolerance, source_handle, source_index
        )
        if stair is None and contour is None:
            continue
        evidence = stair or contour
        candidate.setdefault("kanitlar", {})["baglamsal_geometri"] = evidence
        candidate["fiziksel_tur"] = "BELIRSIZ"
        tag = candidate.get("kanitlar", {}).get("kaynak_etiket", {})
        detached_tag = candidate.get("kanitlar", {}).get("kaynak_etiket_adayi", {})
        if (tag.get("durum") in ("KAYNAKTA_ESLESTI", "KAYNAKTA_SEGMENT_GRUBUYLA_ESLESTI")
                or detached_tag.get("durum") == "TEKIL_ETIKET_GOVDESI_VE_KESIT_NOTU_KORIDOR_ILISKISI"):
            # Stair/perimeter context is a competing drawing interpretation,
            # not a veto. A strict source association, or the uniquely
            # overlapping label body plus a separate section note that agrees
            # with this boundary spacing, can coexist with the context hint.
            # The candidate remains geometrical; this still does not verify a
            # physical beam/member classification.
            candidate["baglamsal_sinif"] = (
                "KAYNAK_ETIKETI_VE_KESIT_NOTU_DESTEKLI_KIRIS_ADAYI" if detached_tag else
                "MERDIVEN_KOMSU_KIRIS_ADAYI" if stair else
                "KIRIS_ADAYI_DIS_CEVRE_KONTURUNDA"
            )
            candidate["baglamsal_gerekce"] = evidence.get("gerekce", "")
            continue
        if stair:
            candidate["geometri_turu"] = "MERDIVEN_ILISKILI_BELIRSIZ"
            candidate["siniflandirma_belirsizlik_gerekcesi"] = evidence["gerekce"]
            candidate["baglamsal_sinif"] = "MERDIVEN_ILISKILI_BELIRSIZ"
            candidate["ana_plan_kirisi_adayi"] = False
            candidate["guven"] = "BELIRSIZ"
            demote.append(candidate)
        else:
            candidate["geometri_turu"] = "DIS_CEVRE_KONTURU_BELIRSIZ"
            candidate["siniflandirma_belirsizlik_gerekcesi"] = evidence["gerekce"]
            candidate["baglamsal_sinif"] = "DIS_CEVRE_KONTURU_BELIRSIZ"
            candidate["ana_plan_kirisi_adayi"] = False
            candidate["guven"] = "BELIRSIZ"
            demote.append(candidate)
    for candidate in demote:
        if candidate in reliable:
            reliable.remove(candidate)
            if candidate not in uncertain:
                uncertain.append(candidate)


def _ortak_aks_siniri_adaylari(uncertain, reliable, source_doc, beam_layers,
                                axis_layers, region, ayar, carriers, handle_map=None,
                                analysis_doc=None):
    """Resolve an explicitly labelled beam sharing a source axis LINE.

    This adds a geometric use of the unchanged axis, never reclassifies/removes
    it. Only direct modelspace lines and two distinct closed carrier outlines
    are supported. Competing source/label ownership remains unresolved.
    """
    axis_layers = set(axis_layers or ()) - set(beam_layers or ())
    if not axis_layers or region is None or not carriers:
        return []
    resolve = _WcsKaynakCozucu(source_doc, analysis_doc)
    axes = [e for e in source_doc.modelspace().query("LINE")
            if e.dxf.layer in axis_layers]
    # Axis lines flattened from a block, as unique recorded WCS copies.
    axes += [e for e in resolve.flattened_lines(axis_layers)
             if len(resolve.reverse.get(resolve.source_handle(e), ())) == 1]
    proposals = []
    scale = getattr(ayar, "olcek_modeli", None)
    tolerance = ayar.tol_uc
    for old in uncertain:
        handles = old.get("kaynak_handle", ())
        if len(handles) != 1 or old.get("geometri_turu"):
            continue
        beam, _ = resolve(handles[0])
        if beam is None or beam.dxftype() != "LINE" or beam.dxf.layer not in beam_layers:
            continue
        a, b = tuple(beam.dxf.start)[:2], tuple(beam.dxf.end)[:2]
        length = math.dist(a, b)
        if length <= tolerance:
            continue
        u = ((b[0]-a[0])/length, (b[1]-a[1])/length)
        n = (-u[1], u[0])
        for axis in axes:
            c, d = tuple(axis.dxf.start)[:2], tuple(axis.dxf.end)[:2]
            if any(not math.isfinite(v) for point in (a,b,c,d) for v in point):
                continue
            axis_length = math.dist(c, d)
            if axis_length <= tolerance:
                continue
            if abs((d[0]-c[0])*n[0]+(d[1]-c[1])*n[1]) / axis_length > math.sin(math.radians(.25)):
                continue
            z_values = [float(v.z) for v in (beam.dxf.start,beam.dxf.end,axis.dxf.start,axis.dxf.end)]
            if not all(math.isfinite(z) for z in z_values) or max(z_values)-min(z_values) > math.ulp(max(1.,*(abs(z) for z in z_values)))*16:
                continue
            offsets = [(v[0]-a[0])*n[0]+(v[1]-a[1])*n[1] for v in (c,d)]
            stations = sorted((v[0]-a[0])*u[0]+(v[1]-a[1])*u[1] for v in (c,d))
            if abs(offsets[1]-offsets[0]) > tolerance:
                continue
            width = abs(sum(offsets)/2)
            en_min, en_max = genislik_sinirlari(
                ayar.kiris_en_min, ayar.kiris_en_max, koordinat_buyuklugu((a, c, d)))
            if not en_min <= width <= en_max:
                continue
            lo, hi = max(0., stations[0]), min(length, stations[1])
            # The full selected beam boundary must be explained, not just a
            # short accidental overlap with an unrelated grid segment.
            if lo > tolerance or length-hi > tolerance or hi-lo <= width:
                continue
            offset = sum(offsets)/4
            p = (a[0]+u[0]*lo+n[0]*offset, a[1]+u[1]*lo+n[1]*offset)
            q = (a[0]+u[0]*hi+n[0]*offset, a[1]+u[1]*hi+n[1]*offset)
            if not all(region[0] <= v[0] <= region[2] and region[1] <= v[1] <= region[3] for v in (p,q)):
                continue
            # Probe along the corridor by the existing physical endpoint
            # tolerance only. A bounding rectangle alone is never a contact.
            contacts = _tasiyici_kontur_temas_kaniti(p, q, carriers, handle_map)
            if not any(x["beam_axis_endpoint"] == "START" for x in contacts):
                probe = (p[0]-u[0]*tolerance, p[1]-u[1]*tolerance)
                contacts += [x for x in _tasiyici_kontur_temas_kaniti(probe,q,carriers,handle_map)
                             if x["beam_axis_endpoint"] == "START"]
            if not any(x["beam_axis_endpoint"] == "END" for x in contacts):
                probe = (q[0]+u[0]*tolerance, q[1]+u[1]*tolerance)
                contacts += [x for x in _tasiyici_kontur_temas_kaniti(p,probe,carriers,handle_map)
                             if x["beam_axis_endpoint"] == "END"]
            for contact in contacts:
                endpoint = p if contact["beam_axis_endpoint"] == "START" else q
                contact["axis_endpoint_wcs_raw"] = endpoint
                contact["probe_displacement_raw"] = math.dist(endpoint, contact["endpoint_wcs_raw"])
                contact["contact_uses_existing_endpoint_tolerance"] = contact["probe_displacement_raw"] > 0
            start = {tuple(x["carrier_source_handles"]) for x in contacts if x["beam_axis_endpoint"] == "START" and x["carrier_source_handles"]}
            end = {tuple(x["carrier_source_handles"]) for x in contacts if x["beam_axis_endpoint"] == "END" and x["carrier_source_handles"]}
            if not any(s != e for s in start for e in end):
                continue
            candidate = {"geometri": (p,q), "kaynak_handle": [str(handles[0]),resolve.source_handle(axis)],
                         "analiz_handle": list(old.get("analiz_handle",())),
                         "kaynak_handle_guveni": "DOGRULANDI", "guven": "GEOMETRIK",
                         "ortak_aks_siniri": {"aks_handle": resolve.source_handle(axis),
                             "aks_katmanlari": sorted(axis_layers), "aks_kaynak_rolu_korundu": True,
                             "aks_cizgi_tipi": axis.dxf.get("linetype", "BYLAYER"),
                             "aks_wcs": [tuple(axis.dxf.start),tuple(axis.dxf.end)],
                             "iki_tasiyici_kontur_temasi": True, "kontur_temaslari": contacts,
                             "uc_toleransi_ham": tolerance, "genislik_ham": width},
                         "kanitlar": {"kaynak_etiket":{}, "uc_destegi":{"kontur_temas_adaylari":contacts}}}
            proposals.append((old,candidate))
    candidates = [{**c, "kanitlar": {
        "kaynak_etiket": {}, "uc_destegi": {"kontur_temas_adaylari":
            _tasiyici_kontur_temas_kaniti(*c["geometri"], carriers, handle_map)}
    }} for c in reliable] + [c for _,c in proposals]
    if not proposals:
        return []
    _kaynak_etiket_eslesmeleri(candidates, source_doc, set(beam_layers), region,
                             analysis_unit=ayar.birim, olcek_modeli=scale,
                             geometric_tolerance=tolerance, analysis_doc=analysis_doc)
    accepted = []
    for old,candidate in proposals:
        label = candidate["kanitlar"]["kaynak_etiket"]
        if label.get("durum") != "KAYNAKTA_ESLESTI":
            continue
        text = {"metin": label["metin"], "kesit_notu": _etiket_olculeri(label["metin"]),
                "kesit_notu_yazim_sirasi": _etiket_olculeri_yazim_sirasi(label["metin"])}
        section = _etiket_boyutu_geometriyle_uyusuyor(text, candidate["ortak_aks_siniri"]["genislik_ham"], scale)
        if not any(d["dimension_index"] == 0 and d["matches_at_written_precision"]
                   for d in section.get("dimensions", ())):
            continue
        if sum(other is old for other,_ in proposals) != 1:
            continue
        accepted.append((old,candidate))
    return accepted


def kirisleri_isle(
    doc,
    msp,
    katmanlar,
    merkezler,
    ayar,
    duzelt=True,
    eksen_uret=True,
    perde_katmanlari=None,
    kaynak_doc=None,
    analiz_bolgesi=None,
    iptal_kontrol=None,
    tasiyici_geometrileri=None,
    tasiyici_handle_eslemesi=None,
    aks_katmanlari=None,
) -> KirisAnalizSonucu:
    def check_cancel():
        if iptal_kontrol is not None and iptal_kontrol():
            raise AnalizIptalEdildi(_m("Kiriş analizi kullanıcı tarafından iptal edildi"))

    sonuc = KirisAnalizSonucu()
    tol_uc = ayar.tol_uc
    # ``tol_uc`` is already a raw-WCS length derived by Ayar from the central
    # OlcekModeli. Keep duplicate-line suppression in that same physical-scale
    # contract; a raw-unit floor made small-scale drawings lose distinct beam
    # boundaries.
    tol_cakisma = tol_uc * 0.1
    if not math.isfinite(tol_cakisma) or tol_cakisma <= 0:
        raise ValueError(_m("Kiriş çakışma toleransı sonlu ve pozitif olmalıdır"))

    merkez_boyut = max(tol_uc, 1e-3)
    merkez_izgara = _izgara_kur(merkezler, merkez_boyut) if merkezler else {}

    def yakala(p):
        if not merkez_izgara:
            return p
        m = _en_yakin_nokta(p, merkez_izgara, merkez_boyut, tol_uc)
        return m if m is not None else p

    # A broad-phase grid only; derive its cell size from the same raw length.
    cizgi_boyut = tol_cakisma * 4.0
    gorulen_izgara = {}
    cizgiler = []
    cizgi_handle = []
    cizgi_analiz_handle = []
    cizgi_katmanlari = []
    destek_cizgileri = []
    source_mapping = getattr(doc, '_bolge_kaynak_handle', {})
    isolated = hasattr(doc, '_bolge_kaynak_handle')

    def source_handle(handle):
        if handle in source_mapping:
            return str(source_mapping.get(handle) or '')
        return '' if isolated else handle

    for entity_index, l in enumerate(katmandakiler(msp, "LINE", katmanlar)):
        if entity_index % 128 == 0:
            check_cancel()
        handle = l.dxf.handle if hasattr(l.dxf, "handle") else ""
        raw_start = tuple(float(value) for value in l.dxf.start)
        raw_end = tuple(float(value) for value in l.dxf.end)
        s0 = raw_start[:2]
        e0 = raw_end[:2]

        if not all(math.isfinite(float(c)) for c in (*raw_start, *raw_end)):
            sonuc.bulgular.append(Bulgu(
                "KIRIS_KOORDINAT_GECERSIZ", "UYARI",
                _m("Sonlu olmayan koordinat içeren LINE kiriş analizi dışında bırakıldı."),
                handle=handle,
            ))
            continue

        destek_cizgileri.append((raw_start[:2], raw_end[:2], source_handle(str(handle)), str(l.dxf.layer)))

        raw_length = math.dist(s0, e0)
        if s0 == e0:
            if raw_start == raw_end:
                if duzelt:
                    msp.delete_entity(l)
                sonuc.sifir_boy_silinen_sayisi += 1
                sonuc.bulgular.append(Bulgu(
                    "KIRIS_SIFIR_BOY", "UYARI",
                    _m("WCS başlangıç ve bitiş koordinatları aynı olan sıfır boylu LINE elendi."),
                    konum=s0, handle=handle,
                ))
            else:
                sonuc.bulgular.append(Bulgu(
                    "KIRIS_PLAN_PROJEKSIYONU_SIFIR", "UYARI",
                    _m("XY plan izdüşümü sıfır olan fakat WCS uçları farklı LINE kiriş ekseni olarak işlenmedi; kaynak nesne korundu."),
                    konum=s0, handle=handle,
                ))
            continue

        if 0.0 < raw_length <= tol_uc:
            sonuc.bulgular.append(Bulgu(
                "KIRIS_KISA_CIZGI_BELIRSIZ", "UYARI",
                _mf("LINE uzunluğu ({0:.12g} ham birim) uç yakalama toleransından küçük/eşit; sıfır boy kabul edilmedi ve kaynak çizgi korundu.", raw_length),
                konum=s0, handle=handle,
                detay={"uzunluk_ham": raw_length, "tol_uc_ham": tol_uc},
            ))

        s, e = yakala(s0), yakala(e0)
        s_yakalandi = math.dist(s, s0) > 1e-6
        e_yakalandi = math.dist(e, e0) > 1e-6

        if s_yakalandi or e_yakalandi:
            sonuc.yakalanan_uc_sayisi += 1
            sonuc.bulgular.append(
                Bulgu(
                    "KIRIS_UC_YAKALANDI",
                    "BILGI",
                    _mf("Kiriş ucu kolon merkezine yakalandı (s_fark={0:.2f}, e_fark={1:.2f})", math.dist(s, s0), math.dist(e, e0)),
                    konum=s if s_yakalandi else e,
                    handle=handle,
                )
            )

        if s == e and s0 != e0:
            # Endpoint normalization must not erase a real short source line.
            # Revert only the analysis coordinates and retain it as ambiguous.
            s, e = s0, e0
            sonuc.bulgular.append(Bulgu(
                "KIRIS_UC_YAKALAMA_GEOMETRIYI_COKERTTI", "UYARI",
                _m("Kolon merkezine analitik uç yakalama çizgiyi sıfır uzunluğa indiriyordu; ham XY uçları analizde korundu."),
                konum=s, handle=handle,
                detay={"ham_uzunluk": raw_length},
            ))

        orta = ((s[0] + e[0]) / 2.0, (s[1] + e[1]) / 2.0)
        gx, gy = _hucre(orta, cizgi_boyut)
        cakisik = False
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for ms, me, existing, existing_layer in gorulen_izgara.get((gx + dx, gy + dy), ()):
                    if existing_layer.casefold() != str(l.dxf.layer).casefold():
                        continue
                    d_duz = math.dist(s, ms) + math.dist(e, me)
                    d_ters = math.dist(s, me) + math.dist(e, ms)
                    if min(d_duz, d_ters) <= tol_cakisma * 2:
                        cakisik = True
                        original_handle = source_handle(handle)
                        cizgi_handle[existing].append(original_handle)
                        cizgi_analiz_handle[existing].append(handle)
                        break
                if cakisik:
                    break
            if cakisik:
                break

        if cakisik:
            if duzelt:
                msp.delete_entity(l)
            sonuc.cakisik_silinen_sayisi += 1
            sonuc.bulgular.append(
                Bulgu(
                    "KIRIS_CAKISIK",
                    "BILGI",
                    _m("Çakışık kiriş çizgisi elendi"),
                    konum=s,
                    handle=handle,
                )
            )
            continue

        gorulen_izgara.setdefault((gx, gy), []).append(
            (s, e, len(cizgiler), str(l.dxf.layer))
        )

        aci = cizgi_acisi(s, e)
        yatay_fark = min(abs(aci - 0), abs(aci - 180))
        dusey_fark = abs(aci - 90)
        if yatay_fark > 1.0 and dusey_fark > 1.0:
            sonuc.egik_kiris_sayisi += 1
            sonuc.bulgular.append(
                Bulgu(
                    "KIRIS_EGIK",
                    "BILGI",
                    _mf("Eğik / açılı kiriş çizgisi ({0:.1f}°)", aci),
                    konum=s,
                    handle=handle,
                )
            )

        # The explicit cleanup path may persist snapped XY endpoints in its
        # cleaned output document, but retains each endpoint's original Z and
        # all other entity attributes. Analysis-only calls never mutate source.
        if duzelt and (s_yakalandi or e_yakalandi) and s != e:
            l.dxf.start = (s[0], s[1], raw_start[2])
            l.dxf.end = (e[0], e[1], raw_end[2])

        cizgiler.append((s, e))
        cizgi_handle.append([source_handle(handle)])
        cizgi_analiz_handle.append([handle])
        cizgi_katmanlari.append(str(l.dxf.layer))

    # Open two-vertex LWPOLYLINE/POLYLINE edges are a supported source form.
    # Keep their coordinates and attributes untouched; only the paired-axis
    # analysis uses the resolved WCS segment.
    selected_layers = {str(layer).casefold() for layer in katmanlar or ()}
    for polyline in msp.query("LWPOLYLINE POLYLINE"):
        layer = str(polyline.dxf.get("layer", ""))
        if layer.casefold() not in selected_layers:
            continue
        closed = bool(polyline.closed) if polyline.dxftype() == "LWPOLYLINE" else bool(
            getattr(polyline, "is_closed", False)
        )
        if closed:
            continue
        segment = _acik_iki_nokta_poliline_wcs(polyline)
        if segment is None:
            sonuc.bulgular.append(Bulgu(
                "KIRIS_POLYLINE_GEOMETRI_DESTEKLENMIYOR", "UYARI",
                _m("Seçili kiriş katmanındaki açık polyline iki noktalı, düzlemsel ve düz bir sınır olarak çözülemedi; kaynak geometri korundu."),
                handle=source_handle(str(polyline.dxf.get("handle", ""))),
                detay={"analiz_handle": str(polyline.dxf.get("handle", "")),
                       "entity_turu": polyline.dxftype()},
            ))
            continue
        raw_start, raw_end = segment
        mapped = source_handle(str(polyline.dxf.get("handle", "")))
        destek_cizgileri.append((raw_start, raw_end, mapped, layer))
        start, end = yakala(raw_start), yakala(raw_end)
        if start == end:
            start, end = raw_start, raw_end
            sonuc.bulgular.append(Bulgu(
                "KIRIS_UC_YAKALAMA_GEOMETRIYI_COKERTTI", "UYARI",
                _m("Kolon merkezi yakalama açık polyline sınırını sıfır uzunluğa indirecekti; kaynak WCS uçları analizde korundu."),
                konum=start, handle=source_handle(str(polyline.dxf.get("handle", ""))),
            ))
        midpoint = ((start[0] + end[0]) / 2.0, (start[1] + end[1]) / 2.0)
        gx, gy = _hucre(midpoint, cizgi_boyut)
        handle = str(polyline.dxf.get("handle", ""))
        duplicate = None
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for old_start, old_end, old_index, old_layer in gorulen_izgara.get((gx + dx, gy + dy), ()):
                    if old_layer.casefold() != layer.casefold():
                        continue
                    direct = math.dist(start, old_start) + math.dist(end, old_end)
                    reverse = math.dist(start, old_end) + math.dist(end, old_start)
                    if min(direct, reverse) <= tol_cakisma * 2:
                        duplicate = old_index
                        break
                if duplicate is not None:
                    break
            if duplicate is not None:
                break
        if duplicate is not None:
            if mapped and mapped not in cizgi_handle[duplicate]:
                cizgi_handle[duplicate].append(mapped)
            if handle and handle not in cizgi_analiz_handle[duplicate]:
                cizgi_analiz_handle[duplicate].append(handle)
            continue
        angle = cizgi_acisi(start, end)
        if min(abs(angle), abs(angle - 180.0), abs(angle - 90.0)) > 1.0:
            sonuc.egik_kiris_sayisi += 1
        line_index = len(cizgiler)
        cizgiler.append((start, end))
        cizgi_handle.append([mapped])
        cizgi_analiz_handle.append([handle])
        cizgi_katmanlari.append(layer)
        gorulen_izgara.setdefault((gx, gy), []).append((start, end, line_index, layer))

    # --- Kapalı 4 Köşeli LWPOLYLINE Kirişler ---
    poly_eksenler = []
    poly_handle = []
    poly_analiz_handle = []
    poly_geometrileri = []
    for pl in msp.query("LWPOLYLINE POLYLINE"):
        if str(pl.dxf.get("layer", "")).casefold() not in selected_layers:
            continue
        if pl.dxftype() == "POLYLINE" and not pl.is_2d_polyline:
            sonuc.bulgular.append(Bulgu(
                "KIRIS_POLYLINE_GEOMETRI_DESTEKLENMIYOR", "UYARI",
                _m("3D POLYLINE kiriş sınırı bu analizde güvenle ölçülmedi; kaynak geometri korundu."),
                handle=source_handle(str(pl.dxf.get("handle", ""))),
                detay={"analiz_handle": str(pl.dxf.get("handle", "")), "entity_turu": "POLYLINE"},
            ))
            continue
        geometry = _kapali_dikdortgen_poliline_ekseni(pl)
        if geometry is None:
            # Retain a traceable warning for four-or-more point outlines that
            # resemble a beam-width envelope but fail the closed-rectangle
            # check; do not turn their bbox into a beam axis or section.
            try:
                raw = (
                    [(float(point[0]), float(point[1])) for point in pl.get_points("xy")]
                    if pl.dxftype() == "LWPOLYLINE" else
                    [(float(vertex.dxf.location.x), float(vertex.dxf.location.y)) for vertex in pl.vertices]
                )
                if len(raw) >= 4 and all(math.isfinite(value) for point in raw for value in point):
                    xs, ys = [point[0] for point in raw], [point[1] for point in raw]
                    short = min(max(xs) - min(xs), max(ys) - min(ys))
                    long = max(max(xs) - min(xs), max(ys) - min(ys))
                    en_min, en_max = genislik_sinirlari(
                        ayar.kiris_en_min, ayar.kiris_en_max, koordinat_buyuklugu(raw))
                    if en_min <= short <= en_max and long > short:
                        sonuc.bulgular.append(Bulgu(
                            "KIRIS_POLILINE_GEOMETRI_DESTEKLENMIYOR", "UYARI",
                            _m("Polyline kapalı, düz kenarlı dikdörtgen olarak doğrulanamadı; kiriş adayı üretilmedi."),
                            handle=source_handle(pl.dxf.handle),
                            detay={"analiz_handle": pl.dxf.handle,
                                   "kapali": bool(pl.closed) if pl.dxftype() == "LWPOLYLINE" else bool(pl.is_closed),
                                   "entity_turu": pl.dxftype()},
                        ))
            except (ArithmeticError, TypeError, ValueError, AttributeError, IndexError):
                pass
            continue
        kisa, uzun = geometry["genislik_ham"], geometry["uzunluk_ham"]
        en_min, en_max = genislik_sinirlari(
            ayar.kiris_en_min, ayar.kiris_en_max, koordinat_buyuklugu(geometry["eksen"]))
        if en_min <= kisa <= en_max and uzun > kisa:
            p, q = geometry["eksen"]
            p, q = yakala(p), yakala(q)
            poly_eksenler.append((p, q))
            poly_handle.append(source_handle(pl.dxf.handle))
            poly_analiz_handle.append(pl.dxf.handle)
            poly_geometrileri.append(geometry)

    for hatch in katmandakiler(msp, "HATCH", katmanlar):
        sonuc.bulgular.append(Bulgu(
            "KIRIS_HATCH_TEMSILI_INCELENMEDI", "UYARI",
            _m("Seçili kiriş katmanındaki HATCH sınırı otomatik olarak kiriş kabul edilmedi; çevrim, boşluk ve sınır ilişkisinin insan incelemesi gerekir."),
            handle=source_handle(str(hatch.dxf.get("handle", ""))),
            detay={"analiz_handle": str(hatch.dxf.get("handle", "")),
                   "path_sayisi": len(hatch.paths)},
        ))

    # Region isolation flattens supported top-level block contents and records
    # their provenance. Without that context, do not silently ignore block
    # geometry or guess nested WCS transforms.
    if not isolated:
        def beam_block_sources(name, inherited_layer, chain=(), visited=frozenset()):
            if name in visited:
                return []
            try:
                block = doc.blocks.get(name)
            except (AttributeError, KeyError, TypeError):
                return []
            if block is None:
                # A reference naming a block without a definition has no
                # sources to report. The engine has no finding for an
                # unreadable reference; the sources beside it are still named.
                return []
            visited = visited | {name}
            found = []
            for child in block:
                child_layer = inherited_layer if str(child.dxf.get("layer", "0")).upper() == "0" else str(child.dxf.layer)
                if child.dxftype() == "INSERT":
                    found.extend(beam_block_sources(
                        child.dxf.name, child_layer,
                        (*chain, str(child.dxf.get("handle", ""))), visited,
                    ))
                elif child_layer.casefold() in selected_layers and child.dxftype() in (
                    "LINE", "LWPOLYLINE", "POLYLINE", "HATCH"
                ):
                    found.append({"handle": str(child.dxf.get("handle", "")),
                                  "entity_turu": child.dxftype(), "katman": child_layer,
                                  "insert_zinciri": list(chain)})
            return found

        own_entity_blocks = {}

        def walker_block_sources(insert):
            """The same report read through the shared block walker, or None.

            The walker owns the traversal, layer inheritance, cycle rule and
            source identity. It is used when it has walked every definition
            under the reference; None hands the reference to the direct
            enumeration above, which never needed a transformation:
            * a reference the walker did not open (unusable or unreadable
              transformation, missing definition, oversized array, leaf
              budget): the report still names the sources below it;
            * a chain with unequal scale factors: a bulged outline the walker
              cannot transform there (and cannot split into pieces) would be
              missing from its events;
            * a block holding copies that still name another entity as their
              source: the walker would report that entity's handle.
            """
            if insert.doc is not doc:
                return None
            found, last = [], None
            try:
                for event in _bg.blok_yapraklari(insert, _BLOK_RAPORU):
                    if isinstance(event, _bg.Kap):
                        scales = [abs(float(event.nesne.dxf.get(name, 1.0))) for name in ("xscale", "yscale", "zscale")]
                        if not (scales[0] == scales[1] == scales[2]):
                            return None
                        name = str(event.nesne.dxf.name)
                        if name not in own_entity_blocks:
                            block = doc.blocks.get(name)
                            own_entity_blocks[name] = block is not None and all(
                                getattr(child, "source_of_copy", None) is None for child in block)
                        if (not own_entity_blocks[name]
                                or event.kaynak_handle != str(event.nesne.dxf.get("handle", ""))):
                            return None
                        continue
                    if isinstance(event, _bg.Atlanan):
                        if event.tur == "INSERT":
                            if event.neden != "dongu_veya_derinlik":
                                return None
                            continue
                        if event.nesne is None:
                            return None
                    elif not event.tekduze:
                        return None
                    # one record per source entity: the first cell of every array on the path
                    if any(cell is not None and cell != (1, 1) for cell in event.yerlesim):
                        continue
                    source = getattr(event.nesne, "source_of_copy", None) or event.nesne
                    kind = source.dxftype()
                    key = (event.kaynak_handle, event.zincir)
                    if kind not in _BLOK_RAPORU.turler or key == last:
                        continue
                    last = key
                    if event.katman.casefold() in selected_layers:
                        found.append({"handle": event.kaynak_handle, "entity_turu": kind,
                                      "katman": event.katman, "insert_zinciri": list(event.zincir)})
            except Exception:  # noqa: BLE001 - anything the walker cannot read stays on the direct enumeration
                return None
            return found

        for insert in msp.query("INSERT"):
            contents = walker_block_sources(insert)
            if contents is None:
                contents = beam_block_sources(insert.dxf.name, str(insert.dxf.layer),
                                              (str(insert.dxf.handle),))
            if contents:
                sonuc.bulgular.append(Bulgu(
                    "KIRIS_INSERT_TEMSILI_INCELENMEDI", "UYARI",
                    _m("Seçili kiriş katmanında blok içi kaynak geometri bulundu; bu çağrı yolunda blok dönüşüm zinciri kiriş eşleştirmesine aktarılmadı."),
                    handle=str(insert.dxf.handle),
                    detay={"insert_handle": str(insert.dxf.handle),
                           "kaynak_geometriler": contents},
                ))

    sonuc.cizgiler = cizgiler

    source_beam_labels = []
    source_doc_for_labels = kaynak_doc if kaynak_doc is not None else doc
    try:
        for entity in metin_sorgusu(source_doc_for_labels.modelspace()):
            label_text = _etiket_metni(entity)
            match = _KZ_ETIKETI.search(label_text)
            point = _etiket_konumu(entity)
            if match is None or point is None:
                continue
            number = int(match.group("numara"))
            identity = _kiris_etiket_kimligi(match)
            if entity.dxftype() == "MTEXT":
                height = float(entity.dxf.get("char_height", 0.0) or 0.0)
            else:
                height = float(entity.dxf.get("height", 0.0) or 0.0)
            if (math.isfinite(height) and height >= 0
                    and all(math.isfinite(float(value)) for value in point[:2])):
                section = _etiket_olculeri(label_text)
                section_width_ham = 0.0
                section_dimensions_ham = []
                if section and ayar.olcek_modeli is not None:
                    try:
                        note_unit = _kesit_notu_birimi(label_text)
                        section_width_ham = ayar.olcek_modeli.uzunluk_fizikseldan_hama(
                            section[0], note_unit
                        )
                        section_dimensions_ham = [
                            ayar.olcek_modeli.uzunluk_fizikseldan_hama(value, note_unit)
                            for value in section
                        ]
                    except (ValueError, TypeError, OverflowError):
                        section_width_ham = 0.0
                source_beam_labels.append({
                    # KB/NB labels are retained as local semantic/section
                    # evidence, but their numbering family is not assumed to
                    # identify beam-boundary continuation. Keeping them out
                    # of the fragment-merge identity graph prevents a family
                    # prefix from changing which source rails are paired.
                    "identity": identity if match.group("aile").upper() in {"K", "KZ"} else "",
                    "label_identity": identity,
                    "handle": str(entity.dxf.get("handle", "")),
                    "layer": str(entity.dxf.get("layer", "")),
                    "wcs": (float(point[0]), float(point[1])),
                    # Middle of the text body: the insertion point is the
                    # baseline; a label written inside a beam strip has its
                    # body, not its baseline, on the strip centre (§38).
                    "wcs_orta": _etiket_govde_ortasi(entity, point, height),
                    "height": height,
                    "section_width_ham": section_width_ham,
                    "section_dimensions_ham": section_dimensions_ham,
                })
    except (AttributeError, TypeError, ValueError, OverflowError):
        # An unreadable annotation must not influence the topology decision.
        source_beam_labels = []

    eksenler, kaynaklar, kalan, eslesen, analiz_kaynaklari = _parcalari_ve_ciftleri_bul(
        cizgiler, cizgi_handle, ayar, merkezler, cizgi_analiz_handle,
        destek_cizgileri=destek_cizgileri,
        cizgi_katmanlari=cizgi_katmanlari,
        iptal_kontrol=iptal_kontrol,
        kaynak_kiris_etiketleri=source_beam_labels,
    )
    # Closed, repeatedly grid-labelled source cycles are drafting symbols,
    # not beam axes. This classification uses source topology and text
    # context, never a short-length or aspect-ratio cutoff. Ambiguous cycles
    # remain in the existing beam candidate path.
    symbol_cycles = _kapali_aks_sembolu_cevrimleri(
        kaynak_doc if kaynak_doc is not None else doc, katmanlar, analiz_bolgesi
    )
    open_symbol_motifs = _tekrarlanan_acik_cizim_sembolleri(
        kaynak_doc if kaynak_doc is not None else doc, katmanlar, analiz_bolgesi,
        merkezler=merkezler, tol_uc=tol_uc,
    )
    symbol_candidates = []
    kept_axes, kept_sources, kept_analysis_sources = [], [], []
    excluded_analysis_handles = set()
    for axis, source_handles, analysis_handles in zip(eksenler, kaynaklar, analiz_kaynaklari):
        evidence = _kaynak_cift_aks_sembolu(
            source_handles, symbol_cycles, axis, merkezler, tol_uc
        )
        if evidence is None:
            kept_axes.append(axis)
            kept_sources.append(source_handles)
            kept_analysis_sources.append(analysis_handles)
            continue
        symbol_candidates.append({
            "geometri": axis,
            "kaynak_handle": source_handles,
            "analiz_handle": analysis_handles,
            "kaynak_handle_guveni": "DOGRULANDI" if all(source_handles) else "BELIRSIZ",
            "guven": "BELIRSIZ",
            "geometri_turu": "KAPALI_AKS_BALONU_CEVRIMI",
            "geometri_noktalari": evidence["cevrim_wcs_noktalari"],
            "kaynak_topoloji_kaniti": evidence,
            "kanitlar": {
                "geometri": {
                    "durum": "KAPALI_AKS_SEMBOLU",
                    "kaynak_handlelar": list(source_handles),
                    "gerekce": _m("Kaynak LINE çifti tekrarlanan aks etiketi taşıyan kapalı sembol çevriminin parçası; kiriş sınıflandırılmadı."),
                },
                "kaynak_etiket": {
                    "durum": "UYGULANMAZ_SEMBOL_CEVRIMI",
                    "gerekce": _m("Aks etiketi kiriş etiketi olarak kullanılmadı."),
                    "ikinci_asama": {"durum": "UYGULANMAZ_SEMBOL_CEVRIMI", "oneriler": []},
                },
                "kesit_notu": {"durum": "UYGULANMAZ", "gerekce": _m("Kiriş adayı olarak sınıflandırılmadı.")},
                "fiziksel_kiris_dogrulandi": False,
            },
        })
        excluded_analysis_handles.update(str(handle) for handle in analysis_handles if handle)
    eksenler, kaynaklar, analiz_kaynaklari = kept_axes, kept_sources, kept_analysis_sources
    eslesen = max(0, eslesen - len(excluded_analysis_handles))
    tum_eksenler = eksenler + poly_eksenler
    sonuc.eslesen_cizgi_sayisi = eslesen

    if duzelt:
        uretilenleri_temizle(msp, etiket=ISARET_KIRIS_EKSEN)
        appid_tanimla(doc)

    if duzelt and EKSEN_KATMAN not in doc.layers:
        doc.layers.add(EKSEN_KATMAN, color=2)

    nihai = []
    emitted_axes_by_source = {}
    for index, (p, q) in enumerate(tum_eksenler):
        axis_valid = False
        try:
            raw = (float(p[0]), float(p[1]), float(q[0]), float(q[1]))
            axis_valid = all(math.isfinite(value) for value in raw)
            if axis_valid:
                axis_length = math.hypot(q[0] - p[0], q[1] - p[1])
                numeric_floor = math.ulp(
                    max(axis_length, *(abs(value) for value in raw))
                ) * 8
                # A derived centerline shorter than the existing WCS endpoint
                # snap tolerance is not a resolved beam axis. Keep its source
                # lines as an ambiguous candidate, but do not draw/report it
                # as GEOMETRIC. This also rejects near-zero CAD float slivers.
                axis_valid = (math.isfinite(axis_length)
                              and axis_length > max(numeric_floor, tol_uc))
        except (TypeError, ValueError, IndexError, OverflowError):
            axis_valid = False
        if index < len(kaynaklar):
            extended = eksen_uzat(p, q, merkezler, ayar.yuz_max, ayar.tol_eksen, ayar.tol_uc) if axis_valid else None
            if extended is None:
                axis_valid = False
            else:
                p, q = extended
        emitted_line = None
        if eksen_uret and duzelt and axis_valid:
            line = msp.add_line(p, q, dxfattribs={"layer": EKSEN_KATMAN})
            isaretle(line, ISARET_KIRIS_EKSEN)
            emitted_line = line
        if axis_valid:
            nihai.append((p, q))
        beam_sources = kaynaklar[index] if index < len(kaynaklar) else [poly_handle[index-len(kaynaklar)]]
        beam_analysis = analiz_kaynaklari[index] if index < len(analiz_kaynaklari) else [poly_analiz_handle[index-len(kaynaklar)]]
        if axis_valid and index < len(kaynaklar):
            source_key = tuple(sorted(str(handle) for handle in beam_sources if handle))
            if source_key:
                emitted_axes_by_source[source_key] = (
                    emitted_line, (tuple(p[:2]), tuple(q[:2]))
                )
        source_ok = bool(beam_sources) and all(bool(h) for h in beam_sources)
        open_motif = open_symbol_motifs.get(tuple(sorted(str(handle) for handle in beam_sources if handle)))
        aday = {'geometri': (p, q), 'kaynak_handle': beam_sources,
                'analiz_handle': beam_analysis,
                'kaynak_handle_guveni': 'DOGRULANDI' if source_ok else 'BELIRSIZ',
                'guven': 'GEOMETRIK' if axis_valid and index < len(kaynaklar) and open_motif is None else 'BELIRSIZ'}
        if not axis_valid:
            aday['siniflandirma_belirsizlik_gerekcesi'] = _m('Eksen sonlu ve sıfırdan ayrılabilir bir uzunlukta doğrulanamadı.')
        if open_motif is not None:
            aday.update({
                'geometri_turu': 'TEKRAR_EDEN_ACIK_CEVRIM_ADAYI',
                'kaynak_topoloji_kaniti': open_motif,
                'siniflandirma_belirsizlik_gerekcesi': open_motif['gerekce'],
            })
        if index >= len(kaynaklar):
            geometry = poly_geometrileri[index-len(kaynaklar)]
            aday.update({
                'geometri_turu': 'KAPALI_DIKDORTGEN_POLILINE',
                'geometri_guveni': 'GEOMETRIK_DIKDORTGEN',
                'fiziksel_tur': 'BELIRSIZ',
                'olcu_birimi': 'HAM_CAD_BIRIMI',
                'kesit_olculeri_ham': [geometry['genislik_ham'], geometry['uzunluk_ham']],
                'donus_acisi_derece': geometry['donus_acisi_derece'],
                'geometri_noktalari': geometry['geometri_noktalari'],
            })
        (sonuc.guvenilir_adaylar if aday['guven'] == 'GEOMETRIK' else sonuc.belirsiz_adaylar).append(aday)
        if open_motif is not None:
            sonuc.bulgular.append(Bulgu(
                'KIRIS_TEKRAR_EDEN_ACIK_CEVRIM_BELIRSIZ', 'UYARI',
                _m('Tekrarlanan açık kaynak çizim topolojisi nedeniyle aday kesin geometrik kiriş olarak sunulmadı; geometri ve handlelar korundu.'),
                konum=p, handle=beam_sources[0] if beam_sources else '',
                detay={'kaynak_handleleri': beam_sources, 'topoloji_kaniti': open_motif},
            ))
        if not source_ok:
            sonuc.bulgular.append(Bulgu('KAYNAK_HANDLE_BELIRSIZ', 'UYARI', _m('Kiriş adayı kaynak handle ile güvenilir biçimde eşleştirilemedi.'), konum=p, detay={'analiz_handle':beam_analysis}))
        if not axis_valid:
            sonuc.bulgular.append(Bulgu('KIRIS_EKSEN_GEOMETRISI_GECERSIZ', 'UYARI', _m('Geçersiz veya sayısal olarak ayırt edilemeyen eksen güvenilir geometri olarak raporlanmadı.'), konum=p, handle=beam_sources[0] if beam_sources else '', detay={'kaynak_handleleri': beam_sources, 'analiz_handleleri': beam_analysis}))
        if index >= len(kaynaklar):
            sonuc.bulgular.append(Bulgu('KIRIS_POLIGON_BELIRSIZ', 'UYARI', _m('Poligonun kiriş olduğu doğrulanamadı; aday olarak korundu.'), konum=p, handle=poly_handle[index-len(kaynaklar)]))

    sonuc.eksenler = nihai
    tek = [(p,q) for p,q,_ in kalan]
    sonuc.tek_cizgiler = tek
    sonuc.nihai_kirisler = nihai + tek
    for p,q,indices in kalan:
        hs = [h for i in indices for h in cizgi_handle[i]]
        ahs = [h for i in indices for h in cizgi_analiz_handle[i]]
        source_ok = bool(hs) and all(bool(h) for h in hs)
        sonuc.belirsiz_adaylar.append({'geometri': (p,q), 'kaynak_handle': hs,
                                       'analiz_handle':ahs,
                                       'kaynak_handle_guveni':'DOGRULANDI' if source_ok else 'BELIRSIZ',
                                       'guven': 'BELIRSIZ'})
        if not source_ok:
            sonuc.bulgular.append(Bulgu('KAYNAK_HANDLE_BELIRSIZ', 'UYARI', _m('Kiriş adayı kaynak handle ile güvenilir biçimde eşleştirilemedi.'), konum=p, detay={'analiz_handle':ahs}))
        sonuc.bulgular.append(Bulgu('KIRIS_TEK_CIZGI_BELIRSIZ', 'UYARI', _m('Tek çizginin kiriş olduğu doğrulanamadı; aday olarak korundu.'), konum=p, handle=hs[0] if hs else '', detay={'kaynak_handle': hs}))

    sonuc.aks_sembolleri.extend(symbol_candidates)
    for candidate in symbol_candidates:
        sonuc.bulgular.append(Bulgu(
            "KIRIS_KAPALI_AKS_SEMBOLU",
            "BILGI",
            _m("Kaynak LINE çifti etiketli kapalı aks-balonu çevriminin parçası; kiriş adayı olarak sunulmadı."),
            konum=candidate["geometri"][0],
            handle=(candidate.get("kaynak_handle") or [""])[0],
            detay={"kaynak_handleleri": candidate.get("kaynak_handle", []),
                   "cevrim_handleleri": candidate["kaynak_topoloji_kaniti"]["kaynak_handlelar"],
                   "aks_etiketi_handle": candidate["kaynak_topoloji_kaniti"]["aks_etiketi_handle"]},
        ))

    # Kolon / perde dışı uç kontrolü (O(1) uzamsal ızgara ile)
    perde_seg = _perde_segmentleri(msp, perde_katmanlari)
    kolon_disi = 0
    if merkez_izgara or perde_seg:
        for p, q in sonuc.nihai_kirisler:
            for n in (p, q):
                kolonda = bool(merkez_izgara) and _en_yakin_nokta(n, merkez_izgara, merkez_boyut, 1e-6) is not None
                perdede = any(_nokta_dogru_parcasi_mesafe(n, a, b) <= tol_uc for a, b in perde_seg)
                if not kolonda and not perdede:
                    kolon_disi += 1
    sonuc.kolon_disi_uc_sayisi = kolon_disi

    # A shared source-axis boundary requires joint source-label and carrier
    # evidence before entering the common evidence/context pipeline.
    shared_candidates = _ortak_aks_siniri_adaylari(
        sonuc.belirsiz_adaylar, sonuc.guvenilir_adaylar,
        kaynak_doc if kaynak_doc is not None else doc, katmanlar, aks_katmanlari,
        analiz_bolgesi, ayar, tasiyici_geometrileri, tasiyici_handle_eslemesi,
        analysis_doc=doc,
    )
    for old, candidate in shared_candidates:
        sonuc.belirsiz_adaylar.remove(old)
        sonuc.guvenilir_adaylar.append(candidate)
        sonuc.bulgular = [b for b in sonuc.bulgular if not (
            b.kod == "KIRIS_TEK_CIZGI_BELIRSIZ" and b.handle in old["kaynak_handle"])]
        sonuc.eslesen_cizgi_sayisi += 1
        p, q = candidate["geometri"]
        sonuc.tek_cizgiler = [axis for axis in sonuc.tek_cizgiler if axis != old["geometri"]]
        sonuc.eksenler.append((p, q))
        line = None
        if duzelt and eksen_uret:
            line = msp.add_line(p, q, dxfattribs={"layer": EKSEN_KATMAN})
            isaretle(line, ISARET_KIRIS_EKSEN)
        emitted_axes_by_source[tuple(sorted(candidate["kaynak_handle"]))] = (line, (p, q))
    if shared_candidates:
        sonuc.nihai_kirisler = sonuc.eksenler + sonuc.tek_cizgiler
    adaylar = sonuc.guvenilir_adaylar + sonuc.belirsiz_adaylar
    for candidate in adaylar:
        p, q = candidate["geometri"]
        topology = candidate.get('kaynak_topoloji_kaniti')
        candidate["kanitlar"] = {
            "geometri": {
                "durum": ("KAPALI_AKS_SEMBOLU" if candidate.get("geometri_turu") == "KAPALI_AKS_BALONU_CEVRIMI"
                          else "TEKRAR_EDEN_ACIK_CEVRIM_TOPOLOJISI" if topology
                          else "GEOMETRIK_CIFT" if candidate.get("guven") == "GEOMETRIK" else "BELIRSIZ"),
                "kaynak_handlelar": list(candidate.get("kaynak_handle", [])),
                "gerekce": (
                    _m("Tekil LINE çifti tekrarlanan aks etiketi taşıyan kapalı sembol çevriminin kenarlarıdır; kiriş sınıflandırılmadı.")
                    if candidate.get("geometri_turu") == "KAPALI_AKS_BALONU_CEVRIMI" else
                    topology.get('gerekce', '') if topology else
                    _m("Mevcut paralellik, genişlik ve örtüşme eşleştirmesi; fiziksel kiriş doğrulaması değildir.")
                    if candidate.get("guven") == "GEOMETRIK" else
                    _m("Mevcut geometri tek başına çift sınır kanıtı sağlamadı.")
                ),
            },
            "kaynak_etiket": {"durum": "UYGULANMAZ_SEMBOL_CEVRIMI" if candidate.get("geometri_turu") == "KAPALI_AKS_BALONU_CEVRIMI" else "BELIRSIZ",
                               "gerekce": _m("Kaynak çevrim içindeki tekrar eden aks etiketi beam etiketi olarak kullanılmadı.") if candidate.get("geometri_turu") == "KAPALI_AKS_BALONU_CEVRIMI" else _m("Seçili analiz bağlamında tekil kaynak KZ etiketi eşleşmesi doğrulanamadı; INSERT içi metinler eşleştirilmedi.")},
            "kesit_notu": {"durum": "UYGULANMAZ" if candidate.get("geometri_turu") == "KAPALI_AKS_BALONU_CEVRIMI" else "KONTROL_EDILEMEDI",
                           "gerekce": _m("Kiriş adayı olarak sınıflandırılmadı.") if candidate.get("geometri_turu") == "KAPALI_AKS_BALONU_CEVRIMI" else _m("Tekil kaynak KZ etiketi ilişkisi kurulmadığı için kesit notu geometrik genişlikle karşılaştırılmadı.")},
            "uc_destegi": {
                **_uc_destegi_kaniti(p, q, merkezler),
                "kontur_temas_adaylari": _tasiyici_kontur_temas_kaniti(
                    p, q, tasiyici_geometrileri, tasiyici_handle_eslemesi
                ),
                "kontur_temas_semantigi": (
                    _m("Kaynak kapalı düşey kontur üzerindeki uç teması geometrik gözlemdir; "
                    "fiziksel mesnet veya taşıyıcı sistem uygunluğu doğrulamaz.")
                ),
            },
            "fiziksel_kiris_dogrulandi": False,
        }
    _kaynak_etiket_eslesmeleri(
        adaylar,
        kaynak_doc if kaynak_doc is not None else doc,
        set(katmanlar or []),
        analiz_bolgesi,
        analysis_unit=ayar.birim,
        olcek_modeli=getattr(ayar, "olcek_modeli", None),
        geometric_tolerance=max(tol_uc, 1e-12),
        analysis_doc=doc,
    )
    _baglamsal_kiris_siniflandir(
        msp, sonuc.guvenilir_adaylar, sonuc.belirsiz_adaylar,
        katmanlar, max(tol_uc, 1e-12), source_handle,
        olcek_modeli=getattr(ayar, "olcek_modeli", None),
        support_centers=merkezler,
        kaynak_doc=kaynak_doc,
        en_buyuk_eleman_genisligi=ayar.kiris_en_max,
    )

    # Contextual classification runs after geometric axes are drawn. Reconcile
    # the final confidence classes with both report lists and generated
    # overlays so an ambiguous corridor is not left visible as a confident
    # beam axis. Only entities created and tagged during this invocation are
    # eligible for removal; source geometry is untouched.
    all_candidates = []
    seen_candidate_ids = set()
    for candidate in sonuc.guvenilir_adaylar + sonuc.belirsiz_adaylar:
        if id(candidate) not in seen_candidate_ids:
            all_candidates.append(candidate)
            seen_candidate_ids.add(id(candidate))
    sonuc.guvenilir_adaylar = [
        candidate for candidate in all_candidates if candidate.get("guven") == "GEOMETRIK"
    ]
    sonuc.belirsiz_adaylar = [
        candidate for candidate in all_candidates if candidate.get("guven") != "GEOMETRIK"
    ]
    demoted_axis_geometry = []
    for candidate in sonuc.belirsiz_adaylar:
        source_key = tuple(sorted(str(handle) for handle in candidate.get("kaynak_handle", []) if handle))
        emitted = emitted_axes_by_source.get(source_key)
        if emitted is None:
            continue
        entity, axis_geometry = emitted
        if duzelt and entity is not None:
            try:
                msp.delete_entity(entity)
            except (AttributeError, KeyError, ValueError):
                pass
        demoted_axis_geometry.append(axis_geometry)

    if demoted_axis_geometry:
        def is_demoted_axis(axis):
            a, b = tuple(axis[0][:2]), tuple(axis[1][:2])
            return any(
                (a == old_a and b == old_b) or (a == old_b and b == old_a)
                for old_a, old_b in demoted_axis_geometry
            )
        sonuc.eksenler = [axis for axis in sonuc.eksenler if not is_demoted_axis(axis)]
        sonuc.nihai_kirisler = sonuc.eksenler + sonuc.tek_cizgiler

    if kolon_disi > 0:
        sonuc.bulgular.append(
            Bulgu(
                "KIRIS_KOLON_DISI_UC",
                "BILGI",
                _mf("{0} kiriş ucu kolon merkezine bağlanmadı", kolon_disi),
            )
        )

    return sonuc
