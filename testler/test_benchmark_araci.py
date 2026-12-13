"""Benchmark aracının kendisi doğru saymalı; aksi halde bütün doğruluk metrikleri yanıltır.

Bilinen cevaplı sentetik plan: 6 kolon, 4 kiriş. GT'ye kasıtlı olarak bir sahte
kolon (FN beklenir) eklenir ve bir kolon GT'den çıkarılır (FP beklenir).
"""
import sys
from pathlib import Path

import ezdxf
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import benchmark  # noqa: E402
from test_blok_temsil_invaryansi import _belge  # noqa: E402


def _gt_belgesi(tmp_path, eksik_kolon=None, sahte_kolon=None):
    doc = _belge(0)
    msp = doc.modelspace()
    msp.add_lwpolyline([(-100, -100), (1300, -100), (1300, 900), (-100, 900)], close=True,
                       dxfattribs={"layer": "GT_BOLGE"})
    for x in (0, 600, 1200):
        for y in (0, 800):
            if (x, y) != eksik_kolon:
                msp.add_point((x, y), dxfattribs={"layer": "GT_DIKEY"})
    if sahte_kolon:
        msp.add_point(sahte_kolon, dxfattribs={"layer": "GT_DIKEY"})
    for y in (0, 800):
        msp.add_line((20, y), (580, y), dxfattribs={"layer": "GT_KIRIS"})
        msp.add_line((620, y), (1180, y), dxfattribs={"layer": "GT_KIRIS"})
    path = tmp_path / "gt.dxf"
    doc.saveas(path)
    return path


def _args(path, referans_durumu=None):
    return type("A", (), {"gt": str(path), "birim": "cm", "kolon": ["KOLON"], "kiris": ["KIRIS"],
                          "perde": [], "aks": [], "referans_durumu": referans_durumu})()


def _katmani_sil(path, katman):
    doc = ezdxf.readfile(path)
    for e in [e for e in doc.modelspace() if e.dxf.layer == katman]:
        doc.modelspace().delete_entity(e)
    doc.saveas(path)


def _durum_dosyasi(tmp_path, durum):
    import json
    yol = tmp_path / "referans_durumu.json"
    yol.write_text(json.dumps(durum), encoding="utf-8")
    return str(yol)


def test_kusursuz_gt_ile_tam_skor(tmp_path):
    s = benchmark.calistir(_args(_gt_belgesi(tmp_path)))
    assert (s["dikey"]["TP"], s["dikey"]["FP"], s["dikey"]["FN"]) == (6, 0, 0)
    assert s["dikey"]["f1"] == pytest.approx(1.0)
    assert (s["kiris_geometrik"]["TP"], s["kiris_geometrik"]["FN"]) == (4, 0)


def test_eksik_ve_sahte_gt_fp_fn_olarak_sayilir(tmp_path):
    s = benchmark.calistir(_args(_gt_belgesi(tmp_path, eksik_kolon=(600, 0), sahte_kolon=(300, 400))))
    d = s["dikey"]
    assert (d["gt"], d["tespit"], d["TP"], d["FP"], d["FN"]) == (6, 6, 5, 1, 1)
    assert d["precision"] == pytest.approx(5 / 6) and d["recall"] == pytest.approx(5 / 6)


def test_gt_katmanlari_analize_kanit_olarak_girmez(tmp_path):
    path = _gt_belgesi(tmp_path)
    doc = ezdxf.readfile(path)
    # GT katmanına kolon gibi görünen kapalı dikdörtgen: analizde görülmemeli.
    doc.modelspace().add_lwpolyline([(300, 380), (340, 380), (340, 440), (300, 440)], close=True,
                                    dxfattribs={"layer": "GT_DIKEY"})
    doc.saveas(path)
    s = benchmark.calistir(_args(path))
    assert s["dikey"]["tespit"] == 6


