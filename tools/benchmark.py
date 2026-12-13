"""Element-level accuracy benchmark against human ground truth.

Ground truth is drawn by a person in a *copy* of the drawing, without looking
at SCA output, on these layers:

  GT_BOLGE  closed LWPOLYLINE/rectangle around one floor plan (analysis region)
  GT_DIKEY  POINT at the centre of every column            (vertical element)
  GT_PERDE  POINT at the centre of every shear wall          (vertical element)
  GT_KIRIS  LINE along the axis of every beam (support face to face or centre to centre)

The GT layers are removed from a temporary copy before SCA runs, so they can
never act as evidence. Matching is one-to-one and greedy by distance:

  vertical: GT point inside the detected contour, or within half its short side
            of the detected centre (fallback when no contour is reported)
  beam:     angle <= 5 deg, axis offset <= max(detected width, 30 cm),
            overlap >= 50 % of the shorter axis

Usage:
  python tools/benchmark.py GT.dwg|GT.dxf --birim cm --kolon L1 [L2] --kiris L3 \
        [--perde L4] [--aks L5] [--dwg-okuyucu acadsharp] [--json out.json]

No accuracy figure is produced without ground truth; counts alone are never
reported as accuracy.

Metrics have one definition (``metrik_hesapla``), used per sheet and by the
pooled summary of tools/benchmark_toplu.py: precision = TP/(TP+FP), recall =
TP/(TP+FN), F1 = 2TP/(2TP+FP+FN), each only when its denominator is positive.
An undefined metric is None and ``tanimsiz`` names it with the reason
(TESPIT_YOK, REFERANS_ELEMANI_YOK, TESPIT_VE_REFERANS_ELEMANI_YOK); 0.0 is
always a real zero.

Reference states (``--referans-durumu state.json``; optional): a reference is
made by a person and can be wrong. The file sorts marks and detections into
the states below, from evidence only (owner answers, programmatic checks);
nothing is moved by guess:

  {"referans_hatasi":   {"<GT handle>": "reason"},   # mark is wrong: left out of GT, listed
   "inceleme_bekliyor": {"<GT handle>": "reason"},   # mark not settled: left out of GT, listed
   "dogrulanmis_ek":    {"<SCA source handle>": "reason"},  # detection confirmed real by the owner
                                                     # although the reference has no mark for it
   "dogrulanmis_bos":   ["dikey", "kiris"]}          # element types independently verified to be
                                                     # absent from the region (see below)

Unsettled marks and unconfirmed extra detections are never counted as correct.

Missing reference versus verified empty reference: a sheet without GT_DIKEY /
GT_PERDE marks, or without GT_KIRIS lines, has not been measured for that
type ("olculmedi"): it is never pooled and never a real zero, whatever the
engine detects there. Only when the reference states list the type in
"dogrulanmis_bos" (a person checked independently that the region holds no
such element) is it measured with gt = 0, every detection then being a false
positive. Listing a type there while marks of that type exist is a
contradiction and stops the measurement. The same holds after the states are
applied: when every mark of a type is wrong or unsettled, the "_durumlu"
figure of that type is not measured unless the type is verified empty.
Metrics are given twice: against the reference as drawn ("ham") and with the
states applied ("durumlu"); in the latter a confirmed extra detection is a TP
of a real element the reference missed (recall is then relative to the
reference plus the confirmations, not to every element of the sheet).

Errors of matched beams (same one-to-one matching): angle (deg), axis offset
(cm), length difference (cm) and the end-point distance (cm) of each end;
reported as median and maximum.
"""
from __future__ import annotations

import argparse
import gc
import json
import math
import os
import sys
import tempfile
import time

try:
    import resource
except ImportError:  # Windows has no Unix resource module; peak memory is then not reported.
    resource = None
from collections import Counter
from pathlib import Path

