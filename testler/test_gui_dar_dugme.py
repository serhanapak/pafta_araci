"""The short/full label buttons of the results panel (independent audit B7).

`_DarDugme` shows its full label when it has room and only an arrow when it
does not. The choice was made on resize only, so a font made larger at an
unchanged width (or a style change) left the full label overflowing the
button. These tests change the font and the style at a constant width, in
every interface language, and check the panel at 1.5x and 2x screen scale.
"""
import json
import os
import subprocess
import sys
import textwrap
import time
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtCore import QEvent, QObject
from PySide6.QtGui import QAccessible, QFont
from PySide6.QtWidgets import QApplication, QHBoxLayout, QStyleFactory, QWidget

from gui import dil

KOK = Path(__file__).resolve().parents[1]
ETIKETLER = (("◀ Previous uncertain", "◀"), ("Next uncertain ▶", "▶"))


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def _sigar(dugme) -> bool:
    """The shown label needs no more width than the button has."""
    return (dugme._width_for(dugme.text()) <= dugme.width()
            and dugme.fontMetrics().horizontalAdvance(dugme.text()) <= dugme.width())


def _buyut(font: QFont, kat: float) -> QFont:
    yeni = QFont(font)
    yeni.setPointSizeF(font.pointSizeF() * kat)
    return yeni


class _Sayac(QObject):
    """Counts the events that would show a resize or layout loop."""

    TURLER = (QEvent.Type.Resize, QEvent.Type.LayoutRequest, QEvent.Type.FontChange,
              QEvent.Type.StyleChange)

    def __init__(self):
        super().__init__()
        self.sayi = 0

    def eventFilter(self, nesne, olay):
        if olay.type() in self.TURLER:
            self.sayi += 1
        return False


def _durulana_kadar(qapp, sayac, en_cok=60, sessiz=10):
    """Process events until `sessiz` passes in a row add no counted event.

    Returns the number of passes; a resize/layout loop never settles and
    runs into `en_cok`."""
    sakin = 0
    for tur in range(1, en_cok + 1):
        once = sayac.sayi
        qapp.processEvents()
        sakin = sakin + 1 if sayac.sayi == once else 0
        if sakin >= sessiz:
            return tur
    return en_cok + 1


@pytest.mark.parametrize("dil_kodu", dil.DILLER)
@pytest.mark.parametrize("tam_anahtar,kisa", ETIKETLER)
def test_sabit_genislikte_yazi_tipi_buyuyunce_ok_kuculunce_tam_yazi(qapp, dil_kodu, tam_anahtar, kisa):
    """Audit reproduction: 195 px fixed, font 2.5x after show. Before the fix
    the full label (216-276 px of text) stayed in all seven languages.

    The width is 195 px or, where the platform font is wider, what the full
    label needs at the normal size: on the Windows runner most labels need
    more than 195 px, the button rightly showed the arrow from the start and
    the test's starting state did not hold (CI 49093638956)."""
    from gui.app import _DarDugme
    tam = dil._t(tam_anahtar, dil_kodu)
    dugme = _DarDugme(tam, kisa)
    try:
        genislik = max(195, dugme._width_for(tam))
        dugme.setFixedSize(genislik, 90)
        dugme.show()
        qapp.processEvents()
        temel = QFont(dugme.font())
        assert dugme.text() == tam and _sigar(dugme)            # room at the normal size

        dugme.setFont(_buyut(temel, 2.5))
        qapp.processEvents()
        assert dugme.width() == genislik                        # the width did not change
        assert dugme._width_for(tam) > genislik                 # the full label no longer fits
        assert dugme.text() == kisa
        assert _sigar(dugme)
        assert dugme.accessibleName() == tam                    # meaning kept for screen readers
        erisim = QAccessible.queryAccessibleInterface(dugme)
        assert erisim.text(QAccessible.Text.Name) == tam        # not the bare arrow
        assert dugme.toolTip()
        assert dugme.minimumWidth() == genislik                 # the caller's fixed width is kept

        dugme.setFont(temel)
        qapp.processEvents()
        assert dugme.text() == tam and _sigar(dugme)            # the full label comes back
        assert dugme.accessibleName() == tam
    finally:
        dugme.close()
        dugme.deleteLater()


