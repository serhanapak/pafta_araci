"""Progress stages: reported in order, never change or stop the analysis."""
import ezdxf

from pafta.kat import ILERLEME_ASAMALARI, KatPaftasi


def _plan(yol):
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 5  # cm
    msp = doc.modelspace()
    for i in range(4):
        for j in range(3):
            x, y = i * 500, j * 400
            msp.add_lwpolyline([(x, y), (x + 30, y), (x + 30, y + 60), (x, y + 60)],
                               close=True, dxfattribs={"layer": "KOLON"})
    for j in range(3):
        msp.add_line((15, j * 400 + 30 - 12.5), (1515, j * 400 + 30 - 12.5), dxfattribs={"layer": "KIRIS"})
        msp.add_line((15, j * 400 + 30 + 12.5), (1515, j * 400 + 30 + 12.5), dxfattribs={"layer": "KIRIS"})
    doc.saveas(yol)


def _kos(yol, cikis, ilerleme):
    with KatPaftasi(yol, kapsam_onayli=True, ilerleme=ilerleme) as pafta:
        rapor = pafta.temizle(cikis)
        pafta.aks_uret(cikis.with_name("aks.dxf"))
    return rapor


def test_stages_are_reported_in_order(tmp_path):
    yol = tmp_path / "plan.dxf"
    _plan(yol)
    gorulen = []
    _kos(yol, tmp_path / "o.dxf", gorulen.append)
    assert gorulen == list(ILERLEME_ASAMALARI)


def test_a_failing_progress_callback_changes_nothing(tmp_path):
    yol = tmp_path / "plan.dxf"
    _plan(yol)

    def bozuk(_asama):
        raise RuntimeError("display failed")

    once = _kos(yol, tmp_path / "a.dxf", None)
    sonra = _kos(yol, tmp_path / "b.dxf", bozuk)
    assert (once.kolon_sayisi, once.kiris_sayisi, once.dikey_sinif_sayilari) == (
        sonra.kolon_sayisi, sonra.kiris_sayisi, sonra.dikey_sinif_sayilari)
    assert once.kolon_sayisi == 12
