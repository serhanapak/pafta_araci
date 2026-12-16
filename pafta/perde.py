import bisect
import math
import re
from collections import Counter
from dataclasses import dataclass, field

from ezdxf.math import Matrix44

from pafta.hata import Bulgu
from pafta.isaret import (
    appid_tanimla,
    isaretle,
    isaretli_mi,
    uretilenleri_temizle,
    ISARET_PERDE_EKSEN,
)
from pafta.kolon import _Dortgen, _hatch_kolon_olculeri
from pafta.kolon import _iz_gorunmez, _iz_handleleri, _iz_hedef_kaynaklari
from pafta import iz as _iz
from pafta.geometri import (
    esik_altinda,
    basit_poligon_ozellikleri,
    genislik_sinirlari,
    dikdortgen_kenar_olculeri,
    dikdortgen_koselerini_normalize_et,
    ortogonal_poligon_ozellikleri,
    kutularin_birlesim_alani,
    DIKDORTGEN_BAGIL_TOLERANSI,
)
from pafta.ortak import katmandakiler, merkez
from pafta.dil import _m, _mf
from pafta.yonetmelik import aktif, perde_oran_ifadesi, perde_oran_alti_ifadesi
from pafta.donusum import referans_gecerli as _referans_gecerli
from pafta import blok_gezgini as _bg
from pafta.hata import KRITIK_HATALAR as _KRITIK_HATALAR

PERDE_EKSEN_KATMAN = "PERDE_EKSEN"

# Opt-in algorithm trace (pafta.iz). Stage names of this engine, in the order
# ``perdeleri_isle`` runs them:
#   kaynak            the targeted handle as found in the drawing (layer, selected?, type)
#   modelspace        a model-space LINE/LWPOLYLINE/POLYLINE/HATCH on a selected wall layer
#   blok_secimi       a reference with no definition, or nothing on a selected layer
#   blok_donusum      transform validity of the reference (pafta.donusum)
#   blok_kirpma       XCLIP on the reference (the whole reference is not read)
#   blok_okuma_yolu   one placement read from the shared walker or from ezdxf's expansion
#   blok_cocuk        one child of a placement: effective layer, type, nested reference
#   aday              representation, verified rectangle, measured ratio and class
#   cakisma           the same boundary already kept (same source child / other representation)
#   acik_cizgi_cifti  two open LINE faces paired into one wall, and the label that supports it
#   sonuc             final inclusion, axis, thickness/ratio findings
#   ortak_katman      shared column/wall layer pass (geometric candidates; rectangles under
#                     the wall ratio are left to the column engine)
# Recording only reads values already computed; it never changes a decision.
_MOTOR = "perde"


def _iz_kaydet(iz_, asama, karar, handles=(), noktalar=(), **alanlar):
    if iz_.ilgili(_MOTOR, handles, noktalar):
        iz_.kaydet(_MOTOR, asama, karar, handles=handles, noktalar=noktalar, **alanlar)


def _iz_oran_esigi():
    """Threshold of the wall ratio test of the active code, as the engine applies it (read only)."""
    profil = aktif()
    return {"perde_orani": profil.perde_orani, "esik_dahil": profil.perde_esik_dahil,
            "bant": PERDE_ORAN_BELIRSIZLIK_BANDI}


def _iz_kaynak(entity):
    source = getattr(entity, "source_of_copy", None) or entity
    try:
        return str(source.dxf.get("handle", "") or "")
    except AttributeError:
        return ""
# TBDY 2018 7.6.1.2: perde, uzun kenarının kalınlığa oranı "en az altı" olan
# düşey elemandır (EN 1998-1 profili için bkz. pafta/yonetmelik.py). 6.0 ±0.001 bandındaki ölçülen oran (ör. 25/150 çizimi, DWG
# köşe yuvarlaması ≤2e-4 ile) tam 6 sayılır ve perde adayıdır (kullanıcı
# kararı 2026-12-07; önceden SINIRDA_BELIRSIZ olarak insana bırakılıyordu).
PERDE_ORAN_BELIRSIZLIK_BANDI = 0.001
def tam_alti_gerekcesi():
    """Reason text for the exact-6 band, in the engine language of the call."""
    return _m("ölçülen oran 6.0 ±0.001: tam 6 kabul edildi (TBDY 2018 7.6.1.2 \"en az altı\")")


def perde_orani_tam_alti(kisa, uzun):
    """True when the ratio is within the band around an inclusive threshold.

    Only a code whose wall definition includes its threshold ("en az altı",
    TBDY 2018 7.6.1.2) has such a case; for EN 1998-1 ("greater than 4") a
    ratio of exactly 4 is not a wall, so this is always False there.
    """
    profil = aktif()
    if not profil.perde_esik_dahil:
        return False
    if not all(math.isfinite(v) and v > 0 for v in (kisa, uzun)):
        return False
    ratio = uzun / kisa
    esik = profil.perde_orani
    # Compare against the same computed endpoints used by callers/tests so
    # decimal endpoint values are included consistently despite binary floats.
    return (esik - PERDE_ORAN_BELIRSIZLIK_BANDI) <= ratio <= (esik + PERDE_ORAN_BELIRSIZLIK_BANDI)


def perde_orani_sinifla(kisa, uzun):
    """Geometric wall candidate by the active code's wall definition.

    TBDY 2018: ratio at least 6 (the band around 6 counts as exactly 6).
    EN 1998-1: ratio greater than 4 (the band around 4 counts as exactly 4,
    which is not a wall). Returns ``"PERDE_ADAYI"`` or ``None``; never a
    regulatory verdict.
    """
    if not all(math.isfinite(v) and v > 0 for v in (kisa, uzun)):
        return None
    ratio = uzun / kisa
    if not math.isfinite(ratio):
        return None
    profil = aktif()
    if profil.perde_esik_dahil:
        aday = ratio >= profil.perde_orani - PERDE_ORAN_BELIRSIZLIK_BANDI
    else:
        aday = ratio > profil.perde_orani + PERDE_ORAN_BELIRSIZLIK_BANDI
    return "PERDE_ADAYI" if aday else None


def perde_orani_esik_altinda(oran):
    """True when a measured ratio is not a wall candidate under the active code.

    TBDY keeps its historical comparison ``oran < 6.0`` (the band around 6 is
    resolved earlier by ``perde_orani_tam_alti``).
    """
    profil = aktif()
    if profil.perde_esik_dahil:
        return oran < profil.perde_orani
    return oran <= profil.perde_orani + PERDE_ORAN_BELIRSIZLIK_BANDI


# The rectangle rule in ``kat._dikey_siniflandir`` leaves a section this slender or more open
# between column and wall; an arm is read the same way.
KOL_UZUN_ORANI = 3.0
# Geometric classification limit, approved by the owner on 2026-12-15 (not a code or
# regulation value): an outline is a wall CANDIDATE when the arms that certainly satisfy the
# wall ratio cover MORE than this share of its area, i.e. when wall arms make up most of the
# section. On the measured sheets the share is either 0 or at least 0.75, so every limit in
# (0, 0.75) gives the same classes; the value is not fitted to them (OPUS_BETA3_MOTOR_RAPORU.md).
KOLLU_PERDE_ALAN_PAYI = 0.5


def kollu_kesit_sinifla(olcum):
    """Class candidate of a measured straight outline from its arms (``kat._kollu_kesit_degerlendir``).

    ``olcum`` is the result of ``geometri.ortogonal_kollar``: the maximal rectangles of the
    outline (one for a rectangle within the stated deviation, two for an L or a T, three for
    a U) and the largest distance ``sapma`` a vertex was moved. An arm dimension is certain
    to within ``2 * sapma``; every comparison below is made at the end of that interval
    which speaks AGAINST the class being given, so the deviation can only withhold a class.

    * ``PERDE_ADAYI``: the arms that satisfy the active code's wall ratio (TBDY 2018 7.6.1.2,
      EN 1998-1 5.1.2, through ``perde_orani_sinifla``) cover more than half of the section.
      A slender fin on a compact body does not make the body a wall; a wall with a return,
      a core with three wall arms or a web between two end thickenings does.
    * ``KOLON``: no arm, and not the outline's own extent, can reach ``KOL_UZUN_ORANI``.
    * ``BELIRSIZ`` otherwise, as for a long rectangle.

    Returns ``(sinif, kod, kanit)``; ``kod`` names the reason without wording it, ``kanit``
    carries the measured arms in raw units. Never a regulatory verdict.
    """
    kollar, kutular = olcum["kollar"], olcum["kutular"]
    pay = 2.0 * float(olcum["sapma"])
    kanit = {"kollar": [], "sapma": float(olcum["sapma"]), "olcu_birimi": "HAM_CAD_BIRIMI",
             "perde_kolu_alan_payi": 0.0}
    if any(not (kalinlik - pay > 0.0) for kalinlik, _ in kollar):
        return "BELIRSIZ", "KOL_OLCUSU_SAPMANIN_ALTINDA", kanit
    perde_kutulari, acik = [], False
    for (kalinlik, uzunluk), kutu in zip(kollar, kutular):
        kesin = perde_orani_sinifla(kalinlik + pay, uzunluk - pay) == "PERDE_ADAYI"
        olasi = perde_orani_sinifla(kalinlik - pay, uzunluk + pay) == "PERDE_ADAYI"
        uzun = (uzunluk + pay) / (kalinlik - pay) >= KOL_UZUN_ORANI
        if kesin:
            perde_kutulari.append(kutu)
        acik = acik or olasi or uzun
        kanit["kollar"].append({"kalinlik": kalinlik, "uzunluk": uzunluk, "oran": uzunluk / kalinlik,
                                "perde_kolu": kesin})
    alan = float(olcum["alan"])
    if perde_kutulari and alan > 0.0:
        kanit["perde_kolu_alan_payi"] = kutularin_birlesim_alani(perde_kutulari) / alan
    if kanit["perde_kolu_alan_payi"] > KOLLU_PERDE_ALAN_PAYI:
        return "PERDE_ADAYI", "KOLLU_KESIT_PERDE_KOLU", kanit
    kisa, uzun_kenar = olcum["kutu"]
    if not acik and kisa - pay > 0.0 and (uzun_kenar + pay) / (kisa - pay) < KOL_UZUN_ORANI:
        return "KOLON", "KOLLU_KESIT_KOLLAR_KISA", kanit
    return "BELIRSIZ", "KOLLU_KESIT_EK_KANIT_GEREKLI", kanit


@dataclass
class PerdeBilgi:
    merkez: tuple[float, float]
    uzunluk: float
    kalinlik: float
    oran: float
    eksen: tuple[tuple[float, float], tuple[float, float]] | None
    tur: str = "POLYLINE"
    handle: str = ""
    katman: str = ""
    # New traceability/geometry fields are additive; legacy attributes retain
    # their meaning for callers that consume ``perdeler``.
    kaynak_handle: str = ""
    insert_zinciri: tuple[str, ...] = ()
    geometri_dogrulandi: bool = False
    geometri_noktalari: tuple[tuple[float, float], ...] = ()
    kutu: tuple[float, float, float, float] | None = None
    alan: float | None = None
    sinif: str = "BELIRSIZ"
    sinif_gerekcesi: str = ""
    # Additive provenance fields. ``handle``/``kaynak_handle`` retain their
    # historic child-entity meaning; placement identity belongs to the parent.
    kaynak_insert_handle: str = ""
    yerlesim_kimligi: str = ""
    yerlesim_satir: int | None = None
    yerlesim_sutun: int | None = None
    kaynak_iliskileri: tuple[dict, ...] = ()
    # Handle of the entity the wall was read from in the analysed document
    # (a block child: its definition entity there). It equals ``handle`` when
    # the analysis runs on the source document; on a region copy ``handle``
    # stays the source handle while the analysed entity has a handle of its
    # own. Empty when not known: readers fall back to ``handle``. Kept last so
    # existing positional construction remains compatible.
    analiz_handle: str = ""


@dataclass
class PerdeAnalizSonucu:
    perdeler: list[PerdeBilgi] = field(default_factory=list)
    eksenler: list[tuple[tuple[float, float], tuple[float, float]]] = field(default_factory=list)
    bulgular: list[Bulgu] = field(default_factory=list)
    # Shared column/wall layer findings are geometric review candidates, not
    # additional physical elements and do not affect legacy counters. Kept
    # last so existing positional construction remains compatible.
    geometrik_adaylar: list[dict] = field(default_factory=list)


def _duz_kapali_noktalari(entity):
    """Resolve one flat, straight closed boundary to WCS XY points."""
    try:
        kind = entity.dxftype()
        elevation = entity.dxf.get("elevation", 0.0)
        elevation = float(elevation.z if hasattr(elevation, "z") else elevation)
        if kind == "LWPOLYLINE":
            if not entity.closed:
                return None
            vertices = list(entity.get_points("xyb"))
            if len(vertices) < 4 or any(
                not all(math.isfinite(float(value)) for value in point[:3])
                or abs(float(point[2])) > 1e-12 for point in vertices
            ):
                return None
            local = [(float(point[0]), float(point[1])) for point in vertices]
        elif kind == "HATCH":
            if len(entity.paths) != 1:
                return None
            path = entity.paths[0]
            if hasattr(path, "vertices"):
                if not path.is_closed:
                    return None
                vertices = list(path.vertices)
                if len(vertices) < 4 or any(
                    len(point) > 2 and (not math.isfinite(float(point[2])) or abs(float(point[2])) > 1e-12)
                    for point in vertices
                ):
                    return None
                local = [(float(point[0]), float(point[1])) for point in vertices]
            else:
                # EdgePath is accepted only when it is a closed chain of line
                # segments. Arc/spline/ellipse boundaries are not linearized.
                edges = list(path.edges)
                if len(edges) < 4 or any(type(edge).__name__ != "LineEdge" for edge in edges):
                    return None
                starts = [(float(edge.start.x), float(edge.start.y)) for edge in edges]
                ends = [(float(edge.end.x), float(edge.end.y)) for edge in edges]
                extent = max(1.0, *(abs(value) for point in starts + ends for value in point))
                tol = extent * 1e-10
                if any(math.dist(ends[i], starts[(i + 1) % len(edges)]) > tol for i in range(len(edges))):
                    return None
                local = starts
        else:
            return None
        if not all(math.isfinite(value) for point in local for value in point):
            return None
        ocs = entity.ocs()
        wcs = [ocs.to_wcs((x, y, elevation)) for x, y in local]
        if not all(math.isfinite(value) for point in wcs for value in point):
            return None
        extent = max(1.0, *(math.dist(wcs[0], point) for point in wcs))
        tol = extent * 1e-10
        if max(point.z for point in wcs) - min(point.z for point in wcs) > tol:
            return None
        return [(float(point.x), float(point.y)) for point in wcs]
    except (ArithmeticError, TypeError, ValueError, AttributeError, IndexError):
        return None


def _sinir_ayni(a, b):
    """Compare closed boundaries independent of start, winding and collinear splits."""
    return _sade_sinir_ayni(_simplify_boundary_vertices(a), _simplify_boundary_vertices(b))


def _sade_sinir_ayni(a, b):
    """``_sinir_ayni`` for two boundaries whose vertices are already simplified."""
    if len(a) != len(b):
        return False
    extent = max(1.0, *(math.dist(a[0], point) for point in a), *(math.dist(b[0], point) for point in b))
    coordinate_scale = max(1.0, *(abs(value) for point in (*a, *b) for value in point))
    tol = max(extent * 1e-9, math.ulp(coordinate_scale) * 32)
    return all(any(math.dist(p, q) <= tol for q in b) for p in a) and all(
        any(math.dist(q, p) <= tol for p in a) for q in b
    )


def _simplify_boundary_vertices(points):
    """Remove only numerically collinear intermediate vertices of a closed ring."""
    values = [(float(point[0]), float(point[1])) for point in points]
    if len(values) > 1 and math.dist(values[0], values[-1]) <= math.ulp(
            max(1.0, *(abs(value) for point in values for value in point))) * 16:
        values.pop()
    if len(values) < 4:
        return values
    scale = max(1.0, *(math.dist(values[0], point) for point in values))
    coordinate_scale = max(1.0, *(abs(value) for point in values for value in point))
    linear_tol = max(scale * 1e-10, math.ulp(coordinate_scale) * 32)
    result = values
    changed = True
    while changed and len(result) > 3:
        changed = False
        retained = []
        count = len(result)
        for index, current in enumerate(result):
            previous, following = result[index - 1], result[(index + 1) % count]
            a = (current[0] - previous[0], current[1] - previous[1])
            b = (following[0] - current[0], following[1] - current[1])
            la, lb = math.hypot(*a), math.hypot(*b)
            cross = abs(a[0] * b[1] - a[1] * b[0])
            between = a[0] * b[0] + a[1] * b[1] >= -linear_tol * max(la, lb, linear_tol)
            if la <= linear_tol or lb <= linear_tol or (between and cross <= linear_tol * max(la, lb, linear_tol)):
                changed = True
                continue
            retained.append(current)
        if len(retained) < 3:
            break
        result = retained
    return result


