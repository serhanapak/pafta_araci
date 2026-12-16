"""Minimal reproducers and pinned behaviour from the extended synthetic campaign.

Campaign: ``tools/genis_sentetik_kampanya.py`` (5 500 synthetic drawings, eight
families x seven metamorphic variants, 2026-12-16; raw results outside the
repository). Section numbers ``G1`` ... ``G6`` and ``P1`` ... ``P7`` refer to the
campaign report of that date.

Every expectation is geometric and fixed by construction (a closed outline
of known sides, a duplicated entity, a unit stated by the drawing). Known
defects are strict ``xfail`` on ``AssertionError``: when the engine is fixed
the marker breaks and must be removed. Pinned behaviour (``P*``) is the
engine's current, deliberate or owner-pending policy; if the owner changes
the policy, change the expectation with it. Synthetic agreement is not
accuracy on real drawings and says nothing about any national practice.
"""
import collections
import math

import ezdxf
import pytest

from pafta import katman
from testler.dogruluk import uretici as ur
from testler.dogruluk.kosu import analiz, ciz_ve_analiz
from tools import genis_sentetik_kampanya as gk

xfail = pytest.mark.xfail(strict=True, raises=AssertionError)
BIRIM_KODU = {"mm": 4, "cm": 5, "m": 6}
BIRIM_CARPANI = {"mm": 10.0, "cm": 1.0, "m": 0.01}


def _belge(birim="cm"):
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = BIRIM_KODU[birim]
    for ad in ("KOLON", "KIRIS", "PERDE"):
        doc.layers.add(ad)
    return doc


def _dikdortgen(kap, x0, y0, x1, y1, katman_adi):
    return kap.add_lwpolyline([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], close=True,
                              dxfattribs={"layer": katman_adi})


def _kiris_yuzleri(msp, x0, x1, w=30.0, k=1.0):
    for y in (-w / 2, w / 2):
        msp.add_line((x0 * k, y * k), (x1 * k, y * k), dxfattribs={"layer": "KIRIS"})


def _yakindaki(rapor, x, y, r):
    return [e for e in rapor.dikey_elemanlar
            if math.hypot(float(e["merkez"][0]) - x, float(e["merkez"][1]) - y) <= r]


def _eksen_kirisleri(rapor, x0, x1):
    """GEOMETRIK beam candidates on the axis y = 0 from x0 to x1."""
    out = []
    for a in rapor.kiris_adaylari:
        (p, q) = a["geometri"]
        if (a.get("guven") == "GEOMETRIK" and abs(p[1]) < 1e-6 and abs(q[1]) < 1e-6
                and abs(min(p[0], q[0]) - x0) < 1e-6 and abs(max(p[0], q[0]) - x1) < 1e-6):
            out.append(a)
    return out


# ------------------------------------------------------------------ G1
# An L-shaped wall (legs 300 and 250 cm, thickness 25: every arm l/t >= 10).
L_PERDE = [(0, 0), (300, 0), (300, 250), (275, 250), (275, 25), (0, 25)]


def _kollu_perde(tmp_path, katman_adi):
    doc = _belge()
    msp = doc.modelspace()
    msp.add_lwpolyline(L_PERDE, close=True, dxfattribs={"layer": katman_adi})
    _dikdortgen(msp, -620, -20, -580, 20, "KOLON")
    rapor = ciz_ve_analiz(doc, f"l_perde_{katman_adi}", tmp_path, birim_zorla="cm")
    el = [e for e in rapor.dikey_elemanlar if float(e["merkez"][0]) > 0]
    assert len(el) == 1, [e["sinif"] for e in rapor.dikey_elemanlar]
    return el[0]


def test_l_perde_kolon_katmaninda_kollarindan_perde_adayi(tmp_path):
    """Control for G1: on the column layer the outline is split into its arms
    (``kat._kollu_kesit_degerlendir``) and becomes a wall candidate."""
    assert _kollu_perde(tmp_path, "KOLON")["sinif"] == "PERDE_ADAYI"


@xfail(reason="G1: an L/T/U outline on the WALL layer is not measured by its arms "
              "(pafta/perde.py verifies rectangles only; the arm reading is wired to the column path), "
              "so the same outline is PERDE_ADAYI on the column layer and BELIRSIZ on the wall layer. "
              "Campaign: 1 379 of 1 379 L/T/U walls withheld; safe side, class false negative.")
