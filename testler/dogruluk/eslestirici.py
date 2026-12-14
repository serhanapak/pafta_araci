"""Score an SCA report against a ground-truth record.

Criteria are fixed here, before any measurement, in PHYSICAL centimetres
(drawing distances are divided by the truth's drawing-units-per-cm):

- One detection matches at most one truth element and vice versa: optimal
  assignment (Hungarian method, minimum total cost) over the pairs allowed
  by the gates below. A second detection of the same truth element is
  therefore unmatched and counts as a false positive.
- Vertical elements (columns, walls): matched type-agnostically by centre
  distance; gate ``d <= min(10 cm, truth short side / 2)``; cost = d.
  A matched pair counts as TP for its truth type only if the detected class
  is that type (KOLON -> KOLON, PERDE_ADAYI -> PERDE); otherwise it is an FN
  of the truth type and an FP of the detected class (strict).
- Beams: detection axis vs truth axis line. Gates: direction difference
  <= 2 deg, perpendicular offset of both detection axis ends from the truth
  axis line <= 10 cm, and the detection axis covers >= 50 % of the truth
  clear span. Cost = mean perpendicular offset. Every engine beam candidate
  (any confidence) is a detection; confidence is reported, not scored.
- Grid axes: same direction within 0.5 deg, offset <= 5 cm, overlap >= 50 %.

Errors on true positives: position (cm; centre distance, or perpendicular
axis offset for beams/axes), size (cm; max side difference, or beam width
difference when the engine reports a width), orientation (deg, modulo 180;
skipped for square sections), source handles (the detection's set of
(handle, INSERT chain, MINSERT cell) equals the truth's set), label code and,
for beams, the supports met by each end (mapped from the engine's contact
handles to truth ids).
"""
from __future__ import annotations

import math

ESIK = {
    "dikey_merkez_cm": 10.0,
    "kiris_dik_cm": 10.0,
    "kiris_aci_derece": 2.0,
    "kiris_ortusme": 0.5,
    "aks_dik_cm": 5.0,
    "aks_aci_derece": 0.5,
    "aks_ortusme": 0.5,
}
TURLER = ("KOLON", "PERDE", "KIRIS", "AKS")
_INF = float("inf")


