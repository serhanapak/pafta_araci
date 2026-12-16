"""Formatting helpers, friendly names of engine codes and help-page HTML.

Split out of gui/app.py; gui.app re-exports these names.
"""

from __future__ import annotations

# Shared import header of the GUI modules.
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
from pafta.olcu_ipucu import exploded_dimension_evidence
from PySide6.QtCore import QEvent, QPoint, QPointF, QRect, QRectF, QSize, Qt, QThread, QTimer, Signal, QStandardPaths
from PySide6.QtGui import QAction, QActionGroup, QBrush, QColor, QFont, QIcon, QInputDevice, QPainter, QPainterPath, QPen, QPixmap, QTransform
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QCheckBox,
    QDialog,
    QDialogButtonBox,
    QDockWidget,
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
    QVBoxLayout,
    QHBoxLayout,
    QWidget,
    QStatusBar,
    QStyle,
    QStyledItemDelegate,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QToolBar,
    QTreeWidget,
    QTreeWidgetItem,
)



from gui.gorunum import EntityRecord, _entity_path


def _path_distance(points: tuple[QPointF, ...], point: QPointF) -> float:
    if len(points) < 2:
        return float("inf")
    best = float("inf")
    for a, b in zip(points, points[1:]):
        dx, dy = b.x() - a.x(), b.y() - a.y()
        denom = dx * dx + dy * dy
        t = 0.0 if denom <= 1e-18 else max(0.0, min(1.0, ((point.x() - a.x()) * dx + (point.y() - a.y()) * dy) / denom))
        px, py = a.x() + t * dx, a.y() + t * dy
        best = min(best, math.hypot(point.x() - px, point.y() - py))
    return best


def _analysis_color(category: str) -> QColor:
    colors_by_category = {
        "columns": "#36c5d8",
        "beams": "#72d572",
        "walls": "#e28cff",
        "walls_uncertain": "#e28cff",
        "source_axes": "#b9c4d6",  # neutral: a reference line, apart from the cyan columns
        "estimated_axes": "#f2e36b",  # yellow and dash-dot, apart from the orange dashed uncertain elements
        "low_evidence_axes": "#b4a27b",
        "uncertain": "#ff9d42",
    }
    return QColor(colors_by_category.get(category, "#ff9d42"))


def _analysis_control_key(category: str) -> str:
    if category in {"vertical_uncertain", "uncertain"}:
        return "uncertain"
    if category == "low_evidence_axes":
        return "low_evidence_axes"
    if category == "walls_uncertain":
        return "walls"
    return category


def _valid_points(value: Any, minimum: int = 2) -> bool:
    try:
        return len(value) >= minimum and all(
            len(point) >= 2 and math.isfinite(float(point[0])) and math.isfinite(float(point[1]))
            for point in value
        )
    except (TypeError, ValueError, IndexError):
        return False


def _valid_line_geometry(value: Any) -> bool:
    return _valid_points(value, minimum=2) and len(value) == 2


def _line_path(value: Any) -> QPainterPath:
    path = QPainterPath()
    if _valid_line_geometry(value):
        (x1, y1), (x2, y2) = value
        path.moveTo(float(x1), -float(y1))
        path.lineTo(float(x2), -float(y2))
    return path


def _polygon_path(value: Any) -> QPainterPath:
    path = QPainterPath()
    if not _valid_points(value, minimum=3):
        return path
    path.moveTo(float(value[0][0]), -float(value[0][1]))
    for point in value[1:]:
        path.lineTo(float(point[0]), -float(point[1]))
    path.closeSubpath()
    return path


def _axis_path(value: Any, display_region: Any = None) -> QPainterPath | None:
    try:
        direction = str(value.get("yon", "")).upper()
        coordinate = float(value["koordinat"])
        if "baslangic" in value and "bitis" in value:
            start, end = float(value["baslangic"]), float(value["bitis"])
        elif display_region is not None and len(display_region) == 4:
            # Estimated axes expose only a coordinate. Draw the estimate clipped
            # to the selected region and label that extent as display-only.
            xmin, ymin, xmax, ymax = (float(item) for item in display_region)
            start, end = (ymin, ymax) if direction == "D" else (xmin, xmax)
        else:
            return None
        if not all(math.isfinite(number) for number in (coordinate, start, end)) or end <= start:
            return None
        if direction == "D":
            return _line_path(((coordinate, start), (coordinate, end)))
        if direction == "Y":
            return _line_path(((start, coordinate), (end, coordinate)))
    except (KeyError, TypeError, ValueError):
        return None
    return None


