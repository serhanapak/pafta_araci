import math
from dataclasses import dataclass, field
from enum import Enum
from ezdxf.math import Matrix44
from pafta.hata import Bulgu
from pafta.geometri import dikdortgen_kenar_olculeri, dikdortgen_koselerini_normalize_et
from pafta.katman import _siniflandir
from pafta.baglam import rebar_circle_detail_evidence, rebar_detail_evidence_near_box
from pafta.ortak import (
    katmandakiler,
    kose_listesi,
    kose_listesi_wcs,
    merkez,
)
from pafta.dil import _m, _mf
from pafta.donusum import GECERLI, blok_icerik_kutusu, donusum_durumu, referans_gecerli
from pafta import blok_gezgini as _bg


class KolonOlcuDurumu(str, Enum):
    KESIN = "KESIN"
    YAKLASIK = "YAKLASIK"
    BELIRSIZ = "BELIRSIZ"


@dataclass
class KolonBilgi:
    merkez: tuple[float, float]
    alan: float
    kutu: tuple[float, float, float, float]
    tur: str  # "POLYLINE", "CIRCLE" veya "INSERT"
    entity: object = None
    handle: str = ""
    katman: str = ""
    kose_sayisi: int = 0
    kisa_kenar: float = 0.0
    uzun_kenar: float = 0.0
    olcu_durumu: KolonOlcuDurumu = KolonOlcuDurumu.BELIRSIZ
    geometri_noktalari: tuple[tuple[float, float], ...] = ()
    kaynak_handle: str = ""
    kaynak_handleleri: tuple[str, ...] = ()
    kaynak_insert_handle: str = ""
    insert_zinciri: tuple[str, ...] = ()
    yerlesim_kimligi: str = ""
    yerlesim_satir: int | None = None
    yerlesim_sutun: int | None = None
    kaynak_iliskileri: tuple[dict, ...] = ()


@dataclass
class KolonAnalizSonucu:
    kolonlar: list[KolonBilgi] = field(default_factory=list)
    merkezler: list[tuple[float, float]] = field(default_factory=list)
    kisa_kenarlar: list[float] = field(default_factory=list)
    acik_kapatilan: int = 0
    cakisik_kolon_sayisi: int = 0
    gecersiz_sayisi: int = 0
    cakisik_blok_sayisi: int = 0
    sifir_olcek_sayisi: int = 0
    bulgular: list[Bulgu] = field(default_factory=list)


def poligon_alani(pts):
    n = len(pts)
    if n < 3:
        return 0.0
    ox, oy = float(pts[0][0]), float(pts[0][1])  # see ortak.merkez
    a2 = 0.0
    for i in range(n):
        x0, y0 = pts[i][0] - ox, pts[i][1] - oy
        x1, y1 = pts[(i + 1) % n][0] - ox, pts[(i + 1) % n][1] - oy
        a2 += x0 * y1 - x1 * y0
    return abs(a2) / 2.0


def kolon_cakisik_mi(k1: KolonBilgi, k2: KolonBilgi, tol_mesafe: float) -> bool:
    dist_m = math.dist(k1.merkez, k2.merkez)
    if dist_m > tol_mesafe:
        return False

    if k1.alan > 0 and k2.alan > 0:
        fark_alan = abs(k1.alan - k2.alan)
        maks_alan = max(k1.alan, k2.alan)
        if fark_alan / maks_alan > 0.05:
            return False

    w1, h1 = k1.kutu[2] - k1.kutu[0], k1.kutu[3] - k1.kutu[1]
    w2, h2 = k2.kutu[2] - k2.kutu[0], k2.kutu[3] - k2.kutu[1]
    if abs(w1 - w2) > tol_mesafe * 2 or abs(h1 - h2) > tol_mesafe * 2:
        return False

    return True


_SONLU_DEGIL = ("SONLU_DEGIL",)


def _hucre_anahtari(pt, boyut):
    x, y = pt[0] / boyut, pt[1] / boyut
    if not (math.isfinite(x) and math.isfinite(y)):
        # A finite centre is never within tolerance of a non-finite one;
        # non-finite centres are compared only with each other.
        return _SONLU_DEGIL
    return (int(math.floor(x)), int(math.floor(y)))


def _komsular(izgara, pt, boyut):
    anahtar = _hucre_anahtari(pt, boyut)
    if anahtar is _SONLU_DEGIL:
        yield from izgara.get(_SONLU_DEGIL, ())
        return
    gx, gy = anahtar
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for item in izgara.get((gx + dx, gy + dy), ()):
                yield item


def _dikdortgen_line_donguleri(msp, katmanlar, iptal_kontrol=None):
    """Return simple four-LINE rectangular cycles in source endpoint topology.

    Topology is formed from identical WCS endpoints rather than a proximity
    snap. Near endpoints therefore remain open/ambiguous and cannot silently
    merge separate source objects. Branching component edges are not included
    in a cycle unless they are one of its four actual contour edges.
    """
    lines = []
    endpoint_edges = {}
    from pafta.hata import AnalizIptalEdildi
    for entity_index, entity in enumerate(katmandakiler(msp, "LINE", katmanlar)):
        if entity_index % 128 == 0 and iptal_kontrol is not None and iptal_kontrol():
            raise AnalizIptalEdildi(_m("Analiz kullanıcı tarafından iptal edildi"))
        handle = str(entity.dxf.get("handle", ""))
        try:
            start = tuple(float(v) for v in entity.dxf.start)
            end = tuple(float(v) for v in entity.dxf.end)
        except (TypeError, ValueError, OverflowError):
            continue
        if (len(start) != 3 or len(end) != 3
                or not all(math.isfinite(v) for v in (*start, *end))
                or start == end):
            continue
        index = len(lines)
        layer_key = str(entity.dxf.get("layer", "")).casefold()
        lines.append((entity, handle, start, end, layer_key))
        # A user-selected analysis role may span multiple source layers. Exact
        # WCS endpoint topology can still establish one closed contour across
        # those layers; the layer and handle provenance remains on every edge.
        # Coincident duplicate edges create a branch (degree > 2) and make the
        # component ineligible instead of being silently merged.
        endpoint_edges.setdefault(start, []).append(index)
        endpoint_edges.setdefault(end, []).append(index)

    adjacency = [set() for _ in lines]
    for incident in endpoint_edges.values():
        for index in incident:
            adjacency[index].update(other for other in incident if other != index)

    # Find simple four-edge cycles inside each connected component. A valid
    # outline can share an endpoint with a leader, hatch edge, or another
    # contour; requiring the *whole* component to contain exactly four lines
    # incorrectly discarded those outlines. Only the four cycle edges are
    # used, and the existing rectangle check still rejects non-rectangular
    # or ambiguous cycles.
    visited = set()
    components = []
    for initial in range(len(lines)):
        if initial % 128 == 0 and iptal_kontrol is not None and iptal_kontrol():
            raise AnalizIptalEdildi(_m("Analiz kullanıcı tarafından iptal edildi"))
        if initial in visited:
            continue
        stack = [initial]
        visited.add(initial)
        component = []
        while stack:
            index = stack.pop()
            component.append(index)
            for other in adjacency[index]:
                if other not in visited:
                    visited.add(other)
                    stack.append(other)
        components.append(component)

    emitted = set()
    for component in components:
        component_set = set(component)
        component_nodes = sorted({
            endpoint for index in component for endpoint in lines[index][2:4]
        })
        for start_node in component_nodes:
            def walk(node, path_nodes, path_edges):
                if iptal_kontrol is not None and iptal_kontrol():
                    raise AnalizIptalEdildi(_m("Analiz kullanıcı tarafından iptal edildi"))
                if len(path_edges) == 4:
                    if node != start_node or len(set(path_nodes[:-1])) != 4:
                        return
                    edge_key = tuple(sorted(path_edges))
                    if edge_key in emitted:
                        return
                    emitted.add(edge_key)
                    cycle_nodes = path_nodes[:-1]
                    cycle_edges = set(path_edges)
                    if any(sum(index in cycle_edges for index in endpoint_edges[p]) != 2
                           for p in cycle_nodes):
                        return
                    # A dangling annotation/leader may touch one outline
                    # corner without changing the contour. An external path
                    # connecting two contour corners (for example, a
                    # diagonal across the rectangle) makes the boundary
                    # ambiguous, so do not promote that cycle.
                    cycle_node_set = set(cycle_nodes)
                    outside_edges = component_set - cycle_edges
                    for origin in cycle_nodes:
                        pending = [origin]
                        reached = {origin}
                        while pending:
                            current = pending.pop()
                            for outside_index in endpoint_edges[current]:
                                if outside_index not in outside_edges:
                                    continue
                                outside = lines[outside_index]
                                neighbor = outside[3] if outside[2] == current else outside[2]
                                if neighbor in cycle_node_set and neighbor != origin:
                                    return
                                if neighbor not in reached:
                                    reached.add(neighbor)
                                    pending.append(neighbor)
                    if len({p[2] for p in cycle_nodes}) != 1:
                        return

                    ordered = [(p[0], p[1]) for p in cycle_nodes]

                    class _ClosedOutline:
                        closed = True

                        def get_points(self, _format):
                            return [(x, y, 0.0) for x, y in ordered]

                    dimensions = dikdortgen_kenar_olculeri(_ClosedOutline())
                    if dimensions is None:
                        return
                    area = poligon_alani(ordered)
                    if not math.isfinite(area) or area <= 0:
                        return
                    source_indices = sorted(cycle_edges)
                    source = tuple(sorted(
                        lines[index][1] for index in source_indices if lines[index][1]
                    ))
                    entities = tuple(lines[index][0] for index in source_indices)
                    yield ordered, dimensions, area, source, entities
                    return

                for edge_index in endpoint_edges[node]:
                    edge = lines[edge_index]
                    neighbor = edge[3] if edge[2] == node else edge[2]
                    if edge_index not in component_set or edge_index in path_edges:
                        continue
                    # Canonicalize the start vertex to avoid traversing the
                    # same cycle from each of its four vertices.
                    if neighbor != start_node and neighbor < start_node:
                        continue
                    if neighbor != start_node and neighbor in path_nodes:
                        continue
                    if len(path_edges) == 3 and neighbor != start_node:
                        continue
                    yield from walk(neighbor, path_nodes + [neighbor],
                                    path_edges + [edge_index])

            yield from walk(start_node, [start_node], [])


