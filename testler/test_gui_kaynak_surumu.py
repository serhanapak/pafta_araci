"""Results stay bound to the source version they were computed on (Codex audit B2).

A language change hands the parsed drawing and its results to a new window.
Before the fix the new window compared the carried digest with itself, so a
change of the file after the old window's single check was never seen: the
old report was shown, and exportable, as the result of the file on disk.

Every timing point is reproduced on a small synthetic plan:
T1 right after the hand-over package was made (GUI thread),
T2 while the new window's loader prepares the view,
T3 after the loader finished, before the window accepts its result,
T4 after acceptance, at export time (DXF, CSV, check marks).
Each is run for a changed and for a deleted file. The temporary owners
(snapshot, analysis output) are counted: each is cleaned exactly once and no
folder is left behind.
"""
import gc
import hashlib
import os
import tempfile
import threading
import weakref
from dataclasses import replace
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtCore import QCoreApplication, QEvent
from PySide6.QtWidgets import QApplication

from testler.test_gui_ux_duzeltmeleri import _bekle, _plan_dxf

_ONEKLER = ("sca-drawing-snapshot-", "structural-cad-analysis-")
_BOLGE = (-50.0, -50.0, 1100.0, 500.0)


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


class _Ortam:
    def __init__(self, qapp, tmp_path):
        self.qapp, self.tmp = qapp, tmp_path
        self.sahipler = []
        self.mesajlar = []
        self.pencereler = []
        self.plan = tmp_path / "plan.dxf"
        _plan_dxf(self.plan)
        self.baska = tmp_path / "baska.dxf"
        _plan_dxf(self.baska)
        with open(self.baska, "a", encoding="utf-8") as stream:
            stream.write("999\nanother version\n")
        self.gecici = tmp_path / "gecici"
        self.gecici.mkdir()

    def ozet(self, path=None):
        return hashlib.sha256(Path(path or self.plan).read_bytes()).hexdigest()

    def degistir(self, eylem):
        if eylem == "change":
            self.plan.write_bytes(self.baska.read_bytes())
        else:
            self.plan.unlink()

    def _hazirla(self, win):
        from gui import kontrol
        self.pencereler.append(weakref.ref(win))
        win._confirm_memory_for_analysis = lambda: True
        win._kontrol_deposu = kontrol.KontrolDeposu(self.tmp / "isaretler.json")

    def canli(self):
        return [w for w in (r() for r in self.pencereler) if w is not None]

    def pencere(self, path=None):
        from gui.app import MainWindow
        win = MainWindow()
        self._hazirla(win)
        win.resize(1200, 800)
        win.show()
        win.open_drawing(str(path or self.plan))
        _bekle(self.qapp, lambda: win._load_worker is None and bool(win.records))
        return win

    def analiz(self, win, bolge=None):
        win.unit_combo.setCurrentIndex(win.unit_combo.findData("cm"))
        if bolge is None:
            win._start_analysis(whole_plan=True)
        else:
            win._region_selected(bolge)
            win._start_analysis()
        _bekle(self.qapp, lambda: win._analysis_worker is None)
        assert win._last_report is not None and win._sonuc_surumu is not None
        return win

    def dil_degistir(self, win, kod="de", bekle=True):
        from gui import app as app_module
        from gui import dil
        dil.dil_degistir(kod)
        win._rebuild_in_language()
        new = app_module._OPEN_WINDOWS[-1]
        assert new is not win
        self._hazirla(new)
        if bekle:
            _bekle(self.qapp, lambda: new._load_worker is None)
        return new

    def ertelenenleri_sil(self):
        for _ in range(3):
            QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
            self.qapp.processEvents()
        gc.collect()

    def kapat(self):
        from shiboken6 import isValid
        from gui import app as app_module
        for win in self.canli():
            if isValid(win) and not win.isHidden():
                win.close()
        _bekle(self.qapp, lambda: all(not isValid(w) or w.isHidden() for w in self.canli()), 10)
        for win in list(app_module._OPEN_WINDOWS):
            if any(win is w for w in self.canli()):
                app_module._OPEN_WINDOWS.remove(win)
        self.ertelenenleri_sil()

    def temizlik_dogrula(self):
        """Every temporary owner was cleaned exactly once; nothing is left on disk."""
        assert self.sahipler, "no temporary owner was created"
        assert [o.temizlik for o in self.sahipler] == [1] * len(self.sahipler), \
            [(Path(o.name).name, o.temizlik) for o in self.sahipler]
        assert sorted(p.name for p in self.gecici.iterdir()) == []


