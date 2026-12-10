"""Hardware probes (gui/donanim.py): parsers, machine class, memory warning.

The live-probe tests run on whatever system executes them, so CI covers the
Linux, Windows and macOS code paths.
"""
import os
import sys

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from gui import donanim as D

GIB = D.GIB


def test_linux_meminfo_is_parsed():
    metin = "MemTotal:        8000000 kB\nMemFree:  100000 kB\nMemAvailable:    3000000 kB\n"
    assert D._meminfo(metin) == (8000000 * 1024, 3000000 * 1024)


def test_old_linux_without_memavailable_uses_free_plus_cache():
    metin = "MemTotal: 4000 kB\nMemFree: 100 kB\nCached: 200 kB\nBuffers: 50 kB\n"
    assert D._meminfo(metin) == (4000 * 1024, 350 * 1024)


def test_macos_vm_stat_is_parsed():
    metin = ("Mach Virtual Memory Statistics: (page size of 16384 bytes)\n"
             "Pages free:                               10.\nPages active:  99.\n"
             "Pages inactive:                           20.\nPages speculative:  5.\n"
             "Pages purgeable:  1.\n")
    assert D._vm_stat(metin) == 36 * 16384
    assert D._vm_stat("nothing") is None


@pytest.mark.parametrize("toplam,cekirdek,sinif", [
    (8 * GIB, 8, "DUSUK"),          # 8 GB machine
    (7.7 * GIB, 4, "DUSUK"),        # 8 GB minus graphics memory
    (32 * GIB, 2, "DUSUK"),         # two cores
    (12 * GIB, 4, "ORTA"),
    (16 * GIB, 4, "ORTA"),
    (16 * GIB, 8, "YUKSEK"),
    (None, 8, "ORTA"),              # memory unknown
])
def test_machine_class(toplam, cekirdek, sinif):
    assert D.Donanim(toplam, None, cekirdek).sinif == sinif


def test_memory_warning_only_when_analysis_does_not_fit():
    # reading added 2 GB -> analysis about 1 GB more
    assert D.analiz_bellek_uyarisi(2 * GIB, 4 * GIB) is None
    gerekli, bos = D.analiz_bellek_uyarisi(2 * GIB, int(1.1 * GIB))
    assert gerekli == GIB and bos == int(1.1 * GIB)
    assert D.analiz_bellek_uyarisi(None, 0) is None
    assert D.analiz_bellek_uyarisi(2 * GIB, None) is None


def test_software_gpu_is_recognised():
    assert D.GpuBilgisi("Mesa", "llvmpipe (LLVM 17)", "4.5").yazilim
    assert D.GpuBilgisi("Microsoft Corporation", "GDI Generic", "1.1").yazilim
    assert not D.GpuBilgisi("Apple", "Apple M3 Pro", "2.1 Metal").yazilim


def test_live_probe_on_this_system():
    bilgi = D.oku()
    assert bilgi.cekirdek >= 1
    if sys.platform in ("linux", "darwin", "win32"):
        toplam, bos = bilgi.toplam_bellek, bilgi.bos_bellek
        assert toplam is not None and toplam > 512 * 1024 ** 2
        assert bos is None or 0 <= bos <= toplam
        surec = D.surec_bellegi()
        assert surec is not None and 1024 ** 2 < surec < toplam
    D.bellegi_birak()  # must never raise


def test_processor_score_is_positive():
    assert D.islemci_olcumu(0.02) > 0


def test_subprocess_probe_uses_loss_tolerant_utf8(monkeypatch):
    captured = {}

    def fake_run(command, **kwargs):
        captured.update(kwargs)
        class Result:
            stdout = "probe output"
        return Result()

    monkeypatch.setattr(D.subprocess, "run", fake_run)
    assert D._calistir("fixture-command") == "probe output"
    assert captured["encoding"] == "utf-8"
    assert captured["errors"] == "replace"


@pytest.fixture(scope="module")
def qapp():
    from PySide6.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


def test_gpu_probe_never_raises(qapp):
    bilgi = D.gpu_bilgisi()
    assert bilgi is None or isinstance(bilgi.aygit, str)


