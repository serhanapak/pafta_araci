"""Minimal reproducers of failures found by the synthetic ground-truth runs.

Each drawing here is the smallest one found that still shows the failure.
The expectation is geometric and determined by construction (a WCS field
equals the WCS geometry; a beam whose axis ends on a wall face touches that
wall; two different INSERT placements are two sources). No engineering
judgement is asserted. Known failures are strict ``xfail`` on
``AssertionError``: when the engine is fixed the marker breaks and must be
removed. Resolved cases run as ordinary regression tests.

Found by ``testler/test_dogruluk_metamorfik.py`` /
``tools/sentetik_dogruluk.py`` (synthetic evidence only).
"""
import math

import ezdxf
import pytest

from testler.dogruluk.kosu import ciz_ve_analiz

xfail = pytest.mark.xfail(strict=True, raises=AssertionError)


def _belge():
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 5
    for ad in ("KOLON", "KIRIS", "PERDE"):
        doc.layers.add(ad)
    return doc


def _dikdortgen(kap, x0, y0, x1, y1, katman, tur="lwpoly"):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    if tur == "lwpoly":
        return [kap.add_lwpolyline(pts, close=True, dxfattribs={"layer": katman}).dxf.handle]
    if tur == "polyline":
        return [kap.add_polyline2d(pts, close=True, dxfattribs={"layer": katman}).dxf.handle]
    return [kap.add_line(pts[i], pts[(i + 1) % 4], dxfattribs={"layer": katman}).dxf.handle for i in range(4)]


def _kiris(kap, p, q, w=30.0):
    """Two LINE faces of a beam whose axis runs p -> q (axis-parallel only)."""
    if p[1] == q[1]:
        a = kap.add_line((p[0], p[1] - w / 2), (q[0], q[1] - w / 2), dxfattribs={"layer": "KIRIS"})
        b = kap.add_line((p[0], p[1] + w / 2), (q[0], q[1] + w / 2), dxfattribs={"layer": "KIRIS"})
    else:
        a = kap.add_line((p[0] - w / 2, p[1]), (q[0] - w / 2, q[1]), dxfattribs={"layer": "KIRIS"})
        b = kap.add_line((p[0] + w / 2, p[1]), (q[0] + w / 2, q[1]), dxfattribs={"layer": "KIRIS"})
    return {a.dxf.handle, b.dxf.handle}


def _analiz(doc, tmp_path, ad="m"):
    return ciz_ve_analiz(doc, ad, tmp_path, birim_zorla="cm")


def _perde(rapor):
    walls = [x for x in rapor.dikey_elemanlar if x["sinif"] == "PERDE_ADAYI"]
    assert len(walls) == 1, [x["sinif"] for x in rapor.dikey_elemanlar]
    return walls[0]


def _kiris_adayi(rapor, handles):
    for a in rapor.kiris_adaylari:
        if set(map(str, a["kaynak_handle"])) == handles:
            return a
    raise AssertionError(f"no beam candidate with sources {sorted(handles)}")


# ------------------------------------------------------------------ B1
def _blokta_perde(tmp_path):
    """Column at the origin, a beam up to a second column, a beam right to a
    25x250 wall drawn in a block and placed by INSERT at (600, 0)."""
    doc = _belge()
    msp = doc.modelspace()
    _dikdortgen(msp, -20, -20, 20, 20, "KOLON")
    _dikdortgen(msp, -20, 480, 20, 520, "KOLON")
    blk = doc.blocks.new("W")
    _dikdortgen(blk, -12.5, -125, 12.5, 125, "PERDE")
    msp.add_blockref("W", (600, 0), dxfattribs={"layer": "PERDE"})
    yatay = _kiris(msp, (20, 0), (587.5, 0))
    dusey = _kiris(msp, (0, 20), (0, 480))
    return _analiz(doc, tmp_path), yatay, dusey