@pytest.fixture
def ortam(qapp, tmp_path, monkeypatch):
    from gui import app as app_module
    from gui import dil
    ortam = _Ortam(qapp, tmp_path)
    gercek = tempfile.TemporaryDirectory

    class SayanGecici(gercek):
        def __init__(self, *args, **kwargs):
            if str(kwargs.get("prefix", "")).startswith(_ONEKLER):
                kwargs.setdefault("dir", str(ortam.gecici))
            super().__init__(*args, **kwargs)
            self.temizlik = 0
            if Path(self.name).parent == ortam.gecici:
                ortam.sahipler.append(self)

        def cleanup(self):
            self.temizlik += 1
            super().cleanup()

    monkeypatch.setattr(tempfile, "TemporaryDirectory", SayanGecici)
    monkeypatch.setattr(app_module, "_message_box",
                        lambda icon, parent, title, text, *a, **k: ortam.mesajlar.append((title, text)))
    monkeypatch.setattr(dil, "dili_kaydet", lambda code: None)
    monkeypatch.setattr(app_module, "_install_qt_translation", lambda code: True)
    try:
        yield ortam
    finally:
        dil.dil_degistir("en")
        ortam.kapat()


def _satirlar(win):
    return [tuple(win.results_table.item(r, c).text() if win.results_table.item(r, c) else ""
                  for c in range(5)) for r in range(win.results_table.rowCount())]


def _sonuc_sunulmadi(ortam, win):
    from gui.dil import _t
    assert win._last_report is None and win._last_axis_report is None
    assert win._sonuc_surumu is None and win._analysis_output_owner is None
    assert not win.export_result_action.isEnabled() and not win.export_table_action.isEnabled()
    assert _t("Results carried over") not in [row[1] for row in _satirlar(win)]


# ------------------------------------------------------------------ T1–T3

@pytest.mark.parametrize("eylem", ["change", "delete"])
def test_t1_devir_paketinden_hemen_sonra_degisen_kaynak_sunulmaz(ortam, monkeypatch, eylem):
    from gui.app import MainWindow
    from gui.dil import _t
    old = ortam.analiz(ortam.pencere())
    gercek = MainWindow._devir_paketi

    def sonra_degistir(self):
        paket = gercek(self)
        assert paket is not None and paket.kaynak.sha256 == self._source_sha256
        ortam.degistir(eylem)                      # right after the GUI-thread step
        return paket

    monkeypatch.setattr(MainWindow, "_devir_paketi", sonra_degistir)
    new = ortam.dil_degistir(old)
    _sonuc_sunulmadi(ortam, new)
    discarded = _t("The drawing changed on disk while the language was changed; previous results were discarded.", "de")
    assert new.statusBar().currentMessage() == discarded
    if eylem == "change":
        # The file was read afresh: the window shows what is on disk now.
        assert new._source_sha256 == ortam.ozet() and new._kaynak_surumu.sha256 == ortam.ozet()
        assert new._yuklenen_devir is False
    else:
        assert new._doc_for_color is None and new._source_sha256 is None
        assert [t for t, _ in ortam.mesajlar] == [_t("CAD drawing could not be opened", "de")]
    ortam.kapat()
    ortam.temizlik_dogrula()


