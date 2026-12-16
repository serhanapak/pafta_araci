"""Platform and safe-cancellation checks for the Qt worker boundary."""

import os
import subprocess
import sys
import time
from pathlib import Path

import pytest


def test_gui_imports_without_unix_resource_module():
    root = Path(__file__).resolve().parent.parent
    script = r'''
import builtins
original_import = builtins.__import__
def guarded(name, *args, **kwargs):
    if name == "resource":
        raise ModuleNotFoundError("simulated Windows platform")
    return original_import(name, *args, **kwargs)
builtins.__import__ = guarded
from gui.app import _rss_bytes, _rss_mib
assert _rss_bytes() is None
assert _rss_mib(None) == "unavailable"
'''
    env = dict(os.environ, QT_QPA_PLATFORM="offscreen", PYTHONDONTWRITEBYTECODE="1")
    result = subprocess.run(
        [sys.executable, "-c", script], cwd=root, env=env,
        capture_output=True, text=True, timeout=30,
    )
    assert result.returncode == 0, result.stderr


def test_worker_cancel_discards_clean_report_before_axis_stage(monkeypatch, tmp_path):
    from gui.app import AnalysisWorker
    import pafta.kat as kat_module

    calls = []

    class FakeDrawing:
        def __init__(self, *args, **kwargs):
            calls.append("open")

        def __enter__(self):
            return self

        def __exit__(self, *args):
            calls.append("close")

        def temizle(self, output):
            calls.append("clean")
            Path(output).write_text("temporary")
            return object()

        def aks_uret(self, output):
            calls.append("axes")
            return object()

    monkeypatch.setattr(kat_module, "KatPaftasi", FakeDrawing)
    source = tmp_path / "source.dxf"
    source.write_text("unused")
    worker = AnalysisWorker(str(source), (0, 0, 1, 1), "cm")
    worker.request_cancel()
    completed, cancelled = [], []
    worker.completed.connect(completed.append)
    worker.cancelled.connect(lambda: cancelled.append(True))
    worker.run()

    assert calls == ["open", "clean", "close"]
    assert not completed
    assert cancelled == [True]


def test_cad_read_runs_in_worker_and_installs_document_offscreen(tmp_path):
    import ezdxf
    from PySide6.QtCore import QEventLoop, QTimer
    from PySide6.QtWidgets import QApplication
    from gui.app import MainWindow

    app = QApplication.instance() or QApplication([])
    path = tmp_path / "small.dxf"
    doc = ezdxf.new()
    doc.header["$INSUNITS"] = 4
    doc.modelspace().add_line((0, 0), (100, 100), dxfattribs={"layer": "A"})
    doc.saveas(path)
    window = MainWindow()
    loaded = QEventLoop()
    timeout = QTimer()
    timeout.setSingleShot(True)
    timeout.timeout.connect(loaded.quit)
    window.open_drawing(str(path))
    assert window._load_worker is not None and window._load_worker.isRunning()
    timeout.start(5000)
    while window._file_path is None and timeout.isActive():
        app.processEvents()
        QTimer.singleShot(1, loaded.quit)
        loaded.exec()
    assert window._file_path == str(path.resolve())
    assert window._load_metrics["modelspace_entities"] == 1
    window.close()


def test_analysis_dxf_export_uses_separate_target_and_atomic_copy(monkeypatch, tmp_path):
    import hashlib
    import ezdxf
    from PySide6.QtWidgets import QApplication, QFileDialog
    from gui.app import MainWindow

    app = QApplication.instance() or QApplication([])
    source = tmp_path / "source.dxf"
    output = tmp_path / "analysis-temp.dxf"
    target = tmp_path / "exported.dxf"
    doc = ezdxf.new()
    doc.modelspace().add_line((0, 0), (10, 10))
    doc.saveas(source)
    doc.saveas(output)
    window = MainWindow()
    window._file_path = str(source)
    # Results belong to this content (Codex B2: export verifies it on disk).
    window._source_sha256 = hashlib.sha256(source.read_bytes()).hexdigest()
    window._analysis_output_path = str(output)
    window._last_report = object()
    window._last_axis_report = object()
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *args, **kwargs: (str(target), "DXF"))
    window._export_analysis_dxf()
    assert ezdxf.readfile(target).modelspace().query("LINE")
    window.close()