def test_kiris_gt_yoksa_kesinlik_sifir_raporlanmaz(tmp_path):
    path = _gt_belgesi(tmp_path)
    doc = ezdxf.readfile(path)
    for e in [e for e in doc.modelspace() if e.dxf.layer == "GT_KIRIS"]:
        doc.modelspace().delete_entity(e)
    doc.saveas(path)
    s = benchmark.calistir(_args(path))
    assert "precision" not in s["kiris_geometrik"] and s["kiris_geometrik"]["olculmedi"]
    assert s["dikey"]["eslesen_sca_sinif_dagilimi"] == {"KOLON": 6}


def test_referans_tutarlilik_uyarilari():
    """Marks placed twice are reported; separate elements are not (docs §79)."""
    import importlib.util
    from pathlib import Path
    spec = importlib.util.spec_from_file_location("bench_tutarlilik", Path(__file__).resolve().parents[1] / "tools" / "benchmark.py")
    bench = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bench)
    dikey = [{"xy": (0.0, 0.0), "tur": "KOLON", "handle": "A"}, {"xy": (0.0, 0.5), "tur": "KOLON", "handle": "B"},
             {"xy": (400.0, 0.0), "tur": "KOLON", "handle": "C"}]
    kiris = [{"p": (0.0, 0.0), "q": (0.0, 470.0), "handle": "K1"}, {"p": (11.0, 9.0), "q": (11.0, 464.0), "handle": "K2"},
             {"p": (300.0, 0.0), "q": (300.0, 470.0), "handle": "K3"}, {"p": (0.0, 480.0), "q": (0.0, 900.0), "handle": "K4"},
             {"p": (0.0, 0.0), "q": (470.0, 0.0), "handle": "K5"}]
    u = bench.gt_tutarlilik_uyarilari(dikey, kiris, 1.0)
    assert [(x["tur"], x["handle"]) for x in u] == [("CIFT_DIKEY_ISARET", ["A", "B"]), ("CIFT_KIRIS_ISARETI", ["K1", "K2"])]
    assert bench.gt_tutarlilik_uyarilari(dikey[1:], kiris[1:], 1.0) == []


def test_referans_durumlu_metrik_onaysiz_fazlayi_dogru_saymaz():
    """Reference states: a wrong/unsettled mark leaves the GT; an owner-confirmed extra detection
    becomes a TP of a real element; an unconfirmed extra stays FP (never counted as correct)."""
    from tools.benchmark import _durumlu, _handle_parcalari
    assert _handle_parcalari("a-b") == {"A", "B"} and _handle_parcalari(["x", "Y"]) == {"X", "Y"}
    onay = [frozenset({"A", "B"})]
    s = _durumlu("k", 3, [["A", "B"], ["C", "D"], ["E"], ["F"]], {2, 3}, onay)
    assert (s["gt"], s["tespit"], s["TP"], s["FP"], s["FN"]) == (4, 4, 3, 1, 1)
    assert s["sahip_onayli_ek_eleman"] == 1 and s["degerlendirilmemis_fazla_tespit"] == [["C", "D"]]
    # a confirmation naming only part of a detection's sources is not enough
    s = _durumlu("k", 0, [["A"]], set(), onay)
    assert s["sahip_onayli_ek_eleman"] == 0


def test_kiris_hatalari_elle_hesaplanan():
    """GT beam (0,0)-(100,0) cm; detection (10,3)-(100,3) rotated by nothing: angle 0, offset 3,
    length difference 10, end distances sqrt(10^2+3^2) and 3."""
    import math
    from tools.benchmark import _kiris_hatalari
    gt = [{"p": (0.0, 0.0), "q": (100.0, 0.0)}]
    det = [{"p": (100.0, 3.0), "q": (10.0, 3.0)}]
    h = _kiris_hatalari(gt, det, [(0, 0, 3.0)], 1.0)
    assert h["aci_derece"]["en_buyuk"] == 0.0
    assert h["eksen_kaymasi_cm"]["ortanca"] == 3.0
    assert h["boy_farki_cm"]["ortanca"] == 10.0
    assert h["uc_noktasi_uzakligi_cm"]["en_buyuk"] == round(math.hypot(10, 3), 3)