def _candidate_axis_path(candidate: dict) -> QPainterPath | None:
    geometry = candidate.get("geometri")
    if _valid_line_geometry(geometry):
        return _line_path(geometry)
    if {"yon", "koordinat", "baslangic", "bitis"} <= set(candidate):
        return _axis_path(candidate)
    return None


def _format_number(value: Any, precision: int = 3) -> str:
    """A number as the interface language writes it, without a thousands separator.

    "400.000" (English digit grouping and three decimals) reads as four hundred thousand
    in Turkish and most European languages: a dimension misread by a factor of 1000
    (Beta 3 language audit). Trailing zeros are dropped and the decimal mark follows the
    language, as in the CSV export (gui/tablo.py): 400, 232,6 (tr) or 232.6 (en).
    """
    try:
        number = float(value)
    except (TypeError, ValueError):
        return _t("unavailable")
    if not math.isfinite(number):
        return _t("unavailable")
    text = f"{number:.{precision}f}"
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    if text in ("-0", ""):
        text = "0"
    return text if arayuz_dili.DIL == "en" else text.replace(".", ",")


def _format_count(value: Any) -> str:
    """A whole count with digit groups the interface language reads correctly.

    "{:,}" wrote "9,990" in every language; a Turkish or continental European reader
    takes that for nine point nine nine (Beta 3 language check). English keeps the comma;
    the other languages group with a no-break space (ISO 80000-1), which no language
    reads as a decimal mark.
    """
    try:
        number = int(value)
    except (TypeError, ValueError):
        return str(value)
    text = f"{number:,}"
    return text if arayuz_dili.DIL == "en" else text.replace(",", "\u00a0")


def _number_separator() -> str:
    """Between numbers in a list: "; " where the decimal mark is a comma ("232,6; -228,2")."""
    return ", " if arayuz_dili.DIL == "en" else "; "


def _source_contexts(handles: Any, source_records: dict[str, list[EntityRecord]]) -> list[dict[str, Any]]:
    contexts = []
    for handle in handles or []:
        records = source_records.get(str(handle), ())
        if not records:
            contexts.append({"source_handle": str(handle), "display_context": "unresolved"})
            continue
        for record in records:
            contexts.append({"source_handle": record.handle,
                             "analysis_handle": record.analysis_handle or "",
                             "layer": record.layer,
                             "parent_insert_chain": record.insert_chain,
                             "placement_id": record.placement_id or "",
                             "source_display_bounds_wcs": (record.bounds.left(), -record.bounds.bottom(),
                                                            record.bounds.right(), -record.bounds.top())})
    return contexts


def _header_unit(code: Any) -> str:
    try:
        return {0: _t("unitless"), 1: _t("inches"), 2: _t("feet"), 3: _t("miles"), 4: "mm",
                5: "cm", 6: "m", 7: "km"}.get(int(code), _t("unsupported code"))
    except (TypeError, ValueError):
        return _t("unset")


def _format_line(value: Any) -> str:
    if not _valid_line_geometry(value):
        return _t("unavailable")
    return (_tf("({0}, {1}) → ({2}, {3}) raw units", _format_number(value[0][0]), _format_number(value[0][1]), _format_number(value[1][0]), _format_number(value[1][1])))


def _format_dimensions(value: Any) -> str:
    if not isinstance(value, (tuple, list)) or len(value) != 2:
        return _t("unavailable")
    return f"{_format_number(value[0])} × {_format_number(value[1])}"


_EMPTY_PROPERTY = "—"