@pytest.mark.parametrize("eylem", ["change", "delete"])
def test_t2_gorunum_hazirlanirken_degisen_kaynak_sunulmaz(ortam, monkeypatch, eylem):
    import gui.yukleme as yukleme
    old = ortam.analiz(ortam.pencere())
    gercek = yukleme._collect_display
    cagri = []

    def hazirlarken_degistir(doc, cancelled=lambda: False):
        cagri.append(doc)
        if len(cagri) == 1:
            ortam.degistir(eylem)                  # while the hand-over view is built
        return gercek(doc, cancelled)

    monkeypatch.setattr(yukleme, "_collect_display", hazirlarken_degistir)
    handed = old._doc_for_color
    new = ortam.dil_degistir(old)
    assert cagri[0] is handed                      # the change hit the hand-over itself
    _sonuc_sunulmadi(ortam, new)
    if eylem == "change":
        assert len(cagri) == 2 and cagri[1] is not handed    # read afresh in the same worker
        assert new._doc_for_color is cagri[1] and new._source_sha256 == ortam.ozet()
    else:
        assert len(cagri) == 1 and new._doc_for_color is None
    del handed, cagri
    ortam.kapat()
    ortam.temizlik_dogrula()


@pytest.mark.parametrize("eylem", ["change", "delete"])
def test_t3_kabulden_once_degisen_kaynak_sunulmaz(ortam, monkeypatch, eylem):
    from gui.app import MainWindow
    from gui.dil import _t
    old = ortam.analiz(ortam.pencere())
    digest = old._source_sha256
    gercek = MainWindow._drawing_loaded

    def kabulden_once(self, payload):
        if payload.devir:
            ortam.degistir(eylem)                  # after the loader's check, before acceptance
        return gercek(self, payload)

    monkeypatch.setattr(MainWindow, "_drawing_loaded", kabulden_once)
    new = ortam.dil_degistir(old)
    _sonuc_sunulmadi(ortam, new)
    # The handed-over document is shown (it was verified), its results are not.
    assert new._yuklenen_devir is True and new._source_sha256 == digest
    assert new.statusBar().currentMessage() == _t(
        "The drawing changed on disk while the language was changed; previous results were discarded.", "de")
    ortam.kapat()
    ortam.temizlik_dogrula()


# ------------------------------------------------------------------ T4

def _isaretle(win):
    from gui import kontrol
    table = win.results_table
    row = next(r for r in range(table.rowCount()) if table.item(r, 3).text().strip()
               and table.item(r, 5) is not None)
    table.setCurrentCell(row, 0)
    win._mark_current_result(kontrol.DOGRU)
    assert win._saved_checks()


def _disa_aktar(win, tur, hedef, monkeypatch):
    from gui import app as app_module
    monkeypatch.setattr(app_module.QFileDialog, "getSaveFileName", lambda *a, **k: (str(hedef), ""))
    {"dxf": win._export_analysis_dxf, "csv": win._export_element_list,
     "marks": win._export_check_marks}[tur]()


