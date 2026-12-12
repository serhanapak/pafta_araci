"""Synthetic structural plan generator with an independent ground truth.

This module imports NO SCA code (only ``ezdxf`` and the standard library):
the truth is written from the generator's own parameters before the engine
runs, so an engine change cannot move the expectation.

A plan is built in a local frame in centimetres (``plan_kur``): a rectangular
grid of axes, a vertical element (column or wall) at every grid point, a
beam between every pair of neighbouring supports on each grid line, cut at
the support faces. ``cizim_yaz`` draws that plan under a similarity map
(unit scale, optional mirror, rotation, translation) and a choice of
representation (closed LWPOLYLINE / four LINEs / 2D POLYLINE / block
references / MINSERT array; beam faces split into collinear pieces or with
reversed ends; entity order shuffled; whole plan wrapped in a block or in
nested blocks, or placed by a transforming INSERT; layer names) and returns
the DXF document together with the ground-truth record.

Ground truth fields (per element, WCS = drawing coordinates after the map):

- ``id``, ``tur`` (KOLON / PERDE / KIRIS / AKS)
- ``merkez``: WCS centre; ``kisa_cm`` / ``uzun_cm``: physical section sides;
  ``yon_derece``: direction of the long side (vertical) or of the axis
  (beam, grid line) modulo 180 in WCS, ``None`` for a square section.
- ``kaynak``: every source entity drawn for the element: its handle, the
  chain of INSERT handles that place it (outermost first) and the MINSERT
  cell ``[row, column]`` if any.
- beams: ``eksen`` (clear span between support faces, WCS), ``destek_eksen``
  (support centre to support centre), ``genislik_cm``, ``baglanti``
  (``bas`` / ``son``: id of the support whose face each end meets).
- ``etiket``: the label text drawn for the element and its code.
- ``beklenen_sinif`` with ``sinif_dayanagi``: only where the class follows
  from a definition applied to exact geometry, far from any threshold:
  section aspect ratio <= 2 -> ``KOLON``, >= 8 -> ``PERDE_ADAYI`` (the
  wall definition l/t >= 6 of TBDY 2018 / EN 1998-1 which the engine's
  default profile states). No class is given inside the band.

Fields that would need an engineer's judgement are listed in
``YORUM_GEREKTIREN`` and are never asserted: whether a support is a real
bearing, whether a beam is a "main plan beam" or a rib, the engine's own
confidence levels (``guven``), regulation conformity, physical member
verification. Synthetic agreement is not accuracy on real drawings.
"""
from __future__ import annotations

import math
import random

import ezdxf
from ezdxf.enums import TextEntityAlignment

BIRIM_CARPANI = {"mm": 10.0, "cm": 1.0, "m": 0.01}   # drawing units per centimetre
INSUNITS = {"mm": 4, "cm": 5, "m": 6}

KOLON_KESITLERI = ((30, 60), (40, 40), (25, 50), (50, 50), (35, 70), (40, 60))
PERDE_KESITLERI = ((25, 250), (30, 300), (25, 300), (30, 240))   # l/t >= 8
KIRIS_GENISLIKLERI = (25, 30)
KIRIS_YUKSEKLIKLERI = (50, 60)
ARALIKLAR = (450, 500, 550, 600)

VARSAYILAN_KATMAN = {"KOLON": "KOLON", "KIRIS": "KIRIS", "PERDE": "PERDE", "AKS": "AKS", "YAZI": "YAZI"}

YORUM_GEREKTIREN = {
    "fiziksel_mesnet": "Whether a beam end really bears on the support is a structural judgement; only geometric face contact is in the truth.",
    "ana_plan_kirisi": "Main beam versus rib / detail is an engineering interpretation; never asserted.",
    "motor_guven_duzeyi": "The engine's GEOMETRIK / BELIRSIZ confidence is a policy, not a fact of the drawing; measured, not asserted.",
    "yonetmelik_uygunlugu": "Regulation conformity is outside SCA's scope and never asserted.",
    "sinif_esik_bandi": "Vertical elements with aspect ratio between 2 and 8 get no expected class.",
}