def _format_property(value: Any, *, codes: bool = True) -> str:
    """A property value as an engineer reads it, never a Python literal.

    None and empty containers show "—" and booleans a translated Yes/No, at
    every level. With ``codes`` a top-level value that is exactly a known
    engine status code shows its translated name (language audit #4).
    Nested values are never translated: their keys are raw report keys and
    they hold drawing data (a layer named "KOLON" is a layer name, not the
    class "Column candidate"). Unknown codes stay as they are; the raw codes
    are in the analysis report and the CSV.
    """
    if value is None:
        return _EMPTY_PROPERTY
    if isinstance(value, bool):
        return _t("Yes") if value else _t("No")
    if isinstance(value, (dict, tuple, list)) and not value:
        return _EMPTY_PROPERTY
    if isinstance(value, str):
        if not value.strip():
            return _EMPTY_PROPERTY
        if codes:
            known = _known_code_name(value.strip())
            if known is not None:
                return known
        return value
    if isinstance(value, dict):
        return "; ".join(f"{key}: {_format_property(item, codes=False)}" for key, item in value.items())
    if isinstance(value, (tuple, list)):
        return "[" + _number_separator().join(_format_property(item, codes=False) for item in value) + "]"
    if hasattr(value, "tolist"):
        try:
            return _format_property(value.tolist(), codes=codes)
        except (ValueError, TypeError):
            pass
    if isinstance(value, float):
        return _format_number(value, 6)
    try:
        if hasattr(value, "item"):
            return _format_property(value.item(), codes=codes)
    except (ValueError, TypeError):
        pass
    return str(value)


def _known_code_name(code: str) -> str | None:
    """Translated name of a known engine code; None for anything else."""
    friendly = _FRIENDLY_CACHE.get(arayuz_dili.DIL)
    if friendly is None:
        friendly = _FRIENDLY_CACHE[arayuz_dili.DIL] = _friendly_codes()
    return friendly.get(code)


# Unit-status words that make the unit label a warning, in every interface
# and engine language (gui/dil.py, gui/dil_de.py, pafta/dil_en.py). Matched
# against casefolded text.
# The engine's sentence that names a scale conflict only to deny it (pafta/kat.py,
# "Ölçek çelişkisi saptanmadı; ..."), in every engine language. Its words must not
# colour a clean result: "conflict" (EN) and "conflicto" (ES) did (Beta 3 language
# audit). Casefolded like the text it is removed from ("ß" folds to "ss").
_NO_CONFLICT_PHRASES = tuple(phrase.casefold() for phrase in (
    "ölçek çelişkisi saptanmadı", "no scale conflict detected", "kein maßstabskonflikt erkannt",
    "aucun conflit d'échelle détecté", "nessun conflitto di scala rilevato",
    "no se detectó ningún conflicto de escala", "ingen skalkonflikt upptäcktes"))
_CONFLICT_TOKENS = ("conflict", "celiskili", "çelişiyor", "uyuşmuyor", "widerspr")
_AMBIGUOUS_TOKENS = ("ambiguous", "birim belirsiz", "einheit unklar")
_UNVERIFIED_TOKENS = ("not analyzed", "unverified", "analiz edilmedi", "birim doğrulanmadı",
                      "nicht analysiert", "einheit ungeprüft")
_UNIT_WARNING_TOKENS = ("conflict", "ambiguous", "celiskili", "unverified", "unresolved",
                        "çelişiyor", "uyuşmuyor", "birim belirsiz", "birim doğrulanmadı", "çözülmedi",
                        "widerspr", "einheit unklar", "ungeprüft", "ungeklärt")


def _unit_text_folded(text: str) -> str:
    """Casefolded unit text without the engine's no-conflict sentence, for the word tests."""
    # Turkish capitals: "İ".casefold() is "i" + combining dot, so fold it first.
    folded = text.replace("İ", "i").casefold()
    for negated in _NO_CONFLICT_PHRASES:
        folded = folded.replace(negated, "")
    return folded


# Unit-status codes shown as a warning, in any interface language (the
# codes are language-independent; these are the ones the English wording
# already marked).
_UNIT_WARNING_CODES = frozenset({
    "BIRIM_SECIM_BASLIK_CELISKISI", "BIRIM_SECIM_GEO_KANITI_CELISKILI",
    "KULLANICI_SECIMI_BASLIK_CELISKILI", "KULLANICI_SECIMI_BASLIK_VE_GEOMETRI_CELISKILI",
})


# Built per interface language: a module-level dict would keep the language
# that was active at import after the user switches language.
_FRIENDLY_CACHE: dict[str, dict[str, str]] = {}