class _SinirDizini:
    """Closed boundaries kept so far, found again by their lower-left corner.

    Two boundaries are the same (``_sinir_ayni``) only when every simplified
    vertex of one has a vertex of the other within a tolerance of about 1e-9
    of their size, so their lower-left corners are that close as well.
    ``adaylar`` returns the positions, in the order the boundaries were added,
    of every kept boundary whose corner lies within twice that tolerance: a
    superset of the equal ones. The caller still compares each of them, so
    the result is that of comparing with every kept boundary.
    """

    def __init__(self):
        self.sade = []          # simplified vertices, by position
        self._kose = []         # (min x, min y), or None for unusable numbers
        self._x_sirali = []     # sorted (min x, position)
        self._her_zaman = []    # positions that are compared with everything

    @staticmethod
    def _kose_ve_pay(sade):
        try:
            extent = max(1.0, *(math.dist(sade[0], point) for point in sade))
            scale = max(1.0, *(abs(value) for point in sade for value in point))
            # The comparison allows max(1e-9 * extent, 32 ulp) for the larger
            # extent of the two boundaries, which is at most about twice this.
            reach = 4e-9 * extent + 128.0 * math.ulp(scale)
            corner = (min(point[0] for point in sade), min(point[1] for point in sade))
        except (ArithmeticError, TypeError, ValueError, IndexError):
            return None
        if not all(math.isfinite(value) for value in (*corner, reach)):
            return None
        return corner, reach

    def ekle(self, sade):
        position = len(self.sade)
        self.sade.append(sade)
        found = self._kose_ve_pay(sade)
        if found is None:
            self._kose.append(None)
            self._her_zaman.append(position)
        else:
            self._kose.append(found[0])
            bisect.insort(self._x_sirali, (found[0][0], position))
        return position

    def adaylar(self, sade):
        found = self._kose_ve_pay(sade)
        if found is None:
            return range(len(self.sade))
        (x, y), reach = found
        low = bisect.bisect_left(self._x_sirali, (x - reach, -1))
        high = bisect.bisect_right(self._x_sirali, (x + reach, len(self.sade)))
        near = [position for _x, position in self._x_sirali[low:high]
                if abs(self._kose[position][1] - y) <= reach]
        return sorted(near + self._her_zaman)


def _same_boundary_representation(existing, shape, incoming_relations, sade=None):
    """Only merge exact co-boundaries when source identity or CAD representation differs.

    Two independent entities of the same CAD type with coincident boundaries
    can be distinct source members; keep them separate. Exact boundary matches
    across LINE_LOOP/HATCH/POLYLINE/INSERT-derived forms are linked as alternate
    representations, with every source relation retained. ``sade`` may carry
    the two boundaries already simplified, as ``(existing, incoming)``.
    """
    if sade is None:
        same = _sinir_ayni(existing["geometri"]["koseler"], shape["koseler"])
    else:
        same = _sade_sinir_ayni(*sade)
    if not same:
        return False
    old = existing.get("kaynak_iliskileri", ())
    old_identity = {(r.get("kaynak_handle"), r.get("kaynak_insert_handle"),
                     r.get("yerlesim_kimligi")) for r in old}
    new_identity = {(r.get("kaynak_handle"), r.get("kaynak_insert_handle"),
                     r.get("yerlesim_kimligi")) for r in incoming_relations}
    if old_identity & new_identity:
        return True
    old_kind = str(existing.get("record", {}).get("entity_turu", ""))
    new_kinds = {str(item.get("entity_turu", "")) for item in incoming_relations}
    # LINE members that form a closed loop are a distinct representation from
    # a single closed entity even though their provenance relations are LINE.
    if old_kind == "LINE_LOOP":
        return bool(new_kinds - {"LINE"})
    if "LINE_LOOP" in new_kinds:
        return old_kind not in {"LINE", "LINE_LOOP"}
    return bool(new_kinds - {old_kind})


def _kapali_cevrimler(edges):
    """Simple planar cycles of (source, WCS start, WCS end), without snapping.

    Peel dangling edges. An ambiguous component (e.g. a diagonal or a
    duplicate edge) cannot establish a unique boundary.
    """
    found = []
    incident = {}
    for index, (_entity, a, b) in enumerate(edges):
        incident.setdefault(a, set()).add(index)
        incident.setdefault(b, set()).add(index)
    active = set(range(len(edges)))
    degree = {node: len(items) for node, items in incident.items()}
    queue = [node for node, count in degree.items() if count < 2]
    while queue:
        node = queue.pop()
        for edge_index in tuple(incident[node]):
            if edge_index not in active:
                continue
            active.remove(edge_index)
            _entity, a, b = edges[edge_index]
            other = b if node == a else a
            degree[other] -= 1
            if degree[other] == 1:
                queue.append(other)
        degree[node] = 0

    remaining = set(active)
    while remaining:
        seed = min(remaining)
        component_edges, stack = set(), [seed]
        component_nodes = set()
        while stack:
            edge_index = stack.pop()
            if edge_index in component_edges:
                continue
            component_edges.add(edge_index)
            _entity, a, b = edges[edge_index]
            component_nodes.update((a, b))
            for node in (a, b):
                stack.extend((incident[node] & active) - component_edges)
        remaining -= component_edges
        if (len(component_edges) < 4 or len(component_edges) != len(component_nodes)
                or any(sum(edge in component_edges for edge in incident[node]) != 2
                       for node in component_nodes)):
            continue
        if len({node[2] for node in component_nodes}) != 1:
            continue
        start = min(component_nodes)
        current = start
        used = set()
        ordered_edges = []
        points = []
        for _ in range(len(component_edges)):
            choices = [edge for edge in incident[current]
                       if edge in component_edges and edge not in used]
            if len(choices) == 2 and not used:
                choices = [min(choices)]
            if len(choices) != 1:
                break
            edge_index = choices[0]
            entity, a, b = edges[edge_index]
            points.append((current[0], current[1]))
            current = b if current == a else a
            used.add(edge_index)
            ordered_edges.append(entity)
        if current != start or used != component_edges:
            continue
        found.append((points, ordered_edges))
    return found


def _line_kapali_donguleri(msp, selected_layers):
    """Find exact-endpoint LINE cycles on selected layers and mixed-layer loops.

    Attached beam edges are peeled from the graph before cycle extraction, so
    a beam meeting a contour at one vertex does not destroy the closed section.
    Mixed-layer cycles are admitted only when at least half of their edges,
    and at least two edges, come from the explicitly selected role layers.
    This uses user-selected role context while preserving every edge's source
    layer and handle; unrelated cross-layer loops are not promoted.
    """
    by_layer = {}
    selected = {str(layer).casefold() for layer in selected_layers}
    all_edges = []
    for entity in msp.query("LINE"):
        layer = str(entity.dxf.get("layer", ""))
        try:
            a = tuple(float(value) for value in entity.dxf.start)
            b = tuple(float(value) for value in entity.dxf.end)
        except (TypeError, ValueError, OverflowError):
            continue
        if len(a) != 3 or len(b) != 3 or a == b or not all(math.isfinite(v) for v in (*a, *b)):
            continue
        edge = (entity, a, b)
        all_edges.append(edge)
        if layer.casefold() in selected:
            by_layer.setdefault(layer.casefold(), []).append(edge)

    cycles = [cycle for edges in by_layer.values() for cycle in _kapali_cevrimler(edges)]
    known = None
    for points, entities in _kapali_cevrimler(all_edges):
        edge_layers = [str(entity.dxf.get("layer", "")).casefold() for entity in entities]
        selected_count = sum(layer in selected for layer in edge_layers)
        if (selected_count < 2 or selected_count / len(edge_layers) < 0.5
                or len(set(edge_layers)) < 2):
            continue
        # Avoid duplicate loops already found wholly on one selected layer.
        if known is None:
            known = _SinirDizini()
            for existing_points, _ in cycles:
                known.ekle(_simplify_boundary_vertices(existing_points))
        sade = _simplify_boundary_vertices(points)
        if any(_sade_sinir_ayni(sade, known.sade[position]) for position in known.adaylar(sade)):
            continue
        cycles.append((points, entities))
        known.ekle(sade)
    return cycles


