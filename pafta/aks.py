from bisect import bisect_left, bisect_right
import math
import re
import unicodedata
from collections import defaultdict
from ezdxf import bbox as ezdxf_bbox
from ezdxf.math import Matrix44
from dataclasses import dataclass, field
from ezdxf.enums import TextEntityAlignment

from pafta.hata import AnalizIptalEdildi, Bulgu
from pafta.baglam import section_direction_marker_evidence, source_text_context
from pafta.isaret import appid_tanimla, isaretle, isaretli_mi, uretilenleri_temizle, ISARET_AKS
from pafta.ortak import (
    grupla,
    harf,
    AKS_KATMAN,
    BALON_YC,
    BALON_OFS,
    AKS_UZAMA,
    YAZI_H,
)
from pafta.dil import _m, _mf
from pafta.donusum import referans_gecerli as _referans_gecerli
from pafta import blok_gezgini as _bg
from pafta import iz as _iz
from pafta.hata import KRITIK_HATALAR as _KRITIK_HATALAR, yutulan_hata as _yutulan_hata

# Block references are walked by the shared walker: every definition under a
# reference (no depth limit, as before), invisible entities included, a
# clipped reference left unopened, every reference announced so that the
# reader applies its own rules to it (region, axis-layer content, scale).
_GEZGIN = _bg.Politika(
    azami_derinlik=10 ** 9, gorunmezleri_atla=False, kirpilmisi_atla=True, referanslari_bildir=True,
    kopyasiz=True,   # identity, layer, chain and cell only: coordinates are computed by the reader itself
    turler=frozenset({"LINE", "CIRCLE", "TEXT", "MTEXT", "LWPOLYLINE", "POLYLINE", "ARC", "SPLINE", "HATCH"}))


# Two axis lines are on the same coordinate when they differ by a rounding
# error of the numbers they are stored in. Double precision: 1e-12 relative.
# A drawing whose axis coordinates are all single-precision values (written
# by a single-precision exporter) carries single-precision noise on lines
# drawn at one coordinate (P047: 0.14288043975830078 and 0.14288045465946198
# for one axis and its balloon stub, 1.0e-7 relative); there the bound is two
# units in the last place of a single-precision number. At 1 km in a cm
# drawing that is 0.24 mm, far below any spacing between separate axes.
_AYNI_KOORDINAT_GORELI = 1e-12
_AYNI_KOORDINAT_GORELI_TEK_DUYARLIK = 2.0 ** -22


def _tek_duyarlikli(degerler) -> bool:
    """True when every value is exactly representable in single precision (and there are some)."""
    import struct
    bulundu = False
    for deger in degerler:
        bulundu = True
        try:
            if struct.unpack("f", struct.pack("f", deger))[0] != deger:
                return False
        except (OverflowError, struct.error):
            return False
    return bulundu


class _GezginUyusmazligi(Exception):
    """The walker and the reader's own expansion would not open the same references."""


# Trace stage of each finding code of the source-axis reader (``iz`` records only).
_AKS_IZ_ASAMALARI = {
    "AKS_BOLGE_KAPSAMI_BELIRSIZ": "bolge",
    "AKS_INSERT_DONGUSU": "referans", "AKS_XCLIP_DESTEKLENMIYOR": "referans",
    "AKS_XCLIP_DURUMU_BELIRSIZ": "referans", "AKS_NESTED_INSERT_OKUNAMADI": "referans",
    "AKS_INSERT_BLOK_BULUNAMADI": "referans", "AKS_INSERT_DONUSUMU_GECERSIZ": "referans",
    "AKS_GEOMETRISI_TURU_DESTEKLENMIYOR": "okuma", "AKS_KOORDINAT_GECERSIZ": "cizgi",
    "AKS_EGIK_GEOMETRI_DESTEKLENMIYOR": "cizgi", "AKS_LINE_DEJENER": "cizgi",
}


@dataclass
class AksAnalizSonucu:
    xs: list[float] = field(default_factory=list)
    ys: list[float] = field(default_factory=list)
    aciklik_x: list[float] = field(default_factory=list)
    aciklik_y: list[float] = field(default_factory=list)
    bos_kesisim: int = 0
    dusey_aks_sayisi: int = 0
    yatay_aks_sayisi: int = 0
    bulgular: list[Bulgu] = field(default_factory=list)
    kaynak: str = "tahmin"
    kaynak_akslar: list[dict] = field(default_factory=list)
    kaynak_aks_adaylari: list[dict] = field(default_factory=list)
    tahmini_akslar: list[dict] = field(default_factory=list)
    # Raw source LINE observations can be numerous fragments of a smaller
    # number of geometric axes. Keep both counts explicit.
    kaynak_cizgi_nesne_sayisi: int = 0


def _kapali_balon_donguleri(edges):
    """Find compact, closed LINE loops associated with a short grid label.

    This observes a source annotation symbol; it does not infer a physical
    grid line by itself. Edges may come from different layers, since CAD
    color/layer changes do not break a geometrically closed symbol.
    """
    if not edges:
        return []
    magnitude = max(
        (abs(value) for edge in edges for point in (edge["a"], edge["b"]) for value in point),
        default=1.0,
    )
    tolerance = max(1e-12, magnitude * 1e-10)
    digits = max(0, min(14, int(round(-math.log10(tolerance)))))
    adjacency = defaultdict(list)
    vertices = {}
    normalized = []
    for index, edge in enumerate(edges):
        a = tuple(round(float(value), digits) for value in edge["a"])
        b = tuple(round(float(value), digits) for value in edge["b"])
        if a == b:
            continue
        vertices.setdefault(a, (float(edge["a"][0]), float(edge["a"][1])))
        vertices.setdefault(b, (float(edge["b"][0]), float(edge["b"][1])))
        adjacency[a].append((index, b))
        adjacency[b].append((index, a))
        normalized.append((index, edge, a, b))

    by_index = {index: (edge, a, b) for index, edge, a, b in normalized}
    visited_vertices = set()
    loops = []
    for root in adjacency:
        if root in visited_vertices:
            continue
        stack = [root]
        component_vertices = set()
        component_edges = set()
        visited_vertices.add(root)
        while stack:
            vertex = stack.pop()
            component_vertices.add(vertex)
            for edge_index, neighbor in adjacency[vertex]:
                component_edges.add(edge_index)
                if neighbor not in visited_vertices:
                    visited_vertices.add(neighbor)
                    stack.append(neighbor)
        if not 5 <= len(component_edges) <= 12:
            continue
        if len(component_vertices) != len(component_edges) or any(
            len(adjacency[vertex]) != 2 for vertex in component_vertices
        ):
            continue

        ordered_vertices = []
        used_edges = set()
        start = min(component_vertices)
        current = start
        previous_edge = None
        while True:
            ordered_vertices.append(current)
            options = [(edge_index, neighbor) for edge_index, neighbor in adjacency[current]
                       if edge_index != previous_edge and edge_index not in used_edges]
            if not options:
                break
            edge_index, neighbor = options[0]
            used_edges.add(edge_index)
            previous_edge = edge_index
            current = neighbor
            if current == start:
                break
        if current != start or used_edges != component_edges:
            continue
        points = [vertices[vertex] for vertex in ordered_vertices]
        cx = sum(point[0] for point in points) / len(points)
        cy = sum(point[1] for point in points) / len(points)
        radii = [math.dist((cx, cy), point) for point in points]
        if not radii or min(radii) <= tolerance or max(radii) / min(radii) > 1.35:
            continue
        lengths = [math.dist(points[index], points[(index + 1) % len(points)])
                   for index in range(len(points))]
        mean_length = sum(lengths) / len(lengths)
        if mean_length <= tolerance or max(lengths) / min(lengths) > 1.6:
            continue
        handles = sorted({str(by_index[index][0].get("handle") or "")
                          for index in component_edges
                          if by_index[index][0].get("handle")})
        layers = sorted({str(by_index[index][0].get("layer") or "")
                         for index in component_edges})
        contexts = {by_index[index][0].get("context") for index in component_edges}
        chains = {tuple(by_index[index][0].get("insert_chain") or ())
                  for index in component_edges}
        placements = {str(by_index[index][0].get("placement_id") or "")
                      for index in component_edges}
        if len(contexts) != 1 or len(chains) != 1 or len(placements) != 1:
            continue
        loops.append({
            "center": [cx, cy],
            "radius": sum(radii) / len(radii),
            "vertices": [[x, y] for x, y in points],
            "edge_handles": handles,
            "layers": layers,
            "context": next(iter(contexts)),
            "insert_chain": list(next(iter(chains))),
            "placement_id": next(iter(placements)),
        })
    return loops


def _point_inside_polygon(point, vertices):
    x, y = point
    inside = False
    previous = vertices[-1]
    for current in vertices:
        x1, y1 = previous
        x2, y2 = current
        if (y1 > y) != (y2 > y):
            crossing_x = (x2 - x1) * (y - y1) / (y2 - y1) + x1
            if x < crossing_x:
                inside = not inside
        previous = current
    return inside


_AXIS_LABEL_RE = re.compile(
    r"(?:[A-ZÇĞİÖŞÜ]{1,3}\d{0,3}|\d{1,3})(?:′)?\Z",
    re.IGNORECASE,
)


def _normalize_axis_label(value):
    """Normalize typographic apostrophes while preserving prime as a suffix."""
    normalized = unicodedata.normalize("NFC", str(value).strip())
    for apostrophe in ("'", "’", "ʼ", "＇"):
        normalized = normalized.replace(apostrophe, "′")
    return normalized.upper()


def _is_axis_label(value):
    return bool(_AXIS_LABEL_RE.fullmatch(_normalize_axis_label(value)))


def _yerel_sinir(entity, onbellek=None):
    """Extent of an entity in its own space as ``(lo, hi)``; None when it has none.

    The extent of a block-definition entity does not depend on the reference
    that places it: with ``onbellek`` (one dictionary per read) it is computed
    once per entity instead of once per placement. Only results are kept; a
    failure is raised again at every call, as without the cache.
    """
    if onbellek is not None:
        kayit = onbellek.get(id(entity))
        if kayit is not None and kayit[0] is entity:
            return kayit[1]
    bounds = ezdxf_bbox.extents([entity], fast=True)
    sinir = (bounds.extmin, bounds.extmax) if bounds.has_data else None
    if onbellek is not None:
        onbellek[id(entity)] = (entity, sinir)      # the entity is held so that its id stays its own
    return sinir


def _text_wcs_bounds(entity, matrix, anchor, onbellek=None):
    """Return a conservative transformed text extent; anchor fallback stays explicit."""
    try:
        sinir = _yerel_sinir(entity, onbellek)
        if sinir is None:
            return (anchor[0], anchor[1], anchor[0], anchor[1])
        lo, hi = sinir
        matrices = matrix if isinstance(matrix, (tuple, list)) else (matrix,)
        points = [
            _transform_stack_point((x, y, z), matrices)
                  for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
        xy = [(float(point.x), float(point.y)) for point in points]
        if not all(math.isfinite(value) for point in xy for value in point):
            return (anchor[0], anchor[1], anchor[0], anchor[1])
        return (min(point[0] for point in xy), min(point[1] for point in xy),
                max(point[0] for point in xy), max(point[1] for point in xy))
    except (ValueError, TypeError, AttributeError, ArithmeticError):
        return (anchor[0], anchor[1], anchor[0], anchor[1])


def _transform_stack_point(point, matrices):
    transformed = point
    for matrix in reversed(matrices):
        transformed = matrix.transform(transformed)
    return transformed


def _segment_intersects_aabb(a, b, bounds):
    x0, y0, x1, y1 = bounds
    dx, dy = b[0] - a[0], b[1] - a[1]
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, a[0] - x0), (dx, x1 - a[0]),
                 (-dy, a[1] - y0), (dy, y1 - a[1])):
        # Liang–Barsky's parallel case is exactly zero; a fixed raw-unit
        # epsilon can turn short segments in finely scaled drawings into a
        # parallel miss.
        if p == 0.0:
            if q < 0:
                return False
            continue
        ratio = q / p
        if p < 0:
            t0 = max(t0, ratio)
        else:
            t1 = min(t1, ratio)
        if t0 > t1:
            return False
    return True


def _text_extent_intersects_polygon(bounds, vertices):
    """Match the rendered TEXT/MTEXT footprint, not only its insertion anchor."""
    x0, y0, x1, y1 = bounds
    rect_corners = ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
    if any(_point_inside_polygon(point, vertices) for point in rect_corners):
        return True
    if any(x0 <= x <= x1 and y0 <= y <= y1 for x, y in vertices):
        return True
    return any(_segment_intersects_aabb(vertices[index], vertices[(index + 1) % len(vertices)], bounds)
               for index in range(len(vertices)))


