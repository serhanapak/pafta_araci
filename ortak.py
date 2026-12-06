import math

KOLON_KATMAN = ["KOLON"]
KIRIS_KATMAN = ["KIRIS"]
AKS_KATMAN = "AKS"
EKSEN_KATMAN = "KIRIS_EKSEN"

TOL_UC = 1.0
TOL_AKS = 5.0
BALON_YC = 40
BALON_OFS = 150
AKS_UZAMA = 100
YAZI_H = 30
KIRIS_EN_MIN = 10.0
KIRIS_EN_MAX = 80.0
YUZ_MAX = 60.0
TOL_EKSEN = 10.0


def katmandakiler(msp, tur, katmanlar):
    kat = {k.upper() for k in katmanlar}
    return [e for e in msp.query(tur) if e.dxf.layer.upper() in kat]


def kose_listesi(pl):
    """Raw LWPOLYLINE vertices in the entity's OCS (block/plan local XY)."""
    return [(p[0], p[1]) for p in pl.get_points("xy")]


def kose_listesi_wcs(pl):
    """LWPOLYLINE vertices in WCS XY.

    Mirrored geometry is stored with extrusion (0, 0, -1), where the OCS x
    axis is -WCS x; reading raw OCS vertices placed mirrored columns at the
    wrong side of the plan (found on a real sheet). For the usual +Z
    extrusion the raw vertices are returned unchanged.
    """
    extrusion = tuple(float(v) for v in pl.dxf.get("extrusion", (0, 0, 1)))
    raw = kose_listesi(pl)
    if extrusion == (0.0, 0.0, 1.0):
        return raw
    ocs = pl.ocs()
    elevation = float(pl.dxf.get("elevation", 0.0))
    return [(float(v.x), float(v.y)) for v in (ocs.to_wcs((x, y, elevation)) for x, y in raw)]