def _ortak_katman_adaylarini_ekle(doc, msp, katmanlar, sonuc, perde_katmanlari=()):
    selected = {str(layer).upper() for layer in katmanlar or ()}
    if not selected:
        return
    selected_casefold = {layer.casefold() for layer in selected}
    selected_wall_layers = {str(layer).upper() for layer in perde_katmanlari or ()}
    source_handles = getattr(doc, "_bolge_kaynak_handle", {})
    region_insert = getattr(doc, "_bolge_kaynak_insert", {})
    isolated = hasattr(doc, "_bolge_kaynak_handle")
    candidates = []
    # The boundary of candidates[k] is known_boundaries.sade[k].
    known_boundaries = _SinirDizini()
    iz_ = _iz.etkin()
    if iz_ is not None:
        def iz_ortak(karar, entity, neden, noktalar=(), extra_handles=(), **alanlar):
            hs = _iz_handleleri(source_handles, _iz_kaynak(entity),
                                str(getattr(entity.dxf, "handle", "") or ""), *extra_handles)
            ek = dict(alanlar.pop("ek", None) or {})
            ek.update({"tur": entity.dxftype(), "katman": str(entity.dxf.get("layer", "")),
                       "gorunmez": _iz_gorunmez(entity)})
            _iz_kaydet(iz_, "ortak_katman", karar, hs, tuple(noktalar), neden=neden, ek=ek, **alanlar)

        def iz_mevcut(existing):
            return [r.get("kaynak_handle") or r.get("analiz_handle") for r in existing["kaynak_iliskileri"]][:20]

    def same_boundary(shape, relations):
        """(first candidate these sources join, simplified boundary of ``shape``).

        The candidates are tried in the order they were found, as before; the
        index only leaves out those whose boundary cannot be the same.
        """
        sade = _simplify_boundary_vertices(shape["koseler"])
        for position in known_boundaries.adaylar(sade):
            if _same_boundary_representation(candidates[position], shape, relations,
                                             (known_boundaries.sade[position], sade)):
                return candidates[position], sade
        return None, sade

    def keep(shape, sade, relations, record):
        candidates.append({"geometri": shape, "kaynak_iliskileri": relations, "record": record})
        known_boundaries.ekle(sade)

    def block_relevant(name, inherited_layer, visited=frozenset()):
        if name in visited:
            return False
        try:
            block = doc.blocks.get(name)
        except (AttributeError, KeyError, TypeError):
            return False
        if block is None:   # a reference to a block with no definition holds no geometry
            return False
        visited = visited | {name}
        for source in block:
            child_layer = inherited_layer if str(source.dxf.get("layer", "0")) == "0" else source.dxf.layer
            if source.dxftype() in ("LWPOLYLINE", "HATCH") and str(child_layer).upper() in selected:
                return True
            if source.dxftype() == "INSERT" and (
                str(child_layer).upper() in selected
                or block_relevant(source.dxf.name, child_layer, visited)
            ):
                return True
        return False

    def relation(entity, layer, context=None):
        source = getattr(entity, "source_of_copy", None) or entity
        working_handle = source.dxf.get("handle", "") or ""
        source_handle = source_handles.get(working_handle, working_handle if not isolated else "")
        context = dict(context or region_insert.get(getattr(entity.dxf, "handle", ""), {}))
        chain = tuple(context.get("insert_zinciri", ()))
        parent = context.get("kaynak_insert_handle", chain[-1] if chain else "")
        return {
            "kaynak_handle": str(source_handle or ""),
            "analiz_handle": str(getattr(entity.dxf, "handle", "") or ""),
            "kaynak_insert_handle": str(parent or ""),
            "insert_zinciri": list(chain),
            "yerlesim_kimligi": str(context.get("yerlesim_kimligi", "") or ""),
            "katman": str(layer),
            "entity_turu": entity.dxftype(),
        }

    def link(existing, rel):
        """Keep one more source of a known boundary, once, in the report too."""
        key = (rel["kaynak_handle"], rel["kaynak_insert_handle"], rel["yerlesim_kimligi"], rel["entity_turu"])
        relations = existing["kaynak_iliskileri"]
        if key in {(r["kaynak_handle"], r["kaynak_insert_handle"], r["yerlesim_kimligi"], r["entity_turu"]) for r in relations}:
            return
        relations.append(rel)
        # The reported record holds the same list for a LINE loop and a list
        # of its own for a closed entity.
        reported = existing["record"]["kaynak_iliskileri"]
        if reported is not relations:
            reported.append(rel)

    def add(entity, layer, context=None):
        points = _duz_kapali_noktalari(entity)
        shape = ortogonal_poligon_ozellikleri(points) if points is not None else None
        if points is not None and shape is None:
            # Preserve a valid non-orthogonal closed outline as geometry-only
            # evidence.  It is not promoted to a measured column or wall.
            shape = basit_poligon_ozellikleri(points)
        rectangle_class = None
        if iz_ is not None:
            iz_ctx = context or region_insert.get(getattr(entity.dxf, "handle", ""), {}) or {}
            iz_ek_h = (iz_ctx.get("kaynak_insert_handle", ""),)
            iz_ortak("olculdu", entity, shape["sekil"] if shape is not None else "SINIR_COZULEMEDI",
                     points or (), iz_ek_h,
                     kosul="tek, kapalı, düzlemsel, düz kenarlı sınır; ortogonal ise şekil (DIKDORTGEN/L/U/T/BILESIK), "
                           "değilse basit poligon (DUZENSIZ)",
                     olculen=({"yerel_boyutlar": shape.get("yerel_boyutlar")} if shape is not None else None),
                     ek={"etkin_katman": str(layer)})
        if shape is not None and shape["sekil"] == "DIKDORTGEN":
            side_a, side_b = shape["yerel_boyutlar"]
            short, long = min(side_a, side_b), max(side_a, side_b)
            rectangle_class = perde_orani_sinifla(short, long)
            if iz_ is not None and rectangle_class is None:
                iz_ortak("elendi", entity, "DIKDORTGEN_PERDE_ORANI_ALTINDA", points, iz_ek_h,
                         kosul="ortak katmandaki dikdörtgen perde oranında (değilse kolon motorunun işi; burada aday yok)",
                         olculen={"kalinlik": short, "uzunluk": long, "oran": long / short if short else None},
                         esik=_iz_oran_esigi(),
                         ek={"bulgu": "yok"})
            if rectangle_class is not None:
                rel = relation(entity, layer, context)
                existing, sade = same_boundary(shape, [rel])
                if iz_ is not None:
                    iz_ortak("birlesti" if existing is not None else "gecti", entity,
                             "AYNI_SINIR_BASKA_TEMSIL" if existing is not None else
                             "ORTAK_DUSEY_KATMAN_DIKDORTGEN_PERDE_GEOMETRISI", points, iz_ek_h,
                             kosul="perde oranındaki dikdörtgen; aynı sınır başka kaynakla/temsille zaten tutulmuş mu",
                             olculen={"kalinlik": short, "uzunluk": long, "oran": long / short},
                             esik=_iz_oran_esigi(),
                             ek={"tutulan_kaynaklar": iz_mevcut(existing) if existing is not None else None,
                                 "fiziksel_tur": "BELIRSIZ"})
                if existing is not None:
                    link(existing, rel)
                    return
                reason = (
                    _mf("Kapalı dikdörtgenin {0}; fiziksel eleman türü belirlenmedi", tam_alti_gerekcesi())
                    if perde_orani_tam_alti(short, long) else
                    _mf("Kapalı dikdörtgenin doğrulanmış ham geometri oranı {0}; fiziksel eleman türü belirlenmedi", perde_oran_ifadesi())
                )
                record = {key: value for key, value in shape.items() if key != "koseler"}
                record.update({
                    "koseler": [list(point) for point in shape["koseler"]],
                    "aday_turu": "ORTAK_DUSEY_KATMAN_DIKDORTGEN_PERDE_GEOMETRISI",
                    "geometrik_sinif": rectangle_class,
                    "fiziksel_tur": "BELIRSIZ",
                    "sinif": "FIZIKSEL_TUR_BELIRSIZ",
                    "gerekce": reason,
                    "kalinlik_ham": short,
                    "uzunluk_ham": long,
                    "en_boy_orani": long / short,
                    "kaynak_handle": rel["kaynak_handle"],
                    "analiz_handle": rel["analiz_handle"],
                    "katman": rel["katman"],
                    "entity_turu": rel["entity_turu"],
                    "kaynak_iliskileri": [rel],
                    "olcu_birimi": "HAM_CAD_BIRIMI",
                })
                keep(shape, sade, [rel], record)
                return
        if shape is None or shape["sekil"] not in ("L", "U", "T", "BILESIK", "DUZENSIZ"):
            if iz_ is not None and (shape is None or shape["sekil"] != "DIKDORTGEN"):
                iz_ortak("elendi", entity,
                         ("PERDE_HATCH_COKLU_SINIR_DESTEKLENMIYOR" if entity.dxftype() == "HATCH" and len(entity.paths) != 1 else
                          "PERDE_HATCH_SINIRI_DESTEKLENMIYOR" if entity.dxftype() == "HATCH" else
                          "PERDE_BILESIK_SINIR_DESTEKLENMIYOR" if shape is None else "SEKIL_DESTEKLENMIYOR"),
                         points or (), iz_ek_h,
                         kosul="sınır çözülebilen kapalı ortogonal/basit kontur")
            if entity.dxftype() == "HATCH" and str(layer).upper() in selected and shape is None:
                # A resolved rectangle below the wall ratio (a column hatch on a
                # shared column/wall layer) is the column engine's, not an
                # unresolved boundary: no finding, as for the same LWPOLYLINE.
                code = "PERDE_HATCH_COKLU_SINIR_DESTEKLENMIYOR" if len(entity.paths) != 1 else "PERDE_HATCH_SINIRI_DESTEKLENMIYOR"
                message = _m("HATCH çoklu path/iç boşluk içeriyor; birleşik kesit sınırı olarak yorumlanmadı") if len(entity.paths) != 1 else _m("HATCH sınırı tek kapalı, düzlemsel ve düz kenarlı ortogonal kontur olarak çözülemedi")
                sonuc.bulgular.append(Bulgu(code, "UYARI", message, handle=entity.dxf.get("handle", "")))
            elif entity.dxftype() == "LWPOLYLINE" and str(layer).upper() in selected and shape is None:
                sonuc.bulgular.append(Bulgu(
                    "PERDE_BILESIK_SINIR_DESTEKLENMIYOR", "UYARI",
                    _m("Ortak düşey katmandaki sınır açık, eğri, kendini kesen veya düzlemsel ortogonal olmayan geometri olarak çözülemedi"),
                    handle=entity.dxf.get("handle", ""),
                ))
            return
        rel = relation(entity, layer, context)
        existing, sade = same_boundary(shape, [rel])
        if iz_ is not None:
            iz_ortak("birlesti" if existing is not None else "gecti", entity,
                     "AYNI_SINIR_BASKA_TEMSIL" if existing is not None else (
                         "ORTAK_DUSEY_KATMAN_DUZENSIZ_KAPALI_KONTUR" if shape["sekil"] == "DUZENSIZ" else
                         "ORTAK_DUSEY_KATMAN_BILESIK_KESIT"), points, iz_ek_h,
                     olculen={"sekil": shape["sekil"]},
                     ek={"tutulan_kaynaklar": iz_mevcut(existing) if existing is not None else None,
                         "fiziksel_tur": "BELIRSIZ"})
        if existing is not None:
            link(existing, rel)
            return
        # Store the source boundary as an independent geometric review record.
        record = {key: value for key, value in shape.items() if key != "koseler"}
        record.update({
            "koseler": [list(point) for point in shape["koseler"]],
            "aday_turu": ("ORTAK_DUSEY_KATMAN_DUZENSIZ_KAPALI_KONTUR"
                          if shape["sekil"] == "DUZENSIZ" else
                          "ORTAK_DUSEY_KATMAN_BILESIK_KESIT"),
            "geometrik_sinif": shape["sekil"],
            "sinif": "FIZIKSEL_TUR_BELIRSIZ",
            "gerekce": (
                _m("Basit, kapalı ve kendini kesmeyen düzlemsel kontur doğrulandı; ortogonal olmayan geometri için fiziksel kesit ölçüsü veya COLUMN/PERDE türü çıkarılmadı")
                if shape["sekil"] == "DUZENSIZ" else
                _m("Kapalı ortogonal birleşik kesit geometrisi doğrulandı; COLUMN/PERDE fiziksel türü belirlenmedi")
            ),
            "kaynak_handle": rel["kaynak_handle"],
            "analiz_handle": rel["analiz_handle"],
            "katman": rel["katman"],
            "entity_turu": rel["entity_turu"],
            "kaynak_iliskileri": [rel],
            "olcu_birimi": "HAM_CAD_BIRIMI",
        })
        keep(shape, sade, [rel], record)

    def add_line_loop(points, entities):
        shape = ortogonal_poligon_ozellikleri(points)
        if shape is None:
            shape = basit_poligon_ozellikleri(points)
        if iz_ is not None:
            iz_hs = _iz_handleleri(source_handles, *(str(e.dxf.get("handle", "")) for e in entities))
        if shape is None or shape["sekil"] not in ("L", "U", "T", "BILESIK", "DUZENSIZ"):
            if iz_ is not None:
                _iz_kaydet(iz_, "ortak_katman", "elendi", iz_hs, tuple(points),
                           kosul="LINE döngüsü bileşik (L/U/T/BILESIK) ya da düzensiz kapalı kontur "
                                 "(dikdörtgen LINE döngüsü kolon motorunun işi)",
                           olculen=shape["sekil"] if shape is not None else None,
                           neden="LINE_DONGUSU_DIKDORTGEN" if shape is not None else "LINE_DONGUSU_COZULEMEDI",
                           ek={"temsil": "LINE_DONGUSU"})
            return
        relations = [relation(entity, entity.dxf.get("layer", "")) for entity in entities]
        existing, sade = same_boundary(shape, relations)
        if iz_ is not None:
            _iz_kaydet(iz_, "ortak_katman", "birlesti" if existing is not None else "gecti", iz_hs, tuple(points),
                       neden="AYNI_SINIR_BASKA_TEMSIL" if existing is not None else "SECILI_KATMAN_LINE_DONGUSU",
                       olculen={"sekil": shape["sekil"], "kenar_sayisi": len(entities)},
                       ek={"temsil": "LINE_DONGUSU",
                           "kenar_katmanlari": [str(e.dxf.get("layer", "")) for e in entities]})
        if existing is not None:
            for rel in relations:
                link(existing, rel)
            return
        record = {key: value for key, value in shape.items() if key != "koseler"}
        handles = list(dict.fromkeys(rel["kaynak_handle"] for rel in relations if rel["kaynak_handle"]))
        record.update({
            "koseler": [list(point) for point in shape["koseler"]],
            "aday_turu": ("SECILI_KATMAN_LINE_DONGUSU_DUZENSIZ_KONTUR"
                          if shape["sekil"] == "DUZENSIZ" else
                          "SECILI_KATMAN_LINE_DONGUSU_BILESIK_DUSEY_KESIT"),
            "geometrik_sinif": shape["sekil"],
            "fiziksel_tur": "BELIRSIZ",
            "sinif": "FIZIKSEL_TUR_BELIRSIZ",
            "gerekce": (
                _m("Seçili düşey eleman katmanında LINE uçlarından basit, kapalı ve kendini kesmeyen kontur kuruldu; ortogonal olmayan geometri için fiziksel kesit veya eleman türü çıkarılmadı")
                if shape["sekil"] == "DUZENSIZ" else
                _m("Seçili düşey eleman katmanında LINE uçlarından topolojik olarak kapalı, düzlemsel ve basit bileşik kontur kuruldu; fiziksel eleman türü ayrıca doğrulanmadı")
            ),
            "kaynak_handle": handles[0] if len(handles) == 1 else "",
            "kaynak_handleleri": handles,
            "analiz_handle": "",
            "katman": relations[0]["katman"] if relations else "",
            "entity_turu": "LINE_LOOP",
            "selected_role_edge_count": sum(
                str(entity.dxf.get("layer", "")).casefold() in selected_casefold for entity in entities
            ),
            "source_edge_count": len(entities),
            "selected_role_edge_ratio": (
                sum(str(entity.dxf.get("layer", "")).casefold() in selected_casefold for entity in entities)
                / len(entities) if entities else 0.0
            ),
            "kaynak_iliskileri": relations,
            "olcu_birimi": "HAM_CAD_BIRIMI",
            "algorithm_prediction_is_ground_truth": False,
            "user_verified": False,
        })
        keep(shape, sade, relations, record)

    for entity in msp:
        layer = str(entity.dxf.get("layer", "0"))
        if layer.upper() in selected and entity.dxftype() == "LWPOLYLINE":
            add(entity, layer, region_insert.get(entity.dxf.handle))

    for points, entities in _line_kapali_donguleri(msp, selected):
        add_line_loop(points, entities)

    from ezdxf.xclip import XClip
    for insert in msp.query("INSERT"):
        try:
            if not block_relevant(insert.dxf.name, insert.dxf.layer):
                continue
        except (AttributeError, KeyError, TypeError):
            continue
        scale = (float(insert.dxf.get("xscale", 1.0)), float(insert.dxf.get("yscale", 1.0)), float(insert.dxf.get("zscale", 1.0)))
        if iz_ is not None:
            iz_ins_h = _iz_handleleri(source_handles, insert.dxf.handle,
                                      *(str(e.dxf.get("handle", "")) for e in insert.block() or ()))
        if not all(math.isfinite(value) for value in scale) or not _referans_gecerli(insert):
            if iz_ is not None:
                from pafta.donusum import referans_durumu, GECERLI
                _iz_kaydet(iz_, "ortak_katman", "elendi", iz_ins_h, (),
                           kosul="ölçek sonlu ve pafta.donusum dönüşümü kullanılabilir",
                           olculen={"olcek": scale, "durum": referans_durumu(insert)}, esik={"durum": GECERLI},
                           neden="PERDE_INSERT_GECERSIZ")
            sonuc.bulgular.append(Bulgu("PERDE_INSERT_GECERSIZ", "UYARI", _m("Ortak katman geometrisi geçersiz INSERT ölçeği nedeniyle değerlendirilmedi"), handle=insert.dxf.handle))
            continue
        if XClip(insert).has_clipping_path:
            if iz_ is not None:
                _iz_kaydet(iz_, "ortak_katman", "elendi", iz_ins_h, (),
                           kosul="referansta XCLIP yok", neden="PERDE_INSERT_XCLIP_DESTEKLENMIYOR")
            sonuc.bulgular.append(Bulgu("PERDE_INSERT_XCLIP_DESTEKLENMIYOR", "UYARI", _m("XCLIP içeren ortak katman INSERT geometrisi değerlendirilmedi"), handle=insert.dxf.handle))
            continue
        base_context = region_insert.get(insert.dxf.handle) or {
            "kaynak_insert_handle": insert.dxf.handle,
            "insert_zinciri": (insert.dxf.handle,),
        }
        for row, col, children, skipped, exc in _yerlesim_cocuklari(insert, selected):
            context = dict(base_context)
            if row is not None:
                context.update(yerlesim_kimligi=f"r{row}:c{col}", yerlesim_satir=row, yerlesim_sutun=col)
            if exc is not None:
                if iz_ is not None:
                    _iz_kaydet(iz_, "ortak_katman", "elendi", iz_ins_h, (), olculen=repr(exc)[:200],
                               neden="PERDE_INSERT_DONUSUMU_BASARISIZ")
                sonuc.bulgular.append(Bulgu("PERDE_INSERT_DONUSUMU_BASARISIZ", "UYARI", _mf("Ortak katman INSERT geometrisi dönüştürülemedi: {0}", exc), handle=insert.dxf.handle))
                continue
            if skipped:
                for entity, _reason in skipped:
                    inherited = insert.dxf.layer if str(entity.dxf.get("layer", "0")) == "0" else entity.dxf.layer
                    if iz_ is not None:
                        iz_ortak("elendi", entity, "PERDE_INSERT_COCUGU_DESTEKLENMIYOR", (), (insert.dxf.handle,),
                                 kosul="çocuk güvenle dönüştürülebiliyor", olculen=str(_reason)[:200],
                                 ek={"etkin_katman": str(inherited),
                                     "bulgu": "var" if str(inherited).upper() in selected else "yok"})
                    if str(inherited).upper() in selected:
                        source = getattr(entity, "source_of_copy", None) or entity
                        sonuc.bulgular.append(Bulgu("PERDE_INSERT_COCUGU_DESTEKLENMIYOR", "UYARI", _m("Ortak katman INSERT içindeki geometri güvenle dönüştürülemedi"), handle=source.dxf.get("handle") or insert.dxf.handle, detay={"insert_handle": insert.dxf.handle}))
            for child in children:
                child_layer = insert.dxf.layer if str(child.dxf.get("layer", "0")) == "0" else child.dxf.layer
                if child.dxftype() == "INSERT":
                    if str(child_layer).upper() in selected or block_relevant(child.dxf.name, child_layer):
                        if iz_ is not None:
                            iz_ortak("elendi", child, "PERDE_IC_ICE_INSERT_DESTEKLENMIYOR", (), (insert.dxf.handle,),
                                     kosul="seçili geometri iç içe referansın altında değil")
                        source = getattr(child, "source_of_copy", None) or child
                        sonuc.bulgular.append(Bulgu("PERDE_IC_ICE_INSERT_DESTEKLENMIYOR", "UYARI", _m("Ortak katman iç içe INSERT geometrisi değerlendirilmedi"), handle=source.dxf.get("handle") or insert.dxf.handle, detay={"insert_handle": insert.dxf.handle}))
                    continue
                if str(child_layer).upper() in selected and child.dxftype() in ("LWPOLYLINE", "HATCH"):
                    add(child, child_layer, context)

    # HATCH boundaries on layer 0 can duplicate a selected COLUMN layer
    # contour. Attach only exact geometric duplicates; unrelated hatch fill
    # patterns never become structural candidates.
    hatch_entities = list(msp.query("HATCH"))
    for hatch in hatch_entities:
        layer = str(hatch.dxf.get("layer", "0"))
        if layer.upper() in selected:
            add(hatch, layer, region_insert.get(hatch.dxf.handle))
            continue
        points = _duz_kapali_noktalari(hatch)
        shape = ortogonal_poligon_ozellikleri(points) if points is not None else None
        is_rectangle_wall_candidate = False
        if shape is not None and shape["sekil"] == "DIKDORTGEN":
            a, b = shape["yerel_boyutlar"]
            is_rectangle_wall_candidate = perde_orani_sinifla(min(a, b), max(a, b)) is not None
        if shape is None or (shape["sekil"] not in ("L", "U", "T", "BILESIK") and not is_rectangle_wall_candidate):
            if layer.upper() not in selected_wall_layers and (len(hatch.paths) != 1 or points is None):
                sonuc.bulgular.append(Bulgu(
                    "PERDE_HATCH_KATMANI_SECILMEDI", "UYARI",
                    _m("HATCH sınırı seçili kolon/perde katmanında değil; çoklu, eğri veya çözülemeyen sınır geometri adayı olarak kullanılmadı"),
                    handle=hatch.dxf.get("handle", ""),
                    detay={"katman": layer, "path_sayisi": len(hatch.paths)},
                ))
            continue
        matched = False
        sade = _simplify_boundary_vertices(shape["koseler"])
        for position in known_boundaries.adaylar(sade):
            rel = relation(hatch, layer)
            if _same_boundary_representation(candidates[position], shape, [rel],
                                             (known_boundaries.sade[position], sade)):
                link(candidates[position], rel)
                matched = True
                break
        if iz_ is not None:
            iz_ortak("birlesti" if matched else "elendi", hatch,
                     "SECILI_SINIRIN_TARAMASI" if matched else "PERDE_HATCH_KATMANI_SECILMEDI", shape["koseler"],
                     kosul="seçili olmayan katmandaki HATCH yalnız tutulmuş bir sınırla birebir aynıysa ona bağlanır",
                     olculen={"sekil": shape["sekil"]})
        if not matched and layer.upper() not in selected_wall_layers:
            sonuc.bulgular.append(Bulgu(
                "PERDE_HATCH_KATMANI_SECILMEDI", "UYARI",
                _m("HATCH bileşik geometrisi mevcut ancak katmanı seçili kolon/perde bağlamında değil; aday olarak sınıflandırılmadı"),
                handle=hatch.dxf.get("handle", ""),
                detay={"katman": layer, "sekil": shape["sekil"]},
            ))

    sonuc.geometrik_adaylar.extend(item["record"] for item in candidates)