def _insert_etkin_katman(entity, ins):
    """Blok içindeki katman 0, dış INSERT katmanını devralır."""
    return ins.dxf.layer if entity.dxf.layer.upper() == "0" else entity.dxf.layer


def _minsert_yerlesimleri(insert):
    """Return ezdxf MINSERT copies with their stable source row/column."""
    if insert.mcount <= 1:
        return [(insert, None, None)]
    refs = iter(insert.multi_insert())
    seen = set()
    result = []
    for row in range(insert.dxf.row_count):
        for col in range(insert.dxf.column_count):
            offset = (col * insert.dxf.column_spacing, row * insert.dxf.row_spacing)
            if offset in seen:
                continue
            seen.add(offset)
            try:
                result.append((next(refs), row + 1, col + 1))
            except StopIteration:
                return result
    return result


def _hatch_yerel_dortgeni(hatch):
    """Local corners of a hatch whose single boundary is a verified flat rectangle, else None."""
    if len(hatch.paths) != 1:
        return None
    path = hatch.paths[0]
    if not hasattr(path, "vertices") or not path.is_closed:
        return None
    vertices = list(path.vertices)
    if len(vertices) != 4 or any(
        len(v) > 2 and (not math.isfinite(float(v[2])) or abs(float(v[2])) > 1e-12)
        for v in vertices
    ):
        return None

    local = [(float(v[0]), float(v[1])) for v in vertices]
    if not all(math.isfinite(c) for p in local for c in p):
        return None
    if dikdortgen_kenar_olculeri(_Dortgen(local)) is None:
        return None
    return local


class _Dortgen:
    closed = True

    def __init__(self, points):
        self.points = points

    def get_points(self, _format):
        return [(x, y, 0) for x, y in self.points]


def _hatch_kolon_olculeri(hatch, matrix, yerel_onbellek=None):
    """Tek düz poligon sınırını hem yerel hem dünya düzleminde doğrula.

    ``yerel_onbellek``: the local half of the test does not depend on the
    matrix; a caller that measures one block hatch under many references
    passes a dict (keyed by the hatch object, which the caller keeps alive).
    """
    if yerel_onbellek is None:
        local = _hatch_yerel_dortgeni(hatch)
    else:
        kayit = yerel_onbellek.get(id(hatch))
        if kayit is None or kayit[0] is not hatch:
            kayit = yerel_onbellek[id(hatch)] = (hatch, _hatch_yerel_dortgeni(hatch))
        local = kayit[1]
    if local is None:
        return None
    ocs = hatch.ocs()
    elevation = hatch.dxf.elevation.z
    transformed = [matrix.transform(ocs.to_wcs((x, y, elevation))) for x, y in local]
    if not all(math.isfinite(c) for p in transformed for c in p):
        return None
    # XY izdüşümü gerçek kenar uzunluğu değildir; dünya düzlemine eğik
    # sınırların ölçüsünü kesin kabul etme. Sabit elevation geçerlidir.
    for i, p in enumerate(transformed):
        edge = transformed[(i + 1) % 4] - p
        if abs(edge.z) > edge.magnitude * 1e-12:
            return None
    points = [(p.x, p.y) for p in transformed]
    sides = dikdortgen_kenar_olculeri(_Dortgen(points))
    if sides is None:
        return None
    return points, sides


def _eski_poliline_kolon_geometrisi(entity):
    """Resolve a closed, straight 2D legacy POLYLINE rectangle in WCS."""
    try:
        if entity.dxftype() != "POLYLINE" or not entity.is_2d_polyline or not entity.is_closed:
            return None
        vertices = list(entity.vertices)
        if len(vertices) != 4 or any(abs(float(v.dxf.get("bulge", 0.0))) > 1e-12 for v in vertices):
            return None
        local = [(float(v.dxf.location.x), float(v.dxf.location.y)) for v in vertices]
        if not all(math.isfinite(value) for point in local for value in point):
            return None

        class _Outline:
            closed = True

            def get_points(self, _format):
                return [(x, y, 0.0) for x, y in local]

        sides = dikdortgen_kenar_olculeri(_Outline())
        if sides is None:
            return None
        elevation = float(entity.dxf.elevation.z)
        ocs = entity.ocs()
        wcs = [ocs.to_wcs((x, y, elevation)) for x, y in local]
        if not all(math.isfinite(value) for point in wcs for value in point):
            return None
        extent = max(1.0, *(math.dist(wcs[0], point) for point in wcs))
        if max(point.z for point in wcs) - min(point.z for point in wcs) > extent * 1e-10:
            return None
        points = [(float(point.x), float(point.y)) for point in wcs]
        class _WorldOutline:
            closed = True

            def get_points(self, _format):
                return [(x, y, 0.0) for x, y in points]

        world_sides = dikdortgen_kenar_olculeri(_WorldOutline())
        if world_sides is None:
            return None
        return points, world_sides, float(wcs[0].z)
    except (ArithmeticError, TypeError, ValueError, AttributeError, IndexError):
        return None


def _ayni_blok_geometrisi(ilk, ikinci):
    """Yalnızca türü ve bütün doğrulanmış sınır noktaları eşleşenleri birleştir."""
    if ilk is None or ikinci is None or ilk[0] != ikinci[0]:
        return False
    a, b = ilk[1], ikinci[1]
    extent = max(math.dist(a[0], p) for p in a)
    tolerance = max(extent * 1e-9, 1e-9)
    return all(any(math.dist(p, q) <= tolerance for q in b) for p in a) and all(
        any(math.dist(q, p) <= tolerance for p in a) for q in b
    )


def _eski_blok_adayi(entity, matrix):
    """Nesne OCS merkezini ve doğrulanabilir sınırını INSERT ile dönüştür."""
    tur = entity.dxftype()
    ocs = entity.ocs()
    if tur == "LWPOLYLINE":
        pts = kose_listesi(entity)
        if not entity.closed or len(pts) < 3:
            return None
        mx, my = merkez(pts)
        elevation = entity.dxf.get("elevation", 0)
        local_center = ocs.to_wcs((mx, my, elevation))
        shape = None
        # Normalised corners: a stored closing vertex or a mid-edge vertex
        # is measured in modelspace and must be measured inside a block too.
        corners = dikdortgen_koselerini_normalize_et(entity)
        if corners is not None:
            vertices = [matrix.transform(ocs.to_wcs((x, y, elevation))) for x, y in corners]
            if all(math.isfinite(c) for p in vertices for c in p):
                shape = ("rect", tuple((p.x, p.y, p.z) for p in vertices))
    elif tur == "POLYLINE" and entity.is_2d_polyline and entity.is_closed:
        outline = _eski_poliline_kolon_geometrisi(entity)
        if outline is None:
            return None
        pts, _, elevation = outline
        local_center = (sum(x for x, _ in pts) / 4,
                        sum(y for _, y in pts) / 4, elevation)
        vertices = [matrix.transform((x, y, elevation)) for x, y in pts]
        if all(math.isfinite(c) for point in vertices for c in point):
            shape = ("rect", tuple((point.x, point.y, point.z) for point in vertices))
    elif tur == "CIRCLE":
        radius = float(entity.dxf.radius)
        if not math.isfinite(radius) or radius <= 0:
            return None
        local_center = ocs.to_wcs(entity.dxf.center)
        vertices = [matrix.transform(p) for p in entity.vertices((0, 90, 180, 270))]
        shape = ("circle", tuple((p.x, p.y, p.z) for p in vertices)) if all(
            math.isfinite(c) for p in vertices for c in p
        ) else None
    else:
        return None
    point = matrix.transform(local_center)
    if not all(math.isfinite(v) for v in (point.x, point.y, point.z)):
        return None
    return (point.x, point.y), shape