def _axis_bubble_label_pairs(bubbles, region):
    """Build source-labelled grid-axis hypotheses from opposite bubble pairs.

    A paired label is stronger than a bare column-center estimate, but its
    geometry is still a derived reference rather than a source LINE. A region
    is required so annotations from adjacent plans/details cannot be paired
    across the whole modelspace.
    """
    if region is None:
        return []
    x0, y0, x1, y1 = map(float, region)
    grouped = defaultdict(list)
    for bubble in bubbles:
        if _is_axis_label(bubble["label"]):
            grouped[_normalize_axis_label(bubble["label"])].append(bubble)
    result = {}
    for label, items in grouped.items():
        for left_index, first in enumerate(items):
            for second in items[left_index + 1:]:
                ax, ay = first["center"]
                bx, by = second["center"]
                transverse_tol = max(first["radius"], second["radius"]) * 0.35
                if abs(ax - bx) <= transverse_tol and abs(ay - by) > transverse_tol:
                    orientation = "D"
                    coordinate = (ax + bx) / 2.0
                    lo, hi = sorted((ay, by))
                    if not x0 <= coordinate <= x1:
                        continue
                    overlap = max(0.0, min(hi, y1) - max(lo, y0))
                    coverage = overlap / max(y1 - y0, 1e-15)
                elif abs(ay - by) <= transverse_tol and abs(ax - bx) > transverse_tol:
                    orientation = "Y"
                    coordinate = (ay + by) / 2.0
                    lo, hi = sorted((ax, bx))
                    if not y0 <= coordinate <= y1:
                        continue
                    overlap = max(0.0, min(hi, x1) - max(lo, x0))
                    coverage = overlap / max(x1 - x0, 1e-15)
                else:
                    continue
                if coverage < 0.5:
                    continue
                handles = sorted(set(first["edge_handles"] + second["edge_handles"]
                                     + [first["label_handle"], second["label_handle"]]))
                layers = sorted(set(first["layers"] + second["layers"]
                                   + [first["label_layer"], second["label_layer"]]))
                key = (orientation, round(coordinate, 12), round(lo, 12), round(hi, 12), label)
                record = result.setdefault(key, {
                    "yon": orientation,
                    "koordinat": coordinate,
                    "baslangic": lo,
                    "bitis": hi,
                    "etiket": label,
                    "etiket_gosterimleri": sorted({item["label"] for item in items}),
                    "katman": "|".join(layers),
                    "katmanlar": layers,
                    "kaynak_handlelar": [],
                    "etiket_kaynak_handlelar": sorted({first["label_handle"], second["label_handle"]}),
                    "balon_kaynak_handlelar": sorted(set(first["edge_handles"] + second["edge_handles"])),
                    "kaynak_geometri_turu": "KAPALI_COKGEN_BALON_CIFTI",
                    "temsil": "KAYNAK_ETIKETLI_ANNOTASYONDAN_TURETILMIS_REFERANS",
                    "durum": "KAYNAK_ETIKETLI_AKS_REFERANSI",
                    "kanit_sinifi": "IKI_UC_ETIKETI_VE_KAPALI_BALON_ESLESMESI",
                    "analiz_bolgesi_kapsama_orani": coverage,
                    "geometri": ([[coordinate, lo], [coordinate, hi]] if orientation == "D"
                                 else [[lo, coordinate], [hi, coordinate]]),
                    "fiziksel_olcek_dogrulandi": False,
                    "insan_tarafindan_dogrulandi": False,
                    "kaynak_cizgi_olarak_var": False,
                    "gerekce": (
                        _m("Aynı etiketli iki kapalı, kompakt çokgen balon seçili plan bölgesinin "
                        "karşılıklı kenarlarında hizalanıyor. Aradaki çizgi kaynak LINE olarak "
                        "bulunmadı; bu kayıt yalnızca kaynağa dayalı aks referansıdır.")
                    ),
                })
                record["kaynak_handlelar"] = sorted(set(record["kaynak_handlelar"]) | set(handles))
                record["analiz_bolgesi_kapsama_orani"] = max(
                    record["analiz_bolgesi_kapsama_orani"], coverage
                )
    return list(result.values())


def _en_yakin_indis(sirali_dizi, val, tol):
    if not sirali_dizi:
        return None
    idx = bisect_left(sirali_dizi, val)
    adaylar = []
    if idx < len(sirali_dizi):
        adaylar.append(idx)
    if idx > 0:
        adaylar.append(idx - 1)
    en_iyi = None
    en_fark = tol
    for i in adaylar:
        fark = abs(sirali_dizi[i] - val)
        if fark <= en_fark:
            en_fark = fark
            en_iyi = i
    return en_iyi


def _tahmini_aks_kayitlari(yon, koordinatlar, merkezler, kolonlar, tol, etiketler,
                           kiris_adaylari=(), boyut_nesneleri=(), kaynak_aks_adaylari=(),
                           iptal_kontrol=None):
    """Build auditable column-center references without promoting them to source axes."""
    pairs = sorted((float(point[0] if yon == "D" else point[1]), index, point)
                   for index, point in enumerate(merkezler))
    groups = []
    # Bound accumulated floating-point error from rotated polygon centers in
    # ULPs, not with the user/unit-scaled CAD axis spacing tolerance.
    coordinate_numeric_epsilon = 256 * math.ulp(
        max(1.0, max((abs(item[0]) for item in pairs), default=1.0))
    )
    numeric_evidence_epsilon = max(1e-6, coordinate_numeric_epsilon)
    for value, index, point in pairs:
        if index % 128 == 0 and iptal_kontrol is not None and iptal_kontrol():
            raise AnalizIptalEdildi(_m("Aks referansları hazırlanırken analiz iptal edildi"))
        # Estimated center coordinates are not source-axis entities. Never
        # collapse distinct coordinate values by proximity; keep exact repeats
        # together and leave near-parallel references separate for review.
        if not groups or value - groups[-1][0][0] > coordinate_numeric_epsilon:
            groups.append([])
        groups[-1].append((value, index, point))

    result = []
    for axis_index, group in enumerate(groups):
        coordinate = float(koordinatlar[axis_index]) if axis_index < len(koordinatlar) else (
            sum(item[0] for item in group) / len(group)
        )
        members = []
        for _, center_index, point in group:
            column = kolonlar[center_index] if center_index < len(kolonlar) else None
            source_handle = str(getattr(column, "kaynak_handle", "") or "") if column else ""
            analysis_handle = str(getattr(column, "handle", "") or "") if column else ""
            insert_handle = str(getattr(column, "kaynak_insert_handle", "") or "") if column else ""
            members.append({
                "kaynak_handle": source_handle,
                "analiz_handle": analysis_handle,
                "kaynak_insert_handle": insert_handle,
                "insert_zinciri": list(getattr(column, "insert_zinciri", ()) or ()) if column else [],
                "yerlesim_kimligi": str(getattr(column, "yerlesim_kimligi", "") or "") if column else "",
                "merkez_wcs_ham": [float(point[0]), float(point[1])],
                "katman": str(getattr(column, "katman", "") or "") if column else "",
            })
        member_handles = [m["kaynak_handle"] for m in members if m["kaynak_handle"]]
        perpendicular = [m["merkez_wcs_ham"][1 if yon == "D" else 0] for m in members]
        along_span = max(perpendicular) - min(perpendicular) if perpendicular else 0.0
        offsets = [abs(m["merkez_wcs_ham"][0 if yon == "D" else 1] - coordinate) for m in members]
        beam_facts = _aks_kiris_eksen_kanitlari(yon, coordinate, kiris_adaylari)
        dimension_facts = _aks_olcu_kanitlari(yon, coordinate, boyut_nesneleri)
        source_axis_facts = _aks_kaynak_geometri_kanitlari(yon, coordinate, kaynak_aks_adaylari)
        extra_evidence = any(
            fact.get("koordinat_farki_ham", float("inf")) <= numeric_evidence_epsilon
            for fact in beam_facts + dimension_facts
        )
        low_evidence = len(members) <= 1 and not extra_evidence
        result.append({
            "yon": yon,
            "koordinat": coordinate,
            "etiket_tahmini": etiketler[axis_index] if axis_index < len(etiketler) else "",
            "kaynak": "kolon_merkezi",
            "durum": "BELIRSIZ",
            "kanit_sinifi": "DUSUK_KANITLI_REFERANS" if low_evidence else (
                "KOLON_HIZALANMASI_ADAYI" if len(members) > 1 else "BELIRSIZ_EK_GEOMETRI_TANISI"
            ),
            "kaynak_handlelar": sorted(set(member_handles)),
            "destekleyen_kolon_sayisi": len(members),
            "destekleyen_kolonlar": members,
            "geometrik_hizalanma": {
                "koordinat_araligi_ham": [min(m["merkez_wcs_ham"][0 if yon == "D" else 1] for m in members),
                                            max(m["merkez_wcs_ham"][0 if yon == "D" else 1] for m in members)] if members else [],
                "maksimum_koordinat_sapmasi_ham": max(offsets, default=None),
                "eksen_boyu_destek_araligi_ham": along_span,
                "eski_genel_aks_yaklasiklik_esigi_ham": float(tol),
                "eski_esik_bu_tahmini_koordinat_gruplamasinda_kullanildi": False,
                "koordinat_gruplama_yontemi": _m("Yalnız kayan-nokta sayısal gürültüsü seviyesindeki koordinatlar gruplandı; CAD yakınlık eşiği kullanılmadı."),
                "koordinat_gruplama_sayisal_epsiloni_ham": coordinate_numeric_epsilon,
                "geometri_karsilastirma_sayisal_epsiloni_ham": numeric_evidence_epsilon,
                "yorum": _m("Kolon merkezlerinin koordinat grubu; kaynak yapı aksı doğrulaması değildir."),
            },
            "kiris_ekseni_kanitlari": _en_yakin_aks_kanitlari(beam_facts, "koordinat_farki_ham", numeric_evidence_epsilon),
            "kiris_ekseni_tanisal_kayit_adedi": len(beam_facts),
            "olculendirme_kanitlari": _en_yakin_aks_kanitlari(dimension_facts, "koordinat_farki_ham", numeric_evidence_epsilon),
            "olculendirme_tanisal_kayit_adedi": len(dimension_facts),
            "kaynak_aks_geometrisi_kanitlari": _en_yakin_aks_kanitlari(source_axis_facts, "en_yakin_koordinat_farki_ham", numeric_evidence_epsilon),
            "kaynak_aks_tanisal_kayit_adedi": len(source_axis_facts),
            # Only repeated column support is sufficient for the default full
            # span estimate overlay. All singleton references remain opt-in,
            # even when diagnostic geometry happens to be nearby.
            "varsayilan_tam_boy_gorunur": len(members) > 1,
            "belirsizlik_gerekcesi": _m("Tek kolon merkezi ve ek geometrik/kaynak kanıtı yok; düşük kanıtlı referanstır.") if low_evidence else
                _m("Kolon hizalanması ve ek geometrik kayıtlar aday konumunu destekler; yapı aksı olarak bağımsız doğrulanmadı."),
        })
    return result


def _en_yakin_aks_kanitlari(facts, distance_key, epsilon):
    """Keep every numerical coincidence and the five nearest non-coincident facts."""
    exact = [fact for fact in facts if fact.get(distance_key, float("inf")) <= epsilon]
    remaining = [fact for fact in facts if fact.get(distance_key, float("inf")) > epsilon]
    return exact + remaining[:5]


def _kiris_eksen_degerleri(candidate):
    geometry = candidate.get("geometri", {}) if isinstance(candidate, dict) else {}
    if isinstance(geometry, (list, tuple)) and len(geometry) == 2:
        try:
            if all(isinstance(point, (list, tuple)) and len(point) >= 2
                   and all(isinstance(value, (int, float)) for value in point[:2])
                   for point in geometry):
                axis = (float(geometry[0][0]), float(geometry[0][1])), (
                    float(geometry[1][0]), float(geometry[1][1])
                )
                return axis if all(math.isfinite(value) for point in axis for value in point) else None
            first = [(float(p[0]), float(p[1])) for p in geometry[0]]
            second = [(float(p[0]), float(p[1])) for p in geometry[1]]
            if len(first) != 2 or len(second) != 2:
                return None
            direct = math.dist(first[0], second[0]) + math.dist(first[1], second[1])
            crossed = math.dist(first[0], second[1]) + math.dist(first[1], second[0])
            if crossed < direct:
                second.reverse()
            return ((first[0][0] + second[0][0]) / 2, (first[0][1] + second[0][1]) / 2), (
                (first[1][0] + second[1][0]) / 2, (first[1][1] + second[1][1]) / 2
            )
        except (TypeError, ValueError, IndexError):
            return None
    if not isinstance(geometry, dict):
        return None
    axis = geometry.get("eksen") or geometry.get("axis")
    if axis is None:
        start = geometry.get("eksen_baslangic_wcs") or geometry.get("baslangic")
        end = geometry.get("eksen_bitis_wcs") or geometry.get("bitis")
        axis = (start, end) if start is not None and end is not None else None
    if isinstance(axis, (list, tuple)) and len(axis) == 2:
        try:
            p, q = axis
            if not all(math.isfinite(float(value)) for point in (p, q) for value in point[:2]):
                return None
            return (float(p[0]), float(p[1])), (float(q[0]), float(q[1]))
        except (TypeError, ValueError, IndexError):
            return None
    return None