def test_l_perde_perde_katmaninda_da_kollarindan_olculur(tmp_path):
    assert _kollu_perde(tmp_path, "PERDE")["sinif"] == "PERDE_ADAYI"


# ------------------------------------------------------------------ G2
def _iki_kez_cizilmis(tmp_path, katman_adi, kutu):
    doc = _belge()
    msp = doc.modelspace()
    _dikdortgen(msp, *kutu, katman_adi)
    _dikdortgen(msp, *kutu, katman_adi)          # the same outline drawn twice
    _dikdortgen(msp, 580, -20, 620, 20, "KOLON")
    rapor = ciz_ve_analiz(doc, f"iki_kez_{katman_adi}", tmp_path, birim_zorla="cm")
    return _yakindaki(rapor, 0.0, 0.0, 1.0)


def test_iki_kez_cizilen_kolon_tek_eleman(tmp_path):
    """Control for G2: a duplicated column outline is merged (KOLON_CAKISIK)."""
    assert len(_iki_kez_cizilmis(tmp_path, "KOLON", (-20, -20, 20, 20))) == 1


@xfail(reason="G2: an identical wall rectangle drawn twice on the wall layer is reported as two "
              "PERDE_ADAYI elements (the wall path has no duplicate-outline merge like the column "
              "path). Campaign: 147 extra wall elements in 84 drawings; double count (false positive).")
def test_iki_kez_cizilen_perde_tek_eleman(tmp_path):
    assert len(_iki_kez_cizilmis(tmp_path, "PERDE", (-12.5, -125, 12.5, 125))) == 1


# ------------------------------------------------------------------ G3
def _etiketli_iki_kolon(tmp_path, birim, blok):
    """Two 50x50 cm columns with a code and a size note ("50/50" in cm; "500/500"
    in a millimetre drawing), a beam between them, drawn in ``birim``."""
    k = BIRIM_CARPANI[birim]
    olcu = "500/500" if birim == "mm" else "50/50"
    doc = _belge(birim)
    msp = doc.modelspace()
    if blok:
        blk = doc.blocks.new("K50")
        _dikdortgen(blk, -25 * k, -25 * k, 25 * k, 25 * k, "KOLON")
        msp.add_blockref("K50", (0, 0), dxfattribs={"layer": "KOLON"})
        msp.add_blockref("K50", (600 * k, 0), dxfattribs={"layer": "KOLON"})
    else:
        _dikdortgen(msp, -25 * k, -25 * k, 25 * k, 25 * k, "KOLON")
        _dikdortgen(msp, 575 * k, -25 * k, 625 * k, 25 * k, "KOLON")
    for x0, kod in ((0, "S1"), (600, "S2")):
        msp.add_text(kod, height=10 * k, dxfattribs={"layer": "KOLON", "insert": ((x0 + 30) * k, 30 * k)})
        msp.add_text(olcu, height=10 * k, dxfattribs={"layer": "KOLON", "insert": ((x0 + 30) * k, 16 * k)})
    _kiris_yuzleri(msp, 25, 575, k=k)
    rapor = ciz_ve_analiz(doc, f"etiketli_{birim}_{int(blok)}", tmp_path, birim_zorla=birim)
    return sorted(e["sinif"] for e in rapor.dikey_elemanlar)


@pytest.mark.parametrize("birim,blok", [("cm", True), ("mm", True), ("m", False), ("cm", False)])
def test_etiketli_kolon_sinifi(tmp_path, birim, blok):
    """Control for G3: block columns in cm/mm and model-space columns in m are KOLON."""
    assert _etiketli_iki_kolon(tmp_path, birim, blok) == ["KOLON", "KOLON"]


@xfail(reason="G3: a column placed by INSERT in a METRE drawing with the usual centimetre size "
              "note (50/50) gets BELIRSIZ 'nearby size note conflicts with the geometry': with no "
              "scale model the note is compared with the raw metre sides (pafta/kat.py, note check in "
              "_dikey_siniflandir). The same column in model space, or in a cm/mm drawing, is KOLON. "
              "Campaign: 83 columns in 8 of 20 scale variants; unit-dependent class (metamorphic).")
def test_blok_kolon_metre_ciziminde_cm_olcu_notuyla_celismez(tmp_path):
    assert _etiketli_iki_kolon(tmp_path, "m", True) == ["KOLON", "KOLON"]