@pytest.mark.parametrize("dil_degisimi", [True, False], ids=["language-change", "same-window"])
@pytest.mark.parametrize("ilk", ["dxf", "csv", "marks"])
@pytest.mark.parametrize("eylem", ["change", "delete"])
def test_t4_kabulden_sonra_degisen_kaynakta_disa_aktarim_reddedilir(ortam, monkeypatch, eylem, ilk,
                                                                     dil_degisimi):
    from gui.dil import _t
    win = ortam.analiz(ortam.pencere())
    if dil_degisimi:
        win = ortam.dil_degistir(win)
        assert win._last_report is not None and win.export_result_action.isEnabled()
    lang = "de" if dil_degisimi else "en"
    _isaretle(win)
    digest = win._source_sha256
    report = win._last_report
    rows_before = win.results_table.rowCount()
    ortam.degistir(eylem)
    hedefler = {"dxf": ortam.tmp / "hedef.dxf", "csv": ortam.tmp / "hedef.csv", "marks": ortam.tmp / "hedef.json"}
    _disa_aktar(win, ilk, hedefler[ilk], monkeypatch)
    assert [t for t, _ in ortam.mesajlar] == [_t("Export refused", lang)]
    assert digest[:12] in ortam.mesajlar[0][1]
    # The results stay visible, explicitly as the previous version's, read-only.
    assert win._last_report is report and win._sonuc_eski is True
    assert not win.export_result_action.isEnabled() and not win.export_table_action.isEnabled()
    rows = _satirlar(win)
    assert len(rows) == rows_before + 1
    assert rows[-1][:2] == (_t("Source file", lang), _t("Results belong to the previous version", lang))
    assert digest[:12] in rows[-1][4]
    assert digest[:12] in win.statusBar().currentMessage()
    for tur in ("dxf", "csv", "marks"):                 # every other export is refused as well
        _disa_aktar(win, tur, hedefler[tur], monkeypatch)
    assert not any(h.exists() for h in hedefler.values())
    assert not list(ortam.tmp.glob(".hedef*"))           # no half-written temporary file either
    assert win.results_table.rowCount() == rows_before + 1   # one old-version row, not one per attempt
    ortam.kapat()
    ortam.temizlik_dogrula()


def test_t4_kaynak_ayni_kalinca_disa_aktarim_calisir(ortam, monkeypatch):
    import json
    win = ortam.dil_degistir(ortam.analiz(ortam.pencere()))
    _isaretle(win)
    os.utime(ortam.plan)                                # touched, content unchanged
    hedefler = {"dxf": ortam.tmp / "hedef.dxf", "csv": ortam.tmp / "hedef.csv", "marks": ortam.tmp / "hedef.json"}
    for tur, hedef in hedefler.items():
        _disa_aktar(win, tur, hedef, monkeypatch)
    assert ortam.mesajlar == []
    assert hedefler["dxf"].is_file() and hedefler["csv"].is_file()
    assert json.loads(hedefler["marks"].read_text(encoding="utf-8"))["cizim_sha256"] == ortam.ozet()
    assert win._sonuc_eski is False and win.export_result_action.isEnabled()
    ortam.kapat()
    ortam.temizlik_dogrula()


# ------------------------------------------------------------------ control and binding

def test_degismeyen_kaynakta_her_sey_tasinir_diskten_okunmaz(ortam, monkeypatch):
    import pafta.dxf_onfiltre as onfiltre
    from gui.dil import _t
    old = ortam.analiz(ortam.pencere(), bolge=_BOLGE)
    report, axis = old._last_report, old._last_axis_report
    bound, doc, owner = old._sonuc_surumu, old._doc_for_color, old._reader_tempdir
    assert bound.bolge == _BOLGE and bound.sha256 == ortam.ozet() and bound.nesil == old._kaynak_surumu.nesil
    reads = []
    gercek = onfiltre.dxf_oku_ayiklayarak
    monkeypatch.setattr(onfiltre, "dxf_oku_ayiklayarak", lambda *a, **k: (reads.append(a), gercek(*a, **k))[1])
    new = ortam.dil_degistir(old)
    assert reads == []
    assert new._doc_for_color is doc and new._reader_tempdir is owner and new._yuklenen_devir is True
    assert new._last_report is report and new._last_axis_report is axis
    assert new._sonuc_surumu is bound and new._kaynak_surumu.nesil == bound.nesil
    assert new._region_bounds == _BOLGE and new.unit_combo.currentData() == "cm"
    assert new.export_result_action.isEnabled() and new.export_table_action.isEnabled()
    assert _t("Results carried over", "de") in [row[1] for row in _satirlar(new)]
    assert len(ortam.sahipler) == 2                     # snapshot + analysis output; nothing new
    ortam.kapat()
    ortam.temizlik_dogrula()


