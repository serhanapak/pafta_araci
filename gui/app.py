"""Qt Widgets CAD viewer and client for the existing structural analysis engine.

Coordinates shown in the viewport remain raw drawing coordinates; header units
are metadata and are not by themselves proof of physical scale.
"""

from __future__ import annotations

import argparse
import json
import bisect
import gc
import math
import os
import re
import shutil
import sys
import tempfile
import time
import threading
from collections import Counter, defaultdict
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any

try:
    import resource
except ImportError:  # Windows does not provide the Unix resource module.
    resource = None

import ezdxf
from ezdxf import colors
from ezdxf.path import make_path
from gui import dil as arayuz_dili
from gui import gunluk as hata_gunlugu
from gui import kontrol as kontrol_deposu
from gui.dil import _t, _tf
from gui import donanim
from gui.calibration import CalibrationStore, block_dimension_count, dimension_suggestions, source_sha256
from pafta.duzelt import ayni_dosya_mi
from pafta.olcu_ipucu import exploded_dimension_evidence
from PySide6.QtCore import QEvent, QPoint, QPointF, QRect, QRectF, QSize, Qt, QThread, QTimer, Signal, QStandardPaths
from PySide6.QtGui import QAction, QActionGroup, QBrush, QColor, QFont, QIcon, QInputDevice, QPainter, QPalette, QPainterPath, QPen, QPixmap, QTransform
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QCheckBox,
    QDialog,
    QDialogButtonBox,
    QDockWidget,
    QFrame,
    QScrollArea,
    QFileDialog,
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QGroupBox,
    QGraphicsEllipseItem,
    QGraphicsPathItem,
    QGraphicsItem,
    QGraphicsRectItem,
    QGraphicsScene,
    QGraphicsSimpleTextItem,
    QGraphicsView,
    QLineEdit,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QHBoxLayout,
    QWidget,
    QStatusBar,
    QStyle,
    QStyleOptionButton,
    QStyledItemDelegate,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QToolBar,
    QToolButton,
    QTreeWidget,
    QTreeWidgetItem,
)



from gui.olcek_penceresi import (  # noqa: F401 - re-exported
    ScaleCalibrationDialog,
)
from gui.gorunum import (  # noqa: F401 - re-exported
    _rss_bytes,
    _rss_delta_bytes,
    _rss_mib,
    _PERF_LOG,
    _contrast_ratio,
    _rgb_for_layer,
    _entity_color_spec,
    _rgb_for_spec,
    _readable_on_background,
    _technical_icon,
    _LABEL_FONT,
    _SNAP_NAMES,
    _OPEN_WINDOWS,
    _message_box,
    _label_font,
    _VISIBILITY_ICONS,
    _visibility_icon,
    _layer_swatch,
    _xy,
    _finite_bbox,
    EntityRecord,
    _entity_path,
    _BinLevel,
    LayerBatch,
    AnalysisGraphic,
    CadView,
)
from gui.yukleme import (  # noqa: F401 - re-exported
    _TemporaryOwnerBundle,
    _find_plan_regions,
    _GC_PAUSE_LOCK,
    _GC_PAUSE_STATE,
    _gc_paused,
    _TextData,
    _TextSpec,
    _text_spec,
    _DisplayBuild,
    _collect_display,
    _load_error_text,
    DrawingLoadWorker,
    YuklemeSonucu,
)
from gui.kaynak_surumu import DevirPaketi, KaynakSurumu, diskteki_ozet
from gui.bicim import (  # noqa: F401 - re-exported
    _path_distance,
    _analysis_color,
    _analysis_control_key,
    _valid_points,
    _valid_line_geometry,
    _line_path,
    _polygon_path,
    _axis_path,
    _candidate_axis_path,
    _format_number,
    _number_separator,
    _format_count,
    _source_contexts,
    _header_unit,
    _format_line,
    _format_dimensions,
    _format_property,
    _NO_CONFLICT_PHRASES,
    _unit_text_folded,
    _CONFLICT_TOKENS,
    _AMBIGUOUS_TOKENS,
    _UNVERIFIED_TOKENS,
    _UNIT_WARNING_TOKENS,
    _UNIT_WARNING_CODES,
    _FRIENDLY_CACHE,
    _friendly_codes,
    _KEYCAP,
    _shortcuts_html,
    _quick_start_html,
    _analysis_stage_label,
    kullanim_kilavuzu,
    _friendly_code,
    _friendly_finding,
    _entity_distance,
    _format_value,
    _QT_TRANSLATOR,
)
class _DarDugme(QPushButton):
    """A push button that shows a short text when its row is too narrow.

    A QPushButton never gets narrower than its full text, so a row of long
    labels sets the minimum width of the panel that holds it (on Windows,
    with its wider fonts, the results panel then could not be narrower than
    the window: field test). This button prefers its full text but may
    shrink down to the short text, which it then shows; the full text stays
    in the tooltip and is the accessible name (the short text may be only an
    arrow).

    Both widths depend on the font and the style, so the minimum width and
    the label are worked out again when either changes, not only on resize:
    a font made larger at an unchanged width must not leave the full label
    overflowing the button (independent audit, 2026-12-13).
    """

    def __init__(self, text: str, short: str, parent=None):
        super().__init__(text, parent)
        self._full, self._short = text, short
        self._refreshing = False
        self._own_minimum = self._width_for(short)
        self.setSizePolicy(QSizePolicy.Policy.Preferred, self.sizePolicy().verticalPolicy())
        self.setMinimumWidth(self._own_minimum)
        self.setAccessibleName(text)
        self.setToolTip(text)          # the caller may give a longer one

    def setText(self, text: str) -> None:
        """Set the full label (the short one is chosen by the width)."""
        if self.toolTip() == self._full:
            self.setToolTip(text)
        self._full = text
        self.setAccessibleName(text)
        # sizeHint asks for the full label, which has just changed; while the
        # arrow stays shown QPushButton.setText is not called, so tell the
        # layout here or it keeps the old full label's width.
        self.updateGeometry()
        self._show_label_for(self.width())

    def _width_for(self, text: str) -> int:
        # What QPushButton.sizeHint gives for this text (no icon, no menu).
        option = QStyleOptionButton()
        self.initStyleOption(option)
        option.text = text
        metrics = self.fontMetrics()
        content = QSize(metrics.size(Qt.TextFlag.TextShowMnemonic, text).width(),
                        max(metrics.height(), option.iconSize.height() if not option.icon.isNull() else 0))
        return self.style().sizeFromContents(QStyle.ContentsType.CT_PushButton, option, content, self).width()

    def sizeHint(self):
        hint = super().sizeHint()
        if self.text() != self._full:
            hint.setWidth(self._width_for(self._full))
        return hint

    def _show_label_for(self, width: int) -> None:
        wanted = self._full if width >= self._width_for(self._full) else self._short
        if self.text() != wanted:
            # Does not change sizeHint (it always asks for the full label),
            # so no new layout pass and no resize follow from this.
            QPushButton.setText(self, wanted)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._show_label_for(event.size().width())

    def changeEvent(self, event):
        super().changeEvent(event)
        if event.type() in (QEvent.Type.FontChange, QEvent.Type.StyleChange):
            self._refresh()

    def _refresh(self) -> None:
        """Fit the minimum width and the label to the current font and style."""
        if self._refreshing:
            return
        self._refreshing = True
        try:
            # A minimum the caller set (e.g. setFixedWidth) is left alone.
            if self.minimumWidth() == self._own_minimum:
                self._own_minimum = self._width_for(self._short)
                self.setMinimumWidth(self._own_minimum)   # may resize: resizeEvent picks the label
            self._show_label_for(self.width())
        finally:
            self._refreshing = False


