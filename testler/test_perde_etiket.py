"""Layer votes from tags: ties must not depend on string hashing (found on a real sheet, 2026-12-11)."""
import os
import subprocess
import sys

_KOD = """
import ezdxf
from pafta.{modul} import {islev}
doc = ezdxf.new("R2010"); msp = doc.modelspace()
for n, lay in enumerate(["ZETA", "ALFA", "MU", "BETA"] * 3):
    x0, y0 = 100 + n * 400, 2000
    msp.add_line((x0, y0), (x0 + 300, y0), dxfattribs={{"layer": lay}})
    msp.add_line((x0, y0 + 30), (x0 + 300, y0 + 30), dxfattribs={{"layer": lay}})
    msp.add_text("{etiket}" % (n + 1), dxfattribs={{"layer": "YAZI", "height": 10, "insert": (x0 + 50, y0 + 40)}})
print({islev}(doc, 1.0).ozet())
"""


def _ciktilar(modul, islev, etiket):
    sonuc = set()
    for tohum in ("1", "2", "3", "4", "5", "6"):
        ortam = dict(os.environ, PYTHONHASHSEED=tohum, PYTHONDONTWRITEBYTECODE="1")
        sonuc.add(subprocess.run([sys.executable, "-c", _KOD.format(modul=modul, islev=islev, etiket=etiket)],
                                 capture_output=True, text=True, env=ortam, check=True).stdout)
    return sonuc


def test_perde_katmani_esit_oyda_kosudan_kosuya_ayni():
    c = _ciktilar("perde_etiket", "perde_katmani_onerisi", "PB%d (30/300)")
    assert len(c) == 1
    assert "[['ALFA', 3], ['BETA', 3], ['MU', 3], ['ZETA', 3]]" in c.pop()


def test_kiris_katmani_esit_oyda_kosudan_kosuya_ayni():
    c = _ciktilar("kiris_etiket", "kiris_katmani_onerisi", "K%d 30/50")
    assert len(c) == 1
    assert "[['ALFA', 3], ['BETA', 3], ['MU', 3], ['ZETA', 3]]" in c.pop()