def _friendly_codes():
    return {
        "KOLON": _t("Column candidate"),
        "PERDE_ADAYI": _t("Wall-type candidate"),
        "KAYNAK_PAFTA_ADAYI": _t("Source drawing semantic candidate"),
        "SINIRDA_BELIRSIZ": _t("Boundary review required"),
        "BELIRSIZ": _t("Uncertain"),
        "KESIN": _t("Exact geometry measurement"),
        "YAKLASIK": _t("Approximate geometry measurement"),
        "GEOMETRIK_CIFT": _t("Paired line geometry"),
        "KAYNAKTA_ESLESTI": _t("Source drawing label matched"),
        "YAZIM_HASSASIYETINDE_BELIRSIZ": _t("Section note within notation precision; unresolved"),
        "KONTROL_EDILEMEDI": _t("Not checked"),
        "DOGRULANDI": _t("Source relation resolved"),
        "YAKINLIK_ADAYI": _t("Proximity candidate only"),
        "EGLI_LINE_DESTEKLENMIYOR": _t("Inclined line not supported"),
        "AKS_EGIK_GEOMETRI_DESTEKLENMIYOR": _t("Inclined axis geometry not supported"),
        "AKS_BALON_BAGLANTILI_PARCA_BELIRSIZ": _t("Axis piece joined to a bubble; unresolved"),
        "BIRIM_BASLIK_DESTEKLENMIYOR": _t("Header unit not supported"),
        "AKS_ETIKETI_BELIRSIZ": _t("Axis label not matched"),
        "KATMAN_TANIMSIZ": _t("Layers not recognised automatically"),
        "TEK_PLAN_TUM_CIZIM_BOLGESI": _t("Whole drawing analysed as one plan"),
        "KIRIS_PERDE_AYIRT_EDILEMEDI": _t("Beam or wall: not distinguishable"),
        "KULLANICI_KALIBRASYONU": _t("User calibration"),
        "KALIBRASYON_COKLU_REFERANS_TUTARLI": _t("Calibration: several consistent references"),
        "KALIBRASYON_TEK_REFERANS": _t("Calibration: single reference"),
        "D": _t("Vertical"),
        "Y": _t("Horizontal"),
        "BILGI": _t("Information"),
        # Lower-case report values shown in the results table.
        "kaynak": _t("source drawing axes"),
        "tahmin": _t("estimated from column centres"),
        "tam_icerme": _t("Whole element inside the region"),
        "KOSULLU_ON_TARAMA": _t("Conditional pre-screen"),
        "DEGERLENDIRILEMEDI": _t("Not assessed"),
        "HAM_CAD_BIRIMI": _t("raw CAD units"),
        "TEK_REFERANS": _t("single reference"),
        "COKLU_REFERANS_TUTARLI": _t("several consistent references"),
        "tum_pafta_tasiyici_blok_duzlestirme": _t("Whole sheet; carrier blocks flattened"),
        "UYARI": _t("Warning"),
        "HATA": _t("Error"),
        "DIKEY_ELEMAN_SINIFI_BELIRSIZ": _t("Vertical-element class requires review"),
        "DIKEY_KONTUR_TEKRARI": _t("Same vertical outline drawn more than once"),
        "DIKEY_KONTUR_ORTUSUYOR": _t("Vertical outlines overlap in plan"),
        "DIKEY_SAYIM_ARALIGI": _t("Vertical-element count is an interval"),
        "DIKEY_ORTUSME_OLCULEMEDI": _t("Overlap of vertical outlines not decidable"),
        "DIKEY_KUMELER_AYRIK": _t("Vertical elements form separate groups"),
        "DIKEY_KUME_OLCEKLI_KOPYA": _t("Group is a scaled copy of another"),
        "DIKEY_KUME_DUZEN_TEKRARI": _t("Same element layout repeated"),
        "DIKEY_KUME_AYRIMI_BELIRSIZ": _t("Group separation on the threshold"),
        "KESIT_ETIKETI_UYUSMUYOR": _t("Section label differs from drawn section"),
        "KESIT_ETIKETI_DOGRULANAMADI": _t("Section labels could not be related to detected elements"),
        "KESIT_ETIKETLERI_ORTAK_CARPAN": _t("Section labels differ by a common factor"),
        "KAYNAK_HANDLE_BELIRSIZ": _t("Source handle unresolved"),
        "BIRIM_SECIM_BASLIK_CELISKISI": _t("Selected unit conflicts with drawing header"),
        "BIRIM_SECIM_GEO_CELISKISI": _t("Selected unit differs from geometric hypothesis"),
        "BIRIM_KANITI_YETERSIZ": _t("Insufficient geometric evidence for selected unit"),
        "BIRIM_SECIM_GEO_KANITI_CELISKILI": _t("Geometric unit evidence is conflicting"),
        "BIRIM_BASLIK_UYUSMUYOR": _t("Drawing header and geometry disagree on units"),
        "BIRIM_OLCEK_UYARISI": _t("Drawing scale requires unit review"),
        "BOLGE_DISLANAN": _t("Some geometry was excluded by region policy"),
        "KULLANICI_SECIMI": _t("User-selected unit"),
        "OTOMATIK_GEOMETRI": _t("Automatic geometry-based selection"),
        "KULLANICI_SECIMI_BASLIK_CELISKILI": _t("User-selected unit conflicts with header"),
        "KULLANICI_SECIMI_BASLIK_VE_GEOMETRI_CELISKILI": _t("User-selected unit conflicts with header and geometry hypothesis"),
        "KULLANICI_SECIMI_BASLIK_UYUMLU": _t("User-selected unit agrees with header"),
        "KULLANICI_SECIMI_BASLIK_BELIRSIZ": _t("User-selected unit; header unit unknown"),
        "OTOMATIK_GEOMETRI_BASLIK_UYUMLU": _t("Automatic geometry choice; header recognized"),
        "OTOMATIK_GEOMETRI_BASLIK_YOK": _t("Automatic geometry choice; header unavailable"),
        "DIKDORTGEN": _t("Rectangular contour"),
        "OTOMATIK": _t("Automatic"),
        "KOSULLU_OLCEK_HIPOTEZI": _t("Conditional scale hypothesis"),
        "DOGRULANMAMIS_OLCEK": _t("Unverified scale"),
        "GEOMETRI_KESIN": _t("Exact geometry"),
        "L": _t("L-shaped contour"),
        "U": _t("U-shaped contour"),
        "T": _t("T-shaped contour"),
    }