# ------------------------------------------------------------------ G4
def _ortusen_yuzlu_kiris(tmp_path, etiket, ortusme):
    """Two columns 600 cm apart; both beam faces drawn as two collinear LINEs
    that overlap by ``ortusme`` cm at mid-span; optionally the beam label
    "K1 30/60" just above the upper face, over the overlap."""
    doc = _belge()
    msp = doc.modelspace()
    _dikdortgen(msp, -20, -20, 20, 20, "KOLON")
    _dikdortgen(msp, 580, -20, 620, 20, "KOLON")
    for y in (-15, 15):
        msp.add_line((20, y), (300 + ortusme / 2, y), dxfattribs={"layer": "KIRIS"})
        msp.add_line((300 - ortusme / 2, y), (580, y), dxfattribs={"layer": "KIRIS"})
    if etiket:
        msp.add_text("K1 30/60", height=10, dxfattribs={"layer": "KIRIS", "insert": (250, 19)})
    return ciz_ve_analiz(doc, f"ortusen_{int(etiket)}_{ortusme}", tmp_path, birim_zorla="cm")


@pytest.mark.parametrize("etiket,ortusme", [(False, 40.0), (True, 0.0), (True, 1.0)])
def test_parcali_kiris_yuzleri_tek_kiris(tmp_path, etiket, ortusme):
    """Control for G4: overlapping pieces without a label, and touching or
    barely overlapping pieces with a label, give one beam on the axis."""
    rapor = _ortusen_yuzlu_kiris(tmp_path, etiket, ortusme)
    assert len(_eksen_kirisleri(rapor, 0.0, 600.0)) == 1


@xfail(reason="G4: when both faces of a beam are drawn as two LINEs overlapping by 40 cm and the "
              "beam's own label lies over the overlap, the face next to the label is not joined "
              "(pafta/kiris_eslestirme.py: _eslestirme_ayri_kiris_etiketi_olan_parcalar treats the one "
              "label touching both pieces as a reason to keep them apart, in the joint_overlap branch of "
              "_eslestirme_merge_fragments); the beam is lost and three BELIRSIZ single-face candidates "
              "remain. Campaign: 618 of 1 358 beams missed in this sub-family.")
def test_ortusen_kiris_yuzu_etiketle_kaybolmaz(tmp_path):
    rapor = _ortusen_yuzlu_kiris(tmp_path, True, 40.0)
    assert len(_eksen_kirisleri(rapor, 0.0, 600.0)) == 1


# ------------------------------------------------------------------ G5
def _dejenere(tmp_path, ad, ekle):
    doc = _belge()
    msp = doc.modelspace()
    _dikdortgen(msp, -20, -20, 20, 20, "KOLON")
    _dikdortgen(msp, 580, -20, 620, 20, "KOLON")
    _kiris_yuzleri(msp, 20, 580)
    ekle(msp)
    rapor = ciz_ve_analiz(doc, f"dejenere_{ad}", tmp_path, birim_zorla="cm")
    assert len(_yakindaki(rapor, 0.0, 0.0, 1.0)) == 1 and len(_yakindaki(rapor, 600.0, 0.0, 1.0)) == 1
    return _yakindaki(rapor, 1050.0, 1000.0, 80.0)


def _dogrusal(aci):
    c, s = math.cos(math.radians(aci)), math.sin(math.radians(aci))
    return [(1000 + c * d, 1000 + s * d) for d in (0.0, 50.0, 100.0)]


def test_sifir_boylu_cizgi_dikey_eleman_olmaz(tmp_path):
    """Control for G5: a zero-length LINE on the column layer adds nothing."""
    assert _dejenere(tmp_path, "cizgi", lambda m: m.add_line((1000, 1000), (1000, 1000),
                                                            dxfattribs={"layer": "KOLON"})) == []


def test_eksene_paralel_dogrusal_kapali_cizgi_perde_katmaninda_eleman_olmaz(tmp_path):
    """Control for G5: an axis-parallel zero-area closed polyline on the wall layer adds nothing."""
    assert _dejenere(tmp_path, "perde_0", lambda m: m.add_lwpolyline(_dogrusal(0.0), close=True,
                                                                     dxfattribs={"layer": "PERDE"})) == []