def test_insert_ile_yerlesen_perdenin_konturu_wcs(tmp_path):
    """``source_contour_wcs_raw`` of a wall placed by INSERT holds block-local
    coordinates (centred on 0,0) while ``merkez`` is in WCS.
    First stage seen: the wall record built for INSERT-derived walls in
    pafta/kat.py (record without ``geometri_turu`` / ``tasiyici`` keys)."""
    rapor, _, _ = _blokta_perde(tmp_path)
    wall = _perde(rapor)
    assert math.hypot(wall["merkez"][0] - 600, wall["merkez"][1]) < 1e-6
    xs = [p[0] for p in wall["source_contour_wcs_raw"]]
    ys = [p[1] for p in wall["source_contour_wcs_raw"]]
    assert (min(xs), max(xs), min(ys), max(ys)) == pytest.approx((587.5, 612.5, -125, 125), abs=1e-6)


def test_insert_ile_yerlesen_perdenin_kiris_iliskisi(tmp_path):
    """The INSERT-placed wall lists the vertical beam at x = 0, which is
    600 cm away from it (its local outline around 0,0 contains that beam's
    axis end), and must list the horizontal beam whose axis ends on its face."""
    rapor, yatay, dusey = _blokta_perde(tmp_path)
    wall = _perde(rapor)
    listed = [set(map(str, b["kaynak_handleleri"])) for b in wall.get("tasiyici_baglanti_kanitlari", [])]
    assert dusey not in listed
    assert yatay in listed


def test_modelspace_perdesinin_konturu_ve_iliskisi_dogru(tmp_path):
    """Control: the same wall drawn directly in modelspace is right."""
    doc = _belge()
    msp = doc.modelspace()
    _dikdortgen(msp, -20, -20, 20, 20, "KOLON")
    _dikdortgen(msp, -20, 480, 20, 520, "KOLON")
    _dikdortgen(msp, 587.5, -125, 612.5, 125, "PERDE")
    yatay = _kiris(msp, (20, 0), (587.5, 0))
    dusey = _kiris(msp, (0, 20), (0, 480))
    wall = _perde(_analiz(doc, tmp_path))
    xs = [p[0] for p in wall["source_contour_wcs_raw"]]
    assert (min(xs), max(xs)) == pytest.approx((587.5, 612.5), abs=1e-6)
    listed = [set(map(str, b["kaynak_handleleri"])) for b in wall["tasiyici_baglanti_kanitlari"]]
    assert yatay in listed and dusey not in listed


# ------------------------------------------------------------------ B2
def _tek_perde(tmp_path, tur, notlu=False):
    doc = _belge()
    msp = doc.modelspace()
    _dikdortgen(msp, -20, -20, 20, 20, "KOLON")
    hs = _dikdortgen(msp, 587.5, -125, 612.5, 125, "PERDE", tur)
    yatay = _kiris(msp, (20, 0), (587.5, 0))
    if notlu:
        msp.add_text("25/250", height=10, dxfattribs={"layer": "PERDE", "insert": (617.5, 130)})
    return _analiz(doc, tmp_path, f"{tur}{int(notlu)}"), hs, yatay


def test_kapali_2b_polyline_perde_bulunur(tmp_path):
    """A 25x250 wall drawn as a closed 2D POLYLINE on the wall layer is not
    found at all (no wall record, no finding); the same rectangle as a closed
    LWPOLYLINE is. First stage: pafta/perde.py reads LWPOLYLINE / HATCH / LINE
    only (the column engine does read POLYLINE)."""
    rapor, _, _ = _tek_perde(tmp_path, "polyline")
    wall = _perde(rapor)
    assert math.hypot(wall["merkez"][0] - 600, wall["merkez"][1]) < 1e-6


def test_kapali_lwpolyline_perde_bulunur(tmp_path):
    rapor, _, _ = _tek_perde(tmp_path, "lwpoly")
    wall = _perde(rapor)
    assert math.hypot(wall["merkez"][0] - 600, wall["merkez"][1]) < 1e-6
    assert (wall["kisa_kenar"], wall["uzun_kenar"]) == pytest.approx((25, 250))
    assert [x["sinif"] for x in rapor.dikey_elemanlar].count("BELIRSIZ") == 0


