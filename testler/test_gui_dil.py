"""The desktop interface is available in Turkish, English and German."""
import ast
import os
import string
import subprocess
import sys
from pathlib import Path

import pytest

from gui import dil
from gui.dil_de import DE

KOK = Path(__file__).resolve().parents[1]


def _sarili_metinler():
    for path in (KOK / "gui" / "app.py", KOK / "gui" / "calibration.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                    and node.func.id in ("_t", "_tf") and node.args
                    and isinstance(node.args[0], ast.Constant)):
                yield path.name, node.lineno, node.args[0].value


def _yer_tutucular(text):
    return sorted((name, conv, spec) for _, name, spec, conv in string.Formatter().parse(text)
                  if name is not None)


def test_her_arayuz_metninin_turkcesi_var():
    eksik = [(f, n, s) for f, n, s in _sarili_metinler() if s not in dil.TR]
    assert not eksik, eksik[:10]


def test_her_arayuz_metninin_almancasi_var():
    eksik = [(f, n, s) for f, n, s in _sarili_metinler() if s not in DE]
    assert not eksik, eksik[:10]
    assert set(DE) == set(dil.TR), "German and Turkish catalogues cover the same texts"


from gui.dil_es import ES  # noqa: E402
from gui.dil_fr import FR  # noqa: E402
from gui.dil_it import IT  # noqa: E402
from gui.dil_sv import SV  # noqa: E402

YENI_DILLER = {"fr": FR, "it": IT, "es": ES, "sv": SV}


@pytest.mark.parametrize("kod", sorted(YENI_DILLER))
def test_yeni_dillerde_her_arayuz_metni_var(kod):
    assert set(YENI_DILLER[kod]) == set(dil.TR)
    assert all(v.strip() for v in YENI_DILLER[kod].values())


@pytest.mark.parametrize("katalog", [dil.TR, DE, FR, IT, ES, SV], ids=["tr", "de", "fr", "it", "es", "sv"])
def test_ceviri_yer_tutuculari_ayni(katalog):
    farkli = [en for en, ceviri in katalog.items() if _yer_tutucular(ceviri) != _yer_tutucular(en)]
    assert not farkli, farkli[:10]


# English interface term -> German term fixed in docs/terim_sozlugu.md.
# "Placement column" is the column of an MINSERT array (Spalte), and raw
# drawing units are "Rohwerte", so neither is a structural or unit term.
ALMANCA_TERIMLER = {
    r"(?<!placement )\bcolumns?\b": ("Stütze",),
    r"\bwalls?\b": ("Wand", "Wände"),
    r"\bbeams?\b": ("Balken",),
    r"\baxis\b|\baxes\b": ("Achs",),
    r"\blayers?\b": ("Layer",),
    r"\bscale\b": ("Maßstab",),
    r"\bcalibrat": ("Kalibr",),
    r"\bunits?\b": ("Einheit",),
}


def test_almanca_sabit_terimler():
    import re
    eksik = []
    for en, de in DE.items():
        kaynak = re.sub(r"raw (CAD |drawing )?units|raw/unit", "", en)
        for desen, terimler in ALMANCA_TERIMLER.items():
            if re.search(desen, kaynak, re.I) and not any(t.lower() in de.lower() for t in terimler):
                eksik.append((desen, en))
    assert not eksik, eksik[:10]


# Structural terms per language from the verified table in docs/terim_sozlugu.md
# (fr: ULiège EC8 chapter; it: Circolare NTC 2018; es: Código Estructural;
# sv: Chalmers thesis / Boverket, manufacturer literature for pelare/vägg).
# CAD words follow the localized AutoCAD: calque (fr), capa (es), lager (sv),
# layer (it).
YENI_TERIMLER = {
    "fr": {r"(?<!placement )\bcolumns?\b": ("poteau",), r"\bwalls?\b": ("voile",), r"\bbeams?\b": ("poutre",),
           r"\blayers?\b": ("calque",), r"\bscale\b": ("échelle",), r"\bcalibrat": ("étalonn",), r"\bunits?\b": ("unité",)},
    "it": {r"(?<!placement )\bcolumns?\b": ("pilastr",), r"\bwalls?\b": ("paret",), r"\bbeams?\b": ("trav",),
           r"\blayers?\b": ("layer",), r"\bscale\b": ("scala",), r"\bcalibrat": ("calibr",), r"\bunits?\b": ("unità",)},
    "es": {r"(?<!placement )\bcolumns?\b": ("pilar",), r"\bwalls?\b": ("muro",), r"\bbeams?\b": ("viga",),
           r"\blayers?\b": ("capa",), r"\bscale\b": ("escala",), r"\bcalibrat": ("calibr",), r"\bunits?\b": ("unidad",)},
    "sv": {r"(?<!placement )\bcolumns?\b": ("pelar",), r"\bwalls?\b": ("vägg",), r"\bbeams?\b": ("balk",),
           r"\blayers?\b": ("lager", "lagr"), r"\bscale\b": ("skal",), r"\bcalibrat": ("kalibr",), r"\bunits?\b": ("enhet",)},
}


