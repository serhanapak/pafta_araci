"""The elapsed-time clock never overwrites a worker's final message.

A worker emits its result (completed, failed, cancelled) and then ``finished``
as two queued signals. The 1 s busy clock used to stop only on ``finished``;
when its timeout arrived between the two, the status bar went back to
"Reading CAD drawing… 0 s" (or "Analysis running…") after the window had
written the result, e.g. "previous results were discarded" after a language
change. The message stayed, because a progress message has no timeout (CI
macOS run of test_gui_kaynak_surumu T1). Each test below fires the clock at
exactly that point, so the outcome does not depend on the machine's speed.
"""
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtWidgets import QApplication

from testler.test_gui_ux_duzeltmeleri import _bekle, _plan_dxf


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def _pencere(qapp, tmp_path):
    from gui.app import MainWindow
    win = MainWindow()
    win._confirm_memory_for_analysis = lambda: True
    win.resize(1200, 800)
    win.show()
    return win


def _sonra_saat(monkeypatch, sinif, ad, kayit):
    """After handler ``ad`` ran, fire the busy clock as a timeout would before ``finished``."""
    gercek = getattr(sinif, ad)

    def sarmal(self, *a, **k):
        sonuc = gercek(self, *a, **k)
        kayit.append(self.statusBar().currentMessage())
        self._busy_tick()
        return sonuc

    monkeypatch.setattr(sinif, ad, sarmal)


def _yuklu(qapp, tmp_path, win):
    plan = tmp_path / "plan.dxf"
    _plan_dxf(plan)
    win.open_drawing(str(plan))
    _bekle(qapp, lambda: win._load_worker is None and bool(win.records))
    return plan


def test_yukleme_sonucu_saat_tarafindan_ezilmez(qapp, tmp_path, monkeypatch):
    from gui.app import MainWindow
    kayit = []
    _sonra_saat(monkeypatch, MainWindow, "_drawing_loaded", kayit)
    win = _pencere(qapp, tmp_path)
    try:
        _yuklu(qapp, tmp_path, win)
        assert kayit, "load result handler did not run"
        assert win.statusBar().currentMessage() == kayit[-1]
    finally:
        win.close()


def test_yukleme_hatasi_saat_tarafindan_ezilmez(qapp, tmp_path, monkeypatch):
    from gui import app as app_module
    from gui.app import MainWindow
    kayit = []
    monkeypatch.setattr(app_module, "_message_box", lambda *a, **k: None)
    _sonra_saat(monkeypatch, MainWindow, "_drawing_load_failed", kayit)
    win = _pencere(qapp, tmp_path)
    try:
        bozuk = tmp_path / "bozuk.dxf"
        bozuk.write_bytes(b"not a drawing\n")
        win.open_drawing(str(bozuk))
        _bekle(qapp, lambda: win._load_worker is None)
        assert kayit, "load failure handler did not run"
        assert win.statusBar().currentMessage() == kayit[-1]
    finally:
        win.close()


@pytest.mark.parametrize("ad", ["_analysis_completed", "_analysis_cancelled"])
def test_analiz_sonucu_saat_tarafindan_ezilmez(qapp, tmp_path, monkeypatch, ad):
    from gui.app import MainWindow
    kayit = []
    _sonra_saat(monkeypatch, MainWindow, ad, kayit)
    win = _pencere(qapp, tmp_path)
    try:
        _yuklu(qapp, tmp_path, win)
        win.unit_combo.setCurrentIndex(win.unit_combo.findData("cm"))
        win._start_analysis(whole_plan=True)
        if ad == "_analysis_cancelled":
            win._analysis_worker.request_cancel()
        _bekle(qapp, lambda: win._analysis_worker is None)
        assert kayit, f"{ad} did not run"
        assert win.statusBar().currentMessage() == kayit[-1]
    finally:
        win.close()