class _VisibilityDelegate(QStyledItemDelegate):
    def paint(self, painter, option, index):
        if option.state & QStyle.StateFlag.State_Selected:
            painter.fillRect(option.rect, option.palette.highlight())
        state = index.data(Qt.ItemDataRole.CheckStateRole)
        checked = state is not None and Qt.CheckState(state) == Qt.CheckState.Checked
        size = 16
        rect = QRect(option.rect.center().x() - size // 2 + 1, option.rect.center().y() - size // 2 + 1, size, size)
        _visibility_icon(bool(checked)).paint(painter, rect)

    def sizeHint(self, option, index):
        return QSize(28, 22)


class LayerTree(QTreeWidget):
    """Make the whole visibility cell usable, including outside the indicator."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setRootIsDecorated(False)  # a flat list: no branch indent eating the cell
        # Column 0 is painted by us: the native macOS style draws no visible
        # check box here, and other styles would draw a second one.
        self.setItemDelegateForColumn(0, _VisibilityDelegate(self))

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            point = event.position().toPoint()
            item = self.itemAt(point)
            if item is not None and self.columnAt(point.x()) == 0:
                state = (Qt.CheckState.Unchecked if item.checkState(0) == Qt.CheckState.Checked
                         else Qt.CheckState.Checked)
                item.setCheckState(0, state)
                event.accept()
                return
        super().mousePressEvent(event)


class _KisaltilanEtiket(QLabel):
    """Status-bar label that ends in "…" when it does not fit.

    The unit text was cut mid-word at 1280 px and, in a small window, painted
    over the region label (language audit #6/#7). ``text()`` keeps the full
    text (callers, tests); only the painted text is shortened. The label never
    shrinks below its first ``min_chars`` characters, so the unit ("UNIT: cm")
    stays readable. With ``auto_tooltip`` an elided label shows the full text
    as its tooltip; the unit label sets its own tooltip. ``hint_chars`` caps
    the preferred width (characters), so a long text does not push its
    neighbours; the label still takes free space given to it by stretch.
    """

    def __init__(self, text: str = "", parent=None, *, min_chars: int = 12, auto_tooltip: bool = True,
                 hint_chars: int | None = None):
        super().__init__(parent)
        self._tam = ""
        self._min_chars = min_chars
        self._hint_chars = hint_chars
        self._auto_tooltip = auto_tooltip
        self._elide = Qt.TextElideMode.ElideRight
        # Keep status-bar text off the window frame (left X, right file name).
        self.setContentsMargins(8, 0, 8, 0)
        self.setText(text)

    def setText(self, text: str) -> None:  # noqa: N802 - Qt name
        self._tam = str(text)
        self._kisalt()

    def set_elide_mode(self, mode: Qt.TextElideMode) -> None:
        if mode != self._elide:
            self._elide = mode
            self._kisalt()

    def text(self) -> str:  # noqa: N802 - Qt name
        return self._tam

    def _pay(self) -> int:
        margins = self.contentsMargins()
        return margins.left() + margins.right() + 8      # 8: style padding of the warning colour

    def _kisalt(self) -> None:
        width = self.width() - self._pay()
        metrics = self.fontMetrics()
        shown = self._tam
        if width > 0 and metrics.horizontalAdvance(self._tam) > width:
            if self._elide == Qt.TextElideMode.ElideMiddle and " · " in self._tam:
                # Keep the elapsed-time suffix visible on Windows fonts too;
                # Qt's generic middle elision may otherwise reduce ``12 s``
                # to only its last character.
                prefix, suffix = self._tam.rsplit(" · ", 1)
                suffix = " · " + suffix
                suffix_width = metrics.horizontalAdvance(suffix)
                if suffix_width < width:
                    shown = metrics.elidedText(prefix, Qt.TextElideMode.ElideRight,
                                               width - suffix_width) + suffix
                else:
                    shown = metrics.elidedText(self._tam, self._elide, width)
            else:
                shown = metrics.elidedText(self._tam, self._elide, width)
        if QLabel.text(self) != shown:
            QLabel.setText(self, shown)
        if self._auto_tooltip:
            self.setToolTip(self._tam if shown != self._tam else "")

    def sizeHint(self):
        hint = super().sizeHint()
        text = self._tam
        if self._hint_chars is not None and len(text) > self._hint_chars:
            text = text[:self._hint_chars] + "…"
        hint.setWidth(self.fontMetrics().horizontalAdvance(text) + self._pay())
        return hint

    def minimumSizeHint(self):
        hint = super().minimumSizeHint()
        metrics = self.fontMetrics()
        head = self._tam if len(self._tam) <= self._min_chars else self._tam[:self._min_chars] + "…"
        required = metrics.horizontalAdvance(head) + self._pay()
        # This label is intentionally elidable.  On Windows the font metrics
        # can be wider than the allocated status-bar cell; reporting that
        # larger value prevents the layout from ever satisfying its own
        # minimum.  The current allocation is the effective minimum.
        if self.width() > 0:
            required = min(required, self.width())
        hint.setWidth(required)
        return hint

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._kisalt()

    def changeEvent(self, event):
        super().changeEvent(event)
        if event.type() in (QEvent.Type.FontChange, QEvent.Type.StyleChange):
            self._kisalt()


def _unit_stop_explanation(result):
    """Plain explanation of an automatic unit stop: ((result, status, source, details), properties).

    Built only from the engine's own evidence (``pafta.birim.BirimSonuc``);
    nothing is inferred here and no threshold is restated other than the
    engine's ``MIN_ORNEK``. ``None`` when the evidence is not available.
    """
    if result is None or getattr(result, "birim", None) is not None:
        return None
    from pafta.birim import MIN_ORNEK
    stop = next((b for b in getattr(result, "bulgular", []) or [] if getattr(b, "siddet", "") == "HATA"), None)
    code = getattr(stop, "kod", "") or ""
    header = result.baslik or _t("not stated")
    candidate = result.geometrik_birim_adayi or _t("none")
    sources = int(result.bagimsiz_kaynak_adedi or 0)
    if code == "BIRIM_BASLIK_UYUSMUYOR":
        reason = _tf("The DXF header says {0}, but the measured column sizes indicate {1}. "
                     "This conflict is not resolved automatically.", header, candidate)
    elif code == "BIRIM_GEO_TUTARSIZ":
        reason = _t("The verified column sizes point to different units, so no unit is chosen automatically.")
    elif code == "BIRIM_YALNIZ_CIZGI_KOLON":
        reason = _t("Columns are drawn only with separate lines; the unit is not inferred from lines alone.")
    elif code == "BIRIM_BASLIK_DESTEKLENMIYOR":
        reason = _t("The DXF header states a unit that automatic selection does not support.")
    elif sources < MIN_ORNEK:
        reason = _tf("Automatic selection needs at least {0} independent column sections, one of them a "
                     "verified rectangle; this drawing area gave {1}.", MIN_ORNEK, sources)
    else:
        reason = _t("The verified sizes do not fit the column size range in any supported unit.")
    actions = _t("What you can do: if you know the drawing unit, choose it in the Unit list and run the analysis "
                 "again (the report keeps this warning); or calibrate the scale from a known distance; or select "
                 "a region that contains more labelled columns.")
    summary = _tf("Header: {0} · Geometry: {1} · Sources: {2}/{3}", header, candidate, sources, MIN_ORNEK)
    properties = {
        _t("Header unit"): header,
        _t("Unit indicated by geometry"): candidate,
        _t("Independent column sections"): f"{sources} / {MIN_ORNEK}",
        _t("Verified samples"): int(result.adet or 0),
        _t("Stop code"): code or "—",
    }
    return (summary, code or _t("Unit ambiguous"), "", f"{reason} {actions}"), properties


class AnalysisWorker(QThread):
    completed = Signal(object)
    failed = Signal(str)
    cancelled = Signal()
    # Engine stage key (pafta.kat ILERLEME_ASAMALARI), emitted from the worker thread.
    stage = Signal(str)

    def __init__(self, source: str, region: tuple[float, float, float, float], unit: str | None,
                 parent=None, calibration=None, secimler=None, tahmini_aks_uret=False,
                 *, analysis_source: str | None = None, expected_sha256: str | None = None,
                 parsed_document=None, reader_summary=None, whole_plan: bool = False,
                 design_code: str | None = None):
        super().__init__(parent)
        self.source, self.region, self.unit = source, region, unit
        # Design-code profile of the prescreen (pafta/yonetmelik.py); None = TBDY 2018.
        self.design_code = design_code
        # The display copy, parsed once at load from the verified snapshot.
        # Region analysis only reads it, so the 2nd parse (hundreds of MB on
        # sheets with many unused blocks) is skipped.
        self.parsed_document = parsed_document
        self.reader_summary = reader_summary
        # User statement "this file is one floor plan": the engine uses the
        # padded drawing extents as the region (TEK_PLAN_BEYANI_TUM_CIZIM).
        self.whole_plan = bool(whole_plan)
        self.analysis_source = analysis_source or source
        self.expected_sha256 = expected_sha256
        self.calibration = calibration
        self.secimler = {key: list(value) for key, value in (secimler or {}).items()}
        self.label_scale_suggestion = None
        self.cluster_scale_suggestions = []
        # The engine's unit evidence when automatic unit safety stopped the run.
        self.unit_result = None
        self.beam_layer_suggestion = None
        self.tahmini_aks_uret = bool(tahmini_aks_uret)
        self._cancel_requested = threading.Event()
        self._temp_owner = None
        self.output_dxf_path: str | None = None
        # The source version (document, digest, region) the results will
        # belong to; set by the window that starts the analysis (Codex B2).
        self.sonuc_surumu: KaynakSurumu | None = None
        self.release_memory_after = False
        from pafta.dil import etkin_dil
        self.engine_language = etkin_dil()

    def request_cancel(self):
        """Request cancellation at a safe engine-stage boundary."""
        self._cancel_requested.set()

    @property
    def cancel_requested(self) -> bool:
        return self._cancel_requested.is_set()

    def _cancel_at_boundary(self) -> bool:
        if not self._cancel_requested.is_set():
            return False
        self.cancelled.emit()
        return True

    def run(self):
        # The engine writes its reasons in the language of the analysis's
        # start, whatever happens to the process-wide default meanwhile.
        from pafta.dil import dil_baglami
        with dil_baglami(self.engine_language):
            self._run()

    def _run(self):
        owner = None
        try:
            from pafta.kat import KatPaftasi
            from pafta.hata import AnalizIptalEdildi

            source_digest_before = source_sha256(self.source)
            if self.expected_sha256 and source_digest_before != self.expected_sha256:
                raise RuntimeError(_t("Source drawing changed after it was loaded; reload before analysis"))
            analysis_digest_before = source_sha256(self.analysis_source)
            if self.analysis_source == self.source and analysis_digest_before != source_digest_before:
                raise RuntimeError(_t("Analysis input does not match the verified source content"))
            reader = "acadsharp" if Path(self.analysis_source).suffix.lower() == ".dwg" else None
            owner = tempfile.TemporaryDirectory(prefix="structural-cad-analysis-")
            output = Path(owner.name) / "structural-output.dxf"
            axis_output = Path(owner.name) / "axis-output.dxf"
            with KatPaftasi(self.analysis_source, secimler=self.secimler, birim_zorla=self.unit,
                            analiz_bolgesi=self.region,
                            dwg_okuyucu=None if self.parsed_document is not None else reader,
                            kalibrasyon_sonucu=self.calibration,
                            iptal_kontrol=lambda: self.cancel_requested,
                            ilerleme=self.stage.emit,
                            kaynak_belge=self.parsed_document,
                            kapsam_onayli=self.whole_plan,
                            kaynak_belge_ozeti=self.reader_summary,
                            yonetmelik=self.design_code,
                            # aks_uret below always follows on this report.
                            profil_aks_asamasinda=True) as drawing:
                report = drawing.temizle(output)
                if self._cancel_at_boundary():
                    owner.cleanup()
                    return
                axis_report = drawing.aks_uret(axis_output, tahmini_aks_uret=self.tahmini_aks_uret)
                if self._cancel_at_boundary():
                    owner.cleanup()
                    return
            source_digest_after = source_sha256(self.source)
            analysis_digest_after = source_sha256(self.analysis_source)
            if (source_digest_after != source_digest_before
                    or analysis_digest_after != analysis_digest_before
                    or (self.expected_sha256 and source_digest_after != self.expected_sha256)):
                raise RuntimeError(_t("Drawing content changed during analysis; the result was discarded"))
            if self._cancel_at_boundary():
                owner.cleanup()
                return
            self._temp_owner = owner
            self.output_dxf_path = str(axis_output)
            if self.release_memory_after:
                donanim.bellegi_birak()
            self.completed.emit((report, axis_report, self.output_dxf_path))
        except Exception as exc:
            from pafta.hata import AnalizIptalEdildi
            if owner is not None:
                owner.cleanup()
            if isinstance(exc, AnalizIptalEdildi):
                self.cancelled.emit()
                return
            self.label_scale_suggestion = getattr(exc, "etiket_olcek_onerisi", None)
            self.beam_layer_suggestion = getattr(exc, "kiris_katmani_onerisi", None)
            self.sheet_type_hint = getattr(exc, "pafta_turu_ipucu", None)
            self.cluster_scale_suggestions = list(getattr(exc, "kume_olcek_onerileri", None) or [])
            self.unit_result = getattr(exc, "birim_sonucu", None)
            self.failed.emit(f"{type(exc).__name__}: {exc}")

    def release_output(self):
        if self._temp_owner is not None:
            self._temp_owner.cleanup()
            self._temp_owner = None
            self.output_dxf_path = None


def _without_class_name(message: str) -> str:
    """An expected stop's engine message without its Python class prefix.

    The worker reports "BirimBelirsizHatasi: <text>"; the class decides the
    branch in _analysis_failed, but the user reads only the text (audit #15).
    """
    match = re.match(r"[A-Za-z_][A-Za-z0-9_]*(?:Error|Hatasi|Exception): ", message)
    return message[match.end():] if match else message


def _label_in_sentence(label: str) -> str:
    """A control label placed inside a translated sentence.

    Only English puts it mid-sentence in lower case ("used by the columns
    analysis"). German nouns keep their capital ("Stützen-Analyse"), Turkish
    starts the sentence with it ("Kolonlar analizinde"), and French, Italian,
    Spanish and Swedish quote the label as shown (language audit #14).
    """
    return label.lower() if arayuz_dili.DIL == "en" else label


def _write_error_text(exc: OSError, target: Path | None = None) -> str:
    """Why an output file could not be written, in the interface language.

    The reason comes first (disk full, no permission, folder missing), then
    the system detail with the home folder shown as ``~`` and without the
    Python class name, so a screenshot of the box can be shared without the
    user name (UX audit 2026-12-16). An export writes a hidden
    ``.<name>.<random>.tmp`` beside ``target`` first; an error on that file
    names ``target``, the file the user chose. Any other path is kept.
    """
    import errno as _errno
    code = getattr(exc, "errno", None)
    if code == _errno.ENOSPC or code == getattr(_errno, "EDQUOT", -1):
        reason = _t("Not enough free disk space. Free some space or choose another drive, then export again.")
    elif isinstance(exc, PermissionError) or code in (_errno.EACCES, _errno.EPERM, _errno.EROFS):
        reason = _t("No permission to write in this folder. Choose a folder you own, e.g. Documents.")
    elif isinstance(exc, FileNotFoundError) or code == _errno.ENOENT:
        reason = _t("The folder does not exist or is not reachable. Choose another folder.")
    else:
        reason = _t("The file could not be written.")
    detail = hata_gunlugu.ev_gizle(getattr(exc, "strerror", None) or str(exc))
    name = getattr(exc, "filename", None)
    if name and target is not None:
        failing = Path(str(name))
        same_temp_family = (
            failing.parent == target.parent and failing.name.startswith(f".{target.name}.")
        ) or str(name).startswith(str(target.parent / f".{target.name}."))
        if same_temp_family:
            name = target
    if name:
        detail = f"{detail}: {hata_gunlugu.ev_gizle(str(name))}"
    return f"{reason}\n\n{_t('Technical detail:')} {detail}\n\n{_t('Nothing else was changed; an existing file with this name was kept.')}"


def _plain_summary(report) -> tuple[str, str, str, str]:
    """One plain-language row an engineer reads first: what was found, how sure."""
    classes = report.dikey_sinif_sayilari or {}
    vertical = sum(int(v or 0) for v in classes.values())
    parts = [_tf("{0} columns", int(classes.get('KOLON', 0) or 0)),
             _tf("{0} wall candidates", int(classes.get('PERDE_ADAYI', 0) or 0))]
    borderline = int(classes.get("SINIRDA_BELIRSIZ", 0) or 0) + int(classes.get("BELIRSIZ", 0) or 0)
    if borderline:
        parts.append(_tf("{0} to review", borderline))
    labelled = int((report.kiris_kanit_ozeti or {}).get("kaynakta_eslesen_etiket_adedi", 0) or 0)
    beams = (_tf("{0} paired beams ({1} with a source label)", report.guvenilir_kiris_sayisi, labelled)
             + (_tf(", {0} uncertain", report.belirsiz_kiris_sayisi) if report.belirsiz_kiris_sayisi else ""))
    severities = Counter(finding.siddet for finding in report.bulgular)
    result = _tf("{0} vertical elements: ", vertical) + ", ".join(parts) + f" · {beams}"
    status = _tf("Pre-screen: {0}", _friendly_code(report.fiziksel_on_kontrol_durumu) or 'n/a')
    details = (_tf("{0} errors, {1} warnings, {2} notes. Counts are geometric candidates, not verified members.", severities.get('HATA', 0), severities.get('UYARI', 0), severities.get('BILGI', 0)))
    return result, status, "", details


def _uncertain_inventory_summary(report):
    """``(text, properties)`` of the common undecided-element inventory, or None when empty."""
    from pafta.belirsiz_envanter import envanter_kur
    try:
        _inventory, summary = envanter_kur(vars(report))
    except Exception:  # noqa: BLE001 - a summary row must never break the result view
        return None
    if not summary.get("belirsiz_tekil_adedi"):
        return None
    beams = round((summary.get("kiris_belirsizlik_orani") or 0) * len(getattr(report, "kiris_adaylari", ()) or ()))
    vertical = round((summary.get("dikey_belirsizlik_orani") or 0) * len(getattr(report, "dikey_elemanlar", ()) or ()))
    text = _tf("{0} undecided geometries: beams {1}, vertical elements {2}, label-free wall candidates {3}; in two lists {4}; also decided elsewhere {5}",
               summary["belirsiz_tekil_adedi"], beams, vertical, summary.get("perde_geometrik_belirsiz_adedi", 0),
               summary["cift_kayit_adedi"], summary["kesin_kayitla_cakisan_adedi"])
    properties = {_t("Competing hypotheses"): summary.get("hipotez_dagilimi", {}),
                  _t("Beam uncertainty rate"): summary.get("kiris_belirsizlik_orani"),
                  _t("Vertical uncertainty rate"): summary.get("dikey_belirsizlik_orani")}
    return text, properties


class MainWindow(QMainWindow):
    def __init__(self, initial_file: str | None = None,
                 initial_window: tuple[float, float, float, float] | None = None,
                 *, calibration_store: CalibrationStore | None = None):
        super().__init__()
        self.setWindowTitle("Structural CAD Analyzer")
        from gui.marka import uygulama_ikonu
        self.setWindowIcon(uygulama_ikonu())
        screen = QApplication.primaryScreen()
        available = screen.availableGeometry() if screen is not None else None
        if available is None:
            self.resize(1450, 900)
        else:
            # Leave room for the native title bar and menu bar. In particular,
            # opening the results dock must not make the initial window taller
            # than the usable desktop area.
            self.resize(min(1450, max(1, available.width() - 40)),
                        min(900, max(1, available.height() - 80)))
        self.scene = QGraphicsScene(self)
        # The document is static while the user navigates. BSP indexing lets
        # Qt reject off-screen text and overlay items without scanning every
        # entity on each pan/zoom repaint.
        self.scene.setItemIndexMethod(QGraphicsScene.ItemIndexMethod.BspTreeIndex)
        self.scene.setBspTreeDepth(10)
        self.view = CadView(self.scene, self)
        self.view.empty_hint = _t(
            "Please upload only the reinforced-concrete formwork plan of a single floor. Uploading architectural plans, "
            "sections, rebar details or mixed sheets may lead to incorrect analysis results.\n\nPrepare the plan in AutoCAD as a"
            " separate DWG/DXF file (WBLOCK). Then open it: File → Open DXF / DWG… (Ctrl+O), a recent file, or drag a .dxf "
            "/ .dwg file here.")
        self.view.file_drop_callback = self.open_drawing
        self.view.scale_changed_callback = self._update_text_lod
        self.setCentralWidget(self.view)
        self.records: list[EntityRecord] = []
        self._record_xmin: list[float] = []
        self._layer_items: dict[str, LayerBatch] = {}
        self._text_items_by_layer: dict[str, list[Any]] = defaultdict(list)
        # Text items sorted by DXF height; the first _text_lod_hidden of them
        # are below TEXT_MIN_SCREEN_PX on screen and are not drawn.
        self._text_lod: list[tuple[float, Any, str]] = []
        self._text_lod_dirty = False
        self._text_lod_hidden = 0
        self._text_lod_scale = None
        self._layer_checked: dict[str, bool] = {}
        self._layer_counts: Counter[str] = Counter()
        self._source_counts: Counter[str] = Counter()
        self._selected_item: QGraphicsPathItem | None = None
        self._file_path: str | None = None
        self._analysis_source_path: str | None = None
        self._drawing_bounds = QRectF()
        self._analysis_hit_width = None
        self._initial_window = initial_window
        self._pending_region = None
        self._initial_view_bounds: QRectF | None = None
        self._unsupported: Counter[str] = Counter()
        self._load_metrics: dict[str, float | int] = {}
        self._unit_code: int | None = None
        self._dxf_version: str = ""
        self._dark_background = True
        self._source_drawing_visible = True
        self._region_bounds: tuple[float, float, float, float] | None = None
        self._region_overlay: QGraphicsRectItem | None = None
        self._reader_tempdir = None
        self._reader_summary: dict | None = None
        self._doc_for_color = None
        # Hardware read once; decides the low-memory behaviour below.
        self._hardware = donanim.oku()
        self._drawing_memory: int | None = None
        self._released_for_load: str | None = None
        self._load_worker: DrawingLoadWorker | None = None
        self._analysis_worker: AnalysisWorker | None = None
        self._analysis_output_owner = None
        self._analysis_output_path: str | None = None
        self._last_report = None
        self._last_axis_report = None
        self._analysis_graphics: dict[str, AnalysisGraphic] = {}
        self._analysis_row_graphics: dict[int, str] = {}
        self._analysis_graphic_rows: dict[str, int] = {}
        self._analysis_controls: dict[str, QCheckBox] = {}
        self._analysis_layer_selectors: dict[str, QComboBox] = {}
        self._analysis_layer_selection: dict[str, list[str]] = {}
        self._analysis_selection_sync = False
        self._calibration_result = None
        self._calibration_region_bounds = None
        self._calibration_from_labels = False
        self._source_sha256: str | None = None
        # Which source version the open document and the shown results belong
        # to (gui.kaynak_surumu; Codex B2). ``_yuklenen_devir``: the open
        # document was handed over by another window, not read afresh.
        self._kaynak_surumu: KaynakSurumu | None = None
        self._yuklenen_devir = False
        self._sonuc_surumu: KaynakSurumu | None = None
        # The shown results belong to an older version of the file (export
        # found the file changed); exports stay disabled.
        self._sonuc_eski = False
        self._calibration_dialog: ScaleCalibrationDialog | None = None
        self._calibration_store = calibration_store or self._default_calibration_store()
        self._calibration_overlay_items: list[Any] = []
        self._close_pending = False
        # A language rebuild is queued for this window: a further choice
        # before it runs only changes the language it is built in.
        self._dil_kurulumu_sirada = False
        self._yeniden_kuruldu = False
        self._calibration_snap_points: list[tuple[float, float, str, str, str]] = []
        self._calibration_snap_x: list[float] = []
        self._calibration_snap_dirty = False
        self._build_docks()
        self._build_actions()
        self._build_statusbar()
        self.view.cursor_callback = self._cursor_moved
        self.view.select_callback = self._select_at
        self.view.region_callback = self._region_selected
        self.view.calibration_pick_callback = self._calibration_point_picked
        self.view.calibration_cancel_callback = self._calibration_pick_cancelled
        self.view.calibration_hover_callback = self._calibration_snap_hover
        self.scene.selectionChanged.connect(self._analysis_graphic_selected)
        self._busy_text = ""
        self._busy_message = ""          # the progress message last shown by the clock
        self._busy_stage = ""
        self._busy_started = 0.0
        self._busy_cancel_requested = False
        self._busy_closing_requested = False
        self._busy_timer = QTimer(self)
        self._busy_timer.setInterval(1000)
        self._busy_timer.timeout.connect(self._busy_tick)
        self._restore_window_state()
        if initial_file:
            self.open_dxf(initial_file)

    @staticmethod
    def _default_calibration_store() -> CalibrationStore:
        app = QApplication.instance()
        if app is not None and not app.applicationName():
            app.setApplicationName("Structural CAD Analyzer")
        base = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppLocalDataLocation)
        if not base:
            base = str(kontrol_deposu.yedek_veri_dizini())
        return CalibrationStore(Path(base) / "calibrations.json")

    def _build_docks(self):
        self.layer_dock = QDockWidget(_t("Source layers"), self)
        self.layer_dock.setObjectName("layersDock")
        self.layer_dock.setMinimumWidth(310)
        layer_panel = QWidget()
        layer_layout = QVBoxLayout(layer_panel)
        layer_layout.setContentsMargins(5, 5, 5, 5)
        layer_layout.setSpacing(5)
        self.layer_filter = QLineEdit()
        self.layer_filter.setPlaceholderText(_t("Filter layers…"))
        self.layer_filter.setClearButtonEnabled(True)
        self.layer_filter.setMaximumHeight(26)
        self.layer_filter.textChanged.connect(self._filter_layers)
        layer_layout.addWidget(self.layer_filter)
        self.show_source_checkbox = QCheckBox(_t("Show source drawing"))
        self.show_source_checkbox.setChecked(True)
        self.show_source_checkbox.toggled.connect(self._set_source_drawing_visible)
        layer_layout.addWidget(self.show_source_checkbox)
        layer_actions = QHBoxLayout()
        layer_actions.setContentsMargins(0, 0, 0, 0)
        layer_actions.setSpacing(4)
        self.show_all_layers_button = QPushButton(_t("Show All"))
        self.hide_all_layers_button = QPushButton(_t("Hide All"))
        self.show_all_layers_button.setMaximumHeight(24)
        self.hide_all_layers_button.setMaximumHeight(24)
        self.show_all_layers_button.clicked.connect(lambda: self._set_all_layers_visible(True))
        self.hide_all_layers_button.clicked.connect(lambda: self._set_all_layers_visible(False))
        layer_actions.addWidget(self.show_all_layers_button)
        layer_actions.addWidget(self.hide_all_layers_button)
        layer_layout.addLayout(layer_actions)
        layer_layout.addSpacing(5)
        layer_layout.addWidget(QLabel(_t("Analysis layer inputs")))
        self.analysis_layer_form = QFormLayout()
        self.analysis_layer_form.setContentsMargins(0, 0, 0, 0)
        self.analysis_layer_form.setSpacing(3)
        for role, label in (("KOLON", _t("Columns")), ("KIRIS", _t("Beams")),
                            ("PERDE", _t("Walls")), ("AKS", _t("Axes"))):
            selector = QComboBox()
            selector.setMaximumHeight(25)
            selector.addItem(_t("Automatic"), None)
            selector.setToolTip(
                _tf("Select the source layer used by the {0} analysis. This is independent of source-layer visibility.", _label_in_sentence(label))
            )
            self.analysis_layer_form.addRow(label, selector)
            self._analysis_layer_selectors[role] = selector
        layer_layout.addLayout(self.analysis_layer_form)
        self.layer_tree = LayerTree()
        self.layer_tree.setToolTip(
            _t("Controls source drawing visibility only. Analysis input layers are selected above; "
            "analysis overlays are controlled separately in the results panel.")
        )
        self.layer_tree.setHeaderLabels([_t("On"), "", _t("Layer"), _t("Objects")])
        self.layer_tree.setColumnWidth(0, 42)
        self.layer_tree.setColumnWidth(1, 23)
        self.layer_tree.setColumnWidth(2, 180)
        self.layer_tree.setUniformRowHeights(True)
        self.layer_tree.setSelectionMode(QTreeWidget.SelectionMode.ExtendedSelection)
        self.layer_tree.itemChanged.connect(self._layer_changed)
        # AutoCAD users isolate layers with LAYISO; right-click offers the same.
        self.layer_tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.layer_tree.customContextMenuRequested.connect(self._layer_context_menu)
        layer_layout.addWidget(self.layer_tree)
        self.layer_dock.setWidget(layer_panel)
        self.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self.layer_dock)

        self.props_dock = QDockWidget(_t("Properties"), self)
        self.props_dock.setObjectName("propertiesDock")
        self.props_dock.setMinimumWidth(245)
        self.properties = QTableWidget(0, 2)
        self.properties.setHorizontalHeaderLabels([_t("Property"), _t("Value")])
        self.properties.horizontalHeader().setStretchLastSection(True)
        self.properties.verticalHeader().setVisible(False)
        self.properties.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.props_dock.setWidget(self.properties)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.props_dock)

        self.results_dock = QDockWidget(_t("Analysis results"), self)
        self.results_dock.setObjectName("analysisResultsDock")
        screen = QApplication.primaryScreen()
        if screen is not None:
            self.results_dock.setMaximumHeight(
                max(120, min(320, int(screen.availableGeometry().height() * 0.36)))
            )
        self.results_table = QTableWidget(0, 6)
        self.results_table.setHorizontalHeaderLabels([_t("Category"), _t("Result"), _t("Evidence"), _t("Source handle"), _t("Details"), _t("Check")])
        self.results_table.horizontalHeader().setStretchLastSection(False)
        self.results_table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        self.results_table.setColumnWidth(5, 70)
        self.results_table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.results_table.customContextMenuRequested.connect(self._results_context_menu)
        self.results_table.verticalHeader().setVisible(False)
        self.results_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.results_table.setAlternatingRowColors(True)
        self.results_table.setWordWrap(False)
        self.results_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.results_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.results_table.itemSelectionChanged.connect(self._result_selection_changed)
        self.results_table.cellDoubleClicked.connect(self._zoom_to_result_row)
        for column, width in enumerate((135, 175, 230, 135)):
            self.results_table.setColumnWidth(column, width)
        results_panel = QWidget()
        results_layout = QVBoxLayout(results_panel)
        results_layout.setContentsMargins(5, 4, 5, 4)
        results_layout.setSpacing(3)
        self.unit_warning_label = QLabel(_t("Unit status: not analyzed"))
        self.unit_warning_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        # Field test: the one-line unit status (often 200+ characters) and the
        # row of seven overlay switches set the panel's minimum width; showing
        # the panel then widened the window past the screen edge. The status
        # wraps, and the switches scroll sideways when the window is narrow.
        self.unit_warning_label.setWordWrap(True)
        self.unit_warning_label.setMinimumWidth(1)
        results_layout.addWidget(self.unit_warning_label)
        controls_widget = QWidget()
        controls = QHBoxLayout(controls_widget)
        controls.setContentsMargins(0, 0, 0, 0)
        controls.setSpacing(10)
        for key, label in (("columns", _t("Columns")), ("beams", _t("Beam geometry")),
                           ("walls", _t("Wall candidates")), ("source_axes", _t("Source axes")),
                           ("estimated_axes", _t("Multi-column axis estimates")),
                           ("low_evidence_axes", _t("Low-evidence references")),
                           ("uncertain", _t("Uncertain"))):
            checkbox = QCheckBox(label)
            checkbox.setToolTip(_tf("Show or hide {0} analysis overlays; source drawing layers are controlled separately", _label_in_sentence(label)))
            checkbox.setChecked(key != "low_evidence_axes")
            checkbox.toggled.connect(lambda visible, category=key: self._set_analysis_category_visible(category, visible))
            controls.addWidget(checkbox)
            self._analysis_controls[key] = checkbox
        controls.addStretch(1)
        self.overlay_controls_area = QScrollArea(results_panel)
        self.overlay_controls_area.setWidget(controls_widget)
        self.overlay_controls_area.setWidgetResizable(True)
        self.overlay_controls_area.setFrameShape(QFrame.Shape.NoFrame)
        self.overlay_controls_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.overlay_controls_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.overlay_controls_area.setMinimumWidth(1)
        self.overlay_controls_area.setFixedHeight(
            controls_widget.sizeHint().height()
            + self.overlay_controls_area.horizontalScrollBar().sizeHint().height() + 2)
        results_layout.addWidget(self.overlay_controls_area)
        self.results_filter = QLineEdit(results_panel)
        self.results_filter.setPlaceholderText(_t("Search results: label, class, handle… (Ctrl+F)"))
        self.results_filter.setClearButtonEnabled(True)
        self.results_filter.textChanged.connect(self._filter_results)
        filter_row = QHBoxLayout()
        filter_row.setContentsMargins(0, 0, 0, 0)
        filter_row.setSpacing(4)
        filter_row.addWidget(self.results_filter, 1)
        self.previous_uncertain_button = _DarDugme(_t("◀ Previous uncertain"), "◀", results_panel)
        self.previous_uncertain_button.setToolTip(_t("Go to the previous uncertain item (Shift+F3)"))
        self.previous_uncertain_button.clicked.connect(lambda: self._go_to_uncertain(-1))
        self.next_uncertain_button = _DarDugme(_t("Next uncertain ▶"), "▶", results_panel)
        self.next_uncertain_button.setToolTip(_t("Go to the next uncertain item (F3)"))
        self.next_uncertain_button.clicked.connect(lambda: self._go_to_uncertain(1))
        filter_row.addWidget(self.previous_uncertain_button)
        filter_row.addWidget(self.next_uncertain_button)
        results_layout.addLayout(filter_row)
        results_layout.addWidget(self.results_table)
        self.results_dock.setWidget(results_panel)
        self.addDockWidget(Qt.DockWidgetArea.BottomDockWidgetArea, self.results_dock)
        self.results_dock.hide()

        cancel_action = QAction(_t("Cancel active interaction"), self)
        cancel_action.setShortcut(Qt.Key.Key_Escape)
        cancel_action.setShortcutContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
        cancel_action.triggered.connect(self._cancel_active_interaction)
        self.addAction(cancel_action)
        self.cancel_analysis_action = QAction(_t("Cancel analysis"), self)
        self.cancel_analysis_action.setEnabled(False)
        self.cancel_analysis_action.triggered.connect(self._cancel_analysis)
        self.addAction(self.cancel_analysis_action)

    def _build_actions(self):
        file_menu = self.menuBar().addMenu(_t("File"))
        open_action = QAction(_t("Open DXF / DWG…"), self)
        open_action.setShortcut("Ctrl+O")
        open_action.setIcon(self.style().standardIcon(self.style().StandardPixmap.SP_DialogOpenButton))
        open_action.triggered.connect(self._open_dialog)
        file_menu.addAction(open_action)
        self.recent_menu = file_menu.addMenu(_t("Recent files"))
        self._rebuild_recent_menu()
        self.export_result_action = QAction(_t("Export analysis DXF…"), self)
        self.export_result_action.setEnabled(False)
        self.export_result_action.triggered.connect(self._export_analysis_dxf)
        file_menu.addAction(self.export_result_action)
        self.export_table_action = QAction(_t("Export element list (CSV)…"), self)
        self.export_table_action.setToolTip(_t("Columns, walls and beams with labels, sizes and classes, for a spreadsheet"))
        self.export_table_action.setEnabled(False)
        self.export_table_action.triggered.connect(self._export_element_list)
        file_menu.addAction(self.export_table_action)
        export_checks = QAction(_t("Export check marks (JSON)…"), self)
        export_checks.setToolTip(_t("Your correct/wrong marks for this drawing, without file names, as ground truth"))
        export_checks.triggered.connect(self._export_check_marks)
        file_menu.addAction(export_checks)
        file_menu.addSeparator()
        quit_action = QAction(_t("Quit"), self)
        quit_action.setShortcut("Ctrl+Q")
        quit_action.triggered.connect(self.close)
        file_menu.addAction(quit_action)

        view_menu = self.menuBar().addMenu(_t("View"))
        fit_action = QAction(_t("Fit drawing"), self)
        fit_action.setShortcut("F")
        fit_action.setIcon(self.style().standardIcon(self.style().StandardPixmap.SP_TitleBarMaxButton))
        fit_action.triggered.connect(self.fit_drawing)
        view_menu.addAction(fit_action)
        zoom_in = QAction(_t("Zoom in"), self)
        zoom_in.setShortcut("+")
        zoom_in.setIcon(self.style().standardIcon(self.style().StandardPixmap.SP_ArrowUp))
        zoom_in.triggered.connect(lambda: self.view._zoom_by(1.2))
        view_menu.addAction(zoom_in)
        zoom_out = QAction(_t("Zoom out"), self)
        zoom_out.setShortcut("-")
        zoom_out.setIcon(self.style().standardIcon(self.style().StandardPixmap.SP_ArrowDown))
        zoom_out.triggered.connect(lambda: self.view._zoom_by(1 / 1.2))
        view_menu.addAction(zoom_out)
        # Toolbar toggle (checked = light) and a menu choice that names both
        # states: a single "White work area" tick read the same in both.
        background_action = QAction(_t("Switch between light and dark work area"), self)
        background_action.setCheckable(True)
        background_action.setToolTip(_t("Switch between light and dark work area"))
        background_action.setStatusTip(background_action.toolTip())
        background_action.toggled.connect(self._set_white_background)
        area_menu = view_menu.addMenu(_t("Work area"))
        area_group = QActionGroup(self)
        self.work_area_actions = {}
        for light, label in ((True, _t("Light")), (False, _t("Dark"))):
            action = QAction(label, self)
            action.setCheckable(True)
            action.setChecked(light == (not self._dark_background))
            action.triggered.connect(lambda _checked=False, light=light: background_action.setChecked(light))
            area_group.addAction(action)
            area_menu.addAction(action)
            self.work_area_actions[light] = action
        background_action.toggled.connect(lambda light: self.work_area_actions[light].setChecked(True))
        self.background_action = background_action
        theme_menu = view_menu.addMenu(_t("Theme"))
        theme_group = QActionGroup(self)
        current_theme = _saved_theme()
        for code, label in (("system", _t("Follow the system")), ("light", _t("Light")), ("dark", _t("Dark"))):
            action = QAction(label, self)
            action.setCheckable(True)
            action.setChecked(code == current_theme)
            action.triggered.connect(lambda _checked=False, code=code: _choose_theme(code))
            theme_group.addAction(action)
            theme_menu.addAction(action)
        view_menu.addSeparator()
        info_action = QAction(_t("Drawing information…"), self)
        info_action.triggered.connect(self._show_drawing_info)
        view_menu.addAction(info_action)
        self.dim_source_action = QAction(_t("Dim source drawing behind results"), self)
        self.dim_source_action.setCheckable(True)
        self.dim_source_action.setChecked(True)
        self.dim_source_action.toggled.connect(lambda _checked: self._apply_source_dimming())
        view_menu.addAction(self.dim_source_action)
        view_menu.addSeparator()
        language_menu = view_menu.addMenu(_t("Language / Dil"))
        self.language_actions = {}
        for code, name in arayuz_dili.DIL_ADLARI:
            action = QAction(name, self)
            action.setCheckable(True)
            action.setChecked(code == arayuz_dili.DIL)
            action.triggered.connect(lambda _checked=False, code=code: self._choose_language(code))
            language_menu.addAction(action)
            self.language_actions[code] = action
        view_menu.addSeparator()
        view_menu.addAction(self.layer_dock.toggleViewAction())
        view_menu.addAction(self.props_dock.toggleViewAction())
        view_menu.addAction(self.results_dock.toggleViewAction())

        analysis_menu = self.menuBar().addMenu(_t("Analysis"))
        self.select_region_action = QAction(_t("Select analysis region…"), self)
        self.select_region_action.setCheckable(True)
        self.select_region_action.setToolTip(_t("Drag a rectangle to select a region in world coordinates"))
        self.select_region_action.setStatusTip(self.select_region_action.toolTip())
        self.select_region_action.toggled.connect(self.view.set_region_selection_mode)
        analysis_menu.addAction(self.select_region_action)
        self.analyze_action = QAction(_t("Analyze selected region"), self)
        self.analyze_action.setToolTip(_t("Run the existing analysis engine without blocking the interface"))
        self.analyze_action.setStatusTip(self.analyze_action.toolTip())
        self.analyze_action.triggered.connect(lambda _checked=False: self._start_analysis())
        analysis_menu.addAction(self.analyze_action)
        self.analyze_whole_action = QAction(_t("Analyze whole drawing as one floor plan"), self)
        self.analyze_whole_action.setToolTip(
            _t("Use when the file contains a single floor plan only (no sections or details); "
            "no region selection needed"))
        self.analyze_whole_action.setStatusTip(self.analyze_whole_action.toolTip())
        self.analyze_whole_action.triggered.connect(lambda _checked=False: self._start_analysis(whole_plan=True))
        analysis_menu.addAction(self.analyze_whole_action)
        analysis_menu.addAction(self.cancel_analysis_action)
        self.estimated_axes_action = QAction(_t("Write estimated axes to DXF (AKS_TAHMIN)"), self)
        self.estimated_axes_action.setCheckable(True)
        self.estimated_axes_action.setChecked(False)
        self.estimated_axes_action.setToolTip(
            _t("Explicitly export unverified column-center references as dashed geometry on the separate AKS_TAHMIN layer")
        )
        analysis_menu.addAction(self.estimated_axes_action)
        self.calibrate_action = QAction(_t("Calibrate custom scale…"), self)
        self.calibrate_action.setToolTip(_t("Enter one or more known physical distances between raw WCS points"))
        self.calibrate_action.triggered.connect(self._open_calibration_dialog)
        analysis_menu.addAction(self.calibrate_action)
        self.reset_calibration_action = QAction(_t("Clear active calibration"), self)
        self.reset_calibration_action.setToolTip(
            _t("Clear the active scale hypothesis and stale analysis; saved calibration history is retained")
        )
        self.reset_calibration_action.setEnabled(False)
        self.reset_calibration_action.triggered.connect(self._clear_active_calibration)
        # Nothing to select, analyse or calibrate before a drawing is open
        # (language audit #22); _drawing_loaded enables them.
        for action in self._drawing_actions():
            action.setEnabled(False)
        analysis_menu.addAction(self.reset_calibration_action)
        analysis_menu.addSeparator()
        code_menu = analysis_menu.addMenu(_t("Design code"))
        code_menu.setToolTipsVisible(True)
        self._design_code = self._saved_design_code()
        self.design_code_actions = {}
        for code, name in (("TBDY2018", _t("TBDY 2018 (Turkish Building Earthquake Code)")),
                           ("EN1998-1", _t("EN 1998-1:2004 (Eurocode 8, experimental)"))):
            action = QAction(name, self)
            action.setCheckable(True)
            action.setChecked(code == self._design_code)
            action.setToolTip(_t("Wall definition and minimum column prescreen thresholds; applies to the next analysis"))
            action.triggered.connect(lambda _checked=False, code=code: self._choose_design_code(code))
            code_menu.addAction(action)
            self.design_code_actions[code] = action

        analysis_menu.addSeparator()
        next_uncertain = QAction(_t("Next uncertain item"), self)
        next_uncertain.setShortcut("F3")
        next_uncertain.triggered.connect(lambda: self._go_to_uncertain(1))
        analysis_menu.addAction(next_uncertain)
        previous_uncertain = QAction(_t("Previous uncertain item"), self)
        previous_uncertain.setShortcut("Shift+F3")
        previous_uncertain.triggered.connect(lambda: self._go_to_uncertain(-1))
        analysis_menu.addAction(previous_uncertain)
        for text, shortcut, state in ((_t("Mark result as correct"), "Ctrl+1", kontrol_deposu.DOGRU),
                                      (_t("Mark result as wrong"), "Ctrl+2", kontrol_deposu.YANLIS),
                                      (_t("Clear check mark"), "Ctrl+0", None)):
            action = QAction(text, self)
            action.setShortcut(shortcut)
            action.triggered.connect(lambda _checked=False, state=state: self._mark_current_result(state))
            analysis_menu.addAction(action)

        self.unit_combo = QComboBox()
        self.unit_combo.addItem(_t("Auto (safe)"), None)
        for unit in ("mm", "cm", "m"):
            self.unit_combo.addItem(unit, unit)
        # Fit the longest entry in every interface language (German is longest).
        self.unit_combo.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToContents)
        self.unit_combo.setMinimumWidth(150)
        self.unit_combo.setToolTip(_t("Automatic mode stops on unit ambiguity. Explicit units remain identified as user assumptions."))
        self.unit_combo.setStatusTip(self.unit_combo.toolTip())

        toolbar = QToolBar(_t("View tools"), self)
        toolbar.setObjectName("viewToolbar")
        toolbar.setMovable(True)
        toolbar.setIconSize(QSize(18, 18))
        toolbar.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly)
        # Drawn in the palette's colours; redrawn when the palette changes
        # (_refresh_theme_colors), so a theme switch never leaves light icons
        # on a light toolbar.
        self._themed_icons = [(open_action, "open"), (fit_action, "fit"), (zoom_in, "zoom_in"),
                              (zoom_out, "zoom_out"), (background_action, "background"),
                              (self.select_region_action, "region"), (self.analyze_action, "analyze"),
                              (self.calibrate_action, "scale"), (self.analyze_whole_action, "fit"),
                              (self.export_result_action, "export")]
        self._apply_themed_icons()
        for action, tip in ((open_action, _t("Open DXF (Ctrl+O)")), (fit_action, _t("Fit drawing (F)")),
                            (zoom_in, _t("Zoom in (+)")), (zoom_out, _t("Zoom out (−)")),
                            (background_action, _t("Switch between light and dark work area"))):
            action.setToolTip(tip)
            action.setStatusTip(tip)
        toolbar.addAction(open_action)
        # One click from a result to the marked drawing (was File → Export…);
        # disabled until an analysis result exists.
        self.export_result_action.setToolTip(_t("Export analysis DXF…"))
        toolbar.addAction(self.export_result_action)
        toolbar.addAction(fit_action)
        toolbar.addAction(zoom_in)
        toolbar.addAction(zoom_out)
        toolbar.addSeparator()
        toolbar.addAction(background_action)
        self.addToolBar(toolbar)

        analysis_toolbar = QToolBar(_t("Analysis"), self)
        analysis_toolbar.setObjectName("analysisToolbar")
        analysis_toolbar.setMovable(True)
        analysis_toolbar.setIconSize(QSize(18, 18))
        # The main workflow (region → analyse) must be readable without
        # hovering: icon plus a short label.
        analysis_toolbar.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        self.reset_calibration_action.setIcon(self.style().standardIcon(self.style().StandardPixmap.SP_DialogResetButton))
        self.select_region_action.setToolTip(_t("Select analysis region (drag rectangle)"))
        self.select_region_action.setIconText(_t("1 · Select region"))
        self.analyze_action.setIconText(_t("2 · Analyze region"))
        self.analyze_whole_action.setIconText(_t("Whole drawing = one plan"))
        self.calibrate_action.setIconText(_t("Calibrate"))
        self.reset_calibration_action.setIconText(_t("Clear calibration"))
        analysis_toolbar.addAction(self.select_region_action)
        analysis_toolbar.addAction(self.analyze_action)
        analysis_toolbar.addAction(self.analyze_whole_action)
        analysis_toolbar.addAction(self.calibrate_action)
        analysis_toolbar.addAction(self.reset_calibration_action)
        analysis_toolbar.addSeparator()
        analysis_toolbar.addWidget(QLabel(_t("Unit")))
        analysis_toolbar.addWidget(self.unit_combo)
        self.plan_combo = QComboBox()
        self.plan_combo.setMinimumWidth(220)
        self.plan_combo.setToolTip(
            _t("Floor plans found by their titles (… KALIP PLANI) and the columns above them. "
            "Choosing one selects its region; check the frame before analysing."))
        self.plan_combo.activated.connect(self._plan_chosen)
        self._plan_combo_action = analysis_toolbar.addWidget(self.plan_combo)
        self._plan_combo_action.setVisible(False)
        self._plan_regions: list = []
        self.addToolBar(analysis_toolbar)

        find_action = QAction(_t("Search results"), self)
        find_action.setShortcut("Ctrl+F")
        find_action.triggered.connect(self._focus_results_filter)
        self.addAction(find_action)
        help_menu = self.menuBar().addMenu(_t("Help"))
        guide_action = QAction(_t("User guide…"), self)
        guide_action.setShortcut("F1")
        guide_action.triggered.connect(self._show_user_guide)
        help_menu.addAction(guide_action)
        quick_action = QAction(_t("Quick start…"), self)
        quick_action.triggered.connect(self._show_quick_start)
        help_menu.addAction(quick_action)
        keys_action = QAction(_t("Keyboard and mouse…"), self)
        keys_action.triggered.connect(self._show_shortcuts)
        help_menu.addAction(keys_action)
        system_action = QAction(_t("System check…"), self)
        system_action.triggered.connect(self._show_system_check)
        help_menu.addAction(system_action)
        help_menu.addSeparator()
        log_action = QAction(_t("Open error log folder"), self)
        log_action.triggered.connect(self._open_error_log_folder)
        help_menu.addAction(log_action)
        about_action = QAction(_t("About SCA"), self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)

    def _show_about(self):
        from gui.marka import MarkaLogosu, surum
        dialog = QDialog(self)
        dialog.setWindowTitle(_t("About SCA"))
        layout = QVBoxLayout(dialog)
        layout.addWidget(MarkaLogosu(dialog))
        version = QLabel(f"SCA · {surum()}\nMIT", dialog)
        version.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(version)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close, dialog)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        dialog.exec()

    def _system_check_rows(self, measure: bool = True) -> list[tuple[str, str]]:
        """Hardware, measured speed and the adaptations in force."""
        import platform

        from PySide6 import __version__ as pyside_version

        def gib(value):
            return _tf("{0} GB", _format_number(value / donanim.GIB, 1)) if value is not None else _t("unknown")

        total, free = donanim.bellek()
        hardware = donanim.Donanim(total, free, donanim.cekirdek_sayisi(),
                                   donanim.gpu_bilgisi() if measure else None)
        self._hardware = donanim.Donanim(total, free, hardware.cekirdek)
        classes = {"DUSUK": _t("Low (8 GB class or ≤ 2 cores)"), "ORTA": _t("Medium"),
                   "YUKSEK": _t("High (≥ 16 GB and ≥ 6 cores)")}
        gpu = hardware.gpu
        if gpu is None:
            gpu_text = _t("No OpenGL graphics context (headless or driver missing)")
        else:
            gpu_text = f"{gpu.uretici} · {gpu.aygit} · OpenGL {gpu.surum}"
            if gpu.yazilim:
                gpu_text += " · " + _t("software renderer (drawn by the processor)")
        rows = [
            (_t("Operating system"), f"{platform.system()} {platform.release()} ({platform.machine()})"),
            (_t("Python / Qt"), f"{platform.python_version()} / PySide6 {pyside_version}"),
            (_t("Memory (total / free)"), f"{gib(total)} / {gib(free)}"),
            (_t("Memory used by SCA"), gib(donanim.surec_bellegi())),
            (_t("Processor cores"), str(hardware.cekirdek)),
            (_t("Graphics (GPU)"), gpu_text),
            (_t("Machine class"), classes[hardware.sinif]),
        ]
        if measure:
            rows.append((_t("Single-core speed score"),
                         _tf("{0} million operations/s (compares machines only)",
                             _format_number(donanim.islemci_olcumu() / 1e6, 1))))
        if self._drawing_memory:
            rows.append((_t("Memory of the open drawing"), gib(self._drawing_memory)))
        adaptations = []
        if hardware.sinif == "DUSUK":
            adaptations.append(_t("the open drawing is released before another is read"))
            adaptations.append(_t("memory is returned to the system after each analysis"))
        if hardware.cekirdek <= 4:
            adaptations.append(_t("the analysis runs at low priority so the window stays responsive"))
        adaptations.append(_t("a warning is shown when an analysis may not fit in free memory"))
        rows.append((_t("Adaptations in force"), "; ".join(adaptations)))
        rows.append((_t("Graphics use"), _t("The drawing is painted by Qt's raster engine on every machine; "
                                             "analysis results never depend on the graphics card.")))
        return rows

    def _show_system_check(self) -> None:
        rows = self._system_check_rows()
        dialog = QDialog(self)
        dialog.setWindowTitle(_t("System check"))
        layout = QVBoxLayout(dialog)
        table = QTableWidget(len(rows), 2, dialog)
        table.setHorizontalHeaderLabels([_t("Item"), _t("Value")])
        table.verticalHeader().setVisible(False)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.setWordWrap(True)
        for row, (key, value) in enumerate(rows):
            table.setItem(row, 0, QTableWidgetItem(key))
            table.setItem(row, 1, QTableWidgetItem(value))
        table.horizontalHeader().setStretchLastSection(True)
        table.resizeColumnToContents(0)
        table.resizeRowsToContents()
        layout.addWidget(table)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close, parent=dialog)
        buttons.button(QDialogButtonBox.StandardButton.Close).setText(_t("Close"))
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        dialog.resize(760, 420)
        dialog.exec()

    def _open_error_log_folder(self) -> None:
        """Show the local error log folder in the file manager (created if missing)."""
        from PySide6.QtCore import QUrl
        from PySide6.QtGui import QDesktopServices

        folder = hata_gunlugu.gunluk_dizini()
        try:
            folder.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            self.statusBar().showMessage(_tf("The error log folder could not be created: {0}", exc), 10000)
            return
        if not QDesktopServices.openUrl(QUrl.fromLocalFile(str(folder))):
            box = QMessageBox(
                QMessageBox.Icon.Warning, _t("Could not open error log folder"),
                _tf("The system file manager did not open this folder:\n{0}\n\nUse Copy path to open it manually.", folder),
                QMessageBox.StandardButton.NoButton, self,
            )
            box.setOption(QMessageBox.Option.DontUseNativeDialog, True)
            copy_button = box.addButton(_t("Copy path"), QMessageBox.ButtonRole.ActionRole)
            close_button = box.addButton(_t("Close"), QMessageBox.ButtonRole.AcceptRole)
            box.setDefaultButton(close_button)
            box.buttonClicked.connect(
                lambda button: QApplication.clipboard().setText(str(folder))
                if button is copy_button else None
            )
            box.exec()

    def _build_statusbar(self):
        self.coords_label = self._label(_t("X —   Y —   (raw drawing units)"))
        self.doc_label = self._label(_t("No drawing"))
        self.region_label = self._label(_t("Region: not selected"))
        # The whole unit text is in the results panel; here its first words.
        self.unit_status_statusbar = _KisaltilanEtiket(_t("UNIT: not analyzed"), min_chars=16,
                                                       auto_tooltip=False, hint_chars=48)
        self.unit_status_statusbar.setToolTip(_t("Unit selection and DXF header conflict remain visible here"))
        # A temporary message (progress of a read or an analysis, a hint, an
        # export result) is shown in this label, in the coordinates' place.
        # Qt paints a message itself only left of the first permanent widget;
        # the coordinates were that widget, with stretch, so the message area
        # was 0 px wide and no message was ever visible (UX audit 2026-12-16).
        # A long message ends in "…" and shows the whole text on hover.
        # Preferred width: a whole progress line ("… · beams · 12 s"); when
        # the bar is short of space every label gives up the same amount.
        self.message_label = _KisaltilanEtiket(min_chars=12, hint_chars=64)
        self.message_label.setTextFormat(Qt.TextFormat.PlainText)
        self.message_label.hide()
        # Shown only while an analysis runs, next to its progress message;
        # before, cancelling was reachable only through the Analysis menu.
        self.cancel_analysis_button = QToolButton()
        self.cancel_analysis_button.setDefaultAction(self.cancel_analysis_action)
        self.cancel_analysis_button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextOnly)
        self.cancel_analysis_button.hide()
        bar = self.statusBar()
        bar.addPermanentWidget(self.message_label, 1)
        bar.addPermanentWidget(self.coords_label, 1)
        bar.addPermanentWidget(self.cancel_analysis_button)
        # No stretch: the unit box fits its text (whole text on hover) and the
        # free width goes to the message, or to the coordinates.
        bar.addPermanentWidget(self.unit_status_statusbar)
        bar.addPermanentWidget(self.region_label)
        bar.addPermanentWidget(self.doc_label)
        bar.messageChanged.connect(self._show_status_message)

    def _show_status_message(self, text: str) -> None:
        """While a temporary message is shown it takes the coordinates' place."""
        # A progress line ends in its clock ("… · beams · 12 s"): its middle
        # gives way, so a long read or analysis never looks frozen in a narrow
        # bar. Any other message ends in "…".
        progress = bool(text) and text == getattr(self, "_busy_message", "")
        self.message_label.set_elide_mode(
            Qt.TextElideMode.ElideMiddle if progress else Qt.TextElideMode.ElideRight)
        self.message_label.setText(text)
        self.message_label.setVisible(bool(text))
        self.coords_label.setVisible(not text)

    @staticmethod
    def _label(text: str):
        # Elided, never painted over its neighbour in a small window.
        return _KisaltilanEtiket(text)

    _RECENT_KEY = "arayuz/son_dosyalar"
    _RECENT_LIMIT = 8

    def _recent_files(self) -> list[str]:
        try:
            value = arayuz_dili.ayarlar().value(self._RECENT_KEY, [])
        except Exception:  # noqa: BLE001 - a preference must never disturb the viewer
            return []
        if isinstance(value, str):
            value = [value]
        return [str(path) for path in (value or []) if isinstance(path, str) and path]

    def _remember_recent_file(self, file_path: str) -> None:
        path = os.path.abspath(file_path)
        files = [path] + [other for other in self._recent_files() if other != path]
        try:
            arayuz_dili.ayarlar().setValue(self._RECENT_KEY, files[:self._RECENT_LIMIT])
        except Exception:  # noqa: BLE001
            return
        self._rebuild_recent_menu()

    def _rebuild_recent_menu(self) -> None:
        menu = getattr(self, "recent_menu", None)
        if menu is None:
            return
        menu.clear()
        files = [path for path in self._recent_files() if os.path.exists(path)]
        for path in files:
            action = QAction(Path(path).name, self)
            action.setToolTip(path)
            action.setStatusTip(path)
            action.triggered.connect(lambda _checked=False, path=path: self.open_drawing(path))
            menu.addAction(action)
        menu.setEnabled(bool(files))

    def _open_dialog(self):
        path, _ = QFileDialog.getOpenFileName(self, _t("Open CAD drawing"), "", _t("CAD drawings (*.dxf *.dwg)"))
        if path:
            self.open_drawing(path)

    def _open_calibration_dialog(self):
        if not self._file_path:
            self.statusBar().showMessage(_t("Open a drawing before calibrating its scale"), 5000)
            return
        if self._calibration_dialog is not None:
            dialog = self._calibration_dialog
            if self.view._calibration_pick_slot is not None:
                self.view.set_calibration_pick_slot(None)
                dialog.pick_cancelled()
            dialog.show()
            dialog.raise_()
            dialog.activateWindow()
            return
        selected = self.unit_combo.currentData() or "cm"
        try:
            suggestions = dimension_suggestions(self._doc_for_color, region=self._region_bounds)
            exploded = exploded_dimension_evidence(self._doc_for_color, region=self._region_bounds)
            block_dimensions = block_dimension_count(self._doc_for_color)
            saved = self._calibration_store.matching(
                self._file_path, self._source_sha256, region=self._region_bounds
            ) if self._source_sha256 else None
            stale = self._calibration_store.has_stale_record(
                self._file_path, self._source_sha256, region=self._region_bounds
            ) if self._source_sha256 else False
            other_region_saved = self._calibration_store.has_other_region_record(
                self._file_path, self._source_sha256, region=self._region_bounds
            ) if self._source_sha256 else False
        except (OSError, ValueError, TypeError) as exc:
            suggestions, exploded, saved, stale, block_dimensions, other_region_saved = (), {}, None, False, 0, False
            self.statusBar().showMessage(_tf("Calibration history unavailable: {0}", exc), 8000)
        raw_insunits = self._doc_for_color.header.get("$INSUNITS")
        header_context = (
            _tf("Header $INSUNITS={0} ({1}); this does not verify the selected physical unit.", raw_insunits, _header_unit(raw_insunits))
            if raw_insunits not in (None, 0) else _t("Header units are unset/unspecified; calibration remains a user hypothesis.")
        )
        dialog = ScaleCalibrationDialog(
            self, selected, pick_callback=self._request_calibration_point,
            dimension_rows=suggestions, saved_record=saved,
            exploded_rows=exploded.get("evidence", ()),
            exploded_scale_groups=exploded.get("scale_hypothesis_groups", ()),
            stale_saved_record=stale, highlight_callback=self._highlight_calibration_span,
            preview_callback=self._update_calibration_overlay_from_dialog,
            header_context=header_context, block_dimension_total=block_dimensions,
            analysis_region=self._region_bounds, other_region_saved=other_region_saved,
        )
        self._calibration_dialog = dialog
        dialog.accepted.connect(self._calibration_applied)
        dialog.finished.connect(lambda result, active=dialog: self._calibration_dialog_finished(result, active))
        dialog.setModal(False)
        dialog.show()
        dialog.raise_()
        dialog.activateWindow()

    def _calibration_applied(self, dialog: ScaleCalibrationDialog | None = None):
        dialog = dialog or self._calibration_dialog
        if dialog is None:
            return
        if dialog.result is None or dialog.result.olcek_modeli is None:
            return
        if dialog.analysis_region != self._region_bounds:
            self.statusBar().showMessage(
                _t("Calibration was not applied because the selected WCS region changed while the dialog was open."), 8000
            )
            return
        if dialog.analysis_region is not None:
            xmin, ymin, xmax, ymax = dialog.analysis_region
            if any(
                not (xmin <= point[0] <= xmax and ymin <= point[1] <= ymax)
                for reference in dialog.references for point in (reference.nokta_a, reference.nokta_b)
            ):
                self.statusBar().showMessage(
                    _t("Calibration not applied: every reference endpoint must lie inside the selected WCS region."), 8000
                )
                return
        self._calibration_result = dialog.result
        self._calibration_region_bounds = dialog.analysis_region
        self._calibration_from_labels = False
        self.reset_calibration_action.setEnabled(True)
        self._clear_stale_analysis(_t("The active calibration changed; previous analysis results were cleared."))
        unit = dialog.result.birim
        index = self.unit_combo.findData(unit)
        if index >= 0:
            self.unit_combo.setCurrentIndex(index)
        self.unit_combo.setEnabled(False)
        model = dialog.result.olcek_modeli
        self.unit_status_statusbar.setText(
            _tf("UNIT: CUSTOM {0} · {1:.8g} raw/unit", unit, model.ham_birim_per_birim)
        )
        self.unit_status_statusbar.setToolTip(
            _t("User-supplied calibration is an explicit scale hypothesis. WCS coordinates and geometry remain raw; "
            "INSUNITS conflicts and physical-check restrictions remain active. Physical evidence is user-attested, not software-audited.")
        )
        evidence_state = (
            _t("user-attested external references") if dialog.result.fiziksel_dogrulama_beyanli
            else _t("owner-reviewed drawing scale") if dialog.result.proje_olcusu_dogrulandi
            else _t("unverified scale hypothesis")
        )
        self.unit_status_statusbar.setText(
            _tf("UNIT: CUSTOM {0} · {1:.8g} raw/unit · {2}", unit, model.ham_birim_per_birim, evidence_state)
        )
        try:
            if self._source_sha256:
                self._calibration_store.save(self._file_path, self._source_sha256,
                                             unit, dialog.references, region=dialog.analysis_region)
                scope = _t("selected region and exact source hash") if dialog.analysis_region else _t("whole drawing and exact source hash")
                message = _tf("Calibration applied and saved for this {0}", scope)
            else:
                message = _t("Calibration applied; source hash unavailable, so it was not saved")
        except (OSError, TypeError, ValueError) as exc:
            message = _tf("Calibration applied but could not be saved: {0}", exc)
        self.statusBar().showMessage(message, 10000)
        self._update_calibration_overlay_from_dialog(dialog)

    def _calibration_dialog_finished(self, result: int, dialog=None):
        dialog = dialog or self._calibration_dialog
        if dialog is None:
            return
        if self._calibration_dialog is dialog:
            self.view.set_calibration_pick_slot(None)
        if result != QDialog.DialogCode.Accepted:
            if self._calibration_dialog is dialog:
                self._restore_active_calibration_overlay()
        if self._calibration_dialog is dialog:
            self._calibration_dialog = None
        dialog.deleteLater()

    def _restore_active_calibration_overlay(self):
        spans = []
        if self._calibration_result is not None:
            spans = [
                (reference.nokta_a, reference.nokta_b, _tf("Reference {0}", index + 1))
                for index, reference in enumerate(self._calibration_result.referanslar)
            ]
        self._draw_calibration_spans(spans)

    def _clear_stale_analysis(self, message: str):
        if self._analysis_worker is not None and self._analysis_worker.isRunning():
            self._cancel_analysis()
            self.statusBar().showMessage(message + _t(" Cancellation requested for the running analysis."), 8000)
            return
        self._clear_analysis_output()
        self._last_report = None
        self._last_axis_report = None
        self._clear_analysis_graphics()
        self.results_table.setRowCount(0)
        self.analyze_action.setEnabled(True)
        self.analyze_whole_action.setEnabled(True)
        self.statusBar().showMessage(message, 8000)

    def _clear_active_calibration(self):
        if self._analysis_worker is not None and self._analysis_worker.isRunning():
            self.statusBar().showMessage(_t("Wait for or cancel the running analysis before clearing calibration."), 7000)
            return
        if self._calibration_dialog is not None:
            self._calibration_dialog.reject()
        self.view.set_calibration_pick_slot(None)
        self._calibration_result = None
        self._calibration_region_bounds = None
        self._calibration_from_labels = False
        self.unit_combo.setEnabled(True)
        self.unit_combo.setCurrentIndex(0)
        self.reset_calibration_action.setEnabled(False)
        self._clear_calibration_overlay()
        self._clear_stale_analysis(_t("Active calibration cleared. Saved calibration history remains available for review."))

    def _request_calibration_point(self, slot: int):
        self.select_region_action.setChecked(False)
        self.view.set_region_selection_mode(False)
        self.view.set_calibration_pick_slot(slot)
        self.view.setFocus(Qt.FocusReason.OtherFocusReason)
        self.statusBar().showMessage(
            _tf("Pick point {0}; endpoint/midpoint snaps are active. ESC cancels.", 'A' if slot == 0 else 'B'), 30000
        )

    def _calibration_pick_cancelled(self):
        if self._calibration_dialog is not None:
            self._calibration_dialog.pick_cancelled()
        self.statusBar().showMessage(_t("Calibration point selection cancelled"), 5000)

    def _calibration_snap_hover(self, scene_point: QPointF):
        nearest = self._nearest_calibration_snap(scene_point)
        if nearest is not None:
            _point, kind, handle, layer, _distance = nearest
            self.statusBar().showMessage(_tf("{0} snap · {1} · {2}", _SNAP_NAMES[kind](), handle, layer), 1000)

    def _nearest_calibration_snap(self, scene_point: QPointF):
        if self._calibration_snap_dirty:
            # Built on first use: only calibration picking needs it, and on a
            # whole-project sheet it cost ~1 s and ~100 MB at every open.
            self._build_calibration_snap_index()
            self._calibration_snap_dirty = False
        if not self._calibration_snap_points:
            return None
        scale = math.hypot(self.view.transform().m11(), self.view.transform().m12())
        if not math.isfinite(scale) or scale <= 0:
            return None
        margin = 14.0 / scale
        left = bisect.bisect_left(self._calibration_snap_x, scene_point.x() - margin)
        right = bisect.bisect_right(self._calibration_snap_x, scene_point.x() + margin)
        cursor = self.view.mapFromScene(scene_point)
        best = None
        for x, y, kind, handle, layer in self._calibration_snap_points[left:right]:
            layer_item = self._layer_items.get(layer)
            if not self._source_drawing_visible or (layer_item is not None and not layer_item.isVisible()):
                continue
            viewport_point = self.view.mapFromScene(QPointF(x, y))
            distance = math.hypot(viewport_point.x() - cursor.x(), viewport_point.y() - cursor.y())
            if distance <= 14.0 and (best is None or (distance, kind != "endpoint") < (best[4], best[1] != "endpoint")):
                best = (QPointF(x, y), kind, handle, layer, distance)
        return best

    def _calibration_point_picked(self, slot: int, scene_point: QPointF):
        if self._calibration_dialog is None:
            return
        snap = self._nearest_calibration_snap(scene_point)
        if snap is not None:
            picked, kind, handle, layer, _distance = snap
            description = _tf("{0} snap · {1} · {2}", _SNAP_NAMES[kind](), handle, layer)
        else:
            picked = scene_point
            description = _t("free WCS point · no snap within 14 screen pixels")
        wcs = (float(picked.x()), float(-picked.y()))
        self._calibration_dialog.set_picked_point(slot, wcs, description)
        self._update_calibration_overlay_from_dialog(self._calibration_dialog)

    def _build_calibration_snap_index(self):
        candidates = set()
        for record in self.records:
            if record.entity_type not in {"LINE", "LWPOLYLINE", "POLYLINE"}:
                continue
            entity = record.entity
            try:
                if record.entity_type == "LINE":
                    start = entity.dxf.start
                    end = entity.dxf.end
                    vertices = [(float(start.x), float(start.y)), (float(end.x), float(end.y))]
                    closed = False
                elif record.entity_type == "LWPOLYLINE":
                    if any(abs(float(point[2])) > 0 for point in entity.get_points("xyb")):
                        continue
                    vertices = [(float(point.x), float(point.y)) for point in entity.vertices_in_wcs()]
                    closed = bool(entity.closed)
                else:
                    if any(abs(float(vertex.dxf.get("bulge", 0))) > 0 for vertex in entity.vertices):
                        continue
                    vertices = [(float(point.x), float(point.y)) for point in entity.points_in_wcs()]
                    closed = bool(entity.is_closed)
                if not vertices or not all(math.isfinite(value) for point in vertices for value in point):
                    continue
                handle = record.handle or record.analysis_handle or _t("(source handle unavailable)")
                scene_points = [(x, -y) for x, y in vertices]
                for x, y in scene_points:
                    candidates.add((x, y, "endpoint", handle, record.layer))
                segments = list(zip(scene_points, scene_points[1:]))
                if closed and len(scene_points) > 2:
                    segments.append((scene_points[-1], scene_points[0]))
                for start, end in segments:
                    candidates.add(((start[0] + end[0]) / 2.0,
                                    (start[1] + end[1]) / 2.0,
                                    "midpoint", handle, record.layer))
            except Exception:
                continue
        self._calibration_snap_points = sorted(candidates, key=lambda item: item[0])
        self._calibration_snap_x = [item[0] for item in self._calibration_snap_points]

    def _clear_calibration_overlay(self):
        for item in self._calibration_overlay_items:
            try:
                self.scene.removeItem(item)
            except RuntimeError:
                pass
        self._calibration_overlay_items.clear()

    def _highlight_calibration_span(self, point_a, point_b, handle=""):
        self._draw_calibration_spans([(point_a, point_b, str(handle))])

    def _update_calibration_overlay_from_dialog(self, dialog):
        spans = []
        if all(dialog._point_chosen):
            spans.append((dialog._point(0), dialog._point(1), "A–B"))
        elif dialog._point_chosen[0]:
            spans.append((dialog._point(0), None, "A"))
        elif dialog._point_chosen[1]:
            spans.append((dialog._point(1), None, "B"))
        self._draw_calibration_spans(spans)

    def _draw_calibration_spans(self, spans):
        self._clear_calibration_overlay()
        for point_a, point_b, label in spans:
            points = [(float(point_a[0]), -float(point_a[1]))]
            if point_b is not None:
                points.append((float(point_b[0]), -float(point_b[1])))
            path = QPainterPath(QPointF(*points[0]))
            if len(points) == 2:
                path.lineTo(QPointF(*points[1]))
            line = QGraphicsPathItem(path)
            pen = QPen(QColor("#ffb000"), 2.0)
            pen.setCosmetic(True)
            line.setPen(pen)
            line.setZValue(40)
            self.scene.addItem(line)
            self._calibration_overlay_items.append(line)
            for index, (x, y) in enumerate(points):
                marker = QGraphicsEllipseItem(-5, -5, 10, 10)
                marker.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIgnoresTransformations, True)
                marker.setPos(x, y)
                marker.setBrush(QColor("#ffb000"))
                marker.setPen(QPen(QColor("#15191e"), 1.0))
                marker.setZValue(41)
                self.scene.addItem(marker)
                self._calibration_overlay_items.append(marker)
                text = QGraphicsSimpleTextItem((label if len(points) == 1 else ("A" if index == 0 else "B")))
                text.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIgnoresTransformations, True)
                text.setBrush(QColor("#ffcf66"))
                text.setPos(x + 7, y - 17)
                text.setZValue(42)
                self.scene.addItem(text)
                self._calibration_overlay_items.append(text)

    def open_drawing(self, file_path: str, devralinan: DevirPaketi | None = None):
        """Read a drawing; ``devralinan`` (see ``_devir_paketi``) hands over one already read."""
        if self._calibration_dialog is not None:
            self._calibration_dialog.reject()
        busy = ((self._analysis_worker is not None and self._analysis_worker.isRunning())
                or (self._load_worker is not None and self._load_worker.isRunning()))
        if busy and devralinan is not None and devralinan.owner is not None:
            devralinan.owner.cleanup()      # never left without an owner
        if self._analysis_worker is not None and self._analysis_worker.isRunning():
            self.statusBar().showMessage(
                _t("Wait for the current analysis to finish before opening another drawing"), 8000
            )
            return
        if self._load_worker is not None and self._load_worker.isRunning():
            self.statusBar().showMessage(_t("A CAD drawing is already loading"), 5000)
            return
        self._released_for_load = None
        if self._file_path and self._doc_for_color is not None and self._memory_is_tight():
            self._released_for_load = self._file_path
            self._release_drawing_memory()
        self.statusBar().showMessage(_t("Reading CAD drawing…"))
        self._busy_start(_t("Reading CAD drawing…"))
        self._load_worker = DrawingLoadWorker(file_path, self, devralinan=devralinan)
        self._load_worker.completed.connect(self._load_worker_completed)
        self._load_worker.failed.connect(self._load_worker_failed)
        self._load_worker.finished.connect(self._load_worker_finished)
        self._load_worker.start()

    # A worker's result and its ``finished`` are two queued signals; the busy
    # clock stops when the result is handled, so a timeout between the two
    # cannot write "Reading… 0 s" over the result message.
    # Queued worker signals. Qt still delivers a worker's queued signals after
    # this window let the worker go (closed, or replaced it while its signals
    # waited), with sender() None once the worker was deleted. Only the
    # current worker's signals reach the handlers below; a late result is
    # released, never shown (Codex B2 lifecycle).
    def _gecikmis_isci(self, current) -> bool:
        return current is None or self.sender() is not current

    def _load_worker_completed(self, payload):
        if self._gecikmis_isci(self._load_worker):
            loaded = payload if isinstance(payload, YuklemeSonucu) else YuklemeSonucu(*payload)
            if loaded.owner is not None:
                loaded.owner.cleanup()
            worker = self.sender()
            if worker is not None:
                worker._reader_owner = None
            return
        self._busy_stop()       # the clock must not overwrite the result before ``finished``
        self._drawing_loaded(payload)

    def _load_worker_failed(self, message: str):
        if not self._gecikmis_isci(self._load_worker):
            self._busy_stop()
            self._drawing_load_failed(message)

    def _load_worker_finished(self):
        if self._gecikmis_isci(self._load_worker):
            worker = self.sender()
            if worker is not None:
                worker.deleteLater()
            return
        self._drawing_load_finished()

    def _analysis_worker_completed(self, results):
        if self._gecikmis_isci(self._analysis_worker):
            worker = self.sender()
            if worker is not None:
                worker.release_output()
            return
        self._busy_stop()
        self._analysis_completed(results)

    def _analysis_worker_failed(self, message: str):
        if not self._gecikmis_isci(self._analysis_worker):
            self._busy_stop()
            self._analysis_failed(message)

    def _analysis_worker_cancelled(self):
        if self._gecikmis_isci(self._analysis_worker):
            worker = self.sender()
            if worker is not None:
                worker.release_output()
            return
        self._busy_stop()
        self._analysis_cancelled()

    def _analysis_worker_finished(self):
        if self._gecikmis_isci(self._analysis_worker):
            worker = self.sender()
            if worker is not None:
                worker.deleteLater()
            return
        self._analysis_finished()

    def _drawing_load_failed(self, message: str):
        # Home folder as "~": the box is often photographed for a bug report.
        _message_box(QMessageBox.Icon.Critical, self, _t("CAD drawing could not be opened"),
                     hata_gunlugu.ev_gizle(message))
        self.statusBar().showMessage(_t("CAD load failed"), 8000)

    def _drawing_load_finished(self):
        self._busy_stop()
        worker, self._load_worker = self._load_worker, None
        source_changed = bool(getattr(worker, "kaynak_degisti", False))
        if worker is not None:
            worker.deleteLater()
        carried, self._carried_state = getattr(self, "_carried_state", None), None
        if carried:
            # The read ended without a drawing (cancel, close, failure, e.g. the
            # file was deleted during a language change): nothing can vouch
            # for the carried results; their output is released once here.
            # The status names the reason the loader found: a changed file,
            # or a read that failed for another reason (e.g. low memory).
            self._pending_region = None
            if carried.get("output_owner") is not None:
                carried["output_owner"].cleanup()
            if carried.get("report") is not None and not self._close_pending:
                self.statusBar().showMessage(
                    _t("The drawing changed on disk while the language was changed; previous results were discarded.")
                    if source_changed else
                    _t("The drawing could not be opened again after the language change; previous results were "
                       "discarded."), 10000)
        previous, self._released_for_load = self._released_for_load, None
        if previous and not self._close_pending:
            # The previous drawing was let go to make room and the new one did
            # not open (failure or cancel): open the previous one again.
            QTimer.singleShot(0, lambda: self.open_drawing(previous))
            return
        self._deferred_close_if_ready()

    def _memory_is_tight(self) -> bool:
        """Low-memory machine, or less free memory than this program now holds."""
        if self._hardware.sinif == "DUSUK":
            return True
        _total, free = donanim.bellek()
        held = donanim.surec_bellegi()
        return free is not None and held is not None and free < held

    def _release_drawing_memory(self) -> None:
        """Drop the open drawing's view and document before reading another.

        Keeps the file name (it is opened again if the new file fails); the
        new drawing replaces every field below when it loads.
        """
        self._clear_analysis_output()
        self._clear_analysis_graphics()
        self._last_report = None
        self._last_axis_report = None
        self._region_overlay = None
        self.scene.clear()
        self._selected_item = None
        self.records.clear()
        self._layer_items.clear()
        self._text_items_by_layer.clear()
        self._text_lod.clear()
        self.results_table.setRowCount(0)
        self.properties.setRowCount(0)
        self._clear_calibration_overlay()
        self._doc_for_color = None
        self.analyze_action.setEnabled(False)
        self.analyze_whole_action.setEnabled(False)
        donanim.bellegi_birak()

    def _drawing_actions(self):
        return (self.select_region_action, self.analyze_action, self.analyze_whole_action,
                self.calibrate_action)

    def _deferred_close_if_ready(self):
        if not self._close_pending:
            return
        if ((self._load_worker is not None and self._load_worker.isRunning())
                or (self._analysis_worker is not None and self._analysis_worker.isRunning())):
            return
        self._close_pending = False
        QTimer.singleShot(0, self.close)

    def _drawing_loaded(self, payload):
        with _gc_paused():
            self._drawing_loaded_unpaused(payload)

    def _drawing_loaded_unpaused(self, payload):
        loaded = payload if isinstance(payload, YuklemeSonucu) else YuklemeSonucu(*payload)
        file_path, doc, reader_owner = loaded.file_path, loaded.doc, loaded.owner
        reader_summary, start, rss_before = loaded.reader_summary, loaded.start, loaded.rss_before
        source_digest, snapshot_path = loaded.source_digest, loaded.snapshot_path
        # A queued result can arrive after closeEvent requested cancellation.
        # Release it before constructing the potentially large scene.
        if self._close_pending or (self._load_worker is not None
                                   and self._load_worker._cancel_requested.is_set()):
            if reader_owner is not None:
                reader_owner.cleanup()
            if self._load_worker is not None:
                self._load_worker._reader_owner = None
            return
        self._set_plan_choices(loaded.plans or [])
        if self._load_worker is not None:
            self._load_worker._reader_owner = None
            self._drawing_memory = self._load_worker.memory_increase
        self._released_for_load = None
        same_drawing = bool(self._file_path) and Path(self._file_path).resolve() == Path(file_path).resolve()
        if self._file_path and not same_drawing:
            for selector in self._analysis_layer_selectors.values():
                selector.blockSignals(True)
                selector.setCurrentIndex(0)
                selector.blockSignals(False)
            self._analysis_layer_selection.clear()
            self._initial_view_bounds = None
        old_reader_owner = self._reader_tempdir
        self._reader_tempdir = reader_owner
        self._reader_summary = reader_summary
        self._clear_analysis_output()
        self._clear_calibration_overlay()
        self._calibration_result = None
        self._calibration_region_bounds = None
        self._calibration_from_labels = False
        self.reset_calibration_action.setEnabled(False)
        self._last_report = None
        self._last_axis_report = None
        self.unit_combo.setEnabled(True)
        self.unit_combo.setCurrentIndex(0)
        if old_reader_owner is not None:
            old_reader_owner.cleanup()
        parse_done = time.perf_counter()
        self._doc_for_color = doc
        for action in self._drawing_actions():
            action.setEnabled(True)
        self.view.set_region_selection_mode(False)
        self.select_region_action.setChecked(False)
        self._region_bounds = None
        self.region_label.setText(_t("Region: not selected"))
        self.show_source_checkbox.setChecked(True)
        self._source_drawing_visible = True
        self._region_overlay = None
        self.scene.clear()
        self._selected_item = None
        self.records.clear()
        self._unsupported.clear()
        self._layer_counts.clear()
        self._source_counts.clear()
        self._layer_items.clear()
        self._text_items_by_layer.clear()
        self._text_lod.clear()
        self._text_lod_dirty = False
        self._text_lod_hidden = 0
        self._layer_checked.clear()
        self._analysis_graphics.clear()
        self._analysis_row_graphics.clear()
        self._analysis_graphic_rows.clear()
        self.results_table.setRowCount(0)
        self.results_table.clearSelection()
        self.properties.setRowCount(0)
        self._file_path = os.path.abspath(file_path)
        hata_gunlugu.acik_dosya_bildir(self._file_path)
        self.view.empty_hint = ""
        self._remember_recent_file(self._file_path)
        self._analysis_source_path = snapshot_path
        self._source_sha256 = source_digest
        self._kaynak_surumu = loaded.kaynak
        self._yuklenen_devir = bool(loaded.devir)
        self._dxf_version = str(doc.dxfversion)
        self._unit_code = doc.header.get("$INSUNITS")
        self._reset_unit_status()
        model = doc.modelspace()
        display = loaded.display if loaded.display is not None else _collect_display(doc)
        self._unsupported.update(display.unsupported)
        self._layer_counts.update(display.layer_counts)
        self._source_counts.update(display.source_counts)
        self.records.extend(display.records)
        per_layer_paths = display.per_layer_paths
        for spec in display.texts:
            self._add_text_item(spec)

        geometry_bounds = QRectF()
        for entries in per_layer_paths.values():
            for _path, bounds, _style in entries:
                geometry_bounds = bounds if geometry_bounds.isNull() else geometry_bounds.united(bounds)
        if geometry_bounds.isNull() or not geometry_bounds.isValid():
            geometry_bounds = QRectF(-100, -100, 200, 200)
        # Bins follow the drawing, not the first view: a whole-project file
        # zoomed onto one floor must only paint the bins on screen. (Sizing
        # bins to half the fit view left ~1 bin per layer on such files, so
        # every close-up frame painted all 200k paths.)
        chunk_width = max(geometry_bounds.width() / 64.0, 1e-12)
        chunk_height = max(geometry_bounds.height() / 64.0, 1e-12)
        for layer, entries in per_layer_paths.items():
            item = LayerBatch(layer, entries, _rgb_for_layer(doc, layer, self._dark_background),
                              geometry_bounds, (chunk_width, chunk_height),
                              self._color_resolver(layer))
            self.scene.addItem(item)
            self._layer_items[layer] = item
        self._records_index()
        self._calibration_snap_points = []
        self._calibration_snap_x = []
        self._calibration_snap_dirty = True
        self._populate_layers(doc)
        self._drawing_bounds = self.scene.itemsBoundingRect()
        if self._drawing_bounds.isNull() or not self._drawing_bounds.isValid():
            self._drawing_bounds = QRectF(-100, -100, 200, 200)
        # The scene rectangle also defines the legal pan/zoom range. Keep a
        # navigation margin measured in drawing and fitted viewport spans so
        # zooming out and dragging do not hit the scroll-bar limits at fit.
        # This does not change the extents used by fit_drawing().
        view_width = max(1, self.view.viewport().width())
        view_height = max(1, self.view.viewport().height())
        drawing_width = max(abs(self._drawing_bounds.width()), 1e-12)
        drawing_height = max(abs(self._drawing_bounds.height()), 1e-12)
        fit_scale = min(view_width / drawing_width, view_height / drawing_height)
        if not math.isfinite(fit_scale) or fit_scale <= 0:
            fit_scale = 1.0
        margin_x = 8.0 * max(drawing_width, view_width / fit_scale)
        margin_y = 8.0 * max(drawing_height, view_height / fit_scale)
        self.scene.setSceneRect(self._drawing_bounds.adjusted(-margin_x, -margin_y,
                                                             margin_x, margin_y))
        if self._initial_window:
            x1, y1, x2, y2 = self._initial_window
            self._initial_view_bounds = QRectF(min(x1, x2), -max(y1, y2), abs(x2 - x1), abs(y2 - y1))
        build_done = time.perf_counter()
        self._built_at = build_done
        if self._initial_view_bounds:
            self.fit_drawing(self._initial_view_bounds)
        else:
            self.fit_drawing()
        end = time.perf_counter()
        rss_after = _rss_bytes()
        self._load_metrics = {
            "parse_seconds": parse_done - start,
            "scene_seconds": build_done - parse_done,
            "first_paint_seconds": None,
            "total_seconds": end - start,
            "rss_delta_bytes": _rss_delta_bytes(rss_before, rss_after),
            "peak_rss_bytes": rss_after,
            "modelspace_entities": len(model),
            "display_entities": len(self.records),
            "display_layers": len(self._layer_items),
            "unsupported": sum(self._unsupported.values()),
        }
        self.view.first_paint_callback = self._record_first_paint
        unit_text = f"INSUNITS={self._unit_code}" if self._unit_code is not None else _t("INSUNITS unset")
        reader_text = ""
        if self._reader_summary:
            notices = sum(self._reader_summary.get("warning_counts", {}).values())
            reader_text = _tf(" · ACadSharp · {0} reader notices", notices)
        self.doc_label.setText(_tf("{0} · {1} · {2} displayed{3}", self._dxf_version, unit_text, _format_count(len(self.records)), reader_text))
        self.setWindowTitle(_tf("Structural CAD Analyzer — {0}", Path(self._file_path).name))
        self._region_bounds = None
        self.region_label.setText(_t("Region: not selected"))
        if self._region_overlay is not None:
            self.scene.removeItem(self._region_overlay)
            self._region_overlay = None
        warnings = sum(self._unsupported.values())
        next_step = (_t("Next: choose the unit, then Analysis → Select analysis region around one floor plan "
                     "and Analyze selected region (or Analyze whole drawing if the file is a single plan)"))
        if len(self._plan_regions) >= 2:
            next_step = (_tf("This file holds {0} floor plans: pick one in the Plan list of the Analysis toolbar (analysing the whole file as one plan is meaningless)", len(self._plan_regions)))
        elif self._plan_regions and getattr(self._plan_regions[0], "baska_cizim_basligi", False):
            next_step = _t("This file holds one floor plan beside other titled drawings (sections, details, tables): pick it in the Plan list of the Analysis toolbar so that only the plan is analysed")
        self.statusBar().showMessage(
            _tf("Loaded read-only · {0} s · {1} unsupported/unrendered entity instances · {2}", _format_number(self._load_metrics['total_seconds'], 2), warnings, next_step) if warnings else
            _tf("Loaded read-only · {0} s · {1}", _format_number(self._load_metrics['total_seconds'], 2), next_step),
            30000,      # then the pointer coordinates come back in its place
        )
        # Region carried over from the previous window (language change).
        region, self._pending_region = self._pending_region, None
        if region is not None:
            self._region_selected(region)
        self._restore_carried_state()

    def open_dxf(self, file_path: str):
        """Backward-compatible opener; DXF and DWG sources are accepted."""
        self.open_drawing(file_path)

    def _set_plan_choices(self, plans):
        self._plan_regions = list(plans)
        self.plan_combo.clear()
        tek_plan_yaninda_cizim = (len(self._plan_regions) == 1
                                  and getattr(self._plan_regions[0], "baska_cizim_basligi", False))
        if len(self._plan_regions) < 2 and not tek_plan_yaninda_cizim:
            # One plan alone in the file, or none: the whole-drawing / manual flow is unchanged.
            # One plan beside titled sections/tables is offered (2026-12-14 audit,
            # K-BOLGE-02: the whole drawing took the frame, sections and tables in).
            self._plan_combo_action.setVisible(False)
            return
        self.plan_combo.addItem(_tf("{0} plans found — choose…", len(self._plan_regions)), None)
        # Plans sharing a title (G02: two "BODRUM KAT KALIP PLANI") are told
        # apart by their number and their order from the left of the drawing.
        titles = [(plan.baslik or "").strip() or _t("untitled plan") for plan in self._plan_regions]
        same_title: dict[str, list[int]] = {}
        for index, title in enumerate(titles):
            same_title.setdefault(title.casefold(), []).append(index)
        rank = {}
        for members in same_title.values():
            if len(members) > 1:
                ordered = sorted(members, key=lambda i: (self._plan_regions[i].bolge[0], -self._plan_regions[i].bolge[3]))
                for position, i in enumerate(ordered, 1):
                    rank[i] = (position, len(members))
        for index, plan in enumerate(self._plan_regions):
            text = _tf("{0}. {1} · {2} columns", index + 1, titles[index], plan.kolon_adedi)
            if index in rank:
                text += _tf(" · same title, {0} of {1} from the left", *rank[index])
            self.plan_combo.addItem(text, index)
        self._plan_combo_action.setVisible(True)

    def _set_cluster_choices(self, clusters):
        """Offer drawing regions whose own labels state a scale (docs section 71).

        Choosing one only sets the analysis region, like a titled plan; the
        user still starts the analysis and answers the scale question.
        """
        from types import SimpleNamespace
        self._plan_regions = [
            SimpleNamespace(bolge=tuple(float(v) for v in k["bolge"]),
                            baslik=k["olcek"] or f"{k['cm_per_birim']:g} cm", kolon_adedi=k["eslesme_adedi"])
            for k in clusters]
        self.plan_combo.clear()
        if not self._plan_regions:
            self._plan_combo_action.setVisible(False)
            return
        self.plan_combo.addItem(_tf("{0} drawing regions state a scale — choose…", len(self._plan_regions)), None)
        for index, plan in enumerate(self._plan_regions):
            self.plan_combo.addItem(_tf("Region · {0} · {1} matches", plan.baslik, plan.kolon_adedi), index)
        self._plan_combo_action.setVisible(True)

    def _plan_chosen(self, combo_index):
        index = self.plan_combo.itemData(combo_index)
        if index is None:
            return
        plan = self._plan_regions[index]
        self._region_selected(plan.bolge)
        if self._region_bounds == plan.bolge:
            xmin, ymin, xmax, ymax = plan.bolge
            self._fit_view_to_bounds(QRectF(xmin, -ymax, xmax - xmin, ymax - ymin), padding_ratio=0.08)
            self.statusBar().showMessage(
                _tf("Region set to '{0}'. Check the orange frame, then Analyze selected region.", plan.baslik), 8000)

    def _region_selected(self, region):
        if self._analysis_worker is not None:
            # A completed worker can still have its result queued in Qt.
            # Keep the submitted region until completion/cancellation is handled.
            self.statusBar().showMessage(_t("Wait for or cancel the current analysis before changing the region."), 7000)
            return
        xmin, ymin, xmax, ymax = (float(value) for value in region)
        if xmax <= xmin or ymax <= ymin:
            self.statusBar().showMessage(_t("Region selection is too small"), 5000)
            return
        new_region = (xmin, ymin, xmax, ymax)
        if new_region != self._region_bounds:
            self._clear_stale_analysis(_t("Analysis region changed; previous results were cleared."))
        if self._calibration_result is not None and self._calibration_region_bounds != new_region:
            self._calibration_result = None
            self._calibration_region_bounds = None
            self._calibration_from_labels = False
            self.unit_combo.setEnabled(True)
            self.reset_calibration_action.setEnabled(False)
            self._clear_calibration_overlay()
            self._clear_stale_analysis(_t("Analysis region changed; the previous region calibration was cleared."))
        self._region_bounds = new_region
        self.region_label.setText(_tf("WCS region: {0}, {1} — {2}, {3}", _format_number(xmin), _format_number(ymin), _format_number(xmax), _format_number(ymax)))
        if self._region_overlay is not None:
            self.scene.removeItem(self._region_overlay)
        self._region_overlay = QGraphicsRectItem(QRectF(xmin, -ymax, xmax - xmin, ymax - ymin))
        pen = QPen(QColor("#ff9d00"), 0, Qt.PenStyle.DashLine)
        pen.setCosmetic(True)
        self._region_overlay.setPen(pen)
        self._region_overlay.setBrush(Qt.BrushStyle.NoBrush)
        self._region_overlay.setZValue(19)
        self.scene.addItem(self._region_overlay)
        self.select_region_action.setChecked(False)
        self.statusBar().showMessage(_t("Analysis region selected in WCS coordinates"), 5000)

    def _start_analysis(self, whole_plan: bool = False):
        if self._analysis_worker is not None and self._analysis_worker.isRunning():
            return
        if self._load_worker is not None and self._load_worker.isRunning():
            # Never analyse while a drawing loads: the document is being
            # replaced, and text measurement is used by one thread at a time.
            self.statusBar().showMessage(_t("Wait until the drawing has loaded"), 5000)
            return
        if not self._file_path:
            self.statusBar().showMessage(_t("Open a DXF or DWG before analysis"), 5000)
            return
        self._last_analysis_whole_plan = whole_plan
        if whole_plan and self._calibration_result is not None and not getattr(self, "_calibration_from_labels", False):
            self.statusBar().showMessage(
                _t("Calibration belongs to a selected region; clear it or analyse that region"), 8000)
            return
        if whole_plan and self._region_overlay is not None:
            self.scene.removeItem(self._region_overlay)
            self._region_overlay = None
            self._region_bounds = None
        if whole_plan:
            # Also without an earlier region: the status bar must name the
            # scope the analysis really uses (language audit #9).
            self.region_label.setText(_t("Region: whole drawing (single floor plan)"))
        if self._region_bounds is None and not whole_plan:
            self.statusBar().showMessage(
                _t("Select a rectangular analysis region first, or use Analysis → Analyze whole drawing "
                "as one floor plan"), 8000)
            return
        calibration = self._calibration_result
        if calibration is not None and calibration.olcek_modeli is None:
            self.statusBar().showMessage(_t("Calibration is inconsistent; analysis stopped"), 8000)
            return
        if (calibration is not None
                and self._calibration_region_bounds != self._region_bounds):
            self.statusBar().showMessage(_t("Active calibration belongs to a different WCS region; analysis stopped"), 8000)
            return
        unit = None if calibration is not None else self.unit_combo.currentData()
        if not self._confirm_memory_for_analysis():
            return
        self.analyze_action.setEnabled(False)
        self.analyze_whole_action.setEnabled(False)
        self._clear_analysis_output()
        self._last_report = None
        self._last_axis_report = None
        self._reset_unit_status()      # the previous run's unit decision no longer applies
        self._clear_analysis_graphics()
        self.results_table.setRowCount(0)
        self._append_result_row(_t("Analysis"), _t("Running existing engine…"), _t("No result yet"), "",
                                _t("Source drawing remains read-only; generated DXF output is temporary"))
        self.results_dock.show()
        secimler = {
            role: [str(selector.currentData())]
            for role, selector in self._analysis_layer_selectors.items()
            if selector.currentData()
        }
        self._analysis_layer_selection = secimler
        self._analysis_worker = AnalysisWorker(
            self._file_path, self._region_bounds, unit, self,
            calibration=calibration, secimler=secimler,
            tahmini_aks_uret=self.estimated_axes_action.isChecked(),
            analysis_source=self._analysis_source_path or self._file_path,
            expected_sha256=self._source_sha256,
            parsed_document=self._doc_for_color,
            reader_summary=self._reader_summary,
            whole_plan=whole_plan,
            design_code=self._design_code,
        )
        self._analysis_worker.sonuc_surumu = self._analiz_surumu()
        self._analysis_worker.completed.connect(self._analysis_worker_completed)
        self._analysis_worker.failed.connect(self._analysis_worker_failed)
        self._analysis_worker.cancelled.connect(self._analysis_worker_cancelled)
        self._analysis_worker.finished.connect(self._analysis_worker_finished)
        self._analysis_worker.stage.connect(self._analysis_stage)
        self.cancel_analysis_action.setEnabled(True)
        self.cancel_analysis_button.show()
        self._analysis_worker.release_memory_after = self._hardware.sinif == "DUSUK"
        # Few cores: the analysis yields to the window so it stays responsive.
        # Priority changes scheduling only, never the result.
        if self._hardware.cekirdek <= 4:
            self._analysis_worker.start(QThread.Priority.LowPriority)
        else:
            self._analysis_worker.start()
        self.statusBar().showMessage(_t("Analysis running in background…"))
        self._busy_start(_t("Analysis running in background…"))

    def _analiz_surumu(self) -> KaynakSurumu | None:
        """The source version a new analysis is bound to: the open document and the region."""
        loaded = self._kaynak_surumu
        if loaded is not None and loaded.sha256 == self._source_sha256:
            return loaded.bolgeyle(self._region_bounds)
        if self._source_sha256 and self._file_path:
            return KaynakSurumu(os.path.abspath(self._file_path), self._source_sha256,
                                None, None).bolgeyle(self._region_bounds)
        return None

    def _confirm_memory_for_analysis(self) -> bool:
        """Warn when the analysis is expected to need more memory than is free."""
        _total, free = donanim.bellek()
        shortage = donanim.analiz_bellek_uyarisi(self._drawing_memory, free)
        if shortage is None:
            return True
        need, free = shortage
        answer = _message_box(
            QMessageBox.Icon.Warning, self, _t("Low memory"),
            _tf("The analysis of this drawing is expected to need about {0} GB more memory; "
                "{1} GB is free. The computer may slow down sharply. Close other programs "
                "before continuing.\n\nStart the analysis anyway?", _format_number(need / donanim.GIB, 1), _format_number(free / donanim.GIB, 1)),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        return answer == QMessageBox.StandardButton.Yes

    def _clear_analysis_output(self):
        if self._analysis_output_owner is not None:
            self._analysis_output_owner.cleanup()
        self._analysis_output_owner = None
        self._analysis_output_path = None
        self._sonuc_surumu = None          # the results these belonged to are gone too
        self._sonuc_eski = False
        if hasattr(self, "export_result_action"):
            self.export_result_action.setEnabled(False)
            self.export_table_action.setEnabled(False)

    def _sonuc_kaynagi(self) -> tuple[str | None, str | None]:
        """Digest and path of the source version the shown results belong to."""
        bound = self._sonuc_surumu
        if bound is not None:
            return bound.sha256, bound.yol
        return self._source_sha256, self._file_path

    def _cikti_kaynagi_guncel(self, digest: str | None, path: str | None) -> bool:
        """Output time: the file on disk still has the digest the output belongs to (Codex B2).

        Hashing here is a user action (SHA-256: about 45 ms per 100 MB on the
        development machine). A changed or missing file refuses the export,
        nothing is written, and the shown results are marked as belonging to
        the previous version: old results are never written out as the
        results of the file now on disk.
        """
        on_disk = diskteki_ozet(path)
        if digest and on_disk == digest:
            return True
        analysed = (digest or "")[:12] or "—"
        disk_text = f"{on_disk[:12]}…" if on_disk else _t("missing or unreadable")
        self._sonuclari_eski_isaretle(analysed, disk_text)
        _message_box(QMessageBox.Icon.Warning, self, _t("Export refused"), _tf(
            "The drawing on disk is no longer the version this output belongs to (analysed SHA-256 {0}…, "
            "on disk: {1}). Nothing was written. Open the drawing again and run the analysis on the "
            "current file.", analysed, disk_text))
        return False

    def _sonuclari_eski_isaretle(self, analysed: str, disk_text: str) -> None:
        """Show that the results belong to an older version of the file; disable their exports."""
        if self._last_report is None:
            return
        self.export_result_action.setEnabled(False)
        self.export_table_action.setEnabled(False)
        if not self._sonuc_eski:
            self._sonuc_eski = True
            self._append_result_row(
                _t("Source file"), _t("Results belong to the previous version"), _friendly_code("UYARI"), "",
                _tf("The file on disk changed after the analysis (analysed SHA-256 {0}…, on disk: {1}). "
                    "These results belong to the previous version of the file; exports are disabled. "
                    "Open the drawing again and run the analysis on the current file.", analysed, disk_text))
            self.results_dock.show()
        self.statusBar().showMessage(_tf(
            "Results belong to the previous version of the file (analysed SHA-256 {0}…); exports are disabled.",
            analysed), 10000)

    def _eski_sonuc_reddi(self) -> bool:
        """True (and a status message) when the shown results are known to be old."""
        if not self._sonuc_eski:
            return False
        digest, _path = self._sonuc_kaynagi()
        self.statusBar().showMessage(_tf(
            "Results belong to the previous version of the file (analysed SHA-256 {0}…); exports are disabled.",
            (digest or "")[:12] or "—"), 10000)
        return True

    _EXPORT_FOLDER_KEY = "arayuz/cikti_klasoru"

    def _export_start(self, default_name: str) -> str:
        """Suggested save path: the last export folder, else the drawing's folder, else home.

        Starting in the home folder made every first export a folder search.
        Only the start of the dialog changes: the source can still never be a
        target, and the dialog still asks before replacing an existing file.
        """
        candidates = []
        try:
            saved = str(arayuz_dili.ayarlar().value(self._EXPORT_FOLDER_KEY, "") or "")
        except Exception:  # noqa: BLE001 - preferences are optional
            saved = ""
        if saved:
            candidates.append(Path(saved))
        if self._file_path:
            candidates.append(Path(self._file_path).parent)
        folder = next((c for c in candidates if c.is_dir()), Path.home())
        return str(folder / default_name)

    def _remember_export_folder(self, target: Path) -> None:
        try:
            arayuz_dili.ayarlar().setValue(self._EXPORT_FOLDER_KEY, str(Path(target).parent))
        except Exception:  # noqa: BLE001 - preferences are optional
            pass

    def _export_analysis_dxf(self):
        source = self._analysis_output_path
        if not source or not Path(source).is_file() or self._last_report is None or self._last_axis_report is None:
            self.statusBar().showMessage(_t("No successful analysis result is available to export"), 6000)
            return
        if self._eski_sonuc_reddi():
            return
        default_name = Path(self._file_path or "analysis").with_suffix(".analysis.dxf").name
        target_text, _ = QFileDialog.getSaveFileName(
            self, _t("Export analysis DXF"), self._export_start(default_name), _t("DXF drawings (*.dxf)")
        )
        if not target_text:
            return
        target = Path(target_text).expanduser()
        if target.suffix.lower() != ".dxf":
            target = target.with_suffix(".dxf")
        if self._file_path and ayni_dosya_mi(target, self._file_path):
            _message_box(QMessageBox.Icon.Warning, self, _t("Separate output required"), _t("The source drawing cannot be used as the analysis output target."))
            return
        if not self._cikti_kaynagi_guncel(*self._sonuc_kaynagi()):
            return
        temporary = None
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(prefix=f".{target.name}.", suffix=".tmp", dir=target.parent, delete=False) as stream:
                temporary = Path(stream.name)
            shutil.copyfile(source, temporary)
            os.replace(temporary, target)
            self._remember_export_folder(target)
            self.statusBar().showMessage(_tf("Analysis DXF exported: {0}", target), 8000)
        except OSError as exc:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
            self.statusBar().showMessage(_t("Export failed"), 8000)  # not the previous export's success
            _message_box(QMessageBox.Icon.Critical, self, _t("Export failed"), _write_error_text(exc, target))

    def _export_element_list(self):
        if self._last_report is None:
            self.statusBar().showMessage(_t("No successful analysis result is available to export"), 6000)
            return
        if self._eski_sonuc_reddi():
            return
        from gui.tablo import eleman_listesi_yaz
        default_name = Path(self._file_path or "analysis").with_suffix(".elements.csv").name
        target_text, _ = QFileDialog.getSaveFileName(
            self, _t("Export element list (CSV)…"), self._export_start(default_name), _t("CSV tables (*.csv)"))
        if not target_text:
            return
        target = Path(target_text).expanduser()
        if target.suffix.lower() != ".csv":
            target = target.with_suffix(".csv")
        if not self._cikti_kaynagi_guncel(*self._sonuc_kaynagi()):
            return
        try:
            count = eleman_listesi_yaz(self._last_report, target)
        except OSError as exc:
            self.statusBar().showMessage(_t("Export failed"), 8000)  # not the previous export's success
            _message_box(QMessageBox.Icon.Critical, self, _t("Export failed"), _write_error_text(exc, target))
            return
        self._remember_export_folder(target)
        self.statusBar().showMessage(_tf("{0} elements written to {1}", count, target), 8000)

    def _export_check_marks(self) -> None:
        """Write the marked result rows of this drawing to an anonymous JSON file."""
        digest = getattr(self, "_source_sha256", None)
        marks = self._saved_checks() if digest else {}
        if not marks:
            self.statusBar().showMessage(_t("No check marks for this drawing yet"), 6000)
            return
        rows = {}
        for row in range(self.results_table.rowCount()):
            check = self.results_table.item(row, 5)
            if check is None:
                continue
            key = kontrol_deposu.anahtar(str(check.data(Qt.ItemDataRole.UserRole) or ""),
                                         self.results_table.item(row, 3).text().strip())
            if key in marks and key not in rows:
                rows[key] = {column: self.results_table.item(row, index).text()
                             for index, column in enumerate(("kategori", "sonuc", "kanit", "handle", "ayrinti"))}
        records = []
        for key, state in sorted(marks.items()):
            category, _, handle = key.partition("|")
            records.append({"anahtar": key, "katman_kategorisi": category, "handle": handle,
                            "durum": state, "satir": rows.get(key)})
        target_text, _ = QFileDialog.getSaveFileName(
            self, _t("Export check marks (JSON)…"), self._export_start(f"kontrol_{digest[:12]}.json"),
            _t("JSON files (*.json)"))
        if not target_text:
            return
        target = Path(target_text).expanduser()
        if target.suffix.lower() != ".json":
            target = target.with_suffix(".json")
        # The marks are keyed by this digest: the file must still be that version.
        if not self._cikti_kaynagi_guncel(digest, self._file_path):
            return
        data = {"surum": 1, "cizim_sha256": digest, "kayitlar": records}
        try:
            from gui.tablo import atomik_yaz
            atomik_yaz(target, lambda stream: stream.write(json.dumps(data, ensure_ascii=False, indent=1)),
                       encoding="utf-8")
        except OSError as exc:
            self.statusBar().showMessage(_t("Export failed"), 8000)  # not the previous export's success
            _message_box(QMessageBox.Icon.Critical, self, _t("Export failed"), _write_error_text(exc, target))
            return
        self._remember_export_folder(target)
        self.statusBar().showMessage(_tf("{0} check marks written to {1}", len(records), target), 8000)

    def _cancel_analysis(self):
        worker = self._analysis_worker
        if worker is None or not worker.isRunning():
            return
        worker.request_cancel()
        self.cancel_analysis_action.setEnabled(False)
        self._busy_cancel_requested = True
        self.statusBar().showMessage(
            _t("Cancellation requested; work will stop at the next safe checkpoint and partial results will be discarded"), 8000
        )

    def _analysis_cancelled(self):
        if self._analysis_worker is not None:
            self._analysis_worker.release_output()
        self._clear_analysis_output()
        self._last_report = None
        self._last_axis_report = None
        self._clear_analysis_graphics()
        self.results_table.setRowCount(0)
        self._append_result_row(_t("Analysis"), _t("Cancelled"), _t("No result"), "",
                                _t("The current engine stage completed; no partial result was accepted."))
        self._reset_unit_status()      # no unit decision was made by the cancelled run
        self.results_dock.show()
        self.statusBar().showMessage(_t("Analysis cancelled; partial output discarded"), 7000)

    def _analysis_finished(self):
        self._busy_stop()
        self.analyze_action.setEnabled(True)
        self.analyze_whole_action.setEnabled(True)
        self.cancel_analysis_action.setEnabled(False)
        self.cancel_analysis_button.hide()
        worker, self._analysis_worker = self._analysis_worker, None
        if worker is not None:
            worker.deleteLater()
        self._deferred_close_if_ready()
        rerun = getattr(self, "_pending_label_rerun", None)
        self._pending_label_rerun = None
        if rerun is not None:
            QTimer.singleShot(0, lambda: self._start_analysis(whole_plan=rerun))

    def _ask_label_scale(self, text: str) -> bool:
        answer = _message_box(QMessageBox.Icon.Question, 
            self, _t("Scale found in column labels"), text,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No)
        return answer == QMessageBox.StandardButton.Yes

    def _offer_label_scale(self, suggestion, beam=None) -> None:
        """Ask before using a scale read from the drawing's own column labels."""
        from pafta.etiket_olcek import kalibrasyon_referanslari
        from pafta.kalibrasyon import kalibrasyon_hesapla

        samples = ", ".join(dict.fromkeys(m.etiket for m in suggestion.eslesmeler[:6]))
        text = (
            _tf("The unit could not be determined automatically, but {0} column labels agree with the drawn shapes at one standard scale:\n\n    Scale: {1}  ({2:g} cm per drawing unit)\n    Column layer: {3}\n    Labels read: {4}\n\nCheck the title block (e.g. 1/50). If it matches, the analysis will use this scale as a calibration. It is read from the drawing, not physically verified; the report keeps that warning.\n\nAnalyse with this scale?", suggestion.eslesme_adedi, suggestion.olcek_metni, suggestion.cm_per_birim, suggestion.kolon_katmani, samples)
        )
        if beam is not None:
            text += "\n\n" + _tf("Beam layer from beam labels: {0} ({1} of {2} beam labels sit next to two parallel lines spaced by their width on this layer). It is selected together with the scale.", beam.katman, beam.oy, beam.etiket_adedi)
        if not self._ask_label_scale(text):
            self.statusBar().showMessage(_t("Label scale not used; choose a unit or calibrate manually"), 8000)
            return
        try:
            calibration = kalibrasyon_hesapla(kalibrasyon_referanslari(suggestion), "cm")
        except ValueError as exc:
            self.statusBar().showMessage(_tf("Label scale could not be used: {0}", exc), 10000)
            return
        if calibration.olcek_modeli is None:
            self.statusBar().showMessage(_t("Label references were inconsistent; scale not used"), 10000)
            return
        self._calibration_result = calibration
        self._calibration_region_bounds = self._region_bounds
        self._calibration_from_labels = True
        self.reset_calibration_action.setEnabled(True)
        selector = self._analysis_layer_selectors.get("KOLON")
        if selector is not None:
            index = selector.findData(suggestion.kolon_katmani)
            if index >= 0:
                selector.setCurrentIndex(index)
        beam_selector = self._analysis_layer_selectors.get("KIRIS")
        if beam is not None and beam_selector is not None:
            index = beam_selector.findData(beam.katman)
            if index >= 0:
                beam_selector.setCurrentIndex(index)
        self._pending_label_rerun = bool(getattr(self, "_last_analysis_whole_plan", False))
        self.statusBar().showMessage(
            _tf("Re-running with label scale {0}, column layer {1}…", suggestion.olcek_metni, suggestion.kolon_katmani), 8000)
        if self._analysis_worker is None:
            # The question is modal: while it was open, Qt already delivered the
            # worker's finished signal and _analysis_finished found no pending
            # rerun. Start it here, or the accepted scale was never used.
            rerun, self._pending_label_rerun = self._pending_label_rerun, None
            QTimer.singleShot(0, lambda: self._start_analysis(whole_plan=rerun))

    def _analysis_failed(self, message: str):
        self._clear_analysis_output()
        self._last_report = None
        self._last_axis_report = None
        self.results_table.setRowCount(0)
        if "BirimBelirsizHatasi" in message and "Kalibrasyon" in message:
            self._append_result_row(_t("Calibration"), _t("Analysis stopped"), _t("Calibration invalid"), "",
                                    _without_class_name(message))
            self._set_unit_status(_t("UNIT: CALIBRATION INCONSISTENT — analysis stopped"), warning=True)
            self.statusBar().showMessage(_t("Analysis stopped: calibration references conflict or are insufficient"), 10000)
        elif "BirimBelirsizHatasi" in message:
            details = (_t("Automatic unit safety stopped the analysis. Review the source and choose an explicit unit only "
                       "when appropriate; the resulting report will retain the conflict warning. ")
                       + _without_class_name(message))
            self._append_result_row(_t("Unit safety"), _t("Analysis stopped"), _t("Unit ambiguous"), "", details)
            evidence = _unit_stop_explanation(getattr(self._analysis_worker, "unit_result", None))
            if evidence is not None:
                cells, properties = evidence
                self._append_result_row(_t("Unit evidence"), *cells, properties=properties)
            hint = getattr(self._analysis_worker, "sheet_type_hint", None)
            if hint and hint.get("ornek_basliklar"):
                self._append_result_row(_t("Sheet type"), _t("Not a formwork plan?"), _friendly_code("UYARI"), "", _tf(
                    "The sheet's own titles name sections, details or other drawings, not a floor formwork plan "
                    "(e.g. '{0}'). Choosing a unit by hand analyses it anyway, and the counts will include "
                    "non-structural shapes such as furniture or stair outlines.", hint["ornek_basliklar"][0]))
            self._set_unit_status(_t("UNIT AMBIGUOUS — automatic analysis stopped; no unit was inferred"), warning=True)
            self.statusBar().showMessage(_t("Analysis stopped: unit could not be selected safely"), 10000)
            suggestion = getattr(self._analysis_worker, "label_scale_suggestion", None)
            if suggestion is None:
                # Information only: nothing is applied (docs section 70).
                clusters = sorted(getattr(self._analysis_worker, "cluster_scale_suggestions", None) or [],
                                  key=lambda k: -k["eslesme_adedi"])
                # Titled plans found at load time keep the list; clusters fill it only when it is empty.
                if clusters and not self._plan_combo_action.isVisible():
                    self._set_cluster_choices(clusters[:5])
                for k in clusters[:5]:
                    corners = "({0:.6g}, {1:.6g}) – ({2:.6g}, {3:.6g})".format(*k["bolge"])
                    olcek = k["olcek"] or f"{k['cm_per_birim']:g} cm"
                    # The scale is in the narrow Result column too: the details cell is elided.
                    self._append_result_row(_t("Drawing region"), _tf("Region · {0} · {1} matches", olcek, k["eslesme_adedi"]),
                                            _t("Scale stated by labels"), "", _tf(
                        "No scale could be suggested for the whole sheet. In this drawing region the column labels "
                        "indicate the scale {0} (column layer '{1}', {2} matches). Select this region as the analysis "
                        "region and run the analysis again; the suggestion applies to that region only. "
                        "Region corners: {3}", olcek, k["kolon_katmani"],
                        k["eslesme_adedi"], corners))
            if suggestion is not None:
                self.results_dock.show()
                beam = getattr(self._analysis_worker, "beam_layer_suggestion", None)
                self._offer_label_scale(suggestion, beam if beam is not None and beam.durum == "ONERI" else None)
        else:
            self._append_result_row(_t("Analysis error"), _t("No analysis result"), _friendly_code("HATA"), "",
                                    hata_gunlugu.ev_gizle(message))
            self._set_unit_status(_t("Unit status unavailable — analysis failed"), warning=True)
            self.statusBar().showMessage(_t("Analysis failed; details are in the results panel"), 8000)
        self.results_dock.show()

    def _analysis_completed(self, results):
        if self._analysis_worker is not None and self._analysis_worker.cancel_requested:
            self._analysis_cancelled()
            return
        report, axis_report, output_path = results
        if self._analysis_worker is not None:
            self._analysis_output_owner = self._analysis_worker._temp_owner
            self._analysis_worker._temp_owner = None
            # The worker checked the source digest before and after the run.
            self._sonuc_surumu = self._analysis_worker.sonuc_surumu
        self._present_analysis(report, axis_report, output_path)

    def _present_analysis(self, report, axis_report, output_path):
        """Show a completed analysis (a new one, or one carried over by a language change)."""
        self._sonuc_eski = False
        self._analysis_output_path = output_path
        self.export_result_action.setEnabled(bool(output_path and Path(output_path).is_file()))
        self.export_table_action.setEnabled(report is not None)
        self._last_report = report
        self._last_axis_report = axis_report
        self._clear_analysis_graphics()
        self._set_analysis_hit_width(report)
        self.results_table.setRowCount(0)
        self._append_result_row(_t("Summary"), *_plain_summary(report))
        sheet_type = next((b for b in report.bulgular if b.kod == "PAFTA_TURU_KAT_PLANI_DEGIL_GIBI"), None)
        if sheet_type is not None:
            self._append_result_row(_t("Sheet type"), _t("Not a formwork plan?"), _friendly_code("UYARI"), "", sheet_type.mesaj or "")
        unit_details = (_tf("DXF $INSUNITS={0} ({1}); geometric hypothesis: {2}; analysis unit: {3}; geometry and coordinates remain {4}", report.birim_insunits_kodu, report.birim_baslik or _t('unrecognized'), report.birim_geometrik_adayi or _t('unknown'), report.birim, _friendly_code(report.geometrik_olcu_birimi)))
        if report.kalibrasyon_durumu:
            unit_details += (_tf("; custom calibration {0}: 1 {1} = {2:.12g} raw CAD units; physical scale is user-supplied, not independently verified", _friendly_code(report.kalibrasyon_durumu), report.birim, report.olcek_ham_birim_per_birim))
        unit_details += _tf("; physical prescreen: {0}", _friendly_code(report.fiziksel_on_kontrol_durumu))
        if report.fiziksel_on_kontrol_gerekcesi:
            unit_details += f" ({report.fiziksel_on_kontrol_gerekcesi})"
        if report.geometrik_tolerans_birim_uyarisi:
            unit_details += _tf("; geometry matching tolerances: {0}", report.geometrik_tolerans_birim_uyarisi)
        unit_status = f"{_friendly_code(report.birim_secim_kaynagi)} · {_friendly_code(report.birim_durumu)}"
        status_text = _tf("UNIT: {0} · {1} · {2}", report.birim, unit_status, unit_details)
        folded = _unit_text_folded(status_text)
        unit_warning = (bool({report.birim_secim_kaynagi, report.birim_durumu} & _UNIT_WARNING_CODES)
                        or any(token in folded for token in _UNIT_WARNING_TOKENS))
        self._set_unit_status(status_text, warning=unit_warning)
        self._append_result_row(_t("Unit"), report.birim,
                                unit_status, "",
                                unit_details,
                                properties={"Raw INSUNITS": report.birim_insunits_kodu,
                                            _t("Header unit"): report.birim_baslik,
                                            _t("Selected analysis unit"): report.birim,
                                            _t("Selection source"): report.birim_secim_kaynagi,
                                            _t("Unit status code"): report.birim_durumu,
                                            _t("Geometric unit hypothesis"): report.birim_geometrik_adayi,
                                            _t("Unit confidence details"): report.birim_guven_aciklamasi,
                                            _t("Geometry measurement unit"): report.geometrik_olcu_birimi,
                                            _t("Raw units per physical unit"): report.olcek_ham_birim_per_birim,
                                            _t("Scale source"): report.olcek_kaynagi,
                                            _t("Calibration status"): report.kalibrasyon_durumu,
                                            _t("Calibration references"): report.kalibrasyon_referanslari,
                                            _t("Distinct WCS reference spans"): report.kalibrasyon_bagimsiz_referans_adedi,
                                            _t("Calibration consistency tolerance"): report.kalibrasyon_tutarlilik_toleransi,
                                            _t("Design code"): getattr(report, "yonetmelik_profili", None),
                                            _t("Physical prescreen status"): report.fiziksel_on_kontrol_durumu,
                                            _t("Physical prescreen reason"): report.fiziksel_on_kontrol_gerekcesi,
                                            _t("Geometry matching scale warning"): report.geometrik_tolerans_birim_uyarisi})
        layer_names = {"kolon": _t("Columns"), "kiris": _t("Beams"), "perde": _t("Walls"), "aks": _t("Axes")}
        layer_summary = "; ".join(f"{layer_names.get(str(name).casefold(), name)}: {', '.join(layers) or _t('none')}"
                                   for name, layers in report.katmanlar.items())
        selection_summary = "; ".join(
            f"{name}: {', '.join(layers)}" for name, layers in self._analysis_layer_selection.items()
        ) or _t("Automatic layer detection")
        self._append_result_row(
            _t("Layers"), selection_summary, _t("Analysis input; independent of visibility"), "", layer_summary,
            properties={_t("Explicit analysis layer mapping"): self._analysis_layer_selection,
                        _t("Engine layer mapping"): report.katmanlar,
                        _t("Source layer visibility is independent"): True},
        )
        self._append_result_row(
            _t("Counters"),
            " · ".join((
                _tf("Vertical classes: columns {0}", report.dikey_sinif_sayilari.get('KOLON', 0)),
                _tf("wall candidates {0}", report.dikey_sinif_sayilari.get('PERDE_ADAYI', 0)),
                _tf("boundary review {0}", report.dikey_sinif_sayilari.get('SINIRDA_BELIRSIZ', 0)),
                _tf("uncertain {0}", report.dikey_sinif_sayilari.get('BELIRSIZ', 0)),
                *self._overlap_count_note(report),
            )),
            _t("Classification categories; not verified physical member counts"), "",
            _tf("Vertical geometry paths: {0} column-path records + {1} dedicated-wall-path records; {2} unique vertical geometries. Beam pairs {3} geometric + {4} uncertain; Axis motor separately: {5} vertical / {6} horizontal ({7})", report.kolon_sayisi, report.perde_sayisi, report.tekil_dikey_geometri_adedi, report.guvenilir_kiris_sayisi, report.belirsiz_kiris_sayisi, axis_report.dusey_aks_sayisi, axis_report.yatay_aks_sayisi, _friendly_code(getattr(axis_report, 'aks_kaynagi', '')) or _t('not reported')),
        )
        self._append_uncertain_inventory_row(report)
        if report.analiz_bolgesi is not None:
            region = report.analiz_bolgesi
            region_display = _number_separator().join(_format_number(value) for value in region)
            self._append_result_row(_t("Region"), region_display, _friendly_code(report.bolge_politikasi or ""), "",
                                    _t("WCS coordinates; raw drawing units"),
                                    properties={_t("Original WCS region"): region,
                                                _t("Technical region policy"): report.bolge_politikasi})
        source_records = self._source_records_by_handle()
        for candidate_index, candidate in enumerate(report.kiris_adaylari, 1):
            evidence = candidate.get("kanitlar", {})
            label = evidence.get("kaynak_etiket", {})
            geometry = candidate.get("geometri")
            is_axis_symbol = candidate.get("geometri_turu") == "KAPALI_AKS_BALONU_CEVRIMI"
            path = (_polygon_path(candidate.get("geometri_noktalari")) if is_axis_symbol
                    else _line_path(geometry) if _valid_line_geometry(geometry) else None)
            status = evidence.get("geometri", {}).get("durum", candidate.get("guven", "BELIRSIZ"))
            raw_section = candidate.get("kesit_olculeri_ham")
            physical_section = None
            if (raw_section and report.fiziksel_olcu_guveni != "DEGERLENDIRILEMEDI"
                    and report.olcek_ham_birim_per_birim
                    and report.olcek_ham_birim_per_birim > 0):
                physical_section = {
                    "dimensions": [float(value) / report.olcek_ham_birim_per_birim for value in raw_section],
                    "unit": report.birim,
                    "confidence": report.fiziksel_olcu_guveni,
                }
            properties = {
                _t("Technical geometry status"): status,
                _t("Technical source-label status"): label.get("durum", "BELIRSIZ"),
                _t("Physical beam verified"): candidate.get("fiziksel_kiris_dogrulandi", False),
                _t("Source handles"): candidate.get("kaynak_handle", []),
                _t("Analysis handles"): candidate.get("analiz_handle", []),
                _t("Raw WCS axis endpoints"): geometry,
                _t("Raw section dimensions"): raw_section,
                _t("Physical section dimensions (scale hypothesis)"): physical_section,
                _t("Physical scale confidence"): report.fiziksel_olcu_guveni,
                _t("Drawing-derived section dimensions"): candidate.get("cizim_ici_olculer"),
                _t("Scale evidence level"): report.olcu_kanit_duzeyi,
                _t("Source label text"): label.get("metin", ""),
                _t("Source label handle"): label.get("kaynak_handle", ""),
                _t("Source label layer"): label.get("katman", ""),
                _t("Label rejection diagnostics"): label.get("ret_nedenleri", []),
                _t("Section note evidence"): evidence.get("kesit_notu", {}),
                _t("End support evidence"): evidence.get("uc_destegi", {}),
                _t("Source entity INSERT contexts"): _source_contexts(candidate.get("kaynak_handle", []), source_records),
                _t("Source closed-cycle topology"): candidate.get("kaynak_topoloji_kaniti", {}),
                _t("Source topology review"): candidate.get("siniflandirma_belirsizlik_gerekcesi", ""),
            }
            self._append_result_row(
                _t("Axis symbol") if is_axis_symbol else _t("Beam candidate"),
                (_tf("Closed axis-bubble cycle {0:03d}", candidate_index) if is_axis_symbol
                 else _tf("Beam geometry {0:03d}", candidate_index)),
                (_t("Source symbol topology · excluded from beam results") if is_axis_symbol else
                 _tf("{0} · source label {1} · physical member unverified", _friendly_code(status), _friendly_code(label.get('durum', 'BELIRSIZ')))),
                ", ".join(map(str, candidate.get("kaynak_handle", []))),
                (_tf("Closed source WCS outline; grid label {0} #{1}", candidate.get('kaynak_topoloji_kaniti', {}).get('aks_etiketi', ''), candidate.get('kaynak_topoloji_kaniti', {}).get('aks_etiketi_handle', '')) if is_axis_symbol else
                 _tf("Axis {0}; source label: {1}", _format_line(geometry) if path is not None else _t('unavailable'), label.get('etiket') or _t('unresolved'))),
                overlay_path=path, overlay_category=("uncertain" if is_axis_symbol or status != "GEOMETRIK_CIFT"
                                               or candidate.get("guven", "GEOMETRIK") != "GEOMETRIK" else "beams"),
                properties=properties,
            )
        for symbol_index, symbol in enumerate(getattr(report, "kiris_sembolleri", []), 1):
            topology = symbol.get("kaynak_topoloji_kaniti", {})
            path = (_polygon_path(symbol.get("geometri_noktalari"))
                    if _valid_points(symbol.get("geometri_noktalari"), minimum=3) else None)
            cycle_handles = topology.get("kaynak_handlelar", [])
            pair_handles = symbol.get("kaynak_handle", [])
            label_text = topology.get("aks_etiketi", "")
            label_handle = topology.get("aks_etiketi_handle", "")
            self._append_result_row(
                _t("Axis symbol"),
                _tf("Closed axis-bubble cycle {0:03d} · {1}", symbol_index, label_text),
                _t("Source topology · excluded from beam candidates"),
                ", ".join(map(str, cycle_handles)),
                _tf("WCS closed outline; paired source LINEs {0}; grid-label TEXT #{1}; not classified as a beam", ', '.join(map(str, pair_handles)), label_handle),
                overlay_path=path,
                overlay_category="uncertain",
                properties={
                    _t("Source cycle handles"): cycle_handles,
                    _t("Paired source LINE handles"): pair_handles,
                    _t("Grid label"): label_text,
                    _t("Grid label handle"): label_handle,
                    _t("Grid label layer"): topology.get("aks_etiketi_katmani", ""),
                    _t("Grid label WCS"): topology.get("aks_etiketi_wcs"),
                    _t("Topology evidence"): topology,
                    _t("Physical beam verified"): False,
                },
            )
        for candidate_index, candidate in enumerate(report.dikey_elemanlar, 1):
            dimensions = candidate.get("kisa_kenar"), candidate.get("uzun_kenar")
            label = candidate.get("etiket_adayi") or {}
            note = candidate.get("olcu_notu_adayi") or {}
            approximate = []
            if label:
                approximate.append(_tf("label {0}: {1} #{2}", _friendly_code(label.get('guven', 'YAKINLIK_ADAYI')), label.get('metin', ''), label.get('handle', '')))
            if note:
                approximate.append(_tf("section note {0} #{1}", _friendly_code(note.get('guven', 'YAKINLIK_ADAYI')), note.get('handle', '')))
            semantic = candidate.get("kaynak_semantik_kaniti") or {}
            if semantic.get("etiket_handle"):
                refs = ", ".join(f"{item.get('metin', '')} #{item.get('handle', '')}"
                                  for item in semantic.get("detay_basliklari", [])) or _t("no detail heading")
                approximate.append(_tf("source tag {0} #{1} · {2}", semantic.get('etiket', ''), semantic['etiket_handle'], refs))
            source_handle = str(candidate.get("kaynak_handle") or "")
            source_handles = candidate.get("kaynak_handleleri") or ([source_handle] if source_handle else [])
            is_line_loop = candidate.get("geometri_turu") == "LINE_LOOP"
            if is_line_loop:
                # The report carries the exact WCS vertices reconstructed from
                # all four source LINE entities. Render that closed contour;
                # a LINE_LOOP has no single source entity whose path could
                # represent its section.
                path = _polygon_path(candidate.get("geometri_noktalari"))
            else:
                source_record = self._match_source_record(candidate, source_records)
                path = _entity_path(source_record.entity) if source_record is not None else None
            classification = candidate.get("sinif", "BELIRSIZ")
            overlay_category = ("columns" if classification == "KOLON" else
                                "walls" if classification == "PERDE_ADAYI" else
                                "walls_uncertain" if classification == "SINIRDA_BELIRSIZ" else "uncertain")
            properties = {
                _t("Technical class"): classification,
                _t("Geometric shape"): candidate.get("geometrik_sekil", "BELIRSIZ"),
                _t("Geometric shape confidence"): candidate.get("geometrik_sekil_guveni", "BELIRSIZ"),
                _t("Measurement confidence"): candidate.get("olcu_guveni", "BELIRSIZ"),
                _t("Class confidence"): candidate.get("sinif_guveni", "BELIRSIZ"),
                _t("Reason code / text"): candidate.get("gerekce", ""),
                _t("Source handle"): source_handle,
                _t("Source handles"): source_handles,
                _t("Source geometry type"): candidate.get("geometri_turu", ""),
                _t("Source WCS outline vertices"): candidate.get("geometri_noktalari", []),
                _t("Analysis handle"): candidate.get("analiz_handle", ""),
                _t("Parent INSERT handle"): candidate.get("kaynak_insert_handle", ""),
                _t("INSERT chain"): candidate.get("insert_zinciri", []),
                _t("Placement ID"): candidate.get("yerlesim_kimligi", ""),
                _t("Placement row"): candidate.get("yerlesim_satir"),
                _t("Placement column"): candidate.get("yerlesim_sutun"),
                _t("Layer"): candidate.get("katman", ""),
                _t("Raw dimensions"): dimensions,
                _t("Physical dimensions"): candidate.get("fiziksel_olculer"),
                _t("Drawing-derived section dimensions"): candidate.get("cizim_ici_olculer"),
                _t("Scale evidence level"): report.olcu_kanit_duzeyi,
                _t("Measurement unit basis"): candidate.get("olcu_birimi", "HAM_CAD_BIRIMI"),
                _t("Unit"): candidate.get("birim", ""),
                _t("Unit confidence"): candidate.get("birim_guveni", ""),
                _t("Source relations"): candidate.get("kaynak_iliskileri", []),
                _t("Approximate label evidence"): label,
                _t("Approximate section-note evidence"): note,
                _t("Source semantic evidence"): semantic,
                _t("Regulatory status"): candidate.get("yonetmelik_uygunlugu", "DEGERLENDIRILMEDI"),
            }
            details = (_tf("Source geometry {0}{1}; dimensions {2} raw drawing units; {3}", _t('shown') if path is not None else _t('not resolved in viewport'), _t(' · four source LINEs; closed WCS contour') if is_line_loop else '', _format_dimensions(dimensions), ' · '.join(approximate) or _t('no approximate label or note')))
            self._append_result_row(_t("Vertical geometry"), _tf("Vertical candidate {0:03d} · {1}", candidate_index, _friendly_code(classification)),
                                    f"{_friendly_code(candidate.get('olcu_guveni', 'BELIRSIZ'))} · {_friendly_code(classification)}",
                                    ", ".join(map(str, source_handles)) or candidate.get("handle", _t("unresolved")), details,
                                    overlay_path=path, overlay_category=overlay_category, properties=properties)
        vertical_handles = {str(item.get("kaynak_handle") or "") for item in report.dikey_elemanlar}
        for candidate_index, candidate in enumerate(report.geometrik_perde_adaylari, 1):
            points = candidate.get("koseler")
            path = _polygon_path(points) if _valid_points(points, minimum=3) else None
            handles = [relation.get("kaynak_handle", "") for relation in candidate.get("kaynak_iliskileri", [])]
            if not handles and candidate.get("kaynak_handle"):
                handles = [candidate["kaynak_handle"]]
            duplicate_vertical = bool(set(map(str, handles)) & vertical_handles)
            self._append_result_row(
                _t("Wall-shape candidate"), _tf("Wall shape {0:03d} · {1}", candidate_index, _friendly_code(candidate.get('sekil', 'shape candidate'))),
                _t("Geometric shape only · physical wall type unverified"),
                ", ".join(map(str, handles)),
                _t("Closed source contour; geometric shape candidate only · raw CAD units"),
                overlay_path=None if duplicate_vertical else path, overlay_category="walls",
                properties={_t("Technical shape code"): candidate.get("sekil", ""),
                            _t("Technical class"): candidate.get("sinif", ""),
                            _t("Physical type"): candidate.get("fiziksel_tur", "BELIRSIZ"),
                            _t("Source entity type"): candidate.get("entity_turu", ""),
                            _t("Source handle"): candidate.get("kaynak_handle", ""),
                            _t("Analysis handle"): candidate.get("analiz_handle", ""),
                            _t("Layer"): candidate.get("katman", ""),
                            _t("Source relations"): candidate.get("kaynak_iliskileri", []),
                            _t("Raw corners WCS"): points,
                            _t("Raw dimensions"): candidate.get("yerel_boyutlar"),
                            _t("Aspect ratio"): candidate.get("en_boy_orani"),
                            _t("Measurement confidence"): candidate.get("olcu_guveni", ""),
                            _t("Unit"): candidate.get("olcu_birimi", "HAM_CAD_BIRIMI"),
                            _t("Reason"): candidate.get("gerekce", "")},
            )
        for axis_index, axis in enumerate(getattr(axis_report, "kaynak_akslar", []), 1):
            source_handles = axis.get("kaynak_handlelar", [axis.get("kaynak_handle", axis.get("handle", ""))])
            self._append_result_row(_t("Source axis"), _tf("Source axis {0:03d} · {1}", axis_index, axis.get('etiket') or _t('Unlabeled')), _friendly_code(axis.get("yon", "")),
                                    ", ".join(map(str, source_handles)),
                                    _tf("WCS coordinate {0}; source geometry", _format_number(axis.get('koordinat'))),
                                    overlay_path=_axis_path(axis), overlay_category="source_axes",
                                    properties={_t("Technical axis record"): axis, _t("Axis origin"): _t("SOURCE CAD geometry")})
        for axis_index, axis in enumerate(getattr(axis_report, "tahmini_akslar", []), 1):
            low_evidence = not axis.get("varsayilan_tam_boy_gorunur", False)
            category = "low_evidence_axes" if low_evidence else "estimated_axes"
            alignment = axis.get("geometrik_hizalanma", {})
            self._append_result_row(_t("Column-center reference"), _tf("Coordinate reference {0:03d} · provisional label {1}", axis_index, axis.get('etiket_tahmini') or _t('Unlabeled')),
                                    _t("Low evidence · not a source axis") if low_evidence else
                                    _tf("Estimate · {0} column centers", axis.get('destekleyen_kolon_sayisi', 0)),
                                    ", ".join(axis.get("kaynak_handlelar", [])) or _t("Source handles unavailable"),
                                    _tf("WCS coordinate {0}; supporting columns {1}; support spread {2}", _format_number(axis.get('koordinat')), axis.get('destekleyen_kolon_sayisi', 0), _format_number(alignment.get('eksen_boyu_destek_araligi_ham'))),
                                    overlay_path=_axis_path(axis, getattr(report, "analiz_bolgesi", None)), overlay_category=category,
                                    properties={_t("Technical axis record"): axis,
                                                _t("Axis origin"): _t("ESTIMATE · not source CAD"),
                                                _t("Evidence class"): axis.get("kanit_sinifi"),
                                                _t("Supporting source handles"): axis.get("kaynak_handlelar", []),
                                                _t("Beam-axis diagnostics"): axis.get("kiris_ekseni_kanitlari", []),
                                                _t("Dimension diagnostics"): axis.get("olculendirme_kanitlari", []),
                                                _t("Source-axis geometry diagnostics"): axis.get("kaynak_aks_geometrisi_kanitlari", []),
                                                _t("Displayed extent"): report.analiz_bolgesi,
                                                _t("Extent meaning"): _t("Analysis-region clipping for display only; the motor supplied a coordinate, not source line endpoints")})
        for candidate in getattr(axis_report, "kaynak_aks_adaylari", []):
            self._append_result_row(_t("Unclassified source-axis geometry"), _friendly_code(candidate.get("tur")) or _t("Candidate"),
                                    _friendly_code(candidate.get("durum", "BELIRSIZ")),
                                    ", ".join(map(str, candidate.get("kaynak_handlelar", [])))
                                    or candidate.get("kaynak_handle", ""),
                                    candidate.get("gerekce") or _t("Source geometry has not been classified as an axis"),
                                    overlay_path=_candidate_axis_path(candidate), overlay_category="uncertain",
                                    properties={_t("Technical axis candidate"): candidate})
        self._append_finding_groups(list(report.bulgular), list(axis_report.bulgular))
        for finding in report.bulgular:
            self._append_result_row(_t("Finding"), _friendly_code(finding.kod), _friendly_code(finding.siddet), finding.handle or "", _friendly_finding(finding),
                                    properties={_t("Technical finding code"): finding.kod, _t("Severity"): finding.siddet,
                                                _t("Original message"): finding.mesaj, _t("Details"): finding.detay})
        for finding in axis_report.bulgular:
            self._append_result_row(_t("Axis finding"), _friendly_code(finding.kod), _friendly_code(finding.siddet), finding.handle or "", _friendly_finding(finding),
                                    properties={_t("Technical finding code"): finding.kod, _t("Severity"): finding.siddet,
                                                _t("Original message"): finding.mesaj, _t("Details"): finding.detay})
        self.results_dock.show()
        self._apply_source_dimming()
        self._filter_results(self.results_filter.text())
        self.statusBar().showMessage(_t("Analysis complete · candidate semantics and unit warnings are shown below"), 8000)

    _GROUP_FILTER_ROLE = Qt.ItemDataRole.UserRole + 1
    _SEVERITY_ORDER = {"HATA": 0, "UYARI": 1, "BILGI": 2}

    def _append_uncertain_inventory_row(self, report):
        row = _uncertain_inventory_summary(report)
        if row is None:
            return
        text, properties = row
        self._append_result_row(
            _t("Uncertain inventory"), text,
            _t("Each record needs human review; none is a verified member or a decided non-member"), "",
            _t("One record per source geometry across every result list"),
            # The JSON report keys are technical data: Properties, not the sentence (audit #17).
            properties={**properties, _t("Report keys"): "belirsiz_envanter, belirsiz_ozet"})

    @staticmethod
    def _overlap_count_note(report):
        """The interval of separate vertical elements when candidate outlines overlap."""
        count = (getattr(report, "dikey_ortusme_denetimi", None) or {}).get("sayim") or {}
        if not count or count.get("en_az") == count.get("en_cok"):
            return ()
        return (_tf("overlapping outlines: {0} to {1} separate elements", count["en_az"], count["en_cok"]),)

    def _append_finding_groups(self, findings, axis_findings):
        """One summary row per (severity, finding type), errors first, before the findings.

        Field test: 3 930 warnings in one list could not be read. Every
        finding keeps its own row below (nothing is hidden or merged); a group
        row gives the count and the number of distinct source handles, and
        double-clicking it searches the list for that type.
        """
        groups: dict[tuple[str, str], list] = {}
        for finding in [*findings, *axis_findings]:
            groups.setdefault((str(finding.siddet), str(finding.kod)), []).append(finding)
        if len(findings) + len(axis_findings) < 2:
            return
        ordered = sorted(groups.items(), key=lambda item: (
            self._SEVERITY_ORDER.get(item[0][0], 3), -len(item[1]), item[0][1]))
        for (severity, code), members in ordered:
            handles = {f.handle for f in members if f.handle}
            label = _friendly_code(code)
            self._append_result_row(
                _t("Finding group"), label, _friendly_code(severity), "",
                _tf("{0} findings · {1} distinct source handles. Double-click to list them.",
                    len(members), len(handles)),
                properties={_t("Technical finding code"): code, _t("Severity"): severity,
                            _t("Findings"): len(members), _t("Distinct source handles"): len(handles)})
            self.results_table.item(self.results_table.rowCount() - 1, 1).setData(self._GROUP_FILTER_ROLE, label)

    def _append_result_row(self, category, result, status, source, details, *,
                           overlay_path: QPainterPath | None = None, overlay_category: str | None = None,
                           properties: dict[str, Any] | None = None):
        row = self.results_table.rowCount()
        self.results_table.insertRow(row)
        for column, value in enumerate((category, result, status, source, details)):
            item = QTableWidgetItem(str(value))
            item.setToolTip(str(value))  # full text; cells are elided
            if column == 0:
                item.setData(Qt.ItemDataRole.UserRole, properties or {})
            self.results_table.setItem(row, column, item)
        check_item = QTableWidgetItem("")
        check_item.setData(Qt.ItemDataRole.UserRole, overlay_category or "")
        check_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        self.results_table.setItem(row, 5, check_item)
        self._show_check_mark(row, self._saved_checks().get(
            kontrol_deposu.anahtar(overlay_category or "", str(source))))
        if overlay_path is not None and not overlay_path.isEmpty() and overlay_category:
            key = f"analysis-row-{row}"
            graphic = AnalysisGraphic(overlay_path, key, overlay_category, _analysis_color(overlay_category),
                                      hit_width=self._analysis_hit_width)
            control = self._analysis_controls.get(_analysis_control_key(overlay_category))
            graphic.setVisible(control.isChecked() if control is not None else True)
            self.scene.addItem(graphic)
            self._analysis_graphics[key] = graphic
            self._analysis_row_graphics[row] = key
            self._analysis_graphic_rows[key] = row

    def _set_analysis_hit_width(self, report):
        """Pick width of the analysis overlays: 10 cm in raw drawing units.

        Without a physical scale, a small share of the drawing extent, never
        above the 10 units a cm drawing gets.
        """
        raw_per_unit = getattr(report, "olcek_ham_birim_per_birim", None)
        cm_per_unit = {"mm": 0.1, "cm": 1.0, "m": 100.0}.get(str(getattr(report, "birim", "")))
        width = None
        if (isinstance(raw_per_unit, (int, float)) and math.isfinite(raw_per_unit) and raw_per_unit > 0
                and cm_per_unit):
            width = 10.0 * raw_per_unit / cm_per_unit
        else:
            extent = max(self._drawing_bounds.width(), self._drawing_bounds.height())
            if math.isfinite(extent) and extent > 0:
                width = min(AnalysisGraphic.DEFAULT_HIT_WIDTH, extent / 2000.0)
        self._analysis_hit_width = width

    def _clear_analysis_graphics(self):
        for graphic in self._analysis_graphics.values():
            if graphic.scene() is self.scene:
                self.scene.removeItem(graphic)
        self._analysis_graphics.clear()
        self._analysis_row_graphics.clear()
        self._analysis_graphic_rows.clear()
        self._apply_source_dimming()

    def _apply_source_dimming(self):
        """Fade source linework while analysis overlays are shown.

        Detected columns and beams are thin coloured overlays on an already
        multi-coloured drawing; at full strength they were hard to tell apart.
        """
        action = getattr(self, "dim_source_action", None)
        dim = bool(self._analysis_graphics) and action is not None and action.isChecked()
        opacity = 0.28 if dim else 1.0
        for graphic in self._layer_items.values():
            graphic.setOpacity(opacity)
        for graphics in self._text_items_by_layer.values():
            for graphic in graphics:
                graphic.setOpacity(opacity)

    def _set_analysis_category_visible(self, category: str, visible: bool):
        for graphic in self._analysis_graphics.values():
            if _analysis_control_key(graphic.category) == category:
                graphic.setVisible(visible)

    def _result_row_selected(self, row: int, _column: int):
        if self._analysis_selection_sync:
            return
        self._show_result_properties(row)
        key = self._analysis_row_graphics.get(row)
        if not key or key not in self._analysis_graphics:
            return
        graphic = self._analysis_graphics[key]
        if not graphic.isVisible():
            control = self._analysis_controls.get(_analysis_control_key(graphic.category))
            if control is not None:
                control.setChecked(True)
        self.scene.clearSelection()
        graphic.setSelected(True)
        self._fit_view_to_bounds(graphic.sceneBoundingRect(), padding_ratio=0.12)

    # ------------------------------------------------------------ check marks
    def _check_store(self) -> "kontrol_deposu.KontrolDeposu":
        store = getattr(self, "_kontrol_deposu", None)
        if store is None:
            store = kontrol_deposu.KontrolDeposu()
            self._kontrol_deposu = store
        return store

    def _saved_checks(self) -> dict[str, str]:
        digest = getattr(self, "_source_sha256", None)
        cache = getattr(self, "_check_cache", None)
        if cache is None or cache[0] != digest:
            cache = (digest, self._check_store().isaretler(digest) if digest else {})
            self._check_cache = cache
        return cache[1]

    def _show_check_mark(self, row: int, state: str | None) -> None:
        item = self.results_table.item(row, 5)
        if item is None:
            return
        if state == kontrol_deposu.DOGRU:
            item.setText("✓")
            # Keep the symbol on the active palette text color so a later
            # light/dark theme switch cannot leave a low-contrast stale brush.
            item.setForeground(QBrush())
            item.setToolTip(_t("You marked this result as correct"))
        elif state == kontrol_deposu.YANLIS:
            item.setText("✗")
            item.setForeground(QBrush())
            item.setToolTip(_t("You marked this result as wrong"))
        else:
            item.setText("")
            item.setForeground(QBrush())
            item.setToolTip(_t("Not checked yet: right-click, or Ctrl+1 correct / Ctrl+2 wrong"))

    def _mark_current_result(self, state: str | None) -> None:
        """Save the user's check of the selected result row (None clears it)."""
        row = self.results_table.currentRow()
        if row < 0 or self.results_table.item(row, 5) is None:
            self.statusBar().showMessage(_t("Select a result row first"), 6000)
            return
        handle = (self.results_table.item(row, 3).text() or "").strip()
        digest = getattr(self, "_source_sha256", None)
        if not handle or not digest:
            self.statusBar().showMessage(_t("This row has no source handle; it cannot be marked"), 8000)
            return
        category = str(self.results_table.item(row, 5).data(Qt.ItemDataRole.UserRole) or "")
        try:
            self._check_store().isaretle(digest, category, handle, state)
        except OSError as exc:
            self.statusBar().showMessage(_tf("The check could not be saved: {0}", exc), 10000)
            return
        self._check_cache = None
        self._show_check_mark(row, state)
        marks = self._saved_checks()
        self.statusBar().showMessage(_tf("Checked results in this drawing: {0} correct, {1} wrong",
                                         sum(1 for v in marks.values() if v == kontrol_deposu.DOGRU),
                                         sum(1 for v in marks.values() if v == kontrol_deposu.YANLIS)), 8000)

    def _results_context_menu(self, position) -> None:
        row = self.results_table.rowAt(position.y())
        if row < 0:
            return
        self.results_table.setCurrentCell(row, 0)
        self.results_table.selectRow(row)
        from PySide6.QtWidgets import QMenu

        menu = QMenu(self.results_table)
        correct = menu.addAction(_t("Mark as correct (Ctrl+1)"))
        wrong = menu.addAction(_t("Mark as wrong (Ctrl+2)"))
        clear = menu.addAction(_t("Clear check mark (Ctrl+0)"))
        chosen = menu.exec(self.results_table.viewport().mapToGlobal(position))
        if chosen is correct:
            self._mark_current_result(kontrol_deposu.DOGRU)
        elif chosen is wrong:
            self._mark_current_result(kontrol_deposu.YANLIS)
        elif chosen is clear:
            self._mark_current_result(None)

    _UNCERTAIN_CATEGORIES = frozenset({"uncertain", "walls_uncertain", "vertical_uncertain"})

    def _uncertain_rows(self) -> list[int]:
        """Visible result rows whose overlay is an uncertain category, in table order."""
        rows = []
        for row in range(self.results_table.rowCount()):
            if self.results_table.isRowHidden(row):
                continue
            graphic = self._analysis_graphics.get(self._analysis_row_graphics.get(row, ""))
            if graphic is not None and graphic.category in self._UNCERTAIN_CATEGORIES:
                rows.append(row)
        return rows

    def _go_to_uncertain(self, step: int) -> None:
        """Select and zoom to the next (step 1) or previous (step -1) uncertain row."""
        rows = self._uncertain_rows()
        if not rows:
            self.statusBar().showMessage(_t("No uncertain items in the results"), 6000)
            return
        current = self.results_table.currentRow()
        if step > 0:
            target = next((row for row in rows if row > current), rows[0])
        else:
            target = next((row for row in reversed(rows) if row < current), rows[-1])
        self.results_dock.show()
        self.results_table.setCurrentCell(target, 0)
        self.results_table.selectRow(target)
        self.results_table.scrollToItem(self.results_table.item(target, 0))
        self._result_row_selected(target, 0)
        self.statusBar().showMessage(
            _tf("Uncertain item {0} of {1}", rows.index(target) + 1, len(rows)), 8000)

    def _zoom_to_result_row(self, row: int, column: int):
        item = self.results_table.item(row, 1)
        group = item.data(self._GROUP_FILTER_ROLE) if item is not None else None
        if group:
            self.results_filter.setText(str(group))   # list the group's findings
            return
        self._result_row_selected(row, column)

    def _cancel_active_interaction(self):
        if self.view._calibration_pick_slot is not None:
            self.view.set_calibration_pick_slot(None)
            if self.view.calibration_cancel_callback is not None:
                self.view.calibration_cancel_callback()
            elif self._calibration_dialog is not None:
                self._calibration_dialog.pick_cancelled()
        self.view._region_start = None
        if self.view._region_preview is not None:
            self.scene.removeItem(self.view._region_preview)
            self.view._region_preview = None
        self.view._pan = False
        self.view._pan_remainder = QPointF()
        self.view.setCursor(Qt.CursorShape.ArrowCursor)
        self.select_region_action.setChecked(False)
        self.scene.clearSelection()
        self.results_table.clearSelection()

    def _fit_view_to_bounds(self, bounds: QRectF, *, padding_ratio: float):
        values = (bounds.left(), bounds.top(), bounds.right(), bounds.bottom())
        if (not all(math.isfinite(value) for value in values)
                or bounds.width() < 0 or bounds.height() < 0
                or (bounds.width() == 0 and bounds.height() == 0)
                or self.view.viewport().width() <= 0):
            return
        span = max(abs(bounds.width()), abs(bounds.height()))
        if not math.isfinite(span) or span <= 0:
            visible = self.view.mapToScene(self.view.viewport().rect()).boundingRect()
            span = max(abs(visible.width()), abs(visible.height()), 1.0)
        pad = span * padding_ratio
        min_span = max(span * 1e-9, 1e-300)
        target = bounds.adjusted(-max(pad, min_span), -max(pad, min_span),
                                 max(pad, min_span), max(pad, min_span))
        self.view.fitInView(target, Qt.AspectRatioMode.KeepAspectRatio)
        self.view._pan_remainder = QPointF()
        transform = self.view.transform()
        scale = math.hypot(transform.m11(), transform.m12())
        if math.isfinite(scale) and scale > 0:
            self.view._fit_scale = scale

    def _analysis_graphic_selected(self):
        selected = [item for item in self.scene.selectedItems()
                    if isinstance(item, AnalysisGraphic) and item.key in self._analysis_graphic_rows]
        if not selected:
            return
        graphic = selected[-1]
        row = self._analysis_graphic_rows.get(graphic.key)
        if row is None:
            return
        self._analysis_selection_sync = True
        self.results_table.selectRow(row)
        self._analysis_selection_sync = False
        self._show_result_properties(row)

    def _result_selection_changed(self):
        if self._analysis_selection_sync:
            return
        row = self.results_table.currentRow()
        if row >= 0:
            self._result_row_selected(row, self.results_table.currentColumn())

    @staticmethod
    def _verbatim_property_keys() -> set[str]:
        """Properties shown exactly as stored: drawing data and the technical codes.

        Layer names, label texts and grid labels come from the drawing ("KOLON",
        "T"); the "Technical …" rows exist to show the raw engine code next to
        the translated text in the table.
        """
        return {_t("Layer"), _t("Source label layer"), _t("Grid label layer"), _t("Source label text"),
                _t("Grid label"), _t("Technical finding code"), _t("Technical class"),
                _t("Technical shape code"), _t("Technical geometry status"),
                _t("Technical source-label status")}

    def _show_result_properties(self, row: int):
        item = self.results_table.item(row, 0)
        if item is None:
            return
        properties = dict(item.data(Qt.ItemDataRole.UserRole) or {})
        properties.setdefault(_t("Displayed category"), item.text())
        properties.setdefault(_t("Displayed result"), self.results_table.item(row, 1).text())
        properties.setdefault(_t("Displayed evidence"), self.results_table.item(row, 2).text())
        properties.setdefault(_t("Source handle(s)"), self.results_table.item(row, 3).text())
        properties.setdefault(_t("Display details"), self.results_table.item(row, 4).text())
        self.properties.setRowCount(0)
        verbatim = self._verbatim_property_keys()
        for key, value in properties.items():
            property_row = self.properties.rowCount()
            self.properties.insertRow(property_row)
            name_item = QTableWidgetItem(str(key))
            value_item = QTableWidgetItem(_format_property(value, codes=key not in verbatim))
            # The narrow dock elides long names and values; the tooltip keeps them readable.
            name_item.setToolTip(name_item.text())
            value_item.setToolTip(value_item.text())
            self.properties.setItem(property_row, 0, name_item)
            self.properties.setItem(property_row, 1, value_item)
        self.props_dock.show()

    def _reset_unit_status(self):
        """Unit status of the loaded drawing before any analysis result.

        Shown after loading, when an analysis starts and when it is cancelled
        or fails without a unit decision, so a stop or a result of an earlier
        run is never left on screen for the current one.
        """
        self._set_unit_status(_tf("UNIT UNVERIFIED · DXF $INSUNITS={0} ({1}); header metadata does not verify physical units", self._unit_code, _header_unit(self._unit_code)), warning=True)

    def _set_unit_status(self, text: str, warning: bool | None = None):
        """Show the unit status; ``warning`` comes from the caller's state.

        Detecting a warning from words of the translated text missed it in
        French, Italian, Spanish and Swedish (no tokens) and for an
        inconsistent calibration. The word test is kept only as a fallback.
        """
        self.unit_warning_label.setText(text)
        lower = _unit_text_folded(text)
        if any(token in lower for token in _CONFLICT_TOKENS):
            compact = text.split(" · DXF ")[0]
        elif any(token in lower for token in _AMBIGUOUS_TOKENS):
            compact = _t("UNIT AMBIGUOUS · automatic unit selection stopped")
        elif any(token in lower for token in _UNVERIFIED_TOKENS):
            compact = text.split("; ")[0]
        else:
            compact = text.split(" · DXF ")[0]
        self.unit_status_statusbar.setText(compact)
        self.unit_status_statusbar.setToolTip(text)
        if warning is None:
            warning = any(token in lower for token in _UNIT_WARNING_TOKENS)
        self._unit_status_warning = bool(warning)
        self._apply_unit_status_style()

    def _apply_unit_status_style(self):
        # The plain style names the window text colour of the current palette
        # (not ``palette(text)``, which a style sheet resolved once and kept
        # after a theme switch); _refresh_theme_colors applies it again.
        if getattr(self, "_unit_status_warning", False):
            style = "QLabel { color: #7a1f00; background: #ffd8b5; padding: 3px; }"
        else:
            color = self.palette().color(QPalette.ColorRole.WindowText).name()
            style = f"QLabel {{ color: {color}; padding: 3px; }}"
        self.unit_warning_label.setStyleSheet(style)
        self.unit_status_statusbar.setStyleSheet(style)

    def _source_records_by_handle(self):
        result: dict[str, list[EntityRecord]] = defaultdict(list)
        for record in self.records:
            if record.handle:
                result[record.handle].append(record)
        return result

    @staticmethod
    def _match_source_record(candidate: dict, source_records: dict[str, list[EntityRecord]]) -> EntityRecord | None:
        handle = str(candidate.get("kaynak_handle") or "")
        matches = list(source_records.get(handle, ()))
        if not matches:
            return None
        parent = str(candidate.get("kaynak_insert_handle") or "")
        chain = tuple(str(value) for value in candidate.get("insert_zinciri", ()) if value)
        placement = str(candidate.get("yerlesim_kimligi") or "")
        if parent:
            matches = [record for record in matches if parent in record.insert_chain]
        if chain:
            matches = [record for record in matches if tuple(record.insert_chain[-len(chain):]) == chain]
        if placement:
            matches = [record for record in matches if record.placement_id == placement]
        return matches[0] if len(matches) == 1 else None

    def _record_first_paint(self):
        if self._load_metrics:
            self._load_metrics["first_paint_seconds"] = time.perf_counter() - self._built_at

    def _color_resolver(self, layer):
        doc, dark = self._doc_for_color, self._dark_background
        return lambda spec: _rgb_for_spec(doc, layer, spec, dark)

    def _add_text_item(self, spec: "_TextSpec"):
        dxf_type, layer, height = spec.dxf_type, spec.layer, spec.height
        width_factor, alignment_name = spec.width_factor, spec.alignment_name
        try:
            item = QGraphicsSimpleTextItem(spec.text)
            # QFont pixel sizes are integer device pixels, while DXF text height
            # is a floating-point drawing-unit value.  Using the DXF height as
            # a pixel size (and clamping it to one pixel) makes sub-unit CAD
            # annotations hundreds of times larger than their source geometry.
            # Build glyphs at a stable vector-friendly size, then scale their
            # local bounds back to the entity's actual CAD height. One shared
            # QFont: Qt then shares its data across tens of thousands of labels.
            item.setFont(_label_font())
            item.setBrush(_rgb_for_spec(self._doc_for_color, layer, spec.color_spec, self._dark_background) if hasattr(self, "_doc_for_color") else QColor(225, 230, 235))
            flip = QTransform()
            local = item.boundingRect()
            item_width = local.width() * width_factor
            item_height = local.height()
            if not math.isfinite(item_height) or item_height <= 0:
                self._unsupported[dxf_type] += 1
                return
            glyph_scale = height / item_height
            offset_x = -item_width / 2 if "CENTER" in alignment_name or "MIDDLE" in alignment_name else (
                -item_width if "RIGHT" in alignment_name else 0)
            offset_y = 0.0
            if dxf_type == "MTEXT":
                col = (spec.attachment - 1) % 3
                row = (spec.attachment - 1) // 3
                offset_x = (-item_width / 2 if col == 1 else (-item_width if col == 2 else 0))
                offset_y = -item_height * (row / 2)
            else:
                offset_y = (0 if "TOP" in alignment_name else
                            (-item_height / 2 if "MIDDLE" in alignment_name else -item_height))
            # Alignment offsets are measured in the base font's local units;
            # convert them with the same scale as the glyphs before placing the
            # item at its WCS anchor.
            flip.translate(offset_x * glyph_scale, offset_y * glyph_scale)
            flip.shear(math.tan(math.radians(max(-80.0, min(80.0, spec.oblique)))), 0)
            flip.scale((-1.0 if spec.generation & 2 else max(0.05, min(20.0, width_factor))) * glyph_scale,
                       (-1.0 if spec.generation & 4 else 1.0) * glyph_scale)
            item.setTransform(flip)
            item.setRotation(-spec.rotation)
            item.setPos(spec.x, -spec.y)
            item.setZValue(2)
            # Read like a dict (text properties panel); see _TextData. The
            # colour spec is spec.color_spec (theme changes recolour from it).
            item.setData(0, _TextData(spec))
            self.scene.addItem(item)
            self._text_items_by_layer[layer].append(item)
            self._text_lod.append((height, item, layer))
            self._text_lod_dirty = True
            self._layer_counts[layer] += 1
            self._source_counts[dxf_type] += 1
        except Exception:
            self._unsupported[dxf_type] += 1

    def _layer_text_color(self) -> QColor:
        # Some platform palettes report light Text while the tree keeps a
        # light Base; force a readable foreground for either base color.
        base = self.layer_tree.palette().color(self.layer_tree.palette().ColorRole.Base)
        return QColor("#f2f2f2") if base.value() < 128 else QColor("#202124")

    def _apply_themed_icons(self):
        toolbar_background = self.palette().color(self.palette().ColorRole.Button)
        icon_color = QColor("#202124") if toolbar_background.value() >= 128 else QColor("#f2f2f2")
        for action, name in self._themed_icons:
            action.setIcon(_technical_icon(name, icon_color))

    def _refresh_theme_colors(self):
        """Colours chosen from the palette at build or load time, chosen again.

        Field test: after a switch to the light theme the layer names and the
        unit status stayed in the dark theme's light text colour (faint on a
        light background), and the toolbar icons stayed light.
        """
        self._theme_refresh_pending = False
        self._apply_themed_icons()
        text_color = QBrush(self._layer_text_color())
        for index in range(self.layer_tree.topLevelItemCount()):
            self.layer_tree.topLevelItem(index).setForeground(2, text_color)
        self._apply_unit_status_style()

    def changeEvent(self, event):
        super().changeEvent(event)
        if event.type() in (QEvent.Type.PaletteChange, QEvent.Type.ApplicationPaletteChange,
                            QEvent.Type.StyleChange) and hasattr(self, "_themed_icons"):
            if not getattr(self, "_theme_refresh_pending", False):
                self._theme_refresh_pending = True
                QTimer.singleShot(0, self._refresh_theme_colors)

    def _populate_layers(self, doc):
        self._doc_for_color = doc
        layer_names = sorted((str(layer.dxf.name) for layer in doc.layers), key=str.casefold)
        for selector in self._analysis_layer_selectors.values():
            prior = selector.currentData()
            selector.blockSignals(True)
            selector.clear()
            selector.addItem(_t("Automatic"), None)
            for layer_name in layer_names:
                selector.addItem(layer_name, layer_name)
            selected = selector.findData(prior) if prior else 0
            selector.setCurrentIndex(selected if selected >= 0 else 0)
            selector.blockSignals(False)
        self.layer_tree.blockSignals(True)
        self.layer_tree.clear()
        for layer in sorted(self._layer_counts):
            color = _rgb_for_layer(doc, layer, self._dark_background)
            item = QTreeWidgetItem(["", "", layer, _format_count(self._layer_counts[layer])])
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(0, Qt.CheckState.Checked)
            item.setIcon(1, _layer_swatch(color))
            item.setToolTip(0, _tf("Show/hide layer {0}", layer))
            item.setForeground(2, QBrush(self._layer_text_color()))
            self.layer_tree.addTopLevelItem(item)
        self.layer_tree.blockSignals(False)
        self.layer_tree.setColumnWidth(0, 42)
        self.layer_tree.setColumnWidth(1, 23)
        self.layer_tree.setColumnWidth(2, 180)
        self._filter_layers(self.layer_filter.text())

    # Below this logical width the two side panels (310 + 245 minimum) leave
    # almost no room for the drawing, so they share one tabbed column.
    _COMPACT_WIDTH = 900
    _docks_compacted = False
    _props_area_before_compact = Qt.DockWidgetArea.RightDockWidgetArea

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._adapt_docks_to_width()

    def _adapt_docks_to_width(self) -> None:
        layer, props = getattr(self, "layer_dock", None), getattr(self, "props_dock", None)
        if layer is None or props is None:
            return
        compact = self.width() < self._COMPACT_WIDTH
        if compact and not self._docks_compacted:
            if (not layer.isFloating() and not props.isFloating()
                    and not layer.isHidden() and not props.isHidden()
                    and self.dockWidgetArea(layer) != self.dockWidgetArea(props)):
                self._props_area_before_compact = self.dockWidgetArea(props)
                self.tabifyDockWidget(layer, props)
                layer.raise_()
                self._docks_compacted = True
        elif not compact and self._docks_compacted:
            self._undo_compact_docks()

    def _undo_compact_docks(self) -> None:
        # Only undo the arrangement this window made itself; a layout the
        # user changed meanwhile is left alone.
        if not self._docks_compacted:
            return
        self._docks_compacted = False
        if not self.props_dock.isFloating() and self.layer_dock in self.tabifiedDockWidgets(self.props_dock):
            self.addDockWidget(self._props_area_before_compact, self.props_dock)

    def showEvent(self, event):
        super().showEvent(event)
        self._adapt_docks_to_width()
        if self._initial_view_bounds:
            QTimer.singleShot(0, lambda: self.fit_drawing(self._initial_view_bounds))

    def _records_index(self):
        self.records.sort(key=lambda r: r.bounds.left())
        self._record_xmin = [r.bounds.left() for r in self.records]
        self._record_xmax = sorted((r.bounds.right(), i) for i, r in enumerate(self.records))
        self._record_xmax_values = [entry[0] for entry in self._record_xmax]

    def _layer_changed(self, item, column):
        if column != 0:
            return
        visible = item.checkState(0) == Qt.CheckState.Checked
        layer = item.text(2)
        self._set_layer_source_visibility(layer, visible)

    def _set_layer_source_visibility(self, layer: str, layer_visible: bool):
        self._layer_checked[layer] = bool(layer_visible)
        visible = self._source_drawing_visible and layer_visible
        graphic = self._layer_items.get(layer)
        if graphic is not None:
            graphic.setVisible(visible)
        for text_graphic in self._text_items_by_layer.get(layer, ()):
            text_graphic.setVisible(visible and not text_graphic.data(1))

    # Labels smaller than this on screen are unreadable blobs; drawing
    # thousands of them made wide views of real sheets ~10x slower. The limit
    # does not change while zooming: readable text never disappears mid-zoom.
    TEXT_MIN_SCREEN_PX = 2.0

    def _update_text_lod(self, scale: float):
        if scale == self._text_lod_scale and not self._text_lod_dirty:
            return
        self._text_lod_scale = scale
        if self._text_lod_dirty:
            for _h, item, _layer in self._text_lod[:self._text_lod_hidden]:
                item.setData(1, False)
            self._text_lod.sort(key=lambda entry: entry[0])
            self._text_lod_dirty = False
            self._text_lod_hidden = 0
        if not self._text_lod or not math.isfinite(scale) or scale <= 0:
            return
        threshold = self.TEXT_MIN_SCREEN_PX / scale
        low, high = 0, len(self._text_lod)
        while low < high:
            mid = (low + high) // 2
            if self._text_lod[mid][0] < threshold:
                low = mid + 1
            else:
                high = mid
        old, new = self._text_lod_hidden, low
        if old == new:
            return
        for index in range(min(old, new), max(old, new)):
            _h, item, layer = self._text_lod[index]
            hidden = index < new
            item.setData(1, hidden)
            item.setVisible(not hidden and self._source_drawing_visible
                            and self._layer_checked.get(layer, True))
        self._text_lod_hidden = new

    def _set_source_drawing_visible(self, visible: bool):
        self._source_drawing_visible = bool(visible)
        for index in range(self.layer_tree.topLevelItemCount()):
            item = self.layer_tree.topLevelItem(index)
            layer = item.text(2)
            layer_visible = item.checkState(0) == Qt.CheckState.Checked
            self._set_layer_source_visibility(layer, layer_visible)

    def _isolate_layers(self, layers) -> None:
        """Show only the given layers (others hidden), like AutoCAD's LAYISO."""
        keep = {str(layer) for layer in layers}
        self.layer_tree.blockSignals(True)
        try:
            for index in range(self.layer_tree.topLevelItemCount()):
                item = self.layer_tree.topLevelItem(index)
                item.setCheckState(0, Qt.CheckState.Checked if item.text(2) in keep else Qt.CheckState.Unchecked)
        finally:
            self.layer_tree.blockSignals(False)
        self._set_source_drawing_visible(self.show_source_checkbox.isChecked())

    def _layer_context_menu(self, position) -> None:
        from PySide6.QtWidgets import QMenu
        clicked = self.layer_tree.itemAt(position)
        selected = [item.text(2) for item in self.layer_tree.selectedItems()]
        if clicked is not None and clicked.text(2) not in selected:
            selected = [clicked.text(2)]
        menu = QMenu(self.layer_tree)
        isolate = menu.addAction(_t("Show only this layer") if len(selected) <= 1
                                 else _tf("Show only these {0} layers", len(selected)))
        isolate.setEnabled(bool(selected))
        isolate.triggered.connect(lambda: self._isolate_layers(selected))
        show_all = menu.addAction(_t("Show All"))
        show_all.triggered.connect(lambda: self._set_all_layers_visible(True))
        menu.exec(self.layer_tree.viewport().mapToGlobal(position))

    def _set_all_layers_visible(self, visible: bool):
        state = Qt.CheckState.Checked if visible else Qt.CheckState.Unchecked
        self.layer_tree.blockSignals(True)
        try:
            for index in range(self.layer_tree.topLevelItemCount()):
                item = self.layer_tree.topLevelItem(index)
                item.setCheckState(0, state)
        finally:
            self.layer_tree.blockSignals(False)
        self._set_source_drawing_visible(self.show_source_checkbox.isChecked())

    def _filter_layers(self, query: str):
        needle = query.casefold().strip()
        for index in range(self.layer_tree.topLevelItemCount()):
            item = self.layer_tree.topLevelItem(index)
            item.setHidden(bool(needle) and needle not in item.text(2).casefold())

    def _set_white_background(self, white: bool):
        self._dark_background = not white
        background = QColor("#ffffff") if white else QColor("#212830")
        self.view.setBackgroundBrush(background)
        for layer, graphic in self._layer_items.items():
            graphic.set_layer_color(_rgb_for_layer(self._doc_for_color, layer, self._dark_background),
                                    self._color_resolver(layer))
        for layer, graphics in self._text_items_by_layer.items():
            resolved = {}
            for graphic in graphics:
                data = graphic.data(0)
                spec = data.spec.color_spec if isinstance(data, _TextData) else None
                if spec not in resolved:
                    resolved[spec] = _rgb_for_spec(self._doc_for_color, layer, spec, self._dark_background)
                graphic.setBrush(resolved[spec])
        for index in range(self.layer_tree.topLevelItemCount()):
            item = self.layer_tree.topLevelItem(index)
            layer = item.text(2)
            item.setIcon(1, _layer_swatch(_rgb_for_layer(self._doc_for_color, layer, self._dark_background)))

    _DESIGN_CODE_KEY = "analiz/yonetmelik"

    def _saved_design_code(self) -> str:
        from pafta.yonetmelik import PROFILLER, VARSAYILAN
        try:
            value = arayuz_dili.ayarlar().value(self._DESIGN_CODE_KEY, VARSAYILAN.kod)
        except Exception:  # noqa: BLE001 - a preference must never stop start-up
            value = VARSAYILAN.kod
        return value if value in PROFILLER else VARSAYILAN.kod

    def _choose_design_code(self, code: str) -> None:
        """Select the design-code profile for the next analysis and remember it."""
        self._design_code = code
        for other, action in self.design_code_actions.items():
            action.setChecked(other == code)
        try:
            arayuz_dili.ayarlar().setValue(self._DESIGN_CODE_KEY, code)
        except Exception:  # noqa: BLE001 - a preference failure must not disturb analysis
            pass
        self.statusBar().showMessage(_tf("Design code: {0}. It applies to the next analysis.",
                                         self.design_code_actions[code].text()), 8000)

    def _choose_language(self, code: str) -> None:
        """Switch the interface (and engine) language now.

        Labels are built once, so the main window is rebuilt in the new
        language; the open drawing, the view, the selected region and the
        analysis results are carried over (``_carry_over_state``). The
        engine's own reasons stay in the language the analysis ran in; a
        row and a status message say so.
        """
        busy = any(worker is not None and worker.isRunning()
                   for worker in (self._load_worker, self._analysis_worker))
        if code == arayuz_dili.DIL or busy:
            for other, action in self.language_actions.items():
                action.setChecked(other == arayuz_dili.DIL)
            if busy:
                self.statusBar().showMessage(
                    _t("Wait for the current reading or analysis to finish before changing the language."), 8000)
            return
        try:
            arayuz_dili.dili_kaydet(code)
        except Exception as exc:  # noqa: BLE001 - a preference failure must not disturb analysis
            self.statusBar().showMessage(f"{_t('Language / Dil')}: {exc}", 8000)
        arayuz_dili.dil_degistir(code)
        if self._dil_kurulumu_sirada:
            # Two choices in one event-loop turn: the queued rebuild reads
            # the current language, so one replacement window is built.
            return
        self._dil_kurulumu_sirada = True
        QTimer.singleShot(0, self._rebuild_in_language)

    def _carry_over_state(self) -> dict | None:
        """The analysis state a language change hands to the new window.

        Field test: changing the language erased the results and the unit
        choice. The report objects, the temporary analysis DXF (its owner moves
        with it, so this window's close does not delete it), the unit choice,
        the explicit layer roles and the calibration are carried over; the new
        window shows them again only after its loader verified the file again
        and the results' source version (digest, generation, region) matches
        what it opened (``_restore_carried_state``), else it discards them.
        """
        if not self._file_path:
            return None
        state = {
            "source_sha256": self._source_sha256,
            "results_version": self._sonuc_surumu,
            "report": self._last_report,
            "axis_report": self._last_axis_report,
            "output_path": self._analysis_output_path,
            "output_owner": self._analysis_output_owner,
            "unit": self.unit_combo.currentData(),
            "layers": {role: selector.currentData() for role, selector in self._analysis_layer_selectors.items()},
            "layer_selection": dict(self._analysis_layer_selection),
            "whole_plan": getattr(self, "_last_analysis_whole_plan", False),
            "calibration": (self._calibration_result, self._calibration_region_bounds,
                            self._calibration_from_labels),
        }
        self._analysis_output_owner = None          # owned by the new window from now on
        self._analysis_output_path = None
        self._sonuc_surumu = None
        return state

    def _tasinan_kaynak_gecerli(self, state: dict) -> bool:
        """The carried state belongs to the document just opened, and the file is still it.

        (a) the digests agree; (b) an O(1) stat of the file equals the
        fingerprint the loader took around its own final hash, so a change
        after the loader's check (or a deleted file) is seen without hashing
        on the GUI thread.
        """
        loaded = self._kaynak_surumu
        return (loaded is not None and loaded.sha256 == self._source_sha256
                and state.get("source_sha256") == loaded.sha256 and loaded.diskte_ayni())

    def _tasinan_sonuc_gecerli(self, state: dict) -> bool:
        """The carried results were computed on this content, document and region."""
        loaded, results = self._kaynak_surumu, state.get("results_version")
        if loaded is None or results is None or results.sha256 != loaded.sha256:
            return False
        # (c) a handed-over document must be the one the results were computed
        # on. A document read afresh is judged on content (a, b, d); results
        # accepted that way are bound to it (``_restore_carried_state``).
        if self._yuklenen_devir and results.nesil != loaded.nesil:
            return False
        # (d) the restored region is the analysed one.
        region = None if self._region_bounds is None else tuple(float(v) for v in self._region_bounds)
        return results.bolge == region

    def _restore_carried_state(self) -> None:
        state, self._carried_state = getattr(self, "_carried_state", None), None
        if not state:
            return
        owner = state["output_owner"]
        if not self._tasinan_kaynak_gecerli(state):
            if owner is not None:
                owner.cleanup()
            self.statusBar().showMessage(
                _t("The drawing changed on disk while the language was changed; previous results were discarded."), 10000)
            return
        for role, layer in state["layers"].items():
            selector = self._analysis_layer_selectors.get(role)
            index = selector.findData(layer) if selector is not None and layer else 0
            if selector is not None and index >= 0:
                selector.setCurrentIndex(index)
        index = self.unit_combo.findData(state["unit"])
        if index >= 0:
            self.unit_combo.setCurrentIndex(index)
        calibration, bounds, from_labels = state["calibration"]
        if calibration is not None and bounds == self._region_bounds:
            self._calibration_result = calibration
            self._calibration_region_bounds = bounds
            self._calibration_from_labels = from_labels
            self.reset_calibration_action.setEnabled(True)
            self.unit_combo.setEnabled(False)
        self._last_analysis_whole_plan = state["whole_plan"]
        if state["report"] is None or state["axis_report"] is None:
            if owner is not None:
                owner.cleanup()
            return
        if not self._tasinan_sonuc_gecerli(state):
            if owner is not None:
                owner.cleanup()
            self.statusBar().showMessage(
                _t("The carried results do not belong to the reopened drawing or analysis region; they were "
                   "discarded. Run the analysis again."), 10000)
            return
        self._analysis_layer_selection = state["layer_selection"]
        self._analysis_output_owner = owner
        results = state["results_version"]
        if not self._yuklenen_devir:
            # Read afresh (no hand-over, or the hand-over could not be verified,
            # e.g. its snapshot was gone, and the same content was read again):
            # the results were accepted on content (a, b, d) and from now on
            # belong to this document, so its next hand-over passes (c) too.
            results = self._kaynak_surumu.bolgeyle(results.bolge)
        self._sonuc_surumu = results
        self._present_analysis(state["report"], state["axis_report"], state["output_path"])
        self._append_result_row(
            _t("Language"), _t("Results carried over"), "", "",
            _t("These results were computed before the language change. Their codes and labels follow the new "
               "language; the engine's own reasons stay in the language the analysis ran in. Run the analysis "
               "again to have them in the new language."))
        self.results_dock.show()
        self.statusBar().showMessage(_t("Results carried over to the new language; engine reasons keep the "
                                        "language of the analysis."), 10000)

    def _devir_paketi(self) -> DevirPaketi | None:
        """The drawing this window has read, handed to its replacement (language change).

        Field test: a language change read the sheet from disk again (R05:
        ~35 s, a second document in memory meanwhile). The parsed document,
        the owner of its temporary files (snapshot, converted DXF), the
        reader summary, its source version and snapshot path and the plan
        regions move to the new window, which builds the view again.

        Nothing is hashed here (the GUI thread): a check made here could not
        see a change after it anyway (Codex B2). The new window's loader
        hashes the file and the snapshot after it prepared the view; if the
        file is no longer this version it reads the file afresh, and the
        carried results are dropped. None when there is no complete read
        drawing: the new window then reads the file.
        """
        doc, owner, version = self._doc_for_color, self._reader_tempdir, self._kaynak_surumu
        if (doc is None or owner is None or version is None or not self._file_path
                or version.sha256 != self._source_sha256 or not self._analysis_source_path):
            return None
        self._reader_tempdir = None                  # owned by the new window from now on
        return DevirPaketi(doc=doc, owner=owner, reader_summary=self._reader_summary, kaynak=version,
                           snapshot_path=self._analysis_source_path, plans=tuple(self._plan_regions))

    def _rebuild_in_language(self) -> None:
        if self._yeniden_kuruldu:
            return
        self._yeniden_kuruldu = True
        self._dil_kurulumu_sirada = False
        view_rect = self.view.mapToScene(self.view.viewport().rect()).boundingRect()
        view_window = (view_rect.left(), -view_rect.bottom(), view_rect.right(), -view_rect.top())
        file_path, region = self._file_path, self._region_bounds
        carried = self._carry_over_state()
        devir = self._devir_paketi() if file_path else None
        self._save_window_state()
        _install_qt_translation(arayuz_dili.DIL)
        replacement = MainWindow(None, view_window if file_path else None,
                                 calibration_store=self._calibration_store)
        replacement._pending_region = region
        replacement._carried_state = carried
        _OPEN_WINDOWS.append(replacement)
        replacement.show()
        if file_path:
            replacement.open_drawing(file_path, devralinan=devir)
        self.close()
        if self in _OPEN_WINDOWS:
            _OPEN_WINDOWS.remove(self)
        # Free the old scene (a whole sheet can be hundreds of MB).
        self.deleteLater()

    def _show_drawing_info(self):
        if not self._file_path:
            return
        type_counts = ", ".join(f"{kind} {count}" for kind, count in self._source_counts.most_common())
        unsupported = ", ".join(f"{kind} {count}" for kind, count in self._unsupported.most_common()) or _t("None recorded")
        metrics = self._load_metrics
        reader_details = ""
        if self._reader_summary:
            reader_details = (
                _tf("\nDWG reader: ACadSharp {0}; status {1}; notices {2}; review required={3}\n", self._reader_summary.get('source_commit', ''), self._reader_summary.get('status', _t('unknown')), self._reader_summary.get('warning_counts', {}), self._reader_summary.get('requires_review', False))
            )
        text = (
            _tf("File: {0}\nDXF version: {1}\n$INSUNITS raw header code: {2!r} (metadata only; no unit inference)\n\nModelspace entities: {3}\nDisplayed geometry instances: {4}\nDisplayed layers: {5}\nLoad: {6} s parse + {7} s scene build\nRSS increase / process peak: {8} / {9} MiB\n\n{10}\nDisplayed types: {11}\n\nNot rendered / unsupported counts: {12}\n\nDisplay limitations: curve tessellation is approximate; text glyphs use local system font metrics; entity linetype/lineweight and some annotative/dynamic block behavior are not fully reproduced. This is a read-only review viewport, not a CAD editor or analysis result.", Path(self._file_path).name, self._dxf_version, self._unit_code, _format_count(metrics.get('modelspace_entities', 0)), _format_count(metrics.get('display_entities', 0)), metrics.get('display_layers', 0), _format_number(metrics.get('parse_seconds', 0)), _format_number(metrics.get('scene_seconds', 0)), _rss_mib(metrics.get('rss_delta_bytes')), _rss_mib(metrics.get('peak_rss_bytes')), reader_details, type_counts, unsupported)
        )
        _message_box(QMessageBox.Icon.Information, self, _t("Drawing information"), text)

    def fit_drawing(self, bounds: QRectF | None = None):
        target = bounds or self._drawing_bounds
        self._fit_view_to_bounds(target, padding_ratio=0.025)

    def _cursor_moved(self, pos: QPointF):
        self.coords_label.setText(_tf("X {0:.3f}   Y {1:.3f}   (raw drawing units)", pos.x(), -pos.y()))

    def _select_at(self, point: QPointF):
        for graphic in self.scene.items(point):
            text_data = graphic.data(0)
            if isinstance(text_data, _TextData):
                self._show_text_properties(dict(text_data))
                return
        transform = self.view.transform()
        tolerance = max(0.5, 8.0 / max(1e-9, abs(transform.m11())))
        hi = bisect.bisect_right(self._record_xmin, point.x() + tolerance)
        lo_right = bisect.bisect_left(self._record_xmax_values, point.x() - tolerance)
        starts = set(range(hi))
        ends = {entry[1] for entry in self._record_xmax[lo_right:]}
        candidate_indexes = starts & ends
        candidates = []
        for index in candidate_indexes:
            rec = self.records[index]
            box = rec.bounds
            if box.right() < point.x() - tolerance or point.y() < box.top() - tolerance or point.y() > box.bottom() + tolerance:
                continue
            distance = _entity_distance(rec.entity, point)
            if distance <= tolerance:
                candidates.append((distance, rec))
        if candidates:
            # Several entities under the pointer (an axis drawn along a column
            # face): among those as near as the nearest, to a quarter of the
            # pick tolerance, the smallest one is the one that was aimed at.
            nearest = min(distance for distance, _rec in candidates)
            close = [rec for distance, rec in candidates if distance <= nearest + 0.25 * tolerance]
            self._show_properties(min(close, key=lambda rec: (rec.bounds.width() ** 2 + rec.bounds.height() ** 2)))

    def _show_text_properties(self, data: dict[str, Any]):
        if self._selected_item is not None:
            self.scene.removeItem(self._selected_item)
            self._selected_item = None
        self.properties.setRowCount(0)
        for key, value in data.items():
            row = self.properties.rowCount()
            self.properties.insertRow(row)
            self.properties.setItem(row, 0, QTableWidgetItem(key.replace("_", " ").title()))
            self.properties.setItem(row, 1, QTableWidgetItem(str(value)))
        self.statusBar().showMessage(_tf("Selected source text · handle {0}", data.get('source_handle', _t('unavailable'))), 8000)

    def _show_properties(self, record: EntityRecord):
        if self._selected_item is not None:
            self.scene.removeItem(self._selected_item)
            self._selected_item = None
        selected = _entity_path(record.entity)
        highlight = QPen(QApplication.palette().color(QApplication.palette().ColorRole.Highlight))
        highlight.setCosmetic(True)
        highlight.setWidth(2)
        self._selected_item = QGraphicsPathItem(selected)
        self._selected_item.setPen(highlight)
        self._selected_item.setBrush(Qt.BrushStyle.NoBrush)
        self._selected_item.setZValue(10)
        self.scene.addItem(self._selected_item)
        self.properties.setRowCount(0)
        values = {
            _t("DXF type"): record.entity_type,
            _t("Source handle"): record.handle or _t("unavailable"),
            _t("Analysis handle"): record.analysis_handle or _t("virtual/no handle"),
            _t("Layer"): record.layer,
            _t("MINSERT placement"): record.placement_id or "—",
            _t("INSERT chain"): " → ".join(record.insert_chain) if record.insert_chain else "modelspace",
            _t("Coordinates"): _tf("bbox {0}, {1} — {2}, {3} raw units", _format_number(record.bounds.left()), _format_number(-record.bounds.bottom()), _format_number(record.bounds.right()), _format_number(-record.bounds.top())),
        }
        try:
            for key, value in record.entity.dxf.all_existing_dxf_attribs().items():
                if key in {"handle", "owner", "layer"}:
                    continue
                values[f"DXF {key}"] = _format_value(value)
        except Exception:
            pass
        for key, value in values.items():
            row = self.properties.rowCount()
            self.properties.insertRow(row)
            self.properties.setItem(row, 0, QTableWidgetItem(key))
            self.properties.setItem(row, 1, QTableWidgetItem(str(value)))
        self.statusBar().showMessage(_tf("Selected {0} · source handle {1}", record.entity_type, record.handle or _t('unavailable')), 8000)

    # ------------------------------------------------------------- comfort
    def _busy_start(self, text: str) -> None:
        """Show elapsed seconds so a long read or analysis never looks frozen."""
        self._busy_text = text
        self._busy_message = text       # the caller shows ``text`` until the first tick
        self._busy_stage = ""
        self._busy_cancel_requested = False
        self._busy_closing_requested = False
        self._busy_started = time.monotonic()
        self._busy_timer.start()

    def _busy_stop(self) -> None:
        self._busy_timer.stop()
        # A progress message has no timeout. Left on screen after its work
        # ended (a read cancelled without a result, a failure reported only in
        # the results table), it would keep the coordinates hidden; a result
        # message already written over it is kept.
        if self._busy_text and self.statusBar().currentMessage() in (self._busy_text, self._busy_message):
            self.statusBar().clearMessage()
        self._busy_text = ""
        self._busy_message = ""
        self._busy_stage = ""
        self._busy_cancel_requested = False
        self._busy_closing_requested = False

    def _analysis_stage(self, key: str) -> None:
        """Name the engine stage in the status bar (unknown keys are ignored)."""
        label = _analysis_stage_label(key)
        if label and self._busy_text:
            self._busy_stage = label
            self._busy_tick()

    def _busy_tick(self) -> None:
        if not self._busy_text:
            self._busy_timer.stop()
            return
        elapsed = int(time.monotonic() - self._busy_started)
        clock = _tf("{0} s", elapsed) if elapsed < 60 else _tf("{0} min {1} s", elapsed // 60, elapsed % 60)
        stage = getattr(self, "_busy_stage", "")
        if self._busy_closing_requested:
            message = (_t("Closing after the current read or analysis reaches a safe cancellation checkpoint…")
                       + f" · {clock}")
        elif self._busy_cancel_requested:
            message = (_t("Cancellation requested; work will stop at the next safe checkpoint and partial results will be discarded")
                       + f" · {clock}")
        elif stage:
            message = _tf("{0} · {1} · {2}", self._busy_text, stage, clock)
        else:
            message = _tf("{0} {1}", self._busy_text, clock)
        self._busy_message = message
        self.statusBar().showMessage(message)

    def _filter_results(self, text: str) -> None:
        needle = (text or "").strip().replace("İ", "i").casefold()
        table = self.results_table
        for row in range(table.rowCount()):
            if not needle:
                table.setRowHidden(row, False)
                continue
            cells = (table.item(row, column) for column in range(table.columnCount()))
            hay = " ".join(item.text() for item in cells if item is not None).replace("İ", "i").casefold()
            table.setRowHidden(row, needle not in hay)

    def _focus_results_filter(self) -> None:
        self.results_dock.show()
        self.results_filter.setFocus()
        self.results_filter.selectAll()

    def _show_help_page(self, title: str, html: str) -> None:
        """A formatted help page (rich text) with a Close button."""
        from PySide6.QtWidgets import QDialogButtonBox, QTextBrowser

        dialog = QDialog(self)
        dialog.setWindowTitle(title)
        dialog.resize(640, 520)
        layout = QVBoxLayout(dialog)
        browser = QTextBrowser(dialog)
        browser.setOpenExternalLinks(False)
        import html as _html

        browser.setHtml(f'<h2 style="margin-bottom:10px;">{_html.escape(title)}</h2>' + html)
        layout.addWidget(browser)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close, dialog)
        buttons.button(QDialogButtonBox.StandardButton.Close).setText(_t("Close"))
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        self._help_dialog = dialog
        dialog.show()

    def _show_quick_start(self) -> None:
        labels = (_t("1 · Select region"), _t("2 · Analyze region"), _t("Whole drawing = one plan"),
                  _t("Recent files"), _t("Export element list (CSV)…"), _t("Export analysis DXF…"),
                  _t("Summary"))
        self._show_help_page(_t("Quick start"), _quick_start_html(_t(
            "1. Open a DXF or DWG (Ctrl+O, Recent files, or drag it onto the window). The source is never changed.\n"
            # Beta 3 supports single-plan files first, so the single-plan action leads (audit #21).
            "2. A file with a single plan can use Whole drawing = one plan. If the sheet holds several floor plans, "
            "pick one in the Plan list; otherwise use 1 · Select region and drag a rectangle around one floor plan.\n"
            "3. Press 2 · Analyze region. If the unit is unclear (e.g. a 1/50 sheet drawn in paper metres), the program "
            "offers the scale it reads from the column labels; accept it only if it matches the title block.\n"
            "4. Read the Summary row first. Double-click a result row to zoom to it; Ctrl+F searches the results.\n"
            "5. File → Export element list (CSV) gives a spreadsheet; Export analysis DXF gives the marked drawing.\n\n"
            "Every class is a candidate found from geometry and labels; an engineer checks it before use.")
            # European label and layer names are read only under EN 1998-1; the
            # IT/ES/SV sample plans showed 0 paired beams under the default (language audit #1).
            + "\n" + _t("European drawings (also the sample plans demo_IT, demo_ES and demo_SV): choose Analysis → "
                        "Design code → EN 1998-1 before analysing; European beam labels and wall layer names are "
                        "recognised only under that profile."), labels,
            menus=(_t("File"), _t("Analysis"), _t("Design code"))))

    def _show_user_guide(self) -> None:
        """The full user guide in the interface language (English if missing)."""
        from PySide6.QtWidgets import QDialogButtonBox, QTextBrowser

        dialog = QDialog(self)
        dialog.setWindowTitle(_t("User guide"))
        dialog.resize(860, 760)
        layout = QVBoxLayout(dialog)
        browser = QTextBrowser(dialog)
        browser.setOpenExternalLinks(False)
        browser.setMarkdown(kullanim_kilavuzu(arayuz_dili.DIL))
        layout.addWidget(browser)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close, dialog)
        buttons.button(QDialogButtonBox.StandardButton.Close).setText(_t("Close"))
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        self._guide_dialog = dialog
        dialog.show()

    def _show_shortcuts(self) -> None:
        self._show_help_page(_t("Keyboard and mouse"), _shortcuts_html(_t(
            "Ctrl+O  open drawing\nF  fit drawing\n+ / −  zoom\nMouse wheel  zoom at the pointer\n"
            "Middle button drag  pan\nEsc  cancel the current interaction\nCtrl+F  search results\n"
            "Double-click a result  zoom to the element\nF3 / Shift+F3  next / previous uncertain item\nCtrl+1 / Ctrl+2 / Ctrl+0  mark the result correct / wrong, clear the mark\nF1  user guide\nCtrl+Q  quit")))

    def _restore_window_state(self) -> None:
        try:
            settings = arayuz_dili.ayarlar()
            geometry = settings.value("arayuz/pencere_geometrisi")
            state = settings.value("arayuz/pencere_durumu")
            if geometry is not None:
                self.restoreGeometry(geometry)
            if state is not None:
                self.restoreState(state)
        except Exception:  # noqa: BLE001 - a layout preference must never stop start-up
            pass
        self._keep_window_on_screen()

    def _keep_window_on_screen(self) -> None:
        screens = QApplication.screens()
        if not screens:
            return
        frame = self.frameGeometry()
        best = max(screens, key=lambda screen: (frame & screen.availableGeometry()).width()
                   * (frame & screen.availableGeometry()).height())
        bounds = best.availableGeometry()
        if bounds.contains(frame):
            return
        width = min(max(320, self.width()), bounds.width())
        height = min(max(240, self.height()), bounds.height())
        self.resize(width, height)
        x = min(max(frame.left(), bounds.left()), bounds.right() - width + 1)
        y = min(max(frame.top(), bounds.top()), bounds.bottom() - height + 1)
        self.move(x, y)

    def _save_window_state(self) -> None:
        try:
            settings = arayuz_dili.ayarlar()
            # The automatic small-window arrangement is not a user preference.
            self._undo_compact_docks()
            settings.setValue("arayuz/pencere_geometrisi", self.saveGeometry())
            settings.setValue("arayuz/pencere_durumu", self.saveState())
        except Exception:  # noqa: BLE001
            return

    def closeEvent(self, event):
        if self._calibration_dialog is not None:
            self._calibration_dialog.reject()
        loader_running = self._load_worker is not None and self._load_worker.isRunning()
        analysis_running = self._analysis_worker is not None and self._analysis_worker.isRunning()
        if loader_running or analysis_running:
            self._close_pending = True
            self._busy_closing_requested = True
            if loader_running:
                self._load_worker.request_cancel()
            if analysis_running:
                self._analysis_worker.request_cancel()
            self.statusBar().showMessage(
                _t("Closing after the current read or analysis reaches a safe cancellation checkpoint…"), 0
            )
            event.ignore()
            return
        if self._load_worker is not None:
            self._load_worker.release_output()
            self._load_worker.deleteLater()
            self._load_worker = None
        if self._analysis_worker is not None:
            self._analysis_worker.release_output()
            self._analysis_worker.deleteLater()
            self._analysis_worker = None
        self._clear_analysis_output()
        carried, self._carried_state = getattr(self, "_carried_state", None), None
        if carried and carried.get("output_owner") is not None:
            carried["output_owner"].cleanup()      # handed over, never shown
        if self._reader_tempdir is not None:
            self._reader_tempdir.cleanup()
            self._reader_tempdir = None
        self._save_window_state()
        event.accept()


def _install_qt_translation(language: str) -> bool:
    """Load Qt's own strings (standard buttons, file dialogs) for a language.

    Without it OK / Cancel / Yes / No / Close and the Qt file dialog stay
    English whatever the interface language. PySide6 ships qtbase_<lang>.qm.
    """
    global _QT_TRANSLATOR
    from PySide6.QtCore import QLibraryInfo, QTranslator

    app = QApplication.instance()
    if app is None:
        return False
    if _QT_TRANSLATOR is not None:
        app.removeTranslator(_QT_TRANSLATOR)
        _QT_TRANSLATOR = None
    translator = QTranslator(app)
    folder = QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)
    if not translator.load(f"qtbase_{language}", folder):
        return False
    app.installTranslator(translator)
    _QT_TRANSLATOR = translator
    return True


_THEME_KEY = "arayuz/tema"
_FIRST_RUN_KEY = "arayuz/ilk_kullanim_gosterildi"


def _saved_theme() -> str:
    try:
        value = str(arayuz_dili.ayarlar().value(_THEME_KEY, "system") or "system")
    except Exception:  # noqa: BLE001 - a preference failure must not stop the window
        return "system"
    return value if value in ("system", "light", "dark") else "system"


def _apply_theme(code: str) -> bool:
    """Window colour scheme: follow the system, light or dark (Qt 6.8+)."""
    app = QApplication.instance()
    if app is None:
        return False
    scheme = {"system": Qt.ColorScheme.Unknown, "light": Qt.ColorScheme.Light,
              "dark": Qt.ColorScheme.Dark}.get(code, Qt.ColorScheme.Unknown)
    try:
        app.styleHints().setColorScheme(scheme)
    except AttributeError:  # older Qt: the system scheme stays
        return False
    return True


def _choose_theme(code: str) -> None:
    try:
        arayuz_dili.ayarlar().setValue(_THEME_KEY, code)
    except Exception:  # noqa: BLE001
        pass
    _apply_theme(code)


def _first_run_pending() -> bool:
    try:
        settings = arayuz_dili.ayarlar()
        if str(settings.value(_FIRST_RUN_KEY, "")) == "1":
            return False
        settings.setValue(_FIRST_RUN_KEY, "1")
    except Exception:  # noqa: BLE001
        return False
    return True


def main(argv: list[str] | None = None, *, startup=None) -> int:
    parser = argparse.ArgumentParser(description=_t("Read-only desktop DXF viewer prototype"))
    parser.add_argument("file", nargs="?", help=_t("DXF file to open"))
    parser.add_argument("--window", nargs=4, type=float, metavar=("XMIN", "YMIN", "XMAX", "YMAX"),
                        help=_t("Initial raw-coordinate view window"))
    parser.add_argument("--dil", choices=arayuz_dili.DILLER,
                        help=_t("Interface language for this run (tr, en, de, fr, it, es or sv); read at start-up"))
    args = parser.parse_args(argv)
    if startup is None:
        from gui.grafik_oturumu import baslangic_izinli_mi
        if not baslangic_izinli_mi():
            return 2
    from gui.marka import AcilisEkrani, kimligi_kur
    app = startup[0] if startup else QApplication.instance() or QApplication(sys.argv[:1])
    kimligi_kur(app)
    splash = startup[1] if startup else AcilisEkrani()
    if not startup:
        splash.show()
    splash.asama(_t("Restoring preferences…"))
    hata_gunlugu.kur()
    _install_qt_translation(arayuz_dili.DIL)
    _apply_theme(_saved_theme())
    splash.asama(_t("Preparing workspace…"))
    window = MainWindow(args.file, tuple(args.window) if args.window else None)
    window.show()
    # Close immediately when the actual main window is ready. Drawing loading
    # continues through the existing in-window indicator and cancel control.
    splash.finish(window)
    # First start: show the quick start once (Help menu keeps it afterwards).
    if not args.file and _first_run_pending():
        QTimer.singleShot(400, window._show_quick_start)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