def test_dikey_referansi_yoksa_olculmedi_gercek_sifir_sayilmaz(tmp_path):
    """No GT_DIKEY / GT_PERDE marks: the six detected columns are not six false positives."""
    path = _gt_belgesi(tmp_path)
    _katmani_sil(path, "GT_DIKEY")
    s = benchmark.calistir(_args(path))
    assert s["dikey"] == {"olculmedi": benchmark.OLCULMEDI_DIKEY, "tespit": 6}
    assert (s["kiris_geometrik"]["TP"], s["kiris_geometrik"]["FN"]) == (4, 0)   # beams still measured


def test_dogrulanmis_bos_referans_gt_sifirla_olculur(tmp_path):
    """A type a person verified empty is measured with gt = 0: every detection is a false positive."""
    path = _gt_belgesi(tmp_path)
    _katmani_sil(path, "GT_DIKEY")
    _katmani_sil(path, "GT_KIRIS")
    s = benchmark.calistir(_args(path, _durum_dosyasi(tmp_path, {"dogrulanmis_bos": ["dikey", "kiris"]})))
    d = s["dikey"]
    assert (d["gt"], d["tespit"], d["TP"], d["FP"], d["FN"]) == (0, 6, 0, 6, 0)
    assert (d["precision"], d["recall"], d["f1"]) == (0.0, None, 0.0)
    assert d["tanimsiz"] == {"recall": "REFERANS_ELEMANI_YOK"} and d["dogrulanmis_bos_referans"] is True
    k = s["kiris_geometrik"]
    assert (k["gt"], k["TP"], k["FP"], k["FN"]) == (0, 0, 4, 0) and k["f1"] == 0.0
    assert s["referans_durumu"]["dogrulanmis_bos"] == ["dikey", "kiris"]
    assert s["dikey_durumlu"]["FP"] == 6


@pytest.mark.parametrize("durum", [{"dogrulanmis_bos": ["dikey"]}, {"dogrulanmis_bos": ["kiris"]},
                                   {"dogrulanmis_bos": ["kolon"]}, {"dogrulanmis_bos": "dikey"}])
def test_dogrulanmis_bos_celiskili_ya_da_gecersizse_olcum_durur(tmp_path, durum):
    """Verified empty while marks of that type exist, or an unknown type: refused, not guessed."""
    path = _gt_belgesi(tmp_path)
    with pytest.raises(SystemExit) as e:
        benchmark.calistir(_args(path, _durum_dosyasi(tmp_path, durum)))
    assert e.value.kod == ("REFERANS_DURUMU_CELISKILI" if durum["dogrulanmis_bos"] in (["dikey"], ["kiris"])
                           else "REFERANS_DURUMU_HATALI")


def test_butun_isaretler_beklemedeyse_durumlu_olculmedi(tmp_path):
    """All vertical marks unsettled: the raw figure stays, the state-applied one is not a real zero."""
    path = _gt_belgesi(tmp_path)
    handles = [e.dxf.handle for e in ezdxf.readfile(path).modelspace() if e.dxf.layer == "GT_DIKEY"]
    s = benchmark.calistir(_args(path, _durum_dosyasi(
        tmp_path, {"inceleme_bekliyor": {h: "bekliyor" for h in handles}})))
    assert (s["dikey"]["TP"], s["dikey"]["FP"]) == (6, 0)
    assert s["dikey_durumlu"] == {"olculmedi": benchmark.OLCULMEDI_DURUMLU, "tespit": 6}
    assert s["kiris_geometrik_durumlu"]["TP"] == 4


# --- Matching protocol 2: maximum cardinality, then minimum cost, order-independent (Codex B3) ---

def _tum_eslesmeler(n, m, uygun):
    """Every one-to-one set of admissible pairs (brute force); uygun: {(i, j): cost}."""
    sonuc = []

    def gez(i, kullanilan, secilen):
        if i == n:
            sonuc.append(list(secilen))
            return
        gez(i + 1, kullanilan, secilen)                       # GT i unmatched
        for j in range(m):
            if (i, j) in uygun and j not in kullanilan:
                secilen.append((i, j))
                gez(i + 1, kullanilan | {j}, secilen)
                secilen.pop()

    gez(0, frozenset(), [])
    return sonuc