@pytest.mark.parametrize("dil_kodu", dil.DILLER)
def test_stil_sayfasi_degisince_asgari_genislik_ve_yazi_yeniden_secilir(qapp, dil_kodu):
    """A style sheet change at an unchanged width: padding makes the full
    label wider than the button (arrow) and, removed, gives the room back."""
    from gui.app import _DarDugme
    tam = dil._t("◀ Previous uncertain", dil_kodu)
    dugme = _DarDugme(tam, "◀")
    try:
        dugme.show()
        genislik = dugme._width_for(tam)
        dugme.resize(genislik, 40)
        qapp.processEvents()
        once_asgari = dugme.minimumWidth()
        assert dugme.text() == tam and _sigar(dugme)

        dugme.setStyleSheet("QPushButton { padding-left: 40px; padding-right: 40px; }")
        qapp.processEvents()
        assert dugme._width_for("◀") <= genislik               # the arrow still fits: no resize
        assert dugme.width() == genislik
        assert dugme._width_for(tam) > genislik                 # the padding takes the room
        assert dugme.minimumWidth() == dugme._width_for("◀") != once_asgari
        assert dugme.text() == "◀" and _sigar(dugme)
        assert dugme.accessibleName() == tam

        dugme.setStyleSheet("")
        qapp.processEvents()
        assert dugme.minimumWidth() == once_asgari
        assert dugme.text() == tam and _sigar(dugme)
    finally:
        dugme.close()
        dugme.deleteLater()


@pytest.mark.parametrize("dil_kodu", dil.DILLER)
def test_fusion_windows_stil_degisiminde_yeniden_degerlendirir(qapp, dil_kodu):
    from gui.app import _DarDugme
    stiller = {ad: QStyleFactory.create(ad) for ad in ("Fusion", "Windows")}   # kept alive here
    assert all(stiller.values())
    tam = dil._t("Next uncertain ▶", dil_kodu)
    dugme = _DarDugme(tam, "▶")
    try:
        olcu = {}
        for ad, stil in stiller.items():
            dugme.setStyle(stil)
            olcu[ad] = (dugme._width_for(tam), dugme._width_for("▶"))
        # Fusion: at least 80 px with text; Windows: 75 px scaled to the DPI.
        assert olcu["Fusion"][1] != olcu["Windows"][1]
        genislik = min(o[0] for o in olcu.values())             # full label fits the narrower style only
        dugme.show()
        dugme.resize(genislik, 40)
        qapp.processEvents()
        for ad in ("Windows", "Fusion", "Windows", "Fusion"):
            dugme.setStyle(stiller[ad])
            qapp.processEvents()
            tam_gen, kisa_gen = olcu[ad]
            assert dugme.minimumWidth() == kisa_gen, ad
            assert dugme.width() == genislik, ad
            assert dugme.text() == (tam if genislik >= tam_gen else "▶"), ad
            assert _sigar(dugme), ad
            assert dugme.accessibleName() == tam and dugme.toolTip(), ad
    finally:
        dugme.close()
        dugme.deleteLater()


def test_tam_yazi_degisince_erisilebilir_ad_ve_ipucu_guncel_kalir(qapp):
    from gui.app import _DarDugme
    dugme = _DarDugme("◀ Previous uncertain", "◀")
    try:
        dugme.show()
        dugme.resize(dugme.minimumWidth(), 40)
        qapp.processEvents()
        assert dugme.text() == "◀"
        dugme.setText("◀ Önceki belirsiz")
        qapp.processEvents()
        assert dugme.accessibleName() == dugme.toolTip() == "◀ Önceki belirsiz"
        assert dugme.text() == "◀"                              # still no room
        dugme.resize(dugme._width_for("◀ Önceki belirsiz"), 40)
        qapp.processEvents()
        assert dugme.text() == "◀ Önceki belirsiz"              # the new label, not the old one
        dugme.setToolTip("Go to the previous uncertain item (Shift+F3)")
        dugme.setText("◀ Vorheriger unklarer")
        assert dugme.toolTip() == "Go to the previous uncertain item (Shift+F3)"   # caller's tooltip kept
        assert dugme.accessibleName() == "◀ Vorheriger unklarer"
    finally:
        dugme.close()
        dugme.deleteLater()


