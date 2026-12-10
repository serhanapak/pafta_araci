"""Unit gate: when the whole drawing gives no scale, clusters that do are reported (docs §70)."""
import pytest

from pafta.cli_olcek import oneri_ipucu, pafta_ile
from pafta.kat import BirimBelirsizHatasi, KatPaftasi
from tools import region_audit as ra


def _karisik_sahne(tmp_path, monkeypatch):
    """Two floor plans on one sheet in paper metres, 1/50 and 1/20: no unit fits both."""
    import random

    import ezdxf
    monkeypatch.setattr(ra, "YAZI", 0.004)
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 0
    msp = doc.modelspace()
    cizimler = []
    x = 0.0
    for i, olcek in enumerate((5000.0, 2000.0)):
        kutu, noktalar = ra._plan(msp, random.Random(i), x, 0.0, olcek, kirisler_iki_yonde=True)
        cizimler.append(dict(tur="plan", olcek=olcek, kutu=kutu, noktalar=noktalar))
        x = kutu[2] + 1.0
    yol = tmp_path / "sahne.dxf"
    doc.saveas(yol)
    return yol, cizimler


def test_stop_reports_clusters_with_their_own_scale(tmp_path, monkeypatch):
    yol, cizimler = _karisik_sahne(tmp_path, monkeypatch)
    with pytest.raises(BirimBelirsizHatasi) as bilgi:
        KatPaftasi(str(yol))
    hata = bilgi.value
    assert hata.etiket_olcek_onerisi is None
    kumeler = hata.kume_olcek_onerileri
    assert len(kumeler) == 2
    for k in kumeler:
        x0, y0, x1, y1 = k["bolge"]
        icindeki = {c["olcek"] for c in cizimler if any(x0 <= x <= x1 and y0 <= y <= y1 for x, y in c["noktalar"])}
        assert icindeki == {k["cm_per_birim"]}
    ipucu = oneri_ipucu(hata)
    assert "--bolge" in ipucu and "yalnız o bölge" in ipucu


def test_selected_cluster_region_is_analysed_with_its_scale(tmp_path, monkeypatch):
    yol, cizimler = _karisik_sahne(tmp_path, monkeypatch)
    with pytest.raises(BirimBelirsizHatasi) as bilgi:
        KatPaftasi(str(yol))
    for k in bilgi.value.kume_olcek_onerileri:
        def islem(pafta, k=k):
            with pafta as p:
                return p.temizle(str(tmp_path / "o.dxf"))
        sonuc = pafta_ile(islem, str(yol), etiket_olcegi=True, analiz_bolgesi=k["bolge"])
        beklenen = sum(len(c["noktalar"]) for c in cizimler if c["tur"] == "plan" and any(
            k["bolge"][0] <= x <= k["bolge"][2] and k["bolge"][1] <= y <= k["bolge"][3] for x, y in c["noktalar"]))
        dikey = sum((sonuc.dikey_sinif_sayilari or {}).values())
        assert dikey == beklenen, (k, sonuc.dikey_sinif_sayilari)


def test_whole_drawing_declared_as_one_plan_also_reports_clusters(tmp_path, monkeypatch):
    # The interface's whole-drawing analysis passes this declaration.
    yol, _cizimler = _karisik_sahne(tmp_path, monkeypatch)
    with pytest.raises(BirimBelirsizHatasi) as bilgi:
        KatPaftasi(str(yol), kapsam_onayli=True)
    assert len(bilgi.value.kume_olcek_onerileri) == 2


def test_selected_region_reports_no_clusters(tmp_path, monkeypatch):
    yol, _cizimler = _karisik_sahne(tmp_path, monkeypatch)
    with pytest.raises(BirimBelirsizHatasi) as bilgi:
        KatPaftasi(str(yol), analiz_bolgesi=(-1.0, -1.0, 100.0, 100.0))
    assert bilgi.value.kume_olcek_onerileri == []


def test_plans_held_in_one_carrier_block_report_the_same_clusters(tmp_path, monkeypatch):
    import ezdxf
    yol, _cizimler = _karisik_sahne(tmp_path, monkeypatch)
    with pytest.raises(BirimBelirsizHatasi) as duz:
        KatPaftasi(str(yol), kapsam_onayli=True)
    doc = ezdxf.readfile(yol)
    msp = doc.modelspace()
    blk = doc.blocks.new("TASIYICI")
    for e in list(msp):
        msp.unlink_entity(e)
        blk.add_entity(e)
    msp.add_blockref("TASIYICI", (0, 0))
    bloklu = tmp_path / "bloklu.dxf"
    doc.saveas(bloklu)
    for kw in ({}, {"kapsam_onayli": True}):
        with pytest.raises(BirimBelirsizHatasi) as bilgi:
            KatPaftasi(str(bloklu), **kw)
        assert ([(k["cm_per_birim"], k["eslesme_adedi"]) for k in bilgi.value.kume_olcek_onerileri]
                == [(k["cm_per_birim"], k["eslesme_adedi"]) for k in duz.value.kume_olcek_onerileri])