def test_devredilen_belgenin_nesli_sonuclarinkiyle_ayni_olmali(ortam):
    from gui.dil import _t
    old = ortam.analiz(ortam.pencere())
    # A document that is not the one the results were computed on (generation).
    old._kaynak_surumu = replace(old._kaynak_surumu, nesil=old._kaynak_surumu.nesil + 1000)
    new = ortam.dil_degistir(old)
    _sonuc_sunulmadi(ortam, new)
    assert new.unit_combo.currentData() == "cm"         # the source itself was verified
    assert new.statusBar().currentMessage() == _t(
        "The carried results do not belong to the reopened drawing or analysis region; they were "
        "discarded. Run the analysis again.", "de")
    ortam.kapat()
    ortam.temizlik_dogrula()


def test_geri_yuklenen_bolge_sonuclarin_bolgesi_olmali(ortam):
    old = ortam.analiz(ortam.pencere(), bolge=_BOLGE)
    old._region_bounds = (0.0, 0.0, 600.0, 500.0)       # not the analysed region
    new = ortam.dil_degistir(old)
    assert new._region_bounds == (0.0, 0.0, 600.0, 500.0)
    _sonuc_sunulmadi(ortam, new)
    ortam.kapat()
    ortam.temizlik_dogrula()


def test_snapshot_kaybolunca_taze_okunan_sonuclar_sonraki_devirde_de_tasinir(ortam):
    """Same content, same results: the decision does not flip on the next language change.

    Review of B2: only the snapshot disappeared (e.g. a cleaner of temporary
    files); the loader read the unchanged file afresh and the results were
    accepted on content, but stayed bound to the old load generation, so the
    next hand-over discarded them as "not belonging to the drawing".
    """
    from gui.dil import _t
    old = ortam.analiz(ortam.pencere(), bolge=_BOLGE)
    report, digest = old._last_report, ortam.ozet()
    Path(old._analysis_source_path).unlink()            # the source itself is untouched
    carried = _t("Results carried over to the new language; engine reasons keep the language of the analysis.", "de")
    new = ortam.dil_degistir(old, "de")
    assert new._yuklenen_devir is False                 # the hand-over could not be verified: read afresh
    assert new._last_report is report and new.statusBar().currentMessage() == carried
    assert new._sonuc_surumu.nesil == new._kaynak_surumu.nesil and new._sonuc_surumu.bolge == _BOLGE
    assert new._sonuc_surumu.sha256 == digest
    new2 = ortam.dil_degistir(new, "en")
    assert new2._yuklenen_devir is True                 # this time the hand-over verifies
    assert new2._last_report is report and new2._region_bounds == _BOLGE
    assert new2.statusBar().currentMessage() == _t(
        "Results carried over to the new language; engine reasons keep the language of the analysis.", "en")
    assert new2.export_result_action.isEnabled() and new2.export_table_action.isEnabled()
    assert ortam.ozet() == digest and ortam.mesajlar == []
    ortam.kapat()
    ortam.temizlik_dogrula()


def test_devirde_kaynak_disi_hata_kaynak_degisti_demez(ortam, monkeypatch):
    """A hand-over that fails for another reason (low memory) does not claim the file changed."""
    import gui.yukleme as yukleme
    from gui.dil import _t
    old = ortam.analiz(ortam.pencere())
    digest = ortam.ozet()

    def bellek_yetmez(doc, cancelled=lambda: False):
        raise MemoryError("synthetic")

    monkeypatch.setattr(yukleme, "_collect_display", bellek_yetmez)
    new = ortam.dil_degistir(old)
    _sonuc_sunulmadi(ortam, new)
    assert new._doc_for_color is None
    assert [t for t, _ in ortam.mesajlar] == [_t("CAD drawing could not be opened", "de")]
    assert new.statusBar().currentMessage() == _t(
        "The drawing could not be opened again after the language change; previous results were discarded.", "de")
    assert ortam.ozet() == digest                       # the file really did not change
    ortam.kapat()
    ortam.temizlik_dogrula()


