"""Element list CSV export of the desktop interface."""
import csv

import ezdxf

from pafta.kat import KatPaftasi


def _rapor(tmp_path):
    doc = ezdxf.new()
    for name in ("KOLON", "KIRIS"):
        doc.layers.add(name)
    msp = doc.modelspace()
    for i, x in enumerate((0, 500, 1000)):
        msp.add_lwpolyline([(x, 0), (x + 30, 0), (x + 30, 60), (x, 60)], close=True, dxfattribs={"layer": "KOLON"})
        msp.add_text(f"S{i + 1}", dxfattribs={"layer": "KOLON", "height": 12, "insert": (x + 35, 65)})
    msp.add_lwpolyline([(1500, 0), (1525, 0), (1525, 150), (1500, 150)], close=True, dxfattribs={"layer": "KOLON"})
    for y in (15, 45):
        msp.add_line((30, y), (500, y), dxfattribs={"layer": "KIRIS"})
    src = tmp_path / "plan.dxf"
    doc.saveas(src)
    return KatPaftasi(str(src), birim_zorla="cm", kapsam_onayli=True).temizle(tmp_path / "out.dxf")


def test_eleman_listesi_csv_turkce_excel_uyumlu(tmp_path, monkeypatch):
    from gui import dil, tablo
    monkeypatch.setattr(dil, "DIL", "tr")
    rapor = _rapor(tmp_path)
    hedef = tmp_path / "liste.csv"
    adet = tablo.eleman_listesi_yaz(rapor, hedef)
    raw = hedef.read_bytes()
    assert raw.startswith(b"\xef\xbb\xbf")  # BOM: Excel reads UTF-8
    rows = list(csv.DictReader(hedef.read_text(encoding="utf-8-sig").splitlines(), delimiter=";"))
    assert adet == len(rows) == 5
    dusey = [r for r in rows if r["Tür"] == "DUSEY"]
    assert {(r["Etiket"], r["Kısa kenar"], r["Uzun kenar"], r["Sınıf"]) for r in dusey} >= {
        ("S1", "30,0", "60,0", "KOLON")}  # decimal comma: Turkish Excel reads a number
    assert any(r["Sınıf"] == "PERDE_ADAYI" and r["Uzun kenar"] == "150,0" for r in dusey)  # 25/150 = 6
    kiris = [r for r in rows if r["Tür"] == "KIRIS"]
    assert len(kiris) == 1 and float(kiris[0]["Uzunluk"].replace(",", ".")) == 500.0 and kiris[0]["Birim"] == "cm"


def test_eleman_listesi_ingilizce_basliklar(tmp_path, monkeypatch):
    from gui import dil, tablo
    monkeypatch.setattr(dil, "DIL", "en")
    hedef = tmp_path / "list.csv"
    tablo.eleman_listesi_yaz(_rapor(tmp_path), hedef)
    lines = hedef.read_text(encoding="utf-8-sig").splitlines()
    assert lines[0].startswith("Type;Class;Label;")
    assert "30.0" in lines[1] or "30.0" in "".join(lines)  # English keeps the decimal point
