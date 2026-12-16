"""First-use UX audit (Beta 3, 2026-12-16): one test per fixed defect.

Synthetic input only: the demo plan generator writes into ``tmp_path``.
"""
import errno
import hashlib
import importlib.util
import os
import time
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtCore import QEventLoop, QTimer
from PySide6.QtWidgets import QApplication, QLabel, QMessageBox, QToolBar, QWidget

KOK = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def ayar(tmp_path, monkeypatch):
    monkeypatch.setenv("SCA_AYAR_DOSYASI", str(tmp_path / "ayar.ini"))
    return tmp_path


@pytest.fixture
def window(qapp, ayar):
    from gui.app import MainWindow
    win = MainWindow()
    win.resize(1280, 800)
    yield win
    win.close()


def _bekle(kosul, sure=60.0):
    # A real event loop: QTest.qWait holds the GIL and starves the worker thread.
    t0 = time.time()
    loop = QEventLoop()
    timer = QTimer()
    timer.setInterval(50)
    timer.timeout.connect(lambda: (kosul() or time.time() - t0 > sure) and loop.quit())
    timer.start()
    loop.exec()
    timer.stop()
    assert kosul(), "timed out"


def _dur(sure):
    """Let the event loop run (layout, resize events) for ``sure`` seconds."""
    loop = QEventLoop()
    QTimer.singleShot(int(sure * 1000), loop.quit)
    loop.exec()


def _demo(klasor: Path) -> Path:
    spec = importlib.util.spec_from_file_location("demo_uret", KOK / "ornek_pafta" / "demo" / "uret.py")
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    modul.pafta("TR", klasor)
    return klasor / "demo_TR.dxf"


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _yukle(window, path):
    window.open_drawing(str(path))
    _bekle(lambda: window._doc_for_color is not None
           and not (window._load_worker is not None and window._load_worker.isRunning()))


def test_analiz_eylemleri_cizim_acilmadan_kapali(window, tmp_path):
    actions = window._drawing_actions()
    assert actions and not any(a.isEnabled() for a in actions)
    _yukle(window, _demo(tmp_path))
    assert all(a.isEnabled() for a in actions)


def test_tum_cizim_bolge_etiketi_ve_tek_tik_disa_aktarim(window, tmp_path, monkeypatch):
    import gui.app as app_modul
    proje = tmp_path / "Proje klasörü ğüşİıçö"
    proje.mkdir()
    kaynak = _demo(proje)
    once = _sha(kaynak)
    _yukle(window, kaynak)
    window.analyze_whole_action.trigger()
    _bekle(lambda: window._last_report is not None and window._analysis_worker is None)
    # Audit #9: no earlier region overlay, the label still names the scope used.
    assert window.region_label.text() == "Region: whole drawing (single floor plan)"
    # The export is one toolbar click away and enabled now.
    assert any(window.export_result_action in tb.actions() for tb in window.findChildren(QToolBar))
    assert window.export_result_action.isEnabled()
    istenen = {}

    def kaydet(parent, title, start, flt, *a, **k):
        istenen["start"] = start
        return str(Path(start)), flt
    monkeypatch.setattr(app_modul.QFileDialog, "getSaveFileName", kaydet)
    window.export_result_action.trigger()
    # The dialog starts beside the drawing, not in the home folder.
    assert Path(istenen["start"]).parent == proje
    cikti = proje / "demo_TR.analysis.dxf"
    assert cikti.is_file() and _sha(kaynak) == once
    # The next export starts in the folder used last.
    window._remember_export_folder(tmp_path / "x.dxf")
    assert Path(window._export_start("a.csv")).parent == tmp_path