def test_dort_cizgili_kapali_perde_lwpolyline_ile_ayni(tmp_path):
    """The same closed 25x250 rectangle drawn as four LINEs on the wall layer
    is not closed into one outline: the report holds four ``BELIRSIZ``
    single-line records and no wall (columns drawn this way ARE closed:
    ``LINE_LOOP``). First stage: the wall engine's LINE handling in
    pafta/perde.py (single boundary lines / open pairs only)."""
    rapor, _, _ = _tek_perde(tmp_path, "cizgi4")
    wall = _perde(rapor)
    assert (wall["kisa_kenar"], wall["uzun_kenar"]) == pytest.approx((25, 250))
    assert [x["sinif"] for x in rapor.dikey_elemanlar].count("BELIRSIZ") == 0


def test_dort_cizgili_perdenin_tum_kaynaklari_raporlanir(tmp_path):
    """With a size note "25/250" the four-LINE wall is found as an open pair:
    the wall record names one LINE (no ``kaynak_handleleri``) and the two
    short sides stay as two ``BELIRSIZ`` single-line records."""
    rapor, hs, _ = _tek_perde(tmp_path, "cizgi4", notlu=True)
    wall = _perde(rapor)
    assert set(wall.get("kaynak_handleleri") or [wall["kaynak_handle"]]) == set(hs)
    assert [x["sinif"] for x in rapor.dikey_elemanlar].count("BELIRSIZ") == 0


# ------------------------------------------------------------------ B3
def test_kiris_ucu_perde_yuzunde_iki_ciktida_ayni(tmp_path):
    """Consistency of the engine's two relation outputs: the wall lists the
    beam in ``tasiyici_baglanti_kanitlari`` (beam axis touches its outline)
    and the beam lists the wall end. The column-role list
    ``uc_destegi.kontur_temas_adaylari`` keeps its scope; the wall end is in
    the separate field ``perde_kontur_temas_adaylari`` (roadmap X3 option b,
    Astra A04). Was a strict xfail while the beam side had no wall field."""
    rapor, hs, yatay = _tek_perde(tmp_path, "lwpoly")
    wall = _perde(rapor)
    listed = [set(map(str, b["kaynak_handleleri"])) for b in wall["tasiyici_baglanti_kanitlari"]]
    assert yatay in listed
    uc = _kiris_adayi(rapor, yatay)["kanitlar"]["uc_destegi"]
    carriers = {h for t in uc["perde_kontur_temas_adaylari"] for h in t.get("carrier_source_handles", [])}
    assert set(hs) <= carriers
    assert not set(hs) & {h for t in uc["kontur_temas_adaylari"] for h in t["carrier_source_handles"]}


# ------------------------------------------------------------------ B4
def test_ic_ice_blok_zinciri_tam(tmp_path):
    """A column inside block IC, placed in block DIS, placed in modelspace:
    ``insert_zinciri`` holds only the modelspace INSERT, not the inner one."""
    doc = _belge()
    ic = doc.blocks.new("IC")
    _dikdortgen(ic, -20, -20, 20, 20, "KOLON")
    _dikdortgen(ic, 580, -20, 620, 20, "KOLON")
    _kiris(ic, (20, 0), (580, 0))
    dis = doc.blocks.new("DIS")
    ic_ref = dis.add_blockref("IC", (0, 0))
    dis_ref = doc.modelspace().add_blockref("DIS", (100, 50))
    rapor = _analiz(doc, tmp_path)
    assert len(rapor.dikey_elemanlar) == 2
    for x in rapor.dikey_elemanlar:
        assert list(x["insert_zinciri"]) == [dis_ref.dxf.handle, ic_ref.dxf.handle]