def _wcs_dikdortgen_kenar_olculeri(points3):
    """Measure a transformed 3D vertex set only when it remains a flat rectangle."""
    try:
        points3 = [tuple(float(value) for value in point) for point in points3]
        if len(points3) != 4 or any(len(point) != 3 for point in points3):
            return None
        if not all(math.isfinite(value) for point in points3 for value in point):
            return None
        extent = max(1.0, *(math.dist(points3[0], point) for point in points3))
        if max(point[2] for point in points3) - min(point[2] for point in points3) > extent * 1e-10:
            return None

        class _WcsOutline:
            closed = True

            def get_points(self, _format):
                return [(x, y, 0.0) for x, y, _ in points3]

        return dikdortgen_kenar_olculeri(_WcsOutline())
    except (ArithmeticError, TypeError, ValueError, AttributeError, IndexError):
        return None


def _plan_kolon_kanitlari(block, katmanlar):
    """Genel katmandaki sınırları aks ve iç tarama kanıtıyla ayır."""
    if block is None:
        return None
    # Katman adı dışında, görünüşün kolon içerdiğine ilişkin çizim notu gerekir.
    metinler = [e.dxf.text.upper() for e in block.query("TEXT")]
    if not any(any(w in text for w in ("COLUMN", "KOLON", "SUTUN", "POTEAU")) for text in metinler):
        return None
    axes = ({}, {})
    tarama = []
    for line in block.query("LINE"):
        a, b = line.dxf.start, line.dxf.end
        if not all(math.isfinite(v) for v in (*a, *b)):
            continue
        if "AKS" in _siniflandir(line.dxf.layer):
            if abs(a.x - b.x) < 1e-7 and abs(a.y - b.y) > 1e-7:
                axes[0].setdefault(round(a.x, 7), []).extend((a.y, b.y))
            elif abs(a.y - b.y) < 1e-7 and abs(a.x - b.x) > 1e-7:
                axes[1].setdefault(round(a.y, 7), []).extend((a.x, b.x))
        elif "HATCH" in line.dxf.layer.upper() and abs(a.x - b.x) > 1e-7 and abs(a.y - b.y) > 1e-7:
            tarama.append((a, b))
    if len(axes[0]) < 2 or len(axes[1]) < 2:
        return None
    bulunan = set()
    katman_bulunan = set()
    for pl in block.query("LWPOLYLINE"):
        katman = pl.dxf.layer.upper()
        if katman not in katmanlar or "KOLON" in _siniflandir(katman):
            continue
        sides = dikdortgen_kenar_olculeri(pl)
        pts = kose_listesi(pl)
        if sides is None or len(pts) != 4 or pl.dxf.get("extrusion", (0, 0, 1)) != (0, 0, 1):
            continue
        # Yalnızca eksenlere paralel sınırlar ve içindeki paralel taramalar.
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        tol = max(sides) * 1e-7
        if any(min(abs(x-x0), abs(x-x1)) > tol or min(abs(y-y0), abs(y-y1)) > tol for x, y in pts):
            continue
        cx, cy = (x0+x1)/2, (y0+y1)/2
        dik = any(abs(x-cx) <= tol and min(v) <= cy <= max(v) for x, v in axes[0].items())
        yat = any(abs(y-cy) <= tol and min(v) <= cx <= max(v) for y, v in axes[1].items())
        if not (dik and yat):
            continue
        ic = [(a, b) for a, b in tarama if all(
            x0-tol <= p.x <= x1+tol and y0-tol <= p.y <= y1+tol for p in (a, b)
        )]
        if len(ic) < 3:
            continue
        a, b = ic[0]
        dx, dy = b.x-a.x, b.y-a.y
        paralel = sum(abs(dx*(q.y-p.y)-dy*(q.x-p.x)) <= 1e-7 * math.hypot(dx, dy) * math.hypot(q.x-p.x, q.y-p.y) for p, q in ic)
        if paralel >= 3:
            bulunan.add(pl.dxf.handle)
            katman_bulunan.add(katman)
    return (bulunan, katman_bulunan) if bulunan else None


# What the column engine takes from the shared block walker: the drawable
# children of the reference's OWN block (a nested reference is reported by the
# engine, never read), invisible ones included as before, with the clip class
# of every leaf of a clipped reference. The walker copies and transforms every
# child of the types asked for, so each reference asks only for the types that
# have a child on a selected layer.
_BLOK_TURLERI = ("HATCH", "LWPOLYLINE", "POLYLINE", "CIRCLE", "LINE")
_BLOK_OKUMA: dict = {}


def _blok_okuma_politikasi(turler):
    politika = _BLOK_OKUMA.get(turler)
    if politika is None:
        politika = _BLOK_OKUMA[turler] = _bg.Politika(
            azami_derinlik=0, gorunmezleri_atla=False, kirpilmisi_atla=False, turler=turler, kopyasiz=True)
    return politika


def _blok_kimlik_tablosu(blk, tablolar):
    """(source identity -> definition entity, {type: [count, layers]}) of a block, or None.

    The walker names a leaf by the entity it was copied from. A definition
    entity that is itself an in-memory copy is named by ITS source, so the
    table is keyed the same way; when two children share one source the
    leaves cannot be told apart and the block is not read through the walker.
    """
    kayit = tablolar.get(id(blk))
    if kayit is not None and kayit[0] is blk:
        return kayit[1]
    tablo, turler, acik = {}, {}, True
    for cocuk in blk:
        tur = cocuk.dxftype()
        if tur not in _BLOK_TURLERI:
            continue
        anahtar = id(getattr(cocuk, "source_of_copy", None) or cocuk)
        if anahtar in tablo:
            acik = False
            break
        tablo[anahtar] = cocuk
        bilgi = turler.setdefault(tur, [0, set()])
        bilgi[0] += 1
        bilgi[1].add(cocuk.dxf.layer.upper())
    sonuc = (tablo, turler) if acik else None
    tablolar[id(blk)] = (blk, sonuc)
    return sonuc