@xfail(reason="G5: a closed LWPOLYLINE of zero area is listed as a vertical element with class "
              "BELIRSIZ: on the column layer always ('Kesit ölçüsü doğrulanamadı'; pafta/kolon.py keeps "
              "it as a candidate), on the wall layer only when it is oblique ('Sınır doğrulanmış "
              "dikdörtgen değil'; pafta/perde.py), so the count also depends on the drawing's rotation. "
              "Campaign: 833 spurious BELIRSIZ items in 77 drawings (110 per 11 drawings unrotated, 165 "
              "at an arbitrary angle). Inventory false positive, no class given.")
@pytest.mark.parametrize("katman_adi,ad,noktalar", [
    ("KOLON", "tek_nokta", [(1000, 1000)] * 3),
    ("KOLON", "dogrusal", _dogrusal(0.0)),
    ("PERDE", "egik_dogrusal", _dogrusal(37.0)),
])
def test_sifir_alanli_kapali_cizgi_dikey_eleman_olmaz(tmp_path, katman_adi, ad, noktalar):
    assert _dejenere(tmp_path, f"{katman_adi}_{ad}", lambda m: m.add_lwpolyline(
        noktalar, close=True, dxfattribs={"layer": katman_adi})) == []


# ------------------------------------------------------------------ G6
@xfail(reason="G6: the Turkish plural PERDELER is not a wall-layer word while KOLONLAR and "
              "KIRISLER are column/beam words (pafta/katman.py ESLESMELER). Campaign: every wall "
              "of a drawing with a PERDELER layer missed (112 of 112). Vocabulary changes need the "
              "owner's 128-sheet measurement first.")
def test_turkce_cogul_perde_katmani():
    assert "PERDE" in katman._siniflandir("PERDELER")


# ------------------------------------------------------------------ P1: layer vocabulary (measured)
@pytest.mark.parametrize("ad,kategori", [
    ("POTEAUX", "KOLON"), ("POUTRES", "KIRIS"), ("VOILES", "PERDE"),            # fr
    ("PELARE", "KOLON"), ("BALKAR", "KIRIS"), ("BETONGVAGG", "PERDE"),          # sv
    ("PILARES", "KOLON"), ("VIGAS", "KIRIS"), ("PANTALLAS", "PERDE"),           # es
    ("STUETZEN", "KOLON"), ("UNTERZUEGE", "KIRIS"), ("STAHLBETONWAND", "PERDE"),  # de
    ("PILASTRI", "KOLON"), ("TRAVI", "KIRIS"), ("SETTI", "PERDE"),              # it
    ("S-COLUMNS", "KOLON"), ("S-BEAMS", "KIRIS"), ("S-SHEARWALL", "PERDE"),     # en
    ("KOLONLAR-ÇİZİM", "KOLON"), ("KİRİŞLER", "KIRIS"),                         # tr
])
def test_desteklenen_katman_adlari(ad, kategori):
    assert kategori in katman._siniflandir(ad)


@pytest.mark.parametrize("ad", [
    # words for ANY wall, left out on purpose (pafta/katman.py comment)
    "WAENDE", "MUROS", "VAGGAR",
    # plausible names the vocabulary does not claim: measured false-negative risk (P1)
    "PILIERS", "POUTRELLES", "MURS-BA", "COLONNE", "PARETI", "KOLOMMEN", "SLUPY", "BELKI", "SCIANY",
])
def test_desteklenmeyen_katman_adlari_eslesmez(ad):
    """Pinned (P1): these names are not structural layers today. A drawing that
    uses only them loses every element of that kind (campaign: 100 % missed);
    adding a word is an owner decision measured on the 128 sheets."""
    assert katman._siniflandir(ad) == []


# ------------------------------------------------------------------ P2: corner gap of a LINE loop
@pytest.mark.parametrize("bosluk,bulunur", [(0.0, True), (0.001, False), (0.5, False)])
def test_cizgi_dongusu_kose_boslugu(tmp_path, bosluk, bulunur):
    """Pinned (P2): four-LINE columns close on IDENTICAL endpoints only
    (pafta/kolon.py ``_dikdortgen_line_donguleri``: no proximity snap, by design).
    A 0.01 mm gap leaves the column out (campaign: 77 of 77 missed)."""
    doc = _belge()
    msp = doc.modelspace()
    g = bosluk
    for a, b in (((-20 + g, -20), (20, -20)), ((20, -20), (20, 20)), ((20, 20), (-20, 20)), ((-20, 20), (-20, -20 + g))):
        msp.add_line(a, b, dxfattribs={"layer": "KOLON"})
    _dikdortgen(msp, 580, -20, 620, 20, "KOLON")
    _kiris_yuzleri(msp, 20, 580)
    rapor = ciz_ve_analiz(doc, f"bosluk_{bosluk}", tmp_path, birim_zorla="cm")
    assert bool(_yakindaki(rapor, 0.0, 0.0, 1.0)) is bulunur