def test_okunamayan_kaynakta_diskte_degisti_denmez(ortam, monkeypatch):
    """Read permission removed after the hand-over package, content unchanged.

    The results are not presented and the owners are cleaned once, but the
    status does not claim the file changed on disk: it could not be read.
    """
    from gui.app import MainWindow
    from gui.dil import _t
    old = ortam.analiz(ortam.pencere())
    digest = ortam.ozet()
    os.chmod(ortam.plan, 0)
    try:
        okunur = os.access(ortam.plan, os.R_OK)
    finally:
        os.chmod(ortam.plan, 0o644)
    if okunur:
        pytest.skip("chmod cannot remove read permission here (Windows or administrator)")
    gercek = MainWindow._devir_paketi

    def sonra(self):
        paket = gercek(self)
        os.chmod(ortam.plan, 0)
        return paket

    monkeypatch.setattr(MainWindow, "_devir_paketi", sonra)
    try:
        new = ortam.dil_degistir(old)
        _sonuc_sunulmadi(ortam, new)
        durum = new.statusBar().currentMessage()
    finally:
        os.chmod(ortam.plan, 0o644)
    assert durum == _t(
        "The drawing could not be opened again after the language change; previous results were discarded.", "de")
    assert [t for t, _ in ortam.mesajlar] == [_t("CAD drawing could not be opened", "de")]
    assert ortam.ozet() == digest
    ortam.kapat()
    ortam.temizlik_dogrula()


def test_ayni_turda_iki_dil_secimi_tek_pencere_kurar(ortam):
    """Two language choices before the queued rebuild runs build one window, in the last language."""
    from shiboken6 import isValid
    from gui import app as app_module
    from gui import dil
    old = ortam.analiz(ortam.pencere())
    report = old._last_report
    app_module._OPEN_WINDOWS.append(old)
    onceki = list(app_module._OPEN_WINDOWS)
    old._choose_language("de")
    old._choose_language("fr")
    _bekle(ortam.qapp, lambda: not isValid(old) or old.isHidden())
    yeni = [w for w in app_module._OPEN_WINDOWS if not any(w is o for o in onceki)]
    assert len(yeni) == 1, len(yeni)
    new = yeni[0]
    ortam._hazirla(new)
    _bekle(ortam.qapp, lambda: new._load_worker is None)
    ortam.ertelenenleri_sil()
    gorunen = [w for w in gc.get_objects()
               if isinstance(w, app_module.MainWindow) and isValid(w) and w.isVisible()]
    assert gorunen == [new]
    assert dil.DIL == "fr" and new._last_report is report
    assert ortam.mesajlar == []
    ortam.kapat()
    ortam.temizlik_dogrula()


def test_kaynak_surumu_parmak_izi_icerikle_birlikte_alinir(tmp_path, monkeypatch):
    from gui import kaynak_surumu as ks
    path = tmp_path / "a.dxf"
    path.write_bytes(b"one")
    digest, iz = ks.dogrulanmis_ozet(path)
    assert digest == hashlib.sha256(b"one").hexdigest() and iz == ks.parmak_izi(path)
    surum = ks.KaynakSurumu(str(path), digest, iz, ks.yeni_nesil())
    assert surum.diskte_ayni()
    gercek = ks.source_sha256

    def okurken_degistir(p):
        value = gercek(p)
        Path(p).write_bytes(b"two!")                 # changed while it was hashed
        return value

    monkeypatch.setattr(ks, "source_sha256", okurken_degistir)
    with pytest.raises(ks.KaynakDegisti):
        ks.dogrulanmis_ozet(path)
    assert not surum.diskte_ayni()
    path.unlink()
    assert not surum.diskte_ayni() and ks.diskteki_ozet(path) is None
    assert ks.yeni_nesil() > surum.nesil


