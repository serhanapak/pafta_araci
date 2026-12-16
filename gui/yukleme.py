"""Drawing loading: verified source snapshot, display collection, load worker.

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
from collections.abc import Mapping
from contextlib import contextmanager
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any, NamedTuple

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
from pafta.yazitipi import tembel_yazitipi_yukle

tembel_yazitipi_yukle()   # plan regions measure text in the load worker (pafta.yazitipi)
from gui import donanim
from gui.calibration import CalibrationStore, block_dimension_count, dimension_suggestions, source_sha256
from gui.kaynak_surumu import DevirPaketi, KaynakDegisti, KaynakSurumu, dogrulanmis_ozet, yeni_nesil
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



from gui.gorunum import EntityRecord, _entity_color_spec, _entity_path, _finite_bbox, _rss_bytes


class YuklemeSonucu(NamedTuple):
    """What a loader hands to the window (fields by name; a tuple for older callers)."""

    file_path: str
    doc: Any
    owner: Any                          # temporary files of the document (snapshot, DWG output)
    reader_summary: Any
    start: float
    rss_before: Any
    source_digest: str
    snapshot_path: str
    plans: Any = ()
    # The source version the worker verified last: digest, the fingerprint
    # taken around that hash, the load generation (gui.kaynak_surumu).
    kaynak: KaynakSurumu | None = None
    # True when the document was handed over by another window (language
    # change) and verified again; False for a fresh read from disk.
    devir: bool = False
    display: Any = None                 # view geometry; None = build on the GUI thread


class _TemporaryOwnerBundle:
    """Own a verified source snapshot and any temporary DWG conversion output."""

    def __init__(self, *owners):
        self._owners = [owner for owner in owners if owner is not None]

    def cleanup(self):
        owners, self._owners = self._owners, []
        for owner in reversed(owners):
            owner.cleanup()


def _find_plan_regions(doc) -> list:
    """Titled floor plans in a multi-drawing file; a suggestion list only."""
    try:
        from pafta.katman import katman_tani
        from pafta.plan_bolge import plan_bolgelerini_bul
        columns = katman_tani(doc, None).katmanlar.get("KOLON") or []
        return [p for p in plan_bolgelerini_bul(doc, columns) if p.tur == "PLAN"]
    except Exception:  # noqa: BLE001 - a hint must never block opening a drawing
        return []


_GC_PAUSE_LOCK = threading.Lock()
_GC_PAUSE_STATE = {"depth": 0, "restore": False}


@contextmanager
def _gc_paused():
    """Pause the cyclic garbage collector while a drawing is loaded.

    Parsing builds millions of long-lived objects and each full collection
    rescans all of them (G02: +1.7 s of 7.5 s, as 0.3-0.6 s stalls of the
    whole process, the window included). The load leaves little cyclic
    garbage (~80k objects, collected in 0.5 s afterwards); peak memory was
    unchanged. Nesting-safe; the collector's prior state is restored when
    the outermost pause ends, also on errors.
    """
    with _GC_PAUSE_LOCK:
        if _GC_PAUSE_STATE["depth"] == 0:
            _GC_PAUSE_STATE["restore"] = gc.isenabled()
            gc.disable()
        _GC_PAUSE_STATE["depth"] += 1
    try:
        yield
    finally:
        with _GC_PAUSE_LOCK:
            _GC_PAUSE_STATE["depth"] -= 1
            if _GC_PAUSE_STATE["depth"] == 0 and _GC_PAUSE_STATE["restore"]:
                gc.enable()


@dataclass
class _TextSpec:
    """Everything a text item needs, computed off the GUI thread."""
    dxf_type: str
    text: str
    x: float
    y: float
    height: float
    rotation: float
    width_factor: float
    alignment_name: str
    oblique: float
    generation: int
    attachment: int
    layer: str
    handle: str
    analysis_handle: str | None
    chain: tuple[str, ...]
    placement: str | None
    color_spec: Any


class _TextData(Mapping):
    """The properties of one displayed text, read like a dict, built on demand.

    A text item used to carry a plain dict; PySide stores a dict as a native
    QVariantMap (a copy of every key and value): 2.4 KB per item, more than
    the item itself (44 000 texts on one sheet: about 100 MB). This object is
    stored as a Python reference to the spec the item was made from.
    """

    __slots__ = ("spec",)
    _KEYS = ("text", "source_handle", "analysis_handle", "entity_type", "layer", "text_height_raw",
             "rotation_degrees", "alignment", "width_factor", "oblique_degrees", "generation_flags",
             "insert_chain", "placement_id")

    def __init__(self, spec):
        self.spec = spec

    def __getitem__(self, key):
        spec = self.spec
        if key == "text":
            return spec.text
        if key == "source_handle":
            return spec.handle or "unavailable"
        if key == "analysis_handle":
            return spec.analysis_handle or _t("virtual/no handle")
        if key == "entity_type":
            return spec.dxf_type
        if key == "layer":
            return spec.layer
        if key == "text_height_raw":
            return spec.height
        if key == "rotation_degrees":
            return spec.rotation
        if key == "alignment":
            return spec.alignment_name
        if key == "width_factor":
            return spec.width_factor
        if key == "oblique_degrees":
            return spec.oblique
        if key == "generation_flags":
            return spec.generation
        if key == "insert_chain":
            return spec.chain
        if key == "placement_id":
            return spec.placement or "—"
        raise KeyError(key)

    def __iter__(self):
        return iter(self._KEYS)

    def __len__(self):
        return len(self._KEYS)


def _text_spec(entity, layer, handle, analysis_handle, chain, placement, color_spec, unsupported):
    dxf_type = entity.dxftype()
    try:
        attachment = 1
        if dxf_type == "MTEXT":
            text = entity.plain_text()
            anchor = entity.dxf.insert
            height = float(entity.dxf.char_height)
            rotation = float(entity.dxf.get("rotation", 0.0))
            direction = entity.dxf.get("text_direction")
            if direction is not None:
                rotation = math.degrees(math.atan2(float(direction.y), float(direction.x)))
            width_factor = 1.0
            attachment = int(entity.dxf.get("attachment_point", 1))
            alignment_name = f"ATTACHMENT_{entity.dxf.get('attachment_point', 1)}"
            oblique = 0.0
            generation = 0
        else:
            text = entity.dxf.text
            alignment, anchor, align_point = entity.get_placement()
            height = float(entity.dxf.height)
            rotation = float(entity.dxf.get("rotation", 0.0))
            width_factor = float(entity.dxf.get("width", 1.0))
            alignment_name = alignment.name
            oblique = float(entity.dxf.get("oblique", 0.0))
            generation = int(entity.dxf.get("text_generation_flag", 0))
            if alignment.name in {"ALIGNED", "FIT"} and align_point is not None:
                dx, dy = align_point.x - anchor.x, align_point.y - anchor.y
                if math.hypot(dx, dy) > 1e-9:
                    rotation = math.degrees(math.atan2(dy, dx))
        try:
            anchor = entity.ocs().to_wcs(anchor)
        except Exception:
            unsupported[f"{dxf_type} OCS"] += 1
            return None
        if not text or not math.isfinite(height) or height <= 0:
            unsupported[dxf_type] += 1
            return None
        return _TextSpec(dxf_type, text, float(anchor.x), float(anchor.y), height, rotation,
                         width_factor, alignment_name, oblique, generation, attachment,
                         layer, handle, analysis_handle, chain, placement, color_spec)
    except Exception:
        unsupported[dxf_type] += 1
        return None


@dataclass
class _DisplayBuild:
    """Display geometry of a drawing, built on the loader thread.

    Only value types (QPainterPath, QRectF, plain data) are made here; the
    scene items are created on the GUI thread from this.
    """
    records: list
    per_layer_paths: dict
    texts: list
    unsupported: Counter
    layer_counts: Counter
    source_counts: Counter
    cancelled: bool = False


def _collect_display(doc, cancelled=lambda: False) -> _DisplayBuild:
    records: list[EntityRecord] = []
    per_layer_paths: dict[str, list[tuple[QPainterPath, QRectF, Any]]] = defaultdict(list)
    texts: list[_TextSpec] = []
    unsupported: Counter = Counter()
    layer_counts: Counter = Counter()
    source_counts: Counter = Counter()
    model = doc.modelspace()

    def visit(entity: Any, source_entity: Any | None = None, chain: tuple[str, ...] = (),
              placement: str | None = None, depth: int = 0, block_stack: tuple[str, ...] = (),
              inherited_layer: str | None = None, inherited_color: Any = None):
        source = source_entity if source_entity is not None else entity
        dxf_type = entity.dxftype()
        if dxf_type in {"DIMENSION", "MULTILEADER"}:
            try:
                own = _entity_color_spec(entity, inherited_color)
                for virtual in entity.virtual_entities():
                    visit(virtual, source, chain, placement, depth + 1, block_stack, inherited_layer, own)
            except Exception:
                unsupported[dxf_type] += 1
            return
        if dxf_type == "INSERT" and depth < 8:
            block_name = str(entity.dxf.name)
            if block_name in block_stack:
                unsupported["INSERT cycle"] += 1
                return
            try:
                insert_layer = str(source.dxf.get("layer", inherited_layer or "0"))
                if insert_layer == "0" and inherited_layer:
                    insert_layer = inherited_layer
                # BYBLOCK children take this; a BYLAYER insert means its layer.
                insert_color = _entity_color_spec(entity, inherited_color) or ("layer", insert_layer)
                if entity.mcount > 1:
                    placements = list(entity.multi_insert())
                else:
                    placements = [entity]
                for place_no, placement_insert in enumerate(placements):
                    place_id = f"r{place_no // max(1, int(entity.dxf.column_count or 1)) + 1}c{place_no % max(1, int(entity.dxf.column_count or 1)) + 1}" if entity.mcount > 1 else placement
                    virtual_children = list(placement_insert.virtual_entities())
                    for virtual in virtual_children:
                        # Expansion may skip ATTDEF/unsupported entities or split
                        # one source into several primitives. List positions are
                        # not source identities.
                        child_source = virtual.origin_of_copy
                        parent_handle = str(source.dxf.get("handle", "")) if source.dxf.hasattr("handle") else ""
                        next_chain = chain + ((parent_handle or _t("(source INSERT handle unavailable)")),)
                        visit(virtual, child_source, next_chain, place_id, depth + 1,
                              block_stack + (block_name,), insert_layer, insert_color)
            except Exception as exc:
                unsupported[f"INSERT {type(exc).__name__}"] += 1
            return

        layer = str(source.dxf.get("layer", entity.dxf.get("layer", "0")))
        if layer == "0" and inherited_layer:
            layer = inherited_layer
        handle = str(source.dxf.get("handle", "")) if source.dxf.hasattr("handle") else ""
        analysis_handle = str(entity.dxf.get("handle", "")) if entity.dxf.hasattr("handle") else None
        color_spec = _entity_color_spec(entity, inherited_color)
        try:
            if dxf_type in {"TEXT", "MTEXT", "ATTRIB", "ATTDEF"}:
                spec = _text_spec(entity, layer, handle, analysis_handle, chain, placement,
                                  color_spec, unsupported)
                if spec is not None:
                    texts.append(spec)
                return
            path = _entity_path(entity)
            bounds = _finite_bbox(path)
            if bounds is None:
                unsupported[dxf_type] += 1
                return
            records.append(EntityRecord(entity, dxf_type, handle, analysis_handle, layer, chain, placement, bounds))
            filled = dxf_type == "HATCH" and bool(entity.dxf.get("solid_fill", 0))
            per_layer_paths[layer].append((path, bounds, (color_spec, filled)))
            layer_counts[layer] += 1
            source_counts[dxf_type] += 1
        except Exception:
            unsupported[dxf_type] += 1

    for number, entity in enumerate(model):
        if number % 512 == 0 and cancelled():
            return _DisplayBuild([], {}, [], Counter(), Counter(), Counter(), cancelled=True)
        visit(entity, entity)
    return _DisplayBuild(records, per_layer_paths, texts, unsupported, layer_counts, source_counts)


class _UnsupportedFileType(ValueError):
    """The chosen file is not a .dxf or .dwg drawing."""


class _EmptyFile(ValueError):
    """The chosen file has no content (0 bytes)."""


def _load_error_text(exc: BaseException, source_name: str | None = None) -> str:
    """What went wrong and what to do, in the interface language; then the detail.

    The technical line is kept so a bug report still names the exception.
    The read-only working copy's temporary path is replaced by the chosen
    file's name: "…/sca-drawing-snapshot-…/source.dxf" named a file the user
    never chose (UX audit 2026-12-16).
    """
    text = str(exc)
    if source_name:
        import re
        # The path ends at a space or a quote: "'…/source.dxf'" keeps its quotes.
        text = re.sub(r"[^\s'\"]*sca-drawing-snapshot-[^\s/\\'\"]*[/\\]source\.(?:dxf|dwg)",
                      lambda _m: source_name, text)
    name = type(exc).__name__
    # Some readers name the class in the message ("DXFStructureError: missing
    # ENDSEC tag."): the detail names it once.
    detail = text if text.startswith(f"{name}:") else f"{name}: {text}"
    if isinstance(exc, _UnsupportedFileType):
        return _t("Only DXF and DWG drawings are supported") + "\n\n" + _t(
            "Choose a .dxf or .dwg file. Other formats (PDF, images, text) cannot be analysed; "
            "save the plan as DXF in your CAD program first.")
    if isinstance(exc, _EmptyFile):
        return _t("The file is empty (0 bytes). It may still be copying or downloading; "
                  "wait until it is complete, or save it again in your CAD program.")
    if isinstance(exc, FileNotFoundError):
        advice = _t("The file was not found. It may have been moved, renamed or deleted.")
    elif isinstance(exc, PermissionError):
        advice = _t("The file cannot be read: no permission. Copy it to a folder you own and open the copy.")
    elif isinstance(exc, MemoryError):
        advice = _t("Not enough memory to read this drawing. Close other programs, or save only the needed plan to a new file.")
    elif name == "DwgDonusumHatasi":
        advice = _t("The DWG file could not be read. Save it as DXF in your CAD program (or run AUDIT / RECOVER first) and open the DXF.")
    elif name == "DXFStructureError" or "is not a DXF file" in text:
        advice = _t("The file is damaged or is not a DXF drawing. Run AUDIT / RECOVER in your CAD program, save it again and retry.")
    else:
        return detail
    return f"{advice}\n\n{_t('Technical detail:')} {detail}"


class DrawingLoadWorker(QThread):
    completed = Signal(object)
    failed = Signal(str)

    def __init__(self, file_path: str, parent=None, devralinan: DevirPaketi | None = None):
        super().__init__(parent)
        self.file_path = file_path
        # A drawing already read by another window (language change, see
        # gui.kaynak_surumu.DevirPaketi). The view geometry is built from it;
        # the file and the snapshot are hashed again before anything is
        # handed on, and a changed file is read afresh (``_devral``).
        self._devralinan = devralinan
        self._reader_owner = None
        self._cancel_requested = threading.Event()
        # Process memory added by reading this drawing (any platform).
        self.memory_increase: int | None = None
        # The hand-over check found the file itself changed (or missing):
        # the window then names that reason, not another one.
        self.kaynak_degisti = False

    def request_cancel(self):
        self._cancel_requested.set()

    def run(self):
        with _gc_paused():
            self._run()

    def _run(self):
        if self._devralinan is not None:
            self._devral()
            return
        self._oku()

    def _oku(self):
        """Read the drawing from disk through a verified read-only snapshot."""
        start = time.perf_counter()
        memory_before = donanim.surec_bellegi()
        reader_owner = None
        snapshot_owner = None
        try:
            source_digest_before = source_sha256(self.file_path)
            suffix = Path(self.file_path).suffix.lower()
            reader_summary = None
            doc = None
            if suffix not in {".dwg", ".dxf"}:
                raise _UnsupportedFileType(_t("Only DXF and DWG drawings are supported"))
            if Path(self.file_path).stat().st_size == 0:
                raise _EmptyFile(_t("The file is empty (0 bytes)."))
            snapshot_owner = tempfile.TemporaryDirectory(prefix="sca-drawing-snapshot-")
            snapshot_path = Path(snapshot_owner.name) / f"source{suffix}"
            shutil.copyfile(self.file_path, snapshot_path)
            if self._cancel_requested.is_set():
                snapshot_owner.cleanup()
                return
            source_digest = source_sha256(snapshot_path)
            if source_digest != source_digest_before or source_sha256(self.file_path) != source_digest_before:
                raise RuntimeError(_t("Drawing changed while a read-only working snapshot was being created"))
            read_path = str(snapshot_path)
            if suffix == ".dwg":
                from pafta.dwg_okuyucu import acadsharp_belge_hazirla
                # The converter already parsed its output for validation;
                # reuse that document instead of parsing the file again.
                reader_owner, read_path, reader_summary, doc = acadsharp_belge_hazirla(
                    snapshot_path, cancel_event=self._cancel_requested, yabanci_xdata_atla=True
                )
            if self._cancel_requested.is_set():
                if reader_owner is not None:
                    reader_owner.cleanup()
                snapshot_owner.cleanup()
                return
            if doc is None:
                from pafta.dxf_onfiltre import dxf_oku_ayiklayarak
                # Unreachable block definitions are skipped (often >90 % of a
                # sheet's size); drawn content is unchanged.
                # Other applications' XDATA is not read (pafta.dxf_onfiltre.dxf_oku).
                doc, _prefilter = dxf_oku_ayiklayarak(
                    read_path, snapshot_owner.name, iptal_kontrol=self._cancel_requested.is_set,
                    yabanci_xdata_atla=True)
            if self._cancel_requested.is_set():
                if reader_owner is not None:
                    reader_owner.cleanup()
                snapshot_owner.cleanup()
                return
            # The viewer never changes this document: whole-sheet results that
            # do not depend on the analysis are kept on it between analyses.
            from pafta.onbellek import salt_okunur_isaretle
            salt_okunur_isaretle(doc)
            plans = _find_plan_regions(doc)
            # Geometry for the view is built here, not on the GUI thread: on a
            # 200k-entity sheet it froze the window for ~3 s.
            display = _collect_display(doc, self._cancel_requested.is_set)
            if display.cancelled:
                if reader_owner is not None:
                    reader_owner.cleanup()
                snapshot_owner.cleanup()
                return
            # One full collection here, while the GUI still shows the old
            # state: deferred to the scene build, the collector's first full
            # scan of the new objects froze the window for another ~1 s.
            gc.collect()
            if self._cancel_requested.is_set():
                if reader_owner is not None:
                    reader_owner.cleanup()
                snapshot_owner.cleanup()
                return
            # Last check, after the view was prepared: the file and the
            # snapshot still hold the content that was read, and the stat
            # fingerprint is taken around this very hash (gui.kaynak_surumu).
            try:
                final_digest, fingerprint = dogrulanmis_ozet(self.file_path)
            except KaynakDegisti:
                final_digest = fingerprint = None
            if final_digest != source_digest or source_sha256(snapshot_path) != source_digest:
                raise RuntimeError(_t("Drawing changed while it was being loaded; loaded data was discarded"))
            kaynak = KaynakSurumu(os.path.abspath(self.file_path), source_digest, fingerprint, yeni_nesil())
            bundle = _TemporaryOwnerBundle(snapshot_owner, reader_owner)
            self._reader_owner = bundle
            memory_after = donanim.surec_bellegi()
            if memory_before is not None and memory_after is not None:
                self.memory_increase = max(0, memory_after - memory_before)
            self.completed.emit(YuklemeSonucu(
                self.file_path, doc, bundle, reader_summary, start, _rss_bytes(), source_digest,
                str(snapshot_path), plans, kaynak=kaynak, devir=False, display=display))
        except Exception as exc:
            if reader_owner is not None:
                reader_owner.cleanup()
            if snapshot_owner is not None:
                snapshot_owner.cleanup()
            if self._cancel_requested.is_set():
                return
            self.failed.emit(_load_error_text(exc, Path(self.file_path).name))

    def _devral(self):
        """Build the view of a handed-over document, then verify its source again.

        Codex B2: the old window's single check of the file could not see a
        change made after it. The file and the snapshot are hashed here, off
        the GUI thread and after the view was prepared (a change while the
        view was built is seen too). When the file no longer holds the
        handed-over content (changed, missing, unreadable) nothing of the old
        read is handed on: its owner is released once and the file is read
        afresh; the new digest then makes the window drop the carried
        results, and a failed read takes the normal failure path.
        """
        start = time.perf_counter()
        paket, self._devralinan = self._devralinan, None
        owner = paket.owner
        kaynak = None
        try:
            display = _collect_display(paket.doc, self._cancel_requested.is_set)
            if not display.cancelled:
                gc.collect()
            if not display.cancelled and not self._cancel_requested.is_set():
                kaynak = self._devri_dogrula(paket)
            if display.cancelled or self._cancel_requested.is_set():
                owner.cleanup()
                return
        except Exception as exc:
            owner.cleanup()
            if self._cancel_requested.is_set():
                return
            self.failed.emit(_load_error_text(exc, Path(self.file_path).name))
            return
        if kaynak is None:
            owner.cleanup()
            paket = display = None
            self._oku()
            return
        self._reader_owner = owner
        self.completed.emit(YuklemeSonucu(
            self.file_path, paket.doc, owner, paket.reader_summary, start, _rss_bytes(),
            kaynak.sha256, paket.snapshot_path, list(paket.plans), kaynak=kaynak, devir=True,
            display=display))

    def _devri_dogrula(self, paket: DevirPaketi) -> KaynakSurumu | None:
        """The handed-over version with a fresh fingerprint, or None if it cannot be vouched for.

        ``kaynak_degisti`` records why: True when the file itself no longer
        holds the handed-over content (changed, missing, changed while
        hashed); False when it cannot be read (e.g. permission removed: its
        content may be the same, so the window must not claim a change) or
        when only the snapshot failed (e.g. a cleaner of temporary files
        removed it) and the file is the same.
        """
        expected = paket.kaynak
        if os.path.abspath(self.file_path) != expected.yol:
            return None
        try:
            digest, fingerprint = dogrulanmis_ozet(self.file_path)
        except (FileNotFoundError, KaynakDegisti):
            self.kaynak_degisti = True
            return None
        except OSError:
            return None
        if digest != expected.sha256:
            self.kaynak_degisti = True
            return None
        try:
            snapshot = source_sha256(paket.snapshot_path)
        except OSError:
            return None
        if snapshot != expected.sha256:
            return None
        return replace(expected, parmak_izi=fingerprint)

    def release_output(self):
        if self._reader_owner is not None:
            self._reader_owner.cleanup()
            self._reader_owner = None