def _gezgin_hucreleri(ins, doc, blk, tablolar, secili_katmanlar, dis_katman_secili):
    """Cells of one reference as the shared walker hands them over, or None.

    Each cell is ``(matrix, row, column, children)``; a child is ``(definition
    entity, effective layer, clip class)``. Only types with a child on a
    selected layer are asked for. The matrix is the walker's accumulated
    block-to-WCS matrix and the engine measures the DEFINITION entity with it,
    so the arithmetic is the one used before the connection. The clip class is
    the walker's when the child came through as one whole leaf, else None (the
    engine then classifies the measured points itself).

    An array (MINSERT) reference gives one entry per cell: the walker's cell
    matrices are the floats of ezdxf's ``multi_insert()``. A cell whose own
    matrix is not usable under ``pafta.donusum`` (the walker judges every
    cell, e.g. one far from the origin) comes back as ``(None, row, column,
    [])``: the caller reports it and reads nothing from it.

    None means "read this reference the previous way": a reference of another
    document, a reference the walker refuses as a whole although the engine's
    own validity test accepted it (also an array without any cell, or with
    more cells than the walker expands), and a block whose children cannot be
    matched to the walker's leaves one to one.
    """
    if blk is None:
        return []
    if ins.doc is not doc:
        return None
    kimlik = _blok_kimlik_tablosu(blk, tablolar)
    if kimlik is None:
        return None
    tablo, tur_bilgisi = kimlik
    turler = frozenset(
        tur for tur, (_, katmanlar) in tur_bilgisi.items()
        if not katmanlar.isdisjoint(secili_katmanlar) or (dis_katman_secili and "0" in katmanlar))
    if not turler:
        return []
    adet = sum(tur_bilgisi[tur][0] for tur in turler)
    hucreler, gecersiz = {}, False
    for olay in _bg.blok_yapraklari(ins, _blok_okuma_politikasi(turler)):
        if not olay.zincir:
            if isinstance(olay, _bg.Atlanan) and olay.neden == "olcek_gecersiz" and olay.yerlesim \
                    and olay.yerlesim[-1] is not None:
                hucreler[olay.yerlesim[-1]] = None   # one array cell refused; decided after the walk
                gecersiz = True
                continue
            return None                      # the reference itself was not handed over
        if olay.tur == "INSERT" and isinstance(olay, _bg.Atlanan):
            continue                         # nested reference: reported by the caller, not read
        nesne = olay.nesne
        cocuk = tablo.get(id(getattr(nesne, "source_of_copy", None) or nesne))
        if cocuk is None:
            return None
        hucre = hucreler.setdefault(olay.yerlesim[-1], [None, {}])
        butun = isinstance(olay, _bg.Yaprak)
        if butun:
            hucre[0] = olay.matris
        onceki = hucre[1].get(id(cocuk))
        if onceki is None:
            hucre[1][id(cocuk)] = [cocuk, olay.katman,
                                   olay.kirpma if butun and olay.tur == cocuk.dxftype() else None]
        else:
            onceki[2] = None                 # handed over in pieces: no single class for the whole child
    if gecersiz and all(hucre is None for hucre in hucreler.values()):
        return None                          # refused as a whole for a reason the engine's test does not share
    sonuc = []
    for yerlesim, hucre in hucreler.items():
        if hucre is None:
            sonuc.append((None, yerlesim[0], yerlesim[1], []))
            continue
        matris, cocuklar = hucre
        if matris is None or len(cocuklar) != adet:
            return None                      # a child without any leaf: the walker gave no matrix or dropped it
        row, col = yerlesim if yerlesim is not None else (None, None)
        sonuc.append((matris, row, col, [tuple(c) for c in cocuklar.values()]))
    return sonuc


def _daire_kutusu(noktalar):
    """Exact WCS box (x0, y0, x1, y1) of a transformed circle from its four
    transformed quadrant points (0, 90, 180, 270 degrees).

    An affine map takes the circle to C + cos t * A + sin t * B with
    A = (P0 - P180) / 2 and B = (P90 - P270) / 2, so it reaches
    C.x +- sqrt(A.x**2 + B.x**2) and C.y +- sqrt(A.y**2 + B.y**2). The box of
    the four points themselves is smaller unless A and B lie along the axes.
    """
    p0, p90, p180, p270 = noktalar
    ax, ay = (p0[0] - p180[0]) / 2.0, (p0[1] - p180[1]) / 2.0
    bx, by = (p90[0] - p270[0]) / 2.0, (p90[1] - p270[1]) / 2.0
    cx, cy = (p0[0] + p180[0]) / 2.0, (p0[1] + p180[1]) / 2.0
    hx, hy = math.hypot(ax, bx), math.hypot(ay, by)
    return cx - hx, cy - hy, cx + hx, cy + hy


def _kirpmaya_gore_ayikla(ins, adaylar, sonuc, handle, siniflar=None):
    """Keep only block column candidates that are certainly visible under the reference's XCLIP.

    Wholly outside the clip boundary: not visible, not counted. Crossing the
    boundary, or a boundary that cannot be read reliably: no definite column
    is produced. Each case is reported with the child's handle (pafta.kirpma).

    ``siniflar`` holds, per candidate, the class the shared block walker gave
    the leaf the candidate was measured from (None: classify the candidate's
    own points here).
    """
    from pafta import kirpma

    durum, cokgen = kirpma.kirpma_siniri(ins)
    if durum == kirpma.KIRPMA_YOK or not adaylar:
        return adaylar
    kalan = []
    for sira, aday in enumerate(adaylar):
        bm, pts, _sides, katman, shape, child_handle, row, col = aday
        noktalar = (shape[1] if shape is not None else None) or pts
        sinif = siniflar[sira] if siniflar is not None else None
        if sinif is None and shape is not None and shape[0] == "circle" and durum != kirpma.COZULEMEDI:
            # The quadrant points do not span the circle's box under an oblique
            # transformation: classify the exact box of the transformed circle.
            sinif = kirpma.kutu_durumu(_daire_kutusu(shape[1]), cokgen)
        elif sinif is None:
            sinif = kirpma.eleman_durumu(ins, noktalar) if noktalar else kirpma.COZULEMEDI
        if sinif == kirpma.ICERIDE:
            kalan.append(aday)
            continue
        kod, mesaj = {
            kirpma.DISARIDA: ("KOLON_XCLIP_DISINDA", _m(
                "Blok kırpma (XCLIP) sınırının tamamen dışında kalan kolon geometrisi çizimde görünmez; sayılmadı.")),
            kirpma.KISMEN: ("KOLON_XCLIP_KISMEN_BELIRSIZ", _m(
                "Kolon geometrisi blok kırpma (XCLIP) sınırını kesiyor; görünen kısmı belirsiz olduğundan kolon olarak sayılmadı.")),
        }.get(sinif, ("KOLON_XCLIP_COZULEMEDI", _m(
            "Blok kırpma (XCLIP) sınırı güvenilir biçimde çözülemedi; bu bloktaki geometri için kesin kolon sonucu üretilmedi.")))
        sonuc.bulgular.append(Bulgu(
            kod, "UYARI", mesaj, handle=str(child_handle or handle), konum=tuple(bm) if bm else None,
            detay={"ebeveyn_insert_handle": handle, "cocuk_handle": str(child_handle or ""),
                   "katman": katman, "kirpma_durumu": sinif,
                   "yerlesim_kimligi": f"r{row}:c{col}" if row is not None else ""}))
    return kalan