# ------------------------------------------------------------------ lifecycle

def _bekleten_gorunum(monkeypatch):
    """Hold the next view preparation until released (a controlled timing point)."""
    import gui.yukleme as yukleme
    gercek = yukleme._collect_display
    girdi, birak = threading.Event(), threading.Event()

    def bekleten(doc, cancelled=lambda: False):
        if not girdi.is_set():
            girdi.set()
            assert birak.wait(10)
        return gercek(doc, cancelled)

    monkeypatch.setattr(yukleme, "_collect_display", bekleten)
    return girdi, birak


def test_devir_sirasinda_yukleme_iptali(ortam, monkeypatch):
    old = ortam.analiz(ortam.pencere())
    girdi, birak = _bekleten_gorunum(monkeypatch)
    new = ortam.dil_degistir(old, bekle=False)
    assert girdi.wait(10)
    new._load_worker.request_cancel()
    birak.set()
    _bekle(ortam.qapp, lambda: new._load_worker is None)
    _sonuc_sunulmadi(ortam, new)
    assert new._doc_for_color is None and getattr(new, "_carried_state", None) is None
    assert new._pending_region is None
    ortam.kapat()
    ortam.temizlik_dogrula()


def test_devir_sirasinda_pencere_kapatilir(ortam, monkeypatch):
    old = ortam.analiz(ortam.pencere())
    girdi, birak = _bekleten_gorunum(monkeypatch)
    new = ortam.dil_degistir(old, bekle=False)
    assert girdi.wait(10)
    new.close()                                          # deferred: the loader is running
    assert new._close_pending
    birak.set()
    _bekle(ortam.qapp, lambda: new.isHidden() and new._load_worker is None)
    assert new._last_report is None and new._doc_for_color is None
    ortam.kapat()
    ortam.temizlik_dogrula()


def test_kapatmadan_sonra_gelen_gec_yukleme_sonucu_gosterilmez(ortam):
    old = ortam.analiz(ortam.pencere())
    new = ortam.dil_degistir(old, bekle=False)
    worker = new._load_worker
    assert worker.wait(10000)                            # result queued, not yet delivered
    new.close()                                          # loader no longer runs: closes at once
    assert new.isHidden() and new._load_worker is None
    ortam.ertelenenleri_sil()                            # the late signals arrive now
    assert new._doc_for_color is None and not new.records
    assert new._last_report is None and new._reader_tempdir is None
    ortam.kapat()
    ortam.temizlik_dogrula()


def test_kapatmadan_sonra_gelen_gec_analiz_sonucu_gosterilmez(ortam):
    win = ortam.pencere()
    win.unit_combo.setCurrentIndex(win.unit_combo.findData("cm"))
    win._start_analysis(whole_plan=True)
    worker = win._analysis_worker
    assert worker.wait(60000)
    win.close()
    assert win.isHidden() and win._analysis_worker is None
    ortam.ertelenenleri_sil()
    assert win._last_report is None and win._analysis_output_owner is None and win._sonuc_surumu is None
    ortam.kapat()
    ortam.temizlik_dogrula()


@pytest.mark.parametrize("isci", ["load", "analysis"])
def test_iptalden_sonra_gelen_gec_sonuc_gosterilmez(ortam, monkeypatch, isci):
    from gui import app as app_module
    win = ortam.analiz(ortam.pencere()) if isci == "load" else ortam.pencere()
    cls = app_module.DrawingLoadWorker if isci == "load" else app_module.AnalysisWorker
    gercek = cls.run
    yayildi, birak = threading.Event(), threading.Event()

    def run(self):
        gercek(self)                                     # completed is emitted (queued)
        yayildi.set()
        assert birak.wait(10)

    monkeypatch.setattr(cls, "run", run)
    if isci == "load":
        win = ortam.dil_degistir(win, bekle=False)
        assert yayildi.wait(10)
        win._load_worker.request_cancel()
    else:
        win.unit_combo.setCurrentIndex(win.unit_combo.findData("cm"))
        win._start_analysis(whole_plan=True)
        assert yayildi.wait(60)
        win._cancel_analysis()
    birak.set()
    _bekle(ortam.qapp, lambda: win._load_worker is None and win._analysis_worker is None)
    _sonuc_sunulmadi(ortam, win)
    ortam.kapat()
    ortam.temizlik_dogrula()