# SCA_AGAC: measure another checkout's engine with this tool (old/new comparison).
ROOT = Path(os.environ.get("SCA_AGAC") or Path(__file__).resolve().parents[1])
sys.path.insert(0, str(ROOT))

import ezdxf  # noqa: E402

GT_LAYERS = {"GT_BOLGE", "GT_DIKEY", "GT_PERDE", "GT_KIRIS"}
# Types a reference-state file may declare independently verified empty (module docstring).
DOGRULANMIS_BOS_TURLERI = ("dikey", "kiris")
OLCULMEDI_DIKEY = "GT_DIKEY/GT_PERDE işaretlenmedi"
OLCULMEDI_KIRIS = "GT_KIRIS işaretlenmedi"
OLCULMEDI_DURUMLU = "durumlar uygulanınca işaret kalmadı"


def _gt_oku(doc):
    regions, verticals, beams = [], [], []
    for e in doc.modelspace():
        layer = str(e.dxf.get("layer", "")).upper()
        if layer not in GT_LAYERS:
            continue
        t = e.dxftype()
        if layer == "GT_BOLGE" and t in ("LWPOLYLINE", "POLYLINE"):
            pts = [tuple(p[:2]) for p in (e.get_points("xy") if t == "LWPOLYLINE" else
                                           [v.dxf.location for v in e.vertices])]
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            regions.append((min(xs), min(ys), max(xs), max(ys)))
        elif layer in ("GT_DIKEY", "GT_PERDE") and t in ("POINT", "CIRCLE"):
            p = e.dxf.location if t == "POINT" else e.dxf.center
            verticals.append({"xy": (float(p[0]), float(p[1])),
                              "tur": "PERDE" if layer == "GT_PERDE" else "KOLON",
                              "handle": e.dxf.handle})
        elif layer == "GT_KIRIS" and t == "LINE":
            beams.append({"p": tuple(e.dxf.start)[:2], "q": tuple(e.dxf.end)[:2], "handle": e.dxf.handle})
    return regions, verticals, beams


def gt_tutarlilik_uyarilari(verticals, beams, ham_per_cm):
    """Reference marks that contradict each other; the scores are not changed.

    Two vertical marks within 1 cm are one element marked twice. Two beam
    lines that satisfy this tool's own beam matching rule against each other
    (angle <= 5 deg, axis offset <= 30 cm, overlap >= 50 % of the shorter)
    mark one beam twice: the engine can match only one of them, so the other
    is counted as a miss that is not one.
    """
    uyarilar = []
    for i, a in enumerate(verticals):
        for b in verticals[i + 1:]:
            if math.dist(a["xy"], b["xy"]) <= 1.0 * ham_per_cm:
                uyarilar.append({"tur": "CIFT_DIKEY_ISARET", "handle": [a["handle"], b["handle"]]})
    for i, a in enumerate(beams):
        for b in beams[i + 1:]:
            ux, uy = a["q"][0] - a["p"][0], a["q"][1] - a["p"][1]
            vx, vy = b["q"][0] - b["p"][0], b["q"][1] - b["p"][1]
            la, lb = math.hypot(ux, uy), math.hypot(vx, vy)
            if la == 0 or lb == 0 or abs(ux * vy - uy * vx) / (la * lb) > math.sin(math.radians(5.0)):
                continue
            ux, uy = ux / la, uy / la
            kayma = abs((b["p"][0] - a["p"][0]) * -uy + (b["p"][1] - a["p"][1]) * ux)
            s = sorted(((b["p"][0] - a["p"][0]) * ux + (b["p"][1] - a["p"][1]) * uy,
                        (b["q"][0] - a["p"][0]) * ux + (b["q"][1] - a["p"][1]) * uy))
            ortusme = min(la, s[1]) - max(0.0, s[0])
            if kayma <= 30.0 * ham_per_cm and ortusme >= 0.5 * min(la, lb):
                uyarilar.append({"tur": "CIFT_KIRIS_ISARETI", "handle": [a["handle"], b["handle"]]})
    return uyarilar