def _kaba_optimum(gt, det, esle):
    """(maximum cardinality, minimum total cost at that cardinality) by enumeration; admissibility
    is taken pair by pair from the tool itself (its geometry is not under test here)."""
    uygun = {}
    for i, g in enumerate(gt):
        for j, d in enumerate(det):
            tek = esle([g], [d], 1.0)
            if tek:
                uygun[(i, j)] = tek[0][2]
    en_iyi = (0, 0.0)
    for secim in _tum_eslesmeler(len(gt), len(det), uygun):
        aday = (len(secim), sum(uygun[c] for c in secim))
        if aday[0] > en_iyi[0] or (aday[0] == en_iyi[0] and aday[1] < en_iyi[1]):
            en_iyi = aday
    return en_iyi, uygun


def _kimlikli(eslesme, gt, det):
    return sorted((benchmark._kanonik_anahtar(gt[i]), benchmark._kanonik_anahtar(det[j])) for i, j, _ in eslesme)


@pytest.mark.parametrize("gt_x", [(0, 20), (20, 0)])
@pytest.mark.parametrize("det_x", [(10, -12), (-12, 10)])
def test_codex_karsi_ornegi_dikey_her_sirada_iki_tp(gt_x, det_x):
    """Codex olcut.py: marks x = 0, 20; detections x = 10, -12; radius 15 cm. Protocol 1 found 1 TP
    in one order (0-10 taken first blocks 20); the optimum is 2 (0 with -12, 20 with 10)."""
    gt = [{"xy": (float(x), 0.0)} for x in gt_x]
    det = [{"merkez": (float(x), 0.0)} for x in det_x]
    m = benchmark._dikey_eslestir(gt, det, 1)
    assert sorted((gt[i]["xy"][0], det[j]["merkez"][0], c) for i, j, c in m) == [(0.0, -12.0, 12.0), (20.0, 10.0, 10.0)]
    s = benchmark._metrik(len(gt), len(det), len(m))
    assert (s["TP"], s["FP"], s["FN"], s["f1"]) == (2, 0, 0, 1.0)


@pytest.mark.parametrize("gt_y", [(0, 20), (20, 0)])
@pytest.mark.parametrize("det_y", [(10, -12), (-12, 10)])
def test_codex_karsi_ornegi_kiris_her_sirada_iki_tp(gt_y, det_y):
    """The same counter-example for beams: parallel lines, offsets 10 / 10 / 12, 32 > 30 cm not admissible."""
    gt = [{"p": (0.0, float(y)), "q": (500.0, float(y)), "handle": f"G{y}"} for y in gt_y]
    det = [{"p": (0.0, float(y)), "q": (500.0, float(y)), "genislik": None, "handle": f"D{y}"} for y in det_y]
    m = benchmark._kiris_eslestir(gt, det, 1)
    assert sorted((gt[i]["handle"], det[j]["handle"], c) for i, j, c in m) == [("G0", "D-12", 12.0), ("G20", "D10", 10.0)]
    s = benchmark._metrik(len(gt), len(det), len(m))
    assert (s["TP"], s["FP"], s["FN"], s["f1"]) == (2, 0, 0, 1.0)


def _rastgele_dikey(rnd):
    n, m = rnd.randint(1, 5), rnd.randint(1, 5)
    noktalar = rnd.sample([(x, y) for x in range(0, 31, 3) for y in range(0, 31, 3)], n + m)
    gt = [{"xy": (float(x), float(y)), "tur": "KOLON", "handle": None} for x, y in noktalar[:n]]
    det = []
    for x, y in noktalar[n:]:
        d = {"merkez": (float(x), float(y)), "kisa_kenar": float(rnd.choice((0, 10, 40))), "sinif": "KOLON"}
        if rnd.random() < 0.3:                                    # some detections carry a contour
            a = rnd.choice((4, 9, 16))
            d["source_contour_wcs_raw"] = [(x - a, y - a), (x + a, y - a), (x + a, y + a), (x - a, y + a)]
        det.append(d)
    return gt, det


