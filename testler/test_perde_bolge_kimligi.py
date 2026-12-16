"""Wall identity on a region copy: the direct path and the region-copy path agree.

A region copy (``kapsam_onayli``, a selected analysis region, the cluster path)
gives every entity of the analysed document a handle of its own. Column
records are keyed by those analysis handles, while ``PerdeBilgi.handle`` is the
wall's source handle. The shared-object check ("the same source object was
selected both as column and as wall") compared the two, so on a region copy it
never fired, and every wall reported its source handle as ``analiz_handle``
(Beta 3 review, 2026-12-16). Drawings are built here; nothing is read from
real sheets.
"""
import ezdxf
import pytest

from pafta.dil import _m
from pafta.kat import KatPaftasi

CAKISMA = "Aynı kaynak nesne kullanıcı tarafından hem kolon hem perde rolünde seçilmiş"
DUVAR = (1000.0, 100.0, 1300.0, 125.0)      # 25 x 300: a wall by its ratio (cm drawing)
IKINCI = 400.0                              # second placement of a block, 400 above the first
YOLLAR = {
    "dogrudan": {},
    "kapsam_onayli": {"kapsam_onayli": True},
    "bolge": {"analiz_bolgesi": (-500.0, -500.0, 2500.0, 2000.0)},
}
CAKISMA_SECIMI = {"KOLON": ["KOLON", "PERDE"], "PERDE": ["PERDE"]}
PERDE_SECIMI = {"KOLON": ["KOLON"], "PERDE": ["PERDE"]}


def _cizim(tmp_path, temsil):
    """Four 40 x 40 columns and one wall drawn as ``temsil`` (two placements for blocks)."""
    doc = ezdxf.new("R2013")
    doc.header["$INSUNITS"] = 5
    for katman in ("KOLON", "PERDE"):
        doc.layers.add(katman)
    msp = doc.modelspace()
    for x, y in ((0, 0), (600, 0), (0, 500), (600, 500)):
        msp.add_lwpolyline([(x - 20, y - 20), (x + 20, y - 20), (x + 20, y + 20), (x - 20, y + 20)],
                           close=True, dxfattribs={"layer": "KOLON"})
    x0, y0, x1, y1 = DUVAR
    kose = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    if temsil == "LWPOLYLINE":
        msp.add_lwpolyline(kose, close=True, dxfattribs={"layer": "PERDE"})
    elif temsil == "HATCH":
        msp.add_hatch(dxfattribs={"layer": "PERDE"}).paths.add_polyline_path(kose, is_closed=True)
    elif temsil == "LINE_LOOP":
        for a, b in zip(kose, kose[1:] + kose[:1]):
            msp.add_line(a, b, dxfattribs={"layer": "PERDE"})
    else:
        blok = doc.blocks.new("PB")
        yerel = [(0, 0), (x1 - x0, 0), (x1 - x0, y1 - y0), (0, y1 - y0)]
        if temsil == "HATCH_INSERT":
            # A region copy keeps a hatch child in a block of its own per placement
            # (a wrapper reference), not flattened like a polyline wall face.
            blok.add_hatch(dxfattribs={"layer": "PERDE"}).paths.add_polyline_path(yerel, is_closed=True)
        else:
            blok.add_lwpolyline(yerel, close=True, dxfattribs={"layer": "PERDE"})
        if temsil == "MINSERT":     # two rows of one reference
            msp.add_blockref("PB", (x0, y0), dxfattribs={"layer": "PERDE"}).grid(
                size=(2, 1), spacing=(IKINCI, IKINCI))
        else:
            msp.add_blockref("PB", (x0, y0), dxfattribs={"layer": "PERDE"})
            msp.add_blockref("PB", (x0, y0 + IKINCI), dxfattribs={"layer": "PERDE"})
    yol = tmp_path / f"perde_{temsil}.dxf"
    doc.saveas(yol)
    return yol