def kolonlari_isle(doc, msp, katmanlar, ayar, duzelt=True, kaynak_doc=None,
                   iptal_kontrol=None) -> KolonAnalizSonucu:
    from pafta.hata import AnalizIptalEdildi
    def check_cancel():
        if iptal_kontrol is not None and iptal_kontrol():
            raise AnalizIptalEdildi(_m("Analiz kullanıcı tarafından iptal edildi"))

    sonuc = KolonAnalizSonucu()
    tol_uc = ayar.tol_uc
    tol_cakisma = tol_uc * 0.2
    hucre_boyutu = max(tol_cakisma * 2.0, 1e-3)
    source_geometry_doc = kaynak_doc if kaynak_doc is not None else doc
    rebar_context_cache = {}
    reported_rebar_contexts = set()

    def report_rebar_context(evidence, point, fallback_handle=""):
        if evidence is None:
            return
        group_key = tuple(evidence["circle_handles"])
        if group_key in reported_rebar_contexts:
            return
        reported_rebar_contexts.add(group_key)
        sonuc.bulgular.append(Bulgu(
            "KOLON_DONATI_DETAYI_BELIRSIZ", "UYARI",
            _m("Düzenli donatı kesiti/etriye geometrisi kolon adayı sayılmadı; kaynak çizim nesneleri korunup bağlam kanıtı kaydedildi."),
            konum=point,
            handle=(group_key[0] if group_key else fallback_handle),
            detay=evidence,
        ))

    fiziksel_izgara: dict[tuple[int, int], list[tuple[KolonBilgi, object]]] = {}
    birim_matrisi = Matrix44()

    # --- 1. LWPOLYLINE Kolonlar ---
    for entity_index, pl in enumerate(katmandakiler(msp, "LWPOLYLINE", katmanlar)):
        if entity_index % 64 == 0:
            check_cancel()
        handle = pl.dxf.handle if hasattr(pl.dxf, "handle") else ""
        pts = kose_listesi_wcs(pl)

        if not all(math.isfinite(float(c)) for point in pts for c in point):
            sonuc.gecersiz_sayisi += 1
            sonuc.bulgular.append(Bulgu(
                "KOLON_GECERSIZ", "UYARI",
                _m("Sonlu olmayan koordinat içeren polyline kolon analizi dışında bırakıldı."),
                handle=handle,
            ))
            continue

        if len(pts) < 3:
            sonuc.gecersiz_sayisi += 1
            sonuc.bulgular.append(
                Bulgu(
                    "KOLON_GECERSIZ",
                    "UYARI",
                    _mf("3 köşeden az polyline analiz dışında bırakıldı ({0} köşe)", len(pts)),
                    konum=pts[0] if pts else None,
                    handle=handle,
                )
            )
            continue

        if not pl.closed:
            d_uc = math.dist(pts[0], pts[-1])
            if d_uc <= tol_uc:
                if duzelt:
                    # Kapanış sırasında gerçek köşeleri koru.
                    pl.closed = True
                sonuc.acik_kapatilan += 1
                sonuc.bulgular.append(
                    Bulgu(
                        "KOLON_ACIK_KAPATILDI",
                        "BILGI",
                        _mf("Uçları yakın ({0:.2f} <= {1}) açık kolon polyline'ı kapatıldı", d_uc, tol_uc),
                        konum=pts[0],
                        handle=handle,
                    )
                )
            else:
                sonuc.bulgular.append(
                    Bulgu(
                        "KOLON_ACIK_KAPATILAMADI",
                        "UYARI",
                        _mf("Uçları uzak ({0:.2f} > {1}) açık kolon polyline'ı kapatılmadı", d_uc, tol_uc),
                        konum=pts[0],
                        handle=handle,
                    )
                )
                # Açık ve uçları tolerans dışında kalan polyline geçerli
                # kolon geometrisi değildir; sonraki analizlere aktarma.
                continue

        px = [p[0] for p in pts]
        py = [p[1] for p in pts]
        min_x, max_x = min(px), max(px)
        min_y, max_y = min(py), max(py)
        w, h = max_x - min_x, max_y - min_y
        kenar_olculeri = dikdortgen_kenar_olculeri(pl)
        if kenar_olculeri is None:
            # Dikdörtgen olarak doğrulanmayan şekillerde eski çevreleyen kutu
            # değerlerini koru; bu değerler gerçek dikdörtgen kenarı değildir.
            kisa_kenar, uzun_kenar = min(w, h), max(w, h)
            olcu_durumu = (
                KolonOlcuDurumu.YAKLASIK
                if all(math.isfinite(v) for v in (kisa_kenar, uzun_kenar))
                and kisa_kenar > 0
                else KolonOlcuDurumu.BELIRSIZ
            )
        else:
            kisa_kenar, uzun_kenar = kenar_olculeri
            olcu_durumu = KolonOlcuDurumu.KESIN
        m = merkez(pts)
        alan = poligon_alani(pts)

        kb = KolonBilgi(
            merkez=m,
            alan=alan,
            kutu=(min_x, min_y, max_x, max_y),
            tur="POLYLINE",
            entity=pl,
            handle=handle,
            katman=pl.dxf.layer,
            kose_sayisi=len(pts),
            kisa_kenar=kisa_kenar,
            uzun_kenar=uzun_kenar,
            olcu_durumu=olcu_durumu,
            # pts are WCS (kose_listesi_wcs), so a mirrored (0,0,-1) outline is
            # as valid a source contour as a +Z one.
            geometri_noktalari=tuple((float(x), float(y)) for x, y in pts)
            if kenar_olculeri is not None
            and tuple(float(v) for v in pl.dxf.get("extrusion", (0, 0, 1))) in ((0.0, 0.0, 1.0), (0.0, 0.0, -1.0))
            else (),
            kaynak_handle=handle,
            kaynak_handleleri=(handle,) if handle else (),
        )

        aday = _eski_blok_adayi(pl, birim_matrisi)
        shape = aday[1] if aday else None
        if any(mevcut[0].katman.casefold() == pl.dxf.layer.casefold()
               and _ayni_blok_geometrisi(shape, mevcut[1])
               for mevcut in _komsular(fiziksel_izgara, m, hucre_boyutu)):
            if duzelt:
                msp.delete_entity(pl)
            sonuc.cakisik_kolon_sayisi += 1
            sonuc.bulgular.append(
                Bulgu(
                    "KOLON_CAKISIK",
                    "BILGI",
                    _m("Çakışık kolon polyline'ı elendi"),
                    konum=m,
                    handle=handle,
                )
            )
            continue

        fiziksel_izgara.setdefault(_hucre_anahtari(m, hucre_boyutu), []).append((kb, shape))
        sonuc.kolonlar.append(kb)
        sonuc.merkezler.append(m)
        sonuc.kisa_kenarlar.append(kb.kisa_kenar)

    # --- 2. CIRCLE (Dairesel) Kolonlar ---
    for entity_index, c in enumerate(katmandakiler(msp, "CIRCLE", katmanlar)):
        if entity_index % 64 == 0:
            check_cancel()
        handle = c.dxf.handle if hasattr(c.dxf, "handle") else ""
        r = float(c.dxf.radius)
        try:
            normal = tuple(float(v) for v in c.dxf.get("extrusion", (0, 0, 1)))
            center_wcs = c.ocs().to_wcs(c.dxf.center)
            m = (float(center_wcs.x), float(center_wcs.y))
        except (ArithmeticError, TypeError, ValueError, AttributeError):
            normal = ()
            m = None
        normal_xy = (
            len(normal) == 3
            and all(math.isfinite(v) for v in normal)
            and abs(normal[0]) <= 1e-10
            and abs(normal[1]) <= 1e-10
            and abs(abs(normal[2]) - 1.0) <= 1e-10
        )
        if not normal_xy or m is None or not all(math.isfinite(v) for v in m):
            sonuc.gecersiz_sayisi += 1
            sonuc.bulgular.append(
                Bulgu(
                    "KOLON_DUZLEM_DESTEKLENMIYOR",
                    "UYARI",
                    _m("Düz XY düzleminde olmayan veya WCS merkezi hesaplanamayan CIRCLE kolon geometrisi dışlandı."),
                    konum=m,
                    handle=handle,
                    detay={"extrusion": normal or None},
                )
            )
            continue
        if not math.isfinite(r):
            sonuc.gecersiz_sayisi += 1
            sonuc.bulgular.append(Bulgu(
                "KOLON_GECERSIZ", "UYARI",
                _m("Sonlu olmayan yarıçaplı dairesel kolon geometrisi analiz dışında bırakıldı."),
                konum=m, handle=handle,
            ))
            continue
        if r <= 0:
            if duzelt:
                msp.delete_entity(c)
            sonuc.gecersiz_sayisi += 1
            sonuc.bulgular.append(
                Bulgu(
                    "KOLON_GECERSIZ",
                    "UYARI",
                    _mf("Sıfır/negatif yarıçaplı dairesel kolon elendi (r={0})", r),
                    konum=m,
                    handle=handle,
                )
            )
            continue

        detail_context = rebar_circle_detail_evidence(
            source_geometry_doc, m, r, c.dxf.layer, cache=rebar_context_cache
        )
        if detail_context is not None:
            # Keep the source circles in the document and expose their handles
            # as a contextual observation. Do not count detail bars as columns.
            report_rebar_context(detail_context, m, handle)
            continue

        cap = 2.0 * r
        kb = KolonBilgi(
            merkez=m,
            alan=math.pi * r * r,
            kutu=(m[0] - r, m[1] - r, m[0] + r, m[1] + r),
            tur="CIRCLE",
            entity=c,
            handle=handle,
            katman=c.dxf.layer,
            kisa_kenar=cap,
            uzun_kenar=cap,
            olcu_durumu=KolonOlcuDurumu.KESIN,
            kaynak_handle=handle,
            kaynak_handleleri=(handle,) if handle else (),
        )

        aday = _eski_blok_adayi(c, birim_matrisi)
        shape = aday[1] if aday else None
        if any(mevcut[0].katman.casefold() == c.dxf.layer.casefold()
               and _ayni_blok_geometrisi(shape, mevcut[1])
               for mevcut in _komsular(fiziksel_izgara, m, hucre_boyutu)):
            if duzelt:
                msp.delete_entity(c)
            sonuc.cakisik_kolon_sayisi += 1
            sonuc.bulgular.append(
                Bulgu(
                    "KOLON_CAKISIK",
                    "BILGI",
                    _m("Çakışık dairesel kolon elendi"),
                    konum=m,
                    handle=handle,
                )
            )
            continue

        fiziksel_izgara.setdefault(_hucre_anahtari(m, hucre_boyutu), []).append((kb, shape))
        sonuc.kolonlar.append(kb)
        sonuc.merkezler.append(m)
        sonuc.kisa_kenarlar.append(cap)

    # --- 2b. Four-source-LINE rectangular column outlines ---
    for points, sides, area, source_handles, source_entities in _dikdortgen_line_donguleri(
        msp, katmanlar, iptal_kontrol=iptal_kontrol
    ):
        check_cancel()
        xs = [point[0] for point in points]
        ys = [point[1] for point in points]
        center = (sum(xs) / 4.0, sum(ys) / 4.0)
        elevation = float(source_entities[0].dxf.start.z)
        shape = ("rect", tuple((x, y, elevation) for x, y in points))
        layer = source_entities[0].dxf.layer
        detail_context = rebar_detail_evidence_near_box(
            source_geometry_doc, (min(xs), min(ys), max(xs), max(ys)),
            layer, cache=rebar_context_cache,
        )
        if detail_context is not None:
            report_rebar_context(detail_context, center, source_handles[0] if source_handles else "")
            continue
        existing = next((item for item in _komsular(fiziksel_izgara, center, hucre_boyutu)
                         if item[0].katman.casefold() == layer.casefold()
                         and _ayni_blok_geometrisi(shape, item[1])), None)
        if existing is not None:
            current = existing[0]
            current.kaynak_handleleri = tuple(dict.fromkeys(
                (*current.kaynak_handleleri, *source_handles)
            ))
            continue

        handle = source_handles[0] if source_handles else ""
        kolon = KolonBilgi(
            merkez=center,
            alan=area,
            kutu=(min(xs), min(ys), max(xs), max(ys)),
            tur="LINE_LOOP",
            entity=None,
            handle=handle,
            katman=layer,
            kose_sayisi=4,
            kisa_kenar=sides[0],
            uzun_kenar=sides[1],
            olcu_durumu=KolonOlcuDurumu.KESIN,
            geometri_noktalari=tuple(points),
            kaynak_handle=handle,
            kaynak_handleleri=source_handles,
            kaynak_iliskileri=tuple({
                "cocuk_handle": str(entity.dxf.get("handle", "")),
                "katman": str(entity.dxf.get("layer", "")),
                "iliski_turu": "KAPALI_KONTUR_KENARI",
                "insert_zinciri": (),
            } for entity in source_entities),
        )
        fiziksel_izgara.setdefault(_hucre_anahtari(center, hucre_boyutu), []).append((kolon, shape))
        sonuc.kolonlar.append(kolon)
        sonuc.merkezler.append(center)
        sonuc.kisa_kenarlar.append(sides[0])

    # --- 2c. Standalone modelspace HATCH and legacy 2D POLYLINE rectangles ---
    def add_modelspace_rectangle(entity, points, sides, elevation, source_type):
        handle = str(entity.dxf.get("handle", ""))
        layer = str(entity.dxf.get("layer", ""))
        center = (sum(point[0] for point in points) / 4.0,
                  sum(point[1] for point in points) / 4.0)
        detail_context = rebar_detail_evidence_near_box(
            source_geometry_doc,
            (min(point[0] for point in points), min(point[1] for point in points),
             max(point[0] for point in points), max(point[1] for point in points)),
            layer, cache=rebar_context_cache,
        )
        if detail_context is not None:
            report_rebar_context(detail_context, center, handle)
            return
        shape = ("rect", tuple((x, y, elevation) for x, y in points))
        existing = next((item for item in _komsular(fiziksel_izgara, center, hucre_boyutu)
                         if item[0].katman.casefold() == layer.casefold()
                         and _ayni_blok_geometrisi(shape, item[1])), None)
        if existing is not None:
            old = existing[0]
            old.kaynak_handleleri = tuple(dict.fromkeys((*old.kaynak_handleleri, handle)))
            sonuc.cakisik_kolon_sayisi += 1
            return
        short, long = sides
        column = KolonBilgi(
            merkez=center,
            alan=short * long,
            kutu=(min(p[0] for p in points), min(p[1] for p in points),
                  max(p[0] for p in points), max(p[1] for p in points)),
            tur=source_type,
            entity=entity,
            handle=handle,
            katman=layer,
            kose_sayisi=4,
            kisa_kenar=short,
            uzun_kenar=long,
            olcu_durumu=KolonOlcuDurumu.KESIN,
            geometri_noktalari=tuple(points),
            kaynak_handle=handle,
            kaynak_handleleri=(handle,) if handle else (),
        )
        fiziksel_izgara.setdefault(_hucre_anahtari(center, hucre_boyutu), []).append((column, shape))
        sonuc.kolonlar.append(column)
        sonuc.merkezler.append(center)
        sonuc.kisa_kenarlar.append(short)

    for entity_index, hatch in enumerate(katmandakiler(msp, "HATCH", katmanlar)):
        if entity_index % 64 == 0:
            check_cancel()
        outline = _hatch_kolon_olculeri(hatch, birim_matrisi)
        if outline is None:
            sonuc.bulgular.append(Bulgu(
                "KOLON_HATCH_SINIRI_DESTEKLENMIYOR", "UYARI",
                _m("Seçili katmandaki HATCH tek, kapalı, düzlemsel ve doğrulanmış dikdörtgen sınır olarak çözülemedi; kolon adayı üretilmedi."),
                handle=str(hatch.dxf.get("handle", "")),
            ))
            continue
        points, sides = outline
        elevation = float(hatch.ocs().to_wcs((0, 0, hatch.dxf.elevation.z)).z)
        add_modelspace_rectangle(hatch, points, sides, elevation, "HATCH")

    for entity_index, polyline in enumerate(katmandakiler(msp, "POLYLINE", katmanlar)):
        if entity_index % 64 == 0:
            check_cancel()
        outline = _eski_poliline_kolon_geometrisi(polyline)
        if outline is None:
            sonuc.bulgular.append(Bulgu(
                "KOLON_ESKI_POLYLINE_DESTEKLENMIYOR", "UYARI",
                _m("Seçili katmandaki eski POLYLINE kapalı, düz kenarlı ve doğrulanmış dikdörtgen 2D kesit olarak çözülemedi."),
                handle=str(polyline.dxf.get("handle", "")),
                detay={"kapali": bool(getattr(polyline, "is_closed", False)),
                       "iki_boyutlu": bool(getattr(polyline, "is_2d_polyline", False))},
            ))
            continue
        points, sides, elevation = outline
        add_modelspace_rectangle(polyline, points, sides, elevation, "POLYLINE")

    # --- 3. INSERT (Blok) Kolonlar ---
    secili_katmanlar = {katman.upper() for katman in katmanlar}

    def nested_selected_geometry(name, inherited_layer, visited=frozenset()):
        if name in visited:
            return None
        try:
            block = doc.blocks.get(name)
        except (AttributeError, KeyError, TypeError):
            return None
        visited = visited | {name}
        for child in block:
            child_layer = inherited_layer if str(child.dxf.get("layer", "0")).upper() == "0" else str(child.dxf.layer)
            if child.dxftype() == "INSERT":
                nested = nested_selected_geometry(child.dxf.name, child_layer, visited)
                if nested is not None:
                    return (child, nested[1])
            elif child_layer.upper() in secili_katmanlar and child.dxftype() in ("LWPOLYLINE", "POLYLINE", "CIRCLE", "HATCH", "LINE"):
                return (child, child_layer)
        return None

    plan_kanitlari = {}
    genel_katmanlar = set()
    kimlik_tablolari = {}
    # Read once per block definition / per (block, reference layer): none of it
    # depends on where a reference is placed, and a drawing repeats few blocks
    # many times.
    kanit_okunan = set()
    blok_secimleri = {}
    hatch_cozulur = {}
    hatch_yerel = {}
    for entity_index, referans in enumerate(msp.query("INSERT")):
        if entity_index % 32 == 0:
            check_cancel()
        if referans.dxf.name in kanit_okunan:
            continue
        kanit_okunan.add(referans.dxf.name)
        kanit = _plan_kolon_kanitlari(doc.blocks.get(referans.dxf.name), secili_katmanlar)
        if kanit:
            plan_kanitlari[referans.dxf.name] = kanit[0]
            genel_katmanlar.update(kanit[1])
    for entity_index, ins in enumerate(msp.query("INSERT")):
        if entity_index % 32 == 0:
            check_cancel()
        blk = doc.blocks.get(ins.dxf.name)
        dis_katman_secili = ins.dxf.layer.upper() in secili_katmanlar
        secim = blok_secimleri.get((ins.dxf.name, ins.dxf.layer))
        if secim is None or secim[0] is not blk:
            nested_geometry = None
            for child in blk or ():
                if child.dxftype() == "INSERT":
                    inherited = _insert_etkin_katman(child, ins)
                    nested_geometry = nested_selected_geometry(child.dxf.name, inherited)
                    if nested_geometry is not None:
                        break
            hatchler = [
                e for e in blk or ()
                if e.dxftype() == "HATCH" and _insert_etkin_katman(e, ins).upper() in secili_katmanlar
            ]
            eskiler = [
                e for e in blk or ()
                if e.dxftype() in ("LWPOLYLINE", "POLYLINE", "CIRCLE")
                and (e.dxf.layer.upper() in secili_katmanlar
                     or (e.dxf.layer.upper() == "0" and dis_katman_secili))
            ]
            secim = blok_secimleri[(ins.dxf.name, ins.dxf.layer)] = (blk, nested_geometry, hatchler, eskiler)
        _, nested_geometry, hatchler, eskiler = secim
        if not hatchler and not eskiler and not dis_katman_secili and nested_geometry is None:
            continue
        handle = ins.dxf.handle if hasattr(ins.dxf, "handle") else ""
        ad = ins.dxf.name
        if nested_geometry is not None:
            nested_entity, nested_layer = nested_geometry
            sonuc.bulgular.append(Bulgu(
                "KOLON_IC_ICE_INSERT_DESTEKLENMIYOR", "UYARI",
                _m("Seçili kolon katmanında iç içe INSERT geometrisi bulundu; dönüşüm zinciri bu analiz yolunda çözümlenmedi."),
                handle=str(getattr(getattr(nested_entity, "dxf", None), "get", lambda *_: "")("handle", "") or handle),
                detay={"ebeveyn_insert_handle": handle, "katman": nested_layer,
                       "blok_adi": ins.dxf.name},
            ))

        xs = ins.dxf.get("xscale", 1.0)
        ys = ins.dxf.get("yscale", 1.0)
        # Per cell: the selected hatches, the selected outlines and the other
        # selected geometry of the reference's own block, each with its
        # effective layer. They come from the shared block walker; a reference
        # the walker path does not cover (see _gezgin_hucreleri) is read from
        # its definition as before.
        hucreler = _gezgin_hucreleri(ins, doc, blk, kimlik_tablolari, secili_katmanlar, dis_katman_secili)
        # A first cell handed over by the walker has passed this very test
        # (same matrix, same content box); otherwise the engine asks itself.
        if not (hucreler and hucreler[0][0] is not None) and not referans_gecerli(ins):
            sonuc.sifir_olcek_sayisi += 1
            sonuc.bulgular.append(
                Bulgu(
                    "BLOK_SIFIR_OLCEK",
                    "HATA",
                    _mf("{0} bloğunda sıfır ölçek bulundu, hayalet kolon oluşturulmadı", ad),
                    handle=handle,
                )
            )
            continue

        adaylar = []
        aday_siniflari = []
        for hatch in hatchler:
            cozulur = hatch_cozulur.get(id(hatch))
            if cozulur is None:
                cozulur = hatch_cozulur[id(hatch)] = _hatch_kolon_olculeri(hatch, birim_matrisi) is not None
            if not cozulur:
                sonuc.bulgular.append(Bulgu(
                    "KOLON_HATCH_SINIRI_DESTEKLENMIYOR", "UYARI",
                    _m("INSERT içindeki seçili HATCH tek, kapalı ve düzlemsel dikdörtgen sınır olarak çözülemedi; kolon adayı üretilmedi."),
                    handle=str(hatch.dxf.get("handle", "") or handle),
                    detay={"ebeveyn_insert_handle": handle,
                           "cocuk_handle": str(hatch.dxf.get("handle", "")),
                           "katman": _insert_etkin_katman(hatch, ins)},
                ))
        if hucreler is None:
            desteklenen = {id(entity) for entity in eskiler} | {id(entity) for entity in hatchler}
            hucre_hatchleri = [(e, _insert_etkin_katman(e, ins), None) for e in hatchler]
            hucre_eskileri = [(e, _insert_etkin_katman(e, ins), None) for e in eskiler]
            hucre_digerleri = [
                (child, _insert_etkin_katman(child, ins)) for child in blk or ()
                if id(child) not in desteklenen and child.dxftype() != "INSERT"
                and _insert_etkin_katman(child, ins).upper() in secili_katmanlar
                and child.dxftype() in ("LINE", "HATCH", "LWPOLYLINE", "POLYLINE", "CIRCLE")
            ]
            hucreler = [(yerlesim.matrix44(), row, col, hucre_hatchleri, hucre_eskileri, hucre_digerleri)
                        for yerlesim, row, col in _minsert_yerlesimleri(ins)]
            if len(hucreler) > 1:
                # The same per-cell rule as the walker's (pafta.donusum on the cell's own matrix).
                icerik = blok_icerik_kutusu(blk)
                hucreler = [hucre if donusum_durumu(hucre[0], icerik) == GECERLI
                            else (None, hucre[1], hucre[2], (), (), ()) for hucre in hucreler]
        else:
            ayrilmis = []
            for matrix, row, col, cocuklar in hucreler:
                if matrix is None:
                    ayrilmis.append((None, row, col, (), (), ()))
                    continue
                hucre_hatchleri, hucre_eskileri, hucre_digerleri = [], [], []
                for cocuk, cocuk_katmani, sinif in cocuklar:
                    tur = cocuk.dxftype()
                    if tur == "HATCH" and cocuk_katmani.upper() in secili_katmanlar:
                        hucre_hatchleri.append((cocuk, cocuk_katmani, sinif))
                    elif tur in ("LWPOLYLINE", "POLYLINE", "CIRCLE") and (
                            cocuk.dxf.layer.upper() in secili_katmanlar
                            or (cocuk.dxf.layer.upper() == "0" and dis_katman_secili)):
                        hucre_eskileri.append((cocuk, cocuk_katmani, sinif))
                    elif cocuk_katmani.upper() in secili_katmanlar:
                        hucre_digerleri.append((cocuk, cocuk_katmani))
                ayrilmis.append((matrix, row, col, hucre_hatchleri, hucre_eskileri, hucre_digerleri))
            hucreler = ayrilmis
        gecersiz_hucre_var = False
        for matrix, row, col, hucre_hatchleri, hucre_eskileri, hucre_digerleri in hucreler:
            if matrix is None:
                # The reference is judged by its first cell; this cell's own
                # transformation is not usable (pafta.donusum), so nothing is
                # measured from it and no column is produced.
                if not gecersiz_hucre_var:
                    gecersiz_hucre_var = True
                    sonuc.sifir_olcek_sayisi += 1
                sonuc.bulgular.append(Bulgu(
                    "BLOK_SIFIR_OLCEK", "HATA",
                    _mf("{0} bloğunda sıfır ölçek bulundu, hayalet kolon oluşturulmadı", ad),
                    handle=handle,
                    detay={"ebeveyn_insert_handle": handle, "yerlesim_kimligi": f"r{row}:c{col}"},
                ))
                continue
            for hatch, hatch_katmani, yaprak_sinifi in hucre_hatchleri:
                olcu = _hatch_kolon_olculeri(hatch, matrix, hatch_yerel)
                if olcu is not None:
                    pts, sides = olcu
                    bm = (sum(p[0] for p in pts) / 4, sum(p[1] for p in pts) / 4)
                    z = matrix.transform(hatch.ocs().to_wcs((0, 0, hatch.dxf.elevation.z))).z
                    shape = ("rect", tuple((x, y, z) for x, y in pts))
                    adaylar.append((bm, pts, sides, hatch_katmani, shape,
                                    hatch.dxf.get("handle", ""), row, col))
                    aday_siniflari.append(yaprak_sinifi)
            for entity, entity_katmani, yaprak_sinifi in hucre_eskileri:
                etkin_katman = entity_katmani.upper()
                if etkin_katman in genel_katmanlar:
                    if entity.dxftype() != "LWPOLYLINE" or entity.dxf.handle not in plan_kanitlari.get(ins.dxf.name, set()):
                        sonuc.bulgular.append(Bulgu(
                            "KOLON_ADAYI_BELIRSIZ", "UYARI",
                            _m("Genel katmandaki nesne kolon için yeterli aks ve tarama kanıtı taşımıyor; değerlendirme dışında bırakıldı."),
                            handle=handle,
                        ))
                        continue
                    olcu = dikdortgen_kenar_olculeri(entity)
                    aday = _eski_blok_adayi(entity, matrix)
                    if aday is not None and aday[1] is not None:
                        bm, shape = aday
                        points3 = shape[1]
                        if max(p[2] for p in points3) - min(p[2] for p in points3) <= max(olcu) * 1e-12:
                            class _Dortgen:
                                closed = True
                                def get_points(self, _format):
                                    return [(p[0], p[1], 0) for p in points3]
                            sides = dikdortgen_kenar_olculeri(_Dortgen())
                            if sides is not None:
                                adaylar.append((bm, [(p[0], p[1]) for p in points3], sides, entity.dxf.layer, shape,
                                                entity.dxf.get("handle", ""), row, col))
                                aday_siniflari.append(yaprak_sinifi if shape[0] == "rect" else None)
                    continue
                aday = _eski_blok_adayi(entity, matrix)
                if aday is not None:
                    bm, shape = aday
                    katman = entity_katmani
                    points = None
                    sides = None
                    if shape is not None and shape[0] == "rect":
                        points3 = shape[1]
                        sides = _wcs_dikdortgen_kenar_olculeri(points3)
                        if sides is not None:
                            points = [(point[0], point[1]) for point in points3]
                    if sides is None:
                        sonuc.bulgular.append(Bulgu(
                            "KOLON_INSERT_COCUGU_DESTEKLENMIYOR", "UYARI",
                            _m("INSERT içindeki seçili geometrinin fiziksel kesit ölçüsü doğrulanamadı; kaynak nesne kolon ölçüsü olarak kullanılmadı."),
                            handle=str(entity.dxf.get("handle", "") or handle),
                            detay={"ebeveyn_insert_handle": handle,
                                   "cocuk_handle": str(entity.dxf.get("handle", "")),
                                   "entity_turu": entity.dxftype(), "katman": etkin_katman},
                        ))
                    adaylar.append((bm, points, sides, katman, shape, entity.dxf.get("handle", ""), row, col))
                    # The walker classifies the leaf's own box. That is the box of
                    # the measured points only for a rectangle; a circle is given
                    # the exact box of its transformed outline (_daire_kutusu) and
                    # an unmeasured outline stays unresolved, exactly as before.
                    aday_siniflari.append(yaprak_sinifi if shape is not None and shape[0] == "rect" else None)
                else:
                    sonuc.bulgular.append(Bulgu(
                        "KOLON_INSERT_COCUGU_DESTEKLENMIYOR", "UYARI",
                        _m("INSERT içindeki seçili geometrik nesne desteklenen doğrulanmış kolon sınırına çevrilemedi."),
                        handle=str(entity.dxf.get("handle", "") or handle),
                        detay={"ebeveyn_insert_handle": handle,
                               "cocuk_handle": str(entity.dxf.get("handle", "")),
                               "entity_turu": entity.dxftype(), "katman": etkin_katman},
                    ))

            for child, child_layer in hucre_digerleri:
                sonuc.bulgular.append(Bulgu(
                    "KOLON_INSERT_COCUGU_DESTEKLENMIYOR", "UYARI",
                    _m("INSERT içindeki seçili katman geometrisi bu analiz yolunda bağımsız kolon sınırı olarak çözümlenmedi."),
                    handle=str(child.dxf.get("handle", "") or handle),
                    detay={"ebeveyn_insert_handle": handle,
                           "cocuk_handle": str(child.dxf.get("handle", "")),
                           "entity_turu": child.dxftype(), "katman": child_layer},
                ))

        adaylar = _kirpmaya_gore_ayikla(ins, adaylar, sonuc, handle, aday_siniflari)
        for bm, pts, sides, katman, shape, child_handle, row, col in adaylar:
            placement_id = f"r{row}:c{col}" if row is not None else ""
            relation = {
                "cocuk_handle": child_handle,
                "ebeveyn_insert_handle": handle,
                "insert_zinciri": (handle,),
                "yerlesim_kimligi": placement_id,
            }
            mevcut = next((item for item in _komsular(fiziksel_izgara, bm, hucre_boyutu)
                           if item[0].katman.casefold() == katman.casefold()
                           and _ayni_blok_geometrisi(shape, item[1])), None)
            if mevcut is not None:
                eski = mevcut[0]
                relation_keys = {(x.get("cocuk_handle"), x.get("ebeveyn_insert_handle"), x.get("yerlesim_kimligi")) for x in eski.kaynak_iliskileri}
                if (child_handle, handle, placement_id) not in relation_keys:
                    eski.kaynak_iliskileri = eski.kaynak_iliskileri + (relation,)
                if sides and eski.olcu_durumu == KolonOlcuDurumu.BELIRSIZ:
                    eski.alan = sides[0] * sides[1]
                    eski.kutu = (min(p[0] for p in pts), min(p[1] for p in pts),
                                 max(p[0] for p in pts), max(p[1] for p in pts))
                    eski.entity, eski.handle, eski.katman = ins, handle, katman
                    eski.kose_sayisi = 4
                    eski.kisa_kenar, eski.uzun_kenar = sides
                    eski.olcu_durumu = KolonOlcuDurumu.KESIN
                    sonuc.kisa_kenarlar.append(sides[0])
                sonuc.cakisik_blok_sayisi += 1
                sonuc.bulgular.append(
                    Bulgu(
                        "BLOK_CAKISIK", "BILGI",
                        _mf("{0} bloğunda çakışık geometri tespit edildi", ad),
                        konum=bm, handle=handle,
                    )
                )
                continue

            kb = KolonBilgi(
                merkez=bm,
                alan=sides[0] * sides[1] if sides else 0.0,
                kutu=(min(p[0] for p in pts), min(p[1] for p in pts),
                      max(p[0] for p in pts), max(p[1] for p in pts)) if pts else (bm[0], bm[1], bm[0], bm[1]),
                tur="INSERT",
                entity=ins,
                handle=handle,
                katman=katman,
                kose_sayisi=4 if pts else 0,
                kisa_kenar=sides[0] if sides else 0.0,
                uzun_kenar=sides[1] if sides else 0.0,
                olcu_durumu=KolonOlcuDurumu.KESIN if sides else KolonOlcuDurumu.BELIRSIZ,
                geometri_noktalari=tuple((float(p[0]), float(p[1])) for p in pts)
                if pts and sides else (),
                kaynak_handle=child_handle,
                kaynak_handleleri=(child_handle,) if child_handle else (),
                kaynak_insert_handle=handle,
                insert_zinciri=(handle,),
                yerlesim_kimligi=placement_id,
                yerlesim_satir=row,
                yerlesim_sutun=col,
                kaynak_iliskileri=(relation,),
            )
            fiziksel_izgara.setdefault(_hucre_anahtari(bm, hucre_boyutu), []).append((kb, shape))
            sonuc.kolonlar.append(kb)
            sonuc.merkezler.append(bm)
            if sides:
                sonuc.kisa_kenarlar.append(sides[0])

    _kucuk_daireleri_ayir(sonuc)
    return sonuc