def _rastgele_kiris(rnd):
    n, m = rnd.randint(1, 5), rnd.randint(1, 5)

    def cizgi(k, onek):
        y = float(rnd.choice(range(0, 61, 4)))
        x0 = float(rnd.choice((0, 50, 100)))
        boy = float(rnd.choice((200, 300, 400)))
        if rnd.random() < 0.2:                                    # some lines vertical: never admissible with horizontal
            return {"p": (y, x0), "q": (y, x0 + boy), "handle": f"{onek}{k}"}
        return {"p": (x0, y), "q": (x0 + boy, y), "handle": f"{onek}{k}"}

    return [cizgi(k, "G") for k in range(n)], [{**cizgi(k, "D"), "genislik": None} for k in range(m)]


def _benzersiz(ogeler):
    anahtarlar = [benchmark._kanonik_anahtar(e) for e in ogeler]
    return len(set(anahtarlar)) == len(anahtarlar)


@pytest.mark.parametrize("tur", ["dikey", "kiris"])
def test_eslestirme_kaba_kuvvetle_ayni_optimum_ve_sira_bagimsiz(tur):
    """Random small instances (up to 5 x 5): same maximum cardinality and minimum total cost as the
    enumeration of every one-to-one assignment, and the identical match set (by canonical identity)
    under permutations of both lists (all of them up to 4 x 4)."""
    import itertools
    import random
    esle = benchmark._dikey_eslestir if tur == "dikey" else benchmark._kiris_eslestir
    uret = _rastgele_dikey if tur == "dikey" else _rastgele_kiris
    sinanan = ciftli = 0
    for tohum in range(160):
        rnd = random.Random(tohum)
        gt, det = uret(rnd)
        if not (_benzersiz(gt) and _benzersiz(det)):
            continue
        (en_cok, en_ucuz), uygun = _kaba_optimum(gt, det, esle)
        m = esle(gt, det, 1.0)
        assert len(m) == en_cok, tohum
        assert sum(c for *_, c in m) == pytest.approx(en_ucuz, abs=1e-9), tohum
        assert len({i for i, *_ in m}) == len(m) == len({j for _, j, _ in m})
        assert all((i, j) in uygun and uygun[(i, j)] == c for i, j, c in m)
        beklenen = _kimlikli(m, gt, det)
        if len(gt) <= 4 and len(det) <= 4:
            permutasyonlar = itertools.product(itertools.permutations(range(len(gt))),
                                               itertools.permutations(range(len(det))))
        else:
            permutasyonlar = [([*rnd.sample(range(len(gt)), len(gt))], [*rnd.sample(range(len(det)), len(det))])
                              for _ in range(60)]
        for pg, pd in permutasyonlar:
            gt2, det2 = [gt[k] for k in pg], [det[k] for k in pd]
            assert _kimlikli(esle(gt2, det2, 1.0), gt2, det2) == beklenen, tohum
        sinanan += 1
        ciftli += len(uygun) > len(m)                             # instances where a choice had to be made
    assert sinanan >= 120 and ciftli >= 40


def test_buyuk_bilesen_dogrudaki_siralama_optimumuna_esit():
    """One 40 x 40 component (every pair admissible) on a line: the cheapest perfect matching for
    |x - y| costs pairs the sorted lists in order (a known closed-form optimum)."""
    import random
    rnd = random.Random(7)
    gt = [{"xy": (rnd.uniform(0, 10), 0.0), "handle": f"G{k}"} for k in range(40)]
    det = [{"merkez": (rnd.uniform(0, 10), 0.0)} for _ in range(40)]
    m = benchmark._dikey_eslestir(gt, det, 1.0)
    beklenen = sum(abs(a - b) for a, b in zip(sorted(g["xy"][0] for g in gt), sorted(d["merkez"][0] for d in det)))
    assert len(m) == 40 and sum(c for *_, c in m) == pytest.approx(beklenen, abs=1e-9)


def test_sonuc_eslestirme_protokolunu_tasir(tmp_path):
    s = benchmark.calistir(_args(_gt_belgesi(tmp_path)))
    assert s["eslestirme_protokolu"] == benchmark.ESLESTIRME_PROTOKOLU == 2