def _aks_kiris_eksen_kanitlari(yon, coordinate, candidates):
    facts = []
    for candidate in candidates or ():
        if not isinstance(candidate, dict):
            continue
        axis = _kiris_eksen_degerleri(candidate)
        if not axis:
            continue
        p, q = axis
        dx, dy = abs(p[0] - q[0]), abs(p[1] - q[1])
        # A zero-length axis has no direction, and an exactly diagonal one (|dx| == |dy|)
        # belongs to neither axis direction: neither is evidence for either (Astra B03).
        # Other directions stay a diagnostic grouping by the dominant component.
        parallel = dy > dx if yon == "D" else dx > dy
        if not parallel:
            continue
        beam_coordinate = (p[0] + q[0]) / 2 if yon == "D" else (p[1] + q[1]) / 2
        facts.append({
            "kaynak_handlelar": list(candidate.get("kaynak_handlelar", candidate.get("kaynak_handle", [])) or []),
            "aday_id": candidate.get("aday_id") or "/".join(map(str, candidate.get("kaynak_handle", []) or [])),
            "eksen_koordinati_ham": beam_coordinate,
            "koordinat_farki_ham": abs(beam_coordinate - coordinate),
            "durum": "TANISAL_KIRIS_GEOMETRISI",
        })
    return sorted(facts, key=lambda fact: fact["koordinat_farki_ham"])[:5]


def _aks_olcu_kanitlari(yon, coordinate, dimensions):
    facts = []
    for entity in dimensions or ():
        try:
            points = [entity.dxf.get(name) for name in ("defpoint", "defpoint2", "defpoint3")]
            points = [point for point in points if point is not None
                      and math.isfinite(float(point.x)) and math.isfinite(float(point.y))]
            offsets = [abs(float(point.x if yon == "D" else point.y) - coordinate)
                       for point in points if point is not None
                       and math.isfinite(float(point.x if yon == "D" else point.y))]
            if not offsets:
                continue
            facts.append({
                "kaynak_handle": str(entity.dxf.get("handle", "") or ""),
                "katman": str(entity.dxf.get("layer", "") or ""),
                "entity_turu": "DIMENSION",
                "koordinat_farki_ham": min(offsets),
                "defpointlar_wcs_varsayimi": [[float(point.x), float(point.y)] for point in points],
                "durum": "TANISAL_OLCU_GEOMETRISI",
            })
        except (AttributeError, TypeError, ValueError):
            continue
    return sorted(facts, key=lambda fact: fact["koordinat_farki_ham"])[:5]


def _aks_kaynak_geometri_kanitlari(yon, coordinate, candidates):
    facts = []
    for candidate in candidates or ():
        if not isinstance(candidate, dict):
            continue
        geometry = candidate.get("geometri")
        points = geometry if isinstance(geometry, (list, tuple)) else candidate.get("noktalar")
        try:
            if not points or len(points) < 2:
                continue
            offsets = [abs(float(point[0 if yon == "D" else 1]) - coordinate)
                       for point in points
                       if math.isfinite(float(point[0 if yon == "D" else 1]))]
            if not offsets:
                continue
            facts.append({
                "kaynak_handle": str(candidate.get("kaynak_handle", "") or ""),
                "entity_turu": candidate.get("tur", ""),
                "en_yakin_koordinat_farki_ham": min(offsets),
                "durum": "SINIFLANDIRILMAMIS_KAYNAK_GEOMETRISI",
            })
        except (TypeError, ValueError, IndexError):
            continue
    return sorted(facts, key=lambda fact: fact["en_yakin_koordinat_farki_ham"])[:5]