# A circle smaller than this fraction of the median short side of the
# rectangular columns on its own layer is a dot or a bar, not a column: Sta4CAD
# column layout plans put 0.6 mm marker dots (3 cm at 1/50) and bars on the
# column layer. Real circular columns are the size of the rectangular ones.
# Unit-free; needs at least _KUCUK_DAIRE_MIN_ORNEK rectangles (docs §37).
_KUCUK_DAIRE_ORANI = 0.25
_KUCUK_DAIRE_MIN_ORNEK = 3


def _kucuk_daireleri_ayir(sonuc):
    import statistics
    kisa = {}
    for k in sonuc.kolonlar:
        if k.tur != "CIRCLE" and k.kisa_kenar > 0:
            kisa.setdefault(k.katman.casefold(), []).append(k.kisa_kenar)
    ayrilan = []
    for d in [k for k in sonuc.kolonlar if k.tur == "CIRCLE"]:
        ornek = kisa.get(d.katman.casefold(), [])
        if len(ornek) >= _KUCUK_DAIRE_MIN_ORNEK and d.kisa_kenar < _KUCUK_DAIRE_ORANI * statistics.median(ornek):
            ayrilan.append(d)
    for d in ayrilan:
        sonuc.kolonlar.remove(d)
        if d.merkez in sonuc.merkezler:
            sonuc.merkezler.remove(d.merkez)
        if d.kisa_kenar in sonuc.kisa_kenarlar:
            sonuc.kisa_kenarlar.remove(d.kisa_kenar)
    if ayrilan:
        sonuc.bulgular.append(Bulgu(
            "KOLON_KUCUK_DAIRE", "BILGI",
            _mf("Aynı katmandaki dikdörtgen kolonların kısa kenar medyanının dörtte birinden küçük {0} daire "
                "kolon sayılmadı (işaret noktası veya donatı çizimi gibi); kaynak nesneler korundu.", len(ayrilan)),
            konum=ayrilan[0].merkez, handle=ayrilan[0].handle,
            detay={"daire_handleleri": [d.handle for d in ayrilan][:50]},
        ))
