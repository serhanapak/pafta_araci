"""Paylaşılan, dar kapsamlı geometri ölçüm yardımcıları."""

import math
from pafta.dil import _m, _mf


def genislik_sinirlari(alt, ust, koordinat_buyuklugu=0.0):
    """Member-width limits widened by floating-point noise only.

    A width drawn exactly on a limit (10 cm, 80 cm) is computed from
    coordinates as a difference of projections, so it lands a few ULPs of the
    coordinate magnitude on either side of the limit; a rotated or shifted
    copy of the same drawing then gave a different answer. The allowance is
    ``max(16 ULP of the coordinate magnitude, 1e-9 of the limit)``: for the
    80 cm limit that is 0.8 nanometres, far below anything a drawing can
    mean, so no deliberately drawn width changes side.
    """
    try:
        magnitude = abs(float(koordinat_buyuklugu))
    except (TypeError, ValueError, OverflowError):
        magnitude = 0.0
    if not math.isfinite(magnitude):
        magnitude = 0.0
    noise = 16.0 * math.ulp(max(magnitude, 1.0))
    return alt - max(noise, 1e-9 * alt), ust + max(noise, 1e-9 * ust)


def koordinat_buyuklugu(noktalar):
    """Largest finite absolute coordinate of 2D points (0.0 if there is none)."""
    largest = 0.0
    for point in noktalar:
        for value in point[:2]:
            try:
                value = abs(float(value))
            except (TypeError, ValueError, OverflowError):
                continue
            if math.isfinite(value) and value > largest:
                largest = value
    return largest