@pytest.mark.parametrize("bicim", ["harf", "sabit_baglanti"])
def test_analysis_dxf_export_never_overwrites_the_source_file(monkeypatch, tmp_path, bicim):
    """Beta 3 independent audit O2: the export target is compared as a file, not as path text.

    On a case-insensitive disk "PLAN.dxf" is "Plan.dxf"; the old ``resolve()`` comparison let
    the atomic replace overwrite the source drawing with the analysis output.
    """
    import hashlib
    import ezdxf
    from PySide6.QtWidgets import QApplication, QFileDialog
    import gui.app as app_module
    from gui.app import MainWindow

    app = QApplication.instance() or QApplication([])
    source = tmp_path / "Plan.dxf"
    output = tmp_path / "analysis-temp.dxf"
    doc = ezdxf.new()
    doc.modelspace().add_line((0, 0), (10, 10))
    doc.saveas(source)
    other = ezdxf.new()
    other.modelspace().add_circle((0, 0), 5)
    other.saveas(output)
    before = source.read_bytes()
    if bicim == "harf":
        target = tmp_path / "PLAN.dxf"
        same_file = target.exists()        # case-insensitive file system (macOS, Windows)
    else:
        target = tmp_path / "link.dxf"
        try:
            os.link(source, target)
        except (OSError, NotImplementedError):
            pytest.skip("hard links are not available on this file system")
        same_file = True
    boxes = []
    monkeypatch.setattr(app_module, "_message_box", lambda *args, **kwargs: boxes.append(args[2:4]))
    window = MainWindow()
    window._file_path = str(source)
    window._source_sha256 = hashlib.sha256(before).hexdigest()
    window._analysis_output_path = str(output)
    window._last_report = object()
    window._last_axis_report = object()
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *args, **kwargs: (str(target), "DXF"))
    window._export_analysis_dxf()
    window.close()
    assert source.read_bytes() == before
    assert bool(boxes) == same_file, boxes


def test_worker_forwards_manual_wall_and_axis_roles(monkeypatch, tmp_path):
    import pafta.kat as kat_module
    from gui.app import AnalysisWorker

    received = {}

    class FakeDrawing:
        def __init__(self, source, **kwargs):
            received.update(kwargs)

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return None

        def temizle(self, output):
            Path(output).write_bytes(b"clean")
            return object()

        def aks_uret(self, output, *, tahmini_aks_uret=False):
            Path(output).write_bytes(b"axes")
            return object()

    monkeypatch.setattr(kat_module, "KatPaftasi", FakeDrawing)
    source = tmp_path / "source.dxf"
    source.write_bytes(b"unused")
    worker = AnalysisWorker(
        str(source), (0, 0, 10, 10), "cm", secimler={"PERDE": ["WALLS"], "AKS": ["GRID"]}
    )
    completed = []
    worker.completed.connect(completed.append)
    worker.run()
    assert received["secimler"] == {"PERDE": ["WALLS"], "AKS": ["GRID"]}
    assert len(completed) == 1
    _, _, output = completed[0]
    assert Path(output).read_bytes() == b"axes"
    worker.release_output()