def _perde_kaynagi(entity):
    kind = entity.dxftype()
    return kind in ("LINE", "LWPOLYLINE", "HATCH") or (kind == "POLYLINE" and entity.is_2d_polyline)


def _duz_poliline_wcs(entity):
    """Straight 2D vertices in world coordinates, including the elevation."""
    try:
        if entity.dxftype() == "LWPOLYLINE":
            vertices = entity.get_points("xyb")
            elevation = float(entity.dxf.elevation)
        else:
            # Curve-fit and spline-fit POLYLINE vertices are not straight edges.
            if not entity.is_2d_polyline or entity.dxf.flags & 6:
                return None
            vertices = [(v.dxf.location.x, v.dxf.location.y, v.dxf.bulge) for v in entity.vertices]
            elevation = float(entity.dxf.elevation.z)
        if any(not all(math.isfinite(v) for v in p) or abs(p[2]) > 1e-12 for p in vertices):
            return None
        ocs = entity.ocs()
        points = [tuple(ocs.to_wcs((x, y, elevation))) for x, y, _ in vertices]
        if not all(math.isfinite(v) for p in points for v in p):
            return None
        return points
    except (ArithmeticError, TypeError, ValueError, AttributeError):
        return None


def _dikdortgen_geometrisi(points):
    """Measure a closed planar ring, regardless of its CAD representation."""
    corners = dikdortgen_koselerini_normalize_et(_Dortgen(points))
    if corners is None:
        return None
    sides = dikdortgen_kenar_olculeri(_Dortgen(corners))
    return (list(corners), sides) if sides is not None else None


def _wcs_polyline_geometry(entity):
    """A closing flag or an explicit return to the first vertex closes the ring."""
    pts = _duz_poliline_wcs(entity)
    if not pts or len(pts) < 4 or (not entity.is_closed and pts[0] != pts[-1]):
        return None
    # An inclined plane cannot be measured by projecting it onto XY.
    extent = max(math.dist(p, q) for p, q in zip(pts, pts[1:] + pts[:1]))
    if max(p[2] for p in pts) - min(p[2] for p in pts) > max(extent, 1.0) * 1e-10:
        return None
    return _dikdortgen_geometrisi([(x, y) for x, y, _ in pts])


def _perde_donguleri(entries):
    """Rectangles built from complete paths in a single layer and placement.

    The source index travels with every edge, so consuming a path can never
    discard a tail or attribute another INSERT cell's edges to this wall.
    """
    groups = {}
    counts = Counter()
    for index, (entity, layer, context) in enumerate(entries):
        if entity.dxftype() == "LINE":
            try:
                points = [tuple(entity.dxf.start), tuple(entity.dxf.end)]
            except (AttributeError, TypeError, ValueError):
                continue
            if any(len(p) != 3 or not all(math.isfinite(v) for v in p) for p in points):
                continue
        elif entity.dxftype() in ("LWPOLYLINE", "POLYLINE") and not entity.is_closed:
            points = _duz_poliline_wcs(entity)
            if not points or points[0] == points[-1]:
                continue  # explicit closure is handled as one polyline
        else:
            continue
        ctx = context or {}
        key = (layer.upper(), tuple(ctx.get("insert_zinciri", ())),
               ctx.get("kaynak_insert_handle"), ctx.get("yerlesim_kimligi"))
        edges = groups.setdefault(key, [])
        for a, b in zip(points, points[1:]):
            if a != b:
                edges.append((index, a, b))
                counts[index] += 1

    for edges in groups.values():
        for points, indices in _kapali_cevrimler(edges):
            used = Counter(indices)
            if any(n != counts[i] for i, n in used.items()):
                continue
            geometry = _dikdortgen_geometrisi(points)
            if geometry is not None:
                yield sorted(used), geometry


def _dikdortgen_uzun_eksen(points, short, long):
    """Return the rectangle centerline along its measured long edges.

    A square has no geometrically distinguished long direction and therefore
    does not receive an axis from this helper.
    """
    try:
        coordinate_scale = max(long, short, *(abs(float(v)) for point in points for v in point))
        tolerance = max(long * DIKDORTGEN_BAGIL_TOLERANSI, math.ulp(coordinate_scale) * 8)
        if not all(math.isfinite(float(v)) for point in points for v in point):
            return None
        if long - short <= tolerance or len(points) != 4:
            return None
        edges = [
            (points[(index + 1) % 4][0] - points[index][0],
             points[(index + 1) % 4][1] - points[index][1])
            for index in range(4)
        ]
        dx, dy = max(edges, key=lambda edge: math.hypot(*edge))
        edge_length = math.hypot(dx, dy)
        if not math.isfinite(edge_length) or abs(edge_length - long) > tolerance:
            return None
        ux, uy = dx / edge_length, dy / edge_length
        if ux < 0 or (abs(ux) <= 1e-15 and uy < 0):
            ux, uy = -ux, -uy
        cx = sum(float(point[0]) for point in points) / 4
        cy = sum(float(point[1]) for point in points) / 4
        half = long / 2
        axis = ((cx - ux * half, cy - uy * half), (cx + ux * half, cy + uy * half))
        if not all(math.isfinite(value) for point in axis for value in point):
            return None
        return axis
    except (ArithmeticError, TypeError, ValueError, IndexError, OverflowError):
        return None


def _hatch_geometry(entity):
    try:
        result = _hatch_kolon_olculeri(entity, Matrix44())
        if result is None:
            return None
        points, sides = result
        return [(float(p[0]), float(p[1])) for p in points], sides
    except (ArithmeticError, TypeError, ValueError, AttributeError):
        return None


# ``_geometri_ayni`` accepts a point distance of 1e-9 of the larger extent.
# Two equal boundaries have extents within a factor of two of each other, so
# four times that share of one boundary's own extent bounds the distance.
_AYNI_GEOMETRI_ARAMA_PAYI = 4e-9
_AYNI_GEOMETRI_HUCRE_SINIRI = 16


def _nokta_hucreleri(points, cell):
    """Grid cells holding the points of a boundary; None if they cannot be indexed."""
    try:
        return {(math.floor(x / cell), math.floor(y / cell)) for x, y in points}
    except (ArithmeticError, TypeError, ValueError):
        return None


def _ayni_geometri_arama_hucreleri(points, cell):
    """Cells that can hold a point equal to the first point of ``points``.

    ``_geometri_ayni(points, other)`` needs a point of ``other`` within its
    tolerance of ``points[0]``; every such point lies in one of these cells.
    None means "search everything" (unusable numbers or too many cells).
    """
    try:
        x0, y0 = points[0]
        reach = _AYNI_GEOMETRI_ARAMA_PAYI * max(max(math.dist(points[0], p) for p in points), 1.0)
        x_lo, x_hi = math.floor((x0 - reach) / cell), math.floor((x0 + reach) / cell)
        y_lo, y_hi = math.floor((y0 - reach) / cell), math.floor((y0 + reach) / cell)
    except (ArithmeticError, TypeError, ValueError, IndexError):
        return None
    if (x_hi - x_lo + 1) * (y_hi - y_lo + 1) > _AYNI_GEOMETRI_HUCRE_SINIRI:
        return None
    return [(ix, iy) for ix in range(x_lo, x_hi + 1) for iy in range(y_lo, y_hi + 1)]