def kaynak_akslari_oku(doc, msp, katmanlar, ayar, bolge=None, iptal_kontrol=None,
                       etiket_katman_profili=None, baglamsal_bolge=None,
                       baglamsal_katmanlar=None):
    """Kaynak LINE akslarını ve yalnızca balonla doğrulanan etiketleri oku."""
    selected = {name.upper() for name in katmanlar}
    context_selected = {name.upper() for name in (baglamsal_katmanlar or ())}
    segments = []
    geometry_candidates = []
    balloons = []
    texts = []
    context_line_edges = []
    text_footprints = {}
    findings = []
    reported_nested = set()
    outside_region_lines = []
    read_region = baglamsal_bolge if baglamsal_bolge is not None else bolge
    section_markers = section_direction_marker_evidence(doc, read_region, selected)
    section_marker_handles = {
        str(handle)
        for marker in section_markers
        for handle in marker.get("source_handles", ())
    }
    section_markers_by_handle = {
        str(handle): marker
        for marker in section_markers
        for handle in marker.get("source_handles", ())
    }

    izl = _iz.etkin()

    def warning(code, message, handle=None, **detail):
        findings.append(Bulgu(code, "UYARI", message, handle=handle, detay=detail))
        if izl is not None:
            izl.kaydet("aks", _AKS_IZ_ASAMALARI.get(code, "okuma"), "elendi",
                       handles=tuple(str(h) for h in (handle, *detail.get("insert_zinciri", ())) if h),
                       zincir=detail.get("insert_zinciri"), neden=code, ek=detail)

    def iz_aday(asama, karar, handle, insert_chain, neden=None, **alanlar):
        """Trace record of one candidate (only called with an active tracer)."""
        izl.kaydet("aks", asama, karar, handles=tuple(str(h) for h in (handle, *insert_chain) if h),
                   zincir=list(insert_chain), neden=neden, **alanlar)

    def apply_matrices(point, matrices):
        return _transform_stack_point(point, matrices)

    # The same INSERT is tested by the modelspace pass and again by the
    # top-level block pass; its extents (the whole block) dominated the axis
    # read on G02. Same entity, same transform stack: same answer.
    region_cache = {}
    local_bounds = {}       # entity -> its extent in its own space (the same under every placement)

    def region_intersects(entity, matrices):
        if bolge is None:
            return True
        key = (id(entity), tuple(value for matrix in matrices for value in matrix))
        if key not in region_cache:
            region_cache[key] = (entity, _region_intersects(entity, matrices))
        return region_cache[key][1]

    def _region_intersects(entity, matrices):
        try:
            sinir = _yerel_sinir(entity, local_bounds)
            if sinir is None:
                return None
            lo, hi = sinir
            corners = [
                apply_matrices((x, y, z), matrices)
                for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)
            ]
            coords = [(p.x, p.y) for p in corners]
            if not all(math.isfinite(v) for point in coords for v in point):
                return None
            bx0, by0 = min(p[0] for p in coords), min(p[1] for p in coords)
            bx1, by1 = max(p[0] for p in coords), max(p[1] for p in coords)
            xmin, ymin, xmax, ymax = read_region
            return not (bx1 < xmin or bx0 > xmax or by1 < ymin or by0 > ymax)
        except _KRITIK_HATALAR:
            raise
        except Exception:
            return None

    def block_has_selected_geometry(name, inherited_layer, visited=None):
        """Inspect layer ancestry only; nested geometry itself stays unsupported."""
        visited = set() if visited is None else visited
        key = (name, (inherited_layer or "").upper())
        if key in visited:
            return False
        visited.add(key)
        try:
            block = doc.blocks.get(name)
        except _KRITIK_HATALAR:
            raise
        except Exception:
            return False
        if block is None:
            return False
        for child in block:
            child_layer = inherited_layer if child.dxf.layer.upper() == "0" and inherited_layer else child.dxf.layer
            if child.dxftype() in ("LINE", "LWPOLYLINE", "POLYLINE", "ARC", "SPLINE", "HATCH") and child_layer.upper() in selected:
                return True
            if child.dxftype() == "INSERT" and block_has_selected_geometry(child.dxf.name, child_layer, visited):
                return True
        return False

    def balloon_symbol_line_handles(block, insert_layer):
        """Recognize axis-bubble tick strokes by circular/radial topology.

        A layer/block name is only supporting context: at least two concentric
        circles and three short radial strokes attached to the outer ring are
        required. Returned child handles are annotation strokes, not grid axes.
        """
        if block is None:
            return set()
        tokens = set(re.split(r"[^A-Z0-9]+", f"{block.name} {insert_layer}".upper()))
        axis_context = bool(tokens & {"EJE", "EJES", "AKS", "AXIS", "AXES", "GRID", "GRIDS"})
        symbol_context = bool(tokens & {"SIMBOLO", "SIMBOLOS", "SYMBOL", "SYMBOLS", "BALON", "BUBBLE", "TEXT", "TEXTO"})
        if not (axis_context and symbol_context):
            return set()
        circles = []
        lines = []
        for child in block:
            if child.dxftype() == "CIRCLE":
                center = child.dxf.center
                radius = float(child.dxf.radius)
                if math.isfinite(radius) and radius > 0 and all(math.isfinite(v) for v in center):
                    circles.append(((center.x, center.y), radius))
            elif child.dxftype() == "LINE":
                a, b = child.dxf.start, child.dxf.end
                if all(math.isfinite(v) for p in (a, b) for v in (p.x, p.y)):
                    lines.append((child.dxf.handle, (a.x, a.y), (b.x, b.y)))
        if len(circles) < 2:
            return set()
        # The symbol center/radius come from the largest concentric circle pair.
        outer = max(circles, key=lambda item: item[1])
        center, radius = outer
        concentric = [item for item in circles
                      if math.dist(item[0], center) <= max(radius * 1e-8, 1e-10)]
        if len(concentric) < 2:
            return set()
        radial = []
        for handle, a, b in lines:
            ra, rb = math.dist(a, center), math.dist(b, center)
            lo, hi = sorted((ra, rb))
            # Strokes start at the ring and extend a short relative distance;
            # this is topology/scale-relative, not a fixed coordinate cutoff.
            if (abs(lo - radius) <= max(radius * 1e-6, 1e-10)
                    and hi > radius and hi - radius <= radius * 0.5):
                # Direction from the ring end outward: a LINE drawn the other
                # way round is the same stroke and must give the same angle.
                inner, outer_end = (a, b) if ra <= rb else (b, a)
                radial.append((handle, math.atan2(outer_end[1]-inner[1], outer_end[0]-inner[0])))
        if len(radial) < 3:
            return set()
        directions = []
        for _, angle in radial:
            if all(abs(math.atan2(math.sin(angle - known), math.cos(angle - known)))
                   > math.radians(3) for known in directions):
                directions.append(angle)
        return {handle for handle, _ in radial} if len(directions) >= 3 else set()

    def nested_reference(e, layer, matrices, context, insert_chain, placement_id, insert_ancestry, open_cell,
                         cell_matrices=None):
        """Decide whether a reference met inside a layout is opened and hand over its cells.

        ``open_cell(index, block, matrices, layer, context, chain, placement, symbol_lines, ancestry)``
        receives every cell of the reference in order. ``cell_matrices()`` gives
        the matrix of every cell (the walker's, which are ezdxf's own bit for
        bit); without it the cells are expanded by ezdxf ``multi_insert``.
        """
        in_region = region_intersects(e, matrices)
        if in_region is False:
            return
        if in_region is None:
            warning(
                "AKS_BOLGE_KAPSAMI_BELIRSIZ",
                _m("İç içe INSERT'in analiz bölgesiyle ilişkisi hesaplanamadı; geometri dışlandı."),
                e.dxf.handle,
                insert_zinciri=list(insert_chain) + [e.dxf.handle],
                yerlesim_kimligi=placement_id,
            )
            return
        # The modelspace traversal is only for native model entities;
        # top-level INSERTs are expanded once by the dedicated pass
        # below so their provenance context is not duplicated.
        if context[0] == "MODELSPACE":
            return
        contains_axis_layer = block_has_selected_geometry(e.dxf.name, layer)
        if layer.upper() not in selected and not contains_axis_layer:
            return
        block_name = str(e.dxf.name)
        nested_chain = tuple(insert_chain) + (str(e.dxf.get("handle", "")),)
        if block_name in insert_ancestry:
            if e.dxf.handle not in reported_nested:
                reported_nested.add(e.dxf.handle)
                warning("AKS_INSERT_DONGUSU", _m("Döngüsel INSERT zinciri güvenli biçimde sonlandırıldı."),
                        e.dxf.handle, insert_zinciri=list(nested_chain), blok=block_name)
            return
        try:
            from ezdxf.xclip import XClip
            if XClip(e).has_clipping_path:
                warning("AKS_XCLIP_DESTEKLENMIYOR",
                        _m("XCLIP içeren INSERT aks geometrisi güvenle çözümlenemedi."),
                        e.dxf.handle, insert_zinciri=list(nested_chain), blok=block_name)
                return
        except (AttributeError, ValueError):
            warning("AKS_XCLIP_DURUMU_BELIRSIZ",
                    _m("INSERT kırpma durumu belirlenemedi; iç aks geometrisi dışlandı."),
                    e.dxf.handle, insert_zinciri=list(nested_chain), blok=block_name)
            return
        try:
            block = doc.blocks.get(block_name)
            scales = (float(e.dxf.get("xscale", 1)), float(e.dxf.get("yscale", 1)),
                      float(e.dxf.get("zscale", 1)))
            if block is None or not all(math.isfinite(value) and abs(value) >= 1e-12
                                        for value in scales):
                raise ValueError(_m("missing block or invalid scale"))
            if cell_matrices is None:
                placements = list(e.multi_insert()) if e.mcount > 1 else [e]
                cells = (placement.matrix44() for placement in placements)
            else:
                cells = cell_matrices()
            for placement_index, cell_matrix in enumerate(cells):
                placement_suffix = f"{e.dxf.handle}:{placement_index}"
                child_placement = f"{placement_id}/{placement_suffix}" if placement_id else placement_suffix
                open_cell(placement_index, block, tuple(matrices) + (cell_matrix,), layer,
                          context, nested_chain, child_placement,
                          balloon_symbol_line_handles(block, layer),
                          insert_ancestry + (block_name,))
        except (AnalizIptalEdildi, _GezginUyusmazligi):
            # A cancellation asked for while the nested block is read is not a
            # reading error of this reference: it ends the whole read.
            raise
        except _KRITIK_HATALAR:
            raise
        except Exception as exc:
            warning("AKS_NESTED_INSERT_OKUNAMADI",
                    _m("Nested INSERT dönüşümü çözümlenemedi; kaynak nesne aday olarak dışlandı."),
                    e.dxf.get("handle"), insert_zinciri=list(nested_chain),
                    blok=block_name, hata_turu=type(exc).__name__)

    def collect_entity(e, typ, layer, matrices, context, insert_chain, placement_id, symbol_line_handles):
        """Read one entity that is not a block reference (model space or a block definition)."""
        if typ not in ("LINE", "CIRCLE", "TEXT", "MTEXT"):
            if layer.upper() in selected and typ in ("LWPOLYLINE", "POLYLINE", "ARC", "SPLINE", "HATCH"):
                in_region = region_intersects(e, matrices)
                if in_region is False:
                    return
                if in_region is None:
                    warning(
                        "AKS_BOLGE_KAPSAMI_BELIRSIZ",
                        _m("Desteklenmeyen aks katmanı geometrisinin analiz bölgesiyle ilişkisi hesaplanamadı."),
                        e.dxf.get("handle"),
                        kaynak_tur=typ,
                        kaynak_katman=layer.upper(),
                        insert_zinciri=list(insert_chain),
                        yerlesim_kimligi=placement_id,
                    )
                    return
                geometry_candidates.append({
                    "durum": "AKS_GEOMETRISI_TURU_DESTEKLENMIYOR",
                    "kaynak_handle": e.dxf.get("handle"),
                    "kaynak_tur": typ,
                    "kaynak_katman": layer.upper(),
                    "kaynak_insert_handle": insert_chain[-1] if insert_chain else "",
                    "insert_zinciri": list(insert_chain),
                    "yerlesim_kimligi": placement_id,
                })
                warning(
                    "AKS_GEOMETRISI_TURU_DESTEKLENMIYOR",
                    _m("Seçili aks katmanındaki çizgi dışı geometri aks olarak yorumlanmadı."),
                    e.dxf.get("handle"), kaynak_tur=typ, kaynak_katman=layer.upper(),
                    insert_zinciri=list(insert_chain), yerlesim_kimligi=placement_id,
                )
            return
        if isaretli_mi(e, etiket=ISARET_AKS):
            if izl is not None:
                iz_aday("okuma", "elendi", e.dxf.get("handle"), insert_chain, "SCA_URETIMI",
                        kosul="SCA'nin urettigi aks isaretli nesne okunmaz")
            return
        handle = str(e.dxf.get("handle", ""))
        if layer.upper() in selected and handle in section_marker_handles:
            if izl is not None:
                iz_aday("okuma", "elendi", handle, insert_chain, "KESIT_YONU_SEMBOLU_ADAYI",
                        kosul="kesit yonu sembolunun parcasi aks degil", ek={"tur": typ, "katman": layer.upper()})
            marker = section_markers_by_handle[handle]
            geometry_candidates.append({
                "durum": "KESIT_YONU_SEMBOLU_ADAYI",
                "kaynak_handle": handle,
                "kaynak_tur": typ,
                "kaynak_katman": layer.upper(),
                "sembol_kaynak_handleleri": list(marker["source_handles"]),
                "etiket_handle": marker["label_handle"],
                "etiket": marker["label"],
                "tepe_wcs_ham": list(marker["vertex_wcs_raw"]),
                "kanit": list(marker["evidence"]),
                "kaynak_aksi_degil": True,
                "geometri_kaynakta_korundu": True,
                "insan_tarafindan_dogrulandi": False,
            })
            return
        if typ == "LINE":
            if e.dxf.get("handle") in symbol_line_handles:
                if izl is not None:
                    iz_aday("okuma", "elendi", e.dxf.get("handle"), insert_chain, "AKS_BALON_ISARET_CIZGISI",
                            kosul="balon blogundaki halka/radyal cizgi anotasyondur", ek={"katman": layer.upper()})
                geometry_candidates.append({
                    "durum": "AKS_BALON_ISARET_CIZGISI",
                    "kaynak_handle": e.dxf.get("handle"),
                    "kaynak_tur": typ,
                    "kaynak_katman": layer.upper(),
                    "kaynak_insert_handle": insert_chain[-1] if insert_chain else "",
                    "insert_zinciri": list(insert_chain),
                    "yerlesim_kimligi": placement_id,
                })
                return
            if layer.upper() not in selected | context_selected:
                if izl is not None:
                    iz_aday("okuma", "elendi", e.dxf.get("handle"), insert_chain, "KATMAN_SECILI_DEGIL",
                            kosul="katman aks ya da baglamsal katman listesinde", olculen=layer.upper(),
                            esik=sorted(selected | context_selected))
                return
            a, b = apply_matrices(e.dxf.start, matrices), apply_matrices(e.dxf.end, matrices)
            if not all(math.isfinite(c) for p in (a, b) for c in p):
                warning("AKS_KOORDINAT_GECERSIZ", _m("Seçili aks LINE koordinatları sonlu değil; geometri dışlandı."), e.dxf.handle, kaynak_katman=layer.upper(), insert_zinciri=list(insert_chain), yerlesim_kimligi=placement_id)
                return
            bx0, by0, bx1, by1 = read_region if read_region is not None else (
                -math.inf, -math.inf, math.inf, math.inf
            )
            if not (max(a.x, b.x) < bx0 or min(a.x, b.x) > bx1
                    or max(a.y, b.y) < by0 or min(a.y, b.y) > by1):
                context_line_edges.append({
                    "a": [float(a.x), float(a.y)], "b": [float(b.x), float(b.y)],
                    "handle": str(e.dxf.get("handle", "")), "layer": layer.upper(),
                    "context": context, "insert_chain": tuple(insert_chain),
                    "placement_id": placement_id,
                })
            if bolge is not None:
                xmin, ymin, xmax, ymax = bolge
                if (max(a.x, b.x) < xmin or min(a.x, b.x) > xmax
                        or max(a.y, b.y) < ymin or min(a.y, b.y) > ymax):
                    if baglamsal_bolge is not None:
                        bx0, by0, bx1, by1 = baglamsal_bolge
                        context_overlap = not (
                            max(a.x, b.x) < bx0 or min(a.x, b.x) > bx1
                            or max(a.y, b.y) < by0 or min(a.y, b.y) > by1
                        )
                        dx, dy = b.x-a.x, b.y-a.y
                        length = math.hypot(dx, dy)
                        region_span = (ymax-ymin) if abs(dy) >= abs(dx) else (xmax-xmin)
                        overlap_span = max(
                            0.0,
                            min(max(a.y, b.y), ymax)-max(min(a.y, b.y), ymin)
                            if abs(dy) >= abs(dx)
                            else min(max(a.x, b.x), xmax)-max(min(a.x, b.x), xmin),
                        )
                        if (context_overlap and length > 0 and region_span > 0
                                and overlap_span / region_span >= 0.5
                                and not isaretli_mi(e, etiket=ISARET_AKS)):
                            outside_region_lines.append((e, (a.x, a.y), (b.x, b.y), layer.upper()))
                            if izl is not None:
                                iz_aday("bolge", "baglam_adayi", e.dxf.get("handle"), insert_chain,
                                        "AKS_ANALIZ_BOLGESI_DISI_BAGLAM_ADAYI", geometri=((a.x, a.y), (b.x, b.y)),
                                        kosul="baglam bolgesini kesiyor ve bolge acikliginin >= %50'si boyunca",
                                        olculen=overlap_span / region_span, esik=0.5)
                        elif izl is not None:
                            iz_aday("bolge", "elendi", e.dxf.get("handle"), insert_chain, "BOLGE_DISI",
                                    geometri=((a.x, a.y), (b.x, b.y)),
                                    kosul="analiz bolgesi disi; baglam adayi icin baglam bolgesini kesip "
                                          "bolge acikliginin >= %50'si boyunca uzanmali",
                                    olculen={"baglam_kesisimi": context_overlap,
                                             "oran": overlap_span / region_span if region_span > 0 else None},
                                    esik=0.5)
                    elif izl is not None:
                        iz_aday("bolge", "elendi", e.dxf.get("handle"), insert_chain, "BOLGE_DISI",
                                geometri=((a.x, a.y), (b.x, b.y)), kosul="LINE analiz bolgesini kesiyor",
                                esik=list(bolge))
                    return
            # Other structural roles may contribute only an out-of-region
            # context candidate. Their in-region lines are not promoted to
            # source axes unless the user or automatic role selector also
            # selected that layer for AKS.
            if layer.upper() not in selected:
                if izl is not None:
                    iz_aday("okuma", "elendi", e.dxf.get("handle"), insert_chain, "YALNIZ_BAGLAMSAL_KATMAN",
                            geometri=((a.x, a.y), (b.x, b.y)), kosul="bolge icindeki cizgi aks katmaninda",
                            olculen=layer.upper())
                return
            dx, dy = b.x - a.x, b.y - a.y
            if abs(dx) <= max(abs(dy) * 1e-9, 1e-9) and abs(dy) > 1e-9:
                segments.append(("D", (a.x+b.x)/2, min(a.y,b.y), max(a.y,b.y),
                                 context, layer.upper(), e.dxf.handle, insert_chain, placement_id))
                if izl is not None:
                    iz_aday("cizgi", "aday", e.dxf.handle, insert_chain, "DUSEY",
                            geometri=((a.x, a.y), (b.x, b.y)), kosul="|dx| <= max(|dy|*1e-9, 1e-9)",
                            olculen={"dx": dx, "dy": dy}, ek={"katman": layer.upper(), "yerlesim": placement_id})
            elif abs(dy) <= max(abs(dx) * 1e-9, 1e-9) and abs(dx) > 1e-9:
                segments.append(("Y", (a.y+b.y)/2, min(a.x,b.x), max(a.x,b.x),
                                 context, layer.upper(), e.dxf.handle, insert_chain, placement_id))
                if izl is not None:
                    iz_aday("cizgi", "aday", e.dxf.handle, insert_chain, "YATAY",
                            geometri=((a.x, a.y), (b.x, b.y)), kosul="|dy| <= max(|dx|*1e-9, 1e-9)",
                            olculen={"dx": dx, "dy": dy}, ek={"katman": layer.upper(), "yerlesim": placement_id})
            elif math.hypot(dx, dy) > 1e-9:
                record = {
                    "durum": "EGLI_LINE_DESTEKLENMIYOR",
                    "kaynak_handle": e.dxf.handle,
                    "kaynak_katman": layer.upper(),
                    "baslangic_wcs": [a.x, a.y, a.z],
                    "bitis_wcs": [b.x, b.y, b.z],
                    "uzunluk_xy_ham": math.hypot(dx, dy),
                    "aci_derece": math.degrees(math.atan2(dy, dx)) % 180,
                    "kaynak_insert_handle": insert_chain[-1] if insert_chain else "",
                    "insert_zinciri": list(insert_chain),
                    "yerlesim_kimligi": placement_id,
                }
                geometry_candidates.append(record)
                warning(
                    "AKS_EGIK_GEOMETRI_DESTEKLENMIYOR",
                    _m("Seçili katmandaki eğik LINE aks olarak sınıflandırılmadı."),
                    e.dxf.handle,
                    baslangic_wcs=record["baslangic_wcs"],
                    bitis_wcs=record["bitis_wcs"],
                    kaynak_insert_handle=record["kaynak_insert_handle"],
                    yerlesim_kimligi=placement_id,
                )
            else:
                warning(
                    "AKS_LINE_DEJENER",
                    _m("Sıfıra yakın uzunluktaki aks katmanı LINE nesnesi dışlandı."),
                    e.dxf.handle,
                    kaynak_katman=layer.upper(),
                    insert_zinciri=list(insert_chain),
                    yerlesim_kimligi=placement_id,
                )
        elif typ == "CIRCLE":
            center = apply_matrices(e.ocs().to_wcs(e.dxf.center), matrices)
            pts = [apply_matrices(p, matrices) for p in e.vertices((0, 90, 180, 270))]
            lengths = [math.dist((p.x,p.y,p.z),(center.x,center.y,center.z)) for p in pts]
            if all(math.isfinite(v) for v in (center.x,center.y,center.z,*lengths)) and min(lengths) > 0 and max(lengths)-min(lengths) <= max(lengths)*1e-8 and max(abs(p.z-center.z) for p in pts) <= max(lengths)*1e-8:
                balloons.append((center.x, center.y, sum(lengths)/4, context,
                                 layer.upper(), e.dxf.handle, insert_chain, placement_id,
                                 bool(symbol_line_handles)))
                if izl is not None:
                    iz_aday("balon", "aday", e.dxf.handle, insert_chain, "DAIRE",
                            geometri=(center.x, center.y), olculen=sum(lengths) / 4,
                            ek={"katman": layer.upper(), "sembol_blogu": bool(symbol_line_handles),
                                "yerlesim": placement_id})
            elif izl is not None:
                iz_aday("balon", "elendi", e.dxf.handle, insert_chain, "DAIRE_DONUSUMDE_DAIRE_DEGIL",
                        geometri=(center.x, center.y),
                        kosul="dort yaricap sonlu, > 0, goreli fark <= 1e-8 ve duzlemsel", olculen=lengths)
        else:
            if typ == "TEXT":
                value = e.dxf.text.strip()
                _, pt, _ = e.get_placement()
                pt = e.ocs().to_wcs(pt)
            else:
                value = e.plain_text().strip()
                pt = e.ocs().to_wcs(e.dxf.insert)
            if not _is_axis_label(value):
                return
            p = apply_matrices(pt, matrices)
            if all(math.isfinite(v) for v in (p.x,p.y,p.z)):
                texts.append((p.x,p.y,value,context,layer.upper(),e.dxf.handle,
                              insert_chain,placement_id))
                if izl is not None:
                    iz_aday("etiket", "aday", e.dxf.handle, insert_chain, "AKS_ETIKETI_BICIMI",
                            geometri=(p.x, p.y), olculen=value, ek={"katman": layer.upper(), "yerlesim": placement_id})
                key = (context, tuple(insert_chain), placement_id, str(e.dxf.handle))
                text_footprints[key] = _text_wcs_bounds(e, matrices, (p.x, p.y), local_bounds)

    def collect(layout, matrices, inherited, context, insert_chain=(), placement_id="",
                symbol_line_handles=None, insert_ancestry=()):
        symbol_line_handles = symbol_line_handles or set()
        for entity_index, e in enumerate(layout):
            if entity_index % 128 == 0 and iptal_kontrol is not None and iptal_kontrol():
                raise AnalizIptalEdildi(_m("Kaynak akslar okunurken analiz iptal edildi"))
            typ = e.dxftype()
            layer = inherited if e.dxf.layer.upper() == "0" and inherited else e.dxf.layer
            if typ == "INSERT":
                nested_reference(e, layer, matrices, context, insert_chain, placement_id, insert_ancestry,
                                 lambda _index, *cell: collect(*cell))
                continue
            collect_entity(e, typ, layer, matrices, context, insert_chain, placement_id, symbol_line_handles)

    def walker_events(ins):
        """Walker events of one top-level reference, or None when the reader's
        own expansion must read it.

        The walker supplies which entities lie under the reference, in drawing
        order, with their effective layer, reference chain and array cell. Its
        leaves are the definition entities themselves (``kopyasiz``), so the
        scale factors on the path do not matter: nothing is transformed, split
        or replaced. It is used only where it visits what ``collect`` would:
        * no reference on the path is a copy that still names its source (the
          walker identifies such a reference by the source's handle);
        * the walker opened every reference it met, except clipped ones and
          those that close a cycle (its validity rules are not the ones this
          reader applies below the top level; where they would decide,
          ``collect`` decides). The cycle rule is the same on both sides: a
          block met again below itself is not opened, the top-level block
          included. The depth limit of the policy is never reached.
        """
        if ins.doc is not doc:
            return None
        try:
            events = []
            for event in _bg.blok_yapraklari(ins, _GEZGIN):
                events.append(event)
                if isinstance(event, _bg.Kap):
                    if event.kaynak_handle != str(event.nesne.dxf.get("handle", "")):
                        return None
                elif isinstance(event, _bg.Atlanan):
                    if event.tur != "INSERT":
                        if event.tur != "ATTRIB":
                            return None     # an entity the walker could not hand over: collect reads it
                    elif event.neden not in ("xclip_desteklenmiyor", "dongu_veya_derinlik"):
                        return None
        except _KRITIK_HATALAR:
            raise
        except Exception:  # noqa: BLE001 - whatever the walker cannot read stays with ``collect``
            return None
        return events

    def walker_collect(ins, block, symbol_line_handles, top_ancestry):
        """Read one top-level reference through the shared walker.

        Returns False, with nothing recorded, when the reference has to be read
        by ``collect``. Array cells are the walker's (``hucre_matrisleri``: the
        cells, order and floats of ezdxf ``multi_insert``, without building a
        reference entity per cell). Coordinates are still computed from the
        definition entity and the stack of reference matrices, one matrix per
        level, exactly as ``collect`` does: the product the walker accumulates
        (``Yaprak.matris``) is the same transformation rounded differently, and
        reports must stay byte-stable (see
        testler/test_aks_gezgin_baglantisi.py::test_birikimli_matris_yalniz_yuvarlamada_ayrilir).
        """
        events = walker_events(ins)
        if events is None:
            if izl is not None:
                iz_aday("gezgin", "kendi_okuyucusu", ins.dxf.handle, (), "GEZGIN_KULLANILMADI",
                        kosul="gezgin her referansi acti (kirpilmis/dongu disinda), kopya referans yok")
            return False
        lists = (segments, geometry_candidates, balloons, texts, context_line_edges, findings,
                 outside_region_lines)
        sizes = [len(items) for items in lists]
        footprint_count = len(text_footprints)
        reported_before = set(reported_nested)
        top = str(ins.dxf.handle)
        opened = {}     # (reference chain, array cells) -> how the content of that cell is read

        def cells_of(ref):
            cells = _bg.hucre_matrisleri(ref, _GEZGIN)
            if not cells:
                raise _GezginUyusmazligi()      # the walker would not have opened it either
            return cells

        def open_top():
            for placement_index, (cell, matrix) in enumerate(cells_of(ins)):
                opened[((top,), (cell,))] = (
                    (matrix,), ins.dxf.layer, ("INSERT", ins.dxf.handle, placement_index),
                    f"{ins.dxf.handle}:{placement_index}", symbol_line_handles or set(), top_ancestry)

        def open_nested(event, parent):
            ref = event.nesne
            cells = []

            def cell_matrices():
                cells.extend(cells_of(ref))
                return [matrix for _, matrix in cells]

            def open_cell(placement_index, _block, matrices, layer, context, chain, placement_id,
                          symbol_lines, ancestry):
                if chain != (*event.zincir, event.kaynak_handle):
                    raise _GezginUyusmazligi()
                opened[(chain, (*event.yerlesim, cells[placement_index][0]))] = (
                    matrices, layer, context, placement_id, symbol_lines or set(), ancestry)

            matrices, _, context, placement_id, _, ancestry = parent
            nested_reference(ref, event.katman, matrices, context, event.zincir, placement_id, ancestry, open_cell,
                             cell_matrices)

        try:
            for event_index, event in enumerate(events):
                if event_index % 128 == 0 and iptal_kontrol is not None and iptal_kontrol():
                    raise AnalizIptalEdildi(_m("Kaynak akslar okunurken analiz iptal edildi"))
                if isinstance(event, _bg.Kap):
                    if not event.zincir:
                        open_top()
                    else:
                        parent = opened.get((event.zincir, event.yerlesim))
                        if parent is not None:
                            open_nested(event, parent)
                    continue
                if event.tur in ("INSERT", "ATTRIB", "ATTDEF"):
                    continue
                cell = opened.get((event.zincir, event.yerlesim))
                if cell is None:
                    continue    # under a reference the reader does not open
                # ``kopyasiz``: the leaf is the entity of the block definition itself
                matrices, _, context, placement_id, symbol_lines, _ = cell
                collect_entity(event.nesne, event.tur, event.katman, matrices, context, event.zincir,
                               placement_id, symbol_lines)
        except AnalizIptalEdildi:
            raise
        except _KRITIK_HATALAR:
            raise
        except Exception as hata:  # noqa: BLE001 - collect reads the reference instead and raises what it always raised
            if izl is not None:
                iz_aday("gezgin", "kendi_okuyucusu", ins.dxf.handle, (), "GEZGIN_UYUSMAZLIGI",
                        kosul="gezgin olaylari okuyucunun actigi hucrelerle uyusur",
                        ek={"hata": type(hata).__name__, "geri_alinan_kayit": sum(len(i) - n for i, n in zip(lists, sizes))})
            for items, size in zip(lists, sizes):
                del items[size:]
            for key in list(text_footprints)[footprint_count:]:
                del text_footprints[key]
            reported_nested.intersection_update(reported_before)
            return False
        return True

    collect(msp, (Matrix44(),), None, ("MODELSPACE",))
    for insert_index, ins in enumerate(msp.query("INSERT")):
        if insert_index % 64 == 0 and iptal_kontrol is not None and iptal_kontrol():
            raise AnalizIptalEdildi(_m("Kaynak aks blokları okunurken analiz iptal edildi"))
        insert_layer = ins.dxf.layer
        block = doc.blocks.get(ins.dxf.name)
        symbol_line_handles = balloon_symbol_line_handles(block, insert_layer)
        relevant = (insert_layer.upper() in selected
                    or block_has_selected_geometry(ins.dxf.name, insert_layer)
                    or bool(symbol_line_handles))
        if not relevant:
            continue
        in_region = region_intersects(ins, (Matrix44(),))
        if in_region is False:
            if izl is not None:
                iz_aday("bolge", "elendi", ins.dxf.handle, (), "INSERT_BOLGE_DISI",
                        kosul="INSERT kutusu okuma bolgesini kesiyor", esik=list(read_region))
            continue
        if in_region is None:
            warning(
                "AKS_BOLGE_KAPSAMI_BELIRSIZ",
                _m("INSERT'in analiz bölgesiyle ilişkisi hesaplanamadı; iç geometri dışlandı."),
                ins.dxf.handle,
                insert_zinciri=[ins.dxf.handle],
            )
            continue
        if block is None:
            warning("AKS_INSERT_BLOK_BULUNAMADI", _m("Aks içerebilecek INSERT bloğu bulunamadı."), ins.dxf.handle, blok=ins.dxf.name)
            continue
        scales = (ins.dxf.get("xscale", 1), ins.dxf.get("yscale", 1), ins.dxf.get("zscale", 1))
        if not _referans_gecerli(ins):
            warning(
                "AKS_INSERT_DONUSUMU_GECERSIZ",
                _m("Aks içerebilecek INSERT geçersiz veya sıfıra yakın ölçek nedeniyle okunmadı."),
                ins.dxf.handle,
                insert_zinciri=[ins.dxf.handle],
                olcekler=list(scales),
            )
            continue
        try:
            from ezdxf.xclip import XClip
            if XClip(ins).has_clipping_path:
                warning(
                    "AKS_XCLIP_DESTEKLENMIYOR",
                    _m("XCLIP sınırı çözümlenemediği için INSERT içindeki aks geometrisi okunmadı."),
                    ins.dxf.handle,
                    insert_zinciri=[ins.dxf.handle],
                    blok=ins.dxf.name,
                )
                continue
        except (AttributeError, ValueError):
            warning(
                "AKS_XCLIP_DURUMU_BELIRSIZ",
                _m("INSERT kırpma durumu güvenilir biçimde belirlenemedi; iç geometri okunmadı."),
                ins.dxf.handle,
                insert_zinciri=[ins.dxf.handle],
                blok=ins.dxf.name,
            )
            continue
        refs = ins.multi_insert() if ins.mcount > 1 else (ins,)
        if symbol_line_handles:
            findings.append(Bulgu(
                "AKS_BALON_GEOMETRISI_AYRISTIRILDI", "BILGI",
                _m("Aks balonu bloğundaki halka/radyal çizgiler anotasyon geometrisi olarak ayrıldı; aks çizgisi sayılmadı."),
                handle=ins.dxf.handle,
                detay={"blok": ins.dxf.name, "katman": insert_layer,
                       "balon_cocuk_handlelari": sorted(symbol_line_handles)},
            ))
        # The top-level block is the first name on the path: a reference to it
        # further down closes a cycle and is not opened. (Left out of the
        # ancestry, the block was read once more below itself and every axis
        # line in it was counted twice.)
        top_ancestry = (str(ins.dxf.name),)
        if walker_collect(ins, block, symbol_line_handles, top_ancestry):
            continue
        for placement_index, ref in enumerate(refs):
            placement_id = f"{ins.dxf.handle}:{placement_index}"
            context = ("INSERT", ins.dxf.handle, placement_index)
            collect(block, (ref.matrix44(),), ins.dxf.layer, context,
                    (ins.dxf.handle,), placement_id, symbol_line_handles, top_ancestry)

    polygon_bubbles = []
    loops = _kapali_balon_donguleri(context_line_edges)
    text_loop_matches = defaultdict(list)
    loop_text_matches = []
    for loop_index, loop in enumerate(loops):
        matching_text = []
        for text in texts:
            if text[3] != loop["context"] or not _is_axis_label(text[2]):
                continue
            text_key = (text[3], tuple(text[6]), text[7], str(text[5]))
            footprint = text_footprints.get(text_key, (text[0], text[1], text[0], text[1]))
            if _text_extent_intersects_polygon(footprint, loop["vertices"]):
                matching_text.append(text)
                text_loop_matches[text_key].append(loop_index)
        loop_text_matches.append(matching_text)

    for loop_index, loop in enumerate(loops):
        matching_text = []
        ambiguous_text = []
        for text in loop_text_matches[loop_index]:
            text_key = (text[3], tuple(text[6]), text[7], str(text[5]))
            if len(text_loop_matches[text_key]) == 1:
                matching_text.append(text)
            else:
                ambiguous_text.append(text)
        if ambiguous_text:
            geometry_candidates.append({
                "durum": "AKS_POLIGON_BALONU_METIN_KOMSU_BALONLARDA_BELIRSIZ",
                "kaynak_tur": "CLOSED_LINE_LOOP", "kaynak_handlelar": loop["edge_handles"],
                "merkez_wcs": loop["center"],
                "etiket_aday_handlelari": sorted({str(item[5]) for item in ambiguous_text}),
                "aday_etiketler": sorted({str(item[2]) for item in ambiguous_text}),
                "kaynak_aks": False, "insan_tarafindan_dogrulandi": False,
                "gerekce": _m("Metin kapsamı birden fazla yakın balonla örtüştüğü için etiket ilişkisi belirsiz bırakıldı."),
            })
        if izl is not None:
            izl.kaydet("aks", "poligon_balon", "aday" if len(matching_text) == 1 else "elendi",
                       handles=tuple(loop["edge_handles"]), geometri=loop["center"],
                       kosul="kapali LINE dongusunde tek, baska donguyle paylasilmayan aks etiketi",
                       olculen={"tek": [t[2] for t in matching_text], "paylasilan": [t[2] for t in ambiguous_text]},
                       esik=1, neden=None if len(matching_text) == 1 else (
                           "AKS_POLIGON_BALONU_ETIKETI_BELIRSIZ" if matching_text else "ETIKET_YOK"))
        if len(matching_text) != 1:
            if matching_text:
                geometry_candidates.append({
                    "durum": "AKS_POLIGON_BALONU_ETIKETI_BELIRSIZ",
                    "kaynak_tur": "CLOSED_LINE_LOOP", "kaynak_handlelar": loop["edge_handles"],
                    "kaynak_katmanlar": loop["layers"], "merkez_wcs": loop["center"],
                    "etiket_aday_handlelari": sorted({item[5] for item in matching_text}),
                    "aday_etiketler": sorted({item[2] for item in matching_text}),
                    "kaynak_aks": False, "insan_tarafindan_dogrulandi": False,
                    "gerekce": _m("Kapalı, kompakt LINE döngüsünün içinde birden fazla olası aks etiketi bulundu."),
                })
            continue
        text = matching_text[0]
        bubble = {
            **loop, "label": str(text[2]).strip(), "label_handle": str(text[5]),
            "label_layer": str(text[4]),
        }
        polygon_bubbles.append(bubble)
        geometry_candidates.append({
            "durum": "AKS_KAPALI_COKGEN_BALON_ADAYI",
            "kaynak_tur": "CLOSED_LINE_LOOP", "kaynak_handlelar": loop["edge_handles"],
            "etiket_kaynak_handle": str(text[5]), "etiket": bubble["label"],
            "kaynak_katmanlar": sorted(set(loop["layers"] + [str(text[4])])),
            "merkez_wcs": list(loop["center"]), "yaricap_ham": loop["radius"],
            "tepe_noktalari_wcs": loop["vertices"], "insert_zinciri": loop["insert_chain"],
            "kaynak_aks_cizgisi_bulundu": False,
            "yorum": _m("Etiketli balon sembolü kaynak geometridir; tek başına tam aks çizgisi veya fiziksel açıklık değildir."),
            "insan_tarafindan_dogrulandi": False,
        })
    labelled_bubble_axes = _axis_bubble_label_pairs(polygon_bubbles, bolge)
    geometry_candidates.extend(labelled_bubble_axes)
    if not segments and not geometry_candidates and not findings and not outside_region_lines:
        return None

    # The existing 0.005 continuity tolerance is expressed in the selected
    # analysis-unit coordinate scale. It is not a physical measurement
    # tolerance and is never used to merge overlapping parallel traces.
    coor_tol = ayar.tol_uc * 5e-3

    def coordinate_index(items, coordinate):
        ordered = sorted(items, key=coordinate)
        return [coordinate(item) for item in ordered], ordered

    text_indexes = {}
    for context in {text[3] for text in texts}:
        text_indexes[context] = coordinate_index(
            (text for text in texts if text[3] == context), lambda text: text[0]
        )

    def texts_near(context, x, radius):
        index = text_indexes.get(context)
        if index is None:
            return ()
        xs, ordered = index
        left = bisect_left(xs, x - radius)
        right = bisect_right(xs, x + radius, left)
        return ordered[left:right]

    balloons_by_context = {}
    balloon_max_search_radius = {}
    balloon_max_radius = {}
    for context in {balloon[3] for balloon in balloons}:
        context_balloons = [balloon for balloon in balloons if balloon[3] == context]
        balloons_by_context[context] = coordinate_index(context_balloons, lambda balloon: balloon[0])
        balloon_max_search_radius[context] = max(
            (item[2] + max(coor_tol, item[2] * 0.1) for item in context_balloons), default=0.0
        )
        balloon_max_radius[context] = max((item[2] for item in context_balloons), default=0.0)
    symbol_balloons = coordinate_index(
        (balloon for balloon in balloons if balloon[8]), lambda balloon: balloon[0]
    )
    symbol_max_search_radius = max(
        (item[2] + max(coor_tol, item[2] * 0.1) for item in balloons if item[8]), default=0.0
    )
    symbol_max_radius = max((item[2] for item in balloons if item[8]), default=0.0)
    balloon_order = {id(balloon): index for index, balloon in enumerate(balloons)}
    balloon_text_cache = {}

    def balloon_has_text(balloon):
        cached = balloon_text_cache.get(id(balloon))
        if cached is not None:
            return cached
        bx, by, radius, context, _, _, _, _, is_symbol = balloon
        matches = []
        candidate_contexts = (context, ("MODELSPACE",)) if is_symbol and context != ("MODELSPACE",) else (context,)
        for text_context in candidate_contexts:
            for text in texts_near(text_context, bx, radius):
                x, y, value, _, _, handle, chain, placement = text
                if math.hypot(x-bx, y-by) <= radius:
                    matches.append((value, handle, chain, placement))
        balloon_text_cache[id(balloon)] = tuple(matches)
        return balloon_text_cache[id(balloon)]

    def endpoint_balloon(endpoint, axis_context):
        matches = []
        candidates = []
        exact_index = balloons_by_context.get(axis_context)
        if exact_index is not None:
            candidates.append(exact_index)
        if axis_context == ("MODELSPACE",):
            candidates.append(symbol_balloons)
        for xs, ordered in candidates:
            if not ordered:
                continue
            max_radius = (symbol_max_search_radius if ordered is symbol_balloons[1]
                          else balloon_max_search_radius.get(axis_context, 0.0))
            left = bisect_left(xs, endpoint[0] - max_radius)
            right = bisect_right(xs, endpoint[0] + max_radius, left)
            for balloon in ordered[left:right]:
                bx, by, radius, context, layer, handle, chain, placement, is_symbol = balloon
                context_ok = context == axis_context or (is_symbol and axis_context == ("MODELSPACE",))
                if not context_ok:
                    continue
                if not balloon_has_text(balloon):
                    continue
                distance = math.dist(endpoint, (bx, by))
                if abs(distance - radius) <= max(coor_tol, radius * 0.1):
                    matches.append(balloon)
        matches.sort(key=lambda balloon: balloon_order[id(balloon)])
        return matches

    segment_indexes = {}
    for index, segment in enumerate(segments):
        orient, coord, lo, hi, context, layer, *_ = segment
        key = (context, layer, orient)
        segment_indexes.setdefault(key, []).append((coord, lo, hi, index))
    for key, entries in segment_indexes.items():
        entries.sort(key=lambda entry: (entry[0], entry[1], entry[2], entry[3]))
        segment_indexes[key] = ([entry[0] for entry in entries], entries)

    def segment_has_crossing_peer(segment_index):
        orient, coord, lo, hi, context, layer, handle, _, _ = segments[segment_index]
        same_key = (context, layer, orient)
        same_index = segment_indexes.get(same_key)
        if same_index is not None:
            coordinates, entries = same_index
            start = bisect_left(coordinates, coord - coor_tol)
            stop = bisect_right(coordinates, coord + coor_tol, start)
            for _, other_lo, other_hi, other_index in entries[start:stop]:
                if other_index != segment_index and (
                    abs(hi-other_lo) <= coor_tol or abs(other_hi-lo) <= coor_tol
                ):
                    return True
                # A balloon stub drawn apart from its axis (the dimension
                # chains run through the gap; P047 A-H): the longer collinear
                # line on the same layer is its continuation when the gap is
                # one the component rule below joins (half the longer run).
                if other_index != segment_index and other_hi - other_lo > hi - lo:
                    gap = max(other_lo - hi, lo - other_hi)
                    if 0 < gap <= max((other_hi - other_lo) * 0.5, coor_tol * 2):
                        return True
        perpendicular_key = (context, layer, "Y" if orient == "D" else "D")
        perpendicular_index = segment_indexes.get(perpendicular_key)
        if perpendicular_index is not None:
            coordinates, entries = perpendicular_index
            start = bisect_left(coordinates, lo - coor_tol)
            stop = bisect_right(coordinates, hi + coor_tol, start)
            for other_coord, other_lo, other_hi, _ in entries[start:stop]:
                if other_lo-coor_tol <= coord <= other_hi+coor_tol:
                    return True
        return False

    # A lone line from one labelled balloon with no continuation/intersection
    # is retained as an uncertain annotation fragment, not counted as a full
    # source axis. This conservative test is topological, not length-only.
    retained_segments = []
    for index, segment in enumerate(segments):
        orient, coord, lo, hi, context, layer, handle, chain, placement = segment
        endpoints = ((coord, lo), (coord, hi)) if orient == "D" else ((lo, coord), (hi, coord))
        attached = [endpoint_balloon(point, context) for point in endpoints]
        attached_count = sum(bool(x) for x in attached)
        if attached_count == 1 and not segment_has_crossing_peer(index):
            balloon = (attached[0] or attached[1])[0]
            labels = balloon_has_text(balloon)
            if izl is not None:
                iz_aday("balon_parca", "elendi", handle, chain, "AKS_BALON_PARCA_BELIRSIZ",
                        geometri=endpoints, kosul="tek etiketli balona bagli parca baska aks cizgisiyle devam/kesisir",
                        olculen={"balonlu_uc": attached_count, "devam_kesisim": False}, esik=1,
                        ek={"balon_handle": balloon[5]})
            geometry_candidates.append({
                "durum": "AKS_BALON_BAGLANTILI_PARCA_BELIRSIZ",
                "kaynak_handle": handle, "kaynak_tur": "LINE",
                "kaynak_katman": layer, "baslangic_wcs": list(endpoints[0]),
                "bitis_wcs": list(endpoints[1]),
                "balon_handle": balloon[5], "balon_insert_zinciri": list(balloon[6]),
                "etiket_aday_handlelari": sorted({x[1] for x in labels}),
                "kaynak_insert_handle": chain[-1] if chain else "",
                "insert_zinciri": list(chain), "yerlesim_kimligi": placement,
                "gerekce": _m("Tek etiketli balona bağlı; aynı kaynak bağlamında başka aks çizgisiyle devam/kesişim kanıtı yok."),
            })
            findings.append(Bulgu(
                "AKS_BALON_PARCA_BELIRSIZ", "UYARI",
                _m("Tek etiketli balonla sınırlı çizgi parçası tam kaynak aks sayılmadı; belirsiz geometri adayı olarak korundu."),
                handle=handle,
                detay={"balon_handle": balloon[5], "balon_insert_zinciri": list(balloon[6]),
                       "etiket_handlelari": sorted({x[1] for x in labels}),
                       "kaynak_katman": layer, "yerlesim_kimligi": placement},
            ))
        else:
            retained_segments.append(segment)
            if izl is not None:
                iz_aday("balon_parca", "gecti", handle, chain, None, geometri=endpoints,
                        kosul="balonlu uc sayisi != 1 ya da devam/kesisim var", olculen={"balonlu_uc": attached_count})
    segments = retained_segments
    ayni_koordinat_goreli = (
        _AYNI_KOORDINAT_GORELI_TEK_DUYARLIK
        if _tek_duyarlikli(value for segment in segments for value in segment[1:4])
        else _AYNI_KOORDINAT_GORELI)
    groups = []
    groups_by_context = {}
    for segment in sorted(segments, key=lambda s: (s[0], s[1], s[2], s[3], s[5], s[6])):
        orient, coord, lo, hi, context, layer, handle, insert_chain, placement_id = segment
        # Coincident axis/grid traces are one geometric observation, while
        # retaining all source layers and handles. Nearby axes stay separate.
        group_key = (orient, context)
        indexed_groups = groups_by_context.get(group_key)
        candidate_groups = []
        if indexed_groups is not None:
            group_coordinates, context_groups = indexed_groups
            left = bisect_left(group_coordinates, coord - coor_tol)
            right = bisect_right(group_coordinates, coord + coor_tol, left)
            candidate_groups = context_groups[left:right]
        def same_axis_trace(group):
            coordinate_delta = abs(group['koordinat'] - coord)
            # Close parallel lines whose longitudinal ranges overlap are
            # separate candidates. Slight coordinate drift is joined only
            # where source segments meet end-to-end.
            if coordinate_delta <= max(abs(coord), abs(group['koordinat']), 1.0) * ayni_koordinat_goreli:
                return True
            if layer not in group['katmanlar']:
                return False
            # CD-02: a drifted trace joins only end-to-end. One that overlaps
            # any part of the group lengthwise is a separate parallel line,
            # whichever other part it happens to touch.
            if any(lo < part_hi - coor_tol and hi > part_lo + coor_tol
                   for part_lo, part_hi, _ in group['parts']):
                return False
            return any(
                min(abs(lo - part_hi), abs(hi - part_lo)) <= coor_tol
                for part_lo, part_hi, _ in group['parts']
            )

        def exact_trace(group):
            return abs(group['koordinat'] - coord) <= max(abs(coord), abs(group['koordinat']), 1.0) * ayni_koordinat_goreli

        # The trace on exactly this coordinate wins over a drifted neighbour,
        # so the grouping does not depend on the order of the coordinates
        # (a mirrored drawing gives the same handle sets).
        group = next((g for g in candidate_groups if exact_trace(g) and same_axis_trace(g)), None)
        if group is None:
            group = next((g for g in candidate_groups if same_axis_trace(g)), None)
        if group is None:
            group = {'yon': orient, 'koordinat': coord, 'katman': layer,
                     'katmanlar': {layer},
                     'context': context, 'insert_zinciri': insert_chain,
                     'yerlesim_kimligi': placement_id, 'parts': []}
            groups.append(group)
            if indexed_groups is None:
                groups_by_context[group_key] = ([coord], [group])
            else:
                indexed_groups[0].append(coord)
                indexed_groups[1].append(group)
        group['katmanlar'].add(layer)
        group['parts'].append((lo,hi,handle))
        if izl is not None:
            iz_aday("birlestirme", "aday" if len(group['parts']) == 1 else "eslesti",
                    handle, insert_chain, "YENI_GRUP" if len(group['parts']) == 1 else "AYNI_IZ",
                    geometri=((coord, lo), (coord, hi)) if orient == "D" else ((lo, coord), (hi, coord)),
                    kosul="koordinat farki <= sayi gosterimi yuvarlamasi (1e-12; tek duyarlikta 2^-22) goreli; ya da ayni katmanda uc uca (<= coor_tol)",
                    olculen=abs(group['koordinat'] - coord), esik=coor_tol,
                    ek={"grup_koordinat": group['koordinat'], "grup_parca": len(group['parts'])})
    axes = []
    for group in groups:
        parts = sorted(group['parts'], key=lambda p: (p[0], p[1], p[2]))
        # Bazı paftalarda aynı bloktaki aks çizgileri yazı/çizim boşluklarında
        # parçalıdır; mevcut aralık sezgisini yalnız aynı kaynak bağlamında tut.
        # CD-01: the gap rule works on the union of touching/overlapping
        # parts, and only with the two runs it separates. Splitting a LINE in
        # two or adding a part far away therefore does not regroup anything.
        runs = []
        for lo,hi,handle in parts:
            if runs and lo <= runs[-1][1] + coor_tol:
                runs[-1][1] = max(hi, runs[-1][1])
                runs[-1][2].append(handle)
            else:
                runs.append([lo,hi,[handle]])
        components = []
        gap_limit = coor_tol * 2
        for lo,hi,handles in runs:
            if components:
                previous = components[-1][3]
                local_limit = max(max(previous[1] - previous[0], hi - lo) * 0.5, coor_tol * 2)
                gap_limit = max(gap_limit, local_limit)
                if lo <= components[-1][1] + local_limit:
                    components[-1][1] = max(hi, components[-1][1])
                    components[-1][2].extend(handles)
                    components[-1][3] = (lo, hi)
                    continue
            components.append([lo,hi,list(handles),(lo,hi)])
        components = [c[:3] for c in components]
        if izl is not None:
            for lo, hi, handles in components:
                izl.kaydet("aks", "birlestirme", "bilesen", handles=tuple(handles),
                           kosul="sirali parcalar arasi bosluk <= max(en uzun parca * 0.5, 2*coor_tol)",
                           olculen=[lo, hi], esik=gap_limit,
                           neden="KOLLINEER_PARCA_BAGLAMI_BELIRSIZ" if len(components) > 1 else "KAYNAK_GEOMETRI_ADAYI",
                           geometri=((group['koordinat'], lo), (group['koordinat'], hi)) if group['yon'] == 'D'
                           else ((lo, group['koordinat']), (hi, group['koordinat'])),
                           ek={"yon": group['yon'], "bilesen_sayisi": len(components)})
        for lo,hi,handles in components:
            fragmented = len(components) > 1
            source_handles = sorted(set(handles))
            axes.append({'yon': group['yon'], 'koordinat': group['koordinat'],
                         'baslangic':lo, 'bitis':hi, 'etiket':None,
                         'katman':group['katman'], 'katmanlar':sorted(group['katmanlar']),
                         'kaynak_handlelar':source_handles,
                         'kaynak_cizgi_nesne_sayisi':len(source_handles),
                         'durum': 'KOLLINEER_PARCA_BAGLAMI_BELIRSIZ' if fragmented else 'KAYNAK_GEOMETRI_ADAYI',
                         'kaynak_insert_handle':group['insert_zinciri'][-1] if group['insert_zinciri'] else '',
                         'insert_zinciri':list(group['insert_zinciri']),
                         'yerlesim_kimligi':group['yerlesim_kimligi'],
                         '_kaynak_baglam':group['context']})
        if len(components) > 1:
            findings.append(Bulgu(
                "AKS_KOLLINEER_PARCALAR_BELIRSIZ", "UYARI",
                _m("Aynı doğrultu/koordinattaki çizgiler arasında geometrik devamlılık kanıtı yok; parçalar bir aks olarak birleştirilmedi."),
                handle=group['parts'][0][2] if group['parts'] else None,
                detay={"kaynak_handlelar": sorted({part[2] for part in group['parts']}),
                       "katmanlar": sorted(group['katmanlar']),
                       "koordinat_ham": group['koordinat'],
                       "bilesen_sayisi": len(components),
                       "birlesme_yapildi": False},
            ))

    if bolge is not None and izl is not None:
        xmin, ymin, xmax, ymax = bolge
        for a in axes:
            if not ((a['yon'] == 'D' and xmin <= a['koordinat'] <= xmax
                     and a['bitis'] >= ymin and a['baslangic'] <= ymax)
                    or (a['yon'] == 'Y' and ymin <= a['koordinat'] <= ymax
                        and a['bitis'] >= xmin and a['baslangic'] <= xmax)):
                izl.kaydet("aks", "bolge", "elendi", handles=tuple(a['kaynak_handlelar']), neden="AKS_BOLGE_DISI",
                           kosul="aks koordinati bolgede ve araligi bolgeyi kesiyor",
                           olculen=[a['koordinat'], a['baslangic'], a['bitis']], esik=list(bolge),
                           ek={"yon": a['yon']})
    if bolge is not None:
        xmin, ymin, xmax, ymax = bolge
        axes = [a for a in axes if
                (a['yon'] == 'D' and xmin <= a['koordinat'] <= xmax
                 and a['bitis'] >= ymin and a['baslangic'] <= ymax)
                or (a['yon'] == 'Y' and ymin <= a['koordinat'] <= ymax
                    and a['bitis'] >= xmin and a['baslangic'] <= xmax)]

    def balon_aks_mi(axis, balloon):
        bx, by, r = balloon[:3]
        perpendicular = abs((bx if axis['yon'] == 'D' else by) - axis['koordinat'])
        along = by if axis['yon'] == 'D' else bx
        endpoint_dist = min(abs(along-axis['baslangic']), abs(along-axis['bitis']))
        return (perpendicular <= max(coor_tol, r * 0.1)
                and endpoint_dist <= max(r * 3, (axis['bitis']-axis['baslangic']) * 0.2))

    annotation_profile = {}
    for axis_layer, annotation_layers in (etiket_katman_profili or {}).items():
        if not isinstance(annotation_layers, (tuple, list)) or len(annotation_layers) != 2:
            raise ValueError(_m("Her aks etiketi profil değeri (balon_katmanı, metin_katmanı) ikilisi olmalıdır"))
        balloon_layer, text_layer = annotation_layers
        annotation_profile[str(axis_layer).upper()] = (
            str(balloon_layer).upper(), str(text_layer).upper()
        )

    def annotation_layers(axis):
        # Layer-specific annotation conventions are opt-in caller profiles;
        # geometry and context matching remain the general default.
        return annotation_profile.get(str(axis.get("katman", "")).upper(), (None, None))

    text_axis_matches = defaultdict(set)
    axis_label_data = []
    axes_by_context = defaultdict(list)
    for axis_index, axis in enumerate(axes):
        axes_by_context[axis['_kaynak_baglam']].append((axis_index, axis))
    for axis_index, axis in enumerate(axes):
        labels = set()
        conflict = False
        label_handles = set()
        balloon_handles = set()
        expected_balloon_layer, expected_text_layer = annotation_layers(axis)
        balloon_relations = []
        label_relations = []
        context = axis['_kaynak_baglam']
        eligible_balloons = list(balloons_by_context[context][1]) if context in balloons_by_context else []
        if context == ("MODELSPACE",):
            eligible_balloons.extend(balloon for balloon in symbol_balloons[1]
                                     if balloon[3] != ("MODELSPACE",))
        eligible_balloons.sort(key=lambda balloon: balloon_order[id(balloon)])
        axis_start, axis_end = axis['baslangic'], axis['bitis']
        axis_span = axis_end - axis_start
        max_balloon_radius = max(
            balloon_max_radius.get(context, 0.0),
            symbol_max_radius if context == ("MODELSPACE",) else 0.0,
        )
        along_margin = max(max_balloon_radius * 3, axis_span * 0.2)
        along_index = coordinate_index(
            eligible_balloons, lambda balloon: balloon[1] if axis['yon'] == 'D' else balloon[0]
        )
        along_left = bisect_left(along_index[0], axis_start - along_margin)
        along_right = bisect_right(along_index[0], axis_end + along_margin, along_left)
        for balloon in along_index[1][along_left:along_right]:
            bx, by, r, context, layer, balloon_handle, chain, placement_id, is_symbol = balloon
            context_ok = context == axis['_kaynak_baglam'] or (
                is_symbol and axis['_kaynak_baglam'] == ("MODELSPACE",)
            )
            if not context_ok:
                continue
            if expected_balloon_layer and layer != expected_balloon_layer:
                continue
            if not balon_aks_mi(axis, balloon):
                continue
            balloon_handles.add(balloon_handle)
            # TEXT yerleştirme noktası görsel merkez değil hizalama çapasıdır;
            # aynı kaynak yerleşimi ve AXIS4 katmanı içinde eşleştir.
            candidate_contexts = ((context, ("MODELSPACE",))
                                  if is_symbol and context != ("MODELSPACE",) else (context,))
            candidates = []
            for text_context in candidate_contexts:
                for text in texts_near(text_context, bx, r):
                    x, y, value, _, text_layer, handle, text_chain, text_placement = text
                    if ((not expected_text_layer or text_layer == expected_text_layer)
                            and math.hypot(x-bx, y-by) <= r):
                        candidates.append((value, handle, text_chain, text_placement))
            for _, text_handle, text_chain, text_placement in candidates:
                text_axis_matches[text_handle].add(axis_index)
                label_relations.append((text_handle, text_chain, text_placement))
            if candidates:
                balloon_relations.append((balloon_handle, chain, placement_id, layer))
            if len(candidates) > 1:
                conflict = True
            elif candidates:
                related_axes = [a for _, a in axes_by_context.get(context, ())]
                if is_symbol and context != ("MODELSPACE",):
                    related_axes.extend(a for _, a in axes_by_context.get(("MODELSPACE",), ()))
                if sum(balon_aks_mi(candidate_axis, balloon) for candidate_axis in related_axes) != 1:
                    conflict = True
            labels.update(value for value,_,_,_ in candidates)
            label_handles.update(handle for _,handle,_,_ in candidates)
        axis_label_data.append((labels, conflict, label_handles, balloon_handles,
                                sorted(set(balloon_relations)), sorted(set(label_relations))))

    for axis_index, axis in enumerate(axes):
        labels, conflict, label_handles, balloon_handles, balloon_relations, label_relations = axis_label_data[axis_index]
        reused_handles = sorted(handle for handle in label_handles
                                if len(text_axis_matches[handle]) > 1)
        if reused_handles:
            conflict = True
            findings.append(Bulgu(
                "AKS_ETIKET_ESLESMESI_BELIRSIZ", "UYARI",
                _m("Aynı kaynak yazısı birden fazla aks için olası olduğundan etiket atanmadı."),
                handle=reused_handles[0],
                detay={"text_handlelari": reused_handles,
                       "aks_indisleri": sorted({i for handle in reused_handles
                                                for i in text_axis_matches[handle]})},
            ))
        axis['etiket_aday_handlelar'] = sorted(label_handles)
        axis['balon_kaynak_iliskileri'] = [
            {"kaynak_handle": h, "insert_zinciri": list(chain), "yerlesim_kimligi": placement,
             "kaynak_katman": layer}
            for h, chain, placement, layer in balloon_relations
        ]
        axis['etiket_kaynak_iliskileri'] = [
            {"kaynak_handle": h, "insert_zinciri": list(chain), "yerlesim_kimligi": placement}
            for h, chain, placement in label_relations
        ]
        if izl is not None:
            izl.kaydet("aks", "etiket_atama", "eslesti" if len(labels) == 1 and not conflict else "elendi",
                       handles=tuple(axis['kaynak_handlelar']) + tuple(sorted(label_handles)),
                       geometri=((axis['koordinat'], axis['baslangic']), (axis['koordinat'], axis['bitis']))
                       if axis['yon'] == 'D' else ((axis['baslangic'], axis['koordinat']), (axis['bitis'], axis['koordinat'])),
                       kosul="balon aks ucunda (dik <= max(coor_tol, r*0.1), uc <= max(3r, %20 boy)); balonda tek etiket; "
                             "balon tek aksa ait; yazi baska aksla paylasilmiyor",
                       olculen={"etiketler": sorted(labels), "celiski": conflict, "balonlar": sorted(balloon_handles),
                                "paylasilan_yazi": reused_handles},
                       neden=None if len(labels) == 1 and not conflict else (
                           "AKS_ETIKET_ESLESMESI_BELIRSIZ" if reused_handles else
                           "BALON_YOK" if not balloon_handles else "ETIKET_YOK" if not labels else "CELISKI"),
                       ek={"yon": axis['yon'], "koordinat": axis['koordinat']})
        if len(labels) == 1 and not conflict:
            axis['etiket'] = next(iter(labels))
            axis['etiket_kaynak_handlelar'] = sorted(label_handles)
            axis['balon_kaynak_handlelar'] = sorted(balloon_handles)
        else:
            axis['etiket_kaynak_handlelar'] = []
            axis['balon_kaynak_handlelar'] = sorted(balloon_handles)
    for axis in axes:
        axis.pop('_kaynak_baglam', None)
    for entity, a, b, layer in outside_region_lines:
        length = math.dist(a, b)
        label_candidates = []
        ux, uy = ((b[0]-a[0])/length, (b[1]-a[1])/length) if length else (0.0, 0.0)
        for x, y, value, _context, text_layer, handle, chain, placement in texts:
            # Outside-region labels are contextual evidence only. Associate
            # them using their own text height, not a fraction of a long grid
            # line (which otherwise collects unrelated dimensions and tags).
            if _context != ("MODELSPACE",):
                continue
            source_text = doc.entitydb.get(handle)
            if source_text is None:
                continue
            try:
                text_height = float(
                    source_text.dxf.get("height", 0.0)
                    if source_text.dxftype() == "TEXT"
                    else source_text.dxf.get("char_height", 0.0)
                )
            except (AttributeError, TypeError, ValueError):
                continue
            if not math.isfinite(text_height) or text_height <= 0:
                continue
            search_distance = 2.0 * text_height
            projection = (x-a[0])*ux + (y-a[1])*uy
            if projection < -search_distance or projection > length + search_distance:
                continue
            distance = abs((x-a[0])*(-uy) + (y-a[1])*ux)
            if distance <= search_distance:
                label_candidates.append({
                    "kaynak_handle": handle, "metin": value,
                    "katman": text_layer, "wcs": [x, y],
                    "yazi_baglam_turu": source_text_context(value),
                    "eksen_dogrultusuna_dik_uzaklik_ham": distance,
                    "insert_zinciri": list(chain), "yerlesim_kimligi": placement,
                })
        x0, y0, x1, y1 = bolge
        distance = math.hypot(
            max(x0-max(a[0], b[0]), 0.0, min(a[0], b[0])-x1),
            max(y0-max(a[1], b[1]), 0.0, min(a[1], b[1])-y1),
        )
        candidate = {
            "durum": "AKS_ANALIZ_BOLGESI_DISI_BAGLAM_ADAYI",
            "kaynak_tur": "LINE", "kaynak_handle": str(entity.dxf.get("handle", "")),
            "kaynak_katman": layer, "baslangic_wcs": list(a), "bitis_wcs": list(b),
            "uzunluk_xy_ham": length, "analiz_bolgesi_dis_uzaklik_ham": distance,
            "baglamsal_okuma_bolgesi": list(baglamsal_bolge),
            "etiket_adaylari": sorted(label_candidates, key=lambda item: item["eksen_dogrultusuna_dik_uzaklik_ham"]),
            "sayim_durumu": "KAYNAK_AKS_SAYILMADI",
            "gerekce": (
                _m("Kaynak aks katmanındaki çizgi seçilen analiz bölgesinin dışında, fakat aynı plan için "
                "türetilen dar bağlam okuma alanında ve plan açıklığı boyunca uzanıyor. Geometri/etiket "
                "ilişkisi aday olarak saklandı; komşu planı dışlamak ve gerçek aksı doğrulamak için "
                "kaynak balon/etiket veya taşıyıcı hizası ayrıca incelenmeli.")
            ),
        }
        geometry_candidates.append(candidate)
        findings.append(Bulgu(
            "AKS_ANALIZ_BOLGESI_DISI_BAGLAM_ADAYI", "UYARI",
            _m("Seçili planın dışında kalan kaynak aks geometrisi bağlamsal inceleme adayı olarak korundu; kaynak aks sayısına eklenmedi."),
            handle=entity.dxf.get("handle"),
            konum=[(a[0]+b[0])/2, (a[1]+b[1])/2],
            detay={"analiz_bolgesi_dis_uzaklik_ham": distance,
                   "etiket_adayi_sayisi": len(label_candidates)},
        ))
    sonuc = AksAnalizSonucu(kaynak="kaynak", kaynak_akslar=axes,
                            kaynak_aks_adaylari=geometry_candidates,
                            bulgular=findings,
                            kaynak_cizgi_nesne_sayisi=len({
                                (handle, tuple(axis.get("insert_zinciri", ())),
                                 axis.get("yerlesim_kimligi", ""))
                                for axis in axes for handle in axis.get("kaynak_handlelar", ())
                            }))
    def coordinate_positions(orientation):
        coordinates = sorted(float(a['koordinat']) for a in axes if a['yon'] == orientation)
        unique = []
        for value in coordinates:
            if not unique or abs(value - unique[-1]) > max(abs(value), abs(unique[-1]), 1.0) * 1e-12:
                unique.append(value)
        return unique

    # Counts describe distinct source-geometry coordinate alignments; raw
    # disconnected components remain in kaynak_akslar with explicit status.
    sonuc.xs = coordinate_positions("D")
    sonuc.ys = coordinate_positions("Y")
    sonuc.dusey_aks_sayisi, sonuc.yatay_aks_sayisi = len(sonuc.xs), len(sonuc.ys)
    sonuc.aciklik_x = [round(b-a,1) for a,b in zip(sonuc.xs,sonuc.xs[1:])]
    sonuc.aciklik_y = [round(b-a,1) for a,b in zip(sonuc.ys,sonuc.ys[1:])]
    for a in axes:
        if a['etiket'] is None:
            sonuc.bulgular.append(Bulgu(
                "AKS_ETIKETI_BELIRSIZ", "UYARI",
                _m("Kaynak aks etiketi güvenilir biçimde eşleştirilemedi."),
                konum=(a['koordinat'], a['baslangic']) if a['yon']=="D" else (a['baslangic'], a['koordinat']),
                detay={"kaynak_handlelar": a["kaynak_handlelar"],
                       "insert_zinciri": a["insert_zinciri"],
                       "yerlesim_kimligi": a["yerlesim_kimligi"],
                       "etiket_aday_handlelar": a.get("etiket_aday_handlelar", [])},
            ))
    return sonuc