def test_disk_dolu_mevcut_ciktiyi_korur_ve_ev_klasorunu_gizler(window, tmp_path, monkeypatch):
    import gui.app as app_modul
    kaynak = _demo(tmp_path)
    once = _sha(kaynak)
    _yukle(window, kaynak)
    window.analyze_whole_action.trigger()
    _bekle(lambda: window._last_report is not None and window._analysis_worker is None)
    hedef = tmp_path / "eski.analysis.dxf"
    hedef.write_text("previous output")
    monkeypatch.setattr(app_modul.QFileDialog, "getSaveFileName", lambda *a, **k: (str(hedef), ""))

    def dolu(src, dst, *a, **k):
        raise OSError(errno.ENOSPC, "No space left on device", str(Path.home() / "gizli" / "x.tmp"))
    monkeypatch.setattr(app_modul.shutil, "copyfile", dolu)
    kutular = []
    monkeypatch.setattr(app_modul, "_message_box",
                        lambda icon, parent, title, text, *a, **k: kutular.append((title, text)) or QMessageBox.StandardButton.Ok)
    window.export_result_action.trigger()
    assert len(kutular) == 1
    title, text = kutular[0]
    assert title == "Export failed"
    assert text.startswith("Not enough free disk space")
    assert str(Path.home()) not in text and "~" in text and "OSError" not in text
    assert hedef.read_text() == "previous output"           # existing output kept
    assert not list(tmp_path.glob(".eski.analysis.dxf.*"))  # no temporary left behind
    assert _sha(kaynak) == once


@pytest.mark.parametrize("hata,bas", [
    (OSError(errno.ENOSPC, "No space left on device"), "Not enough free disk space"),
    (PermissionError(errno.EACCES, "Permission denied"), "No permission to write"),
    (OSError(errno.EROFS, "Read-only file system"), "No permission to write"),
    (FileNotFoundError(errno.ENOENT, "No such file or directory"), "The folder does not exist"),
    (OSError(errno.EIO, "Input/output error"), "The file could not be written."),
])
def test_yazma_hatasi_nedeni_once_soyler(qapp, hata, bas):
    from gui.app import _write_error_text
    hata.filename = str(Path.home() / "Proje" / "çıktı.dxf")
    text = _write_error_text(hata)
    assert text.startswith(bas)
    assert "~/Proje/çıktı.dxf" in text.replace(os.sep, "/") and str(Path.home()) not in text


def test_durum_cubugu_birimi_sozcuk_ortasinda_kesilmez(window):
    window.show()
    uzun = "UNIT: cm · Automatic geometry-based selection · Automatic geometry choice; header recognized"
    window._set_unit_status(uzun + " · DXF $INSUNITS=5", warning=False)
    label = window.unit_status_statusbar
    label.resize(200, label.height())
    assert label.text() == uzun                        # full text for callers and tooltips
    painted = QLabel.text(label)
    assert painted.endswith("…") and len(painted) < len(uzun)
    assert label.minimumSizeHint().width() < 200       # small windows: no overlap with the region label


def test_kucuk_pencerede_durum_cubugu_ust_uste_binmez(window, qapp):
    window.resize(700, 500)
    window.show()
    window._set_unit_status("EINHEIT: cm · Automatische geometriebasierte Wahl · Automatische Geometriewahl; "
                            "Kopfzeile erkannt · DXF $INSUNITS=5", warning=False)
    window.region_label.setText("Bereich: gesamte Zeichnung (ein Grundriss)")
    window.doc_label.setText("AC1027 · INSUNITS=5 · 12.345 angezeigt · ACadSharp")
    window.coords_label.setText("X 123.456,789   Y 98.765,432   (Zeichnungs-Rohwerte)")
    _dur(0.3)
    labels = [window.coords_label, window.unit_status_statusbar, window.region_label, window.doc_label]
    rects = sorted((lbl.geometry().x(), lbl.geometry().right(), lbl) for lbl in labels)
    for (_x0, right, _a), (x1, _r, _b) in zip(rects, rects[1:]):
        assert right < x1                                  # no label painted over its neighbour
    unit = window.unit_status_statusbar
    assert unit.isVisible() and unit.width() >= unit.minimumSizeHint().width() > 0
    assert QLabel.text(unit).startswith("EINHEIT: cm")     # the unit itself stays readable
    for lbl in labels:
        if QLabel.text(lbl) != lbl.text():
            assert QLabel.text(lbl).endswith("…")
            if lbl is not unit:
                assert lbl.toolTip() == lbl.text()         # full text on hover


