"""Ground-truth generator, matcher and base-drawing accuracy (synthetic only).

The generator (``testler/dogruluk/uretici.py``) imports no SCA code; the
matcher criteria are fixed in ``testler/dogruluk/eslestirici.py``. A clean
synthetic plan is the drawing's own definition of the answer: every column,
wall, beam and grid axis exists where it was drawn. Engine confidence levels
and anything needing an engineer (``uretici.YORUM_GEREKTIREN``) are not
asserted. Passing here is not accuracy on real drawings.
"""
import ast
import itertools
import math
import random
from pathlib import Path
from types import SimpleNamespace

import pytest

from testler.dogruluk import eslestirici as es
from testler.dogruluk import metamorfik as mm
from testler.dogruluk import uretici as ur

KOK = Path(__file__).resolve().parents[1]


# ---------------------------------------------------------------- generator
def test_uretici_sca_kodu_icermez():
    agac = ast.parse((KOK / "testler/dogruluk/uretici.py").read_text(encoding="utf-8"))
    moduller = set()
    for n in ast.walk(agac):
        if isinstance(n, ast.Import):
            moduller |= {a.name.split(".")[0] for a in n.names}
        elif isinstance(n, ast.ImportFrom):
            moduller.add((n.module or "").split(".")[0])
    assert moduller <= {"__future__", "math", "random", "ezdxf"}, moduller


@pytest.mark.parametrize("seed", range(6))
def test_gercek_kaydi_kendi_icinde_tutarli(seed):
    plan = ur.plan_kur(seed)
    doc, truth = ur.cizim_yaz(plan, {"aci": 23.0, "oteleme": (1e5, -2e5), "ayna": seed % 2 == 1, "birim": "mm"})
    h = ur.harita(truth)
    el = {e["id"]: e for e in truth["elemanlar"]}
    ids = [e["id"] for e in truth["elemanlar"]]
    assert len(ids) == len(set(ids))
    handles = [k["handle"] for e in truth["elemanlar"] for k in e["kaynak"]]
    assert len(handles) == len(set(handles))
    for hd in handles:
        assert doc.entitydb.get(hd) is not None
    for e in truth["elemanlar"]:
        x, y = h.geri(*e["merkez"])
        assert ur.harita(truth)(x, y) == pytest.approx(e["merkez"], abs=1e-6)
        if e["tur"] in ("KOLON", "PERDE"):
            assert e["beklenen_sinif"] == ("KOLON" if e["tur"] == "KOLON" else "PERDE_ADAYI")
    # every beam end lies on the face of the support named in ``baglanti``
    for e in truth["elemanlar"]:
        if e["tur"] != "KIRIS":
            continue
        for uc, sid in zip(e["eksen"], (e["baglanti"]["bas"], e["baglanti"]["son"])):
            s = el[sid]
            ux, uy = h.geri(*uc)
            cx, cy = s["merkez_yerel_cm"]
            d = plan["destekler"][tuple(s["izgara"])]
            dx, dy = abs(ux - cx), abs(uy - cy)
            on_face = (abs(dx - d["hx"]) < 1e-6 and dy <= d["hy"] + 1e-6) or \
                      (abs(dy - d["hy"]) < 1e-6 and dx <= d["hx"] + 1e-6)
            assert on_face, (e["id"], sid, (ux, uy))


def test_yorum_gerektiren_alanlar_beyan_edilir():
    _, truth = ur.cizim_yaz(ur.plan_kur(1))
    assert set(truth["yorum_gerektiren"]) >= {"fiziksel_mesnet", "ana_plan_kirisi", "motor_guven_duzeyi"}
    assert all(e["beklenen_sinif"] is None for e in truth["elemanlar"] if e["tur"] == "KIRIS")


# ---------------------------------------------------------------- matcher
def _kaba(maliyet):
    n, m = len(maliyet), len(maliyet[0])
    best = (0, 0.0)
    for perm in itertools.permutations(range(m), min(n, m)) if n <= m else []:
        pairs = [(i, j) for i, j in zip(range(n), perm) if maliyet[i][j] != math.inf]
        key = (len(pairs), -sum(maliyet[i][j] for i, j in pairs))
        if key > (best[0], best[1]):
            best = key
    return best


@pytest.mark.parametrize("seed", range(40))
def test_macar_en_cok_eslesme_en_az_maliyet(seed):
    rng = random.Random(seed)
    n, m = rng.randint(1, 4), rng.randint(1, 5)
    if n > m:
        n, m = m, n
    M = [[(rng.uniform(0, 10) if rng.random() < 0.6 else math.inf) for _ in range(m)] for _ in range(n)]
    pairs = es.macar(M)
    assert len({i for i, _ in pairs}) == len(pairs) == len({j for _, j in pairs})
    sayi, eksi_maliyet = _kaba(M)
    assert len(pairs) == sayi
    assert sum(M[i][j] for i, j in pairs) == pytest.approx(-eksi_maliyet)