# A keyboard key as printed in the shortcut list: optional modifiers, then a
# letter, a digit, a function key, Esc (FR Échap) or a zoom sign. Mouse actions are not keys.
_KEYCAP = re.compile(r"(?:(?:Ctrl|Strg|Shift|Alt|Cmd)\+)*(?:[A-Z0-9]|F\d{1,2}|Esc|Échap|[+\-−])")


def _shortcuts_html(text: str) -> str:
    """Two-column table from 'KEY  action' lines (two spaces separate them)."""
    import html as _html

    rows = []
    for line in text.splitlines():
        key, _sep, action = line.partition("  ")
        key, action = key.strip(), action.strip()
        # Turkish dotted i capitalises to İ, not I ("imleçte" -> "İmleçte").
        first = "İ" if action[:1] == "i" and arayuz_dili.DIL == "tr" else action[:1].upper()
        action = first + action[1:]
        parts = key.split(" / ")
        if all(_KEYCAP.fullmatch(part) for part in parts):
            key_html = " / ".join(
                '<span style="font-family:Menlo,Consolas,monospace; font-weight:600; '
                f'background:rgba(127,127,127,0.18);">&nbsp;{_html.escape(part)}&nbsp;</span>'
                for part in parts)
        else:
            key_html = f"<i>{_html.escape(key)}</i>"
        rows.append(f'<tr><td style="padding:6px 22px 6px 4px;">{key_html}</td>'
                    f'<td style="padding:6px 4px;">{_html.escape(action)}</td></tr>')
    return '<table cellspacing="0" cellpadding="0">' + "".join(rows) + "</table>"


def _quick_start_html(text: str, labels: tuple[str, ...], menus: tuple[str, ...] = ()) -> str:
    """Numbered steps and a separate note, with interface names in bold.

    A menu name is bold only where it opens a menu path ("File → …"): the
    German menu "Datei" is also the ordinary word for a file ("DWG-Datei"),
    which must stay plain (language audit #13).
    """
    import html as _html

    names = {label.rstrip("…").strip() for label in labels if label.strip()}
    menu_names = {menu.strip() for menu in menus if menu.strip()}

    def emphasise(part: str) -> str:
        result = _html.escape(part)
        for name in sorted(names, key=len, reverse=True):
            escaped = _html.escape(name)
            pattern = r"(?<![\w>])" + re.escape(escaped) + r"(?![\w<])"
            result = re.sub(pattern, lambda m: f"<b>{m.group(0)}</b>", result)
        for name in sorted(menu_names, key=len, reverse=True):
            pattern = r"(?<![\w>])" + re.escape(_html.escape(name)) + r"(?=\s*→)"
            result = re.sub(pattern, lambda m: f"<b>{m.group(0)}</b>", result)
        return result

    steps, notes = [], []
    for paragraph in text.split("\n"):
        paragraph = paragraph.strip()
        if not paragraph:
            continue
        match = re.match(r"\d+\.\s+(.*)", paragraph)
        if match:
            steps.append(f'<li style="margin-bottom:8px;">{emphasise(match.group(1))}</li>')
        else:
            notes.append(emphasise(paragraph))
    page = "<ol>" + "".join(steps) + "</ol>"
    if notes:
        page += ('<table width="100%" cellpadding="8" style="margin-top:12px;"><tr>'
                 '<td style="background:rgba(127,127,127,0.14);">' + "<br>".join(notes) + "</td></tr></table>")
    return page