@pytest.mark.parametrize("dil_kodu", dil.DILLER)
def test_ok_gorunurken_tam_yazi_degisince_yerlesim_yeni_genisligi_ogrenir(qapp, dil_kodu):
    """setText while the arrow is shown: the layout must learn the new full
    label's width, or a widened row keeps the old width and the new label
    never comes back (review of the B7 fix)."""
    from gui.app import _DarDugme
    tam = dil._t("◀ Previous uncertain", dil_kodu)
    uzun = f"{tam} – {tam}"                                    # a longer full label
    kap = QWidget()
    satir = QHBoxLayout(kap)
    dugme = _DarDugme(tam, "◀")
    satir.addWidget(dugme)
    satir.addStretch(1)
    try:
        kap.show()
        qapp.processEvents()
        kap.resize(kap.minimumSizeHint().width(), 60)
        qapp.processEvents()
        assert dugme.text() == "◀"
        dugme.setText(uzun)
        qapp.processEvents()
        assert dugme.text() == "◀" and _sigar(dugme)            # still no room
        assert dugme.sizeHint().width() == dugme._width_for(uzun)
        kap.resize(dugme._width_for(uzun) * 2, 60)
        qapp.processEvents()
        qapp.processEvents()
        assert dugme.width() == dugme._width_for(uzun)          # the layout took the new hint
        assert dugme.text() == uzun and _sigar(dugme)
        assert dugme.accessibleName() == uzun
    finally:
        kap.close()
        kap.deleteLater()


def test_yazi_tipi_degisimi_panelde_yeniden_boyut_dongusu_kurmaz(qapp, monkeypatch):
    """Font up and down on the whole window with the results panel at its
    narrowest: the events settle and the labels fit after each step."""
    from gui.app import MainWindow
    monkeypatch.setattr(dil, "DIL", "fr")                       # the widest labels
    win = MainWindow()
    sayac = _Sayac()
    try:
        win.resize(1600, 700)
        win.show()
        dock = win.results_dock
        dock.show()
        qapp.processEvents()
        dock.setFloating(True)
        qapp.processEvents()
        dugmeler = (win.previous_uncertain_button, win.next_uncertain_button)
        for nesne in (*dugmeler, dock, dock.widget()):
            nesne.installEventFilter(sayac)
        temel = QFont(win.font())
        baslangic = time.monotonic()
        for kat in (2.5, 1.0, 2.5):
            font = _buyut(temel, kat)
            win.setFont(font)
            dock.setFont(font)                                  # a floating panel is its own window
            assert _durulana_kadar(qapp, sayac) <= 60
            dock.resize(dock.minimumSizeHint().width(), 300)
            assert _durulana_kadar(qapp, sayac) <= 60
            assert dock.width() < 400
            assert [d.text() for d in dugmeler] == ["◀", "▶"]
            assert all(_sigar(d) for d in dugmeler)
            dock.resize(1550, 300)
            assert _durulana_kadar(qapp, sayac) <= 60
            assert all(d.text() == d.accessibleName() for d in dugmeler)   # full labels
            assert all(_sigar(d) for d in dugmeler)
        assert sayac.sayi < 400
        assert time.monotonic() - baslangic < 30
    finally:
        for nesne in (win.previous_uncertain_button, win.next_uncertain_button,
                      win.results_dock, win.results_dock.widget()):
            nesne.removeEventFilter(sayac)
        win.close()