def _yerel_noktalar(nesne):
    tur = nesne.dxftype()
    if tur == "LWPOLYLINE":
        return [(float(x), float(y)) for x, y in nesne.get_points("xy")]
    if tur == "HATCH":
        return [(float(v[0]), float(v[1])) for yol in nesne.paths for v in yol.vertices]
    if tur == "LINE":
        return [tuple(float(v) for v in nesne.dxf.start)[:2], tuple(float(v) for v in nesne.dxf.end)[:2]]
    raise AssertionError(f"unexpected wall entity type {tur}")


def _donustur(ref, noktalar):
    m = ref.matrix44()
    return [tuple(m.transform((x, y, 0.0)))[:2] for x, y in noktalar]


def _analiz_yerlesimleri(doc, nesne):
    """WCS vertices of ``nesne`` under each of its placements in the model space of ``doc``."""
    if nesne is None or nesne.dxftype() not in ("LWPOLYLINE", "HATCH", "LINE"):
        return []
    yerel = _yerel_noktalar(nesne)
    msp = doc.modelspace()
    if nesne.dxf.owner == msp.block_record_handle:
        return [yerel]
    sahip = doc.entitydb.get(nesne.dxf.owner)
    out = []
    for ref in msp.query("INSERT"):
        if sahip is None or ref.dxf.name != sahip.dxf.name:
            continue
        for hucre in (ref.multi_insert() if ref.mcount > 1 else (ref,)):
            out.append(_donustur(hucre, yerel))
    return out


def _kaynak_noktalari(doc, kayit):
    """WCS vertices of the source entity named by the record, at its own placement."""
    nesne = doc.entitydb.get(str(kayit["kaynak_handle"]))
    assert nesne is not None and nesne.dxf.layer == "PERDE", kayit["kaynak_handle"]
    yerel = _yerel_noktalar(nesne)
    if not kayit["kaynak_insert_handle"]:
        return yerel
    ref = doc.entitydb.get(str(kayit["kaynak_insert_handle"]))
    if kayit.get("yerlesim_satir"):
        hucreler = list(ref.multi_insert())
        ref = hucreler[(kayit["yerlesim_satir"] - 1) * ref.dxf.column_count + kayit["yerlesim_sutun"] - 1]
    return _donustur(ref, yerel)


def _kosede(nokta, kontur, tol=1e-6):
    return any(abs(nokta[0] - k[0]) <= tol and abs(nokta[1] - k[1]) <= tol for k in kontur)


def _perdeyi_cizer(noktalar, kontur):
    """True when the vertices draw the wall outline: an outline its four corners, a LINE one side."""
    if not noktalar or not all(_kosede(n, kontur) for n in noktalar):
        return False
    return len(noktalar) == 2 or all(_kosede(k, noktalar) for k in kontur)


def _analiz(yol, cikti, secim, ek):
    """(vertical records, {analysis handle: WCS vertex lists in the analysed document})."""
    with KatPaftasi(str(yol), secimler=secim, birim_zorla="cm", **ek) as pafta:
        rapor = pafta.temizle(str(cikti))
        geometri = {str(k["analiz_handle"]): _analiz_yerlesimleri(
            pafta.doc, pafta.doc.entitydb.get(str(k["analiz_handle"])))
            for k in rapor.dikey_elemanlar}
    return rapor.dikey_elemanlar, geometri


def _karar(kayit):
    return (kayit["katman"], kayit["handle"], kayit["kaynak_handle"], kayit["kaynak_insert_handle"],
            kayit["yerlesim_kimligi"], kayit["sinif"], kayit["sinif_guveni"], kayit["gerekce"])