@pytest.mark.parametrize("kod", sorted(YENI_TERIMLER))
def test_yeni_dillerde_sabit_terimler(kod):
    import re
    eksik = []
    for en, ceviri in YENI_DILLER[kod].items():
        kaynak = re.sub(r"raw (CAD |drawing )?units|raw/unit", "", en)
        for desen, terimler in YENI_TERIMLER[kod].items():
            if re.search(desen, kaynak, re.I) and not any(t.lower() in ceviri.lower() for t in terimler):
                eksik.append((desen, en, ceviri))
    assert not eksik, eksik[:10]


@pytest.mark.parametrize("kod,beklenen", [("fr", "Poteaux"), ("it", "Pilastri"), ("es", "Pilares"), ("sv", "Pelare")])
def test_yeni_diller_ceviriyi_dondurur(kod, beklenen):
    assert dil._t("Columns", dil=kod) == beklenen
    assert dil._t("text with no entry", dil=kod) == "text with no entry"


def test_sablon_iki_dilde_doldurulur():
    assert dil._tf("{0} plans found — choose…", 3, dil="tr") == "3 plan bulundu — seçin…"
    assert dil._tf("{0} plans found — choose…", 3, dil="en") == "3 plans found — choose…"
    assert dil._tf("{0} plans found — choose…", 3, dil="de") == "3 Grundrisse gefunden — wählen…"
    assert dil._t("text with no entry", dil="tr") == "text with no entry"
    assert dil._t("text with no entry", dil="de") == "text with no entry"


@pytest.mark.parametrize(("argv", "env", "beklenen"), [
    (["x", "--dil", "en"], "tr", "en"),
    (["x", "--dil=tr"], "en", "tr"),
    (["x"], "en", "en"),
    (["x"], "TR", "tr"),
    (["x", "--dil", "de"], "en", "de"),
    (["x"], "de", "de"),
])
def test_dil_secim_sirasi(monkeypatch, argv, env, beklenen):
    monkeypatch.setenv("SCA_DIL", env)
    assert dil.dil_sec(argv) == beklenen


@pytest.mark.parametrize(("kod", "menuler"), [
    ("tr", ["Dosya", "Görünüm", "Analiz"]),
    ("en", ["File", "View", "Analysis"]),
    ("de", ["Datei", "Ansicht", "Analyse"]),
])
def test_ana_pencere_secilen_dilde_acilir(kod, menuler):
    betik = (
        "from PySide6.QtWidgets import QApplication\n"
        "app = QApplication([])\n"
        "from gui.app import MainWindow\n"
        "w = MainWindow(None)\n"
        "print('|'.join(a.text() for a in w.menuBar().actions()))\n"
    )
    env = dict(os.environ, SCA_DIL=kod, QT_QPA_PLATFORM="offscreen", PYTHONDONTWRITEBYTECODE="1")
    sonuc = subprocess.run([sys.executable, "-c", betik], cwd=KOK, env=env,
                           capture_output=True, text=True, timeout=120)
    assert sonuc.returncode == 0, sonuc.stderr[-2000:]
    assert sonuc.stdout.strip().splitlines()[-1].split("|")[:3] == menuler