def _yay_orta_noktalari(entity, typ):
    """WCS midpoints of the bulged segments of a polyline outline (CD-14)."""
    if typ == "POLYLINE":
        verts = [(float(v.dxf.location.x), float(v.dxf.location.y), float(v.dxf.bulge)) for v in entity.vertices]
        z = float(entity.dxf.elevation.z)
    else:
        verts = [(float(x), float(y), float(b)) for x, y, b in entity.get_points("xyb")]
        z = float(entity.dxf.elevation)
    n = len(verts)
    if not any(b != 0.0 for _, _, b in verts):
        return ()
    ocs = entity.ocs()
    mids = []
    for i, (x0, y0, b) in enumerate(verts):
        if b == 0.0 or (i == n - 1 and not entity.is_closed):
            continue
        x1, y1, _ = verts[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0
        # The arc midpoint lies b * chord / 2 to the right of travel.
        mx, my = (x0 + x1) / 2 + b * dy / 2, (y0 + y1) / 2 - b * dx / 2
        w = ocs.to_wcs((mx, my, z))
        mids.append((float(w[0]), float(w[1])))
    return tuple(mids)


def _yay_imzasi_ayni(a, b):
    """Arc midpoints of two outlines coincide as sets (order follows the ring
    comparison of the vertices, which already allows any start/direction)."""
    ma, mb = tuple(getattr(a, "yay_orta_noktalari", ()) or ()), tuple(getattr(b, "yay_orta_noktalari", ()) or ())
    if len(ma) != len(mb):
        return False
    if not ma:
        return True
    pts = list(a.geometri_noktalari) + list(ma)
    scale = max(max(math.dist(pts[0], p) for p in pts), 1.0)
    tol = scale * 1e-9
    return all(any(math.dist(p, q) <= tol for q in mb) for p in ma) and all(
        any(math.dist(q, p) <= tol for p in ma) for q in mb)


def _geometri_ayni(a, b):
    """Same closed boundary: the same vertices in the same cyclic order.

    CD-14: the vertex SET is not the boundary. The same points visited in
    another order outline another region and are not merged. A different
    start vertex and the reverse direction do not change the boundary.
    Rotated rectangle corners compare as before. A vertex added on a straight
    edge is not removed: the arc search index relies on every vertex of one
    boundary having an equal vertex in the other (conservative: kept apart).
    """
    if not a or not b or len(a) != len(b):
        return False
    scale = max(max(math.dist(a[0], p) for p in a), max(math.dist(b[0], p) for p in b), 1.0)
    tol = scale * 1e-9
    ra, rb = [tuple(p[:2]) for p in a], [tuple(p[:2]) for p in b]
    n = len(ra)
    for shift in range(n):
        if all(math.dist(ra[i], rb[(i + shift) % n]) <= tol for i in range(n)):
            return True
        if all(math.dist(ra[i], rb[(shift - i) % n]) <= tol for i in range(n)):
            return True
    return False


def _bilgi_uret(entity, layer, insert_context=None, *, loop=None):
    typ = entity.dxftype()
    insert_context = insert_context or {}
    source = getattr(entity, "source_of_copy", None) or entity
    source_handle = insert_context.get("kaynak_handle") or source.dxf.get("handle", "") or ""
    handle = source_handle
    chain = tuple(insert_context.get("insert_zinciri", ()))
    parent_handle = insert_context.get("kaynak_insert_handle", "") or (chain[-1] if chain else "")
    placement_id = insert_context.get("yerlesim_kimligi", "")
    source_relation = {
        "cocuk_handle": source_handle,
        "ebeveyn_insert_handle": parent_handle,
        "insert_zinciri": chain,
        "yerlesim_kimligi": placement_id,
        "entity_turu": typ,
    }
    relations = (source_relation,)
    if loop is not None:
        geometry, sources = loop
        typ = "LINE_LOOP"
        relations = tuple({**source_relation, "cocuk_handle": h, "entity_turu": kind,
                           "temsil": typ} for h, kind in sources)
    elif typ in ("LWPOLYLINE", "POLYLINE"):
        geometry = _wcs_polyline_geometry(entity)
    else:
        geometry = _hatch_geometry(entity) if typ == "HATCH" else None
    if geometry:
        points, (short, long) = geometry
        min_x, max_x = min(p[0] for p in points), max(p[0] for p in points)
        min_y, max_y = min(p[1] for p in points), max(p[1] for p in points)
        center = (sum(p[0] for p in points) / 4, sum(p[1] for p in points) / 4)
        ratio = long / short
        classification = perde_orani_sinifla(short, long)
        if classification == "PERDE_ADAYI" and perde_orani_tam_alti(short, long):
            reason = _mf("Dünya düzleminde doğrulanmış dikdörtgen sınır; {0}; yalnız geometrik aday", tam_alti_gerekcesi())
        elif classification == "PERDE_ADAYI":
            reason = _mf("Dünya düzleminde doğrulanmış dikdörtgen sınır ve en/boy oranı {0}; yalnız geometrik aday", perde_oran_ifadesi())
        else:
            reason = _mf("Doğrulanmış sınırın oranı geometrik perde adaylığı için {0}", perde_oran_alti_ifadesi())
        axis = _dikdortgen_uzun_eksen(points, short, long)
        return PerdeBilgi(
            merkez=center, uzunluk=long, kalinlik=short, oran=ratio,
            eksen=axis, tur=typ, handle=handle, katman=layer,
            kaynak_handle=source_handle, insert_zinciri=chain,
            geometri_dogrulandi=True, geometri_noktalari=tuple(points),
            kutu=(min_x, min_y, max_x, max_y), alan=short * long,
            sinif=classification or "BELIRSIZ", sinif_gerekcesi=reason,
            kaynak_insert_handle=parent_handle, yerlesim_kimligi=placement_id,
            yerlesim_satir=insert_context.get("yerlesim_satir"),
            yerlesim_sutun=insert_context.get("yerlesim_sutun"),
            kaynak_iliskileri=relations,
        )

    # One straight open segment has exactly the evidence of a LINE. Keep
    # its actual CAD type on the source relation. The existing open-face
    # pairing rules (including a matching label) still apply.
    segment = None
    if typ in ("LWPOLYLINE", "POLYLINE") and not entity.is_closed and len(entity) == 2:
        path = _duz_poliline_wcs(entity)
        if path and path[0][2] == path[1][2]:
            segment = [p[:2] for p in path]
            typ = "LINE"

    # An unverified outline cannot establish a wall.
    if typ in ("LWPOLYLINE", "POLYLINE"):
        try:
            if typ == "POLYLINE":
                if not entity.is_2d_polyline:
                    return None
                raw = [v.dxf.location for v in entity.vertices]
            else:
                raw = list(entity.get_points("xy"))
            pts = [(float(p[0]), float(p[1])) for p in raw]
            # Vertices are OCS; a mirrored outline has extrusion (0,0,-1).
            outline_ocs = entity.ocs()
            if outline_ocs.transform:
                z = float(entity.dxf.elevation.z if typ == "POLYLINE" else entity.dxf.elevation)
                pts = [tuple(float(v) for v in outline_ocs.to_wcs((x, y, z)).xyz[:2]) for x, y in pts]
            if len(pts) < 3 or not all(math.isfinite(v) for p in pts for v in p):
                return None
            arc_mids = _yay_orta_noktalari(entity, typ)
            m = merkez(pts)
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            w, h = max(xs)-min(xs), max(ys)-min(ys)
            if w <= 0 or h <= 0:
                return None
            # An unverified/non-rectangular outline has no supported centerline.
            axis = None
            item = PerdeBilgi(m, max(w,h), min(w,h), max(w,h)/min(w,h), axis,
                              typ, handle, layer, source_handle,
                              chain,
                              False, tuple(pts), (min(xs),min(ys),max(xs),max(ys)), None,
                              "BELIRSIZ", _m("Sınır doğrulanmış dikdörtgen değil"),
                              parent_handle, placement_id,
                              insert_context.get("yerlesim_satir"),
                              insert_context.get("yerlesim_sutun"), (source_relation,))
            # CD-14: midpoints of the arcs of a bulged outline (WCS). Only the
            # duplicate check reads them; they are not part of the result.
            item.yay_orta_noktalari = arc_mids
            return item
        except (ArithmeticError, TypeError, ValueError, AttributeError):
            return None
    if typ == "LINE":
        try:
            if segment is None:
                start, end = entity.dxf.start, entity.dxf.end
                p, q = (float(start.x), float(start.y)), (float(end.x), float(end.y))
            else:
                p, q = segment
            if not all(math.isfinite(v) for v in (*p, *q)):
                return None
            length = math.dist(p, q)
            if length <= 0:
                return None
            return PerdeBilgi(((p[0]+q[0])/2,(p[1]+q[1])/2), length, 0.0, 0.0,
                              (p,q), typ, handle, layer, source_handle,
                              chain, False,
                              (p,q), None, None, "BELIRSIZ",
                              _m("Tek çizgi perde sınır kalınlığını doğrulamıyor"),
                              parent_handle, placement_id,
                              insert_context.get("yerlesim_satir"),
                              insert_context.get("yerlesim_sutun"), (source_relation,))
        except (ArithmeticError, TypeError, ValueError, AttributeError):
            return None
    return None


def _perde_etiketleri(msp):
    """Element labels with a section size, e.g. "PB35 (30/310)": (x, y, long_cm, short_cm, text).

    Same size pattern and element-word test as the column label reader, but
    with wall proportions: the long side may reach 20 m (the column reader
    stops at 3 m, so "30/310" was dropped).
    """
    from pafta.etiket_olcek import _BOYUT, _eleman_etiketi_gibi
    from pafta.geometri import metin_wcs_noktasi

    for text_entity in msp.query("TEXT MTEXT"):
        try:
            text = (text_entity.plain_text() if text_entity.dxftype() == "MTEXT"
                    else text_entity.dxf.text) or ""
            match = re.search(r"(?<![\d.,])(\d{2,3})\s*[/xX×]\s*(\d{2,4})(?![\d.,])", text)
            if not match or not _eleman_etiketi_gibi(text, match):
                continue
            point = metin_wcs_noktasi(text_entity)
        except _KRITIK_HATALAR:
            raise
        except Exception:  # noqa: BLE001 - a broken text is simply not a label
            continue
        a, b = int(match.group(1)), int(match.group(2))
        short, long = min(a, b), max(a, b)
        if 10 <= short <= 100 and long <= 2000:
            yield float(point.x), float(point.y), long, short, text.strip()[:40]


# Grid cells looked at around one point before a search gives up and falls
# back to comparing with everything (only reached by degenerate numbers).
_IZGARA_HUCRE_SINIRI = 64
# Samples of one line along its length in the grid of the "between" test;
# a longer line is compared with every pair instead.
_CIZGI_ORNEK_SINIRI = 4096
# Label grid cells one wall may cover before all labels are read instead.
_ETIKET_HUCRE_SINIRI = 4096


def _hucre_araligi(x_low, y_low, x_high, y_high, cell, limit=_IZGARA_HUCRE_SINIRI):
    """Keys of the grid cells that touch a box, or None when the box cannot be searched.

    None (unusable numbers, or more than ``limit`` cells) tells the caller to
    compare with everything, which is what every search here did before it
    had a grid. Tests switch the grids off by returning None from here.
    """
    try:
        ix_low, ix_high = math.floor(x_low / cell), math.floor(x_high / cell)
        iy_low, iy_high = math.floor(y_low / cell), math.floor(y_high / cell)
    except (ArithmeticError, TypeError, ValueError):
        return None
    if (ix_high - ix_low + 1) * (iy_high - iy_low + 1) > limit:
        return None
    return [(ix, iy) for ix in range(ix_low, ix_high + 1) for iy in range(iy_low, iy_high + 1)]


def _nokta_izgarasi(points, cell):
    """{cell: [positions]} of points, or None when a point or the cell is unusable."""
    cells = {}
    try:
        if not (math.isfinite(cell) and cell > 0.0):
            return None
        for position, (x, y) in enumerate(points):
            cells.setdefault((math.floor(x / cell), math.floor(y / cell)), []).append(position)
    except (ArithmeticError, TypeError, ValueError):
        return None
    return cells


def _acik_cizgi_ciftleri(items, ayar, iptal_kontrol=None):
    """Pair open LINE faces of one wall into a rectangle (P054 PANEL_DET3).

    ``items`` are single-LINE records on the selected wall layers (model space,
    not from blocks). Two lines pair only when they are parallel (0.25 deg),
    their ends line up within the endpoint tolerance at both ends, their
    spacing lies in the admissible member width range, each has exactly one
    such partner and no other selected-layer line runs between them. Returns
    ``[(first, second, points, thickness, length, (face_i, face_j))]``;
    the rectangle spans the overlap of the two faces.

    Both searches use a grid that returns a superset of the lines the tests
    below can accept; the tests themselves are applied to each of them as
    they were to every line, so the result is that of the full comparison.
    """
    from pafta.hata import AnalizIptalEdildi
    def check_cancel():
        if iptal_kontrol is not None and iptal_kontrol():
            raise AnalizIptalEdildi(_m("Analiz kullanıcı tarafından iptal edildi"))

    tol = ayar.tol_uc
    lo_w, hi_w = ayar.kiris_en_min, ayar.kiris_en_max
    sin_lim = math.sin(math.radians(0.25))
    lines = []
    iz_ = _iz.etkin()
    izli = None
    if iz_ is not None:
        izli = []

        def iz_hs(item):
            return _iz_handleleri(None, item.handle, item.kaynak_handle)

        def iz_cift(i, j, karar, neden, kosul, olculen=None, esik=None, ek=None):
            if not (izli[i] or (j is not None and izli[j])):
                return
            hs, pts = iz_hs(lines[i][0]), [lines[i][1], lines[i][2]]
            if j is not None:
                hs = hs + iz_hs(lines[j][0])
                pts += [lines[j][1], lines[j][2]]
            _iz_kaydet(iz_, "acik_cizgi_cifti", karar, hs, tuple(pts), kosul=kosul, olculen=olculen,
                       esik=esik, neden=neden, ek=ek)
    for item in items:
        (ax, ay), (bx, by) = item.eksen
        length = math.hypot(bx - ax, by - ay)
        if not (length > hi_w):  # shorter than any wall: leave it alone
            if iz_ is not None:
                _iz_kaydet(iz_, "acik_cizgi_cifti", "elendi", _iz_handleleri(None, item.handle, item.kaynak_handle),
                           ((ax, ay), (bx, by)), kosul="çizgi boyu > kiris_en_max (hiçbir perde yüzü bundan kısa değil)",
                           olculen=length, esik=hi_w, neden="CIZGI_KISA")
            continue
        ux, uy = (bx - ax) / length, (by - ay) / length
        # Orient by the dominant component: a near-vertical face may carry a
        # tiny x of either sign, which must not flip one face of a pair.
        if (ux < 0) if abs(ux) >= abs(uy) else (uy < 0):
            ux, uy, ax, ay, bx, by = -ux, -uy, bx, by, ax, ay
        lines.append((item, (ax, ay), (bx, by), (ux, uy), length))
        if izli is not None:
            izli.append(iz_.ilgili(_MOTOR, iz_hs(item), ((ax, ay), (bx, by))))
    count = len(lines)
    if izli is not None and not any(izli):
        izli = None
    # Bucket by direction (0.5 deg bins, neighbours searched).
    by_bin = {}
    bin_of = []
    for index, (_item, a, _b, (ux, uy), _length) in enumerate(lines):
        # ``% 180.0`` rounds a direction a hair below zero up to 180.0 itself:
        # that bin is the first one again, not a bin of its own.
        angle = math.degrees(math.atan2(uy, ux)) % 180.0
        bin_of.append(int(angle // 0.5) % 360)
        by_bin.setdefault(bin_of[-1], []).append(index)
    try:
        coordinate_scale = max((abs(value) for _item, a, b, _u, _length in lines
                                for value in (*a, *b)), default=0.0)
        base_cell = float(hi_w) + float(tol)
    except (TypeError, ValueError):
        coordinate_scale, base_cell = math.nan, math.nan
    # The pair width itself is compared with a floating-point allowance only;
    # the search reach below already carries a larger slack.
    lo_pair, hi_pair = genislik_sinirlari(lo_w, hi_w, coordinate_scale)

    # Both ends of every line, by grid cell. A partner of line i has an end
    # within the endpoint tolerance along i and one member width across it,
    # either at the start of i or at its end (see the tests below).
    end_cells = _nokta_izgarasi(
        [point for _item, a, b, _u, _length in lines for point in (a, b)], base_cell)
    pools = {}

    def pair_candidates(i):
        _item, a_i, b_i, _u, len_i = lines[i]
        keys = None
        if end_cells is not None:
            slack = 1e-9 * (1.0 + coordinate_scale + len_i)
            # The far end of a partner drifts by its length times sin(0.25
            # deg) across i; its length is at most len_i + width + tol.
            start_reach = math.hypot(tol, hi_w) + slack
            end_reach = math.hypot(tol, hi_w + (len_i + hi_w + tol) * sin_lim) + slack
            near_start = _hucre_araligi(a_i[0] - start_reach, a_i[1] - start_reach,
                                        a_i[0] + start_reach, a_i[1] + start_reach, base_cell)
            near_end = _hucre_araligi(b_i[0] - end_reach, b_i[1] - end_reach,
                                      b_i[0] + end_reach, b_i[1] + end_reach, base_cell)
            if near_start is not None and near_end is not None:
                keys = near_start + near_end
        if keys is None:
            # Every line of the three neighbouring direction bins.
            bin_key = bin_of[i]
            pool = pools.get(bin_key)
            if pool is None:
                pool = pools[bin_key] = sorted({
                    index for key in ((bin_key - 1) % 360, bin_key, (bin_key + 1) % 360)
                    for index in by_bin.get(key, ())})
            return pool
        found = set()
        for key in keys:
            for position in end_cells.get(key, ()):
                found.add(position // 2)
        return found

    partners = {index: [] for index in range(count)}
    for i in range(count):
        if i % 32 == 0:
            check_cancel()
        item_i, a_i, b_i, u_i, len_i = lines[i]
        n_i = (-u_i[1], u_i[0])
        bin_key = bin_of[i]
        for pair_index, j in enumerate(pair_candidates(i)):
            if pair_index % 256 == 0:
                check_cancel()
            if j <= i or (bin_of[j] - bin_key) % 360 not in (0, 1, 359):
                if izli is not None and j > i:
                    iz_cift(i, j, "elendi", "YON_KOVASI_FARKLI", "yön kovaları (0,5°) komşu",
                            olculen=(bin_of[i], bin_of[j]))
                continue
            item_j, a_j, b_j, u_j, len_j = lines[j]
            if abs(u_i[0] * u_j[1] - u_i[1] * u_j[0]) > sin_lim:
                if izli is not None:
                    iz_cift(i, j, "elendi", "PARALEL_DEGIL", "|u_i x u_j| <= sin(0,25°)",
                            olculen=abs(u_i[0] * u_j[1] - u_i[1] * u_j[0]), esik=sin_lim)
                continue
            # Read the partner in this face's direction. On a 45 degree
            # diagonal the orientation above is decided by rounding alone,
            # so the two faces of one wall may point opposite ways.
            if u_i[0] * u_j[0] + u_i[1] * u_j[1] < 0.0:
                a_j, b_j = b_j, a_j
            offset = (a_j[0] - a_i[0]) * n_i[0] + (a_j[1] - a_i[1]) * n_i[1]
            if not lo_pair <= abs(offset) <= hi_pair:
                if izli is not None:
                    iz_cift(i, j, "elendi", "ARALIK_ELEMAN_GENISLIGI_DISINDA",
                            "kiris_en_min <= yüzler arası uzaklık <= kiris_en_max (kayan nokta payıyla)",
                            olculen=abs(offset), esik=(lo_pair, hi_pair))
                continue
            if abs(len_i - len_j) > abs(offset) + tol:
                if izli is not None:
                    iz_cift(i, j, "elendi", "BOY_FARKI_BUYUK", "|boy_i - boy_j| <= aralık + tol_uc",
                            olculen=abs(len_i - len_j), esik=abs(offset) + tol)
                continue
            s_a = (a_j[0] - a_i[0]) * u_i[0] + (a_j[1] - a_i[1]) * u_i[1]
            s_b = (b_j[0] - a_i[0]) * u_i[0] + (b_j[1] - a_i[1]) * u_i[1]
            # Both ends aligned, or one aligned and the other face longer by
            # at most one thickness: the outer face of an L corner runs on
            # to the meeting wall (P054 PB46: 322 / 350 cm at 30 cm).
            start_ok, end_ok = abs(s_a) <= tol, abs(s_b - len_i) <= tol
            corner = abs(offset) + tol
            if not ((start_ok and end_ok)
                    or (start_ok and abs(s_b - len_i) <= corner)
                    or (end_ok and abs(s_a) <= corner)):
                if izli is not None:
                    iz_cift(i, j, "elendi", "UCLAR_HIZALI_DEGIL",
                            "iki uç tol_uc içinde hizalı, ya da biri hizalı ve öbürü en çok bir kalınlık uzun (L köşesi)",
                            olculen={"bas_kaymasi": abs(s_a), "son_kaymasi": abs(s_b - len_i)},
                            esik={"tol_uc": tol, "kose": corner})
                continue
            if izli is not None:
                iz_cift(i, j, "es_adayi", "ES_ADAYI", "paralel, aralık, boy ve uç hizası sağlandı",
                        olculen={"aralik": abs(offset)})
            partners[i].append((j, offset))
            partners[j].append((i, -offset))

    # Lines by the cells they pass through, for the "between" test. A line
    # that runs between the faces of i has a point within one member width,
    # plus its own drift at 0.25 deg, of the axis of i. Built for the first
    # pair that needs it: most drawings have no open pair at all.
    segment_index = []

    def lines_by_cell():
        if segment_index:
            return segment_index[0]
        built = (None, [], math.nan, math.nan)
        try:
            length_limit = base_cell * _CIZGI_ORNEK_SINIRI
            drift = max((length for *_rest, length in lines if length <= length_limit),
                        default=0.0) * sin_lim
            cell = base_cell + drift
            if math.isfinite(cell) and cell > 0.0 and math.isfinite(coordinate_scale):
                cells, always = {}, []
                for index, (_item, a, b, _u, length) in enumerate(lines):
                    if not length <= length_limit:
                        always.append(index)
                        continue
                    steps = max(1, math.ceil(length / cell))
                    for key in {(math.floor((a[0] + (b[0] - a[0]) * step / steps) / cell),
                                 math.floor((a[1] + (b[1] - a[1]) * step / steps) / cell))
                                for step in range(steps + 1)}:
                        cells.setdefault(key, []).append(index)
                built = (cells, always, cell, cell + hi_w + drift)
        except (ArithmeticError, TypeError, ValueError):
            built = (None, [], math.nan, math.nan)
        segment_index.append(built)
        return built

    def between_candidates(i):
        _item, a_i, b_i, _u, len_i = lines[i]
        cells, always, cell, between_reach = lines_by_cell()
        if cells is None or not len_i <= base_cell * _CIZGI_ORNEK_SINIRI:
            return range(count)
        reach = between_reach + 1e-9 * (1.0 + coordinate_scale + len_i)
        steps = max(1, math.ceil(len_i / cell))
        found = set(always)
        for step in range(steps + 1):
            x = a_i[0] + (b_i[0] - a_i[0]) * step / steps
            y = a_i[1] + (b_i[1] - a_i[1]) * step / steps
            keys = _hucre_araligi(x - reach, y - reach, x + reach, y + reach, cell)
            if keys is None:
                return range(count)
            for key in keys:
                found.update(cells.get(key, ()))
        return found

    result = []
    for i, found in partners.items():
        if i % 64 == 0:
            check_cancel()
        if len(found) != 1:
            if izli is not None and izli[i]:
                iz_cift(i, None, "elendi", "ES_SAYISI_BIR_DEGIL", "çizginin tam bir eşi var",
                        olculen=len(found), esik=1,
                        ek={"esler": [str(lines[j][0].handle) for j, _o in found][:20]})
            continue
        j, offset = found[0]
        if j < i or len(partners[j]) != 1:
            if izli is not None and j > i:
                iz_cift(i, j, "elendi", "ES_SAYISI_BIR_DEGIL", "eşin de tam bir eşi var",
                        olculen=len(partners[j]), esik=1)
            continue
        item_i, a_i, b_i, u_i, len_i = lines[i]
        n_i = (-u_i[1], u_i[0])
        # No other selected line strictly between the two faces.
        between = False
        for k in between_candidates(i):
            _item_k, a_k, b_k, u_k, _len_k = lines[k]
            if k in (i, j) or abs(u_i[0] * u_k[1] - u_i[1] * u_k[0]) > sin_lim:
                continue
            off_k = (a_k[0] - a_i[0]) * n_i[0] + (a_k[1] - a_i[1]) * n_i[1]
            if not (min(0.0, offset) + tol < off_k < max(0.0, offset) - tol):
                continue
            s1 = (a_k[0] - a_i[0]) * u_i[0] + (a_k[1] - a_i[1]) * u_i[1]
            s2 = (b_k[0] - a_i[0]) * u_i[0] + (b_k[1] - a_i[1]) * u_i[1]
            if min(s1, s2) < len_i - tol and max(s1, s2) > tol:
                between = True
                if izli is not None:
                    iz_ara = k
                break
        if between:
            if izli is not None:
                iz_cift(i, j, "elendi", "ARADA_CIZGI", "iki yüz arasında seçili katmanda başka paralel çizgi yok",
                        ek={"aradaki": str(lines[iz_ara][0].handle)})
            continue
        _item_j, a_j, b_j, u_j, len_j = lines[j]
        if u_i[0] * u_j[0] + u_i[1] * u_j[1] < 0.0:
            a_j, b_j = b_j, a_j
        s_lo = max(0.0, (a_j[0] - a_i[0]) * u_i[0] + (a_j[1] - a_i[1]) * u_i[1])
        s_hi = min(len_i, (b_j[0] - a_i[0]) * u_i[0] + (b_j[1] - a_i[1]) * u_i[1])
        if s_hi - s_lo <= tol:
            if izli is not None:
                iz_cift(i, j, "elendi", "ORTAK_BOY_YOK", "yüzlerin ortak boyu > tol_uc",
                        olculen=s_hi - s_lo, esik=tol)
            continue
        p0 = (a_i[0] + u_i[0] * s_lo, a_i[1] + u_i[1] * s_lo)
        p1 = (a_i[0] + u_i[0] * s_hi, a_i[1] + u_i[1] * s_hi)
        shift = (n_i[0] * offset, n_i[1] * offset)
        points = (p0, p1, (p1[0] + shift[0], p1[1] + shift[1]), (p0[0] + shift[0], p0[1] + shift[1]))
        if izli is not None:
            iz_cift(i, j, "cift_kuruldu", "ACIK_CIZGI_CIFTI", "iki açık yüz bir dikdörtgen olarak eşlendi",
                    olculen={"kalinlik": abs(offset), "uzunluk": s_hi - s_lo})
        result.append((lines[i][0], lines[j][0], points, abs(offset), s_hi - s_lo, (len_i, len_j)))
    return result


def perdeleri_isle(doc, msp, katmanlar, ayar, duzelt=True, ortak_katmanlar=None,
                   fiziksel_on_kontrol_guvenli=True, fiziksel_on_kontrol_gerekcesi=None,
                   iptal_kontrol=None) -> PerdeAnalizSonucu:
    from pafta.hata import AnalizIptalEdildi
    def check_cancel():
        if iptal_kontrol is not None and iptal_kontrol():
            raise AnalizIptalEdildi(_m("Analiz kullanıcı tarafından iptal edildi"))
    sonuc = PerdeAnalizSonucu()
    if not katmanlar and not ortak_katmanlar:
        return sonuc

    selected = {str(layer).upper() for layer in katmanlar}
    region_sources = getattr(doc, "_bolge_kaynak_insert", {})
    geometries: list[tuple[PerdeBilgi, object]] = []
    iz_ = _iz.etkin()
    adlar = None
    if iz_ is not None:
        adlar = getattr(doc, "_bolge_kaynak_handle", None) or {}
        _iz_hedef_kaynaklari(iz_, _MOTOR, doc, set(katmanlar or ()) | set(ortak_katmanlar or ()),
                             ("LINE", "LWPOLYLINE", "POLYLINE", "HATCH", "INSERT"))
        iz_esik = _iz_oran_esigi()
        iz_blok_cocuklari = {}

        def iz_item_handleleri(item, entity=None):
            return _iz_handleleri(adlar, item.handle, item.kaynak_handle,
                                  str(getattr(getattr(entity, "dxf", None), "handle", "") or "") if entity is not None else "",
                                  item.kaynak_insert_handle,
                                  *(r.get("cocuk_handle", "") for r in item.kaynak_iliskileri))

        def iz_item_noktalari(item):
            return tuple(item.geometri_noktalari) or (item.merkez,)

        def iz_referans(insert):
            blk = insert.block()
            cocuklar = iz_blok_cocuklari.get(id(blk))
            if cocuklar is None or cocuklar[0] is not blk:
                cocuklar = iz_blok_cocuklari[id(blk)] = (
                    blk, tuple(str(e.dxf.get("handle", "")) for e in blk or ()))
            try:
                nokta = (tuple(insert.dxf.insert)[:2],)
            except (AttributeError, TypeError):
                nokta = ()
            return _iz_handleleri(adlar, str(insert.dxf.get("handle", "")), *cocuklar[1]), nokta

        def iz_cocuk(karar, child, insert, child_layer, **alanlar):
            ek = dict(alanlar.pop("ek", None) or {})
            ek.update({"ebeveyn_insert_handle": insert.dxf.handle, "tur": child.dxftype(),
                       "kendi_katmani": str(child.dxf.get("layer", "")), "etkin_katman": child_layer,
                       "katman_devralindi": str(child.dxf.get("layer", "0")).upper() == "0",
                       "gorunmez": _iz_gorunmez(child)})
            _iz_kaydet(iz_, "blok_cocuk", karar, _iz_handleleri(adlar, _iz_kaynak(child), insert.dxf.handle),
                       iz_nokta_ref, ek=ek, **alanlar)
    # Kept boundaries by the grid cells of their points, so that a new one is
    # compared only with boundaries that have a point beside its first point
    # (the comparison itself is unchanged). ``unindexed`` are always compared.
    try:
        geometry_cell = float(ayar.tol_uc) * 64.0
    except (AttributeError, TypeError, ValueError):
        geometry_cell = 0.0
    if not (math.isfinite(geometry_cell) and geometry_cell > 0.0):
        geometry_cell = None
    geometry_cells: dict = {}
    unindexed: list[int] = []

    def same_geometry_candidates(points):
        cells = _ayni_geometri_arama_hucreleri(points, geometry_cell) if geometry_cell else None
        if cells is None:
            return range(len(geometries))
        found = set(unindexed)
        for key in cells:
            found.update(geometry_cells.get(key, ()))
        return sorted(found)

    def keep(item, entity):
        index = len(geometries)
        geometries.append((item, entity))
        if not item.geometri_noktalari:
            return
        cells = _nokta_hucreleri(item.geometri_noktalari, geometry_cell) if geometry_cell else None
        if cells is None:
            unindexed.append(index)
            return
        for key in cells:
            geometry_cells.setdefault(key, []).append(index)

    def block_relevant(name, inherited_layer, visited=frozenset()):
        if name in visited:
            return False
        try:
            block = doc.blocks.get(name)
        except _KRITIK_HATALAR:
            raise
        except Exception:
            return False
        if block is None:   # a reference to a block with no definition holds no geometry
            return False
        visited = visited | {name}
        for index, source in enumerate(block):
            if index % 64 == 0:
                check_cancel()
            layer = inherited_layer if source.dxf.get("layer", "0").upper() == "0" else source.dxf.layer
            if _perde_kaynagi(source) and layer.upper() in selected:
                return True
            if source.dxftype() == "INSERT":
                if layer.upper() in selected or block_relevant(source.dxf.name, layer, visited):
                    return True
        return False

    def source_id(entity, context):
        source = getattr(entity, "source_of_copy", None) or entity
        handle = source.dxf.get("handle", "") or ""
        return ((context or {}).get("kaynak_handle")
                or getattr(doc, "_bolge_kaynak_handle", {}).get(handle) or handle)

    entity_db = getattr(doc, "entitydb", None)

    def analysis_id(entity):
        """Handle of the entity of ``doc`` that ``entity`` was read from, else "".

        A model-space entity is its own; a block child is a transformed copy
        of its definition entity. Only an entity that is this document's own
        under that handle counts (a copy may name an entity of another one).
        """
        if entity_db is None:
            return ""
        for candidate in (entity, getattr(entity, "source_of_copy", None)):
            if candidate is None:
                continue
            handle = str(candidate.dxf.get("handle", "") or "")
            if handle and entity_db.get(handle) is candidate:
                return handle
        return ""

    def add_placement(entries):
        # A verified cycle owns its edges before the label-based open-face
        # search. All other entities keep their original processing order.
        loops = {}
        consumed = set()
        for indices, geometry in _perde_donguleri(entries):
            sources = [(source_id(entries[i][0], entries[i][2]), entries[i][0].dxftype())
                       for i in indices]
            loops[indices[0]] = geometry, sources
            consumed.update(indices[1:])
        for i, (entity, layer, context) in enumerate(entries):
            if i % 64 == 0:
                check_cancel()
            if i not in consumed:
                add_candidate(entity, layer, context, loops.get(i))

    def add_candidate(entity, layer, context, loop):
        source_handle = source_id(entity, context)
        insert_context = dict(context or {}, kaynak_handle=source_handle)
        item = _bilgi_uret(entity, layer, insert_context, loop=loop)
        if item is not None:
            item.analiz_handle = analysis_id(entity)
        if iz_ is not None:
            if item is None:
                _iz_kaydet(iz_, "aday", "elendi",
                           _iz_handleleri(adlar, source_handle, insert_context.get("kaynak_handle", ""),
                                          insert_context.get("kaynak_insert_handle", "")),
                           (),
                           kosul="LWPOLYLINE/POLYLINE: >= 3 sonlu köşe ve kutusu iki yönde > 0; LINE: sonlu ve boyu > 0; "
                                 "HATCH: doğrulanmış dikdörtgen",
                           neden="PERDE_GEOMETRISI_OKUNAMADI",
                           ek={"tur": entity.dxftype(), "katman": layer, "gorunmez": _iz_gorunmez(entity),
                               "bulgu": "yok (sessiz eleme)"})
            else:
                _iz_kaydet(iz_, "aday", "olculdu", iz_item_handleleri(item, entity), iz_item_noktalari(item),
                           kosul=("dünya düzleminde doğrulanmış dikdörtgen: uzun/kısa oranı perde eşiğine göre "
                                  "(pafta.perde.perde_orani_sinifla)" if item.geometri_dogrulandi else
                                  "doğrulanmış dikdörtgen değil: oran sınıfı verilmez"),
                           olculen={"kalinlik": item.kalinlik, "uzunluk": item.uzunluk, "oran": item.oran,
                                    "alan": item.alan},
                           esik=iz_esik if item.geometri_dogrulandi else None,
                           neden=item.sinif,
                           ek={"temsil": (("KAPALI_POLYLINE" if entity.is_closed or item.geometri_dogrulandi
                                          else "ACIK_POLYLINE") if item.tur in ("LWPOLYLINE", "POLYLINE")
                                          else {"HATCH": "HATCH_DIKDORTGEN", "LINE": "TEK_CIZGI"}.get(item.tur, item.tur)),
                               "geometri_dogrulandi": item.geometri_dogrulandi, "gerekce": item.sinif_gerekcesi,
                               "katman": layer, "gorunmez": _iz_gorunmez(entity),
                               "insert_zinciri": item.insert_zinciri, "yerlesim_kimligi": item.yerlesim_kimligi})
        if item is None:
            return
        # Only merge an exact repeated source child/placement or an explicit
        # cross-representation pair. Coincident entities of the same CAD type
        # can be independent members and must retain separate identities.
        if item.geometri_noktalari:
            if geometries:
                check_cancel()
            for position, index in enumerate(same_geometry_candidates(item.geometri_noktalari)):
                if position % 64 == 63:
                    check_cancel()
                old = geometries[index][0]
                if (not old.geometri_noktalari or not _geometri_ayni(item.geometri_noktalari, old.geometri_noktalari)
                        or not _yay_imzasi_ayni(item, old)):
                    continue
                if iz_ is not None:
                    iz_old = old
                old_relations = old.kaynak_iliskileri
                new_relations = item.kaynak_iliskileri
                same_source_child = bool(
                    old.kaynak_handle and old.kaynak_handle == item.kaynak_handle
                )
                old_types = {str(rel.get("temsil") or rel.get("entity_turu", old.tur)).upper() for rel in old_relations}
                new_types = {str(rel.get("temsil") or rel.get("entity_turu", item.tur)).upper() for rel in new_relations}
                closed_types = {"HATCH", "LWPOLYLINE", "POLYLINE", "LINE_LOOP"}
                cross_representation = (
                    old.geometri_dogrulandi and item.geometri_dogrulandi
                    and old_types.isdisjoint(new_types)
                    and old_types <= closed_types and new_types <= closed_types
                )
                if not (same_source_child or cross_representation):
                    if iz_ is not None:
                        _iz_kaydet(iz_, "cakisma", "ayri_tutuldu", iz_item_handleleri(item, entity) + iz_item_handleleri(old),
                                   iz_item_noktalari(item),
                                   kosul="aynı sınır (1e-9 göreli) ve aynı kaynak çocuk ya da kapalı türleri ayrık başka temsil",
                                   olculen={"yeni_turler": sorted(new_types), "tutulan_turler": sorted(old_types)},
                                   neden="AYNI_TURDE_BAGIMSIZ_UYE", ek={"tutulan_handle": old.handle})
                    continue
                known = {
                    (x.get("cocuk_handle"), x.get("ebeveyn_insert_handle"),
                     x.get("yerlesim_kimligi"), x.get("entity_turu"))
                    for x in old_relations
                }
                extra = tuple(
                    x for x in new_relations
                    if (x.get("cocuk_handle"), x.get("ebeveyn_insert_handle"),
                        x.get("yerlesim_kimligi"), x.get("entity_turu")) not in known
                )
                if iz_ is not None:
                    _iz_kaydet(iz_, "cakisma", "birlesti", iz_item_handleleri(item, entity) + iz_item_handleleri(old),
                               iz_item_noktalari(item),
                               kosul="aynı sınır (1e-9 göreli) ve aynı kaynak çocuk ya da kapalı türleri ayrık başka temsil",
                               olculen={"ayni_kaynak_cocuk": same_source_child,
                                        "baska_temsil": cross_representation,
                                        "yeni_turler": sorted(new_types), "tutulan_turler": sorted(old_types)},
                               neden="AYNI_KAYNAK_COCUK" if same_source_child else "BASKA_TEMSIL",
                               ek={"tutulan_handle": old.handle, "eklenen_iliski_sayisi": len(extra)})
                if extra:
                    old.kaynak_iliskileri = old_relations + extra
                return
        if iz_ is not None:
            _iz_kaydet(iz_, "cakisma", "gecti", iz_item_handleleri(item, entity), iz_item_noktalari(item),
                       neden="TUTULDU")
        keep(item, entity)

    model_entries = []
    for entity_index, entity in enumerate(msp):
        if entity_index % 64 == 0:
            check_cancel()
        if _perde_kaynagi(entity) and entity.dxf.layer.upper() in selected:
            if entity.dxftype() == "LINE" and isaretli_mi(entity, etiket=ISARET_PERDE_EKSEN):
                if iz_ is not None:
                    _iz_kaydet(iz_, "modelspace", "atlandi", _iz_handleleri(adlar, entity.dxf.handle), (),
                               neden="SCA_URETTIGI_PERDE_EKSENI")
                continue
            if entity.dxftype() == "HATCH" and _hatch_geometry(entity) is None:
                if iz_ is not None:
                    _iz_kaydet(iz_, "modelspace", "elendi", _iz_handleleri(adlar, entity.dxf.handle), (),
                               kosul="HATCH tek, kapalı, düzlemsel, doğrulanmış dikdörtgen sınır",
                               olculen={"path_sayisi": len(entity.paths)}, neden="PERDE_HATCH_GECERSIZ",
                               ek={"katman": entity.dxf.layer, "gorunmez": _iz_gorunmez(entity)})
                sonuc.bulgular.append(Bulgu("PERDE_HATCH_GECERSIZ", "UYARI", _m("HATCH tek, kapalı, düzlemsel dikdörtgen sınır olarak doğrulanamadı"), handle=entity.dxf.handle))
            else:
                model_entries.append((entity, entity.dxf.layer, region_sources.get(entity.dxf.handle)))
        elif iz_ is not None and str(entity.dxf.get("layer", "")).upper() in selected and entity.dxftype() != "INSERT":
            _iz_kaydet(iz_, "modelspace", "atlandi", _iz_handleleri(adlar, entity.dxf.get("handle", "")), (),
                       kosul="model uzayında seçili perde katmanında yalnız LINE/LWPOLYLINE/POLYLINE/HATCH okunur",
                       olculen=entity.dxftype(), neden="TUR_OKUNMUYOR", ek={"bulgu": "yok"})

    add_placement(model_entries)
    for insert_index, insert in enumerate(msp.query("INSERT")):
        if insert_index % 32 == 0:
            check_cancel()
        if iz_ is not None:
            iz_h_ref, iz_nokta_ref = iz_referans(insert)
        if insert.block() is None:
            # The block definition does not exist: there is nothing to read and
            # nothing to judge relevant. Reported as the unreadable reference it
            # is, with the error ezdxf's own expansion gives for it, once per
            # reference whatever its layer (the shared-layer pass stays quiet).
            _children, _skipped, exc = _ezdxf_cocuklari(insert)
            if iz_ is not None:
                _iz_kaydet(iz_, "blok_secimi", "elendi", iz_h_ref, iz_nokta_ref,
                           kosul="blok tanımı var", olculen={"blok_adi": insert.dxf.name},
                           neden="PERDE_INSERT_DONUSUMU_BASARISIZ" if exc is not None else "BLOK_TANIMSIZ")
            if exc is not None:
                sonuc.bulgular.append(Bulgu("PERDE_INSERT_DONUSUMU_BASARISIZ", "UYARI", _mf("INSERT çocukları güvenle dönüştürülemedi: {0}", exc), handle=insert.dxf.handle))
            continue
        if not block_relevant(insert.dxf.name, insert.dxf.layer):
            if iz_ is not None:
                _iz_kaydet(iz_, "blok_secimi", "atlandi", iz_h_ref, iz_nokta_ref,
                           kosul="blokta (iç içe dahil, katman 0 devralınarak) seçili katmanda LINE/LWPOLYLINE/POLYLINE/HATCH ya da referans var",
                           olculen={"referans_katmani": insert.dxf.layer, "blok_adi": insert.dxf.name},
                           esik={"secili_katmanlar": sorted(selected)}, neden="SECILI_ICERIK_YOK")
            continue
        if not _referans_gecerli(insert):
            if iz_ is not None:
                from pafta.donusum import referans_durumu, GECERLI
                _iz_kaydet(iz_, "blok_donusum", "elendi", iz_h_ref, iz_nokta_ref,
                           kosul="pafta.donusum: blok-WCS matrisi sonlu, tekil değil, içerik 2**12 ulp'den büyük",
                           olculen={"durum": referans_durumu(insert),
                                    "olcek": [insert.dxf.get(a, 1.0) for a in ("xscale", "yscale", "zscale")]},
                           esik={"durum": GECERLI, "cozunurluk_bit": 12}, neden="PERDE_INSERT_GECERSIZ")
            sonuc.bulgular.append(Bulgu("PERDE_INSERT_GECERSIZ", "UYARI", _m("Sıfır veya geçersiz ölçekli INSERT perde geometrisine dönüştürülmedi"), handle=insert.dxf.handle))
            continue
        from ezdxf.xclip import XClip
        if XClip(insert).has_clipping_path:
            if iz_ is not None:
                _iz_kaydet(iz_, "blok_kirpma", "elendi", iz_h_ref, iz_nokta_ref,
                           kosul="referansta XCLIP yok (perde motoru kırpılmış referansı hiç okumaz)",
                           neden="PERDE_INSERT_XCLIP_DESTEKLENMIYOR")
            sonuc.bulgular.append(Bulgu("PERDE_INSERT_XCLIP_DESTEKLENMIYOR", "UYARI", _m("XCLIP içeren INSERT perde analizi dışında bırakıldı"), handle=insert.dxf.handle))
            continue
        if iz_ is not None:
            _iz_kaydet(iz_, "blok_donusum", "gecti", iz_h_ref, iz_nokta_ref,
                       kosul="pafta.donusum: referans dönüşümü kullanılabilir ve XCLIP yok", neden="GECERLI")
        region_context = region_sources.get(insert.dxf.handle)
        placements = _yerlesim_cocuklari(insert, selected)
        for placement_index, (row, col, children, nested, exc) in enumerate(placements):
            if placement_index % 32 == 0:
                check_cancel()
            if region_context:
                insert_context = dict(region_context)
            else:
                insert_context = {
                    "kaynak_insert_handle": insert.dxf.handle,
                    "insert_zinciri": (insert.dxf.handle,),
                }
                if row is not None:
                    insert_context.update(
                        yerlesim_kimligi=f"r{row}:c{col}",
                        yerlesim_satir=row,
                        yerlesim_sutun=col,
                    )
            if exc is not None:
                if iz_ is not None:
                    _iz_kaydet(iz_, "blok_okuma_yolu", "elendi", iz_h_ref, iz_nokta_ref,
                               kosul="yerleşimin çocukları dönüştürülebiliyor", olculen=repr(exc)[:200],
                               neden="PERDE_INSERT_DONUSUMU_BASARISIZ",
                               ek={"yerlesim_kimligi": f"r{row}:c{col}" if row is not None else ""})
                sonuc.bulgular.append(Bulgu("PERDE_INSERT_DONUSUMU_BASARISIZ", "UYARI", _mf("INSERT çocukları güvenle dönüştürülemedi: {0}", exc), handle=insert.dxf.handle))
                continue
            for child, _reason in nested:
                child_layer = insert.dxf.layer if child.dxf.get("layer", "0").upper() == "0" else child.dxf.layer
                if iz_ is not None:
                    iz_cocuk("elendi", child, insert, child_layer, kosul="çocuk güvenle dönüştürülebiliyor",
                             olculen=str(_reason)[:200], neden="PERDE_INSERT_COCUGU_DESTEKLENMIYOR",
                             ek={"bulgu": "var" if child_layer.upper() in selected else "yok (seçili katmanda değil)"})
                if child_layer.upper() in selected:
                    source = getattr(child, "source_of_copy", None) or child
                    sonuc.bulgular.append(Bulgu("PERDE_INSERT_COCUGU_DESTEKLENMIYOR", "UYARI", _mf("INSERT içindeki {0} nesnesi güvenle dönüştürülemedi", child.dxftype()), handle=source.dxf.get("handle") or insert.dxf.handle, detay={"insert_handle": insert.dxf.handle}))
            block_entries = []
            for child_index, child in enumerate(children):
                if child_index % 64 == 0:
                    check_cancel()
                if child.dxftype() == "INSERT":
                    nested_layer = insert.dxf.layer if child.dxf.get("layer", "0").upper() == "0" else child.dxf.layer
                    if nested_layer.upper() in selected or block_relevant(child.dxf.name, nested_layer):
                        if iz_ is not None:
                            iz_cocuk("elendi", child, insert, nested_layer,
                                     kosul="seçili geometri iç içe referansın altında değil",
                                     neden="PERDE_IC_ICE_INSERT_DESTEKLENMIYOR",
                                     ek={"ic_blok_adi": child.dxf.name})
                        source = getattr(child, "source_of_copy", None) or child
                        sonuc.bulgular.append(Bulgu("PERDE_IC_ICE_INSERT_DESTEKLENMIYOR", "UYARI", _m("İç içe INSERT geometrisi perde analizine katılmadı"), handle=source.dxf.get("handle") or insert.dxf.handle, detay={"insert_handle": insert.dxf.handle}))
                    continue
                child_layer = child.dxf.layer
                if child_layer == "0":
                    child_layer = insert.dxf.layer
                if child_layer.upper() not in selected:
                    if iz_ is not None:
                        iz_cocuk("atlandi", child, insert, child_layer,
                                 kosul="çocuğun etkin katmanı (katman \"0\" ise referansınki) seçili",
                                 esik={"secili_katmanlar": sorted(selected)}, neden="KATMAN_SECILI_DEGIL")
                    continue
                if child.dxftype() == "HATCH" and _hatch_geometry(child) is None:
                    if iz_ is not None:
                        iz_cocuk("elendi", child, insert, child_layer,
                                 kosul="HATCH tek, kapalı, düzlemsel, doğrulanmış dikdörtgen sınır",
                                 olculen={"path_sayisi": len(child.paths)}, neden="PERDE_HATCH_GECERSIZ")
                    source = getattr(child, "source_of_copy", None) or child
                    sonuc.bulgular.append(Bulgu("PERDE_HATCH_GECERSIZ", "UYARI", _m("INSERT içindeki HATCH tek, kapalı, düzlemsel dikdörtgen sınır olarak doğrulanamadı"), handle=source.dxf.get("handle") or insert.dxf.handle, detay={"insert_handle": insert.dxf.handle}))
                    continue
                if not _perde_kaynagi(child):
                    if iz_ is not None:
                        iz_cocuk("elendi", child, insert, child_layer,
                                 kosul="seçili perde katmanında yalnız LINE/LWPOLYLINE/POLYLINE/HATCH okunur",
                                 neden="PERDE_INSERT_COCUGU_DESTEKLENMIYOR")
                    source = getattr(child, "source_of_copy", None) or child
                    sonuc.bulgular.append(Bulgu("PERDE_INSERT_COCUGU_DESTEKLENMIYOR", "UYARI", _mf("Seçili perde katmanındaki {0} nesnesi motor tarafından desteklenmiyor", child.dxftype()), handle=source.dxf.get("handle") or insert.dxf.handle, detay={"insert_handle": insert.dxf.handle}))
                    continue
                if iz_ is not None:
                    iz_cocuk("okundu", child, insert, child_layer, neden="SECILI_KATMANDA",
                             ek={"yerlesim_kimligi": f"r{row}:c{col}" if row is not None else ""})
                block_entries.append((child, child_layer, insert_context))
            add_placement(block_entries)

    # Open LINE pairs on the wall layer: two faces, no end caps (P054).
    single_lines = [item for item, _entity in geometries
                    if item.tur == "LINE" and not item.geometri_dogrulandi
                    and item.eksen is not None and not item.insert_zinciri]
    # Two open faces alone do not verify a wall (they may be any parallel
    # edges): a pair is accepted only when an element label whose section
    # sizes equal the face spacing and length lies beside or between them.
    paired = set()
    pairs = _acik_cizgi_ciftleri(single_lines, ayar, iptal_kontrol) if single_lines else []
    labels = []
    per_cm_var = False
    if pairs:
        scale = getattr(ayar, "olcek_modeli", None)
        per_cm = scale.ham_birim_per_cm if scale is not None else None
        per_cm_var = bool(per_cm)
        if per_cm:
            labels = [(x, y, short * per_cm, long * per_cm, text) for x, y, long, short, text in _perde_etiketleri(msp)]
    # Labels by grid cell. A supporting label lies within four thicknesses of
    # the wall (window below), so only the cells around the wall are read; the
    # labels found are tested in their own order, as all of them were.
    try:
        label_cell = 8.0 * float(ayar.kiris_en_max)
    except (AttributeError, TypeError, ValueError):
        label_cell = math.nan
    label_cells = _nokta_izgarasi([(x, y) for x, y, *_rest in labels], label_cell) if labels else None

    def labels_beside(points, thickness, length):
        if label_cells is None:
            return range(len(labels))
        (ax, ay), (bx, by) = points[0], points[1]
        reach = 5.0 * thickness + 1e-9 * (1.0 + abs(ax) + abs(ay) + abs(bx) + abs(by) + length)
        keys = _hucre_araligi(min(ax, bx) - reach, min(ay, by) - reach,
                              max(ax, bx) + reach, max(ay, by) + reach,
                              label_cell, _ETIKET_HUCRE_SINIRI)
        if keys is None:
            return range(len(labels))
        return sorted({position for key in keys for position in label_cells.get(key, ())})

    for pair_index, (first, second, points, thickness, length, face_lengths) in enumerate(pairs):
        if pair_index % 32 == 0:
            check_cancel()
        (ax, ay), (bx, by), _c, (dx, dy) = points
        ux, uy = (bx - ax) / length, (by - ay) / length
        nx, ny = (dx - ax) / thickness, (dy - ay) / thickness
        supporting = []
        # Both label sizes must agree (thickness = spacing, length = face
        # length): wall tags are written beside the wall, so the lateral
        # window reaches three thicknesses past either face (P054).
        for label_index, label_position in enumerate(labels_beside(points, thickness, length)):
            x, y, label_width, label_length, text = labels[label_position]
            if label_index % 256 == 0:
                check_cancel()
            along = (x - ax) * ux + (y - ay) * uy
            across = (x - ax) * nx + (y - ay) * ny
            if (abs(label_width - thickness) <= max(ayar.tol_uc, 0.03 * thickness)
                    and any(abs(label_length - value) <= max(ayar.tol_uc, 0.03 * value)
                            for value in (length, *face_lengths))
                    and -thickness <= along <= length + thickness
                    and -3 * thickness <= across <= 4 * thickness):
                supporting.append(text)
        if iz_ is not None:
            iz_ph = _iz_handleleri(adlar, first.handle, first.kaynak_handle, second.handle, second.kaynak_handle)
            if not supporting:
                _iz_kaydet(iz_, "acik_cizgi_cifti", "elendi", iz_ph, tuple(points),
                           kosul="şeritte (boyca ±1 kalınlık, yanda -3…+4 kalınlık) iki ölçüsü de "
                                 "(kalınlık, boy) max(tol_uc, %3) içinde eşleşen eleman etiketi var",
                           olculen={"kalinlik": thickness, "uzunluk": length, "yuz_boylari": face_lengths,
                                    "okunan_etiket": len(labels)},
                           esik={"tol_uc": ayar.tol_uc, "oran_payi": 0.03},
                           neden="ETIKET_DESTEGI_YOK" if per_cm_var else "OLCEK_MODELI_YOK_ETIKET_OKUNMADI",
                           ek={"bulgu": "yok (sessiz eleme)"})
        if not supporting:
            continue
        classification = perde_orani_sinifla(thickness, length)
        if classification == "PERDE_ADAYI":
            reason = _mf("Perde katmanında eş boylu, uçları açık paralel çizgi çifti; aralığı eşleşen eleman etiketi ({0}) şeritte; en/boy oranı {1}; yalnız geometrik aday", supporting[0], perde_oran_ifadesi())
        else:
            reason = _mf("Perde katmanında eş boylu, uçları açık paralel çizgi çifti; aralığı eşleşen eleman etiketi ({0}) şeritte; oran geometrik perde adaylığı için {1}", supporting[0], perde_oran_alti_ifadesi())
        xs, ys = [pt[0] for pt in points], [pt[1] for pt in points]
        mid = lambda u, v: ((u[0] + v[0]) / 2, (u[1] + v[1]) / 2)
        pair = PerdeBilgi(
            merkez=(sum(xs) / 4, sum(ys) / 4), uzunluk=length, kalinlik=thickness,
            oran=length / thickness, eksen=(mid(points[0], points[3]), mid(points[1], points[2])),
            tur="LINE_PAIR", handle=first.handle, katman=first.katman,
            kaynak_handle=first.kaynak_handle, geometri_dogrulandi=True,
            geometri_noktalari=tuple(points), kutu=(min(xs), min(ys), max(xs), max(ys)),
            alan=thickness * length, sinif=classification or "BELIRSIZ", sinif_gerekcesi=reason,
            kaynak_iliskileri=tuple(first.kaynak_iliskileri) + tuple(second.kaynak_iliskileri),
            analiz_handle=first.analiz_handle,
        )
        if iz_ is not None:
            _iz_kaydet(iz_, "acik_cizgi_cifti", "gecti", iz_ph + _iz_handleleri(adlar, *(
                           r.get("cocuk_handle", "") for r in pair.kaynak_iliskileri)), tuple(points),
                       kosul="etiket destekli açık çizgi çifti; sınıf perde oranından",
                       olculen={"kalinlik": thickness, "uzunluk": length, "oran": length / thickness},
                       esik=iz_esik, neden=pair.sinif, ek={"etiket": supporting[0]})
        paired.update((id(first), id(second)))
        geometries.append((pair, None))
    if paired:
        geometries = [(item, entity) for item, entity in geometries if id(item) not in paired]

    for item_index, (item, _entity) in enumerate(geometries):
        if item_index % 64 == 0:
            check_cancel()
        sonuc.perdeler.append(item)
        if item.eksen is not None and (item.tur == "LINE" or item.geometri_dogrulandi):
            sonuc.eksenler.append(item.eksen)
        if iz_ is not None:
            iz_bulgular = []
            if item.geometri_dogrulandi and not fiziksel_on_kontrol_guvenli:
                iz_bulgular.append("PERDE_FIZIKSEL_OLCU_DEGERLENDIRILEMEDI")
            elif item.geometri_dogrulandi and esik_altinda(item.kalinlik, ayar.perde_min_kalinlik):
                iz_bulgular.append("PERDE_KALINLIK_YETERSIZ")
            if item.geometri_dogrulandi and esik_altinda(item.oran, ayar.perde_min_oran):
                iz_bulgular.append("PERDE_ORAN_YETERSIZ")
            if not item.geometri_dogrulandi:
                iz_bulgular.append("PERDE_GEOMETRI_BELIRSIZ")
            _iz_kaydet(iz_, "sonuc", "dahil", iz_item_handleleri(item), iz_item_noktalari(item),
                       kosul="kalınlık >= perde_min_kalinlik ve oran >= perde_min_oran (yalnız doğrulanmış geometride; "
                             "fiziksel ölçek güvenilir değilse kalınlık karşılaştırılmaz)",
                       olculen={"kalinlik": item.kalinlik, "uzunluk": item.uzunluk, "oran": item.oran,
                                "sinif": item.sinif, "geometri_dogrulandi": item.geometri_dogrulandi},
                       esik={"perde_min_kalinlik": ayar.perde_min_kalinlik, "perde_min_oran": ayar.perde_min_oran,
                             "fiziksel_on_kontrol_guvenli": fiziksel_on_kontrol_guvenli, **iz_esik},
                       neden=item.sinif,
                       ek={"tur": item.tur, "bulgular": iz_bulgular,
                           "eksen_raporlandi": item.eksen is not None and (item.tur == "LINE" or item.geometri_dogrulandi)})

        scale = getattr(ayar, "olcek_modeli", None)
        physical = scale.uzunluk_hamdan_fiziksele if scale is not None else (lambda value: value)
        if item.geometri_dogrulandi and not fiziksel_on_kontrol_guvenli:
            sonuc.bulgular.append(Bulgu(
                "PERDE_FIZIKSEL_OLCU_DEGERLENDIRILEMEDI", "UYARI",
                _m("Perde kalınlığı fiziksel eşiğe göre karşılaştırılmadı; ölçek çelişkili veya bağımsız fiziksel doğrulama için yetersiz."),
                konum=item.merkez, handle=item.handle,
                detay={"kontrol_turu": "DEGERLENDIRILEMEDI", "kalinlik_ham": item.kalinlik,
                       "fiziksel_birim": None, "uygulanabilirlik": "DEGERLENDIRILMEDI",
                       "gerekce": fiziksel_on_kontrol_gerekcesi or _m("Fiziksel ölçek güvenilir değil")},
            ))
        elif item.geometri_dogrulandi and esik_altinda(item.kalinlik, ayar.perde_min_kalinlik):
            sonuc.bulgular.append(Bulgu(
                "PERDE_KALINLIK_YETERSIZ", "UYARI",
                _mf("Geometrik ön tarama: doğrulanmış sınır kalınlığı ({0:.1f} {1}) yazılım içi inceleme eşiğinin ({2:.1f} {3}) altında. Kat yüksekliği, fiziksel eleman türü, süneklik ve uygulanabilir yönetmelik koşulları bilinmediğinden bu bir perde sayımı veya yönetmelik ihlali değildir.", physical(item.kalinlik), ayar.birim, physical(ayar.perde_min_kalinlik), ayar.birim),
                konum=item.merkez, handle=item.handle,
                detay={"kontrol_turu": "GEOMETRIK_ON_TARAMA",
                       "uygulanabilirlik": "DEGERLENDIRILMEDI",
                       "kat_yuksekligi": "BILINMIYOR",
                       "fiziksel_eleman_turu": "ADAY",
                       "uygunluk_sonucu": "DEGERLENDIRILMEDI"},
            ))
        if item.geometri_dogrulandi and esik_altinda(item.oran, ayar.perde_min_oran):
            sonuc.bulgular.append(Bulgu("PERDE_ORAN_YETERSIZ", "UYARI", _mf("Perde adayı en/boy oranı (uzun/kalınlık={0:.2f} < {1:.1f}) sınırının altında; eleman türü ek kanıtla belirlenmeli", item.oran, ayar.perde_min_oran), konum=item.merkez, handle=item.handle))
        if not item.geometri_dogrulandi:
            sonuc.bulgular.append(Bulgu("PERDE_GEOMETRI_BELIRSIZ", "UYARI", item.sinif_gerekcesi or _m("Perde geometrisi kesin doğrulanamadı"), konum=item.merkez, handle=item.handle))

    poly_axes = [
        item.eksen for item, _entity in geometries
        if item.geometri_dogrulandi and item.eksen is not None
        and item.tur in ("LWPOLYLINE", "POLYLINE", "LINE_LOOP", "HATCH")
    ]
    if duzelt and poly_axes:
        uretilenleri_temizle(msp, etiket=ISARET_PERDE_EKSEN)
        appid_tanimla(doc)
        if PERDE_EKSEN_KATMAN not in doc.layers:
            doc.layers.add(PERDE_EKSEN_KATMAN, color=4)
        for p, q in poly_axes:
            line = msp.add_line(p, q, dxfattribs={"layer": PERDE_EKSEN_KATMAN})
            isaretle(line, ISARET_PERDE_EKSEN)

    _ortak_katman_adaylarini_ekle(doc, msp, ortak_katmanlar, sonuc, katmanlar)

    return sonuc


# What the wall engine asks of the shared walker: the reference's own block
# only (a nested reference is reported by the engine, not read), every type
# (unsupported children on a wall layer are findings), nothing hidden. The
# engine has already refused invalid and clipped references by its own rule.
# First without copies: the engine transforms only what lies on the layers it
# reads. ``_BLOK_KOPYALI`` is the walker's own transformation, for a reference
# in which that did not succeed for some entity (the walker converts what a
# non-uniform scale turns into another entity type).
_BLOK_OKUMA = _bg.Politika(azami_derinlik=0, gorunmezleri_atla=False, kirpilmisi_atla=False, kopyasiz=True)
_BLOK_KOPYALI = _bg.Politika(azami_derinlik=0, gorunmezleri_atla=False, kirpilmisi_atla=False)


_OZEL_KOPYA: dict = {}


def _kendi_kopyasi_var(entity):
    """True for an entity class with a ``copy`` of its own. ezdxf marks the
    entities it cannot copy that way (proxy entities, stored tags of unknown
    types); every ordinary entity shares one ``copy``."""
    cls = type(entity)
    known = _OZEL_KOPYA.get(cls)
    if known is None:
        from ezdxf.entities import DXFEntity
        known = _OZEL_KOPYA[cls] = cls.copy is not DXFEntity.copy
    return known


class _EzdxfIcerigi:
    """View of a non-INSERT child for ezdxf's own virtual conversion."""

    def __init__(self, entity, matrix):
        self.entity = entity
        self.matrix = matrix

    def dxftype(self):
        return "INSERT"

    def matrix44(self):
        return self.matrix

    def block(self):
        return (self.entity,)


def _ezdxf_katmanli_icerik(ref, atla, *, ust_matris=None, ust_katman="0", zincir=()):
    """Keep the effective layer while expanding INSERTs ezdxf cannot represent."""
    from ezdxf.explode import virtual_block_reference_entities
    from ezdxf.math.transformtools import InsertTransformationError
    from ezdxf.xclip import XClip

    block = ref.block()
    if block is None:
        # Preserve ezdxf's own error for an undefined block.
        yield from ref.virtual_entities(skipped_entity_callback=atla)
        return
    name = ref.dxf.name.casefold()
    if name in zincir or len(zincir) > _bg.VARSAYILAN.azami_derinlik:
        raise RecursionError("INSERT cycle or depth limit")
    katman = ust_katman if ref.dxf.layer == "0" else ref.dxf.layer
    matrix = ref.matrix44()
    if ust_matris is not None:
        matrix = matrix @ ust_matris
    for source in block:
        if source.dxftype() != "INSERT":
            copies = virtual_block_reference_entities(_EzdxfIcerigi(source, matrix),
                                                       skipped_entity_callback=atla)
        else:
            copy = source.copy()
            try:
                copy.transform(matrix)
            except InsertTransformationError:
                if not XClip(source).has_clipping_path:
                    yield from _ezdxf_katmanli_icerik(source, atla, ust_matris=matrix,
                                                      ust_katman=katman, zincir=(*zincir, name))
                    continue
                # Leave a clipped nested reference to the existing unsupported path.
            except NotImplementedError:
                atla(source, "non transformable")
                continue
            copies = (copy,)
        for entity in copies:
            if entity.dxf.layer == "0":
                entity.dxf.layer = katman
            yield entity


def _ezdxf_cocuklari(ref):
    """(children, skipped, error) of one placement from the fallback expansion."""
    skipped = []

    def atla(entity, reason):
        skipped.append((entity, reason))

    try:
        block = ref.block()
        if block is not None and any(entity.dxftype() == "INSERT" for entity in block):
            children = list(_ezdxf_katmanli_icerik(ref, atla))
            for child in children:
                child.set_source_block_reference(ref)
        else:
            children = list(ref.virtual_entities(skipped_entity_callback=atla))
    except _KRITIK_HATALAR:
        raise
    except Exception as exc:  # noqa: BLE001 - reported by the caller with the reference's handle
        return None, None, exc
    return children, skipped, None


def _yerlesim_cocuklari(insert, layers=None):
    """Yield ``(row, column, children, skipped, error)`` for every placement of a reference.

    ``children`` are the block's own entities in WCS, in block order, with a
    nested reference given as its INSERT (the engine reports it, it is not
    read); ``skipped`` are ``(entity, reason)`` of what could not be
    transformed; ``error`` is the exception that made the whole placement
    unreadable (then the two lists are None). Row and column are one-based
    MINSERT ids, None for a plain reference.

    ``layers``: upper-case names of the layers the caller reads. Children on
    any other effective layer (nested references excepted) are of no use to
    it and are not copied or transformed at all. None: every layer. One known
    difference from transforming everything: an error of an unexpected kind in
    transforming such an unread child used to make the whole placement
    unreadable (``error``); it is not met any more.

    The geometry comes from the shared block walker (``pafta.blok_gezgini``):
    one accumulated matrix, layer inheritance, array cells and source identity
    in one place. Its array cells are ezdxf's own (same cells, same ids, same
    floats, whatever the base point, extrusion or counts), so every reference
    starts there. A placement is still read by ezdxf's own expansion
    (``_ezdxf_cocuklari``) where the walker's events cannot give the report
    the engine makes today:

    * the walker skipped something: it does not say which error it met, and
      the engine reports an expected one per entity but an unexpected one as
      the whole placement being unreadable;
    * the walker refused the reference or one of its cells, or cut the walk
      short (transform validity is judged per cell there, once per reference
      by the engine; an oversized array is expanded by ezdxf);
    * a nested reference that ezdxf cannot transform as an INSERT: ezdxf
      explodes it and the engine reads the pieces today.

    A piece converted under a non-uniform scale (segments of an outline with
    arcs, the ellipse of a circle) is the same entity from both readers; the
    walker also gives it the identity of its source. The reports hold "no
    source" for such pieces today, so that identity is taken off here.
    """
    done = set()
    for policy in (_BLOK_OKUMA, _BLOK_KOPYALI):
        for record in _gezgin_yerlesimleri(insert, layers, policy, done):
            if record is None:    # an entity on a wanted layer needs the walker's own transformation
                break
            yield record
        else:
            return


def _gezgin_yerlesimleri(insert, layers, policy, done):
    """One pass of ``_yerlesim_cocuklari`` under one walker policy.

    Cells in ``done`` are left out; every cell handed over is added to it.
    Under the copy-free policy a single None is yielded, and the pass ends,
    when a wanted entity could not be transformed as it is.
    """
    old_refs = None
    iz_ = _iz.etkin()
    if iz_ is not None:
        iz_h = (str(insert.dxf.get("handle", "")),
                *(str(e.dxf.get("handle", "")) for e in insert.block() or ()))
        try:
            iz_p = (tuple(insert.dxf.insert)[:2],)
        except (AttributeError, TypeError):
            iz_p = ()

        def iz_yol(cell, yol, neden):
            _iz_kaydet(iz_, "blok_okuma_yolu", yol, iz_h, iz_p,
                       kosul="gezgin yerleşimi atlamasız ve dönüştürülebilir iç içe referansla verdi mi",
                       neden=neden,
                       ek={"yerlesim_kimligi": f"r{cell[0]}:c{cell[1]}" if cell is not None else "",
                           "kopyasiz_politika": bool(policy.kopyasiz)})

    def old_reading(cell):
        nonlocal old_refs
        if cell is None:
            return _ezdxf_cocuklari(insert)
        if old_refs is None:
            old_refs = {(row, col): ref for ref, row, col in _insert_placements(insert)}
        return _ezdxf_cocuklari(old_refs[cell])

    def finish(cell, children, matrix, fallback):
        if not fallback:
            for child in children:
                if child.dxftype() != "INSERT":
                    continue
                # ezdxf transformed the nested INSERT itself; when it could not,
                # it handed over the nested block's pieces instead.
                try:
                    child.copy().transform(matrix if matrix is not None else cell_matrix(cell))
                except _KRITIK_HATALAR:
                    raise
                except Exception:  # noqa: BLE001
                    fallback = True
                    break
        done.add(cell)
        row, col = cell if cell is not None else (None, None)
        if iz_ is not None:
            iz_yol(cell, "ezdxf_acilimi" if fallback else "gezgin",
                   "GEZGIN_ATLADI_YA_DA_HUCREYI_REDDETTI" if fallback else "GEZGIN")
        if fallback:
            return (row, col, *old_reading(cell))
        return row, col, children, [], None

    matrices = None

    def cell_matrix(cell):
        nonlocal matrices
        if matrices is None:
            matrices = dict(_bg.hucre_matrisleri(insert, policy))
        return matrices[cell]

    current, children, matrix, fallback, started = None, [], None, False, False
    whole_reference = False
    for event in _bg.blok_yapraklari(insert, policy):
        if isinstance(event, _bg.Atlanan) and not event.zincir and not event.yerlesim:
            whole_reference = True    # the reference itself was refused, or the walk was cut short
            break
        cell = event.yerlesim[0]
        if started and cell != current:
            if current not in done:
                yield finish(current, children, matrix, fallback)
            children, matrix, fallback = [], None, False
        current, started = cell, True
        if cell in done:
            continue
        if isinstance(event, _bg.Atlanan):
            if not event.zincir:
                fallback = True                       # this cell was refused
            elif event.tur == "INSERT":
                children.append(event.nesne)          # nested reference: reported by the engine
            elif event.tur not in ("ATTRIB", "ATTDEF"):
                fallback = True
            continue
        if event.tur in ("ATTRIB", "ATTDEF"):
            continue                                  # ezdxf's expansion never handed these over
        if matrix is None:
            matrix = event.matris
        if fallback:
            continue
        entity = event.nesne
        if layers is not None and event.katman.upper() not in layers:
            if policy.kopyasiz and event.kirpma is None and _kendi_kopyasi_var(entity):
                # An entity ezdxf cannot copy is handed over as its pieces, and
                # those may lie on other layers than the entity itself.
                try:
                    entity.copy()
                except _KRITIK_HATALAR:
                    raise
                except Exception:  # noqa: BLE001 - the copying pass decides what this is
                    if iz_ is not None:
                        iz_yol(cell, "kopyali_gecis", "KOPYALANAMAYAN_NESNE")
                    yield None
                    return
            continue
        if policy.kopyasiz and event.kirpma is None:
            # The definition entity itself: copied and transformed here, as the walker would.
            try:
                copy = entity.copy()
                copy.set_source_of_copy(getattr(entity, "source_of_copy", None) or entity)
                copy.transform(event.matris)
            except _KRITIK_HATALAR:
                raise
            except Exception:  # noqa: BLE001 - the copying pass decides what this is
                if iz_ is not None:
                    iz_yol(cell, "kopyali_gecis", "KOPYASIZ_DONUSUM_BASARISIZ")
                yield None
                return
            entity = copy
        else:
            source = getattr(entity, "source_of_copy", None)
            if source is not None and source.dxftype() != entity.dxftype():
                entity.set_source_of_copy(None)       # converted piece: reported without a source today
        children.append(entity)
    if whole_reference:
        for ref, row, col in _insert_placements(insert):
            if (None if row is None else (row, col)) not in done:
                if iz_ is not None:
                    iz_yol(None if row is None else (row, col), "ezdxf_acilimi",
                           "GEZGIN_REFERANSI_REDDETTI_YA_DA_KESTI")
                yield (row, col, *_ezdxf_cocuklari(ref))
        return
    if started and current not in done:
        yield finish(current, children, matrix, fallback)


def _insert_placements(insert):
    """Yield ezdxf placements with stable one-based MINSERT row/column ids."""
    if insert.mcount <= 1:
        yield insert, None, None
        return
    refs = iter(insert.multi_insert())
    seen = set()
    for row in range(insert.dxf.row_count):
        for col in range(insert.dxf.column_count):
            offset = (col * insert.dxf.column_spacing, row * insert.dxf.row_spacing)
            if offset in seen:  # ezdxf suppresses placements at duplicate offsets.
                continue
            seen.add(offset)
            try:
                ref = next(refs)
            except StopIteration:
                return
            yield ref, row + 1, col + 1