def test_ozellik_degerleri_python_yazimi_gostermez(qapp):
    from gui.bicim import _format_property
    assert _format_property(None) == "—"
    assert _format_property(True) == "Yes" and _format_property(False) == "No"
    assert _format_property([]) == "—" and _format_property({}) == "—" and _format_property("  ") == "—"
    assert _format_property("KOSULLU_OLCEK_HIPOTEZI") == "Conditional scale hypothesis"
    assert _format_property("GEOMETRIK_CIFT") == "Paired line geometry"
    assert _format_property("cm") == "cm" and _format_property("S1 40/40") == "S1 40/40"
    assert _format_property({"a": None, "b": False}) == "a: —; b: No"
    # Unknown codes are not half-translated; nested values are drawing data and stay as stored.
    assert _format_property("SOME_UNKNOWN_CODE") == "SOME_UNKNOWN_CODE"
    assert _format_property({"katman": "KOLON", "durum": "BELIRSIZ"}) == "katman: KOLON; durum: BELIRSIZ"
    assert _format_property(["KOLON", "T"]).count("KOLON") == 1
    assert _format_property("KOLON", codes=False) == "KOLON"


def test_ozellik_paneli_katman_adini_ve_teknik_kodu_degistirmez(window):
    from PySide6.QtCore import Qt
    window._append_result_row("Vertical geometry", "Vertical candidate 001", "", "1A", "",
                              properties={"Layer": "KOLON", "Grid label": "T",
                                          "Technical finding code": "GEOMETRIK_CIFT",
                                          "Measurement confidence": "KESIN",
                                          "Physical beam verified": False,
                                          "Drawing-derived section dimensions": None})
    row = window.results_table.rowCount() - 1
    assert window.results_table.item(row, 0).data(Qt.ItemDataRole.UserRole)["Layer"] == "KOLON"
    window._show_result_properties(row)
    shown = {window.properties.item(r, 0).text(): window.properties.item(r, 1).text()
             for r in range(window.properties.rowCount())}
    assert shown["Layer"] == "KOLON"                            # not "Column candidate"
    assert shown["Grid label"] == "T"                           # not "T-shaped contour"
    assert shown["Technical finding code"] == "GEOMETRIK_CIFT"  # the raw code row stays raw
    assert shown["Measurement confidence"] == "Exact geometry measurement"
    assert shown["Physical beam verified"] == "No"
    assert shown["Drawing-derived section dimensions"] == "—"
    assert window.properties.item(0, 0).toolTip() == window.properties.item(0, 0).text()


def test_ozellik_degerleri_her_dilde_cevrilir(qapp):
    from gui import dil as arayuz_dili
    from gui.bicim import _FRIENDLY_CACHE, _format_property
    eski = arayuz_dili.DIL
    try:
        beklenen = {"tr": "Evet", "de": "Ja", "fr": "Oui", "it": "Sì", "es": "Sí", "sv": "Ja"}
        for kod, evet in beklenen.items():
            arayuz_dili.DIL = kod
            _FRIENDLY_CACHE.pop(kod, None)
            assert _format_property(True) == evet
            assert _format_property("KOSULLU_OLCEK_HIPOTEZI") != "Conditional scale hypothesis"
    finally:
        arayuz_dili.DIL = eski


def test_kisayol_tuslari_rakam_ve_echap_tus_olarak_gorunur(qapp):
    from gui.bicim import _KEYCAP
    for key in ("Ctrl+1", "Ctrl+0", "Strg+2", "Échap", "Esc", "F3", "Shift+F3", "+", "−"):
        assert _KEYCAP.fullmatch(key), key
    for mouse in ("Mouse wheel", "Double-click a result", "Molette"):
        assert not _KEYCAP.fullmatch(mouse)


def test_almanca_tek_kisayol_yazimi(qapp):
    from gui.dil_de import DE
    assert not [v for v in DE.values() if "Ctrl+" in v]
    assert "Ctrl+" not in (KOK / "gui" / "kilavuz" / "kilavuz_de.md").read_text(encoding="utf-8")


def test_gunluk_ev_klasorunu_ve_cizim_adini_gizler(qapp):
    from gui import gunluk
    ev = str(Path.home())
    yol = os.path.join(ev, "İş Projeleri", "Ada 12 parsel ğ.dxf")
    gunluk.acik_dosya_bildir(yol)
    metin = gunluk.gizle(f"File {yol!r} failed; other {os.path.join(ev, 'x.txt')}")
    assert ev not in metin and "Ada 12 parsel" not in metin
    assert "<drawing>" in metin and "~" in metin