@pytest.mark.parametrize(("metin", "uyari"), [
    ("BİRİM BELİRSİZ · otomatik birim seçimi durdu", True),
    ("BİRİM: cm · Kullanıcının seçtiği birim başlıkla çelişiyor · x", True),
    ("BİRİM: cm · Otomatik geometri seçimi; başlık tanındı · DXF; (Ölçek çelişkisi saptanmadı)", False),
    ("UNIT AMBIGUOUS · automatic unit selection stopped", True),
    ("UNIT: cm · Automatic geometry choice; header recognized · DXF", False),
    ("UNIT: cm · x · DXF; physical prescreen: X (No scale conflict detected; dimension findings…)", False),
    ("EINHEIT UNKLAR · automatische Einheitenwahl angehalten", True),
    ("EINHEIT: cm · Die vom Benutzer gewählte Einheit widerspricht der Kopfzeile · x", True),
    ("EINHEIT: cm · Automatische Geometriewahl; Kopfzeile erkannt · DXF", False),
])
def test_birim_uyarisi_iki_dilde_renklenir(metin, uyari):
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication
    from gui.app import MainWindow
    app = QApplication.instance() or QApplication([])
    w = MainWindow(None)
    w._set_unit_status(metin)
    assert ("#ffd8b5" in w.unit_warning_label.styleSheet()) is uyari
    w.close()
    assert app is not None


def test_son_acilanlar_ve_bos_ekran_ipucu(tmp_path, monkeypatch):
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    monkeypatch.setenv("SCA_AYAR_DOSYASI", str(tmp_path / "ayar.ini"))
    from PySide6.QtWidgets import QApplication
    from gui.app import MainWindow
    app = QApplication.instance() or QApplication([])
    a, b = tmp_path / "a.dxf", tmp_path / "b.dxf"
    a.write_text(""); b.write_text("")
    w = MainWindow(None)
    assert w.view.empty_hint and not w.recent_menu.isEnabled()
    w._remember_recent_file(str(a)); w._remember_recent_file(str(b)); w._remember_recent_file(str(a))
    assert [x.text() for x in w.recent_menu.actions()] == ["a.dxf", "b.dxf"]
    b.unlink()
    w._rebuild_recent_menu()
    assert [x.text() for x in w.recent_menu.actions()] == ["a.dxf"]
    w.close()
    assert app is not None


def test_sonuc_arama_ve_pencere_duzeni(tmp_path, monkeypatch):
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    monkeypatch.setenv("SCA_AYAR_DOSYASI", str(tmp_path / "ayar.ini"))
    from PySide6.QtWidgets import QApplication, QTableWidgetItem
    from gui.app import MainWindow
    app = QApplication.instance() or QApplication([])
    w = MainWindow(None)
    for values in (("Kolon adayı", "S12"), ("Kiriş adayı", "K101"), ("Kolon adayı", "S15")):
        row = w.results_table.rowCount()
        w.results_table.insertRow(row)
        for column, value in enumerate(values):
            w.results_table.setItem(row, column, QTableWidgetItem(value))
    w.results_filter.setText("s1")
    assert [w.results_table.isRowHidden(r) for r in range(3)] == [False, True, False]
    w.results_filter.setText("KİRİŞ")
    assert [w.results_table.isRowHidden(r) for r in range(3)] == [True, False, True]
    w.results_filter.clear()
    assert not any(w.results_table.isRowHidden(r) for r in range(3))
    w.show()
    w.resize(720, 520)
    app.processEvents()
    w._save_window_state()
    w.close()
    again = MainWindow(None)
    again.show()
    app.processEvents()
    assert (again.size().width(), again.size().height()) == (720, 520)
    again.close()
    assert app is not None


def test_katman_yalitma(tmp_path):
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QApplication, QTreeWidgetItem
    from gui.app import MainWindow
    app = QApplication.instance() or QApplication([])
    w = MainWindow(None)
    for name in ("KOLON", "KIRIS", "YAZI"):
        item = QTreeWidgetItem(["", "", name, "1"])
        item.setCheckState(0, Qt.CheckState.Checked)
        w.layer_tree.addTopLevelItem(item)
    w._isolate_layers(["KOLON", "KIRIS"])
    durum = {w.layer_tree.topLevelItem(i).text(2): w.layer_tree.topLevelItem(i).checkState(0)
             for i in range(3)}
    assert durum == {"KOLON": Qt.CheckState.Checked, "KIRIS": Qt.CheckState.Checked,
                     "YAZI": Qt.CheckState.Unchecked}
    assert w._layer_checked == {"KOLON": True, "KIRIS": True, "YAZI": False}
    w.close()
    assert app is not None


