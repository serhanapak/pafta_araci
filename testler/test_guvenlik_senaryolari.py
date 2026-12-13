"""Failure scenarios end to end: a failed write is never shown as a successful analysis.

Disk full and permission denied while the output is written, a Unicode path
with spaces. The source drawing must stay byte-identical, no partial or
temporary output may be left behind, and the desktop window must not keep or
show a report after a failure.
"""
import errno
import hashlib
import os
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import ezdxf
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_gui_ux_duzeltmeleri import _bekle, _plan_dxf, qapp  # noqa: E402,F401


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _disk_dolu(*_a, **_k):
    raise OSError(errno.ENOSPC, "No space left on device")


def test_cikti_yazilirken_disk_dolarsa_analiz_basarisiz_ve_iz_kalmaz(tmp_path, monkeypatch):
    from pafta.kat import KatPaftasi
    src = tmp_path / "plan.dxf"
    _plan_dxf(src)
    once = _sha(src)
    out_dir = tmp_path / "cikti"
    out_dir.mkdir()
    monkeypatch.setattr(ezdxf.document.Drawing, "saveas", _disk_dolu)
    with pytest.raises(OSError) as e:
        with KatPaftasi(str(src), birim_zorla="cm") as kp:
            kp.temizle(str(out_dir / "plan_out.dxf"))
    assert e.value.errno == errno.ENOSPC
    assert list(out_dir.iterdir()) == []                  # no partial file, no temporary file
    assert _sha(src) == once


@pytest.mark.skipif(sys.platform == "win32" or (hasattr(os, "geteuid") and os.geteuid() == 0),
                    reason="POSIX permission bits; root ignores them")
def test_cikti_klasorune_yazma_izni_yoksa_analiz_basarisiz(tmp_path):
    from pafta.kat import KatPaftasi
    src = tmp_path / "plan.dxf"
    _plan_dxf(src)
    once = _sha(src)
    out_dir = tmp_path / "salt_okunur"
    out_dir.mkdir()
    out_dir.chmod(0o500)
    try:
        with pytest.raises(PermissionError):
            with KatPaftasi(str(src), birim_zorla="cm") as kp:
                kp.temizle(str(out_dir / "plan_out.dxf"))
        assert list(out_dir.iterdir()) == []
    finally:
        out_dir.chmod(0o700)
    assert _sha(src) == once


def test_unicode_ve_bosluklu_yolda_analiz(tmp_path):
    from pafta.kat import KatPaftasi
    folder = tmp_path / "çalışma ğüşö İı" / "Proje Ç"
    folder.mkdir(parents=True)
    src = folder / "kat planı ü.dxf"
    _plan_dxf(src)
    once = _sha(src)
    with KatPaftasi(str(src), birim_zorla="cm") as kp:
        rapor = kp.temizle(str(folder / "çıktı ş.dxf"))
    assert (folder / "çıktı ş.dxf").is_file()
    assert sum(1 for e in rapor.to_dict()["dikey_elemanlar"] if e["sinif"] == "KOLON") == 6
    assert _sha(src) == once


def test_arayuzde_disk_dolu_hatasi_basarili_sonuc_gostermez(qapp, tmp_path, monkeypatch):
    from gui.app import MainWindow
    src = tmp_path / "plan ç.dxf"
    _plan_dxf(src)
    once = _sha(src)
    win = MainWindow()
    monkeypatch.setattr(win, "_confirm_memory_for_analysis", lambda: True)
    try:
        win.resize(1200, 800)
        win.show()
        win.open_drawing(str(src))
        _bekle(qapp, lambda: win._load_worker is None and bool(win.records))
        win.unit_combo.setCurrentIndex(win.unit_combo.findData("cm"))
        monkeypatch.setattr(ezdxf.document.Drawing, "saveas", _disk_dolu)
        win._start_analysis(whole_plan=True)
        _bekle(qapp, lambda: win._analysis_worker is None)
        assert win._last_report is None and win._last_axis_report is None
        assert not win.export_result_action.isEnabled()
        cells = [win.results_table.item(r, c).text() for r in range(win.results_table.rowCount())
                 for c in range(5) if win.results_table.item(r, c) is not None]
        assert any("No space left" in text or "ENOSPC" in text or "Errno 28" in text for text in cells), cells
        assert not any(text in ("Finding", "Axis finding") for text in cells)
        assert _sha(src) == once
    finally:
        win._analysis_worker = None
        win.close()
        qapp.processEvents()


def test_tablo_disa_aktarimi_disk_dolunca_yarim_dosya_birakmaz(tmp_path, monkeypatch):
    from gui import tablo
    target = tmp_path / "liste.csv"
    target.write_text("eski içerik", encoding="utf-8")

    def yarim(stream):
        stream.write("yarım satır;")
        stream.flush()
        raise OSError(errno.ENOSPC, "No space left on device")

    with pytest.raises(OSError):
        tablo.atomik_yaz(target, yarim, encoding="utf-8")
    assert target.read_text(encoding="utf-8") == "eski içerik"     # old file untouched
    assert sorted(p.name for p in tmp_path.iterdir()) == ["liste.csv"]   # no temporary left
    tablo.atomik_yaz(target, lambda s: s.write("yeni"), encoding="utf-8")
    assert target.read_text(encoding="utf-8") == "yeni"


@pytest.mark.skipif(sys.platform == "win32", reason="POSIX permission bits")
def test_atomik_yazim_dosya_iznini_degistirmez(tmp_path):
    from gui import tablo
    yeni = tmp_path / "yeni.csv"
    tablo.atomik_yaz(yeni, lambda s: s.write("x"), encoding="utf-8")
    mask = os.umask(0)
    os.umask(mask)
    assert yeni.stat().st_mode & 0o777 == 0o666 & ~mask
    var = tmp_path / "var.csv"
    var.write_text("a", encoding="utf-8")
    var.chmod(0o640)
    tablo.atomik_yaz(var, lambda s: s.write("b"), encoding="utf-8")
    assert var.stat().st_mode & 0o777 == 0o640


def test_atomik_yazim_umask_degistirmez(tmp_path, monkeypatch):
    """Independent audit (2026-12-13): reading the umask with os.umask(0) set it to
    0 for a moment for every thread of the process. The write must never touch it."""
    from gui import tablo
    calls = []
    real = os.umask
    monkeypatch.setattr(os, "umask", lambda mask: (calls.append(mask), real(mask))[1])
    tablo.atomik_yaz(tmp_path / "yeni.csv", lambda s: s.write("x"), encoding="utf-8")
    tablo.atomik_yaz(tmp_path / "yeni.csv", lambda s: s.write("y"), encoding="utf-8")
    assert calls == []
    assert (tmp_path / "yeni.csv").read_text(encoding="utf-8") == "y"
    assert sorted(p.name for p in tmp_path.iterdir()) == ["yeni.csv"]


def test_atomik_yazim_satir_sonlarini_degistirmez(tmp_path):
    """The temporary file is opened in binary mode on every platform: newline=""
    keeps CSV line ends as written (a text-mode descriptor on Windows would
    turn \\n into \\r\\n below Python)."""
    from gui import tablo
    target = tmp_path / "satir.csv"
    tablo.atomik_yaz(target, lambda s: s.write("a;b\r\nc;d\n"), encoding="utf-8", newline="")
    assert target.read_bytes() == b"a;b\r\nc;d\n"