def test_json_ciktisi_var_olan_dosyanin_uzerine_yazmaz(tmp_path, monkeypatch, capsys):
    """Review of B5: tools/benchmark.py --json overwrote an earlier result without a word. An
    existing file is refused before anything is measured; a new file is created exclusively."""
    import json
    gt = _gt_belgesi(tmp_path)
    arg = [str(gt), "--birim", "cm", "--kolon", "KOLON", "--kiris", "KIRIS", "--json"]
    onceki = tmp_path / "onceki_sonuc.json"
    onceki.write_text('{"ESKI_DEGERLI_SONUC": 1}', encoding="utf-8")
    gercek = benchmark.calistir

    def olcme(args):
        raise AssertionError("var olan --json dosyasında ölçüm başlamamalı")

    monkeypatch.setattr(benchmark, "calistir", olcme)
    with pytest.raises(SystemExit) as e:
        benchmark.main(arg + [str(onceki)])
    assert "zaten var" in str(e.value) and str(tmp_path) not in str(e.value)
    assert onceki.read_text(encoding="utf-8") == '{"ESKI_DEGERLI_SONUC": 1}'
    monkeypatch.setattr(benchmark, "calistir", gercek)
    yeni = tmp_path / "yeni_sonuc.json"
    benchmark.main(arg + [str(yeni)])
    assert json.loads(yeni.read_text(encoding="utf-8"))["dikey"]["TP"] == 6
    assert "GT=   6" in capsys.readouterr().out


def test_bes_bes_orneginde_butun_permutasyonlar_ayni_eslesme():
    """Dense 5 x 5 instances with equal costs: all 120 x 120 orders of both lists give one match set."""
    import itertools
    gt = [{"xy": (float(x), 0.0), "tur": "KOLON", "handle": None} for x in (0, 6, 12, 18, 24)]
    det = [{"merkez": (float(x), float(y))} for x, y in ((3, 4), (3, -4), (9, 0), (15, 3), (27, 0))]
    gt_b = [{"p": (0.0, float(y)), "q": (400.0, float(y)), "handle": f"G{y}"} for y in (0, 10, 20, 30, 40)]
    det_b = [{"p": (0.0, float(y)), "q": (400.0, float(y)), "genislik": None, "handle": f"D{y}"}
             for y in (-25, 5, 15, 25, 70)]
    for esle, a, b in ((benchmark._dikey_eslestir, gt, det), (benchmark._kiris_eslestir, gt_b, det_b)):
        (en_cok, en_ucuz), uygun = _kaba_optimum(a, b, esle)
        assert len(uygun) >= 10
        beklenen = None
        for pg in itertools.permutations(range(5)):
            for pd in itertools.permutations(range(5)):
                a2, b2 = [a[k] for k in pg], [b[k] for k in pd]
                m = esle(a2, b2, 1.0)
                if beklenen is None:
                    assert len(m) == en_cok and sum(c for *_, c in m) == pytest.approx(en_ucuz, abs=1e-9)
                    beklenen = _kimlikli(m, a2, b2)
                assert _kimlikli(m, a2, b2) == beklenen


def test_gecici_kopya_ve_dwg_donusumu_her_cikista_silinir(tmp_path, monkeypatch):
    """Codex B1 (f): the GT-free copy of the private drawing (sca-bench-*) and the DWG conversion
    were left behind on every run; now removed on success, on a refusal and on an engine error."""
    import shutil
    import tempfile
    import pafta.dwg_okuyucu
    import pafta.kat
    gecici = tmp_path / "gecici"
    gecici.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(gecici))
    path = _gt_belgesi(tmp_path)
    assert benchmark.calistir(_args(path))["dikey"]["TP"] == 6                        # success
    args = _args(path)
    args.etiket_olcegi, args.birim = True, None
    with pytest.raises(SystemExit) as e:                                               # refusal after the copy
        benchmark.calistir(args)
    assert e.value.kod == "ETIKET_OLCEGI_YOK" and "Etiket ölçeği önerisi yok" in str(e.value)
    sahipler = []

    def donustur(kaynak):                                                              # stands in for ACadSharp
        sahip = tempfile.TemporaryDirectory(prefix="pafta-acadsharp-")
        hedef = Path(sahip.name) / "converted.dxf"
        shutil.copyfile(path, hedef)
        sahipler.append(Path(sahip.name))
        return sahip, hedef, {}

    monkeypatch.setattr(pafta.dwg_okuyucu, "acadsharp_dxf_hazirla", donustur)
    dwg = tmp_path / "pafta.dwg"
    dwg.write_bytes(b"dwg")
    assert benchmark.calistir(_args(dwg))["dikey"]["TP"] == 6                         # DWG success

    def bozuk(*a, **k):
        raise RuntimeError("motor hatası")

    monkeypatch.setattr(pafta.kat.KatPaftasi, "__init__", bozuk)
    for girdi in (path, dwg):                                                          # engine error after the copy
        with pytest.raises(RuntimeError):
            benchmark.calistir(_args(girdi))
    assert len(sahipler) == 2 and not any(p.exists() for p in sahipler)
    assert sorted(p.name for p in gecici.iterdir()) == []