def _sahte_rapor(dikey=(), kiris=(), aks=(), birim="cm"):
    return SimpleNamespace(dikey_elemanlar=list(dikey), kiris_adaylari=list(kiris), kaynak_akslar=list(aks),
                           birim=birim)


def _kolon_tespiti(x, y, h="1", sinif="KOLON"):
    return {"merkez": (x, y), "sinif": sinif, "kisa_kenar": 40.0, "uzun_kenar": 40.0,
            "kaynak_handleleri": [h], "insert_zinciri": [], "source_contour_wcs_raw": None}


def _gercek(*kolonlar):
    return {"cizim_birimi_per_cm": 1.0, "birim": "cm", "elemanlar": [
        dict(id=f"S{i}", tur="KOLON", merkez=[x, y], kisa_cm=40, uzun_cm=40, yon_derece=None,
             kaynak=[{"handle": str(i), "zincir": []}], etiket={"kod": f"S{i}"}) for i, (x, y) in enumerate(kolonlar)]}


def test_ayni_elemanin_ikinci_tespiti_yanlis_pozitiftir():
    truth = _gercek((0, 0), (500, 0))
    r = _sahte_rapor([_kolon_tespiti(0, 0, "0"), _kolon_tespiti(0.5, 0, "0"), _kolon_tespiti(500, 0, "1")])
    m = es.degerlendir(r, truth)["metrik"]["KOLON"]
    assert (m["TP"], m["FP"], m["FN"]) == (2, 1, 0)


def test_esik_disindaki_tespit_eslesmez():
    truth = _gercek((0, 0))
    # 10 cm gate (and <= half the 40 cm side): 10.5 cm away is not the same column
    m = es.degerlendir(_sahte_rapor([_kolon_tespiti(10.5, 0, "0")]), truth)["metrik"]["KOLON"]
    assert (m["TP"], m["FP"], m["FN"]) == (0, 1, 1)
    m = es.degerlendir(_sahte_rapor([_kolon_tespiti(9.5, 0, "0")]), truth)["metrik"]["KOLON"]
    assert (m["TP"], m["FP"], m["FN"]) == (1, 0, 0)


def test_yanlis_sinif_hem_kacak_hem_yanlis_pozitif():
    truth = _gercek((0, 0))
    s = es.degerlendir(_sahte_rapor([_kolon_tespiti(0, 0, "0", sinif="PERDE_ADAYI")]), truth)
    assert s["metrik"]["KOLON"]["FN"] == 1 and s["metrik"]["PERDE"]["FP"] == 1
    s = es.degerlendir(_sahte_rapor([_kolon_tespiti(0, 0, "0", sinif="BELIRSIZ")]), truth)
    assert s["metrik"]["KOLON"]["FN"] == 1 and s["ek_fp"] == {"DIKEY_BELIRSIZ": 1}


# ---------------------------------------------------------------- base drawing
@pytest.mark.parametrize("seed", [3, 7, 11])
def test_taban_cizimde_her_eleman_dogru_yerde(seed, tmp_path):
    truth, rapor, s = mm.varyant_calistir(ur.plan_kur(seed), {}, tmp_path, "taban")
    tol = mm.tolerans_cm(truth)
    assert s["birim"] == truth["birim"]
    for tur, m in s["metrik"].items():
        assert (m["FP"], m["FN"]) == (0, 0), (tur, m)
        assert m["konum_hatasi_cm"]["en_cok"] <= tol, tur
        if m["boyut_hatasi_cm"]:
            assert m["boyut_hatasi_cm"]["en_cok"] <= tol, tur
        if m["yon_hatasi_derece"]:
            assert m["yon_hatasi_derece"]["en_cok"] <= 1e-6, tur
        assert m["kaynak_handle_eslesme_orani"] == 1.0, tur
    # labels drawn beside their own element and nowhere else
    for tur in ("KOLON", "KIRIS", "AKS"):
        assert s["metrik"][tur]["etiket_eslesme_orani"] == 1.0, tur
    assert s["metrik"]["KIRIS"]["baglanti_eslesme_orani"] == 1.0
    # class where it follows from the section ratio (far from the threshold)
    for e in truth["elemanlar"]:
        if e.get("beklenen_sinif"):
            assert s["kayit"][e["id"]]["sinif"] == e["beklenen_sinif"], e["id"]