def basit_poligon_ozellikleri(noktalar):
    """Validate a flat simple polygon without inventing section dimensions.

    This is a fallback for closed carrier contours that are not orthogonal.
    It establishes only polygon topology and area/perimeter; it deliberately
    does not infer a column/wall class, thickness, or engineering suitability.
    Self-crossing, touching, degenerate and non-finite rings are rejected.
    """
    try:
        points = [(float(point[0]), float(point[1])) for point in noktalar]
    except (TypeError, ValueError, IndexError, OverflowError):
        return None
    if not all(math.isfinite(value) for point in points for value in point):
        return None
    cleaned = []
    for point in points:
        if not cleaned or point != cleaned[-1]:
            cleaned.append(point)
    if len(cleaned) > 1 and cleaned[0] == cleaned[-1]:
        cleaned.pop()
    if len(cleaned) < 3:
        return None
    x0, x1 = min(p[0] for p in cleaned), max(p[0] for p in cleaned)
    y0, y1 = min(p[1] for p in cleaned), max(p[1] for p in cleaned)
    span = max(x1 - x0, y1 - y0)
    coord_scale = max(1.0, *(abs(value) for point in cleaned for value in point))
    eps = max(span * 1e-12, math.ulp(coord_scale) * 16)
    if not math.isfinite(span) or span <= eps:
        return None
    edges = list(zip(cleaned, cleaned[1:] + cleaned[:1]))
    if any(math.dist(a, b) <= eps for a, b in edges):
        return None

    # orient(a, b, p) = |AB| * (signed distance of p from line AB): a length squared. "p is
    # within eps of line AB" is therefore |orient| <= eps * |AB|, each orientation against the
    # length of ITS OWN line. The former eps * max(1, |AB|, |CD|) mixed a length with the
    # implicit drawing unit 1 and with the other edge's length: below one unit (or next to a
    # much longer edge) the sign of a real crossing was zeroed and the crossing missed (Codex
    # X1/X2). Every edge is longer than eps here, so no threshold is zero.
    def orient(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    def on_segment(a, b, p, tol):
        return (min(a[0], b[0]) - eps <= p[0] <= max(a[0], b[0]) + eps
                and min(a[1], b[1]) - eps <= p[1] <= max(a[1], b[1]) + eps
                and abs(orient(a, b, p)) <= tol)

    def intersects(a, b, c, d):
        o1, o2, o3, o4 = orient(a, b, c), orient(a, b, d), orient(c, d, a), orient(c, d, b)
        sab, scd = eps * math.dist(a, b), eps * math.dist(c, d)
        if ((o1 > sab and o2 < -sab) or (o1 < -sab and o2 > sab)) and (
            (o3 > scd and o4 < -scd) or (o3 < -scd and o4 > scd)
        ):
            return True
        return ((abs(o1) <= sab and on_segment(a, b, c, sab))
                or (abs(o2) <= sab and on_segment(a, b, d, sab))
                or (abs(o3) <= scd and on_segment(c, d, a, scd))
                or (abs(o4) <= scd and on_segment(c, d, b, scd)))

    count = len(edges)
    for i, (a, b) in enumerate(edges):
        for j in range(i + 1, count):
            if j == i + 1 or (i == 0 and j == count - 1):
                continue
            if intersects(a, b, *edges[j]):
                return None
    local = [(point[0] - x0, point[1] - y0) for point in cleaned]
    twice_area = sum(local[i][0] * local[(i + 1) % count][1]
                     - local[(i + 1) % count][0] * local[i][1]
                     for i in range(count))
    area = abs(twice_area) / 2.0
    if not math.isfinite(area) or area <= eps * eps:
        return None
    perimeter = sum(math.dist(a, b) for a, b in edges)
    if not math.isfinite(perimeter) or perimeter <= 0:
        return None
    return {
        "sekil": "DUZENSIZ",
        "koseler": tuple(cleaned),
        "alan": area,
        "cevre": perimeter,
        "kose_sayisi": len(cleaned),
        "geometri_guveni": "BASIT_KAPALI_POLIGON",
        "fiziksel_tur": "BELIRSIZ",
        "fiziksel_olcu_guveni": "YOK",
    }


TEMAS_ULP_KATI = 32
TEMAS_MUTLAK_TABAN = 1e-12


def temas_sayisal_toleransi(koordinat_olcegi):
    """Numeric tolerance of the contact predicates: 32 ULP of the coordinate scale, at
    least 1e-12. One definition for the beam-end, column and wall-outline contacts, so the
    same gap is not "touching" on one side of a relation and "apart" on the other (Astra
    B06). It covers floating-point rounding only; it is not a drawing tolerance."""
    try:
        olcek = abs(float(koordinat_olcegi))
    except (TypeError, ValueError, OverflowError):
        olcek = 1.0
    if not math.isfinite(olcek):
        olcek = 1.0
    return max(math.ulp(max(1.0, olcek)) * TEMAS_ULP_KATI, TEMAS_MUTLAK_TABAN)


def segment_poligon_mesafesi(segment, poligon):
    """Return the 2D distance between a finite segment and a polygon outline.

    A result of zero includes intersection or an endpoint inside the polygon.
    This is geometric proximity only: it does not establish a structural
    support or a physical connection.
    """
    try:
        # Exactly two coordinates are read from each point; a point with fewer is no
        # point (IndexError), not an unpacking error later on (Astra B04).
        a = (float(segment[0][0]), float(segment[0][1]))
        b = (float(segment[1][0]), float(segment[1][1]))
        ring = [(float(point[0]), float(point[1])) for point in poligon]
    except (TypeError, ValueError, IndexError, KeyError, OverflowError):
        return None
    if len(ring) < 3 or not all(math.isfinite(v) for p in (a, b, *ring) for v in p):
        return None
    if a == b:
        return None

    def point_segment_distance(point, start, end):
        dx, dy = end[0] - start[0], end[1] - start[1]
        length2 = dx * dx + dy * dy
        if length2 == 0:
            return math.dist(point, start)
        t = max(0.0, min(1.0, ((point[0] - start[0]) * dx
                              + (point[1] - start[1]) * dy) / length2))
        return math.hypot(point[0] - (start[0] + t * dx),
                          point[1] - (start[1] + t * dy))

    def inside(point):
        x, y = point
        value = False
        for index, start in enumerate(ring):
            end = ring[(index + 1) % len(ring)]
            if (start[1] > y) != (end[1] > y):
                crossing = start[0] + (y - start[1]) * (end[0] - start[0]) / (end[1] - start[1])
                if x < crossing:
                    value = not value
        return value

    if inside(a) or inside(b):
        return 0.0

    span = max(max(p[0] for p in ring) - min(p[0] for p in ring),
               max(p[1] for p in ring) - min(p[1] for p in ring), math.dist(a, b))
    coordinate_scale = max(1.0, *(abs(value) for point in (a, b, *ring) for value in point))
    eps = max(span * 1e-12, math.ulp(coordinate_scale) * 16)

    def intersects(c, d):
        abx, aby = b[0] - a[0], b[1] - a[1]
        cdx, cdy = d[0] - c[0], d[1] - c[1]
        ab_length = math.hypot(abx, aby)
        cd_length = math.hypot(cdx, cdy)
        cross = abx * cdy - aby * cdx
        acx, acy = c[0] - a[0], c[1] - a[1]
        if abs(cross) <= eps * (ab_length + cd_length):
            if abs(acx * aby - acy * abx) > eps * ab_length:
                return False
            return (max(min(a[0], b[0]), min(c[0], d[0]))
                    <= min(max(a[0], b[0]), max(c[0], d[0])) + eps
                    and max(min(a[1], b[1]), min(c[1], d[1]))
                    <= min(max(a[1], b[1]), max(c[1], d[1])) + eps)
        t = (acx * cdy - acy * cdx) / cross
        u = (acx * aby - acy * abx) / cross
        # t/u are dimensionless segment parameters; compare each against a
        # tolerance normalized by its own segment length rather than mixing
        # world-coordinate units with [0, 1].
        t_eps = eps / ab_length
        u_eps = eps / cd_length
        return -t_eps <= t <= 1.0 + t_eps and -u_eps <= u <= 1.0 + u_eps

    best = math.inf
    for index, c in enumerate(ring):
        d = ring[(index + 1) % len(ring)]
        if intersects(c, d):
            return 0.0
        best = min(best, point_segment_distance(a, c, d),
                   point_segment_distance(b, c, d),
                   point_segment_distance(c, a, b),
                   point_segment_distance(d, a, b))
    return best if math.isfinite(best) else None


# DWG stores vertices as rounded decimals. A rotated section on a 1/50 sheet
# drawn in paper metres, rounded to six decimals (0.005 cm), deviates from
# exact right angles by up to 1.5e-4 of its size (measured over rotations of
# 25/25, 30/70 and L sections; P047 itself 5e-5). 2e-4 of the size (0.14 mm
# on 70 cm) absorbs that rounding and still rejects a drawn skew or taper.
DIKDORTGEN_BAGIL_TOLERANSI = 2e-4


def _nokta_dogru_parcasi_uzakligi(p, a, b):
    """Euclidean distance from p to the closed segment a-b (computed at a's origin)."""
    abx, aby = b[0] - a[0], b[1] - a[1]
    apx, apy = p[0] - a[0], p[1] - a[1]
    denom = abx * abx + aby * aby
    t = 0.0 if denom == 0 else max(0.0, min(1.0, (apx * abx + apy * aby) / denom))
    return math.hypot(apx - t * abx, apy - t * aby)


def sadelestirme_sapmasi_kabul(ozgun, kalan_indeksler, sinir):
    """Check a vertex simplification against the ORIGINAL ring, not neighbour triples.

    ``ozgun`` is the cyclic ring before simplification and ``kalan_indeksler``
    the indices (into ``ozgun``, increasing) that survived. Each removed vertex
    lies, in cyclic order, between two surviving vertices; its distance to that
    final edge must not exceed ``sinir``. Repeated local deletions otherwise let
    a real deviation (a 3 cm notch on a 600 x 30 cm outline) vanish one small
    step at a time, and the result depended on start vertex and winding.
    """
    n = len(ozgun)
    kalan = sorted(kalan_indeksler)
    if len(kalan) < 2 or n == len(kalan):
        return True
    for j, start in enumerate(kalan):
        end = kalan[(j + 1) % len(kalan)]
        a, b = ozgun[start], ozgun[end]
        i = (start + 1) % n
        while i != end:
            if _nokta_dogru_parcasi_uzakligi(ozgun[i], a, b) > sinir:
                return False
            i = (i + 1) % n
    return True


def yayli_halka_ozellikleri(noktalar, bulgeler):
    """Exact signed-area-free properties of a closed ring with DXF bulges.

    ``bulgeler[i]`` is the bulge of the segment from vertex i to vertex i+1
    (the last one closes the ring), in the same plane orientation as the
    points. Returns ``(alan, (cx, cy), (xmin, ymin, xmax, ymax))`` with the
    area and centroid of the region bounded by the arcs (polygon plus or
    minus each circular segment) and a box that contains every arc, or None
    for a degenerate ring. CD-04: a capsule 100 x 40 with r=20 caps has area
    2400 + 400*pi and spans x = -20..80, not the 2400 / 0..60 of its vertices.
    """
    n = len(noktalar)
    if n < 2 or len(bulgeler) != n:
        return None
    ox, oy = float(noktalar[0][0]), float(noktalar[0][1])
    pts = [(float(x) - ox, float(y) - oy) for x, y in noktalar]
    a2 = sx = sy = 0.0
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        c = x0 * y1 - x1 * y0
        a2 += c
        sx += (x0 + x1) * c
        sy += (y0 + y1) * c
    area = a2 / 2.0
    mx_, my_ = sx / 6.0, sy / 6.0  # first moments of the polygon (signed)
    for i in range(n):
        b = float(bulgeler[i])
        if not math.isfinite(b):
            return None
        if b == 0.0:
            continue
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0
        chord = math.hypot(dx, dy)
        if chord == 0.0:
            continue
        theta = 4.0 * math.atan(abs(b))          # included angle of the arc
        r = chord / (2.0 * math.sin(theta / 2.0))
        nr = (dy / chord, -dx / chord)            # right of travel
        sgn = 1.0 if b > 0 else -1.0
        sag = abs(b) * chord / 2.0
        mid = ((x0 + x1) / 2.0, (y0 + y1) / 2.0)
        arc_mid = (mid[0] + sgn * sag * nr[0], mid[1] + sgn * sag * nr[1])
        center = (arc_mid[0] - sgn * r * nr[0], arc_mid[1] - sgn * r * nr[1])
        seg_area = r * r / 2.0 * (theta - math.sin(theta))
        alpha = theta / 2.0
        g = 4.0 * r * math.sin(alpha) ** 3 / (3.0 * (2.0 * alpha - math.sin(2.0 * alpha)))
        seg_c = (center[0] + sgn * g * nr[0], center[1] + sgn * g * nr[1])
        # A CCW (b>0) arc bulges to the right of travel: outside a CCW ring.
        area += sgn * seg_area
        mx_ += sgn * seg_area * seg_c[0]
        my_ += sgn * seg_area * seg_c[1]
        # Box: arc end points plus the axis extremes the arc sweeps through.
        a0 = math.atan2(y0 - center[1], x0 - center[0])
        sweep = sgn * theta
        for k in range(4):
            ang = k * math.pi / 2.0
            rel = (ang - a0) % (2.0 * math.pi) if sweep > 0 else (a0 - ang) % (2.0 * math.pi)
            if rel <= abs(sweep):
                xs.append(center[0] + r * math.cos(ang))
                ys.append(center[1] + r * math.sin(ang))
    if not math.isfinite(area) or abs(area) <= 0.0:
        return None
    cx, cy = mx_ / area, my_ / area
    return (abs(area), (ox + cx, oy + cy), (ox + min(xs), oy + min(ys), ox + max(xs), oy + max(ys)))


def ortogonal_poligon_ozellikleri(noktalar, kapali=True, *, yerel_olcek=True):
    """Describe a simple straight-edged orthogonal polygon in its local frame.

    The returned dimensions describe raw CAD geometry only. They do not
    identify a physical structural element or establish a drawing unit.
    Curved, open, self-intersecting, non-orthogonal and degenerate contours
    are rejected rather than approximated by their bounding box.

    The size-relative fit uses the polygon's local spans by default, so a
    rigid rotation does not change the alignment allowance.
    """
    if not kapali:
        return None
    try:
        points = [(float(point[0]), float(point[1])) for point in noktalar]
    except (TypeError, ValueError, IndexError, OverflowError):
        return None
    if len(points) < 4 or not all(math.isfinite(value) for point in points for value in point):
        return None

    extent = max(
        max(point[0] for point in points) - min(point[0] for point in points),
        max(point[1] for point in points) - min(point[1] for point in points),
    )
    if yerel_olcek:
        # Before the local frame exists use an intrinsic length for cleanup.
        # The final alignment test below uses the actual local extents.
        extent = max(math.dist(a, b) for a, b in zip(points, points[1:] + points[:1]))
    coordinate_scale = max(1.0, *(abs(value) for point in points for value in point))
    tolerance = max(extent * 1e-10, math.ulp(coordinate_scale) * 8)
    if extent <= tolerance:
        return None

    # Remove only repeated points and same-direction collinear vertices.
    normalized = []
    for point in points:
        if not normalized or math.dist(normalized[-1], point) > tolerance:
            normalized.append(point)
    if len(normalized) > 1 and math.dist(normalized[0], normalized[-1]) <= tolerance:
        normalized.pop()
    ozgun = list(normalized)
    kalan = list(range(len(normalized)))
    collinear_limit = max(tolerance, extent * DIKDORTGEN_BAGIL_TOLERANSI)
    changed = True
    while changed and len(normalized) >= 3:
        changed = False
        for index, current in enumerate(normalized):
            previous = normalized[index - 1]
            following = normalized[(index + 1) % len(normalized)]
            incoming = (current[0] - previous[0], current[1] - previous[1])
            outgoing = (following[0] - current[0], following[1] - current[1])
            len_in, len_out = math.hypot(*incoming), math.hypot(*outgoing)
            if min(len_in, len_out) <= tolerance:
                return None
            cross = incoming[0] * outgoing[1] - incoming[1] * outgoing[0]
            dot = incoming[0] * outgoing[0] + incoming[1] * outgoing[1]
            if dot >= 0 and abs(cross) <= (len_in + len_out) * collinear_limit:
                normalized.pop(index)
                kalan.pop(index)
                changed = True
                break
    if len(normalized) < 4:
        return None
    # CD-12: the cumulative result must stay within the same allowance of
    # every original vertex; otherwise this is a real deviation, not a
    # redundant collinear vertex, and no exact orthogonal shape is reported.
    if not sadelestirme_sapmasi_kabul(ozgun, kalan, collinear_limit):
        return None

    # Select a canonical frame from the set of edge directions, not the first
    # vertex/edge. Equivalent cyclic shifts and reversed winding then produce
    # the same local axes.
    edge_angles = []
    for index, point in enumerate(normalized):
        following = normalized[(index + 1) % len(normalized)]
        dx, dy = following[0] - point[0], following[1] - point[1]
        length = math.hypot(dx, dy)
        if length <= tolerance:
            return None
        edge_angles.append(math.atan2(dy, dx) % (math.pi / 2))
    angle = min(edge_angles)
    # Refine by the length-weighted mean deviation of all edges from that
    # direction: rounding tilts each edge a little, and a short edge alone
    # is the least reliable reference. Exact polygons are unchanged.
    edge_lengths = [
        math.dist(point, normalized[(index + 1) % len(normalized)])
        for index, point in enumerate(normalized)
    ]
    quarter = math.pi / 2
    deviations = [((value - angle + quarter / 2) % quarter) - quarter / 2 for value in edge_angles]
    angle += sum(d * w for d, w in zip(deviations, edge_lengths)) / sum(edge_lengths)
    u = (math.cos(angle), math.sin(angle))
    v = (-u[1], u[0])
    origin = min(normalized)
    local = [
        ((point[0] - origin[0]) * u[0] + (point[1] - origin[1]) * u[1],
         (point[0] - origin[0]) * v[0] + (point[1] - origin[1]) * v[1])
        for point in normalized
    ]
    if yerel_olcek:
        # The WCS bounding box of a rotated beam changes even under a rigid
        # rotation. Measure its span in the fitted frame instead.
        extent = max(max(axis) - min(axis) for axis in zip(*local))
    edges = []
    for index, point in enumerate(local):
        following = local[(index + 1) % len(local)]
        dx, dy = following[0] - point[0], following[1] - point[1]
        length = math.hypot(dx, dy)
        if length <= tolerance:
            return None
        if min(abs(dy), abs(dx)) > max(tolerance, extent * DIKDORTGEN_BAGIL_TOLERANSI):
            return None
    # Snap the rounded local coordinates onto shared edge lines, so the exact
    # tests below (intersections, profiles, arm thicknesses) see the polygon
    # the rounding came from rather than slivers of 1e-5 of its size.
    align = extent * DIKDORTGEN_BAGIL_TOLERANSI

    def snapped(axis):
        order = sorted(range(len(local)), key=lambda i: local[i][axis])
        result, cluster = {}, []
        for i in order + [None]:
            if i is not None and (not cluster or local[i][axis] - local[cluster[-1]][axis] <= align):
                cluster.append(i)
                continue
            mean = sum(local[j][axis] for j in cluster) / len(cluster)
            result.update({j: mean for j in cluster})
            cluster = [i] if i is not None else []
        return result

    snap_u, snap_v = snapped(0), snapped(1)
    local = [(snap_u[i], snap_v[i]) for i in range(len(local))]
    for index, point in enumerate(local):
        following = local[(index + 1) % len(local)]
        if math.hypot(following[0] - point[0], following[1] - point[1]) <= tolerance:
            return None
        edges.append((point, following))
    for index, current in enumerate(local):
        previous, following = local[index - 1], local[(index + 1) % len(local)]
        incoming = (current[0] - previous[0], current[1] - previous[1])
        outgoing = (following[0] - current[0], following[1] - current[1])
        cross = incoming[0] * outgoing[1] - incoming[1] * outgoing[0]
        dot = incoming[0] * outgoing[0] + incoming[1] * outgoing[1]
        if abs(cross) <= tolerance * (math.hypot(*incoming) + math.hypot(*outgoing)) and dot < 0:
            return None

    # A simple polygon cannot have intersections between non-adjacent edges.
    # In the local orthogonal frame this axis-aligned segment check is exact
    # to the scale-relative floating-point tolerance above.
    def intersects(a, b, c, d):
        ax, ay = a; bx, by = b; cx, cy = c; dx, dy = d
        if abs(ay - by) <= tolerance and abs(cy - dy) <= tolerance:
            return abs(ay - cy) <= tolerance and max(min(ax, bx), min(cx, dx)) <= min(max(ax, bx), max(cx, dx)) + tolerance
        if abs(ax - bx) <= tolerance and abs(cx - dx) <= tolerance:
            return abs(ax - cx) <= tolerance and max(min(ay, by), min(cy, dy)) <= min(max(ay, by), max(cy, dy)) + tolerance
        if abs(ay - by) <= tolerance:
            return min(ax, bx) - tolerance <= cx <= max(ax, bx) + tolerance and min(cy, dy) - tolerance <= ay <= max(cy, dy) + tolerance
        return min(cx, dx) - tolerance <= ax <= max(cx, dx) + tolerance and min(ay, by) - tolerance <= cy <= max(ay, by) + tolerance

    count = len(edges)
    for i in range(count):
        for j in range(i + 1, count):
            if j == i + 1 or (i == 0 and j == count - 1):
                continue
            if intersects(*edges[i], *edges[j]):
                return None

    signed_twice_area = sum(
        local[i][0] * local[(i + 1) % count][1]
        - local[(i + 1) % count][0] * local[i][1]
        for i in range(count)
    )
    area = abs(signed_twice_area) / 2
    if not math.isfinite(area) or area <= tolerance * tolerance:
        return None
    orientation = 1 if signed_twice_area > 0 else -1
    reflex = 0
    interior_angles = []
    for index, current in enumerate(local):
        previous, following = local[index - 1], local[(index + 1) % count]
        incoming = (current[0] - previous[0], current[1] - previous[1])
        outgoing = (following[0] - current[0], following[1] - current[1])
        cross = incoming[0] * outgoing[1] - incoming[1] * outgoing[0]
        if orientation * cross < -tolerance * (math.hypot(*incoming) + math.hypot(*outgoing)):
            reflex += 1
            interior_angles.append(270.0)
        else:
            interior_angles.append(90.0)

    def distinct_axis_values(axis):
        values = sorted(point[axis] for point in local)
        unique = []
        for value in values:
            if not unique or value - unique[-1] > tolerance:
                unique.append(value)
        return unique

    u_values, v_values = distinct_axis_values(0), distinct_axis_values(1)
    if len(u_values) < 2 or len(v_values) < 2:
        return None
    def make_profiles(profile_points):
        values = sorted(point[1] for point in profile_points)
        scan_levels = []
        for value in values:
            if not scan_levels or value - scan_levels[-1] > tolerance:
                scan_levels.append(value)
        profile_edges = [
            (profile_points[i], profile_points[(i + 1) % count])
            for i in range(count)
        ]
        profiles = []
        for lower, upper in zip(scan_levels, scan_levels[1:]):
            if upper - lower <= tolerance:
                continue
            scan_at = (lower + upper) / 2
            crossings = []
            for (x1, y1), (x2, y2) in profile_edges:
                if (y1 <= scan_at < y2) or (y2 <= scan_at < y1):
                    crossings.append(x1 + (scan_at - y1) * (x2 - x1) / (y2 - y1))
            crossings.sort()
            if len(crossings) % 2:
                return None
            intervals = [(crossings[i], crossings[i + 1]) for i in range(0, len(crossings), 2)]
            if any(end - start <= tolerance for start, end in intervals):
                return None
            profiles.append((lower, upper, tuple(end - start for start, end in intervals)))
        return profiles or None

    profile_v = make_profiles(local)
    profile_u = make_profiles([(point[1], point[0]) for point in local])
    if profile_v is None or profile_u is None:
        return None

    def profile_shape(profiles):
        counts = [len(profile[2]) for profile in profiles]
        one = [index for index, value in enumerate(counts) if value == 1]
        two = [index for index, value in enumerate(counts) if value == 2]
        if one and two and all(value in (1, 2) for value in counts):
            one_at_edge = one == list(range(len(one))) or one == list(range(len(counts) - len(one), len(counts)))
            two_contiguous = two == list(range(min(two), max(two) + 1))
            if one_at_edge and two_contiguous:
                return "U"
        if all(value == 1 for value in counts):
            widths = [profile[2][0] for profile in profiles]
            levels = []
            for width in sorted(widths):
                if not levels or width - levels[-1] > tolerance:
                    levels.append(width)
            widest = max(widths)
            wide = [index for index, width in enumerate(widths) if abs(width - widest) <= tolerance]
            if len(levels) == 2 and (
                wide == list(range(len(wide)))
                or wide == list(range(len(widths) - len(wide), len(widths)))
            ):
                return "T"
        return "BILESIK"

    if reflex == 0 and count == 4:
        shape = "DIKDORTGEN"
        slab_profiles = profile_v
    elif reflex == 1 and count == 6:
        shape = "L"
        slab_profiles = profile_v
    elif reflex == 2:
        shape_v, shape_u = profile_shape(profile_v), profile_shape(profile_u)
        meaningful = {value for value in (shape_v, shape_u) if value in ("U", "T")}
        shape = meaningful.pop() if len(meaningful) == 1 else "BILESIK"
        slab_profiles = profile_v if shape_v == shape else profile_u
    else:
        shape = "BILESIK"
        slab_profiles = profile_v
    slab_interval_counts = [len(profile[2]) for profile in slab_profiles]

    u_span, v_span = u_values[-1] - u_values[0], v_values[-1] - v_values[0]
    if v_span > u_span + tolerance:
        major_axis = v
        angle_confidence = "KESIN_GEOMETRI"
    elif u_span > v_span + tolerance:
        major_axis = u
        angle_confidence = "KESIN_GEOMETRI"
    else:
        major_axis = u
        angle_confidence = "YON_BELIRSIZ"
    arm_thicknesses = None
    arm_thickness_confidence = "BELIRSIZ"
    if shape == "L":
        l_measurements = []
        for profiles in (profile_v, profile_u):
            widths = [profile[2][0] for profile in profiles if len(profile[2]) == 1]
            if len(widths) != len(profiles):
                continue
            distinct = []
            for width in sorted(widths):
                if not distinct or width - distinct[-1] > tolerance:
                    distinct.append(width)
            if len(distinct) != 2:
                continue
            widest = distinct[-1]
            wide_band = sum(
                profile[1] - profile[0]
                for profile in profiles
                if abs(profile[2][0] - widest) <= tolerance
            )
            l_measurements.append(tuple(sorted((distinct[0], wide_band))))
        if l_measurements and all(
            all(abs(a - b) <= tolerance for a, b in zip(l_measurements[0], candidate))
            for candidate in l_measurements[1:]
        ):
            arm_thicknesses = l_measurements[0]
            arm_thickness_confidence = "KESIN_GEOMETRI"
    elif shape == "U" and all(count in (1, 2) for count in slab_interval_counts):
        one_indices = [index for index, count in enumerate(slab_interval_counts) if count == 1]
        two_indices = [index for index, count in enumerate(slab_interval_counts) if count == 2]
        if one_indices and two_indices and (
            one_indices == list(range(len(one_indices)))
            or one_indices == list(range(len(slab_interval_counts) - len(one_indices), len(slab_interval_counts)))
        ) and two_indices == list(range(min(two_indices), max(two_indices) + 1)):
            left_right = tuple(sorted(slab_profiles[two_indices[0]][2]))
            base = sum(slab_profiles[index][1] - slab_profiles[index][0] for index in one_indices)
            arm_thicknesses = (left_right[0], left_right[1], base)
            arm_thickness_confidence = "KESIN_GEOMETRI"
    elif shape == "T":
        widest = max(profile[2][0] for profile in slab_profiles)
        wide_thickness = sum(
            profile[1] - profile[0]
            for profile in slab_profiles
            if abs(profile[2][0] - widest) <= tolerance
        )
        stem_width = min(profile[2][0] for profile in slab_profiles)
        arm_thicknesses = (stem_width, wide_thickness)
        arm_thickness_confidence = "KESIN_GEOMETRI"

    return {
        "sekil": shape,
        "koseler": tuple(normalized),
        "yerel_boyutlar": tuple(sorted((u_span, v_span))),
        "alan": area,
        "cevre": sum(math.dist(local[i], local[(i + 1) % count]) for i in range(count)),
        "icbukey_kose_sayisi": reflex,
        "ic_acilar_derece": tuple(interior_angles),
        "donus_acisi_derece": math.degrees(math.atan2(major_axis[1], major_axis[0])) % 180.0,
        "donus_acisi_guveni": angle_confidence,
        "kol_kalinliklari": arm_thicknesses,
        "kol_kalinlik_guveni": arm_thickness_confidence,
        "olcu_guveni": "GEOMETRI_KESIN",
        "geometri_aciklamasi": _m("Kapalı, düz kenarlı, basit ortogonal sınır; değerler ham çizim birimindedir"),
    }



# A closed outline drawn by hand is orthogonal up to a slip of the pointer (in the measured
# sheets: a corner 1 mm off on a 15-30 cm arm, at most 0.5 % of the thickness scale below).
# The exact tests above reject such an outline; ``ortogonal_kollar`` measures it and carries
# the slip into the result as the deviation of the measured arms. A vertex may move onto its
# shared edge line by this share of the outline's thickness scale (2 x area / perimeter:
# between half the thickness and the thickness of a strip, half the side of a square). The
# allowance is relative to the outline itself, so it does not depend on the drawing unit.
# Geometric classification limit, approved by the owner on 2026-12-15 (not a code or
# regulation value): it only decides whether an outline is read as orthogonal arms at all.
# Measured, not fitted; OPUS_BETA3_MOTOR_RAPORU.md gives the sensitivity of the real-sheet
# results to it (0.005-0.02 change no class on the measured sheets).
KOL_SAPMA_PAYI = 0.01
_KOL_EN_COK_KOSE = 64


def ortogonal_kollar(noktalar, sapma_payi=KOL_SAPMA_PAYI):
    """Arms of a closed straight outline that is orthogonal within a stated deviation.

    An arm is a maximal axis-parallel rectangle inside the outline, in the outline's own
    frame: a rectangle has one, an L or a T two, a U three, a wall with end thickenings its
    full-length web and the two ends. Arms overlap where they meet, as the plan length of a
    wall arm is measured to the outer face of the corner.

    Returns a dict in raw units, the most slender arm first:

    * ``kollar``: ``((kalinlik, uzunluk), ...)``;
    * ``kutular``: the same arms as ``(x0, y0, x1, y1)`` in the outline's frame;
    * ``sapma``: the largest distance a vertex was moved onto its edge line. Every arm
      dimension is the difference of two such lines, so it is certain to within twice that;
    * ``alan``: area of the measured outline; ``kutu``: its (short, long) extent.

    None when the outline is not a simple polygon, has more than 64 corners, or an edge is
    farther from axis-parallel than the allowance. Nothing is approximated by a bounding box
    and no element class is assigned here.
    """
    try:
        ham = [(float(point[0]), float(point[1])) for point in noktalar]
    except (TypeError, ValueError, IndexError, OverflowError):
        return None
    if not all(math.isfinite(value) for point in ham for value in point):
        return None
    noktalar = []
    for point in ham:
        if not noktalar or point != noktalar[-1]:
            noktalar.append(point)
    if len(noktalar) > 1 and noktalar[0] == noktalar[-1]:
        noktalar.pop()
    adet = len(noktalar)
    if adet < 4 or adet > _KOL_EN_COK_KOSE:
        return None
    ox, oy = noktalar[0]
    goreli = [(x - ox, y - oy) for x, y in noktalar]
    cevre = alan2 = c4 = s4 = 0.0
    for i, (x0, y0) in enumerate(goreli):
        x1, y1 = goreli[(i + 1) % adet]
        boy = math.hypot(x1 - x0, y1 - y0)
        cevre += boy
        alan2 += x0 * y1 - x1 * y0
        # Edge directions modulo a quarter turn, weighted by length: the frame does not
        # depend on the first vertex, the winding or one short edge.
        aci = 4.0 * math.atan2(y1 - y0, x1 - x0)
        c4 += boy * math.cos(aci)
        s4 += boy * math.sin(aci)
    if not (cevre > 0.0 and abs(alan2) > 0.0 and math.hypot(c4, s4) > 0.0):
        return None
    pay = sapma_payi * abs(alan2) / cevre
    donus = math.atan2(s4, c4) / 4.0
    c, s = math.cos(donus), math.sin(donus)
    yerel = [(x * c + y * s, -x * s + y * c) for x, y in goreli]

    def yapistir(eksen):
        """Coordinates of one axis moved onto shared lines: values within ``pay`` of the
        next one are one line, at the middle of their range (the smallest largest move)."""
        sira = sorted(range(adet), key=lambda i: yerel[i][eksen])
        sonuc, kume = [0.0] * adet, [sira[0]]
        for i in sira[1:] + [None]:
            if i is not None and yerel[i][eksen] - yerel[kume[-1]][eksen] <= pay:
                kume.append(i)
                continue
            alt, ust = yerel[kume[0]][eksen], yerel[kume[-1]][eksen]
            if ust - alt > 2.0 * pay:
                return None           # a chain of small steps: a slope, not a slip
            for j in kume:
                sonuc[j] = (alt + ust) / 2.0
            kume = [i]
        return sonuc

    xs_, ys_ = yapistir(0), yapistir(1)
    if xs_ is None or ys_ is None:
        return None
    sapma = max(max(abs(xs_[i] - yerel[i][0]), abs(ys_[i] - yerel[i][1])) for i in range(adet))
    kose = []
    for point in zip(xs_, ys_):
        if not kose or point != kose[-1]:
            kose.append(point)
    if len(kose) > 1 and kose[0] == kose[-1]:
        kose.pop()
    if len(kose) < 4:
        return None
    kenarlar = list(zip(kose, kose[1:] + kose[:1]))
    if any(a[0] != b[0] and a[1] != b[1] for a, b in kenarlar):
        return None                   # an edge that is neither horizontal nor vertical
    if basit_poligon_ozellikleri(kose) is None:
        return None
    xs, ys = sorted({p[0] for p in kose}), sorted({p[1] for p in kose})
    nx, ny = len(xs) - 1, len(ys) - 1
    if nx < 1 or ny < 1:
        return None
    dikey = [(a[0], min(a[1], b[1]), max(a[1], b[1])) for a, b in kenarlar if a[0] == b[0]]
    # Cells of the grid of edge lines that lie inside (even-odd, exact for axis-parallel
    # edges), as a summed table: any block of cells is tested with four look-ups.
    toplam = [[0] * (ny + 1) for _ in range(nx + 1)]
    alan = 0.0
    for i in range(nx):
        cx = (xs[i] + xs[i + 1]) / 2.0
        for j in range(ny):
            cy = (ys[j] + ys[j + 1]) / 2.0
            ic = sum(1 for x, y0, y1 in dikey if x > cx and y0 < cy < y1) % 2
            if ic:
                alan += (xs[i + 1] - xs[i]) * (ys[j + 1] - ys[j])
            toplam[i + 1][j + 1] = ic + toplam[i][j + 1] + toplam[i + 1][j] - toplam[i][j]

    def dolu(i0, i1, j0, j1):
        return (toplam[i1 + 1][j1 + 1] - toplam[i0][j1 + 1] - toplam[i1 + 1][j0] + toplam[i0][j0]
                == (i1 - i0 + 1) * (j1 - j0 + 1))

    kollar = []
    for i0 in range(nx):
        for i1 in range(i0, nx):
            for j0 in range(ny):
                if not dolu(i0, i1, j0, j0):
                    continue
                for j1 in range(j0, ny):
                    if not dolu(i0, i1, j0, j1):
                        break
                    if ((i0 > 0 and dolu(i0 - 1, i0 - 1, j0, j1)) or (i1 < nx - 1 and dolu(i1 + 1, i1 + 1, j0, j1))
                            or (j0 > 0 and dolu(i0, i1, j0 - 1, j0 - 1))
                            or (j1 < ny - 1 and dolu(i0, i1, j1 + 1, j1 + 1))):
                        continue
                    en, boy = xs[i1 + 1] - xs[i0], ys[j1 + 1] - ys[j0]
                    kollar.append(((min(en, boy), max(en, boy)), (xs[i0], ys[j0], xs[i1 + 1], ys[j1 + 1])))
    if not kollar:
        return None
    kollar.sort(key=lambda kol: (-(kol[0][1] / kol[0][0]), kol))
    en, boy = xs[-1] - xs[0], ys[-1] - ys[0]
    return {"kollar": tuple(kol[0] for kol in kollar), "kutular": tuple(kol[1] for kol in kollar),
            "sapma": sapma, "alan": alan, "kutu": (min(en, boy), max(en, boy))}


def acik_parca_zincirleri(parcalar, tolerans):
    """Connected groups of open pieces, and the closed outline a group forms when it closes.

    ``parcalar``: point lists, one per piece (a LINE, or the straight vertices of an open
    polyline in drawing order), each at least two ``(x, y, z)`` points. Piece ends are
    joined only when they coincide: two ends are one node when every coordinate differs by
    at most ``tolerans`` (a floating-point allowance such as ``temas_sayisal_toleransi``,
    not a drawing gap: ends a visible gap apart stay apart, as in the LINE loops of the
    column and wall engines). An end that lies within ``2 * tolerans`` of a node without
    being within ``tolerans`` of it, or near two nodes, is ambiguous.

    A group is a closed outline only when every node joins exactly two piece ends: then
    the group is a single cycle (a connected graph whose nodes all have degree two), and
    the outline is unique. A node with one end (a dangling piece) leaves the group open;
    a node with three or more ends, or an ambiguous end, is a branch (two outlines, or an
    outline and a line meeting it, cannot be told apart from topology alone).

    Returns ``[(durum, parca_sirasi, noktalar)]``, one entry per connected group, with
    ``durum`` ``"KAPALI"`` (the pieces in walking order and the outline's points, each
    node once, interior vertices of the pieces kept), ``"ACIK"`` or ``"DALLANIYOR"``
    (pieces in index order, ``noktalar`` None). Topology only: orthogonality, simplicity,
    planarity and size are judged by the caller.
    """
    hucre = 2.0 * tolerans
    dugumler = []
    izgara = {}
    belirsiz = set()

    def dugum(nokta):
        ix, iy = math.floor(nokta[0] / hucre), math.floor(nokta[1] / hucre)
        icinde, yakin = [], []
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for n in izgara.get((ix + dx, iy + dy), ()):
                    fark = max(abs(a - b) for a, b in zip(dugumler[n], nokta))
                    if fark <= tolerans:
                        icinde.append(n)
                    elif fark <= hucre:
                        yakin.append(n)
        if len(icinde) == 1 and not yakin:
            return icinde[0]
        n = len(dugumler)
        dugumler.append(nokta)
        izgara.setdefault((ix, iy), []).append(n)
        if icinde or yakin:
            belirsiz.update((n, *icinde, *yakin))
        return n

    uclar = [(dugum(tuple(parca[0])), dugum(tuple(parca[-1]))) for parca in parcalar]
    olay = {}
    for sira, (a, b) in enumerate(uclar):
        olay.setdefault(a, []).append(sira)
        olay.setdefault(b, []).append(sira)

    sonuc, gorulen = [], set()
    for ilk in range(len(parcalar)):
        if ilk in gorulen:
            continue
        grup, yigin = [], [ilk]
        gorulen.add(ilk)
        while yigin:
            sira = yigin.pop()
            grup.append(sira)
            for n in uclar[sira]:
                for diger in olay[n]:
                    if diger not in gorulen:
                        gorulen.add(diger)
                        yigin.append(diger)
        grup.sort()
        dugum_kumesi = {n for sira in grup for n in uclar[sira]}
        derece = {n: len(olay[n]) for n in dugum_kumesi}
        if any(n in belirsiz for n in dugum_kumesi) or any(d > 2 for d in derece.values()):
            sonuc.append(("DALLANIYOR", tuple(grup), None))
            continue
        if any(d != 2 for d in derece.values()):
            sonuc.append(("ACIK", tuple(grup), None))
            continue
        # Every node has degree two: one cycle. Walk it from the first piece's start.
        sira_listesi, noktalar = [], []
        sira, dugum_su_an = grup[0], uclar[grup[0]][0]
        while True:
            a, b = uclar[sira]
            parca = parcalar[sira]
            yonlu = parca if a == dugum_su_an else parca[::-1]
            noktalar.extend(tuple(p) for p in yonlu[:-1])
            sira_listesi.append(sira)
            dugum_su_an = b if a == dugum_su_an else a
            sonraki = [d for d in olay[dugum_su_an] if d != sira]
            if dugum_su_an == uclar[grup[0]][0] and len(sira_listesi) == len(grup):
                break
            if len(sonraki) != 1:      # a single piece closing on itself has no other piece here
                break
            sira = sonraki[0]
        if len(sira_listesi) != len(grup):
            sonuc.append(("DALLANIYOR", tuple(grup), None))
            continue
        sonuc.append(("KAPALI", tuple(sira_listesi), noktalar))
    return sonuc


def kutularin_birlesim_alani(kutular):
    """Area covered by axis-parallel boxes ``(x0, y0, x1, y1)``, overlaps counted once."""
    kutular = [k for k in kutular if k[2] > k[0] and k[3] > k[1]]
    xs = sorted({v for k in kutular for v in (k[0], k[2])})
    ys = sorted({v for k in kutular for v in (k[1], k[3])})
    alan = 0.0
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            if any(k[0] <= xs[i] and xs[i + 1] <= k[2] and k[1] <= ys[j] and ys[j + 1] <= k[3] for k in kutular):
                alan += (xs[i + 1] - xs[i]) * (ys[j + 1] - ys[j])
    return alan


def dikdortgen_koselerini_normalize_et(polyline):
    """Gereksiz doğrusal köşeleri ayıklayıp doğrulanmış dört köşeyi döndür.

    Açık, eğri, sonlu olmayan, dörtgene indirgenemeyen veya dikdörtgen olmayan
    sınırlar için ``None`` döner. Yalnız art arda yinelenen noktalar ve aynı
    yönde doğrusal ara köşeler kaldırılır.
    """
    if not polyline.closed:
        return None

    vertices = list(polyline.get_points("xyb"))
    if any(
        not all(math.isfinite(float(value)) for value in point[:3])
        or abs(float(point[2])) > 1e-12
        for point in vertices
    ):
        return None

    points = [(float(point[0]), float(point[1])) for point in vertices]
    if len(points) < 4:
        return None

    extent = max(
        max(point[0] for point in points) - min(point[0] for point in points),
        max(point[1] for point in points) - min(point[1] for point in points),
        1.0,
    )
    duplicate_tolerance = extent * 1e-12
    size = max(
        max(point[0] for point in points) - min(point[0] for point in points),
        max(point[1] for point in points) - min(point[1] for point in points),
    )

    # Bazı DXF üreticileri kapanış noktasını veya doğru kenardaki ara
    # köşeleri saklar. Yalnız bu gösterim fazlalıklarını sadeleştir.
    normalized = []
    for point in points:
        if not normalized or math.dist(normalized[-1], point) > duplicate_tolerance:
            normalized.append(point)
    if len(normalized) > 1 and math.dist(normalized[0], normalized[-1]) <= duplicate_tolerance:
        normalized.pop()
    points = normalized
    ozgun = list(points)
    kalan = list(range(len(points)))

    changed = True
    while changed and len(points) > 3:
        changed = False
        for index in range(len(points)):
            previous = points[index - 1]
            current = points[index]
            following = points[(index + 1) % len(points)]
            incoming = (current[0] - previous[0], current[1] - previous[1])
            outgoing = (following[0] - current[0], following[1] - current[1])
            incoming_length = math.hypot(*incoming)
            outgoing_length = math.hypot(*outgoing)
            if min(incoming_length, outgoing_length) <= duplicate_tolerance:
                points.pop(index)
                kalan.pop(index)
                changed = True
                break
            cross = incoming[0] * outgoing[1] - incoming[1] * outgoing[0]
            dot = incoming[0] * outgoing[0] + incoming[1] * outgoing[1]
            # Perpendicular offset of the middle vertex from its neighbours'
            # chord, against the shape size: a rounded mid-edge vertex is
            # collinear, a real notch is not.
            if dot >= 0 and abs(cross) <= (incoming_length + outgoing_length) * size * DIKDORTGEN_BAGIL_TOLERANSI:
                points.pop(index)
                kalan.pop(index)
                changed = True
                break
    if len(points) != 4:
        return None
    # CD-12: neighbour-triple deletions may chain; every original vertex must
    # still lie within the same allowance of its final edge.
    if not sadelestirme_sapmasi_kabul(ozgun, kalan, max(size * DIKDORTGEN_BAGIL_TOLERANSI,
                                                          duplicate_tolerance)):
        return None

    edges = [
        (
            points[(index + 1) % 4][0] - points[index][0],
            points[(index + 1) % 4][1] - points[index][1],
        )
        for index in range(4)
    ]
    lengths = [math.hypot(*edge) for edge in edges]
    scale = max(lengths)
    if scale == 0 or min(lengths) <= scale * 1e-12:
        return None

    # Karşılıklı kenarlar eşit ve zıt yönlü olmalıdır. A rotated rectangle
    # stored in a DWG has its vertices rounded: on P047 four 30/70 columns on
    # an inclined edge deviate by up to 1e-5 of their size (4 micrometres)
    # and were reported as unmeasurable. 1e-4 of the size (0.07 mm on 70 cm,
    # 0.006 degrees) still rejects any drawn skew or taper.
    vector_tolerance = scale * DIKDORTGEN_BAGIL_TOLERANSI
    for first, opposite in ((edges[0], edges[2]), (edges[1], edges[3])):
        if math.hypot(first[0] + opposite[0], first[1] + opposite[1]) > vector_tolerance:
            return None

    # Komşu kenarlar dik olmalıdır.
    dot = edges[0][0] * edges[1][0] + edges[0][1] * edges[1][1]
    if abs(dot) > lengths[0] * lengths[1] * DIKDORTGEN_BAGIL_TOLERANSI:
        return None

    return tuple(points)


def dikdortgen_kenar_olculeri(polyline):
    """Doğrulanmış, kapalı dikdörtgenin kısa ve uzun kenarını döndür.

    Dikdörtgen olmayan, açık, eğri veya geçersiz sınırlar için ``None`` döner;
    böylece çevreleyen kutu doğrulanmış kesit ölçüsü sanılmaz.
    """
    points = dikdortgen_koselerini_normalize_et(polyline)
    if points is None:
        return None

    lengths = [
        math.dist(points[index], points[(index + 1) % 4])
        for index in range(4)
    ]
    side_a = (lengths[0] + lengths[2]) / 2.0
    side_b = (lengths[1] + lengths[3]) / 2.0
    return (min(side_a, side_b), max(side_a, side_b))


def metin_wcs_noktasi(entity, hizalama_noktasi=True):
    """WCS point where a TEXT/MTEXT is actually seen, as a Vec3.

    TEXT stores its points in OCS; MTEXT stores its insertion point in WCS.
    Converting an MTEXT point through its OCS is wrong for mirrored text
    (extrusion (0,0,-1)), which appears whenever a mirrored block is exploded.

    For an aligned TEXT (any horizontal or vertical justification other than
    left/baseline) CAD programs place the text from ``align_point``; the
    first point is then only a cached value that may be stale (CD-05: a
    CENTER label seen at a column was matched 27 m away by its first point).
    ALIGNED and FIT texts run from the first point to ``align_point``; their
    visible anchor is the midpoint. ``hizalama_noktasi=False`` returns the
    raw first point (for callers that only need a pivot, never a location).
    """
    from ezdxf.math import Vec3

    if entity.dxftype() == "MTEXT":
        return Vec3(entity.dxf.insert)
    point = Vec3(entity.dxf.insert)
    halign = int(entity.dxf.get("halign", 0) or 0)
    valign = int(entity.dxf.get("valign", 0) or 0)
    if hizalama_noktasi and (halign or valign) and entity.dxf.hasattr("align_point"):
        align = Vec3(entity.dxf.align_point)
        if valign == 0 and halign in (3, 5):  # ALIGNED, FIT: text spans both points
            point = point.lerp(align, 0.5)
        else:
            point = align
    return entity.ocs().to_wcs(point)


def metin_wcs_yonu(entity):
    """Baseline direction of TEXT/MTEXT in the plan as a unit (x, y), or None.

    MTEXT states its direction in WCS (``text_direction``) and that vector
    overrides ``rotation``. Otherwise ``rotation`` is measured from the x axis
    of the plane the extrusion names: a text on a mirrored plane (extrusion
    (0, 0, -1), which appears whenever a mirrored block is exploded) runs at
    180 degrees minus that angle in the plan. The plane is built from the
    extrusion itself: ``MText.ocs()`` is the identity whatever the extrusion.
    None for a direction with no extent in the plan.
    """
    from ezdxf.math import OCS, Vec3

    direction = entity.dxf.get("text_direction") if entity.dxftype() == "MTEXT" else None
    if direction is not None and math.hypot(float(direction[0]), float(direction[1])) <= 1e-12:
        direction = None  # a vector with no extent in the plan says nothing here
    if direction is None:
        angle = math.radians(float(entity.dxf.get("rotation", 0.0) or 0.0))
        ocs = OCS(entity.dxf.get("extrusion", (0, 0, 1)))
        if not ocs.transform:  # the usual plane: OCS is WCS
            return math.cos(angle), math.sin(angle)
        direction = ocs.to_wcs(Vec3(math.cos(angle), math.sin(angle), 0.0))
    x, y = float(direction[0]), float(direction[1])
    length = math.hypot(x, y)
    if not math.isfinite(length) or length <= 1e-12:
        return None
    return x / length, y / length


ESIK_BAGIL_TOLERANSI = 1e-3


def esik_altinda(deger, esik):
    """True only if ``deger`` is clearly below ``esik``.

    Drawn sections carry drafting noise: a 30 cm column on G01 measured
    29.99991 cm and was reported below the 30 cm prescreen limit. A margin of
    0.1 % of the limit (0.3 mm at 30 cm) is physically negligible, far above
    such noise, and scales with the drawing unit.
    """
    return deger < esik - max(abs(esik) * ESIK_BAGIL_TOLERANSI, 1e-12)



KAYNAK_GEOMETRI_ADI = "_sca_kaynak_geometrisi"


class KaynakGeometri:
    """Shared, read-only geometry of one source drawing (docs section 79).

    The region builder, the regional profile and the drawing clustering each
    expanded the same block references and computed the same boxes. Here a
    reference is expanded once and every consumer receives the same child
    objects, so a box computed for one is found again by the next. Nothing
    in the table is ever changed by a consumer: they copy before they edit.
    """

    __slots__ = ("blok", "kutu", "canli", "gezgin")

    def __init__(self):
        self.gezgin = {}    # id(top-level reference) -> (reference, walker events)
        self.blok = {}      # id(reference) -> (reference, events)
        self.kutu = {}      # id(entity) -> ezdxf BoundingBox
        self.canli = set()  # ids of cached children: kept alive by ``blok``


def kaynak_geometrisini_ac(doc) -> None:
    """Attach the table to a source document the analysis only reads from now on."""
    try:
        if getattr(doc, KAYNAK_GEOMETRI_ADI, None) is None:
            setattr(doc, KAYNAK_GEOMETRI_ADI, KaynakGeometri())
    except (AttributeError, TypeError):
        pass


def kaynak_geometrisini_kapat(doc) -> None:
    """Drop the table: its last consumer is done, the expanded children are not needed again.

    Called before the output is written and read back for verification, so
    that the children are not held while that second document is in memory.
    """
    try:
        if getattr(getattr(doc, "_doc", doc), KAYNAK_GEOMETRI_ADI, None) is not None:
            setattr(getattr(doc, "_doc", doc), KAYNAK_GEOMETRI_ADI, None)
    except (AttributeError, TypeError):
        pass


def kaynak_geometrisi(doc):
    """The table of ``doc`` (or of the document a source view wraps), or None."""
    return getattr(getattr(doc, "_doc", doc), KAYNAK_GEOMETRI_ADI, None)


def _paylasilabilir(geo, entity) -> bool:
    # A database entity lives as long as its document; a virtual one only if
    # the table itself holds it. Anything else could be freed and its id reused.
    return geo is not None and (not entity.is_virtual or id(entity) in geo.canli)


def blok_olaylari(ref, geo, skipped=None):
    """Children of a block reference in ezdxf's own order.

    Yields the child entities; ``skipped(entity, reason)`` is called at the
    place ezdxf reports an entity it cannot transform, exactly as
    ``ref.virtual_entities(skipped_entity_callback=skipped)`` does. With a
    table the expansion is done once per reference and replayed afterwards.
    An expansion that raises is not stored: the caller gets ezdxf's own
    generator and meets the same error at the same child.
    """
    if not _paylasilabilir(geo, ref):
        yield from ref.virtual_entities(skipped_entity_callback=skipped)
        return
    kayit = geo.blok.get(id(ref))
    if kayit is None:
        olaylar = []
        try:
            for cocuk in ref.virtual_entities(
                    skipped_entity_callback=lambda e, neden: olaylar.append((False, e, neden))):
                olaylar.append((True, cocuk, None))
        except Exception:  # noqa: BLE001 - replay through ezdxf itself
            yield from ref.virtual_entities(skipped_entity_callback=skipped)
            return
        kayit = geo.blok[id(ref)] = (ref, olaylar)
        geo.canli.update(id(e) for cocuk_mu, e, _n in olaylar if cocuk_mu)
    for cocuk_mu, e, neden in kayit[1]:
        if cocuk_mu:
            yield e
        elif skipped is not None:
            skipped(e, neden)


def ortak_sinir_kutusu(entity, geo):
    """``ezdxf.bbox.extents([entity], fast=True)``, computed once for a shared entity."""
    from ezdxf import bbox
    if not _paylasilabilir(geo, entity):
        return bbox.extents([entity], fast=True)
    kutu = geo.kutu.get(id(entity))
    if kutu is None:
        kutu = geo.kutu[id(entity)] = bbox.extents([entity], fast=True)
    return kutu


# --- Shared text table of the read-only source drawing (docs section 83.2) ---------------
#
# One analysis scans the source drawing's TEXT/MTEXT a dozen times (beam labels,
# grid symbols, vertical-element tags, headings ...). The table keeps, for the
# model space the caller registered, the entity lists of those scans and the
# plain text of each MTEXT, so they are produced once. It is a cache of what the
# same calls return anyway: every consumer keeps its own filters, text flavour
# (raw or plain) and anchor rule. It lives in the analysis's cache store
# (pafta.onbellek) and exists only for a drawing that the analysis does not
# modify; any other model space is queried directly, as before.

class _MetinTablosu:
    __slots__ = ("msp", "sorgular", "duz", "canli")

    def __init__(self, msp):
        self.msp = msp
        self.sorgular = {}     # query string -> tuple of entities, in model-space order
        self.duz = {}          # id(MTEXT) -> plain text
        self.canli = set()     # ids of the entities held by ``sorgular``


def metin_tablosunu_ac(doc) -> None:
    """Register ``doc``'s model space as read-only for this analysis (no effect outside one)."""
    from pafta.onbellek import yuva

    depo = yuva("geometri.metin_tablosu", None)
    if depo is None:
        return
    try:
        msp = doc.modelspace()
    except (AttributeError, TypeError):
        return
    depo[id(msp)] = _MetinTablosu(msp)


def metin_tablosunu_kapat(doc) -> None:
    from pafta.onbellek import yuva

    depo = yuva("geometri.metin_tablosu", None)
    if depo:
        depo.clear()


def _metin_tablosu(msp):
    from pafta.onbellek import yuva

    depo = yuva("geometri.metin_tablosu", None)
    if not depo:
        return None
    tablo = depo.get(id(msp))
    return tablo if tablo is not None and tablo.msp is msp else None


def metin_sorgusu(msp, sorgu="TEXT MTEXT"):
    """``msp.query(sorgu)`` for a text query; produced once for a registered model space."""
    tablo = _metin_tablosu(msp)
    if tablo is None:
        return msp.query(sorgu)
    sonuc = tablo.sorgular.get(sorgu)
    if sonuc is None:
        sonuc = tablo.sorgular[sorgu] = tuple(msp.query(sorgu))
        tablo.canli.update(id(e) for e in sonuc)
    return sonuc


def mtext_duz_metni(entity, msp=None):
    """``entity.plain_text()``; parsed once for an MTEXT of a registered model space."""
    from pafta.onbellek import yuva

    depo = yuva("geometri.metin_tablosu", None)
    if depo:
        kimlik = id(entity)
        for tablo in depo.values():
            if kimlik in tablo.canli:
                metin = tablo.duz.get(kimlik)
                if metin is None:
                    metin = tablo.duz[kimlik] = entity.plain_text()
                return metin
    return entity.plain_text()


def tasiyici_sekli(kolon) -> tuple:
    """Outline of a measured vertical element as a polygon: its WCS points, or its box corners.

    The axis-aligned box of a turned column is larger than the column, so a
    contact test on the box depends on how the drawing is turned (2026-12-14
    Astra audit A8). Callers test against this outline; the box only
    pre-filters.
    """
    if hasattr(kolon, "kutu"):
        pts = tuple((float(p[0]), float(p[1])) for p in (getattr(kolon, "geometri_noktalari", None) or ()))
        if len(pts) >= 3:
            return pts
        kolon = kolon.kutu
    kolon = tuple(kolon)
    if len(kolon) == 4 and not any(hasattr(v, "__len__") for v in kolon):
        x0, y0, x1, y1 = (float(v) for v in kolon)       # a box (x0, y0, x1, y1)
        return ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
    return tuple((float(p[0]), float(p[1])) for p in kolon)


def sekil_kutusu(sekil) -> tuple:
    xs = [p[0] for p in sekil]
    ys = [p[1] for p in sekil]
    return (min(xs), min(ys), max(xs), max(ys))


def sekle_isaretli_uzaklik(p, sekil) -> float:
    """Distance from ``p`` to the outline's boundary: negative inside, positive outside."""
    x, y = float(p[0]), float(p[1])
    n = len(sekil)
    d = min(_nokta_dogru_parcasi_uzakligi((x, y), sekil[i], sekil[(i + 1) % n]) for i in range(n))
    ic = False
    for i in range(n):
        (ax, ay), (bx, by) = sekil[i], sekil[(i + 1) % n]
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
            ic = not ic
    return -d if ic else d