@pytest.mark.parametrize("bolge_sayisi", [0, 2])
def test_bolge_reddi_kodlu_systemexit(tmp_path, bolge_sayisi):
    path = _gt_belgesi(tmp_path)
    doc = ezdxf.readfile(path)
    if bolge_sayisi == 0:
        for e in [e for e in doc.modelspace() if e.dxf.layer == "GT_BOLGE"]:
            doc.modelspace().delete_entity(e)
    else:
        doc.modelspace().add_lwpolyline([(0, 0), (10, 0), (10, 10), (0, 10)], close=True, dxfattribs={"layer": "GT_BOLGE"})
    doc.saveas(path)
    with pytest.raises(SystemExit) as e:
        benchmark.calistir(_args(path))
    assert e.value.kod == "GT_BOLGE_SAYISI" and f"bulunan: {bolge_sayisi}" in str(e.value)
    assert isinstance(e.value, benchmark.OlcumReddi)


@pytest.mark.parametrize("icerik", ["{bozuk json", "[\"dikey\"]", "\"metin\""])
def test_okunamayan_referans_durumu_kodlu_red(tmp_path, icerik):
    path = _gt_belgesi(tmp_path)
    durum = tmp_path / "durum.json"
    durum.write_text(icerik, encoding="utf-8")
    with pytest.raises(SystemExit) as e:
        benchmark.calistir(_args(path, str(durum)))
    assert e.value.kod == "REFERANS_DURUMU_HATALI"


@pytest.mark.parametrize("durum", [
    {"referans_hatasi": {"OZEL_R4QX gerekçe anahtarı": "x"}},
    {"inceleme_bekliyor": {"2F ": "boşluklu handle hiçbir işaretle eşleşmezdi"}},
    {"dogrulanmis_ek": {"OZEL_R4QX serbest": "y"}},
    {"dogrulanmis_ek": {"1A-": "boş parça"}},
    {"referans_hatasi": {"12345678901234567": "17 onaltılık hane"}},
    {"referans_hatasi": ["2F"]},
    {"dogrulanmis_ek": "1A"},
])
def test_referans_durumu_anahtari_handle_degilse_kodlu_red(tmp_path, durum):
    """Review of B1 (d): the keys of the reference states reached the anonymous record as written,
    free text included. A key that is not a drawing handle (or a state that is not a JSON object)
    now refuses the measurement with a code; the message does not repeat the key."""
    path = _gt_belgesi(tmp_path)
    with pytest.raises(SystemExit) as e:
        benchmark.calistir(_args(path, _durum_dosyasi(tmp_path, durum)))
    assert e.value.kod == "REFERANS_DURUMU_HATALI" and "R4QX" not in str(e.value)


def test_referans_durumu_handle_bicimleri_kabul_edilir(tmp_path):
    path = _gt_belgesi(tmp_path)
    durum = {"_kaynak": "serbest açıklama: okunmaz, yazılmaz", "referans_hatasi": {"ffff": "x"},
             "inceleme_bekliyor": {"1a2B": "x"}, "dogrulanmis_ek": {"1A-2B": "x", "3C,4D": "y", "5E": "z"}}
    s = benchmark.calistir(_args(path, _durum_dosyasi(tmp_path, durum)))
    assert (s["dikey"]["TP"], s["dikey_durumlu"]["TP"]) == (6, 6)
