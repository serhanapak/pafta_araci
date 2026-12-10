"""Automatic unit against the scale the section labels state: a warning, never a change (docs §70)."""
import random

import ezdxf

from pafta.kat import KatPaftasi
from tools import region_audit as ra

KODLAR = {"ETIKET_OLCEGI_BIRIMLE_UYUSMUYOR", "ETIKET_OLCEGI_BIRDEN_COK"}


def _analiz(tmp_path, olcekler):
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 0
    msp = doc.modelspace()
    x = 0.0
    for i, olcek in enumerate(olcekler):
        kutu, _n = ra._plan(msp, random.Random(i), x, 0.0, olcek, kirisler_iki_yonde=True)
        x = kutu[2] + 600.0
    yol = tmp_path / "plan.dxf"
    doc.saveas(yol)
    with KatPaftasi(str(yol), kapsam_onayli=True) as p:
        rapor = p.temizle(str(tmp_path / "o.dxf"))
    return rapor, {b.kod for b in rapor.bulgular} & KODLAR


def test_plan_drawn_one_to_one_has_no_warning(tmp_path):
    rapor, kodlar = _analiz(tmp_path, [1.0])
    assert rapor.birim_secim_kaynagi == "OTOMATIK_GEOMETRI" and rapor.birim == "cm"
    assert kodlar == set()


def test_plan_drawn_at_half_size_is_reported(tmp_path):
    # Every column is drawn at half its written size; sizes alone still look like sections.
    rapor, kodlar = _analiz(tmp_path, [2.0])
    assert rapor.birim_secim_kaynagi == "OTOMATIK_GEOMETRI"
    assert kodlar == {"ETIKET_OLCEGI_BIRIMLE_UYUSMUYOR"}
    bulgu = next(b for b in rapor.bulgular if b.kod in KODLAR)
    assert bulgu.siddet == "UYARI" and bulgu.detay["cm_per_birim"] == 2.0


def test_two_plans_at_different_scales_are_reported(tmp_path):
    rapor, kodlar = _analiz(tmp_path, [1.0, 2.0])
    assert rapor.birim_secim_kaynagi == "OTOMATIK_GEOMETRI"
    assert kodlar == {"ETIKET_OLCEGI_BIRDEN_COK"}


def test_warning_does_not_change_the_counts(tmp_path):
    rapor, _k = _analiz(tmp_path, [2.0])
    assert sum((rapor.dikey_sinif_sayilari or {}).values()) > 0