# ------------------------------------------------------------------ P7: open polyline outline
@pytest.mark.parametrize("ad,noktalar,bulunur", [
    # closed geometry, last vertex repeats the first, but the CLOSED flag is not set: read as closed
    ("bayraksiz", [(-20, -20), (20, -20), (20, 20), (-20, 20), (-20, -20)], True),
    # one side missing: not a closed outline, the column is left out (campaign: 329 of 1 211 missed)
    ("eksik_kenar", [(-20, -20), (20, -20), (20, 20), (-20, 20)], False),
])
def test_acik_cizgi_kolon_konturu(tmp_path, ad, noktalar, bulunur):
    """Pinned (P7): an open LWPOLYLINE is a column outline only when its ends meet."""
    doc = _belge()
    msp = doc.modelspace()
    msp.add_lwpolyline(noktalar, close=False, dxfattribs={"layer": "KOLON"})
    _dikdortgen(msp, 580, -20, 620, 20, "KOLON")
    _kiris_yuzleri(msp, 20, 580)
    rapor = ciz_ve_analiz(doc, f"acik_{ad}", tmp_path, birim_zorla="cm")
    assert bool(_yakindaki(rapor, 0.0, 0.0, 1.0)) is bulunur


# ------------------------------------------------------------------ P3: nested outline
def test_kolon_icindeki_ikinci_dikdortgen_ayri_eleman(tmp_path):
    """Pinned (P3): a rectangle 5 cm inside a column outline, on the same layer,
    is listed as a second vertical element at the same centre (campaign: 350
    extra items in 77 drawings). Whether it is an inner line (false positive)
    or a jacketed existing column is an owner decision."""
    doc = _belge()
    msp = doc.modelspace()
    _dikdortgen(msp, -30, -20, 30, 20, "KOLON")
    _dikdortgen(msp, -25, -15, 25, 15, "KOLON")
    _dikdortgen(msp, 570, -20, 630, 20, "KOLON")
    _kiris_yuzleri(msp, 30, 570)
    rapor = ciz_ve_analiz(doc, "ic_ice_dikdortgen", tmp_path, birim_zorla="cm")
    assert sorted((e["kisa_kenar"], e["uzun_kenar"]) for e in _yakindaki(rapor, 0.0, 0.0, 1.0)) == [
        (30.0, 50.0), (40.0, 60.0)]


# ------------------------------------------------------------------ P4: one beam face missing
def test_tek_yuzlu_kiris_geometrik_kiris_olmaz(tmp_path):
    """Pinned (P4): with one face of a beam removed, the remaining face is at
    most an uncertain (BELIRSIZ) candidate, never a GEOMETRIK beam (campaign:
    77 of 77)."""
    doc = _belge()
    msp = doc.modelspace()
    _dikdortgen(msp, -20, -20, 20, 20, "KOLON")
    _dikdortgen(msp, 580, -20, 620, 20, "KOLON")
    msp.add_line((20, 15), (580, 15), dxfattribs={"layer": "KIRIS"})
    msp.add_text("K1 30/60", height=10, dxfattribs={"layer": "KIRIS", "insert": (250, 19)})
    rapor = ciz_ve_analiz(doc, "tek_yuz", tmp_path, birim_zorla="cm")
    assert all(a.get("guven") != "GEOMETRIK" for a in rapor.kiris_adaylari)