def test_mesaj_kutulari_yerel_macos_uyarisini_kullanmaz():
    """Native NSAlert crashed the app on macOS 27 (language change, Help)."""
    import re
    kaynak = (KOK / "gui" / "app.py").read_text(encoding="utf-8")
    kod = re.sub(r'""".*?"""', "", kaynak, flags=re.S)
    assert not re.search(r"QMessageBox\.(information|warning|critical|question|about)\(", kod)
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QApplication, QMessageBox
    from gui.app import _message_box
    app = QApplication.instance() or QApplication([])
    goruldu = []

    def kapat():
        kutu = QApplication.activeModalWidget()
        goruldu.append(kutu.testOption(QMessageBox.Option.DontUseNativeDialog))
        kutu.done(QMessageBox.StandardButton.No)

    QTimer.singleShot(0, kapat)
    cevap = _message_box(QMessageBox.Icon.Question, None, "t", "m",
                         QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                         QMessageBox.StandardButton.No)
    assert goruldu == [True]
    assert cevap == QMessageBox.StandardButton.No
    assert app is not None


def test_dil_hemen_degisir_cizim_ve_bolge_korunur(tmp_path, monkeypatch):
    """The language changes at once; no restart (user request 2026-12-07)."""
    import ezdxf
    import time
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    monkeypatch.setenv("SCA_AYAR_DOSYASI", str(tmp_path / "ayar.ini"))
    from PySide6.QtWidgets import QApplication
    import gui.app as ga
    from pafta import dil as motor
    doc = ezdxf.new(); doc.layers.add("KOLON")
    doc.modelspace().add_lwpolyline([(0, 0), (40, 0), (40, 40), (0, 40)], close=True,
                                    dxfattribs={"layer": "KOLON"})
    yol = tmp_path / "p.dxf"; doc.saveas(yol)
    app = QApplication.instance() or QApplication([])

    def bekle(kosul, s=30):
        son = time.time() + s
        while time.time() < son and not kosul():
            app.processEvents(); time.sleep(0.01)
        assert kosul()

    w = ga.MainWindow(None); w.show()
    w.open_drawing(str(yol))
    bekle(lambda: w._file_path and (w._load_worker is None or not w._load_worker.isRunning()))
    w._region_selected((0, 0, 20, 20))
    try:
        w.language_actions["de"].trigger()
        bekle(lambda: ga._OPEN_WINDOWS and ga._OPEN_WINDOWS[-1]._region_bounds == (0, 0, 20, 20))
        yeni = ga._OPEN_WINDOWS[-1]
        assert [a.text() for a in yeni.menuBar().actions()][:3] == ["Datei", "Ansicht", "Analyse"]
        assert yeni._file_path == str(yol)
        assert yeni.language_actions["de"].isChecked()
        assert motor.MOTOR_DILI == "tr"     # fixed by conftest: never overridden
        yeni.close()
    finally:
        dil.dil_degistir("en")
        ga._OPEN_WINDOWS.clear()


@pytest.mark.parametrize("kod,menuler", [
    ("fr", ["Fichier", "Affichage", "Analyse"]),
    ("it", ["File", "Vista", "Analisi"]),
    ("es", ["Archivo", "Ver", "Análisis"]),
    ("sv", ["Arkiv", "Visa", "Analys"]),
])
def test_yeni_dile_menuden_gecilir(kod, menuler, tmp_path, monkeypatch):
    """User report 2026-12-07: fr/it/es/sv showed English; the window must change."""
    import time
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    monkeypatch.setenv("SCA_AYAR_DOSYASI", str(tmp_path / "ayar.ini"))
    from PySide6.QtWidgets import QApplication
    import gui.app as ga
    app = QApplication.instance() or QApplication([])
    w = ga.MainWindow(None); w.show()
    try:
        w.language_actions[kod].trigger()
        son = time.time() + 30
        while time.time() < son and not (ga._OPEN_WINDOWS and ga._OPEN_WINDOWS[-1] is not w):
            app.processEvents(); time.sleep(0.01)
        yeni = ga._OPEN_WINDOWS[-1]
        assert [a.text() for a in yeni.menuBar().actions()][:3] == menuler
        assert yeni.language_actions[kod].isChecked()
        yeni.close()
    finally:
        dil.dil_degistir("en")
        ga._OPEN_WINDOWS.clear()


def test_csv_basliklari_her_dilde_var():
    from gui.tablo import BASLIKLAR, SUTUNLAR
    assert set(BASLIKLAR) == set(dil.DILLER)
    assert all(len(b) == len(SUTUNLAR) for b in BASLIKLAR.values())