def _icinde(pt, poly):
    x, y = pt
    inside = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / ((y2 - y1) or 1e-300) + x1:
            inside = not inside
    return inside


def _dikey_eslestir(gt, det, ham_per_cm):
    pairs = []
    for i, g in enumerate(gt):
        for j, d in enumerate(det):
            c = d["merkez"]
            dist = math.dist(g["xy"], c)
            contour = [tuple(map(float, p[:2])) for p in (d.get("source_contour_wcs_raw") or [])]
            ok = (_icinde(g["xy"], contour) if len(contour) >= 3
                  else dist <= max(float(d.get("kisa_kenar") or 0) / 2, 15 * ham_per_cm))
            if ok:
                pairs.append((dist, i, j))
    return _greedy(pairs)


def _kiris_eslestir(gt, det, ham_per_cm):
    pairs = []
    for i, g in enumerate(gt):
        gp, gq = g["p"], g["q"]
        gl = math.dist(gp, gq)
        if gl <= 0:
            continue
        u = ((gq[0] - gp[0]) / gl, (gq[1] - gp[1]) / gl)
        for j, d in enumerate(det):
            dp, dq = d["p"], d["q"]
            dl = math.dist(dp, dq)
            if dl <= 0:
                continue
            v = ((dq[0] - dp[0]) / dl, (dq[1] - dp[1]) / dl)
            if abs(u[0] * v[1] - u[1] * v[0]) > math.sin(math.radians(5)):
                continue
            n = (-u[1], u[0])
            mid = ((dp[0] + dq[0]) / 2, (dp[1] + dq[1]) / 2)
            offset = abs((mid[0] - gp[0]) * n[0] + (mid[1] - gp[1]) * n[1])
            if offset > max(d.get("genislik") or 0, 30 * ham_per_cm):
                continue
            s = sorted(((x[0] - gp[0]) * u[0] + (x[1] - gp[1]) * u[1]) for x in (dp, dq))
            overlap = min(gl, s[1]) - max(0.0, s[0])
            if overlap < 0.5 * min(gl, dl):
                continue
            pairs.append((offset, i, j))
    return _greedy(pairs)


def _greedy(pairs):
    used_i, used_j, matches = set(), set(), []
    for dist, i, j in sorted(pairs):
        if i in used_i or j in used_j:
            continue
        used_i.add(i); used_j.add(j); matches.append((i, j, dist))
    return matches