# ---------------------------------------------------------------- assignment
def macar(maliyet):
    """Minimum-cost assignment for an n x m matrix (inf = forbidden).

    Returns a list of (row, column) pairs with finite cost. O(n^2 m)."""
    n = len(maliyet)
    m = len(maliyet[0]) if n else 0
    if n == 0 or m == 0:
        return []
    ters = n > m
    if ters:
        maliyet = [list(col) for col in zip(*maliyet)]
        n, m = m, n
    BUYUK = 1.0 + sum(max((c for c in row if c != _INF), default=0.0) for row in maliyet) * 2
    a = [[(c if c != _INF else BUYUK) for c in row] for row in maliyet]
    u = [0.0] * (n + 1)
    v = [0.0] * (m + 1)
    p = [0] * (m + 1)
    way = [0] * (m + 1)
    for i in range(1, n + 1):
        p[0] = i
        j0 = 0
        minv = [_INF] * (m + 1)
        used = [False] * (m + 1)
        while True:
            used[j0] = True
            i0 = p[j0]
            delta = _INF
            j1 = 0
            for j in range(1, m + 1):
                if not used[j]:
                    cur = a[i0 - 1][j - 1] - u[i0] - v[j]
                    if cur < minv[j]:
                        minv[j] = cur
                        way[j] = j0
                    if minv[j] < delta:
                        delta = minv[j]
                        j1 = j
            for j in range(m + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while True:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
            if j0 == 0:
                break
    ciftler = []
    for j in range(1, m + 1):
        if p[j]:
            i, jj = p[j] - 1, j - 1
            if maliyet[i][jj] != _INF:
                ciftler.append((jj, i) if ters else (i, jj))
    return sorted(ciftler)


# ---------------------------------------------------------------- geometry
def _aci(dx, dy):
    a = math.degrees(math.atan2(dy, dx)) % 180.0
    return 0.0 if a >= 180.0 - 1e-12 else a


def aci_farki(a, b):
    d = abs(a - b) % 180.0
    return min(d, 180.0 - d)


def _dik_ve_kapsama(p, q, a0, a1):
    """Perpendicular offsets of p, q from line a0-a1, and the covered fraction of segment a0-a1."""
    dx, dy = a1[0] - a0[0], a1[1] - a0[1]
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    d1 = abs((p[0] - a0[0]) * -uy + (p[1] - a0[1]) * ux)
    d2 = abs((q[0] - a0[0]) * -uy + (q[1] - a0[1]) * ux)
    t1 = (p[0] - a0[0]) * ux + (p[1] - a0[1]) * uy
    t2 = (q[0] - a0[0]) * ux + (q[1] - a0[1]) * uy
    lo, hi = max(min(t1, t2), 0.0), min(max(t1, t2), L)
    return d1, d2, max(0.0, hi - lo) / L


def _uzun_kenar_acisi(noktalar):
    if not noktalar or len(noktalar) < 3:
        return None
    best = None
    for i in range(len(noktalar)):
        a, b = noktalar[i], noktalar[(i + 1) % len(noktalar)]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if best is None or L > best[0] * (1 + 1e-9):
            best = (L, _aci(b[0] - a[0], b[1] - a[1]))
    return best[1]


def _kimlik(handle, zincir=(), hucre=None):
    return (str(handle), tuple(str(h) for h in zincir), tuple(hucre) if hucre is not None else None)


def _gercek_kimlikler(el, zincirli=True):
    if not zincirli:
        return {_kimlik(k["handle"], (), k.get("hucre")) for k in el["kaynak"]}
    return {_kimlik(k["handle"], k.get("zincir", ()), k.get("hucre")) for k in el["kaynak"]}


# ---------------------------------------------------------------- detections
DIKEY_SINIF = {"KOLON": "KOLON", "PERDE_ADAYI": "PERDE"}


def tespitler(rapor) -> dict:
    """Engine report -> detections in raw drawing units (no truth used)."""
    dikey = []
    for i, x in enumerate(rapor.dikey_elemanlar):
        hucre = None
        if x.get("yerlesim_satir") is not None:
            # The engine numbers MINSERT cells from 1 ("r1:c1" is the first
            # cell); the truth numbers them from 0.
            hucre = (int(x["yerlesim_satir"]) - 1, int(x["yerlesim_sutun"]) - 1)
        zincir = tuple(x.get("insert_zinciri") or ())
        kim = {_kimlik(h, zincir, hucre) for h in (x.get("kaynak_handleleri") or [x.get("kaynak_handle")]) if h}
        sem = x.get("kaynak_semantik_kaniti") or {}
        etiket = sem.get("etiket") or ((x.get("etiket_adayi") or {}).get("metin"))
        kontur = x.get("source_contour_wcs_raw") or x.get("geometri_noktalari") or []
        dikey.append(dict(i=i, tur=DIKEY_SINIF.get(x.get("sinif"), "DIKEY_" + str(x.get("sinif"))),
                          sinif=x.get("sinif"), merkez=(float(x["merkez"][0]), float(x["merkez"][1])),
                          kisa=x.get("kisa_kenar"), uzun=x.get("uzun_kenar"),
                          yon=_uzun_kenar_acisi([tuple(map(float, p)) for p in kontur]),
                          kimlik=kim, etiket=etiket, sinif_guveni=x.get("sinif_guveni"),
                          kiris_handle=[set(map(str, b.get("kaynak_handleleri") or ()))
                                        for b in x.get("tasiyici_baglanti_kanitlari") or ()]))
    kiris = []
    for i, a in enumerate(rapor.kiris_adaylari):
        (p, q) = a["geometri"]
        kan = a.get("kanitlar", {})
        et = kan.get("kaynak_etiket", {})
        handles = a.get("kaynak_handle") or []
        if isinstance(handles, str):
            handles = [handles]
        zincir = tuple(a.get("insert_zinciri") or ())
        uc = []
        for t in kan.get("uc_destegi", {}).get("kontur_temas_adaylari", []) or []:
            uc.append((t.get("beam_axis_endpoint"), tuple(t.get("carrier_source_handles") or ())))
        # Beam candidates carry no INSERT chain field: identity is compared on
        # child handles only (``kimlik_zincirsiz``), see _gercek_kimlikler.
        kiris.append(dict(i=i, tur="KIRIS", p=(float(p[0]), float(p[1])), q=(float(q[0]), float(q[1])),
                          guven=a.get("guven"), kimlik={_kimlik(h, zincir) for h in handles},
                          zincir_raporlandi="insert_zinciri" in a,
                          ham_handle=set(map(str, handles)),
                          etiket=et.get("etiket") if et.get("durum") == "KAYNAKTA_ESLESTI" else None,
                          genislik=kan.get("kesit_notu", {}).get("geometrik_genislik_ham"), uc=uc))
    aks = []
    for i, a in enumerate(getattr(rapor, "kaynak_akslar", None) or []):
        c, lo, hi = float(a["koordinat"]), float(a["baslangic"]), float(a["bitis"])
        p, q = ((c, lo), (c, hi)) if a["yon"] == "D" else ((lo, c), (hi, c))
        zincir = tuple(a.get("insert_zinciri") or ())
        aks.append(dict(i=i, tur="AKS", p=p, q=q, etiket=a.get("etiket"),
                        kimlik={_kimlik(h, zincir) for h in a.get("kaynak_handlelar", [])}))
    return dict(dikey=dikey, kiris=kiris, aks=aks)


# ---------------------------------------------------------------- scoring
def _bos_sayac():
    return dict(TP=0, FP=0, FN=0, konum=[], boyut=[], yon=[], kimlik=[], etiket=[], baglanti=[], baglanti_kiris=[])


def degerlendir(rapor, truth) -> dict:
    """Match and score. Returns per-type metrics and per-truth-element records."""
    k = truth["cizim_birimi_per_cm"]
    det = tespitler(rapor)
    gercek = {t: [e for e in truth["elemanlar"] if e["tur"] == t] for t in TURLER}
    kayit = {}           # truth id -> match record
    sayac = {t: _bos_sayac() for t in TURLER}
    fp_ek = {}           # detected classes with no truth type (e.g. DIKEY_BELIRSIZ)

    # --- vertical
    gd = gercek["KOLON"] + gercek["PERDE"]
    dd = det["dikey"]
    M = []
    for g in gd:
        row = []
        lim = min(ESIK["dikey_merkez_cm"], g["kisa_cm"] / 2)
        for d in dd:
            dist = math.hypot(d["merkez"][0] - g["merkez"][0], d["merkez"][1] - g["merkez"][1]) / k
            row.append(dist if dist <= lim else _INF)
        M.append(row)
    eslesen_d = set()
    dikey_gercek = {}    # vertical detection index -> truth id
    for gi, di in macar(M):
        g, d = gd[gi], dd[di]
        eslesen_d.add(di)
        dikey_gercek[di] = g["id"]
        rec = dict(eslesti=True, tespit=di, tespit_turu=d["tur"], sinif=d["sinif"], sinif_guveni=d["sinif_guveni"],
                   konum_cm=M[gi][di], merkez=d["merkez"], etiket=d["etiket"],
                   kimlik_dogru=d["kimlik"] == _gercek_kimlikler(g))
        if d["kisa"] is not None:
            rec["boyut_cm"] = max(abs(d["kisa"] / k - g["kisa_cm"]), abs(d["uzun"] / k - g["uzun_cm"]))
            rec["kisa_cm"], rec["uzun_cm"] = d["kisa"] / k, d["uzun"] / k
        if g["yon_derece"] is not None and d["yon"] is not None:
            rec["yon_derece"] = d["yon"]
            rec["yon_hata"] = aci_farki(d["yon"], g["yon_derece"])
        kayit[g["id"]] = rec
        s = sayac[g["tur"]]
        if d["tur"] == g["tur"]:
            s["TP"] += 1
            s["konum"].append(rec["konum_cm"])
            if "boyut_cm" in rec:
                s["boyut"].append(rec["boyut_cm"])
            if "yon_hata" in rec:
                s["yon"].append(rec["yon_hata"])
            s["kimlik"].append(rec["kimlik_dogru"])
            s["etiket"].append(rec["etiket"] == g["etiket"]["kod"])
        else:
            s["FN"] += 1
            if d["tur"] in sayac:
                sayac[d["tur"]]["FP"] += 1
            else:
                fp_ek[d["tur"]] = fp_ek.get(d["tur"], 0) + 1
    for g in gd:
        if g["id"] not in kayit:
            kayit[g["id"]] = dict(eslesti=False)
            sayac[g["tur"]]["FN"] += 1
    for di, d in enumerate(dd):
        if di not in eslesen_d:
            if d["tur"] in sayac:
                sayac[d["tur"]]["FP"] += 1
            else:
                fp_ek[d["tur"]] = fp_ek.get(d["tur"], 0) + 1

    # handle -> truth support id (for beam-end relations)
    # (a child handle shared by several block references maps to all of them;
    # an INSERT handle placing exactly one support maps to that support)
    destek_handle = {}
    son_insert = {}
    for g in gd:
        for kay in g["kaynak"]:
            destek_handle.setdefault(str(kay["handle"]), set()).add(g["id"])
            if kay.get("zincir"):
                son_insert.setdefault(str(kay["zincir"][-1]), set()).add(g["id"])
    for h, ids in son_insert.items():
        if len(ids) == 1:
            destek_handle.setdefault(h, set()).update(ids)

    # --- beams and axes
    for tur, liste, dik, aci, ort in (("KIRIS", det["kiris"], ESIK["kiris_dik_cm"], ESIK["kiris_aci_derece"], ESIK["kiris_ortusme"]),
                                      ("AKS", det["aks"], ESIK["aks_dik_cm"], ESIK["aks_aci_derece"], ESIK["aks_ortusme"])):
        gl = gercek[tur]
        M = []
        for g in gl:
            a0, a1 = g["eksen"]
            row = []
            for d in liste:
                if math.hypot(d["q"][0] - d["p"][0], d["q"][1] - d["p"][1]) == 0:
                    row.append(_INF)
                    continue
                d1, d2, kap = _dik_ve_kapsama(d["p"], d["q"], a0, a1)
                da = aci_farki(_aci(d["q"][0] - d["p"][0], d["q"][1] - d["p"][1]), g["yon_derece"])
                ok = da <= aci and max(d1, d2) / k <= dik and kap >= ort
                row.append((d1 + d2) / 2 / k if ok else _INF)
            M.append(row)
        eslesen = set()
        s = sayac[tur]
        for gi, di in macar(M):
            g, d = gl[gi], liste[di]
            eslesen.add(di)
            yon = _aci(d["q"][0] - d["p"][0], d["q"][1] - d["p"][1])
            rec = dict(eslesti=True, tespit=di, tespit_turu=tur, konum_cm=M[gi][di], p=d["p"], q=d["q"],
                       yon_derece=yon, yon_hata=aci_farki(yon, g["yon_derece"]), etiket=d["etiket"],
                       kimlik_dogru=d["kimlik"] == _gercek_kimlikler(g, d.get("zincir_raporlandi", True)))
            s["TP"] += 1
            s["konum"].append(rec["konum_cm"])
            s["yon"].append(rec["yon_hata"])
            s["kimlik"].append(rec["kimlik_dogru"])
            s["etiket"].append(rec["etiket"] == g["etiket"]["kod"])
            if tur == "KIRIS":
                rec["guven"] = d["guven"]
                if d["genislik"] is not None:
                    rec["genislik_cm"] = float(d["genislik"]) / k
                    if g.get("genislik_cm") is not None:      # human GT may omit the width
                        rec["boyut_cm"] = abs(rec["genislik_cm"] - g["genislik_cm"])
                        s["boyut"].append(rec["boyut_cm"])
                # Two engine outputs state the same relation: the beam's end
                # contact list and each vertical element's beam list.
                kiris_tarafi = set()
                for _uc, hs in d["uc"]:
                    for h in hs:
                        kiris_tarafi |= destek_handle.get(str(h), set())
                dikey_tarafi = {dikey_gercek[j] for j, dv in enumerate(dd) if j in dikey_gercek
                                and any(hk & d["ham_handle"] for hk in dv["kiris_handle"])}
                beklenen = {g["baglanti"]["bas"], g["baglanti"]["son"]}
                rec["destekler_kiris_tarafi"] = sorted(kiris_tarafi)
                rec["destekler_dikey_tarafi"] = sorted(dikey_tarafi)
                rec["destekler"] = sorted(kiris_tarafi | dikey_tarafi)
                rec["baglanti_dogru"] = (kiris_tarafi | dikey_tarafi) == beklenen
                rec["baglanti_kiris_tarafi_dogru"] = kiris_tarafi == beklenen
                s["baglanti"].append(rec["baglanti_dogru"])
                s["baglanti_kiris"].append(rec["baglanti_kiris_tarafi_dogru"])
            kayit[g["id"]] = rec
        for g in gl:
            if g["id"] not in kayit:
                kayit[g["id"]] = dict(eslesti=False)
                s["FN"] += 1
        s["FP"] += len(liste) - len(eslesen)

    metrik = {t: ozetle(sayac[t]) for t in TURLER}
    return dict(metrik=metrik, sayac=sayac, kayit=kayit, ek_fp=fp_ek, birim=rapor.birim, beklenen_birim=truth["birim"],
                tespit_sayisi={key: len(v) for key, v in det.items()})


def _oran(liste):
    return (sum(1 for x in liste if x) / len(liste)) if liste else None


def ozetle(s):
    tp, fp, fn = s["TP"], s["FP"], s["FN"]
    p = tp / (tp + fp) if tp + fp else None
    r = tp / (tp + fn) if tp + fn else None
    f1 = 2 * p * r / (p + r) if p and r else (0.0 if (p == 0 or r == 0) else None)

    def ist(v):
        return dict(ort=sum(v) / len(v), en_cok=max(v), n=len(v)) if v else None
    return dict(TP=tp, FP=fp, FN=fn, kesinlik=p, duyarlilik=r, F1=f1, konum_hatasi_cm=ist(s["konum"]),
                boyut_hatasi_cm=ist(s["boyut"]), yon_hatasi_derece=ist(s["yon"]),
                kaynak_handle_eslesme_orani=_oran(s["kimlik"]), etiket_eslesme_orani=_oran(s["etiket"]),
                baglanti_eslesme_orani=_oran(s["baglanti"]),
                baglanti_yalniz_kiris_tarafi_orani=_oran(s["baglanti_kiris"]))


def topla(sonuclar):
    """Pool TP/FP/FN and error lists of several ``degerlendir`` results."""
    out = {}
    for t in TURLER:
        s = _bos_sayac()
        for sonuc in sonuclar:
            for key, v in sonuc["sayac"][t].items():
                s[key] = s[key] + v
        out[t] = ozetle(s)
    return out