@pytest.mark.parametrize("ad,icerik,bas", [
    ("notlar.txt", b"text", "Only DXF and DWG drawings are supported\n\nChoose a .dxf or .dwg file"),
    ("bos.dxf", b"", "The file is empty (0 bytes)."),
    ("resim.dxf", b"\x89PNG\r\n\x1a\n" + b"\0" * 200, "The file is damaged or is not a DXF drawing."),
])
def test_yanlis_bos_bozuk_dosya_anlasilir_mesaj(window, tmp_path, monkeypatch, ad, icerik, bas):
    import gui.app as app_modul
    yol = tmp_path / ad
    yol.write_bytes(icerik)
    kutular = []
    monkeypatch.setattr(app_modul, "_message_box",
                        lambda icon, parent, title, text, *a, **k: kutular.append(text) or QMessageBox.StandardButton.Ok)
    window.open_drawing(str(yol))
    _bekle(lambda: window._load_worker is None and bool(kutular))
    assert kutular[0].startswith(bas)
    # the temporary read-only copy ("…/sca-drawing-snapshot-…/source.dxf") is never named
    assert "sca-drawing-snapshot" not in kutular[0] and "ValueError" not in kutular[0]
    assert yol.read_bytes() == icerik
    assert not any(a.isEnabled() for a in window._drawing_actions())


def test_cokme_gunlugu_sonraki_acilista_ev_klasorunu_gizler(tmp_path):
    from gui import gunluk
    ev = str(Path.home())
    yol = tmp_path / "cokme.log"
    frame = os.path.join(ev, "AppData", "Local", "Programs", "SCA", "_internal", "gui", "app.py")
    yol.write_text(f'Fatal Python error: Segmentation fault\n  File "{frame}", line 12 in run\n', encoding="utf-8")
    gunluk.cokme_gunlugunu_temizle(yol)
    metin = yol.read_text(encoding="utf-8")
    assert ev not in metin and "Segmentation fault" in metin
    assert os.path.join("~", "AppData") in metin
    gunluk.cokme_gunlugunu_temizle(tmp_path / "yok.log")   # a missing log is not an error


@pytest.mark.parametrize("kod,beklenen", [("en", "columns"), ("de", "Stützen"), ("tr", "Kolonlar")])
def test_ipucunda_etiket_buyuk_harfini_korur(qapp, kod, beklenen):
    from gui import dil as arayuz_dili
    from gui.app import _label_in_sentence
    eski = arayuz_dili.DIL
    try:
        arayuz_dili.DIL = kod
        assert _label_in_sentence(arayuz_dili._t("Columns")) == beklenen
    finally:
        arayuz_dili.DIL = eski


@pytest.mark.parametrize("kod", ["tr", "en", "de", "fr", "it", "es", "sv"])
def test_arayuz_cumlesinde_rapor_anahtari_yok(qapp, kod):
    from gui import dil
    metin = dil._t("One record per source geometry across every result list", dil=kod)
    assert "belirsiz_" not in metin and "report keys" not in metin.lower()


def test_hizli_baslangic_menu_adini_yalniz_menu_yolunda_kalin_yazar(qapp):
    from gui.bicim import _quick_start_html
    sayfa = _quick_start_html("1. Öffnen Sie eine DWG-Datei.\n2. Bei einer Datei mit nur einem Grundriss …\n"
                              "3. Datei → Bauteilliste exportieren (CSV)", ("Bauteilliste exportieren (CSV)…",),
                              menus=("Datei",))
    assert sayfa.count("<b>Datei</b>") == 1 and "<b>Datei</b> →" in sayfa
    assert "DWG-Datei." in sayfa and "einer Datei mit" in sayfa