def _sinif(kisa, uzun):
    oran = uzun / kisa
    if oran <= 2.0:
        return "KOLON", "TANIM_ORAN_EN_FAZLA_2"
    if oran >= 8.0:
        return "PERDE_ADAYI", "TANIM_ORAN_EN_AZ_8 (l/t>=6 duvar tanimi, esikten uzak)"
    return None, "ESIK_BANDI_YORUM"


def plan_kur(seed: int, nx: int | None = None, ny: int | None = None, perde_olasiligi: float = 0.2,
             duzenli: bool = False) -> dict:
    """Return a plan in local centimetres. ``duzenli``: equal spans, one column type, no walls."""
    rng = random.Random(seed)
    nx = nx or rng.randint(3, 5)
    ny = ny or rng.randint(3, 4)
    if duzenli:
        sx, sy = rng.choice(ARALIKLAR), rng.choice(ARALIKLAR)
        xs = [i * sx for i in range(nx)]
        ys = [j * sy for j in range(ny)]
        tek = rng.choice(KOLON_KESITLERI)
        don = rng.choice((0, 90))
    else:
        xs, ys = [0], [0]
        for _ in range(nx - 1):
            xs.append(xs[-1] + rng.choice(ARALIKLAR))
        for _ in range(ny - 1):
            ys.append(ys[-1] + rng.choice(ARALIKLAR))
    destekler = {}
    n_kolon = n_perde = 0
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            if not duzenli and rng.random() < perde_olasiligi:
                t, L = rng.choice(PERDE_KESITLERI)
                yon = rng.choice(("x", "y"))
                n_perde += 1
                hx, hy = (L / 2, t / 2) if yon == "x" else (t / 2, L / 2)
                destekler[(i, j)] = dict(id=f"P{n_perde}", tur="PERDE", x=x, y=y, hx=hx, hy=hy,
                                         kisa=t, uzun=L, etiket=f"P{n_perde}", olcu=(t, L))
            else:
                a, b = tek if duzenli else rng.choice(KOLON_KESITLERI)
                d = don if duzenli else rng.choice((0, 90))
                n_kolon += 1
                hx, hy = (b / 2, a / 2) if d == 0 else (a / 2, b / 2)   # long side along x when d == 0
                destekler[(i, j)] = dict(id=f"S{n_kolon}", tur="KOLON", x=x, y=y, hx=hx, hy=hy,
                                         kisa=min(a, b), uzun=max(a, b), etiket=f"S{n_kolon}", olcu=(a, b))
    kirisler = []
    n = 0
    for j, y in enumerate(ys):
        for i in range(nx - 1):
            s0, s1 = destekler[(i, j)], destekler[(i + 1, j)]
            uygun = [w for w in KIRIS_GENISLIKLERI if w <= min(2 * s0["hy"], 2 * s1["hy"])]
            if not uygun:
                continue
            genislik = rng.choice(uygun)
            n += 1
            kirisler.append(dict(id=f"K{100 + n}", p=(s0["x"] + s0["hx"], y), q=(s1["x"] - s1["hx"], y),
                                 merkez_p=(s0["x"], y), merkez_q=(s1["x"], y), genislik=genislik,
                                 yukseklik=rng.choice(KIRIS_YUKSEKLIKLERI), bas=s0["id"], son=s1["id"]))
    for i, x in enumerate(xs):
        for j in range(ny - 1):
            s0, s1 = destekler[(i, j)], destekler[(i, j + 1)]
            uygun = [w for w in KIRIS_GENISLIKLERI if w <= min(2 * s0["hx"], 2 * s1["hx"])]
            if not uygun:
                continue
            n += 1
            kirisler.append(dict(id=f"K{100 + n}", p=(x, s0["y"] + s0["hy"]), q=(x, s1["y"] - s1["hy"]),
                                 merkez_p=(x, s0["y"]), merkez_q=(x, s1["y"]), genislik=rng.choice(uygun),
                                 yukseklik=rng.choice(KIRIS_YUKSEKLIKLERI), bas=s0["id"], son=s1["id"]))
    for k in kirisler:
        k["etiket"] = k["id"]
    akslar = [dict(id=f"A{i + 1}", yon="x", k=x, etiket=str(i + 1)) for i, x in enumerate(xs)] + \
             [dict(id=f"A{'ABCDEFGH'[j]}", yon="y", k=y, etiket="ABCDEFGH"[j]) for j, y in enumerate(ys)]
    return dict(seed=seed, xs=xs, ys=ys, destekler=destekler, kirisler=kirisler, akslar=akslar,
                duzenli=duzenli)


