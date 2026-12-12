"""The regional profile can be switched off; elements and classes do not change (docs §79)."""
import ezdxf

from pafta.kat import KatPaftasi


def _cizim(yol):
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 5
    msp = doc.modelspace()
    for ad in ("KOLON", "KIRIS"):
        doc.layers.add(ad)
    for x in (0, 500):
        for y in (0, 400):
            msp.add_lwpolyline([(x, y), (x + 40, y), (x + 40, y + 40), (x, y + 40)], close=True, dxfattribs={"layer": "KOLON"})
    for y in (0, 400):
        msp.add_line((40, y + 5), (500, y + 5), dxfattribs={"layer": "KIRIS"})
        msp.add_line((40, y + 35), (500, y + 35), dxfattribs={"layer": "KIRIS"})
    msp.add_line((900, 900), (1200, 900), dxfattribs={"layer": "KIRIS"})     # unused source geometry
    doc.saveas(yol)


def _kos(tmp_path, ad, **kw):
    with KatPaftasi(tmp_path / "k.dxf", secimler={"KOLON": ["KOLON"], "KIRIS": ["KIRIS"], "PERDE": [], "AKS": []},
                    birim_zorla="cm", **kw) as kp:
        return kp.temizle(tmp_path / ad).to_dict()


def test_profil_kapaliyken_elemanlar_ve_siniflar_ayni(tmp_path):
    _cizim(tmp_path / "k.dxf")
    acik = _kos(tmp_path, "a.dxf")
    kapali = _kos(tmp_path, "b.dxf", bolge_profili=False)
    assert acik["bolgesel_cizim_profili"] is not None
    assert kapali["bolgesel_cizim_profili"] is None
    # The profile step also writes these two observation fields on every element.
    profil_alanlari = {"spatial_region_observation", "role_selection_evidence"}
    for alan in ("dikey_elemanlar", "kiris_adaylari"):
        assert acik[alan]
        assert all(x.get(k) is None for x in kapali[alan] for k in profil_alanlari)
        sade = lambda liste: [{k: v for k, v in x.items() if k not in profil_alanlari} for x in liste]
        assert sade(kapali[alan]) == sade(acik[alan])
    assert kapali["manuel_inceleme_kuyrugu"]["records"] is not None
