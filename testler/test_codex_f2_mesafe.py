"""F2 (independent Codex audit): the box fallback keeps the relation but never reports a false zero gap."""
import math
from types import SimpleNamespace

import ezdxf

from pafta.birim import Ayar
from pafta.kat import _dikey_kiris_baglantilari
from pafta.kolon import kolonlari_isle


def _kolon(pts):
    doc = ezdxf.new()
    doc.modelspace().add_lwpolyline(pts, close=True, dxfattribs={"layer": "KOLON"})
    (kolon,) = kolonlari_isle(doc, doc.modelspace(), ["KOLON"], Ayar.olustur("cm"), duzelt=False).kolonlar
    return kolon


def test_disk_kutu_yedegi_gercek_bosluk_ve_temas():
    disk = SimpleNamespace(daire_wcs=((0, 0), 50), kutu=(-50, -50, 50, 50), geometri_noktalari=[])
    (uzak,) = _dikey_kiris_baglantilari(disk, [{"geometri": [(48, 48), (180, 48)]}])
    assert uzak["relation"] == "CENTERLINE_INTERSECTS_AXIS_ALIGNED_BOX_FALLBACK"
    assert math.isclose(uzak["outline_gap_raw"], 48 * math.sqrt(2) - 50, rel_tol=1e-12)
    assert uzak["physical_support_verified"] is False
    (temas,) = _dikey_kiris_baglantilari(disk, [{"geometri": [(48, 0), (180, 0)]}])
    assert temas["relation"] == "CENTERLINE_TOUCHES_SOURCE_OUTLINE" and temas["outline_gap_raw"] == 0.0


def test_yamuk_kontur_yedeginde_olculen_mesafe_korunur():
    kolon = _kolon([(6, 82), (0, 2), (30, 0), (36, 82)])
    (iliski,) = _dikey_kiris_baglantilari(kolon, [{"geometri": ((-300, 81), (2, 81)), "kanitlar": {}}])
    assert iliski["relation"] == "CENTERLINE_INTERSECTS_AXIS_ALIGNED_BOX_FALLBACK"
    # Exact distance from (2, 81) to the slanted face (0,2)-(6,82): |80*2 - 6*81 + 6*2 - 0| / hypot(80, 6) ... via the line.
    ax, ay, bx, by = 0, 2, 6, 82
    beklenen = abs((bx - ax) * (81 - ay) - (by - ay) * (2 - ax)) / math.hypot(bx - ax, by - ay)
    assert iliski["outline_gap_raw"] > 0 and math.isclose(iliski["outline_gap_raw"], beklenen, rel_tol=1e-9)


def test_kontursuz_kolonda_mesafe_bilinmiyor():
    kolon = SimpleNamespace(kutu=(0, 0, 40, 60), geometri_noktalari=[], daire_wcs=None)
    (iliski,) = _dikey_kiris_baglantilari(kolon, [{"geometri": ((-100, 30), (20, 30))}])
    assert iliski["relation"] == "CENTERLINE_INTERSECTS_AXIS_ALIGNED_BOX_FALLBACK"
    assert iliski["outline_gap_raw"] is None and iliski["physical_support_verified"] is False