def test_analiz_iptalinden_sonra_dil_degisimi(ortam):
    win = ortam.pencere()
    win.unit_combo.setCurrentIndex(win.unit_combo.findData("cm"))
    win._start_analysis(whole_plan=True)
    win._cancel_analysis()
    _bekle(ortam.qapp, lambda: win._analysis_worker is None)
    new = ortam.dil_degistir(win)
    _sonuc_sunulmadi(ortam, new)
    assert new.unit_combo.currentData() == "cm" and new._doc_for_color is not None
    ortam.kapat()
    ortam.temizlik_dogrula()


def test_a_b_gecisinde_eski_yukleyicinin_sonucu_yenisinin_yerine_gecmez(ortam):
    win = ortam.pencere()
    win.open_drawing(str(ortam.baska))
    assert win._load_worker.wait(10000)                  # B's result queued, not delivered
    win.open_drawing(str(ortam.plan))                    # A replaces B
    _bekle(ortam.qapp, lambda: win._load_worker is None)
    ortam.ertelenenleri_sil()
    assert Path(win._file_path) == ortam.plan and win._source_sha256 == ortam.ozet()
    assert win._kaynak_surumu.sha256 == ortam.ozet()
    ortam.kapat()
    ortam.temizlik_dogrula()


def test_a_b_gecisi_ve_on_ardisik_dil_degisimi(ortam):
    from ezdxf.document import Drawing
    from shiboken6 import isValid
    from gui import app as app_module
    from gui.dil import DILLER

    def drawings():
        ortam.ertelenenleri_sil()
        return sum(isinstance(o, Drawing) for o in gc.get_objects())

    baseline = drawings()
    win = ortam.pencere()
    docs = [weakref.ref(win._doc_for_color)]
    for path in (ortam.baska, ortam.plan, ortam.baska, ortam.plan):   # A/B switching
        win.open_drawing(str(path))
        _bekle(ortam.qapp, lambda: win._load_worker is None)
        assert win._source_sha256 == ortam.ozet(path) and win._last_report is None
        docs.append(weakref.ref(win._doc_for_color))
    assert drawings() - baseline == 1 and sum(r() is not None for r in docs) == 1
    win = ortam.analiz(win, bolge=_BOLGE)
    report, bound, doc = win._last_report, win._sonuc_surumu, win._doc_for_color
    sahipler = len(ortam.sahipler)
    refs = []
    diller = [d for d in DILLER if d != "en"] + ["en"]
    for index in range(10):
        refs.append(weakref.ref(win))
        win = ortam.dil_degistir(win, diller[index % len(diller)])
        assert win._last_report is report and win._sonuc_surumu is bound
        assert win._doc_for_color is doc and win._region_bounds == _BOLGE
        assert win.unit_combo.currentData() == "cm" and win._source_sha256 == ortam.ozet()
    ortam.ertelenenleri_sil()
    assert app_module._OPEN_WINDOWS[-1] is win
    assert [w for w in app_module._OPEN_WINDOWS if isValid(w) and any(w is c for c in ortam.canli())] == [win]
    assert sum(isValid(w) for w in ortam.canli()) == 1
    assert all(r() is None for r in refs)                 # the replaced windows are gone
    del doc
    assert drawings() - baseline == 1
    assert len(ortam.sahipler) == sahipler               # hand-overs create no new temporary owners
    ortam.kapat()
    ortam.temizlik_dogrula()