@pytest.mark.parametrize("temsil", ["LWPOLYLINE", "HATCH", "LINE_LOOP"])
def test_ortak_nesne_celiskisi_bolge_kopyasinda_da_bildirilir(tmp_path, temsil):
    """The wall entity is also on a selected column layer: BELIRSIZ with the reason on every path."""
    yol = _cizim(tmp_path, temsil)
    sonuc = {ad: _analiz(yol, tmp_path / f"{ad}.dxf", CAKISMA_SECIMI, ek)[0] for ad, ek in YOLLAR.items()}
    for ad, kayitlar in sonuc.items():
        ortak = [k for k in kayitlar if k["katman"] == "PERDE"]
        assert len(ortak) == 1, (ad, ortak)
        assert (ortak[0]["sinif"], ortak[0]["sinif_guveni"], ortak[0]["gerekce"]) == (
            "BELIRSIZ", "BELIRSIZ", _m(CAKISMA)), ad
    dogrudan = sorted(map(_karar, sonuc["dogrudan"]))
    assert sorted(map(_karar, sonuc["kapsam_onayli"])) == dogrudan
    assert sorted(map(_karar, sonuc["bolge"])) == dogrudan


@pytest.mark.parametrize("temsil", ["INSERT", "MINSERT", "HATCH_INSERT"])
def test_blok_yerlesimleri_bolge_kopyasinda_ayri_kalir(tmp_path, temsil):
    """Two placements of one block on a shared layer stay two records, decided alike on every path."""
    yol = _cizim(tmp_path, temsil)
    sonuc = {ad: _analiz(yol, tmp_path / f"{ad}.dxf", CAKISMA_SECIMI, ek)[0] for ad, ek in YOLLAR.items()}
    for ad, kayitlar in sonuc.items():
        yerler = {(k["kaynak_insert_handle"], k["yerlesim_kimligi"]) for k in kayitlar if k["katman"] == "PERDE"}
        assert len(yerler) == 2, (ad, yerler)
    dogrudan = sorted(map(_karar, sonuc["dogrudan"]))
    assert sorted(map(_karar, sonuc["kapsam_onayli"])) == dogrudan
    assert sorted(map(_karar, sonuc["bolge"])) == dogrudan


@pytest.mark.parametrize("yol_adi", list(YOLLAR))
@pytest.mark.parametrize("temsil", ["LWPOLYLINE", "HATCH", "LINE_LOOP", "INSERT", "MINSERT", "HATCH_INSERT"])
def test_perde_handlelari_kendi_belgelerindeki_perdeyi_gosterir(tmp_path, temsil, yol_adi):
    """``analiz_handle`` names the wall in the analysed and the output document, ``kaynak_handle``
    (with its reference and cell) the wall in the source drawing."""
    yol = _cizim(tmp_path, temsil)
    cikti = tmp_path / "cikti.dxf"
    kayitlar, geometri = _analiz(yol, cikti, PERDE_SECIMI, YOLLAR[yol_adi])
    perdeler = [k for k in kayitlar if k["katman"] == "PERDE"]
    assert len(perdeler) == (2 if temsil in ("INSERT", "MINSERT", "HATCH_INSERT") else 1)
    assert {k["sinif"] for k in perdeler} == {"PERDE_ADAYI"}
    kaynak = ezdxf.readfile(yol)
    yazilan = ezdxf.readfile(cikti)
    for kayit in perdeler:
        kontur = [tuple(n) for n in kayit["source_contour_wcs_raw"]]
        assert len(kontur) == 4
        assert any(_perdeyi_cizer(n, kontur) for n in geometri[str(kayit["analiz_handle"])]), kayit["analiz_handle"]
        cikan = yazilan.entitydb.get(str(kayit["analiz_handle"]))
        assert cikan is not None and cikan.dxf.layer == "PERDE"
        assert any(_perdeyi_cizer(n, kontur) for n in _analiz_yerlesimleri(yazilan, cikan))
        assert _perdeyi_cizer(_kaynak_noktalari(kaynak, kayit), kontur)
    # Two placements of one definition stay two walls with two outlines.
    assert len({tuple(map(tuple, k["source_contour_wcs_raw"])) for k in perdeler}) == len(perdeler)