@pytest.mark.parametrize("kod", ["tr", "en", "de", "fr", "it", "es", "sv"])
def test_hizli_baslangic_tek_plan_yolu_ile_baslar(qapp, kod, monkeypatch):
    from gui import dil
    from gui.app import MainWindow
    shown = {}
    monkeypatch.setattr(MainWindow, "_show_help_page", lambda self, title, html: shown.setdefault("html", html))
    monkeypatch.setattr(dil, "DIL", kod)
    win = MainWindow()
    try:
        win._show_quick_start()
    finally:
        win.close()
    html = shown["html"]
    step2 = html.split("<li", 3)[2]
    import html as _html
    whole = _html.escape(dil._t("Whole drawing = one plan", dil=kod))
    region = _html.escape(dil._t("1 · Select region", dil=kod))
    assert step2.index(whole) < step2.index(region)      # the single-plan action comes first
    assert html.count(f"<b>{dil._t('File', dil=kod)}</b>") <= 1


def test_birim_ve_kalibrasyon_durmasi_sinif_adi_ve_ingilizce_sozcuk_gostermez(window):
    from gui.app import _without_class_name
    assert _without_class_name("BirimBelirsizHatasi: birim belirlenemedi") == "birim belirlenemedi"
    assert _without_class_name("KeyError: 'x'") == "'x'"
    assert _without_class_name("Region: whole drawing") == "Region: whole drawing"

    class Worker:
        sheet_type_hint = None
        label_scale_suggestion = None
        cluster_scale_suggestions = []
        unit_result = None

    window._analysis_worker = Worker()
    try:
        window._analysis_failed("BirimBelirsizHatasi: Kalibrasyon referansları çelişiyor")
        cells = [window.results_table.item(0, c).text() for c in range(5)]
        assert cells[2] == "Calibration invalid" and "BirimBelirsizHatasi" not in cells[4]
        window._analysis_failed("BirimBelirsizHatasi: birim belirlenemedi")
        cells = [window.results_table.item(0, c).text() for c in range(5)]
        assert cells[2] == "Unit ambiguous" and "BirimBelirsizHatasi" not in cells[4]
        assert cells[4].endswith("birim belirlenemedi")
    finally:
        window._analysis_worker = None


@pytest.mark.parametrize("kod,beklenen", [("de", "ohne Einheit"), ("tr", "birimsiz"), ("en", "unitless")])
def test_baslik_birimi_adi_cevrilir(qapp, kod, beklenen):
    from gui import dil as arayuz_dili
    from gui.bicim import _header_unit
    eski = arayuz_dili.DIL
    try:
        arayuz_dili.DIL = kod
        assert _header_unit(0) == beklenen and _header_unit(5) == "cm"
    finally:
        arayuz_dili.DIL = eski


def test_kilavuz_arayuzun_sozcugunu_kullanir():
    from gui import dil
    fr = (KOK / "gui" / "kilavuz" / "kilavuz_fr.md").read_text(encoding="utf-8")
    es = (KOK / "gui" / "kilavuz" / "kilavuz_es.md").read_text(encoding="utf-8")
    assert f"| Ctrl+F | {dil._t('Search results', dil='fr')} |" in fr
    assert f"| + / − | {dil._t('Zoom in', dil='es')} / {dil._t('Zoom out', dil='es').lower()} |" in es
    assert "Ampliar" not in es


def _ust_uste_binmez(widgets):
    rects = sorted((w.geometry().x(), w.geometry().right()) for w in widgets if w.isVisible())
    for (_x0, right), (x1, _r) in zip(rects, rects[1:]):
        assert right < x1


def test_durum_mesaji_gorunur_ve_koordinatlarin_yerini_alir(window):
    """Progress, hints and export results must be readable in the status bar.

    The coordinates were the first permanent widget, with stretch; Qt paints a
    temporary message only left of the first permanent widget, so the message
    area was 0 px wide and no message was ever visible.
    """
    window.show()
    bar = window.statusBar()
    bar.clearMessage()
    _dur(0.2)
    assert window.coords_label.isVisible() and not window.message_label.isVisible()
    ilerleme = "Analysis running in background… · Beams · 12 s"
    bar.showMessage(ilerleme)
    _dur(0.2)
    assert window.message_label.isVisible() and not window.coords_label.isVisible()
    assert QLabel.text(window.message_label) == ilerleme      # the whole progress text is painted
    # Qt's own message area (left of the first permanent widget) stays empty:
    # the text is painted once, by the label.
    ilk = min(w.geometry().x() for w in bar.findChildren(QWidget) if w.isVisible() and w.parent() is bar)
    assert ilk - 2 <= 6
    uzun = "Loaded read-only · 0.24s · " + "Next: choose the unit, then Analysis → Select analysis region. " * 4
    bar.showMessage(uzun)
    _dur(0.2)
    assert QLabel.text(window.message_label).endswith("…")   # elided, never cut mid-letter
    assert window.message_label.toolTip() == uzun              # whole text on hover
    bar.clearMessage()
    _dur(0.2)
    assert window.coords_label.isVisible() and not window.message_label.isVisible()