def akslari_isle(
    doc,
    msp,
    merkezler,
    ayar,
    duzelt=True,
    aks_katman="AKS_TAHMIN",
    kolonlar=None,
    kiris_adaylari=(),
    boyut_nesneleri=(),
    kaynak_aks_adaylari=(),
    iptal_kontrol=None,
) -> AksAnalizSonucu:
    sonuc = AksAnalizSonucu()
    izl = _iz.etkin()
    if not merkezler:
        if izl is not None:
            izl.kaydet("aks", "tahmin", "durdu", neden="AKS_KOLON_YOK", kosul="en az bir kolon merkezi", olculen=0)
        sonuc.bulgular.append(
            Bulgu("AKS_KOLON_YOK", "HATA", _m("Aks üretimi için kolon merkezi bulunamadı"))
        )
        return sonuc

    tol_aks = ayar.tol_aks
    carpan = ayar.tol_uc
    balon_yc = BALON_YC * carpan
    balon_ofs = BALON_OFS * carpan
    aks_uzama = AKS_UZAMA * carpan
    yazi_h = YAZI_H * carpan

    if duzelt:
        uretilenleri_temizle(msp, etiket=ISARET_AKS)
        appid_tanimla(doc)

    # Source axes continue to use their own reader and merge policy. These
    # estimates use source-column centers only and preserve close coordinates.
    kolonlar = list(kolonlar or [])
    xs_groups = _tahmini_aks_kayitlari("D", [], merkezler, kolonlar, tol_aks, [], iptal_kontrol=iptal_kontrol)
    ys_groups = _tahmini_aks_kayitlari("Y", [], merkezler, kolonlar, tol_aks, [], iptal_kontrol=iptal_kontrol)
    xs = [float(group["koordinat"]) for group in xs_groups]
    ys = [float(group["koordinat"]) for group in ys_groups]
    if izl is not None:
        izl.kaydet("aks", "tahmin", "gruplandi", kosul="kolon merkezleri tol_aks icinde bir tahmini aks",
                   olculen={"dusey": xs, "yatay": ys, "kolon_merkezi": len(merkezler)}, esik=tol_aks)

    sonuc.xs = xs
    sonuc.ys = ys
    sonuc.dusey_aks_sayisi = len(xs)
    sonuc.yatay_aks_sayisi = len(ys)
    sonuc.aciklik_x = [round(float(xs[i + 1] - xs[i]), 1) for i in range(len(xs) - 1)]
    sonuc.aciklik_y = [round(float(ys[i + 1] - ys[i]), 1) for i in range(len(ys) - 1)]
    sonuc.tahmini_akslar = _tahmini_aks_kayitlari(
        "D", xs, merkezler, kolonlar, tol_aks, [str(i + 1) for i in range(len(xs))],
        kiris_adaylari, boyut_nesneleri, kaynak_aks_adaylari, iptal_kontrol,
    ) + _tahmini_aks_kayitlari(
        "Y", ys, merkezler, kolonlar, tol_aks, [harf(i) for i in range(len(ys))],
        kiris_adaylari, boyut_nesneleri, kaynak_aks_adaylari, iptal_kontrol,
    )

    if duzelt:
        # Estimated center references must never be written into the selected
        # source-axis layer. Keep the legacy argument for call compatibility.
        tahmin_katmani = "AKS_TAHMIN"
        if tahmin_katmani not in doc.layers:
            doc.layers.add(tahmin_katmani, color=3, linetype="DASHED")
        oz = {"layer": tahmin_katmani, "linetype": "DASHED"}

        visible_xs = [(i, x) for i, x in enumerate(xs)
                      if sonuc.tahmini_akslar[i].get("varsayilan_tam_boy_gorunur")]
        y_offset = len(xs)
        visible_ys = [(j, y) for j, y in enumerate(ys)
                      if sonuc.tahmini_akslar[y_offset + j].get("varsayilan_tam_boy_gorunur")]
        for i, x in visible_xs:
            by = ys[0] - balon_ofs
            line = msp.add_line((x, by + balon_yc), (x, ys[-1] + aks_uzama), dxfattribs=oz)
            circle = msp.add_circle((x, by), balon_yc, dxfattribs=oz)
            text = msp.add_text(str(i + 1), height=yazi_h, dxfattribs=oz)
            text.set_placement((x, by), align=TextEntityAlignment.MIDDLE_CENTER)

            isaretle(line, ISARET_AKS)
            isaretle(circle, ISARET_AKS)
            isaretle(text, ISARET_AKS)

        for j, y in visible_ys:
            bx = xs[0] - balon_ofs
            line = msp.add_line((bx + balon_yc, y), (xs[-1] + aks_uzama, y), dxfattribs=oz)
            circle = msp.add_circle((bx, y), balon_yc, dxfattribs=oz)
            text = msp.add_text(harf(j), height=yazi_h, dxfattribs=oz)
            text.set_placement((bx, y), align=TextEntityAlignment.MIDDLE_CENTER)

            isaretle(line, ISARET_AKS)
            isaretle(circle, ISARET_AKS)
            isaretle(text, ISARET_AKS)

    # O(N log N): dolu aks kesişimlerini ikili aramayla bul
    dolu_kesisimler = set()
    for mx, my in merkezler:
        ix = _en_yakin_indis(xs, mx, tol_aks)
        if ix is not None:
            iy = _en_yakin_indis(ys, my, tol_aks)
            if iy is not None:
                dolu_kesisimler.add((ix, iy))

    bos = max(0, len(xs) * len(ys) - len(dolu_kesisimler))
    sonuc.bos_kesisim = bos
    if izl is not None:
        izl.kaydet("aks", "tahmin", "kesisim", kosul="kolonsuz kesisim = dusey * yatay - dolu",
                   olculen={"bos": bos, "dolu": len(dolu_kesisimler)}, esik=tol_aks)

    if bos > 0:
        sonuc.bulgular.append(
            Bulgu(
                "AKS_BOS_KESISIM",
                "BILGI",
                _mf("{0} adet kolonsuz aks kesişimi tespit edildi", bos),
            )
        )

    return sonuc