def test_system_check_rows_in_every_language(qapp, tmp_path, monkeypatch):
    monkeypatch.setenv("SCA_AYAR_DOSYASI", str(tmp_path / "ayar.ini"))
    from gui import app
    from gui import dil as arayuz_dili

    pencere = app.MainWindow(None, None)
    try:
        onceki = arayuz_dili.DIL
        for dil in arayuz_dili.DILLER:
            arayuz_dili.DIL = dil
            satirlar = pencere._system_check_rows(measure=False)
            anahtarlar = [k for k, _ in satirlar]
            assert arayuz_dili._t("Processor cores", dil) in anahtarlar
            assert all(d for _, d in satirlar)
    finally:
        arayuz_dili.DIL = onceki
        pencere.close()


def _bekle(app, kosul, s=30):
    import time
    son = time.time() + s
    while time.time() < son and not kosul():
        app.processEvents()
        time.sleep(0.01)
    assert kosul()


def _cizim(yol, kenar):
    import ezdxf
    doc = ezdxf.new()
    doc.modelspace().add_lwpolyline([(0, 0), (kenar, 0), (kenar, kenar), (0, kenar)], close=True)
    doc.saveas(yol)


def test_tight_memory_releases_old_drawing_and_reopens_it_on_failure(qapp, tmp_path, monkeypatch):
    monkeypatch.setenv("SCA_AYAR_DOSYASI", str(tmp_path / "ayar.ini"))
    from gui import app as ga

    monkeypatch.setattr(ga, "_message_box", lambda *a, **k: None)
    eski, bozuk, yeni = tmp_path / "eski.dxf", tmp_path / "bozuk.dxf", tmp_path / "yeni.dxf"
    _cizim(eski, 40)
    _cizim(yeni, 80)
    bozuk.write_text("this is not a drawing")
    w = ga.MainWindow(None)
    bitti = lambda: w._load_worker is None and w._released_for_load is None  # noqa: E731
    try:
        w.open_drawing(str(eski))
        _bekle(qapp, lambda: w._file_path and bitti() and w._doc_for_color is not None)
        monkeypatch.setattr(w, "_memory_is_tight", lambda: True)

        # Failure: the old drawing is let go, then opened again.
        w.open_drawing(str(bozuk))
        assert w._doc_for_color is None and w._released_for_load == w._file_path
        _bekle(qapp, lambda: bitti() and w._doc_for_color is not None)
        assert w._file_path == str(eski) and w.records

        # Success: the new drawing replaces it, nothing is reopened.
        w.open_drawing(str(yeni))
        _bekle(qapp, lambda: bitti() and w._doc_for_color is not None)
        assert w._file_path == str(yeni)
    finally:
        w.close()


def test_roomy_machine_keeps_old_drawing_while_reading(qapp, tmp_path, monkeypatch):
    monkeypatch.setenv("SCA_AYAR_DOSYASI", str(tmp_path / "ayar.ini"))
    from gui import app as ga

    eski, yeni = tmp_path / "eski.dxf", tmp_path / "yeni.dxf"
    _cizim(eski, 40)
    _cizim(yeni, 80)
    w = ga.MainWindow(None)
    try:
        w.open_drawing(str(eski))
        _bekle(qapp, lambda: w._file_path and w._load_worker is None and w._doc_for_color is not None)
        monkeypatch.setattr(w, "_memory_is_tight", lambda: False)
        onceki = w._doc_for_color
        w.open_drawing(str(yeni))
        assert w._doc_for_color is onceki   # unchanged behaviour
        _bekle(qapp, lambda: w._load_worker is None and w._file_path == str(yeni))
    finally:
        w.close()


def test_work_area_menu_names_both_states_and_follows_the_toolbar(qapp, tmp_path, monkeypatch):
    """View > Work area offers Light and Dark; the toolbar toggle keeps them in step."""
    monkeypatch.setenv("SCA_AYAR_DOSYASI", str(tmp_path / "ayar.ini"))
    from gui import app

    pencere = app.MainWindow(None, None)
    try:
        isik, koyu = pencere.work_area_actions[True], pencere.work_area_actions[False]
        assert koyu.isChecked() and not isik.isChecked() and pencere._dark_background
        isik.trigger()
        assert isik.isChecked() and not koyu.isChecked()
        assert pencere.background_action.isChecked() and not pencere._dark_background
        pencere.background_action.setChecked(False)
        assert koyu.isChecked() and not isik.isChecked() and pencere._dark_background
    finally:
        pencere.close()