def test_analysis_worker_discards_result_if_original_changes_during_analysis(monkeypatch, tmp_path):
    from gui.app import AnalysisWorker
    import pafta.kat as kat_module

    source = tmp_path / "source.dxf"
    source.write_bytes(b"unchanged at start")
    expected = __import__("gui.calibration", fromlist=["source_sha256"]).source_sha256(source)

    class MutatingDrawing:
        def __init__(self, *args, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return None

        def temizle(self, output):
            Path(output).write_bytes(b"clean")
            source.write_bytes(b"changed during analysis")
            return object()

        def aks_uret(self, output, **kwargs):
            Path(output).write_bytes(b"axes")
            return object()

    monkeypatch.setattr(kat_module, "KatPaftasi", MutatingDrawing)
    worker = AnalysisWorker(str(source), (0, 0, 1, 1), "cm", expected_sha256=expected)
    completed, failed = [], []
    worker.completed.connect(completed.append)
    worker.failed.connect(failed.append)
    worker.run()

    assert not completed
    assert failed and "changed during analysis" in failed[0]


def test_drawing_loader_rejects_source_changed_after_snapshot(monkeypatch, tmp_path):
    import ezdxf
    from gui.app import DrawingLoadWorker

    source = tmp_path / "source.dxf"
    doc = ezdxf.new()
    doc.modelspace().add_line((0, 0), (1, 1))
    doc.saveas(source)
    import pafta.dxf_onfiltre as onfiltre
    # The loader parses through pafta.dxf_onfiltre.dxf_oku (it skips other
    # applications' XDATA); the source is changed right after that parse.
    real_parse = onfiltre.dxf_oku

    def mutate_after_snapshot(path, *args, **kwargs):
        loaded = real_parse(path, *args, **kwargs)
        source.write_bytes(source.read_bytes() + b"changed")
        return loaded

    monkeypatch.setattr(onfiltre, "dxf_oku", mutate_after_snapshot)
    worker = DrawingLoadWorker(str(source))
    completed, failed = [], []
    worker.completed.connect(completed.append)
    worker.failed.connect(failed.append)
    worker.run()

    assert not completed
    assert failed and "changed while it was being loaded" in failed[0]


def test_window_close_is_deferred_without_blocking_or_terminating_analysis(monkeypatch, tmp_path):
    import threading
    import time
    from PySide6.QtCore import QEventLoop, QTimer
    from PySide6.QtWidgets import QApplication
    from gui.app import AnalysisWorker, MainWindow
    import pafta.kat as kat_module

    app = QApplication.instance() or QApplication([])
    source = tmp_path / "slow-source.dxf"
    source.write_bytes(b"synthetic")
    entered = threading.Event()
    release = threading.Event()

    class SlowDrawing:
        def __init__(self, *args, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return None

        def temizle(self, output):
            entered.set()
            release.wait(2)
            Path(output).write_bytes(b"partial")
            return object()

    monkeypatch.setattr(kat_module, "KatPaftasi", SlowDrawing)
    window = MainWindow()
    window.show()
    worker = AnalysisWorker(str(source), (0, 0, 1, 1), "cm", window)
    window._analysis_worker = worker
    worker.completed.connect(window._analysis_completed)
    worker.failed.connect(window._analysis_failed)
    worker.cancelled.connect(window._analysis_cancelled)
    worker.finished.connect(window._analysis_finished)
    worker.start()
    assert entered.wait(1)

    start = time.perf_counter()
    window.close()
    elapsed = time.perf_counter() - start
    assert elapsed < 0.2
    assert window._close_pending is True
    assert worker.isRunning()
    window._busy_tick()
    assert "Closing after the current read" in window.statusBar().currentMessage()

    release.set()
    deadline = time.monotonic() + 3
    while window._close_pending and time.monotonic() < deadline:
        app.processEvents()
        QTimer.singleShot(1, lambda: None)
        time.sleep(0.002)
    app.processEvents()
    assert window._analysis_worker is None
    assert not window._close_pending
    assert window.isHidden()


def test_column_entity_scan_honors_cancel_promptly():
    import ezdxf
    import pytest
    from pafta.birim import Ayar
    from pafta.hata import AnalizIptalEdildi
    from pafta.kolon import kolonlari_isle

    doc = ezdxf.new()
    for index in range(10_000):
        x = float(index * 10)
        doc.modelspace().add_lwpolyline(
            [(x, 0), (x + 2, 0), (x + 2, 2), (x, 2)], close=True,
            dxfattribs={"layer": "COLUMN"},
        )
    started = time.monotonic()
    with pytest.raises(AnalizIptalEdildi):
        kolonlari_isle(
            doc, doc.modelspace(), ["COLUMN"], Ayar.olustur("cm"), duzelt=False,
            iptal_kontrol=lambda: True,
        )
    assert time.monotonic() - started < 0.5


def test_wall_entity_scan_honors_cancel_promptly():
    import ezdxf
    import pytest
    from pafta.birim import Ayar
    from pafta.hata import AnalizIptalEdildi
    from pafta.perde import perdeleri_isle

    doc = ezdxf.new()
    for index in range(10_000):
        x = float(index * 10)
        doc.modelspace().add_line((x, 0), (x + 2, 0), dxfattribs={"layer": "WALL"})
    started = time.monotonic()
    with pytest.raises(AnalizIptalEdildi):
        perdeleri_isle(
            doc, doc.modelspace(), ["WALL"], Ayar.olustur("cm"), duzelt=False,
            iptal_kontrol=lambda: True,
        )
    assert time.monotonic() - started < 0.5


def test_busy_timer_keeps_cancellation_acknowledgement_visible():
    from PySide6.QtWidgets import QApplication
    from gui.app import MainWindow

    app = QApplication.instance() or QApplication([])
    window = MainWindow()
    window._busy_start("Analysis running in background…")
    window._busy_cancel_requested = True
    window._busy_tick()
    assert "Cancellation requested" in window.statusBar().currentMessage()
    window._busy_stop()
    window.close()


def test_error_log_folder_open_failure_offers_copyable_path(monkeypatch, tmp_path):
    from PySide6.QtGui import QDesktopServices
    from PySide6.QtWidgets import QApplication, QMessageBox
    import gui.app as app_module

    app = QApplication.instance() or QApplication([])
    folder = tmp_path / "error-logs"
    monkeypatch.setattr(app_module.hata_gunlugu, "gunluk_dizini", lambda: folder)
    monkeypatch.setattr(QDesktopServices, "openUrl", lambda _url: False)
    observed = {}

    def fake_exec(box):
        observed["text"] = box.text()
        copy_button = next(button for button in box.buttons() if button.text() == "Copy path")
        box.buttonClicked.emit(copy_button)
        return int(QMessageBox.StandardButton.Ok)

    monkeypatch.setattr(QMessageBox, "exec", fake_exec)
    window = app_module.MainWindow()
    window._open_error_log_folder()
    assert folder.is_dir()
    assert str(folder) in observed["text"]
    assert QApplication.clipboard().text() == str(folder)
    window.close()


@pytest.mark.parametrize("entity_count,losses,expected_status", [
    (12, [], "passed"),
    (4, [], "failed"),
    (12, ["unsupported"], "failed"),
])
def test_bundled_dwg_smoke_reports_fixture_expectation(tmp_path, monkeypatch,
                                                       entity_count, losses, expected_status):
    import json
    import paketleme.dwg_duman_testi as smoke

    source = tmp_path / "synthetic.dwg"
    source.write_bytes(b"synthetic fixture")
    target = tmp_path / "result"

    class Owner:
        def cleanup(self):
            pass

    class Document:
        def modelspace(self):
            return range(entity_count)

    def fake_reader(*_args):
        return Owner(), tmp_path / "converted.dxf", {
            "critical_modelspace_geometry_losses": losses, "status": "ok"
        }, Document()

    monkeypatch.setattr("pafta.dwg_okuyucu._acadsharp_command", lambda: [str(tmp_path / "publish" / "reader.dll")])
    monkeypatch.setattr("pafta.dwg_okuyucu.acadsharp_belge_hazirla", fake_reader)
    assert smoke.kontrol(str(source), str(target)) == (0 if expected_status == "passed" else 1)
    result = json.loads((target / "dwg.json").read_text(encoding="utf-8"))
    assert result["status"] == expected_status
    if expected_status == "failed":
        assert "Synthetic DWG fixture" in result["error"] or "critical geometry losses" in result["error"]


def test_worker_discards_result_if_cancel_arrives_after_axis_stage(monkeypatch, tmp_path):
    import gui.app as app_module
    import pafta.kat as kat_module
    from gui.app import AnalysisWorker

    source = tmp_path / "source.dxf"
    source.write_bytes(b"source")
    real_hash = app_module.source_sha256
    calls = 0
    worker_ref = []

    def hash_and_cancel(path):
        nonlocal calls
        calls += 1
        result = real_hash(path)
        if calls == 4:
            worker_ref[0].request_cancel()
        return result

    class FakeDrawing:
        def __init__(self, *args, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def temizle(self, output):
            Path(output).write_bytes(b"clean")
            return object()

        def aks_uret(self, output, **kwargs):
            Path(output).write_bytes(b"axes")
            return object()

    monkeypatch.setattr(app_module, "source_sha256", hash_and_cancel)
    monkeypatch.setattr(kat_module, "KatPaftasi", FakeDrawing)
    worker = AnalysisWorker(str(source), (0, 0, 1, 1), "cm")
    worker_ref.append(worker)
    completed, cancelled = [], []
    worker.completed.connect(completed.append)
    worker.cancelled.connect(lambda: cancelled.append(True))
    worker.run()
    assert calls == 4
    assert not completed
    assert cancelled == [True]
    assert worker.output_dxf_path is None
    assert worker._temp_owner is None


def test_queued_load_result_is_discarded_when_close_is_pending(monkeypatch):
    from PySide6.QtWidgets import QApplication
    from gui.app import MainWindow

    app = QApplication.instance() or QApplication([])
    window = MainWindow()
    cleaned = []

    class Owner:
        def cleanup(self):
            cleaned.append(True)

    window._close_pending = True
    monkeypatch.setattr(window, "_set_plan_choices", lambda *_: pytest.fail("scene setup after close"))
    window._drawing_loaded_unpaused(("synthetic.dxf", None, Owner(), None, 0, None,
                                    "synthetic-hash", "snapshot.dxf"))
    assert cleaned == [True]
    assert window._reader_tempdir is None
    window._close_pending = False
    window.close()


def test_loader_cancel_during_final_gc_discards_result_and_cleans_snapshot(monkeypatch, tmp_path):
    import ezdxf
    import gui.yukleme as loading

    source = tmp_path / "synthetic.dxf"
    doc = ezdxf.new("R2010")
    doc.modelspace().add_line((0, 0), (1, 1))
    doc.saveas(source)
    original = source.read_bytes()
    worker = loading.DrawingLoadWorker(str(source))
    owners = []
    real_tempdir = loading.tempfile.TemporaryDirectory

    def tempdir(**kwargs):
        owner = real_tempdir(dir=tmp_path, **kwargs)
        owners.append(owner)
        return owner

    display_ready = []
    real_display = loading._collect_display

    def display(*args, **kwargs):
        result = real_display(*args, **kwargs)
        display_ready.append(True)
        return result

    def collect():
        assert display_ready
        worker.request_cancel()

    monkeypatch.setattr(loading.tempfile, "TemporaryDirectory", tempdir)
    monkeypatch.setattr(loading, "_collect_display", display)
    monkeypatch.setattr(loading.gc, "collect", collect)
    completed, failed = [], []
    worker.completed.connect(completed.append)
    worker.failed.connect(failed.append)
    worker.run()
    assert not completed and not failed
    assert display_ready == [True]
    assert worker._reader_owner is None
    assert owners and all(not Path(owner.name).exists() for owner in owners)
    assert source.read_bytes() == original


def test_analysis_worker_refuses_source_changed_between_load_and_analysis(monkeypatch, tmp_path):
    """The drawing shown on screen was loaded from one content; if the file on
    disk differs when the analysis starts, the engine must not run at all:
    results would belong to bytes the user never saw."""
    from gui.app import AnalysisWorker
    from gui.calibration import source_sha256
    import pafta.kat as kat_module

    source = tmp_path / "source.dxf"
    source.write_bytes(b"content shown in the window")
    expected = source_sha256(source)
    source.write_bytes(b"saved again in the CAD program")
    opened = []

    class Drawing:
        def __init__(self, *args, **kwargs):
            opened.append(args)

    monkeypatch.setattr(kat_module, "KatPaftasi", Drawing)
    worker = AnalysisWorker(str(source), (0, 0, 1, 1), "cm", expected_sha256=expected)
    completed, failed = [], []
    worker.completed.connect(completed.append)
    worker.failed.connect(failed.append)
    worker.run()

    assert not opened
    assert not completed
    assert len(failed) == 1
    assert source.read_bytes() == b"saved again in the CAD program"
