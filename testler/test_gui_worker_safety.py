"""Platform and safe-cancellation checks for the Qt worker boundary."""

import os
import subprocess
import sys
from pathlib import Path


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
    window._analysis_output_path = str(output)
    window._last_report = object()
    window._last_axis_report = object()
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *args, **kwargs: (str(target), "DXF"))
    window._export_analysis_dxf()
    assert ezdxf.readfile(target).modelspace().query("LINE")
    window.close()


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
    real_readfile = ezdxf.readfile

    def mutate_after_snapshot(path):
        loaded = real_readfile(path)
        source.write_bytes(source.read_bytes() + b"changed")
        return loaded

    monkeypatch.setattr(ezdxf, "readfile", mutate_after_snapshot)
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
