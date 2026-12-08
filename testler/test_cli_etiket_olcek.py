"""Command line on a paper-scale sheet: stop with a hint, run once accepted."""
import os
import subprocess
import sys
from pathlib import Path

from testler.test_etiket_olcek import OLCEK, _pafta

KOK = Path(__file__).resolve().parents[1]


def _calistir(betik, cwd, *arg):
    env = {**os.environ, "PYTHONIOENCODING": "utf-8",
           "PYTHONPATH": os.pathsep.join(filter(None, [str(KOK), os.environ.get("PYTHONPATH")]))}
    return subprocess.run([sys.executable, str(KOK / betik), *arg], cwd=cwd, capture_output=True,
                          text=True, encoding="utf-8", env=env)


def test_kagit_olcekli_pafta_ipucuyla_durur_ve_kabulle_calisir(tmp_path):
    _pafta(tmp_path / "s.dxf", kolon_katmani="PENC3", hatch=False)
    dur = _calistir("temizle.py", tmp_path, "s.dxf", "o.dxf")
    assert dur.returncode != 0
    assert "--etiket-olcegi" in dur.stderr and "1/50" in dur.stderr
    assert not (tmp_path / "o.dxf").exists()

    tamam = _calistir("temizle.py", tmp_path, "s.dxf", "o.dxf", "--etiket-olcegi", "--json")
    assert tamam.returncode == 0, tamam.stderr
    assert "etiket ölçeği kabul edildi: 1/50" in tamam.stderr
    assert '"kolon_sayisi": 8' in tamam.stdout
    assert (tmp_path / "o.dxf").exists()


def test_aks_komutu_acikliklari_cm_yazar(tmp_path):
    import ezdxf

    src = tmp_path / "s.dxf"
    _pafta(src, kolon_katmani="PENC3", hatch=False)
    doc = ezdxf.readfile(src)
    doc.layers.add("AKS")
    for x in (0, 500, 1000):
        doc.modelspace().add_line((x / OLCEK, -0.05), (x / OLCEK, 0.3), dxfattribs={"layer": "AKS"})
    for y in (0, 400):
        doc.modelspace().add_line((-0.05, y / OLCEK), (0.8, y / OLCEK), dxfattribs={"layer": "AKS"})
    doc.saveas(src)
    sonuc = _calistir("aks.py", tmp_path, "s.dxf", "a.dxf", "--etiket-olcegi", "--tek-plan")
    assert sonuc.returncode == 0, sonuc.stderr
    assert "kaynak açıklık X (cm): [500.0, 500.0]" in sonuc.stdout
    assert "kaynak açıklık Y (cm): [400.0]" in sonuc.stdout


def test_cli_file_errors_are_plain_turkish(tmp_path):
    import ezdxf
    from pafta.cli_olcek import hata_metni
    assert hata_metni(FileNotFoundError(2, "No such file", "yok.dxf")) == "Dosya bulunamadı: yok.dxf"
    assert hata_metni(IsADirectoryError(21, "Is a directory", "klasor")).startswith("Bu bir klasör")
    assert hata_metni(OSError("File 'a.txt' is not a DXF file.")).startswith("Dosya bozuk ya da bir DXF çizimi değil")
    assert hata_metni(ezdxf.DXFStructureError("bad")).startswith("Dosya bozuk")
    assert hata_metni(ValueError("başka")) == "başka"