def test_kucuk_pencerede_durum_mesaji_ve_iptal_dugmesi_okunur(window):
    window.resize(700, 500)
    window.show()
    window._set_unit_status("EINHEIT: cm · Automatische geometriebasierte Wahl · Automatische Geometriewahl; "
                            "Kopfzeile erkannt · DXF $INSUNITS=5", warning=False)
    window.region_label.setText("Bereich: gesamte Zeichnung (ein Grundriss)")
    window.doc_label.setText("AC1027 · INSUNITS=5 · 12.345 angezeigt · ACadSharp")
    window.cancel_analysis_button.show()
    window.statusBar().showMessage("Analyse läuft im Hintergrund… · Balken · 12 s")
    _dur(0.3)
    mesaj = window.message_label
    assert mesaj.isVisible() and mesaj.width() >= mesaj.minimumSizeHint().width() > 0
    assert QLabel.text(mesaj).startswith("Analyse")
    dugme = window.cancel_analysis_button
    assert dugme.isVisible() and dugme.width() >= dugme.sizeHint().width()   # "Cancel analysis" never cut
    _ust_uste_binmez([mesaj, dugme, window.unit_status_statusbar, window.region_label, window.doc_label])


def test_ilerleme_mesaji_is_bitince_kalmaz_sonuc_mesaji_kalir(window):
    window.show()
    bar = window.statusBar()
    window._busy_start("Reading CAD drawing…")
    bar.showMessage("Reading CAD drawing…")
    window._busy_tick()
    assert bar.currentMessage().startswith("Reading CAD drawing…")
    window._busy_stop()                      # e.g. a read cancelled without a result
    assert bar.currentMessage() == ""
    _dur(0.1)
    assert window.coords_label.isVisible()
    window._busy_start("Analysis running in background…")
    window._busy_tick()
    bar.showMessage("Analysis DXF exported: x.dxf", 8000)   # a result written over the progress
    window._busy_stop()
    assert bar.currentMessage() == "Analysis DXF exported: x.dxf"


def test_iptal_dugmesi_analiz_surerken_gorunur_bilgi_mesajlari_sureli(window, tmp_path, monkeypatch):
    window.show()
    bar = window.statusBar()
    kayit = []
    gercek = bar.showMessage

    def kaydet(text, timeout=0):
        kayit.append((text, timeout))
        gercek(text, timeout)
    monkeypatch.setattr(bar, "showMessage", kaydet)
    dugme = window.cancel_analysis_button
    assert dugme.isHidden()
    _yukle(window, _demo(tmp_path))
    window.analyze_whole_action.trigger()
    assert not dugme.isHidden() and dugme.isEnabled()
    assert dugme.defaultAction() is window.cancel_analysis_action
    _bekle(lambda: window._last_report is not None and window._analysis_worker is None)
    assert dugme.isHidden()
    window._show_properties(window.records[0])
    assert kayit
    ilerleme = ("Reading CAD drawing…", "Analysis running in background…")
    for text, timeout in kayit:
        # Anything but a progress message ends, and the coordinates come back.
        assert text.startswith(ilerleme) or timeout > 0, text
    assert not bar.currentMessage().startswith(ilerleme)


@pytest.mark.parametrize("kod", ["en", "de"])
def test_dar_durum_cubugunda_ilerleme_saati_gorunur(window, kod, monkeypatch):
    import re
    from gui import dil as arayuz_dili
    monkeypatch.setattr(arayuz_dili, "DIL", kod)
    window.resize(700, 500)
    window.show()
    window.cancel_analysis_button.show()
    window._busy_start(arayuz_dili._t("Analysis running in background…"))
    window._busy_started -= 12
    window._analysis_stage("kiris")
    _dur(0.2)
    painted = QLabel.text(window.message_label)
    assert "…" in painted[1:-1]                             # elided in the middle …
    assert re.search(r"1\d s$", painted), painted           # … so the running clock stays visible
    assert window.message_label.toolTip() == window.statusBar().currentMessage()
    window._busy_stop()
    window.statusBar().showMessage("Next: " + "choose the unit, then analyse the plan. " * 4)
    _dur(0.2)
    assert QLabel.text(window.message_label).endswith("…")   # other messages keep their beginning