def _analysis_stage_label(key: str) -> str:
    """Interface name of an engine progress stage ('' for an unknown key)."""
    labels = {
        "okuma": _t("reading the drawing"),
        "kolon": _t("columns"),
        "perde": _t("walls"),
        "kiris": _t("beams"),
        "dikey": _t("classifying columns and walls"),
        "aks": _t("axes"),
        "kayit": _t("writing the result"),
    }
    return labels.get(str(key), "")


def kullanim_kilavuzu(dil: str) -> str:
    """Markdown text of the user guide for one interface language."""
    klasor = Path(__file__).resolve().parent / "kilavuz"
    for kod in (dil, "en"):
        yol = klasor / f"kilavuz_{kod}.md"
        if yol.is_file():
            return yol.read_text(encoding="utf-8")
    return ""


def _friendly_code(value: Any) -> str:
    code = str(value or "")
    friendly = _FRIENDLY_CACHE.get(arayuz_dili.DIL)
    if friendly is None:
        friendly = _FRIENDLY_CACHE[arayuz_dili.DIL] = _friendly_codes()
    if code in friendly:
        return friendly[code]
    if code.isupper() and "_" in code:
        return code.replace("_", " ").capitalize()
    return code


def _friendly_finding(finding: Any) -> str:
    code = str(getattr(finding, "kod", ""))
    known = {
        "BIRIM_SECIM_BASLIK_CELISKISI": _t("The selected analysis unit conflicts with the DXF header. The selected unit was retained; physical units remain unverified."),
        "BIRIM_SECIM_GEO_CELISKISI": _t("The selected unit differs from the geometry-based hypothesis. No automatic unit override was applied."),
        "BIRIM_KANITI_YETERSIZ": _t("There is not enough independent geometry to validate the selected unit. Physical dimensions remain unverified."),
        "BIRIM_SECIM_GEO_KANITI_CELISKILI": _t("Source geometry supports conflicting standard unit hypotheses. The selected unit remains an analysis assumption, not a verified physical scale."),
        "BIRIM_BASLIK_UYUSMUYOR": _t("The header and geometry-based unit hypothesis disagree. Physical units remain unresolved."),
        "DIKEY_ELEMAN_SINIFI_BELIRSIZ": _t("This vertical geometry is an analysis candidate; its physical structural type is unresolved."),
        "KAYNAK_HANDLE_BELIRSIZ": _t("The original source entity could not be resolved with sufficient confidence."),
    }
    if code in known:
        return known[code]
    # The engine's own message is in the interface language (pafta/dil_*.py); a code
    # without a friendly sentence shows it instead of the code (Beta 3 language audit).
    mesaj = str(getattr(finding, "mesaj", "") or "").strip()
    if mesaj:
        return mesaj
    return _friendly_code(code) + _t(": review the original source geometry and the technical details panel.")


def _entity_distance(entity: Any, point: QPointF) -> float:
    try:
        path = _entity_path(entity)
        polygons = path.toSubpathPolygons()
        return min((_path_distance(tuple(poly), point) for poly in polygons if len(poly) > 1), default=float("inf"))
    except Exception:
        return float("inf")


def _format_value(value: Any) -> str:
    if hasattr(value, "x") and hasattr(value, "y"):
        ayrac = _number_separator()
        return f"({_format_number(value.x)}{ayrac}{_format_number(value.y)}{ayrac}{_format_number(getattr(value, 'z', 0))})"
    if isinstance(value, (tuple, list)):
        return ", ".join(_format_value(x) for x in value)
    if isinstance(value, float):
        return _format_number(value)
    return str(value)


_QT_TRANSLATOR = None