class _Harita:
    """Similarity map local cm -> WCS: scale to drawing unit, mirror x, rotate, translate."""

    def __init__(self, k, aci, tx, ty, ayna):
        self.k, self.aci, self.tx, self.ty, self.ayna = k, aci, tx, ty, ayna
        r = math.radians(aci)
        self.c, self.s = math.cos(r), math.sin(r)

    def dogrusal(self, x, y):
        x, y = x * self.k, y * self.k
        if self.ayna:
            x = -x
        return self.c * x - self.s * y, self.s * x + self.c * y

    def __call__(self, x, y):
        u, v = self.dogrusal(x, y)
        return u + self.tx, v + self.ty

    def geri(self, x, y):
        """WCS -> local cm (inverse of ``__call__``)."""
        u, v = x - self.tx, y - self.ty
        u, v = self.c * u + self.s * v, -self.s * u + self.c * v
        if self.ayna:
            u = -u
        return u / self.k, v / self.k

    def aci_geri(self, derece):
        """WCS direction (deg) -> local direction modulo 180."""
        r = math.radians(derece)
        u, v = math.cos(r), math.sin(r)
        u, v = self.c * u + self.s * v, -self.s * u + self.c * v
        if self.ayna:
            u = -u
        return _aci_mod180(u, v)

    def yon(self, dx, dy):
        u, v = self.dogrusal(dx, dy)
        n = math.hypot(u, v)
        return u / n, v / n


def _okunur(u):
    ux, uy = u
    if ux < -1e-12 or (abs(ux) <= 1e-12 and uy < 0):
        return -ux, -uy
    return ux, uy


def _aci_mod180(dx, dy):
    a = math.degrees(math.atan2(dy, dx)) % 180.0
    return 0.0 if a >= 180.0 - 1e-12 else a