@pytest.mark.parametrize("kod", ["tr", "en", "de", "fr", "it", "es", "sv"])
def test_kilavuz_esc_ile_analiz_iptali_vaat_etmez(kod):
    """Esc cancels a region selection or a calibration pick, never a running analysis.

    Every guide said "Cancel analysis (Esc)"; Esc never cancelled one. The
    guide now names the status-bar button and the Analysis menu.
    """
    from gui import dil
    metin = (KOK / "gui" / "kilavuz" / f"kilavuz_{kod}.md").read_text(encoding="utf-8")
    iptal = dil._t("Cancel analysis", dil=kod)
    assert f"**{iptal}** (Esc)" not in metin and f"**{iptal}** (Échap)" not in metin
    assert f"{dil._t('Analysis', dil=kod)} → {iptal}" in metin
    esc = [s for s in metin.splitlines() if s.startswith(("| Esc |", "| Échap |"))]
    assert len(esc) == 1 and dil._t("Analysis", dil=kod).lower() not in esc[0].lower()


def test_yazma_hatasi_gizli_gecici_dosyayi_degil_secilen_dosyayi_adlandirir(qapp, tmp_path):
    from gui.app import _write_error_text
    hedef = tmp_path / "çıktı.analysis.dxf"
    gecici = PermissionError(errno.EACCES, "Permission denied", str(tmp_path / ".çıktı.analysis.dxf.d2cfohs2.tmp"))
    metin = _write_error_text(gecici, hedef)
    assert metin.startswith("No permission to write")
    assert str(hedef) in metin and ".tmp" not in metin
    # Another file's path is the real clue and is kept.
    baska = FileNotFoundError(errno.ENOENT, "No such file or directory", str(tmp_path / "kaynak.dxf"))
    assert str(tmp_path / "kaynak.dxf") in _write_error_text(baska, hedef)


def test_salt_okunur_klasorde_disa_aktarma_hatasi_secilen_dosyayi_adlandirir(window, tmp_path, monkeypatch):
    import gui.app as app_modul
    _yukle(window, _demo(tmp_path))
    window.analyze_whole_action.trigger()
    _bekle(lambda: window._last_report is not None and window._analysis_worker is None)
    klasor = tmp_path / "salt okunur"
    klasor.mkdir()
    hedef = klasor / "plan.analysis.dxf"
    monkeypatch.setattr(app_modul.QFileDialog, "getSaveFileName", lambda *a, **k: (str(hedef), ""))
    kutular = []
    monkeypatch.setattr(app_modul, "_message_box",
                        lambda icon, parent, title, text, *a, **k: kutular.append(text) or QMessageBox.StandardButton.Ok)
    klasor.chmod(0o555)
    try:
        window.export_result_action.trigger()
    finally:
        klasor.chmod(0o755)
    if not kutular:
        pytest.skip("this account can write into a read-only folder (e.g. root)")
    assert kutular[0].startswith("No permission to write")
    assert str(hedef) in kutular[0] and ".tmp" not in kutular[0]
    assert not hedef.exists() and not list(klasor.iterdir())


def test_yukleme_hatasi_gecici_kopya_yolunu_tirnagiyla_degistirir(qapp):
    from gui.yukleme import _load_error_text
    exc = OSError("cannot read '/var/folders/x/T/sca-drawing-snapshot-ab12/source.dxf': broken")
    metin = _load_error_text(exc, "Plan ğü.dxf")
    assert "'Plan ğü.dxf'" in metin and "sca-drawing-snapshot" not in metin