# ------------------------------------------------------------------ P5: drawing units
@pytest.mark.parametrize("iddia", ["mm", "m"])
def test_yanlis_insunits_durdurur(tmp_path, iddia):
    """Pinned (P5): a centimetre plan whose header claims another unit stops for
    the unit (campaign: 231 of 231 stopped, 0 silent wrong units)."""
    from pafta.birim import BirimBelirsizHatasi
    doc, _ = ur.cizim_yaz(ur.plan_kur(10002, perde_olasiligi=0.2), {})
    doc.header["$INSUNITS"] = BIRIM_KODU[iddia]
    yol = tmp_path / f"yanlis_{iddia}.dxf"
    doc.saveas(yol)
    with pytest.raises(BirimBelirsizHatasi):
        analiz(yol, tmp_path)


def test_insunits_yoksa_birim_dogru_bulunur(tmp_path):
    """Pinned (P5): with $INSUNITS unset the unit of a centimetre plan is found
    (campaign: 231 of 231, no stop)."""
    doc, _ = ur.cizim_yaz(ur.plan_kur(10001, perde_olasiligi=0.2), {})
    doc.header["$INSUNITS"] = 0
    assert ciz_ve_analiz(doc, "insunits_yok", tmp_path).birim == "cm"


# ------------------------------------------------------------------ P6: campaign families end to end
def _kampanya(tmp_path, aile, tohum, varyant="taban"):
    doc, truth, meta = gk.senaryo(aile, tohum, varyant)
    sonuc = gk.calistir(doc, truth, meta, tmp_path)
    c = collections.Counter()
    gk._say(c, dict(aile=aile, alt=meta["alt"], varyant=varyant, sonuc=sonuc))
    return c, sonuc


@pytest.mark.parametrize("aile,tohum", [
    ("kose", 0), ("kose", 1),                   # beams meeting at a corner without a column
    ("yuvarlak", 0),                            # round columns with a diameter note
    ("ocs", 0), ("ocs", 1), ("ocs", 2),         # OCS extrusion (0,0,-1), mirrored text, rotated UCS header
    ("blok", 0), ("blok", 1), ("blok", 4),      # plan in a block, nested blocks, cm block at scale 10 in mm
    ("dil", 0), ("dil", 1), ("dil", 2), ("dil", 3), ("dil", 4), ("dil", 5), ("dil", 6),  # tr en de fr it es sv
    ("bozuk", 1), ("bozuk", 8),                 # every beam face duplicated; all labels removed
])
def test_kampanya_ailesi_hatasiz(tmp_path, aile, tohum):
    """Pinned (P6): these family members are found completely (no FN, no FP,
    no opposite class, no withheld class where the class is defined, no silent
    wrong unit). Synthetic: says nothing about real sheets."""
    c, _ = _kampanya(tmp_path, aile, tohum)
    assert (c["dikey_fn"], c["dikey_fp"], c["kiris_fn"], c["kiris_fp"], c["aks_fn"], c["aks_fp"]) == (0, 0, 0, 0, 0, 0)
    assert c.get("sinif_TERS", 0) == 0 and c.get("sinif_VERILMEDI", 0) == 0
    assert c["birim_yanlis_sessiz"] == 0


def test_kompakt_l_t_kolonlar_kolon(tmp_path):
    """Pinned (P6): compact L and T outlines (every arm l/t <= 2) on the column
    layer are KOLON; no element is missed (L/T/U walls: see G1)."""
    for tohum in (0, 3):
        c, sonuc = _kampanya(tmp_path, "lut", tohum)
        sekiller = [d for d in sonuc["dikey"].values() if d.get("sekil") in ("L", "T")]
        assert sekiller and all(d["sinif_sonucu"] == "DOGRU" for d in sekiller)
        assert c["dikey_fn"] == 0 and c["dikey_fp"] == 0 and c.get("sinif_TERS", 0) == 0


@pytest.mark.parametrize("aile,tohum,varyantlar", [
    ("lut", 1, ("karistir", "don90", "ayna", "olcek_birim")),
    ("dil", 3, ("tasi_uzak", "olcek_birim")),
])
def test_kampanya_metamorfik_degismezlik(tmp_path, aile, tohum, varyantlar):
    """Pinned (P6): shuffling, 90 deg rotation, mirroring, far translation and
    scale with the matching unit change nothing per element (campaign: 13 of
    4 700 variant drawings changed, all in the G3 and G4 sub-families)."""
    _, taban = _kampanya(tmp_path, aile, tohum)
    for varyant in varyantlar:
        _, s = _kampanya(tmp_path, aile, tohum, varyant)
        assert gk.imza(s, False) == gk.imza(taban, False), varyant