def cizim_yaz(plan: dict, secenek: dict | None = None):
    """Draw ``plan``; return ``(doc, truth)``. Options (all optional):

    birim (cm|mm|m), aci (deg), oteleme (tx, ty in drawing units), ayna (bool),
    kolon_temsil (lwpoly|cizgi4|polyline|karisik), kolon_blok (yok|insert|minsert),
    kiris_parca (int >= 1), ters_uc (bool), karistir (seed or None),
    sarma (yok|blok|ic_ice|blok_donusum), katman (role -> layer name), baslik (bool),
    etiket_birimi (cm|mm; default mm in mm drawings, cm otherwise),
    dikey_etiket (iki_satir: code "S1" above size "40/60" | tek_satir: "S1 40/60").
    """
    s = dict(birim="cm", aci=0.0, oteleme=(0.0, 0.0), ayna=False, kolon_temsil="lwpoly", kolon_blok="yok",
             kiris_parca=1, ters_uc=False, karistir=None, sarma="yok", katman=None, baslik=True,
             etiket_birimi=None, temsil_tohumu=0, dikey_etiket="iki_satir")
    s.update(secenek or {})
    k = BIRIM_CARPANI[s["birim"]]
    etiket_birimi = s["etiket_birimi"] or ("mm" if s["birim"] == "mm" else "cm")
    ek = 10 if etiket_birimi == "mm" else 1
    katman = dict(VARSAYILAN_KATMAN, **(s["katman"] or {}))
    tx, ty = s["oteleme"]
    if s["kolon_blok"] == "minsert" and (not plan["duzenli"] or s["ayna"]):
        raise ValueError("MINSERT needs a regular plan and no mirror")
    dunya = _Harita(k, s["aci"], tx, ty, s["ayna"])
    # Coordinates written into the container: with blok_donusum the INSERT
    # carries mirror/rotation/translation, the block holds only the scale.
    blokta_donusum = s["sarma"] == "blok_donusum"
    yazim = _Harita(k, 0.0, 0.0, 0.0, False) if blokta_donusum else dunya
    rng = random.Random(s["temsil_tohumu"])

    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = INSUNITS[s["birim"]]
    for ad in katman.values():
        if ad not in doc.layers:
            doc.layers.add(ad)
    msp = doc.modelspace()
    if s["sarma"] == "yok":
        kap = msp
    else:
        kap = doc.blocks.new("PLAN_0")

    ops = []          # (element id, callable(container) -> list of handles)
    elemanlar = {}

    def text(container, metin, ins, h, rot, layer, merkez=False):
        t = container.add_text(metin, height=h, rotation=rot, dxfattribs={"layer": layer})
        if merkez:
            t.set_placement(ins, align=TextEntityAlignment.MIDDLE_CENTER)
        else:
            t.dxf.insert = ins
        return t.dxf.handle

    def yazi_genisligi(metin, h):
        return 0.6 * h * len(metin)

    # ---- column / wall blocks (kolon_blok)
    tip_bloklari = {}

    def tip_blogu(d):
        key = (d["tur"], d["hx"], d["hy"])
        if key not in tip_bloklari:
            blk = doc.blocks.new(f"TIP_{d['tur']}_{int(2 * d['hx'])}_{int(2 * d['hy'])}")
            hx, hy = d["hx"] * k, d["hy"] * k
            e = blk.add_lwpolyline([(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)], close=True,
                                   dxfattribs={"layer": katman[d["tur"]]})
            tip_bloklari[key] = (blk.name, e.dxf.handle)
        return tip_bloklari[key]

    def destek_ciz(d, temsil):
        layer = katman[d["tur"]]
        kos = [(d["x"] - d["hx"], d["y"] - d["hy"]), (d["x"] + d["hx"], d["y"] - d["hy"]),
               (d["x"] + d["hx"], d["y"] + d["hy"]), (d["x"] - d["hx"], d["y"] + d["hy"])]
        pts = [yazim(*p) for p in kos]

        def f(container):
            if s["kolon_blok"] == "insert":
                ad, cocuk = tip_blogu(d)
                ins = container.add_blockref(ad, yazim(d["x"], d["y"]), dxfattribs={
                    "layer": layer, "rotation": 0.0 if blokta_donusum else s["aci"],
                    "xscale": -1.0 if (s["ayna"] and not blokta_donusum) else 1.0})
                return [dict(handle=cocuk, zincir=[ins.dxf.handle])]
            if temsil == "lwpoly":
                return [dict(handle=container.add_lwpolyline(pts, close=True, dxfattribs={"layer": layer}).dxf.handle)]
            if temsil == "polyline":
                return [dict(handle=container.add_polyline2d(pts, close=True, dxfattribs={"layer": layer}).dxf.handle)]
            if temsil == "cizgi4":
                return [dict(handle=container.add_line(pts[i], pts[(i + 1) % 4], dxfattribs={"layer": layer}).dxf.handle)
                        for i in range(4)]
            raise ValueError(temsil)
        return f

    # ---- supports
    for (i, j), d in sorted(plan["destekler"].items()):
        temsil = s["kolon_temsil"]
        if temsil == "karisik":
            temsil = rng.choice(("lwpoly", "cizgi4", "polyline"))
        if s["kolon_blok"] != "minsert":
            ops.append((d["id"], destek_ciz(d, temsil)))
        # label beside the corner, on the element layer
        wx = [yazim(*p) for p in ((d["x"] - d["hx"], d["y"] - d["hy"]), (d["x"] + d["hx"], d["y"] + d["hy"]),
                                  (d["x"] + d["hx"], d["y"] - d["hy"]), (d["x"] - d["hx"], d["y"] + d["hy"]))]
        olcu = f"{d['olcu'][0] * ek}/{d['olcu'][1] * ek}"
        x_, y_ = max(p[0] for p in wx) + 5 * k, max(p[1] for p in wx) + 5 * k
        if s["dikey_etiket"] == "tek_satir":
            metin = f"{d['etiket']} {olcu}"
            ops.append((d["id"] + "#etiket", (lambda m, p, L: lambda c: [dict(handle=text(c, m, p, 10 * k, 0.0, L))])(
                metin, (x_, y_), katman[d["tur"]])))
        else:   # code above, section size below: "S1" / "40/60"
            metin = f"{d['etiket']}\n{olcu}"
            ops.append((d["id"] + "#etiket", (lambda m, o, p, L: lambda c: [
                dict(handle=text(c, m, p, 10 * k, 0.0, L), rol="kod"),
                dict(handle=text(c, o, (p[0], p[1] - 14 * k), 10 * k, 0.0, L), rol="olcu")])(
                d["etiket"], olcu, (x_, y_), katman[d["tur"]])))
        sinif, dayanak = _sinif(d["kisa"], d["uzun"])
        if d["hx"] == d["hy"]:
            yon = None
        else:
            yon = _aci_mod180(*dunya.dogrusal(1.0, 0.0)) if d["hx"] > d["hy"] else _aci_mod180(*dunya.dogrusal(0.0, 1.0))
        elemanlar[d["id"]] = dict(id=d["id"], tur=d["tur"], merkez=list(dunya(d["x"], d["y"])),
                                  merkez_yerel_cm=[d["x"], d["y"]], kisa_cm=d["kisa"], uzun_cm=d["uzun"],
                                  yon_derece=yon, kaynak=[], etiket=dict(kod=d["etiket"], metin=metin, kaynak=[]),
                                  beklenen_sinif=sinif, sinif_dayanagi=dayanak, izgara=[i, j])

    # ---- beams
    for bm in plan["kirisler"]:
        (px, py), (qx, qy) = bm["p"], bm["q"]
        dx, dy = qx - px, qy - py
        L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        nx_, ny_ = -uy, ux
        e = bm["genislik"] / 2
        yuzler = []
        for sgn in (-1, 1):
            a0 = (px + sgn * e * nx_, py + sgn * e * ny_)
            a1 = (qx + sgn * e * nx_, qy + sgn * e * ny_)
            yuzler.append((a0, a1))
        parca = max(1, int(s["kiris_parca"]))

        def kiris_f(yuzler=yuzler, parca=parca, layer=katman["KIRIS"]):
            def f(container):
                hs = []
                for (a0, a1) in yuzler:
                    kes = sorted(rng.uniform(0.15, 0.85) for _ in range(parca - 1))
                    t = [0.0] + kes + [1.0]
                    for t0, t1 in zip(t, t[1:]):
                        p0 = (a0[0] + (a1[0] - a0[0]) * t0, a0[1] + (a1[1] - a0[1]) * t0)
                        p1 = (a0[0] + (a1[0] - a0[0]) * t1, a0[1] + (a1[1] - a0[1]) * t1)
                        w0, w1 = yazim(*p0), yazim(*p1)
                        if s["ters_uc"]:
                            w0, w1 = w1, w0
                        hs.append(dict(handle=container.add_line(w0, w1, dxfattribs={"layer": layer}).dxf.handle))
                return hs
            return f
        ops.append((bm["id"], kiris_f()))
        metin = f"{bm['etiket']} {bm['genislik'] * ek}/{bm['yukseklik'] * ek}"
        # label along the beam, 4 cm off the face, in the container frame
        P, Q = yazim(px, py), yazim(qx, qy)
        u = _okunur(((Q[0] - P[0]) / (L * k), (Q[1] - P[1]) / (L * k)))
        n = (-u[1], u[0])
        h = 10 * k
        m = ((P[0] + Q[0]) / 2, (P[1] + Q[1]) / 2)
        g = yazi_genisligi(metin, h)
        ins = (m[0] - u[0] * g / 2 + n[0] * (e * k + 4 * k), m[1] - u[1] * g / 2 + n[1] * (e * k + 4 * k))
        rot = math.degrees(math.atan2(u[1], u[0]))
        ops.append((bm["id"] + "#etiket", (lambda mt, p, r, hh: lambda c: [
            dict(handle=text(c, mt, p, hh, r, katman["KIRIS"]))])(metin, ins, rot, h)))
        W0, W1 = dunya(px, py), dunya(qx, qy)
        elemanlar[bm["id"]] = dict(id=bm["id"], tur="KIRIS", eksen=[list(W0), list(W1)],
                                   destek_eksen=[list(dunya(*bm["merkez_p"])), list(dunya(*bm["merkez_q"]))],
                                   merkez=[(W0[0] + W1[0]) / 2, (W0[1] + W1[1]) / 2],
                                   genislik_cm=bm["genislik"], yukseklik_cm=bm["yukseklik"], acik_aciklik_cm=L,
                                   yon_derece=_aci_mod180(W1[0] - W0[0], W1[1] - W0[1]),
                                   baglanti=dict(bas=bm["bas"], son=bm["son"]), kaynak=[],
                                   etiket=dict(kod=bm["etiket"], metin=metin, kaynak=[]),
                                   beklenen_sinif=None, sinif_dayanagi="YORUM (ana kiris / nervur ayrimi)")

    # ---- axes with bubbles
    xs, ys = plan["xs"], plan["ys"]
    r_bal = 30.0
    for ax in plan["akslar"]:
        if ax["yon"] == "x":
            a0, a1 = (ax["k"], ys[0] - 200), (ax["k"], ys[-1] + 200)
            bc = (ax["k"], ys[-1] + 200 + r_bal)
        else:
            a0, a1 = (xs[0] - 200, ax["k"]), (xs[-1] + 200, ax["k"])
            bc = (xs[0] - 200 - r_bal, ax["k"])

        def aks_f(a0=a0, a1=a1, bc=bc, et=ax["etiket"], layer=katman["AKS"]):
            def f(container):
                w0, w1 = yazim(*a0), yazim(*a1)
                if s["ters_uc"]:
                    w0, w1 = w1, w0
                ln = container.add_line(w0, w1, dxfattribs={"layer": layer})
                ci = container.add_circle(yazim(*bc), r_bal * k, dxfattribs={"layer": layer})
                tx_ = text(container, et, yazim(*bc), 25 * k, 0.0, layer, merkez=True)
                return [dict(handle=ln.dxf.handle), dict(handle=ci.dxf.handle, rol="balon"),
                        dict(handle=tx_, rol="etiket")]
            return f
        ops.append((ax["id"], aks_f()))
        W0, W1 = dunya(*a0), dunya(*a1)
        elemanlar[ax["id"]] = dict(id=ax["id"], tur="AKS", eksen=[list(W0), list(W1)],
                                   merkez=[(W0[0] + W1[0]) / 2, (W0[1] + W1[1]) / 2],
                                   yon_derece=_aci_mod180(W1[0] - W0[0], W1[1] - W0[1]), kaynak=[],
                                   etiket=dict(kod=ax["etiket"], metin=ax["etiket"], kaynak=[]),
                                   beklenen_sinif=None, sinif_dayanagi=None)

    if s["baslik"]:
        bx, by = xs[0], ys[-1] + 400
        ops.append(("#baslik", lambda c: [dict(handle=text(c, "NORMAL KAT KALIP PLANI 1/50", yazim(bx, by),
                                                           30 * k, 0.0 if blokta_donusum else _okunur_aci(dunya),
                                                           katman["YAZI"]))]))

    if s["karistir"] is not None:
        random.Random(s["karistir"]).shuffle(ops)

    for eid, f in ops:
        hs = f(kap)
        if eid.startswith("#"):
            continue
        if eid.endswith("#etiket"):
            elemanlar[eid[:-7]]["etiket"]["kaynak"].extend(hs)
            continue
        for kay in hs:
            rol = kay.pop("rol", None)
            if rol == "etiket":
                elemanlar[eid]["etiket"]["kaynak"].append(kay)
            elif rol == "balon":
                elemanlar[eid].setdefault("balon", []).append(kay)
            else:
                elemanlar[eid]["kaynak"].append(kay)

    # ---- MINSERT array of the column type
    if s["kolon_blok"] == "minsert":
        d0 = plan["destekler"][(0, 0)]
        ad, cocuk = tip_blogu(d0)
        sx = xs[1] - xs[0]
        sy = ys[1] - ys[0]
        ins = kap.add_blockref(ad, yazim(xs[0], ys[0]), dxfattribs={
            "layer": katman["KOLON"], "rotation": 0.0 if blokta_donusum else s["aci"]})
        ins.dxf.column_count = len(xs)
        ins.dxf.row_count = len(ys)
        ins.dxf.column_spacing = sx * k
        ins.dxf.row_spacing = sy * k
        for (i, j), d in plan["destekler"].items():
            elemanlar[d["id"]]["kaynak"].append(dict(handle=cocuk, zincir=[ins.dxf.handle], hucre=[j, i]))

    # ---- wrapping
    zincir = []
    if s["sarma"] in ("blok", "blok_donusum"):
        attrs = {}
        if blokta_donusum:
            attrs = {"rotation": s["aci"], "xscale": -1.0 if s["ayna"] else 1.0}
        ins = msp.add_blockref("PLAN_0", (tx, ty) if blokta_donusum else (0, 0), dxfattribs=attrs)
        zincir = [ins.dxf.handle]
    elif s["sarma"] == "ic_ice":
        dis = doc.blocks.new("PLAN_1")
        ic = dis.add_blockref("PLAN_0", (0, 0))
        ins = msp.add_blockref("PLAN_1", (0, 0))
        zincir = [ins.dxf.handle, ic.dxf.handle]
    if zincir:
        for el in elemanlar.values():
            for kay in el["kaynak"] + el["etiket"]["kaynak"] + el.get("balon", []):
                kay["zincir"] = zincir + kay.get("zincir", [])

    for el in elemanlar.values():
        for kay in el["kaynak"] + el["etiket"]["kaynak"] + el.get("balon", []):
            kay.setdefault("zincir", [])

    truth = dict(surum=1, plan_tohumu=plan["seed"], birim=s["birim"], insunits=INSUNITS[s["birim"]],
                 cizim_birimi_per_cm=k, etiket_birimi=etiket_birimi,
                 donusum=dict(aci=s["aci"], oteleme=list(s["oteleme"]), ayna=s["ayna"]),
                 secenek={key: (list(v) if isinstance(v, tuple) else v) for key, v in s.items()},
                 katman=katman, elemanlar=sorted(elemanlar.values(), key=lambda e: e["id"]),
                 yorum_gerektiren=YORUM_GEREKTIREN)
    return doc, truth


def _okunur_aci(h: _Harita) -> float:
    u = _okunur(h.yon(1.0, 0.0))
    return math.degrees(math.atan2(u[1], u[0]))


def harita(truth: dict):
    """Return the local-cm -> WCS map of a truth record (for tests that compare variants)."""
    d = truth["donusum"]
    return _Harita(truth["cizim_birimi_per_cm"], d["aci"], d["oteleme"][0], d["oteleme"][1], d["ayna"])
