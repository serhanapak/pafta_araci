"""Targeted mutation run: do the tests notice a deliberately planted fault?

Each mutation replaces one exact text (that must occur exactly once) in one
engine file with a faulty variant at a critical geometry/classification
decision, runs a small, relevant selection of tests (``-x``, with a timeout)
and then the beam golden records when the mutation is in the beam engine,
and restores the file byte for byte. A mutation is

* ``KILLED_TEST``   a test of the selection failed;
* ``KILLED_GOLDEN`` the tests passed, only a golden digest changed (behaviour
                    preservation, NOT a correctness statement);
* ``SURVIVED``      nothing noticed it;
* ``TIMEOUT``       the run did not finish in time (counted as noticed);
* ``INVALID``       the old text was not found exactly once (the list is stale).

The file is always restored, also on Ctrl-C. Run from the repository root:

    python -m tools.mutasyon_kos --cikti m.json        # all mutations, table + JSON
    python -m tools.mutasyon_kos --sadece E01 W03      # selected ids
    python -m tools.mutasyon_kos --liste               # list ids

No customer drawings are read. Surviving a mutation is a finding about the
tests, not about the engine; killing one says nothing about real-sheet accuracy.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
from pathlib import Path
import subprocess
import sys
import time

KOK = Path(__file__).resolve().parent.parent

TUTARLILIK_TEST = ["testler/test_tutarlilik.py"]
KUME_TEST = ["testler/test_tutarlilik.py", "testler/test_kume_ayrimi.py"]
ETIKET_TEST = ["testler/test_tutarlilik.py", "testler/test_kesit_etiketi_kanit.py"]
ORTUSME_TEST = ["testler/test_ortusme.py", "testler/test_ortusme_motor.py"]
OLCU_TEST = ["testler/test_olcu_ipucu_hiz.py", "testler/test_patlatilmis_olcu_kaniti.py"]

KIRIS_TEST = ["testler/test_kiris_*.py", "testler/test_nervurlu_kiris.py", "testler/test_ortak_ray_kiris.py"]
KOLON_TEST = ["testler/test_kolon_*.py", "testler/test_esik_toleransi.py", "testler/test_mutasyon_bosluklari.py"]
PERDE_TEST = ["testler/test_perde_*.py", "testler/test_perde_ve_kurallar.py", "testler/test_mutasyon_bosluklari.py"]
OLCEK_TEST = ["testler/test_etiket_olcek*.py", "testler/test_cli_etiket_olcek.py", "testler/test_scale_conflict.py",
              "testler/test_mutasyon_bosluklari.py"]
BIRIM_TEST = ["testler/test_birim*.py", "testler/test_yuvarlama_toleransi.py", "testler/test_mutasyon_bosluklari.py"]
GEZGIN_TEST = ["testler/test_blok*.py", "testler/test_donusum_gecerliligi.py", "testler/test_kirpma.py",
               "testler/test_gorunmez_nesneler.py", "testler/test_kolon_dizi_gezgin.py",
               "testler/test_kolon_daire_kirpma.py", "testler/test_mutasyon_bosluklari.py"]
IPTAL_TEST = ["testler/test_iptal.py", "testler/test_aks_iptal_yayilimi.py", "testler/test_aks_gezgin_baglantisi.py",
              "testler/test_analiz_bolgesi.py", "testler/test_mutasyon_bosluklari.py"]
KIRIS_TEST = KIRIS_TEST + ["testler/test_mutasyon_bosluklari.py"]
AG_TEST = ["testler/test_kiris_ag.py", "testler/test_kiris_dusey_gorunus.py", "testler/test_mutasyon_bosluklari.py"]
KOL_TEST = ["testler/test_kollu_kesit.py", "testler/test_kollu_kesit_motor.py", "testler/test_kolon_perde_sinif.py"]
L_TEST = ["testler/test_kiris_katmani_iki_kanit.py", "testler/test_plan_bolge.py",
          "testler/test_perde_geometrik_belirsiz.py", "testler/test_mutasyon_bosluklari.py"]
K_TEST = ["testler/test_perde_geometrik_belirsiz.py", "testler/test_tek_katman_aks.py",
          "testler/test_stil_bagimsizligi.py", "testler/test_demo_paftalar.py", "testler/test_belirsiz_envanter.py"]

# (id, file, old, new, rationale, tests, golden)
M = [
    # ---- beam pairing (pafta/kiris_eslestirme.py) ----
    ("E01", "pafta/kiris_eslestirme.py", "angular_sine = math.sin(math.radians(0.25))\n",
     "angular_sine = math.sin(math.radians(2.5))\n", "parallelism tolerance 0.25 -> 2.5 deg", KIRIS_TEST, True),
    ("E02", "pafta/kiris_eslestirme.py", "    if abs(d1 - d2) > tol + noise:\n        return None",
     "    if abs(d1 - d2) > 100 * tol + noise:\n        return None", "rails need not be parallel within tol", KIRIS_TEST, True),
    ("E03", "pafta/kiris_eslestirme.py", "        if width > en_max:\n            if iz_ is not None:",
     "        if width >= en_max:\n            if iz_ is not None:", "> vs >= at max beam width", KIRIS_TEST, True),
    ("E04", "pafta/kiris_eslestirme.py", "        if width > en_max:\n            if iz_ is not None:",
     "        if width > 1.5 * en_max:\n            if iz_ is not None:", "max beam width not enforced (x1.5)", KIRIS_TEST, True),
    ("E05", "pafta/kiris_eslestirme.py", "        if width < en_min and not _eslestirme_label_supports_width",
     "        if width <= en_min and not _eslestirme_label_supports_width", "< vs <= at min beam width",
     KIRIS_TEST, True),
    ("E06", "pafta/kiris_eslestirme.py", "        if width < en_min and not _eslestirme_label_supports_width(durum, i, j, rel, width):",
     "        if width < en_min:", "narrow pair: width note no longer admits it", KIRIS_TEST, True),
    ("E07", "pafta/kiris_eslestirme.py", "        if max(cap_offsets)>cap_limit:",
     "        if max(cap_offsets)>3*cap_limit:", "staggered ends accepted without cap evidence", KIRIS_TEST, True),
    ("E08", "pafta/kiris_eslestirme.py", "            if min(cap_offsets)>cap_limit:\n                if iz_ is not None:",
     "            if min(cap_offsets)>10*cap_limit:\n                if iz_ is not None:", "both ends staggered still paired",
     KIRIS_TEST, True),
    ("E09", "pafta/kiris_eslestirme.py", "        if ratio < .8 and overlap < min(la, lb) - tol - noise:",
     "        if ratio < .5 and overlap < min(la, lb) - tol - noise:", "overlap ratio 0.8 -> 0.5", KIRIS_TEST, True),
    ("E10", "pafta/kiris_eslestirme.py", "        if abs(d) > tol + noise or gap > tol + noise:",
     "        if abs(d) > tol + noise or gap > 10 * tol + noise:", "fragments merged across a gap", KIRIS_TEST, True),
    ("E11", "pafta/kiris_eslestirme.py",
     "        if any(math.dist(joint, c) <= ayar.kiris_en_max / 2 + tol + noise for c in merkezler):",
     "        if any(math.dist(joint, c) > ayar.kiris_en_max / 2 + tol + noise for c in merkezler):",
     "inverted: column at joint no longer splits the rail", KIRIS_TEST, True),
    ("E12", "pafta/kiris_eslestirme.py", "and overlap <= ayar.kiris_en_max + tol\n",
     "and overlap <= 3 * ayar.kiris_en_max + tol\n", "T-joint overlap merge up to 3 widths", KIRIS_TEST, True),
    ("E13", "pafta/kiris_eslestirme.py", "        if (d1 > pre_width and d2 > pre_width) or (d1 < -pre_width and d2 < -pre_width):",
     "        if (d1 > pre_width / 2 and d2 > pre_width / 2) or (d1 < -pre_width and d2 < -pre_width):",
     "speed pre-filter drops one side's wide pairs", KIRIS_TEST, True),
    ("E14", "pafta/kiris_eslestirme.py",
     "            raise AnalizIptalEdildi(_m(\"Kiriş parçaları işlenirken analiz iptal edildi\"))",
     "            pass", "cancel ignored in pairing", KIRIS_TEST + ["testler/test_iptal.py"], True),
    # ---- beam engine (pafta/kiris.py) ----
    ("B01", "pafta/kiris.py", "            if not en_min <= width <= en_max:\n                continue",
     "            if not en_min <= width <= 2 * en_max:\n                continue",
     "axis-carried beam: width upper limit lost", KIRIS_TEST, True),
    ("B02", "pafta/kiris.py", "        if en_min <= kisa <= en_max and uzun > kisa:",
     "        if en_min <= kisa <= en_max and uzun >= kisa:", "square polyline becomes a beam", KIRIS_TEST, True),
    ("B03", "pafta/kiris.py", "        if en_min <= kisa <= en_max and uzun > kisa:",
     "        if en_min <= kisa <= 2 * en_max and uzun > kisa:", "polyline beam width upper limit x2",
     KIRIS_TEST, True),
    ("B04", "pafta/kiris.py", "    if len(distinct) < 8:\n        return None",
     "    if len(distinct) < 6:\n        return None", "texture: 8 positions -> 6", KIRIS_TEST, True),
    ("B05", "pafta/kiris.py", "    if present < 2 or repeating_pitch < 3:",
     "    if present < 2 or repeating_pitch < 2:", "texture: 3 repeating gaps -> 2", KIRIS_TEST, True),
    ("B06", "pafta/kiris.py",
     "        while first > 0 and distinct[first][0] - distinct[first - 1][0] <= chain_gap:",
     "        while first > 0 and distinct[first][0] - distinct[first - 1][0] <= 2 * chain_gap:",
     "chain rule walks over one wide gap (one side)", KIRIS_TEST, True),
    ("B07", "pafta/kiris.py", "            chain_gap = member_limit + tolerance\n",
     "            chain_gap = None\n", "chain rule off: old 16-width window", KIRIS_TEST, True),
    ("B08", "pafta/kiris.py", "            if overlap < 0.85 * length:\n                continue",
     "            if overlap < 0.5 * length:\n                continue", "texture overlap 0.85 -> 0.5", KIRIS_TEST, True),
    ("B09", "pafta/kiris.py",
     "            if abs(ux * ov - uy * ou) > math.sin(math.radians(0.25)):\n                continue\n            other_stations",
     "            if abs(ux * ov - uy * ou) > math.sin(math.radians(5.0)):\n                continue\n            other_stations",
     "texture parallelism 0.25 -> 5 deg", KIRIS_TEST, True),
    ("B10", "pafta/kiris.py",
     "            raise AnalizIptalEdildi(_m(\"Kiriş analizi kullanıcı tarafından iptal edildi\"))",
     "            pass", "cancel ignored in beam engine", KIRIS_TEST + ["testler/test_iptal.py"], True),
    ("B11", "pafta/kiris.py",
     "            if abs((d[0]-c[0])*n[0]+(d[1]-c[1])*n[1]) / axis_length > math.sin(math.radians(.25)):",
     "            if abs((d[0]-c[0])*n[0]+(d[1]-c[1])*n[1]) / axis_length > math.sin(math.radians(5)):",
     "axis-carried beam parallelism 0.25 -> 5 deg", KIRIS_TEST, True),
    # ---- shared geometry helpers ----
    ("G01", "pafta/geometri.py", "    return alt - max(noise, 1e-9 * alt), ust + max(noise, 1e-9 * ust)",
     "    return alt + max(noise, 1e-9 * alt), ust - max(noise, 1e-9 * ust)", "width limits narrowed, not widened",
     KIRIS_TEST + ["testler/test_perde_*.py"], True),
    ("G02", "pafta/geometri.py", "    noise = 16.0 * math.ulp(max(magnitude, 1.0))",
     "    noise = 0.0 * math.ulp(max(magnitude, 1.0))", "no float allowance at width limits",
     KIRIS_TEST + ["testler/test_perde_*.py"], True),
    ("G03", "pafta/geometri.py", "    return deger < esik - max(abs(esik) * ESIK_BAGIL_TOLERANSI, 1e-12)",
     "    return deger < esik + max(abs(esik) * ESIK_BAGIL_TOLERANSI, 1e-12)",
     "threshold margin sign: 29.99 cm on 30 cm limit flagged", KOLON_TEST + ["testler/test_perde_ve_kurallar.py"], False),
    # ---- units (pafta/birim.py) ----
    ("U01", "pafta/birim.py", 'CM_KARSILIGI = {"mm": 0.1, "cm": 1.0, "m": 100.0}',
     'CM_KARSILIGI = {"mm": 10.0, "cm": 1.0, "m": 100.0}', "mm factor inverted", BIRIM_TEST, False),
    ("U02", "pafta/birim.py", "        values = (1*c, 5*c, 10*c, 80*c, 60*c, 10*c,",
     "        values = (1*c, 5*c, 10*c, 80, 60*c, 10*c,", "max beam width not scaled by unit", BIRIM_TEST + KIRIS_TEST,
     True),
    ("U03", "pafta/birim.py", "        return self.ham_birim_per_birim / _FIZIKSEL_BIRIM_CM[self.birim]",
     "        return self.ham_birim_per_birim * _FIZIKSEL_BIRIM_CM[self.birim]", "raw-per-cm inverted", BIRIM_TEST,
     False),
    ("U04", "pafta/birim.py", "        return self._finite_result(number / divisor * unit_ratio)",
     "        return self._finite_result(number * divisor * unit_ratio)", "raw->physical multiplies", BIRIM_TEST, False),
    ("U05", "pafta/birim.py", "        values = (1*c, 5*c, 10*c, 80*c, 60*c, 10*c,",
     "        values = (1*c, 5*c, 10, 80*c, 60*c, 10*c,", "min beam width not scaled by unit", BIRIM_TEST + KIRIS_TEST,
     True),
    # ---- transforms (pafta/donusum.py) ----
    ("D01", "pafta/donusum.py", "<= math.ldexp(1.0, bit - 52):", "<= math.ldexp(1.0, bit - 20):",
     "singular-transform test far too strict", GEZGIN_TEST, False),
    ("D02", "pafta/donusum.py", "    if ((x1 - x0 > kaynak_esik and (x1 - x0) * lx <= esik)",
     "    if ((x1 - x0 > kaynak_esik and (x1 - x0) * lx < 0.0)", "x-direction collapse not detected",
     GEZGIN_TEST, False),
    ("D03", "pafta/donusum.py", "                      math.ldexp(en_buyuk, -bit))",
     "                      0.0)", "source-space rounding noise counted as a direction (G09 bug back)",
     GEZGIN_TEST, False),
    # ---- block walker (pafta/blok_gezgini.py) ----
    ("W01", "pafta/blok_gezgini.py", "    return tekduze, ux.cross(uy).dot(uz) < 0.0, True",
     "    return tekduze, ux.cross(uy).dot(uz) > 0.0, True", "mirror flag inverted", GEZGIN_TEST, False),
    ("W02", "pafta/blok_gezgini.py", "abs(ux.dot(uy)) <= pay * lx * ly",
     "abs(ux.dot(uy)) <= 1e3 * lx * ly", "sheared matrix reported uniform", GEZGIN_TEST, False),
    ("W03", "pafta/blok_gezgini.py", "                oteleme = oteleme.rotate_deg(donme)",
     "                oteleme = oteleme.rotate_deg(-donme)", "MINSERT cell offset rotated the wrong way",
     GEZGIN_TEST, False),
    ("W04", "pafta/blok_gezgini.py", "            hm.set_row(3, (ocs.to_wcs(nokta + oteleme) - taban).xyz)",
     "            hm.set_row(3, (ocs.to_wcs(nokta + oteleme) + taban).xyz)", "base point sign flip in cells",
     GEZGIN_TEST, False),
    ("W05", "pafta/blok_gezgini.py", "            oteleme = Vec3(c * cs, r * rs)",
     "            oteleme = Vec3(r * rs, c * cs)", "rows/columns swapped in cell offset", GEZGIN_TEST, False),
    ("W06", "pafta/blok_gezgini.py", "        m = yerel if ust_matris is BIRIM else yerel @ ust_matris",
     "        m = yerel if ust_matris is BIRIM else ust_matris @ yerel", "nested matrices composed in wrong order",
     GEZGIN_TEST, False),
    ("W07", "pafta/blok_gezgini.py",
     "            if politika.gorunmezleri_atla and int(cocuk.dxf.get(\"invisible\", 0) or 0):",
     "            if False:", "invisible block child read", GEZGIN_TEST, False),
    ("W08", "pafta/blok_gezgini.py",
     "    if politika.gorunmezleri_atla and int(ref.dxf.get(\"invisible\", 0) or 0):",
     "    if False:", "invisible reference expanded", GEZGIN_TEST, False),
    ("W09", "pafta/blok_gezgini.py",
     "        if politika.gorunmezleri_atla and int(entity.dxf.get(\"invisible\", 0) or 0):",
     "        if False:", "invisible model-space entity read", GEZGIN_TEST, False),
    ("W10", "pafta/blok_gezgini.py",
     "    kaynak = getattr(entity, \"source_of_copy\", None) or entity\n    return",
     "    kaynak = entity\n    return", "source identity: copy handle reported", GEZGIN_TEST, False),
    ("W11", "pafta/blok_gezgini.py", "        if kirpilmis:\n            yield atla(\"xclip_desteklenmiyor\", lambda: {",
     "        if False:\n            yield atla(\"xclip_desteklenmiyor\", lambda: {", "clipped reference read as unclipped",
     GEZGIN_TEST, False),
    ("W12", "pafta/blok_gezgini.py", "    for sinif in (k.DISARIDA, k.COZULEMEDI, k.KISMEN):",
     "    for sinif in (k.KISMEN, k.COZULEMEDI, k.DISARIDA):", "worst clip class priority reversed",
     GEZGIN_TEST, False),
    ("W13", "pafta/blok_gezgini.py",
     "kirpmalar = (*kirpmalar, [tuple(ust_matris.transform((x, y, 0.0)).xyz[:2]) for x, y in cokgen])",
     "kirpmalar = (*kirpmalar, [(x, y) for x, y in cokgen])",
     "nested clip boundary not taken through parents' matrix", GEZGIN_TEST, False),
    ("W14", "pafta/blok_gezgini.py", "    if derinlik > politika.azami_derinlik or ad.casefold() in ad_yigini:",
     "    if derinlik > politika.azami_derinlik:", "block cycle not detected (depth limit only)",
     GEZGIN_TEST, False),
    # ---- XCLIP (pafta/kirpma.py) and its use in kolon ----
    ("C01", "pafta/kirpma.py", "        if kirpma.is_inverted_clip:\n            return COZULEMEDI, None",
     "        if False:\n            return COZULEMEDI, None", "inverted clip treated as normal", GEZGIN_TEST, False),
    ("C02", "pafta/kirpma.py", "    return ICERIDE if _icinde(((x0 + x1) / 2, (y0 + y1) / 2), cokgen) else DISARIDA",
     "    return ICERIDE if not _icinde(((x0 + x1) / 2, (y0 + y1) / 2), cokgen) else DISARIDA",
     "inside/outside inverted", GEZGIN_TEST, False),
    ("C03", "pafta/kirpma.py", "    pay = 1e-9 * buyukluk", "    pay = 0.0",
     "no clearance: touching box is certain", GEZGIN_TEST, False),
    ("C04", "pafta/kirpma.py", "and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:",
     "and x > (x2 - x1) * (y - y1) / (y2 - y1) + x1:", "ray cast to the other side", GEZGIN_TEST, False),
    ("C05", "pafta/kolon.py", "        if sinif == kirpma.ICERIDE:\n            kalan.append(aday)",
     "        if sinif != kirpma.DISARIDA:\n            kalan.append(aday)", "partially clipped column counted",
     KOLON_TEST + ["testler/test_kirpma.py"], False),
    ("C06", "pafta/kolon.py", "    if durum == kirpma.KIRPMA_YOK or not adaylar:\n        return adaylar",
     "    if True:\n        return adaylar", "XCLIP check disabled in kolon", KOLON_TEST + ["testler/test_kirpma.py"],
     False),
    ("C07", "pafta/kolon.py", "            sinif = kirpma.kutu_durumu(_daire_kutusu(shape[1]), cokgen)",
     "            sinif = kirpma.eleman_durumu(ins, noktalar) if noktalar else kirpma.COZULEMEDI",
     "circle classified by quadrant points (old bug)", KOLON_TEST + ["testler/test_kirpma.py"], False),
    # ---- invisibility (pafta/gorunmez.py) ----
    ("V01", "pafta/gorunmez.py", "        return int(entity.dxf.get(\"invisible\", 0) or 0) == 1",
     "        return int(entity.dxf.get(\"invisible\", 0) or 0) == 2", "invisible flag never recognised",
     GEZGIN_TEST, False),
    ("V02", "pafta/gorunmez.py", "                    if _gorunmez_mi(attrib):", "                    if False:",
     "invisible ATTRIB kept", GEZGIN_TEST, False),
    ("V03", "pafta/gorunmez.py", "            _ekle(kap, entity, sira)", "            _ekle(kap, entity)",
     "restored entity loses its position", GEZGIN_TEST, False),
    ("V04", "pafta/gorunmez.py", "        yerler.append((f\"BLOK:{blok.name}\", blok))", "        pass",
     "invisible entity inside block definition kept", GEZGIN_TEST, False),
    # ---- columns (pafta/kolon.py, pafta/kural.py) ----
    ("L04", "pafta/kural.py",
     "if kb.kose_sayisi == 4 and kb.tur != \"CIRCLE\" and esik_altinda(kb.kisa_kenar, ayar.kolon_min_dikdortgen):",
     "if kb.kose_sayisi == 4 and kb.tur != \"CIRCLE\" and esik_altinda(kb.kisa_kenar, ayar.kolon_min_dairesel):",
     "rectangular column checked against circular limit", KOLON_TEST + ["testler/test_perde_ve_kurallar.py"], False),
    ("L05", "pafta/kolon.py", "            if d_uc <= tol_uc:", "            if d_uc <= 10 * tol_uc:",
     "open column polyline closed across a large gap", KOLON_TEST, False),
    ("L06", "pafta/kolon.py", "    return all(any(math.dist(p, q) <= tolerance for q in b) for p in a) and all(",
     "    return all(any(math.dist(p, q) <= tolerance for q in b) for p in a) or all(",
     "duplicate block column: one-sided point match is enough", KOLON_TEST, False),
    ("L07", "pafta/kolon.py", "    tolerance = max(extent * 1e-9, 1e-9)\n    return all(",
     "    tolerance = max(extent * 1e-2, 1e-9)\n    return all(", "duplicate block column: 1 % position slack",
     KOLON_TEST, False),
    # ---- walls (pafta/perde.py; NOT the 5.994-5.999 ratio band) ----
    ("P01", "pafta/perde.py", "            if not lo_pair <= abs(offset) <= hi_pair:",
     "            if not lo_pair <= abs(offset) <= 2 * hi_pair:", "wall thickness upper limit x2", PERDE_TEST, False),
    ("P02", "pafta/perde.py", "            if abs(len_i - len_j) > abs(offset) + tol:",
     "            if abs(len_i - len_j) > 3 * abs(offset) + tol:", "face length difference 3 thicknesses",
     PERDE_TEST, False),
    ("P03", "pafta/perde.py", "            start_ok, end_ok = abs(s_a) <= tol, abs(s_b - len_i) <= tol",
     "            start_ok, end_ok = abs(s_a) <= 10 * tol, abs(s_b - len_i) <= 10 * tol",
     "face ends aligned within 10 tolerances", PERDE_TEST, False),
    ("P04", "pafta/perde.py", "            corner = abs(offset) + tol", "            corner = 3 * abs(offset) + tol",
     "L-corner overhang 3 thicknesses", PERDE_TEST, False),
    ("P05", "pafta/perde.py", "            if u_i[0] * u_j[0] + u_i[1] * u_j[1] < 0.0:",
     "            if u_i[0] * u_j[0] + u_i[1] * u_j[1] > 0.0:", "partner direction flip inverted (sec. 60)",
     PERDE_TEST, False),
    ("P06", "pafta/perde.py", "        bin_of.append(int(angle // 0.5) % 360)", "        bin_of.append(int(angle // 0.5))",
     "180.0 deg direction bin separate (sec. 60)", PERDE_TEST, False),
    ("P07", "pafta/perde.py", "            if abs(u_i[0] * u_j[1] - u_i[1] * u_j[0]) > sin_lim:",
     "            if abs(u_i[0] * u_j[1] - u_i[1] * u_j[0]) > 10 * sin_lim:", "wall face parallelism x10",
     PERDE_TEST, False),
    ("P08", "pafta/perde.py", "            ))\n        elif item.geometri_dogrulandi and esik_altinda(item.kalinlik, ayar.perde_min_kalinlik):",
     "            ))\n        elif item.geometri_dogrulandi and esik_altinda(item.uzunluk, ayar.perde_min_kalinlik):", "thickness check reads length", PERDE_TEST, False),
    # ---- label scale rule (pafta/etiket_olcek.py) ----
    ("S01", "pafta/etiket_olcek.py", "MIN_ESLESME = 5\n", "MIN_ESLESME = 4\n", "support count 5 -> 4", OLCEK_TEST,
     False),
    ("S02", "pafta/etiket_olcek.py", "_ORAN_TOLERANSI = 0.02\n", "_ORAN_TOLERANSI = 0.05\n",
     "label/shape ratio tolerance 2% -> 5%", OLCEK_TEST, False),
    ("S03", "pafta/etiket_olcek.py", "    if rakip:\n        if izl is not None:\n            izl.kaydet(\"etiket\", \"karar\", \"CELISKILI\", neden=\"IKINCI_OLCEK\",",
     "    if False:\n        if izl is not None:\n            izl.kaydet(\"etiket\", \"karar\", \"CELISKILI\", neden=\"IKINCI_OLCEK\",",
     "second supported scale ignored", OLCEK_TEST, False),
    ("S04", "pafta/etiket_olcek.py", "        (k, s, n) for s, n in digerleri if n >= MIN_ESLESME",
     "        (k, s, n) for s, n in digerleri if n > MIN_ESLESME", "rival exactly at MIN_ESLESME ignored",
     OLCEK_TEST, False),
    ("S05", "pafta/etiket_olcek.py", "    if len(kimlikler) < MIN_ESLESME:", "    if False:",
     "identity rule off (door tags count)", OLCEK_TEST, False),
    ("S06", "pafta/etiket_olcek.py", "         for s, k in konumlar.items() if len(k) >= MIN_ESLESME),",
     "         for s, k in konumlar.items() if len(k) > MIN_ESLESME),", "cross-representation rival at 5 ignored",
     OLCEK_TEST, False),
    ("S07", "pafta/etiket_olcek.py", "        if cizgi_detayi_ayikla and eslesme.cm_per_birim < olcek:",
     "        if cizgi_detayi_ayikla and eslesme.cm_per_birim > olcek:", "enlarged-detail exemption inverted",
     OLCEK_TEST, False),
    ("S08", "pafta/etiket_olcek.py", "    return en_buyuk_olasi_oran > _EN_BOY_SINIRI",
     "    return en_buyuk_olasi_oran >= _EN_BOY_SINIRI", "> vs >= at 12:1", OLCEK_TEST, False),
    ("S09", "pafta/etiket_olcek.py", "_EN_BOY_SINIRI = 12.0", "_EN_BOY_SINIRI = 20.0", "aspect limit 12 -> 20",
     OLCEK_TEST, False),
    ("S10", "pafta/etiket_olcek.py", "        if _KESIT_CM[0] <= min(a, b) and max(a, b) <= _KESIT_CM[1]:",
     "        if _KESIT_CM[0] < min(a, b) and max(a, b) < _KESIT_CM[1]:", "15/300 cm label limits exclusive",
     OLCEK_TEST, False),
    ("S11", "pafta/etiket_olcek.py", "    if not olcek_sayisi or olcek_sayisi.most_common(1)[0][1] < MIN_ESLESME:",
     "    if not olcek_sayisi or olcek_sayisi.most_common(1)[0][1] < MIN_ESLESME - 1:",
     "suggestion with 4 positions", OLCEK_TEST, False),
    # ---- result-level consistency (pafta/tutarlilik.py) ----
    ("T01", "pafta/tutarlilik.py", "    esik = BOSLUK_ARALIK_ORANI * aralik\n",
     "    esik = 0.5 * BOSLUK_ARALIK_ORANI * aralik\n",
     "groups: a bay of twice the spacing splits the plan", KUME_TEST, False),
    ("T02", "pafta/tutarlilik.py", '        elif not (abs(kisalar[j] - carpan * kisalar[i]) <= BENZERLIK_TOLERANSI * carpan * kisalar[i]\n',
     '        elif not (True or abs(kisalar[j] - carpan * kisalar[i]) <= BENZERLIK_TOLERANSI * carpan * kisalar[i]\n',
     'groups: short sides of a scaled copy not compared', KUME_TEST, False),
    ("T03", "pafta/tutarlilik.py", "    if len(ilk) != len(ikinci) or len(ilk) < EN_AZ_KUME_UYESI:",
     "    if len(ilk) != len(ikinci) or len(ilk) < 2:", "groups: two elements are enough for a relation",
     KUME_TEST, False),
    ("T04", "pafta/tutarlilik.py", '    esik = BENZERLIK_TOLERANSI * olcu\n',
     '    esik = 100.0 * BENZERLIK_TOLERANSI * olcu\n',
     'groups: layouts that differ by a tenth of their radius are copies', KUME_TEST, False),
    ("T05", "pafta/tutarlilik.py",
     "        if len(yakin) > 1 and yakin[1][0] <= ETIKET_BELIRSIZLIK_ORANI * yakin[0][0]:",
     "        if False:", "labels: a second label just as near is ignored", ETIKET_TEST, False),
    ("T06", "pafta/tutarlilik.py", "        if not geri or geri[0][1] != ei:", "        if not geri:",
     "labels: label taken although another element is nearer to it", ETIKET_TEST, False),
    ("T07", "pafta/tutarlilik.py", "        if aile[\"uyumlu\"] < ETIKET_AILE_EN_AZ:\n",
     "        if aile[\"uyumlu\"] < 0:\n", "labels: elements named without agreeing labels in the family",
     ETIKET_TEST, False),
    ("T08", "pafta/tutarlilik.py",
     "        if eleman.get(\"sinif\") is not None and perde_etiketi != perde_sinifi:", "        if False:",
     "labels: wall label compared with a column", ETIKET_TEST, False),
    ("T09", "pafta/tutarlilik.py",
     "    return abs(yazilan - cizilen) <= max(_YUVARLAMA_CM, _ORAN_TOLERANSI * cizilen)",
     "    return abs(yazilan - cizilen) <= max(20 * _YUVARLAMA_CM, _ORAN_TOLERANSI * cizilen)",
     "labels: 10 cm difference accepted", ETIKET_TEST, False),
    ("T10", "pafta/tutarlilik.py", '    ayni_olcek = abs(s - 1.0) <= OLCEK_AYNI_TOLERANSI\n',
     '    ayni_olcek = abs(s - 1.0) <= 1.5\n',
     'groups: a 2x copy reported as a repeat', KUME_TEST, False),
    ("T11", "pafta/tutarlilik.py", "        aralik = max(g.aralik(ra), g.aralik(rb))\n",
     "        aralik = min(g.aralik(ra), g.aralik(rb))\n",
     "groups: the denser side alone decides, a sparse plan beside it is shattered", KUME_TEST, False),
    ("T12", "pafta/tutarlilik.py", "                sira = max(0, math.ceil(ARALIK_CEYREGI * len(bag)) - 1)\n",
     "                sira = 0\n", "groups: typical spacing is the shortest link", KUME_TEST, False),
    ("T13", "pafta/tutarlilik.py", "    if boy - esik > hata:\n        return \"bosluk\", esik\n",
     "    if boy - esik > 0.0:\n        return \"bosluk\", esik\n",
     "groups: exact threshold decided by rounding", KUME_TEST, False),
    ("T14", "pafta/tutarlilik.py", "    if kucuk_a and kucuk_b:\n        return \"bag\", None\n", "",
     "groups: small groups refuse links with a spacing they do not have", KUME_TEST, False),
    ("T15", "pafta/tutarlilik.py", "            if g.yer[ra] + g.yer[rb] >= EN_AZ_GRUP:\n",
     "            if False:\n", "groups: links made without judgement never judged", KUME_TEST, False),
    ("T16", "pafta/tutarlilik.py", "        if boy[sira[i]] <= 2.0 * pay:\n", "        if False:\n",
     "groups: copies on the same point counted as zero spacing", KUME_TEST, False),
    ("T17", "pafta/tutarlilik.py", "        parcalar, sira_cifti = _siralari_birlestir(yerel, uz, parcalar, pay)\n",
     "        pass\n", "groups: facing rows not kept together", KUME_TEST, False),
    ("T18", "pafta/tutarlilik.py", "        if a != b:\n            kok[max(a, b)] = min(a, b)\n", "",
     "groups: repeat classes not merged", KUME_TEST, False),
    ("T19", "pafta/tutarlilik.py", "            if karar != \"bosluk\":\n                bosluklar.remove(e)\n                uygula(e, karar, esik)\n                degisti = True\n",
     "            if False:\n                pass\n", "groups: gaps not looked at again with the final groups", KUME_TEST, False),
    ("T20", "pafta/tutarlilik.py", "        if aile[\"uyumlu\"] < ETIKET_AILE_EN_AZ:\n",
     "        if aile[\"uyumlu\"] < 0.8 * aile[\"eslesen\"]:\n",
     "labels: a share of agreeing labels hides mismatches again", ETIKET_TEST, False),
    ("T21", "pafta/tutarlilik.py", "    if rakipler:\n", "    if False:\n",
     "labels: unmeasurable elements do not compete for a label", ETIKET_TEST, False),
    ("T22", "pafta/tutarlilik.py", "(\\d{1,5}[A-Z']?)(?:\\s+\\(?|\\s*\\()\\s*\"",
     "(\\d{1,5}[A-Z']?)\\s*\\(?\\s*\"", "labels: code number and first size read without a separator",
     ETIKET_TEST, False),
    ("T23", "pafta/tutarlilik.py", "        if len(en_iyi) < DESTEK_CARPAN_EN_AZ:\n            break\n", "",
     "labels: a factor of one label is a scale of the drawing", ETIKET_TEST, False),
    ("T24", "pafta/tutarlilik.py", "        kayit[\"olculemedi\"] = kayit[\"oran_uyumlu\"] and not carpan_listesi\n",
     "        kayit[\"olculemedi\"] = False\n", "labels: sizes that cannot be compared counted as mismatches",
     ETIKET_TEST, False),
    ("T25", "pafta/tutarlilik.py", "        kayit[\"bir_kenar_uyumlu\"] = any(a != b for a, b in durum)\n",
     "        kayit[\"bir_kenar_uyumlu\"] = False\n", "labels: one equal side not recorded as evidence",
     ETIKET_TEST, False),
    ("T26", "pafta/tutarlilik.py", "        kayit[\"uyumlu\"] = kayit[\"oran_uyumlu\"] and any(a and b for a, b in durum)\n",
     "        kayit[\"uyumlu\"] = kayit[\"oran_uyumlu\"]\n", "labels: same shape at any size agrees",
     ETIKET_TEST, False),
    # ---- labels inside blocks: the limit is said (pafta/etiket_olcek.py, pafta/kat.py) ----
    ("N01", "pafta/etiket_olcek.py", "            toplam += hucre * blok_adedi(ad)\n",
     "            toplam += blok_adedi(ad)\n", "block labels: array placement counted once",
     ["testler/test_blok_ici_etiket_siniri.py"], False),
    ("N02", "pafta/etiket_olcek.py", "            adet = sum(1 for _ in _etiketler(blok)) + yerlesimler(blok)\n",
     "            adet = sum(1 for _ in _etiketler(blok))\n", "block labels: nested placements not followed",
     ["testler/test_blok_ici_etiket_siniri.py"], False),
    ("N03", "pafta/kat.py", "                    if hata.blok_ici_etiket_adedi:\n", "                    if False:\n",
     "block labels: the stop does not say why labels gave no scale", ["testler/test_blok_ici_etiket_siniri.py"], False),
    ("N04", "pafta/etiket_olcek.py", "        bellek[ad] = adet\n        return adet\n\n    return yerlesimler(doc.modelspace())\n",
     "        bellek[ad] = adet\n        return adet\n\n    return sum(blok_adedi(b.name) for b in doc.blocks if not b.name.startswith('*'))\n",
     "block labels: blocks that are never placed counted", ["testler/test_blok_ici_etiket_siniri.py"], False),
    # ---- beam end on a wall outline: both relation outputs agree (pafta/kiris.py) ----
    ("R01", "pafta/kiris.py", "                liste.append(contact)\n", "                pass\n",
     "beam/wall: wall contacts not recorded", ["testler/test_kiris_tasiyici_iki_yon.py", "testler/test_dogruluk_bulgular.py", "testler/test_kiris_uc_kapsami.py"], False),
    ("R02", "pafta/kiris.py", "                if contact is None or (endpoint_name, _tasiyici_kimligi(contact)) in mevcut:\n",
     "                if contact is None:\n", "beam/wall: an outline of a shared layer listed twice", ["testler/test_kiris_tasiyici_iki_yon.py", "testler/test_dogruluk_bulgular.py", "testler/test_kiris_uc_kapsami.py"], False),
    ("R03", "pafta/kiris.py", "            if (ix1 - ix0 + 1) * (iy1 - iy0 + 1) > _KONTUR_IZGARA_HUCRE_SINIRI:\n                her_zaman.append(sira)\n                continue\n",
     "            if (ix1 - ix0 + 1) * (iy1 - iy0 + 1) > _KONTUR_IZGARA_HUCRE_SINIRI:\n                continue\n",
     "beam/wall: an outline covering many cells dropped", ["testler/test_kiris_tasiyici_iki_yon.py", "testler/test_dogruluk_bulgular.py", "testler/test_kiris_uc_kapsami.py"], False),
    ("R04", "pafta/kiris.py", "            for ix in range(ix0, ix1 + 1):\n                for iy in range(iy0, iy1 + 1):\n",
     "            for ix in range(ix0, ix0 + 1):\n                for iy in range(iy0, iy0 + 1):\n",
     "beam/wall: an outline entered in its first cell only", ["testler/test_kiris_tasiyici_iki_yon.py", "testler/test_dogruluk_bulgular.py", "testler/test_kiris_uc_kapsami.py"], False),
    ("R05", "pafta/kiris.py", "        if not inside and distance > numeric_tol:\n            return None\n",
     "        if not inside and distance > 50.0:\n            return None\n",
     "beam/wall: an end 40 units short of the face is a contact", ["testler/test_kiris_tasiyici_iki_yon.py", "testler/test_dogruluk_bulgular.py", "testler/test_kiris_uc_kapsami.py"], False),
    ("R06", "pafta/kat.py", "            rapor.kiris_adaylari, perde_sonuc.perdeler,\n",
     "            rapor.kiris_adaylari, [],\n", "beam/wall: the engine passes no walls", ["testler/test_kiris_tasiyici_iki_yon.py", "testler/test_dogruluk_bulgular.py", "testler/test_kiris_uc_kapsami.py"], False),
    ("R07", "pafta/kat.py", "            iptal_kontrol=self._iptal_kontrol_et,      # raises when the user cancelled\n",
     "            iptal_kontrol=self.iptal_kontrol,\n", "beam/wall: the cancellation answer is ignored in the wall pass",
     ["testler/test_iptal_ic_asamalar.py"], False),
    # ---- title box holding plan sections (pafta/cizim_baglam.py) ----
    ("Z01", "pafta/cizim_baglam.py", "                         or A._desteklenmeyen_destek(s_ic, e_ic) >= A.MIN_ESLESME):",
     "                         or False):", "title box: agreement outside the standard scale list ignored",
     ["testler/test_cizim_baglam.py"], False),
    ("Z02", "pafta/cizim_baglam.py", "                         or A._desteklenmeyen_destek(s_ic, e_ic) >= A.MIN_ESLESME):",
     "                         or A._desteklenmeyen_destek(s_ic, e_ic) >= 1):", "title box: one agreeing position is enough",
     ["testler/test_cizim_baglam.py"], False),
    # ---- exploded-dimension search shortcuts (pafta/olcu_ipucu.py) ----
    ("O01", "pafta/olcu_ipucu.py", "        if abs(own_n) > height * 7.0 + 1e-9 * (",
     "        if abs(own_n) > height * 3.0 + 1e-9 * (", "dimension: one-line prune tighter than the pair tests",
     OLCU_TEST, False),
    ("O02", "pafta/olcu_ipucu.py", "                    & ~(np.abs(orta_n - mid_n) > height * 1.25) & (ortusme > 0))]",
     "                    & ~(np.abs(orta_n - mid_n) > height * 0.25) & (ortusme > 0))]",
     "dimension: array baseline filter narrower than the scalar test", OLCU_TEST, False),
    ("O03", "pafta/olcu_ipucu.py",
     "        if sira % 32 == 0 and iptal_kontrol is not None and iptal_kontrol():", "        if False:",
     "dimension: cancel not polled", OLCU_TEST, False),
    ("O04", "pafta/olcu_ipucu.py", "    similar = ~(np.abs(heights - ch) > sizes * 0.5)",
     "    similar = ~(np.abs(heights - ch) > sizes * 0.05)", "dimension: axis-label peers need equal height",
     OLCU_TEST, False),
    ("O05", "pafta/olcu_ipucu.py",
     "                     & ~((span < height * 2.0) | (np.abs(d0 * fdx + d1 * fdy) > height * 4.0))",
     "                     & ~((span < height * 2.0) | (np.abs(d0 * fdx + d1 * fdy) > height * 1.0))",
     "dimension: array pair filter stricter than the scalar test", OLCU_TEST, False),
    # ---- cancellation swallowed ----
    ("X01", "pafta/bolge.py",
     "            except AnalizIptalEdildi:\n                raise\n            except Exception:\n                blok_yaprak_turleri[name] = None",
     "            except Exception:\n                blok_yaprak_turleri[name] = None",
     "region: cancel while counting block leaves swallowed", IPTAL_TEST, False),
    ("X02", "pafta/bolge.py",
     "            except AnalizIptalEdildi:\n                raise\n            except Exception:\n                discard(entity, \"insert_donusumu_desteklenmiyor\"",
     "            except Exception:\n                discard(entity, \"insert_donusumu_desteklenmiyor\"",
     "region: cancel while expanding a reference swallowed", IPTAL_TEST, False),
    ("X03", "pafta/aks.py", "        except (AnalizIptalEdildi, _GezginUyusmazligi):",
     "        except (_GezginUyusmazligi,):", "axis: cancel in nested reference becomes a warning", IPTAL_TEST, False),
    ("X04", "pafta/aks.py",
     "        except AnalizIptalEdildi:\n            raise\n        except Exception as hata:  # noqa: BLE001 - collect reads",
     "        except Exception as hata:  # noqa: BLE001 - collect reads", "axis: cancel in walker falls back silently",
     IPTAL_TEST, False),
    # ---- plan overlap of vertical elements (pafta/ortusme.py; Astra A01) ----
    ("Y01", "pafta/ortusme.py", "    esik = float(tolerans) + olcum[\"sayisal_pay\"]\n",
     "    esik = float(tolerans)\n", "overlap: no rounding allowance at the tolerance", ORTUSME_TEST, False),
    ("Y02", "pafta/ortusme.py", "    if not olcum[\"derinlik\"] - pay > esik:\n        return BELIRLENEMEDI",
     "    if not olcum[\"derinlik_ust\"] - pay > esik:\n        return BELIRLENEMEDI",
     "overlap: an upper bound of the depth taken as proof of an overlap", ORTUSME_TEST, False),
    ("Y03", "pafta/ortusme.py", "    if ic_a and ic_b:\n        return \"AYNI_KONTUR\"",
     "    if ic_a or ic_b:\n        return \"AYNI_KONTUR\"", "overlap: a nested outline reported as the same outline",
     ORTUSME_TEST, False),
    ("Y04", "pafta/ortusme.py",
     "    if olcum[\"sekil_farki\"] is not None and olcum[\"sekil_farki\"] + pay <= esik:\n        return \"KAYMIS_KOPYA\"",
     "    if False:\n        return \"KAYMIS_KOPYA\"", "overlap: a shifted copy is no longer recognised as the same section",
     ORTUSME_TEST, False),
    ("Y05", "pafta/ortusme.py",
     "        if not min(olcum[\"kalinlik_a\"], olcum[\"kalinlik_b\"]) - pay > esik:\n            return COZUNURLUK_YOK",
     "        if False:\n            return COZUNURLUK_YOK",
     "overlap: a tolerance larger than the element still reads 'contact'", ORTUSME_TEST, False),
    ("Y06", "pafta/ortusme.py", "\"en_az\": aday - ortusen + sum(alt for alt, _ust, _kesin in grup_sayimi)",
     "\"en_az\": aday - ortusen + len(gruplar)",
     "overlap: a connected group counts as one element at least (a frame around ten columns reads 'one')",
     ORTUSME_TEST, False),
    ("Y07", "pafta/ortusme.py", "            ust[max(ra, rb)] = min(ra, rb)\n", "            pass\n",
     "overlap: pairs are not joined into groups", ORTUSME_TEST, False),
    ("Y08", "pafta/ortusme.py", "        acik = [(j, diger) for j, diger in acik if diger[2] > kutu[0]]",
     "        acik = [(j, diger) for j, diger in acik if diger[2] > kutu[2]]",
     "overlap: box sweep drops boxes that are still open", ORTUSME_TEST, False),
    ("Y09", "pafta/ortusme.py", "    return (max(u0 - a0, 0.0) + max(u1 - a1, 0.0)) / 2.0 * (x1 - x0)",
     "    return max(u0 - a0, u1 - a1, 0.0) * (x1 - x0)", "overlap: trapezoid area taken as its bounding rectangle",
     ORTUSME_TEST, False),
    ("Y10", "pafta/ortusme.py", "    derinlik = max(0.0, min(2.0 * ra, 2.0 * rb, ra + rb - d))",
     "    derinlik = max(0.0, min(2.0 * ra, 2.0 * rb, 2.0 * (ra + rb - d)))", "overlap: lens depth doubled",
     ORTUSME_TEST, False),
    ("Y11", "pafta/ortusme.py",
     "    if getattr(kaynak, \"tur\", \"\") == \"LINE_PAIR\" or getattr(kaynak, \"geometri_dogrulandi\", True) is False:\n        return None",
     "    if False:\n        return None", "overlap: an unverified outline is measured as if it were verified",
     ORTUSME_TEST, False),
    ("Y12", "pafta/ortusme.py", "    if len(yayli) >= 2:\n        return yayli_bolge(yayli, sapma)",
     "    if False:\n        return yayli_bolge(yayli, sapma)", "overlap: the arcs of an outline are ignored",
     ORTUSME_TEST, False),
    ("Y13", "pafta/kolon.py", "    if ortusme_denetimi:\n        # Only bit-identical copies were dropped above.",
     "    if False:\n        # Only bit-identical copies were dropped above.",
     "overlap: the column engine is silent again about shifted copies", ORTUSME_TEST, False),
    ("Y14", "pafta/kat.py", "        rapor.bulgular.extend(ortusme_bulgulari(sonuc))\n", "        pass\n",
     "overlap: the sheet report records the overlaps but warns nobody", ORTUSME_TEST, False),
    ("Y15", "pafta/kat.py",
     "            # Columns and walls are checked together once the vertical elements are known.\n            ortusme_denetimi=False,",
     "            ortusme_denetimi=True,", "overlap: findings produced twice on the sheet path", ORTUSME_TEST, False),
    ("Y16", "pafta/kat.py", "        sonuc = dusey_ortusme_raporu(dikey_geometrileri, float(self.ayar.tol_uc),",
     "        sonuc = dusey_ortusme_raporu(dikey_geometrileri, 10.0 * float(self.ayar.tol_uc),",
     "overlap: tolerance ten times the drawing tolerance", ORTUSME_TEST, False),
    ("Y17", "pafta/ortusme.py", "    yaklasiklik = 2.0 * (a.sapma + b.sapma)\n", "    yaklasiklik = 0.0\n",
     "overlap: the chord error of an arc outline is not allowed for", ORTUSME_TEST, False),
    ("Y18", "pafta/ortusme.py", "            ust_a = yerinde if ust_a is None else min(ust_a, yerinde)",
     "            ust_a = yerinde if ust_a is None else max(ust_a, yerinde)",
     "overlap: the looser of two containment bounds is kept", ORTUSME_TEST, False),
    ("Y19", "pafta/ortusme.py", "    for aynali, cb in ((False, duz), (True, ayna)):",
     "    for aynali, cb in ((False, duz),):", "overlap: a mirrored copy is not recognised", ORTUSME_TEST, False),
    ("Y20", "pafta/ortusme.py", "        if grup[\"yalniz_ayni_kontur\"]:\n            kod = \"DIKEY_KONTUR_TEKRARI\"",
     "        if True:\n            kod = \"DIKEY_KONTUR_TEKRARI\"", "overlap: every group reported as a repeated outline",
     ORTUSME_TEST, False),
    ("Y21", "pafta/ortusme.py", "        yield mx, my\n        for a1, b1, c1 in dogrular:",
     "        for a1, b1, c1 in dogrular:", "overlap: the circle's own centre is not a candidate for the widest disc",
     ORTUSME_TEST, False),
    ("Y22", "pafta/ortusme.py", "            yield mx + adim * a1, my + adim * b1\n", "            pass\n",
     "overlap: the disc held between a circle and one line is not a candidate", ORTUSME_TEST, False),
    ("Y23", "pafta/ortusme.py",
     "        deger = max((_halka_siniri_uzakligi(p, halka_b) for p in halka_a if not _icinde(p, halka_b)), default=0.0)\n        return deger, True, deger",
     "        deger = min((_halka_siniri_uzakligi(p, halka_b) for p in halka_a if not _icinde(p, halka_b)), default=0.0)\n        return deger, True, deger",
     "overlap: nearest instead of farthest corner outside a convex outline", ORTUSME_TEST, False),
    ("Y24", "pafta/ortusme.py", "        if sinif == TEMAS:\n            temaslar.append(",
     "        if sinif == TEMAS or sinif == \"KISMI_ORTUSME\":\n            temaslar.append(",
     "overlap: partial overlaps filed as contacts", ORTUSME_TEST, False),
    ("Y25", "pafta/ortusme.py", "        alt += 1\n        kalan -= kom[i] | {i}\n", "        alt += 1\n        kalan -= {i}\n",
     "overlap count: overlapping outlines counted as certainly separate (lower bound too high)", ORTUSME_TEST, False),
    ("Y26", "pafta/ortusme.py", "    ust = acgozlu(uyeler)\n    if alt == ust:\n        return alt, ust, True",
     "    ust = acgozlu(uyeler)\n    if True:\n        return alt, ust, True",
     "overlap count: differing bounds returned as exact without the search", ORTUSME_TEST, False),
    ("Y27", "pafta/ortusme.py", "        return durum[\"en_iyi\"], durum[\"en_iyi\"], True\n    return alt, durum[\"en_iyi\"], False",
     "        return durum[\"en_iyi\"], durum[\"en_iyi\"], True\n    return durum[\"en_iyi\"], durum[\"en_iyi\"], True",
     "overlap count: a search that ran out of steps reports its best split as the exact minimum", ORTUSME_TEST, False),
    ("Y28", "pafta/ortusme.py", "        if kullanilan + 1 >= durum[\"en_iyi\"] or not durum[\"tam\"]:",
     "        if kullanilan + 2 >= durum[\"en_iyi\"] or not durum[\"tam\"]:",
     "overlap count: the search prunes one level early and misses a split one clique smaller", ORTUSME_TEST, False),
    ("Y29", "pafta/ortusme.py", "                j = max(aday, key=lambda v: (len(kom[v] & aday), -v))\n                kalan.discard(j)\n                aday &= kom[j]",
     "                j = max(aday, key=lambda v: (len(kom[v] & aday), -v))\n                kalan.discard(j)\n                aday -= {j}",
     "overlap count: a 'clique' grown without checking that its members overlap one another", ORTUSME_TEST, False),
    ("Y30", "pafta/ortusme.py", "    if all(len(kom[i]) == n - 1 for i in uyeler):\n        return 1, 1, True",
     "    if any(len(kom[i]) == n - 1 for i in uyeler):\n        return 1, 1, True",
     "overlap count: one outline overlapping all others makes the whole group one element (the frame case)",
     ORTUSME_TEST, False),
    # ---- 2026-12-15: style independence, label-free wall candidates, inventory ----
    ("K01", "pafta/kat.py", '                    "sinif": "BELIRSIZ",\n                    "rakip_hipotez": hipotez,',
     '                    "sinif": "PERDE_ADAYI",\n                    "rakip_hipotez": hipotez,',
     "label-free wall candidate reported as a decided wall", K_TEST, False),
    ("K02", "pafta/belirsiz_envanter.py", 'ekle("perde_geometrik_belirsiz_adaylari", w, _perde_geometrik_girdisi, True)',
     'ekle("perde_geometrik_belirsiz_adaylari", w, _perde_geometrik_girdisi, False)',
     "label-free wall candidates left out of the common inventory", K_TEST, False),
    ("K03", "pafta/katman_geometri.py", "if _dayanan_var(tasiyici_sekli(w), w.katman, izgara, hucre, tol)]",
     "if True]", "untouched wall-ratio rectangles (windows, furniture) become candidates", K_TEST, False),
    ("K04", "pafta/kat.py", "                gorulen = True\n        except Exception:",
     "                gorulen = False\n        except Exception:",
     "single-layer guard off: every line of the only layer becomes an axis", K_TEST, False),
    ("K05", "pafta/katman.py", '              "STUETZE", "STUETZEN",            # de, ü written as UE (common in CAD names)\n',
     "", "German column layer written with UE no longer known", K_TEST, False),
    ("K06", "pafta/katman.py",
     "or any(any(p in duvar for p in parcalar) and any(p in beton for p in parcalar)",
     "or any(any(p in duvar for p in parcalar) or any(p in beton for p in parcalar)",
     "any wall layer (WAND, MURO) taken as a reinforced-concrete wall layer", K_TEST, False),
    ("K07", "pafta/katman.py", '    if "PERDE" not in bulunan and "EKSEN" not in parcalar:\n        if (any(p in AB_PERDE_ESLESMELERI',
     '    if "PERDE" not in bulunan and "EKSEN" not in parcalar and _avrupa_profili():\n        if (any(p in AB_PERDE_ESLESMELERI',
     "wall layer words read only under the EN profile again (drawing language tied to the code)", K_TEST, False),
    ("K08", "pafta/belirsiz_envanter.py", 'g["cift_kayit"] = len(g["listeler"]) > 1',
     'g["cift_kayit"] = len(g["listeler"]) >= 1', "every undecided record flagged as a double record", K_TEST, False),
    ("K09", "pafta/kat.py", "                and not any(w.geometri_dogrulandi for w in perde_sonuc.perdeler)):",
     "                ):", "geometric wall candidates also when walls are already found (double listing)", K_TEST, False),
    ("Q01", "pafta/kat.py", "        if etiket.durum != \"ONERI\" or etiket.katman not in geo[0]:",
     "        if etiket.durum != \"ONERI\":", "beam layer from labels alone, without column-contact geometry", L_TEST, False),
    ("Q02", "pafta/kat.py", "            if geo is None:\n                return",
     "            if False:\n                return", "beam layer without the geometric observation", L_TEST, False),
    ("Q03", "pafta/kat.py", "                return bool(plan_kutulari) or ic(diger_kutulari)",
     "                return False", "wall candidates kept in sections and details", L_TEST, False),
    ("Q04", "pafta/kat.py", "        if oneri.durum != \"ONERI\":\n            return None\n        return {\"durum\": \"KIRIS_ETIKETLI_YERLESIM\"",
     "        if False:\n            return None\n        return {\"durum\": \"KIRIS_ETIKETLI_YERLESIM\"", "any labels count as formwork-plan evidence", L_TEST, False),
    ("Q05", "pafta/kat.py", "        if abs(genislik - kalinlik_cm) > pay * kalinlik_cm:",
     "        if False:", "beam hypothesis from a label of another width", L_TEST, False),
    ("Q06", "pafta/kat.py", "            ic = i in ag\n", "            ic = True\n",
     "column-beam network ignored", AG_TEST, False),
    ("Q07", "pafta/kat.py", "            if destek[i] < 2:", "            if destek[i] < 1:",
     "one supported end outweighs the detail context", AG_TEST, False),
    ("Q08", "pafta/kiris_ag.py", "EN_AZ_KUME = 3", "EN_AZ_KUME = 1",
     "a lone detail column seeds the network", AG_TEST, False),
    ("Q09", "pafta/kat.py", "            if any(n in k for n in self._AGLA_TARTILMAYAN_KANITLAR):\n                continue\n",
     "", "elevation and repeated-texture evidence outweighed by the network", AG_TEST, False),
    ("Q10", "pafta/kiris_ag.py", "                if _nokta_seg(t[0], t[1], s) <= tol or _nokta_seg(t[2], t[3], s) <= tol:",
     "                if _nokta_seg(t[0], t[1], s) <= tol and _nokta_seg(t[2], t[3], s) <= tol:",
     "network grows only through beams with both ends on it", AG_TEST, False),
    ("Q11", "pafta/kiris_ag.py", "    if len(xs) >= 3 and all(map(math.isfinite, xs + ys)):", "    if False:",
     "column contour ignored, centre square only", AG_TEST, False),
    ("Q14", "pafta/kolon.py", "        if _paralel_kiris_cifti(uclar, ayar):", "        if True:",
     "any line ending at a circle makes it a round column", ["testler/test_yuvarlak_kolon.py"], False),
    ("Q15", "pafta/kat.py", "            ek_daireler=ek_daireler,\n", "            ek_daireler=(),\n",
     "beam-supported round columns not passed to the column engine", ["testler/test_yuvarlak_kolon.py"], False),
    ("Q16", "pafta/kolon.py", "            if ayar.kiris_en_min - ayar.tol_uc <= ara <= ayar.kiris_en_max + ayar.tol_uc:",
     "            if True:", "beam-width spacing of the pair not checked", ["testler/test_yuvarlak_kolon.py"], False),
    # Mutual support at a corner without a column (kiris_ag.karsilikli_destek; Fable's hand
    # mutants of 2026-12-15, added to the list by Opus at the merge).
    ("Q17", "pafta/kiris_ag.py", "        if not any(math.hypot(a[0] - b[0], a[1] - b[1]) > tol\n",
     "        if not any(True\n", "a group on one support point (two contacts anywhere) is accepted", AG_TEST, False),
    ("Q18", "pafta/kiris_ag.py", "    if abs(yon[0] * dy - yon[1] * dx) / boy < _BIRLESIM_SINUSU:",
     "    if False:", "a beam beside a parallel one is carried by it", AG_TEST, False),
    ("Q19", "pafta/kiris_ag.py", "seg[j], min(tol, h_i + yari_genislik[j] + pay), yan_pay)",
     "seg[j], tol, yan_pay)", "beam joint at the network distance, not at the measured half-widths", AG_TEST, False),
    ("Q20", "pafta/kiris_ag.py",
     "        kuyruk.extend(k for k in ters.get(i, ()) if k in kalan and serbest(k, kalan))",
     "        kuyruk.extend(())", "removing a member does not re-test the members it carried", AG_TEST, False),
    ("Q21", "pafta/kiris_ag.py", "    kuyruk = [i for i in sorted(kalan) if serbest(i, kalan)]",
     "    kuyruk = []", "no member with a free end is ever removed", AG_TEST, False),
    ("Q22", "pafta/kiris_ag.py",
     "                    noktalar.append((min(max(x, k[0] + tol), k[2] - tol), min(max(y, k[1] + tol), k[3] - tol)))",
     "                    noktalar.append((x, y))", "support point on a column not clamped to its own box", AG_TEST, False),
    # L/T/U outlines read by their arms (kat._kollu_kesit_degerlendir; Opus 2026-12-15).
    ("Q23", "pafta/kat.py",
     "            kollu = _kollu_kesit_degerlendir(k, olcek_modeli, fiziksel_olcek_guvenli)\n",
     "            kollu = None\n", "outlines that are not exact rectangles are not measured by their arms",
     KOL_TEST, False),
    ("Q24", "pafta/kat.py",
     "                    and template_labels and kollu is not None and kollu[0] == 'KOLON'):",
     "                    and template_labels and False):",
     "an outline family's wall class overrides arms that say column", KOL_TEST, False),
    ("Q25", "pafta/perde.py", "KOLLU_PERDE_ALAN_PAYI = 0.5\n", "KOLLU_PERDE_ALAN_PAYI = 0.8\n",
     "a wall arm of three quarters of the section is not enough", KOL_TEST, False),
    ("Q26", "pafta/kat.py", "    if len(noktalar) < 4 or getattr(kolon, 'yayli_kontur', ()):",
     "    if len(noktalar) < 4:", "an outline with arcs is measured as if it were straight", KOL_TEST, False),
    ("Q27", "pafta/kolon.py",
     "    bolgeler = [b for b in _dusey_gorunus_bolgelerini_topla(msp, kaynak_doc) if not b.celiskili]\n",
     "    bolgeler = []\n", "a chain outline inside a section or an elevation becomes a candidate",
     ["testler/test_acik_parca_zinciri.py"], False),
    ("Q28", "pafta/kolon.py",
     "        icinde = any(b.icinde(x, y) for b in bolgeler for x, y in noktalar)\n",
     "        icinde = any(all(b.icinde(x, y) for x, y in noktalar[:-1]) for b in bolgeler)\n",
     "a chain outline that reaches into a section from its edge (a foundation strip) becomes a candidate",
     ["testler/test_acik_parca_zinciri.py"], False),
]


# Survivors judged after reading the code (2026-12-11, base 3035742). "ESDEGER": no input
# changes the outcome (or only a measure-zero float equality); "BIRAKILDI": a real but rare
# difference that no test pins yet, with the reason it was left.
DEGERLENDIRME = {
    "E03": "ESDEGER: limit already padded by max(16 ulp, 1e-9 limit); only width == padded float differs",
    "E05": "ESDEGER: same as E03 at the lower limit",
    "E09": "BIRAKILDI: resolve_conflicts/reciprocal caps re-check ratio >= .8; only the reciprocal-cap path differs",
    "B08": "ESDEGER: _paralel_cizgi_on_elemesi applies the same 0.85 overlap (1e-6 slack) before this test",
    "B09": "ESDEGER: the same prefilter applies the 0.25 deg parallelism",
    "B10": "ESDEGER in outcome: pairing polls cancel too (latency only); polyline-only layers never poll either way",
    "B11": "BIRAKILDI: in the constructed case later checks reject from 0.2 deg, below the limit",
    "C01": "ESDEGER: the second guard (yol.is_inverted_clip / inverted_clip) reads the same flag",
    "C04": "ESDEGER: ray-cast parity does not depend on the ray side; boundary-touching boxes are KISMEN earlier",
    "L06": "ESDEGER for rectangles (4 distinct corners each); differs only for unequal vertex counts",
    "P02": "BIRAKILDI: masked by the end-alignment test except inside a one-tolerance band",
    "P04": "BIRAKILDI: masked by the length-difference test except inside a one-tolerance band",
    "P06": "ESDEGER on the grid path ((bin_j - bin_i) % 360); differs only in the non-finite fallback pool",
    "S03": "ESDEGER in verdict: _capraz_temsil_celiskisi recounts the same rival positions (CELISKILI either way)",
    "S04": "ESDEGER in verdict: same as S03",
    "S08": "ESDEGER: equality after subtracting the ULP error bound is a measure-zero float case",
    "S11": "BIRAKILDI: the identity rule (5 identities) already stops 4 positions unless one spot has two labels",
    "X01": "BIRAKILDI: cancellation deferred to the next poll (next entity or next stage), not lost",
}


def _secim(desenler):
    dosyalar = []
    for desen in desenler:
        for yol in sorted(glob.glob(str(KOK / desen))):
            rel = os.path.relpath(yol, KOK)
            if rel not in dosyalar:
                dosyalar.append(rel)
    return dosyalar


def _kos(komut, zaman):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", SCA_DIL="en")
    try:
        r = subprocess.run(komut, cwd=KOK, env=env, capture_output=True, text=True, timeout=zaman)
    except subprocess.TimeoutExpired:
        return None, ""
    return r.returncode, (r.stdout + r.stderr)[-1500:]


def calistir(mutasyon, zaman):
    kimlik, dosya, eski, yeni, gerekce, testler, altin = mutasyon
    yol = KOK / dosya
    ozgun = yol.read_bytes()
    metin = ozgun.decode("utf-8")
    kayit = {"id": kimlik, "dosya": dosya, "gerekce": gerekce}
    if metin.count(eski) != 1:
        kayit.update(sonuc="INVALID", adet=metin.count(eski))
        return kayit
    basla = time.time()
    try:
        yol.write_text(metin.replace(eski, yeni), encoding="utf-8")
        py = sys.executable
        kod, cikti = _kos([py, "-m", "pytest", "-p", "no:cacheprovider", "-q", "-x", *_secim(testler)], zaman)
        if kod is None:
            kayit["sonuc"] = "TIMEOUT"
        elif kod != 0:
            kayit["sonuc"] = "KILLED_TEST"
            kayit["iz"] = [s for s in cikti.splitlines() if s.startswith(("FAILED", "ERROR"))][:3]
        else:
            kayit["sonuc"] = "SURVIVED"
            if altin:
                for bayrak in ("--karsilastir", "--ek"):
                    kod, cikti = _kos([py, "-m", "tools.kiris_altin_kayit", bayrak], zaman)
                    if kod is None or kod != 0:
                        kayit["sonuc"] = "KILLED_GOLDEN"
                        kayit["iz"] = [bayrak, cikti.strip().splitlines()[-1] if cikti.strip() else "timeout"]
                        break
    finally:
        yol.write_bytes(ozgun)
    kayit["sure_s"] = round(time.time() - basla, 1)
    return kayit


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--sadece", nargs="*")
    ap.add_argument("--liste", action="store_true")
    ap.add_argument("--zaman", type=float, default=240.0)
    ap.add_argument("--cikti", default=None, help="JSON file (default: stdout only)")
    a = ap.parse_args(argv)
    secili = [m for m in M if not a.sadece or m[0] in a.sadece]
    if a.liste:
        for m in secili:
            print(f"{m[0]}  {m[1]:28s} {m[4]}")
        return 0
    sonuclar = []
    for m in secili:
        k = calistir(m, a.zaman)
        if k["sonuc"] == "SURVIVED" and k["id"] in DEGERLENDIRME:
            k["degerlendirme"] = DEGERLENDIRME[k["id"]]
        sonuclar.append(k)
        not_ = f"  [{k['degerlendirme']}]" if "degerlendirme" in k else ""
        print(f"{k['id']:4s} {k['sonuc']:13s} {k.get('sure_s', 0):6.1f}s  {k['dosya']}: {k['gerekce']}{not_}",
              flush=True)
    if a.cikti:
        Path(a.cikti).write_text(json.dumps(sonuclar, ensure_ascii=False, indent=1), encoding="utf-8")
    ozet = {}
    for k in sonuclar:
        ozet[k["sonuc"]] = ozet.get(k["sonuc"], 0) + 1
    print(json.dumps(ozet))
    return 0


if __name__ == "__main__":
    sys.exit(main())