# ------------------------------------------------------------------ B5
def test_blok_kolonlu_kiris_uclari_ayirt_edilir(tmp_path):
    """Two INSERTs of one column block and a beam between them: both beam-end
    contact records name the same block-definition child handle and nothing
    else, so the report cannot tell which column each end meets."""
    doc = _belge()
    blk = doc.blocks.new("C40")
    _dikdortgen(blk, -20, -20, 20, 20, "KOLON")
    msp = doc.modelspace()
    sol = msp.add_blockref("C40", (0, 0), dxfattribs={"layer": "KOLON"})
    sag = msp.add_blockref("C40", (600, 0), dxfattribs={"layer": "KOLON"})
    yatay = _kiris(msp, (20, 0), (580, 0))
    rapor = _analiz(doc, tmp_path)
    beam = _kiris_adayi(rapor, yatay)
    temas = beam["kanitlar"]["uc_destegi"]["kontur_temas_adaylari"]
    assert len(temas) == 2
    kimlik = [(tuple(t.get("carrier_source_handles", ())), t.get("carrier_insert_handle"),
               tuple(t.get("carrier_insert_chain", ()) or ())) for t in temas]
    assert kimlik[0] != kimlik[1], (kimlik, sol.dxf.handle, sag.dxf.handle)


# ------------------------------------------------------------------ B6
def test_iki_kez_yerlesen_plan_kirisleri_ayirt_edilir(tmp_path):
    """One plan block (two columns, one beam) inserted twice: the two beam
    candidates carry the same child handles and no INSERT chain field, so
    their sources are indistinguishable. Columns do carry the chain."""
    doc = _belge()
    blk = doc.blocks.new("PLAN")
    _dikdortgen(blk, -20, -20, 20, 20, "KOLON")
    _dikdortgen(blk, 580, -20, 620, 20, "KOLON")
    _kiris(blk, (20, 0), (580, 0))
    msp = doc.modelspace()
    msp.add_blockref("PLAN", (0, 0))
    msp.add_blockref("PLAN", (0, 2000))
    rapor = _analiz(doc, tmp_path)
    assert len({tuple(x["insert_zinciri"]) for x in rapor.dikey_elemanlar}) == 2
    assert len(rapor.kiris_adaylari) == 2
    kimlik = {(tuple(a["kaynak_handle"]), tuple(a.get("insert_zinciri") or ())) for a in rapor.kiris_adaylari}
    assert len(kimlik) == 2


# ------------------------------------------------------------------ B7
def test_blok_icindeki_minsert_hucreleri_ayirt_edilir(tmp_path):
    """A 2 x 1 MINSERT of a column block inside a plan block placed in
    modelspace: both columns are found at the right places but report the
    same source identity (same child handle, chain = outer INSERT only, no
    MINSERT cell), so they cannot be told apart. Directly in modelspace the
    same MINSERT reports ``yerlesim_satir`` / ``yerlesim_sutun``."""
    doc = _belge()
    blk = doc.blocks.new("C40")
    _dikdortgen(blk, -20, -20, 20, 20, "KOLON")
    plan = doc.blocks.new("PLAN")
    arr = plan.add_blockref("C40", (0, 0), dxfattribs={"layer": "KOLON"})
    arr.dxf.column_count, arr.dxf.row_count, arr.dxf.column_spacing, arr.dxf.row_spacing = 2, 1, 600, 1
    _kiris(plan, (20, 0), (580, 0))
    doc.modelspace().add_blockref("PLAN", (0, 0))
    rapor = _analiz(doc, tmp_path)
    assert sorted(round(float(x["merkez"][0])) for x in rapor.dikey_elemanlar) == [0, 600]
    kimlik = {(tuple(x["kaynak_handleleri"]), tuple(x["insert_zinciri"]), x.get("yerlesim_satir"),
               x.get("yerlesim_sutun")) for x in rapor.dikey_elemanlar}
    assert len(kimlik) == 2, kimlik