def _hata_ozeti(degerler):
    degerler = sorted(degerler)
    if not degerler:
        return None
    n = len(degerler)
    orta = degerler[n // 2] if n % 2 else (degerler[n // 2 - 1] + degerler[n // 2]) / 2
    return {"adet": n, "ortanca": round(orta, 3), "en_buyuk": round(degerler[-1], 3)}


def _kiris_hatalari(gt, det, eslesmeler, ham_per_cm):
    """Geometric errors of matched beam pairs, in degrees and cm."""
    aci, kayma, boy, uc = [], [], [], []
    for i, j, _ in eslesmeler:
        gp, gq, dp, dq = gt[i]["p"], gt[i]["q"], det[j]["p"], det[j]["q"]
        gl, dl = math.dist(gp, gq), math.dist(dp, dq)
        u = ((gq[0] - gp[0]) / gl, (gq[1] - gp[1]) / gl)
        v = ((dq[0] - dp[0]) / dl, (dq[1] - dp[1]) / dl)
        aci.append(math.degrees(math.asin(min(1.0, abs(u[0] * v[1] - u[1] * v[0])))))
        n = (-u[1], u[0])
        mid = ((dp[0] + dq[0]) / 2, (dp[1] + dq[1]) / 2)
        kayma.append(abs((mid[0] - gp[0]) * n[0] + (mid[1] - gp[1]) * n[1]) / ham_per_cm)
        boy.append(abs(gl - dl) / ham_per_cm)
        # ends paired the way that fits (a beam has no direction)
        d1 = (math.dist(gp, dp), math.dist(gq, dq))
        d2 = (math.dist(gp, dq), math.dist(gq, dp))
        uc.extend(x / ham_per_cm for x in (d1 if sum(d1) <= sum(d2) else d2))
    return {"aci_derece": _hata_ozeti(aci), "eksen_kaymasi_cm": _hata_ozeti(kayma),
            "boy_farki_cm": _hata_ozeti(boy), "uc_noktasi_uzakligi_cm": _hata_ozeti(uc)}


def _handle_parcalari(h):
    """Source handles of a detection ("A-B", ["A", "B"] or "A"), upper case."""
    if isinstance(h, (list, tuple, set)):
        return {str(x).upper() for x in h}
    return {x.upper() for x in str(h).replace(",", "-").split("-") if x}


def _durumlu(ad_metrik, gt_handles_kalan, det_handles, eslesen_det, dogrulanmis_ek):
    """Metrics with reference states applied (see the module docstring)."""
    fazla = [h for j, h in enumerate(det_handles) if j not in eslesen_det]
    onayli = [h for h in fazla if any(k <= _handle_parcalari(h) for k in dogrulanmis_ek)]
    tp = len(eslesen_det) + len(onayli)
    n_gt = gt_handles_kalan + len(onayli)
    sonuc = _metrik(n_gt, len(det_handles), tp)
    sonuc["sahip_onayli_ek_eleman"] = len(onayli)
    sonuc["degerlendirilmemis_fazla_tespit"] = [h for h in fazla if h not in onayli]
    return sonuc


# Why a metric is undefined (its denominator is zero); 0.0 is always a real zero.
TANIMSIZ_TESPIT_YOK = "TESPIT_YOK"                        # precision: TP + FP = 0
TANIMSIZ_REFERANS_YOK = "REFERANS_ELEMANI_YOK"            # recall: TP + FN = 0
TANIMSIZ_IKISI_DE_YOK = "TESPIT_VE_REFERANS_ELEMANI_YOK"  # F1: 2TP + FP + FN = 0


def metrik_hesapla(tp: int, fp: int, fn: int) -> dict:
    """The one definition of precision, recall and F1 (per sheet and pooled alike).

    precision = TP / (TP + FP)          if TP + FP > 0
    recall    = TP / (TP + FN)          if TP + FN > 0
    F1        = 2TP / (2TP + FP + FN)   if 2TP + FP + FN > 0

    A zero denominator gives None, never 0.0, and ``tanimsiz`` names every
    undefined metric with the reason. A defined metric can be a real 0.0: one
    reference element and one detection that do not match give P = R = F1 = 0.
    F1 is taken from the counts, not from P and R, so it is defined whenever
    either side is non-empty (only false positives: P = 0, R undefined, F1 = 0).
    """
    p = tp / (tp + fp) if tp + fp > 0 else None
    r = tp / (tp + fn) if tp + fn > 0 else None
    f1 = 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn > 0 else None
    tanimsiz = {}
    if p is None:
        tanimsiz["precision"] = TANIMSIZ_TESPIT_YOK
    if r is None:
        tanimsiz["recall"] = TANIMSIZ_REFERANS_YOK
    if f1 is None:
        tanimsiz["f1"] = TANIMSIZ_IKISI_DE_YOK
    return {"precision": p, "recall": r, "f1": f1, "tanimsiz": tanimsiz}


def _metrik(n_gt, n_det, n_tp):
    return {"gt": n_gt, "tespit": n_det, "TP": n_tp, "FP": n_det - n_tp, "FN": n_gt - n_tp,
            **metrik_hesapla(n_tp, n_det - n_tp, n_gt - n_tp)}


def calistir(args):
    from pafta.kat import KatPaftasi

    source = Path(args.gt)
    tmp_owner = None
    if source.suffix.lower() == ".dwg":
        from pafta.dwg_okuyucu import acadsharp_dxf_hazirla
        tmp_owner, path, _ = acadsharp_dxf_hazirla(source)
        source = Path(path)
    doc = ezdxf.readfile(source)
    regions, gt_v, gt_b = _gt_oku(doc)
    durum = json.loads(Path(args.referans_durumu).read_text(encoding="utf-8")) if getattr(
        args, "referans_durumu", None) else {}
    disari = {**durum.get("referans_hatasi", {}), **durum.get("inceleme_bekliyor", {})}
    disari = {str(h).upper() for h in disari}
    # a confirmed detection is named by its source handles ("A-B"): all of them must be the detection's
    dogrulanmis_ek = [frozenset(_handle_parcalari(h)) for h in durum.get("dogrulanmis_ek", {})]
    dogrulanmis_bos = durum.get("dogrulanmis_bos", [])
    if not isinstance(dogrulanmis_bos, list) or not set(dogrulanmis_bos) <= set(DOGRULANMIS_BOS_TURLERI):
        raise SystemExit("referans_durumu: dogrulanmis_bos yalnız \"dikey\" ve \"kiris\" içeren bir liste olmalı")
    dogrulanmis_bos = set(dogrulanmis_bos)
    if ("dikey" in dogrulanmis_bos and gt_v) or ("kiris" in dogrulanmis_bos and gt_b):
        raise SystemExit("referans_durumu çelişkili: dogrulanmis_bos olarak verilen türde işaret var")
    if len(regions) != 1:
        raise SystemExit(f"GT_BOLGE katmanında tam olarak bir kapalı dikdörtgen olmalı (bulunan: {len(regions)})")
    region = regions[0]
    for e in [e for e in doc.modelspace() if str(e.dxf.get("layer", "")).upper() in GT_LAYERS]:
        doc.modelspace().delete_entity(e)
    work = Path(tempfile.mkdtemp(prefix="sca-bench-"))
    clean = work / "kaynak_gt_siz.dxf"
    doc.saveas(clean)
    # Release the GT copy before SCA loads the drawing again: on a 143 MB DXF
    # holding both documents doubled peak memory (3.2 GB).
    del doc
    gc.collect()

    roles = {"KOLON": args.kolon, "KIRIS": args.kiris, "PERDE": args.perde or [], "AKS": args.aks or []}
    t0 = time.perf_counter()
    olcek = {}
    if getattr(args, "etiket_olcegi", False):
        # What a user gets by accepting the engine's label-scale suggestion; a wrong or missing
        # suggestion is part of the measured result, never replaced by a hand-given unit.
        from pafta.etiket_olcek import etiket_olcek_onerisi, kalibrasyon_referanslari
        from pafta.kalibrasyon import kalibrasyon_hesapla
        oneri = etiket_olcek_onerisi(ezdxf.readfile(clean))
        if oneri.durum != "ONERI":
            raise SystemExit(f"Etiket ölçeği önerisi yok (durum: {oneri.durum}); ölçüm yapılmadı.")
        olcek = {"kalibrasyon_sonucu": kalibrasyon_hesapla(kalibrasyon_referanslari(oneri), "cm")}
        args.birim = f"etiket ölçeği {oneri.cm_per_birim:g} cm/birim ({oneri.eslesme_adedi} eşleşme)"
    else:
        olcek = {"birim_zorla": args.birim}
    with KatPaftasi(clean, secimler=roles, analiz_bolgesi=region, **olcek) as kp:
        rapor = kp.temizle(work / "cikti.dxf").to_dict()
        ham_per_cm = kp.ayar.olcek_modeli.ham_birim_per_cm
    sure = time.perf_counter() - t0
    # macOS reports ru_maxrss in bytes, Linux in kilobytes.
    if resource is None:
        tepe_mb = None
    else:
        rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        tepe_mb = rss / 1e6 if sys.platform == "darwin" else rss / 1e3

    det_v = [{"merkez": tuple(map(float, x["merkez"][:2])), "kisa_kenar": x.get("kisa_kenar"),
              "source_contour_wcs_raw": x.get("source_contour_wcs_raw"), "sinif": x["sinif"],
              "handle": x.get("kaynak_handle")} for x in rapor["dikey_elemanlar"]]
    vm = _dikey_eslestir(gt_v, det_v, ham_per_cm)
    # with states: unsettled and wrong marks are not ground truth
    gt_v_d = [g for g in gt_v if str(g["handle"]).upper() not in disari]
    vm_d = _dikey_eslestir(gt_v_d, det_v, ham_per_cm)
    dikey_olculur = bool(gt_v) or "dikey" in dogrulanmis_bos
    dikey_durumlu_olculur = bool(gt_v_d) or "dikey" in dogrulanmis_bos
    sinif_dogru = sum(
        1 for i, j, _ in vm
        if (gt_v[i]["tur"] == "KOLON" and det_v[j]["sinif"] == "KOLON")
        or (gt_v[i]["tur"] == "PERDE" and det_v[j]["sinif"] == "PERDE_ADAYI"))

    def beams(guvenler):
        out = []
        for x in rapor["kiris_adaylari"]:
            if x["guven"] not in guvenler:
                continue
            g = x["geometri"]
            out.append({"p": tuple(map(float, g[0][:2])), "q": tuple(map(float, g[-1][:2])),
                        "genislik": None, "guven": x["guven"], "handle": x["kaynak_handle"]})
        return out

    gt_uyarilari = gt_tutarlilik_uyarilari(gt_v, gt_b, ham_per_cm)
    for u in gt_uyarilari:
        print(f"UYARI: referans tutarsız ({u['tur']}): {' '.join(u['handle'])}; sonuçlar bu işaretlerle hesaplandı")
    sonuc = {
        "dosya": Path(args.gt).name, "bolge": region, "birim": args.birim, "gt_uyarilari": gt_uyarilari,
        "sure_s": round(sure, 2), "tepe_rss_mb": None if tepe_mb is None else round(tepe_mb, 1),
        "dikey": ({**_metrik(len(gt_v), len(det_v), len(vm)),
                   "dogrulanmis_bos_referans": not gt_v,
                   "sinif_dogru_eslesen_icinde": sinif_dogru,
                   "eslesen_sca_sinif_dagilimi": dict(Counter(det_v[j]["sinif"] for _, j, _ in vm)),
                   "eslesen_gt_tur_dagilimi": dict(Counter(gt_v[i]["tur"] for i, _, _ in vm)),
                   "ortalama_merkez_hatasi_cm": (sum(d for *_, d in vm) / len(vm) / ham_per_cm) if vm else None,
                   "FN_gt_handle": [gt_v[i]["handle"] for i in set(range(len(gt_v))) - {i for i, *_ in vm}],
                   "FP_sca_handle": [det_v[j]["handle"] for j in set(range(len(det_v))) - {j for _, j, _ in vm}]}
                  if dikey_olculur else
                  # No vertical reference: every detection would be a false positive, which is false.
                  {"olculmedi": OLCULMEDI_DIKEY, "tespit": len(det_v)}),
    }
    if durum:
        sonuc["referans_durumu"] = {k: durum.get(k, {}) for k in ("referans_hatasi", "inceleme_bekliyor", "dogrulanmis_ek")}
        sonuc["referans_durumu"]["dogrulanmis_bos"] = sorted(dogrulanmis_bos)
        sonuc["dikey_durumlu"] = (
            _durumlu("dikey", len(gt_v_d), [d["handle"] for d in det_v], {j for _, j, _ in vm_d}, dogrulanmis_ek)
            if dikey_durumlu_olculur else
            {"olculmedi": OLCULMEDI_DURUMLU if gt_v else OLCULMEDI_DIKEY, "tespit": len(det_v)})
    for ad, guvenler in (("kiris_geometrik", {"GEOMETRIK"}), ("kiris_tum_adaylar", {"GEOMETRIK", "BELIRSIZ"})):
        if not gt_b and "kiris" not in dogrulanmis_bos:
            # No beam ground truth: precision would be reported as 0, which is false.
            sonuc[ad] = {"olculmedi": OLCULMEDI_KIRIS, "tespit": len(beams(guvenler))}
            continue
        det_b = beams(guvenler)
        bm = _kiris_eslestir(gt_b, det_b, ham_per_cm)
        if durum:
            gt_b_d = [g for g in gt_b if str(g["handle"]).upper() not in disari]
            if gt_b_d or "kiris" in dogrulanmis_bos:
                bm_d = _kiris_eslestir(gt_b_d, det_b, ham_per_cm)
                sonuc[ad + "_durumlu"] = {
                    **_durumlu(ad, len(gt_b_d), [d["handle"] for d in det_b], {j for _, j, _ in bm_d}, dogrulanmis_ek),
                    "hatalar": _kiris_hatalari(gt_b_d, det_b, bm_d, ham_per_cm)}
            else:
                sonuc[ad + "_durumlu"] = {"olculmedi": OLCULMEDI_DURUMLU, "tespit": len(det_b)}
        sonuc[ad] = {**_metrik(len(gt_b), len(det_b), len(bm)), "dogrulanmis_bos_referans": not gt_b,
                     "hatalar": _kiris_hatalari(gt_b, det_b, bm, ham_per_cm),
                     "FN_gt_handle": [gt_b[i]["handle"] for i in set(range(len(gt_b))) - {i for i, *_ in bm}],
                     "FP_sca_handle": [det_b[j]["handle"] for j in set(range(len(det_b))) - {j for _, j, _ in bm}]}
    if tmp_owner is not None:
        tmp_owner.cleanup()
    return sonuc


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gt")
    birim = ap.add_mutually_exclusive_group(required=True)
    birim.add_argument("--birim", choices=["mm", "cm", "m"])
    birim.add_argument("--etiket-olcegi", action="store_true",
                       help="take the scale from the drawing's own section labels (paper-scale sheets, "
                            "e.g. 1/50 in paper metres); stops if the engine gives no single suggestion")
    ap.add_argument("--kolon", nargs="+", required=True)
    ap.add_argument("--kiris", nargs="+", required=True)
    ap.add_argument("--perde", nargs="*")
    ap.add_argument("--aks", nargs="*")
    ap.add_argument("--json")
    ap.add_argument("--referans-durumu", help="JSON of reference states (see module docstring)")
    args = ap.parse_args(argv)
    sonuc = calistir(args)
    text = json.dumps(sonuc, ensure_ascii=False, indent=2, default=str)
    if args.json:
        Path(args.json).write_text(text)
    for key in ("dikey", "kiris_geometrik", "kiris_tum_adaylar"):
        m = sonuc[key]
        if "olculmedi" in m:
            print(f"{key:18s} ölçülmedi ({m['olculmedi']}); SCA adayı={m['tespit']}")
            continue
        fmt = lambda v: "-" if v is None else f"{v:.3f}"
        print(f"{key:18s} GT={m['gt']:4d} tespit={m['tespit']:4d} TP={m['TP']:4d} FP={m['FP']:4d} "
              f"FN={m['FN']:4d} P={fmt(m['precision'])} R={fmt(m['recall'])} F1={fmt(m['f1'])}")
    d = sonuc["dikey"]
    if "olculmedi" not in d:
        print(f"eşleşen SCA sınıfları {d['eslesen_sca_sinif_dagilimi']}, GT türleri {d['eslesen_gt_tur_dagilimi']}")
    print(f"süre {sonuc['sure_s']} s, tepe RSS {sonuc['tepe_rss_mb']} MB")


if __name__ == "__main__":
    main()