def merkez(pts):
    n = len(pts)
    if n == 0:
        return (0.0, 0.0)
    # Shoelace terms are formed relative to the first vertex: with absolute
    # coordinates (a plan placed at x=370000) x0*y1 - x1*y0 cancels
    # catastrophically and the centre moved by ~1e-3 under pure translation.
    ox, oy = float(pts[0][0]), float(pts[0][1])
    a2 = cx = cy = 0.0
    for i in range(n):
        x0, y0 = pts[i][0] - ox, pts[i][1] - oy
        x1, y1 = pts[(i + 1) % n][0] - ox, pts[(i + 1) % n][1] - oy
        c = x0 * y1 - x1 * y0
        a2 += c
        cx += (x0 + x1) * c
        cy += (y0 + y1) * c
    if abs(a2) < 1e-9:
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        return ((min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0)
    return (ox + cx / (3 * a2), oy + cy / (3 * a2))


def blok_merkezleri(doc, ins):
    blk = doc.blocks.get(ins.dxf.name)
    if blk is None:
        return []

    sx = ins.dxf.get("xscale", 1.0)
    sy = ins.dxf.get("yscale", 1.0)
    if abs(sx) < 1e-6 or abs(sy) < 1e-6:
        return []

    matrix = ins.matrix44()
    sonuc = []

    for e in blk:
        if e.dxftype() == "LWPOLYLINE":
            if not e.closed:
                continue
            pts = kose_listesi_wcs(e)
            if len(pts) < 3:
                continue
            mx, my = merkez(pts)
            nokta = matrix.transform((mx, my, 0))
            sonuc.append((nokta.x, nokta.y))
        elif e.dxftype() == "CIRCLE":
            if e.dxf.radius <= 0:
                continue
            nokta = matrix.transform((e.dxf.center.x, e.dxf.center.y, 0))
            sonuc.append((nokta.x, nokta.y))

    return sonuc


def kolon_merkezleri(doc, msp, katmanlar=None):
    if katmanlar is None:
        katmanlar = KOLON_KATMAN
    m = []
    for pl in katmandakiler(msp, "LWPOLYLINE", katmanlar):
        pts = kose_listesi_wcs(pl)
        if len(pts) >= 3:
            m.append(merkez(pts))
    for c in katmandakiler(msp, "CIRCLE", katmanlar):
        if c.dxf.radius > 0:
            m.append((c.dxf.center.x, c.dxf.center.y))
    for ins in katmandakiler(msp, "INSERT", katmanlar):
        m += blok_merkezleri(doc, ins)
    return m


def grupla(degerler, tol):
    if not degerler:
        return []
    d = sorted(float(v) for v in degerler)
    gruplar = [[d[0]]]
    for v in d[1:]:
        if v - gruplar[-1][0] <= tol:
            gruplar[-1].append(v)
        else:
            gruplar.append([v])
    return [round(float(sum(g) / len(g)), 1) for g in gruplar]


def harf(j):
    s = ""
    j += 1
    while j:
        j, r = divmod(j - 1, 26)
        s = chr(65 + r) + s
    return s


def kiris_ciftle(cizgiler, en_min, en_max, tol=0.05):
    # O(N log N): dik koordinata göre sıralı pencerede kenar çiftleme
    eksenler = []
    kullanilan = set()
    for yatay in (True, False):
        liste = []
        for i, (p, q) in enumerate(cizgiler):
            if yatay and abs(p[1] - q[1]) < tol and abs(p[0] - q[0]) > tol:
                liste.append((i, p[1], min(p[0], q[0]), max(p[0], q[0])))
            elif not yatay and abs(p[0] - q[0]) < tol and abs(p[1] - q[1]) > tol:
                liste.append((i, p[0], min(p[1], q[1]), max(p[1], q[1])))

        liste.sort(key=lambda item: item[1])
        n = len(liste)
        for idx_a in range(n):
            a = liste[idx_a]
            if a[0] in kullanilan:
                continue
            en_iyi = None
            for idx_b in range(idx_a + 1, n):
                b = liste[idx_b]
                fark = b[1] - a[1]
                if fark > en_max:
                    break
                if fark < en_min or b[0] in kullanilan:
                    continue
                bas = max(a[2], b[2])
                son = min(a[3], b[3])
                if son - bas < 0.8 * min(a[3] - a[2], b[3] - b[2]):
                    continue
                if en_iyi is None or fark < en_iyi[0]:
                    en_iyi = (fark, b, bas, son)
            if en_iyi is None:
                continue
            _, b, bas, son = en_iyi
            orta = (a[1] + b[1]) / 2
            kullanilan.update((a[0], b[0]))
            if yatay:
                eksenler.append(((bas, orta), (son, orta)))
            else:
                eksenler.append(((orta, bas), (orta, son)))
    return eksenler, kullanilan


def eksen_uzat(p, q, merkezler, yuz_max, tol_dik, tol_uc=TOL_UC):
    """Extend a beam axis to nearby column centers along its own direction.

    ``tol_dik`` is the allowed transverse distance and ``yuz_max``/``tol_uc``
    retain their historical longitudinal search meaning. Invalid or
    numerically degenerate axes return ``None`` so callers cannot promote them
    to reliable geometry.
    """
    try:
        p = (float(p[0]), float(p[1]))
        q = (float(q[0]), float(q[1]))
        limits = (float(yuz_max), float(tol_dik), float(tol_uc))
        if not all(math.isfinite(value) for value in (*p, *q, *limits)):
            return None
        yuz_max, tol_dik, tol_uc = limits
        if yuz_max < 0 or tol_dik < 0 or tol_uc < 0:
            return None
        dx, dy = q[0] - p[0], q[1] - p[1]
        length = math.hypot(dx, dy)
        coordinate_scale = max(abs(value) for value in (*p, *q))
        if not math.isfinite(length) or length <= math.ulp(coordinate_scale) * 8:
            return None
        ux, uy = dx / length, dy / length
        # Preserve the historical positive-X/positive-Y ordering for
        # horizontal/vertical axes and make reversed source endpoints stable.
        if ux < 0 or (ux == 0 and uy < 0):
            p, q = q, p
            ux, uy = -ux, -uy
        nx, ny = -uy, ux
        # A distance equal to a tolerance is accepted ("<=" contract). Real
        # sheets carry ~1e-4 drafting noise (a 50 cm column measured 49.99995 x
        # 50.0001), so a centre exactly at the limit fell on either side
        # depending only on where the plan sat in WCS. A relative band of
        # 1e-4 of each tolerance makes that decision translation-invariant.
        slack = lambda limit: limit * 1e-4 + math.ulp(coordinate_scale) * 64
        tol_dik_s, yuz_max_s, tol_uc_s = (
            tol_dik + slack(tol_dik), yuz_max + slack(yuz_max), tol_uc + slack(tol_uc)
        )
        start_t, end_t = 0.0, length
        nearest_start = nearest_end = None
        for center in merkezler:
            cx, cy = float(center[0]), float(center[1])
            if not (math.isfinite(cx) and math.isfinite(cy)):
                continue
            rx, ry = cx - p[0], cy - p[1]
            along = rx * ux + ry * uy
            across = rx * nx + ry * ny
            if abs(across) > tol_dik_s:
                continue
            if -yuz_max_s <= along <= tol_uc_s and (nearest_start is None or along > nearest_start):
                nearest_start = along
            if length - tol_uc_s <= along <= length + yuz_max_s and (nearest_end is None or along < nearest_end):
                nearest_end = along
        if nearest_start is not None:
            start_t = nearest_start
        if nearest_end is not None:
            end_t = nearest_end
        if not math.isfinite(start_t) or not math.isfinite(end_t) or end_t - start_t <= math.ulp(coordinate_scale) * 8:
            return None
        result = (
            (p[0] + ux * start_t, p[1] + uy * start_t),
            (p[0] + ux * end_t, p[1] + uy * end_t),
        )
        if not all(math.isfinite(value) for point in result for value in point):
            return None
        return result
    except (TypeError, ValueError, IndexError, OverflowError):
        return None
