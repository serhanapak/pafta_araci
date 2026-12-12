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

    def orient(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    def on_segment(a, b, p):
        return (min(a[0], b[0]) - eps <= p[0] <= max(a[0], b[0]) + eps
                and min(a[1], b[1]) - eps <= p[1] <= max(a[1], b[1]) + eps
                and abs(orient(a, b, p)) <= eps * max(1.0, math.dist(a, b)))

    def intersects(a, b, c, d):
        o1, o2, o3, o4 = orient(a, b, c), orient(a, b, d), orient(c, d, a), orient(c, d, b)
        scale = eps * max(1.0, math.dist(a, b), math.dist(c, d))
        if ((o1 > scale and o2 < -scale) or (o1 < -scale and o2 > scale)) and (
            (o3 > scale and o4 < -scale) or (o3 < -scale and o4 > scale)
        ):
            return True
        return ((abs(o1) <= scale and on_segment(a, b, c))
                or (abs(o2) <= scale and on_segment(a, b, d))
                or (abs(o3) <= scale and on_segment(c, d, a))
                or (abs(o4) <= scale and on_segment(c, d, b)))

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


def segment_poligon_mesafesi(segment, poligon):
    """Return the 2D distance between a finite segment and a polygon outline.

    A result of zero includes intersection or an endpoint inside the polygon.
    This is geometric proximity only: it does not establish a structural
    support or a physical connection.
    """
    try:
        a = tuple(float(value) for value in segment[0][:2])
        b = tuple(float(value) for value in segment[1][:2])
        ring = [(float(point[0]), float(point[1])) for point in poligon]
    except (TypeError, ValueError, IndexError, OverflowError):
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
            if dot >= 0 and abs(cross) <= (len_in + len_out) * max(
                    tolerance, extent * DIKDORTGEN_BAGIL_TOLERANSI):
                normalized.pop(index)
                changed = True
                break
    if len(normalized) < 4:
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
                changed = True
                break
            cross = incoming[0] * outgoing[1] - incoming[1] * outgoing[0]
            dot = incoming[0] * outgoing[0] + incoming[1] * outgoing[1]
            # Perpendicular offset of the middle vertex from its neighbours'
            # chord, against the shape size: a rounded mid-edge vertex is
            # collinear, a real notch is not.
            if dot >= 0 and abs(cross) <= (incoming_length + outgoing_length) * size * DIKDORTGEN_BAGIL_TOLERANSI:
                points.pop(index)
                changed = True
                break
    if len(points) != 4:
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


def metin_wcs_noktasi(entity, hizalama_noktasi=False):
    """WCS insertion (or TEXT alignment) point of TEXT/MTEXT as a Vec3.

    TEXT stores its points in OCS; MTEXT stores its insertion point in WCS.
    Converting an MTEXT point through its OCS is wrong for mirrored text
    (extrusion (0,0,-1)), which appears whenever a mirrored block is exploded.
    """
    from ezdxf.math import Vec3

    if entity.dxftype() == "MTEXT":
        return Vec3(entity.dxf.insert)
    point = entity.dxf.insert
    if hizalama_noktasi and (entity.dxf.get("halign", 0) or entity.dxf.get("valign", 0)):
        point = entity.dxf.get("align_point", point)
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