def test_birim_kutusu_metnine_gore_genislik_alir(window):
    window.resize(1600, 900)
    window.show()
    tam = "UNIT UNVERIFIED · DXF $INSUNITS=5 (cm); header metadata does not verify physical units"
    window._set_unit_status(tam, warning=True)
    _dur(0.2)
    unit = window.unit_status_statusbar
    assert QLabel.text(unit) == unit.text()                   # room enough: nothing elided
    assert unit.width() <= unit.sizeHint().width() + 2        # the orange box fits its text
    assert unit.toolTip() == tam                              # whole unit text on hover
    assert window.coords_label.width() > unit.width()         # free width goes to coordinates/messages


def test_yukleme_hatasi_sinif_adini_bir_kez_yazar(qapp):
    from ezdxf.lldxf.const import DXFStructureError
    from gui.yukleme import _load_error_text
    metin = _load_error_text(DXFStructureError("DXFStructureError: missing ENDSEC tag."), "plan.dxf")
    assert metin.startswith("The file is damaged or is not a DXF drawing.")
    assert metin.count("DXFStructureError") == 1 and metin.endswith("DXFStructureError: missing ENDSEC tag.")
    assert _load_error_text(OSError("boom"), "plan.dxf") == "OSError: boom"


@pytest.mark.parametrize("kod", ["tr", "en", "de", "fr", "it", "es", "sv"])
def test_avrupa_paftasi_icin_en1998_yolu_soylenir(qapp, kod, monkeypatch):
    """Language audit #1: European beam labels and wall layers are read only
    under EN 1998-1; the IT/ES/SV sample plans showed 0 paired beams under the
    default and nothing on screen said why."""
    import html as _html
    from gui import dil
    from gui.app import MainWindow
    shown = {}
    monkeypatch.setattr(MainWindow, "_show_help_page", lambda self, title, html: shown.setdefault("html", html))
    monkeypatch.setattr(dil, "DIL", kod)
    win = MainWindow()
    try:
        win._show_quick_start()
    finally:
        win.close()
    sayfa = shown["html"]
    menu = _html.escape(dil._t("Analysis", dil=kod))
    norm = _html.escape(dil._t("Design code", dil=kod))
    assert f"<b>{menu}</b> → <b>{norm}</b> → EN 1998-1" in sayfa
    assert "demo_IT" in sayfa and "demo_SV" in sayfa
    rehber = (KOK / "gui" / "kilavuz" / f"kilavuz_{kod}.md").read_text(encoding="utf-8")
    bolum = rehber.split("## 10.", 1)[1].split("## 11.", 1)[0]
    assert "**EN 1998-1**" in bolum and "`demo_IT.dxf`" in bolum and "BETONGVAGG" in bolum


def test_dogrulanmamis_olcek_kodu_olcek_olarak_okunur(qapp):
    """DOGRULANMAMIS_OLCEK is the "Scale evidence level" of a report without a
    verified scale: it names a scale, not a dimension, in every language."""
    from gui import dil as arayuz_dili
    from gui.bicim import _FRIENDLY_CACHE, _format_property
    eski = arayuz_dili.DIL
    beklenen = {"en": "Unverified scale", "tr": "Doğrulanmamış ölçek", "de": "Ungeprüfter Maßstab",
                "fr": "Échelle non vérifiée", "it": "Scala non verificata", "es": "Escala sin verificar",
                "sv": "Okontrollerad skala"}
    try:
        for kod, ad in beklenen.items():
            arayuz_dili.DIL = kod
            _FRIENDLY_CACHE.pop(kod, None)
            assert _format_property("DOGRULANMAMIS_OLCEK") == ad
    finally:
        arayuz_dili.DIL = eski


@pytest.mark.parametrize("kod", ["tr", "en", "de", "fr", "it", "es", "sv"])
def test_kurulum_bilgi_sayfasi_avrupa_paftasi_icin_en1998_der(kod):
    """Language audit #1, installer: the Windows installer's info page is the
    first text a tester reads, and it names EN 1998-1 for European drawings.
    Inno Setup reads the page as UTF-8 only with its BOM; lines end in CRLF."""
    veri = (KOK / "paketleme" / "windows" / "bilgi" / f"beta_{kod}.txt").read_bytes()
    assert veri.startswith(b"\xef\xbb\xbf")
    metin = veri[3:].decode("utf-8")
    assert "\n" not in metin.replace("\r\n", "")          # no bare LF line
    assert "EN 1998-1" in metin and "demo_IT" in metin and "demo_SV" in metin