_OLCEK_BETIGI = textwrap.dedent(r"""
    import json, sys
    from PySide6.QtCore import QEvent
    from PySide6.QtGui import QFont
    from PySide6.QtWidgets import QApplication
    app = QApplication([])
    stil = sys.argv[1]
    if stil != "-":
        app.setStyle(stil)
    from gui import app as uygulama, dil

    def sigar(d):
        return d._width_for(d.text()) <= d.width() and d.fontMetrics().horizontalAdvance(d.text()) <= d.width()

    for kod in dil.DILLER:
        dil.dil_degistir(kod)
        tam = [dil._t("◀ Previous uncertain"), dil._t("Next uncertain ▶")]
        for kat in (1.0, 2.5):
            w = uygulama.MainWindow()
            font = QFont(w.font())
            font.setPointSizeF(font.pointSizeF() * kat)
            w.setFont(font)
            w.resize(1600, 800)
            w.show()
            dock = w.results_dock
            dock.show()
            app.processEvents()
            satir = {"dil": kod, "kat": kat, "dpr": app.devicePixelRatio(),
                     "yerlesik_asgari": dock.minimumSizeHint().width()}
            dock.setFloating(True)
            dock.setFont(font)
            app.processEvents()
            dugmeler = [w.previous_uncertain_button, w.next_uncertain_button]
            cagrilar = []
            w._go_to_uncertain = cagrilar.append
            for ad, gen in (("asgari", dock.minimumSizeHint().width()), ("dar", 380), ("genis", 1550)):
                dock.resize(gen, 360)
                app.processEvents()
                app.processEvents()
                if ad == "dar":
                    for d in dugmeler:
                        d.setEnabled(True)
                        d.click()
                satir[ad] = {"genislik": dock.width(), "yazilar": [d.text() for d in dugmeler],
                             "sigar": all(sigar(d) for d in dugmeler)}
            satir["cagrilar"] = cagrilar
            satir["tam"] = tam
            satir["erisilebilir"] = [d.accessibleName() for d in dugmeler]
            satir["ipucu"] = all(d.toolTip() for d in dugmeler)
            print(json.dumps(satir))                       # ASCII: any console code page
            w.close()
            w.deleteLater()
            app.sendPostedEvents(None, QEvent.Type.DeferredDelete)
""")


@pytest.mark.parametrize("stil", ["-", "Windows"])
@pytest.mark.parametrize("olcek", ["1.5", "2"])
def test_yuksek_dpi_de_panel_daralir_oklar_ve_iki_yon_calisir(tmp_path, olcek, stil):
    """Qt takes its scale factor before QApplication exists, so each scale
    runs in its own process ("-" = the platform's default style)."""
    # Without UTF-8 mode a piped stdout on Windows uses the ANSI code page
    # (cp1254 on Turkish Windows), which has no arrow: fix the encoding.
    env = dict(os.environ, QT_SCALE_FACTOR=olcek, QT_QPA_PLATFORM="offscreen",
               SCA_AYAR_DOSYASI=str(tmp_path / "ayarlar.ini"), SCA_DIL="en",
               PYTHONDONTWRITEBYTECODE="1", PYTHONPATH=str(KOK), PYTHONIOENCODING="utf-8")
    env.pop("QT_SCREEN_SCALE_FACTORS", None)
    sonuc = subprocess.run([sys.executable, "-c", _OLCEK_BETIGI, stil], cwd=KOK, env=env,
                           capture_output=True, text=True, encoding="utf-8", timeout=300)
    assert sonuc.returncode == 0, sonuc.stderr[-3000:]
    satirlar = [json.loads(s) for s in sonuc.stdout.splitlines() if s.startswith("{")]
    assert len(satirlar) == len(dil.DILLER) * 2
    for s in satirlar:
        kim = (s["dil"], s["kat"])
        assert s["dpr"] == pytest.approx(float(olcek)), kim
        assert s["yerlesik_asgari"] < 400, kim
        assert s["asgari"]["genislik"] < 400, kim
        assert s["asgari"]["yazilar"] == ["◀", "▶"], kim
        assert s["genis"]["yazilar"] == s["tam"], kim
        assert s["dar"]["genislik"] == 380, kim
        assert all(s[ad]["sigar"] for ad in ("asgari", "dar", "genis")), kim
        assert s["cagrilar"] == [-1, 1], kim
        assert s["erisilebilir"] == s["tam"] and s["ipucu"], kim
