"""The review form lists every reported item once, never overwrites a filled-in form, and
its scoring prints counts only."""
import csv
import json

import ezdxf
import pytest

from pafta.kat import KatPaftasi
from tools import bulgu_inceleme_formu as form


def _rapor(tmp_path):
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 5
    msp = doc.modelspace()
    for ad in ("KOLON", "KIRIS", "PERDE"):
        doc.layers.add(ad)

    def kutu(x, y, w, h, katman="KOLON"):
        msp.add_lwpolyline([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], close=True, dxfattribs={"layer": katman})
    for ox in (0, 5000):                                  # the same layout twice, far apart
        for i in range(4):
            for j in range(3):
                kutu(ox + i * 400, j * 500, 40, 60)
                yazi = "S5 40/90" if (ox, i, j) == (0, 1, 1) else f"S{i * 3 + j + 1} 40/60"
                msp.add_text(yazi, dxfattribs={"layer": "KOLON", "height": 12}).set_placement((ox + i * 400 + 45, j * 500 + 65))
    kutu(0.5, 0.2, 40, 60)                                # shifted copy of the first column
    yol = tmp_path / "a.dxf"
    doc.saveas(yol)
    with KatPaftasi(str(yol), birim_zorla="cm", kapsam_onayli=True) as p:
        return json.loads(p.temizle(str(tmp_path / "o.dxf")).to_json())


def test_form_her_bildirimi_bir_kez_listeler(tmp_path):
    rapor = _rapor(tmp_path)
    satirlar = form.satirlar(rapor)
    turler = [s["tur"] for s in satirlar]
    assert turler.count("ORTUSME") == len(rapor["dikey_ortusme_denetimi"]["gruplar"]) == 1
    assert turler.count("KUME_AYRIMI") == len(rapor["dikey_kume_denetimi"]["kararlar"]) == 1
    assert turler.count("ETIKET") == len(rapor["kesit_etiketi_denetimi"]["uyusmazliklar"]) >= 1
    assert len({s["kimlik"] for s in satirlar}) == len(satirlar)
    assert all(s["karar"] == s["inceleyen"] == s["aciklama"] == "" for s in satirlar)
    assert all(s["handlelar"] for s in satirlar)
    assert form.satirlar(rapor) == satirlar               # same report, same ids


def test_bos_raporda_form_bos(tmp_path):
    assert form.satirlar({}) == []


def test_doldurulmus_form_ezilmez_ve_puan_yalniz_sayidir(tmp_path, capsys):
    rapor_yolu = tmp_path / "r.json"
    rapor_yolu.write_text(json.dumps(_rapor(tmp_path)), encoding="utf-8")
    hedef = tmp_path / "form.csv"
    adet = form.form_yaz(rapor_yolu, hedef)
    with pytest.raises(SystemExit):
        form.form_yaz(rapor_yolu, hedef)
    with hedef.open(encoding="utf-8-sig", newline="") as f:
        satirlar = list(csv.DictReader(f))
    assert len(satirlar) == adet and list(satirlar[0]) == form.SUTUNLAR

    def doldur(yol, kararlar):
        with yol.open("w", encoding="utf-8-sig", newline="") as f:
            y = csv.DictWriter(f, fieldnames=form.SUTUNLAR)
            y.writeheader()
            for s, k in zip(satirlar, kararlar):
                y.writerow({**s, "karar": k})
    bir, iki = tmp_path / "bir.csv", tmp_path / "iki.csv"
    doldur(bir, ["dogru", "YANLIS", "belki"] + [""] * (adet - 3))
    doldur(iki, ["DOGRU", "DOGRU", "DOGRU"] + [""] * (adet - 3))
    sonuc = form.puanla([bir, iki])
    assert sum(sum(c.values()) for c in sonuc["tur"].values()) == adet
    assert sonuc["gecersiz_karar"] == [satirlar[2]["kimlik"]]      # "belki" is not a verdict
    assert sonuc["inceleyenler_arasi"] == {"ikisi_de_karar_verdi": 3, "ayni_karar": 1,
                                           "farkli": sorted(s["kimlik"] for s in satirlar[1:3])}
    assert form.main(["puanla", str(bir)]) == 0
    cikti = capsys.readouterr().out
    assert "%" not in cikti and "no accuracy figure" in cikti


def test_kiris_perde_temasi_formda_satir_olur(tmp_path):
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 5
    msp = doc.modelspace()
    for ad in ("KOLON", "KIRIS", "PERDE"):
        doc.layers.add(ad)

    def kutu(x, y, w, h, katman):
        msp.add_lwpolyline([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], close=True, dxfattribs={"layer": katman})
    kutu(0, 0, 40, 40, "KOLON")
    kutu(-80, 500, 200, 25, "PERDE")
    for x in (7.5, 32.5):
        msp.add_line((x, 40), (x, 500), dxfattribs={"layer": "KIRIS"})
    yol = tmp_path / "k.dxf"
    doc.saveas(yol)
    with KatPaftasi(str(yol), birim_zorla="cm", kapsam_onayli=True) as p:
        rapor = json.loads(p.temizle(str(tmp_path / "o.dxf")).to_json())
    temaslar = [t for a in rapor["kiris_adaylari"]
                for t in a["kanitlar"]["uc_destegi"].get("perde_kontur_temas_adaylari", [])]
    satirlar = [s for s in form.satirlar(rapor) if s["tur"] == "KIRIS_PERDE"]
    assert len(temaslar) == len(satirlar) == 1
    assert satirlar[0]["bakilacak_yer"] == "20.00, 500.00" and "not a support" in satirlar[0]["program_ne_dedi"]
    assert set(temaslar[0]["carrier_source_handles"]) <= set(satirlar[0]["handlelar"].split())
