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
from PySide6.QtWidgets import QApplication, QLabel, QMessageBox, QToolBar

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
