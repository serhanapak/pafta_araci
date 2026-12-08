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


class ScaleCalibrationDialog(QDialog):
    """Explicit physical-scale workflow with viewport picking and visible proposals."""

    def __init__(self, parent=None, initial_unit="cm", *, pick_callback=None,
                 dimension_rows=(), saved_record=None, stale_saved_record=False,
                 highlight_callback=None, preview_callback=None,
                 header_context="", block_dimension_total=0, analysis_region=None,
                 other_region_saved=False, exploded_rows=(), exploded_scale_groups=()):
        super().__init__(parent)
        from pafta.kalibrasyon import KalibrasyonReferansi, kalibrasyon_hesapla

        self._reference_type = KalibrasyonReferansi
        self._calculate = kalibrasyon_hesapla
        self._pick_callback = pick_callback
        self._highlight_callback = highlight_callback
        self._preview_callback = preview_callback
        self.dimension_rows = tuple(dimension_rows)
        self.exploded_rows = tuple(exploded_rows)
        self.exploded_scale_groups = tuple(exploded_scale_groups)
        self.analysis_region = tuple(analysis_region) if analysis_region is not None else None
        self._dimension_group_counts = Counter(
            item.group for item in self.dimension_rows
            if item.group is not None and item.candidate_distance is not None
            and (self.analysis_region is None or item.region_scope == "IN_SCOPE")
        )
        self._local_proposal_groups = {
            item.group for item in self.dimension_rows
            if item.group is not None and item.candidate_distance is not None
            and item.status == "PROPOSAL"
            and (self.analysis_region is None or item.region_scope == "IN_SCOPE")
        }
        self.saved_record = saved_record
        self.result = None
        self.references = []
        self._point_chosen = [False, False]
        self._manual_axes_edited = [[False, False], [False, False]]
        self.setWindowTitle(_t("Calibrate drawing scale"))
        self.resize(900, 850)
        layout = QVBoxLayout(self)

        self.pick_buttons = []
        self.point_labels = []
        pick_form = QFormLayout()
        for index, name in enumerate(("A", "B")):
            row = QWidget(self)
            row_layout = QHBoxLayout(row)
            row_layout.setContentsMargins(0, 0, 0, 0)
            pick_button = QPushButton(_tf("Pick point {0} on drawing…", name), row)
            pick_button.clicked.connect(lambda _checked=False, slot=index: self._pick_point(slot))
            coord_label = QLabel(_t("Not selected"), row)
            coord_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            row_layout.addWidget(pick_button)
            row_layout.addWidget(coord_label, 1)
            self.pick_buttons.append(pick_button)
            self.point_labels.append(coord_label)
            pick_form.addRow(_tf("WCS point {0}", name), row)
        layout.addLayout(pick_form)

        self.advanced_group = QGroupBox(_t("Advanced: enter WCS coordinates manually"))
        self.advanced_group.setCheckable(True)
        self.advanced_group.setChecked(False)
        advanced_layout = QVBoxLayout(self.advanced_group)
        self.coordinate_panel = QWidget(self.advanced_group)
        coordinate_layout = QFormLayout(self.coordinate_panel)
        self.point_spins = []
        for index, title in enumerate(("A", "B")):
            row = QWidget(self.coordinate_panel)
            row_layout = QHBoxLayout(row)
            row_layout.setContentsMargins(0, 0, 0, 0)
            spins = []
            for axis_index, axis in enumerate(("X", "Y")):
                spin = QDoubleSpinBox(row)
                spin.setDecimals(12)
                spin.setRange(-1e15, 1e15)
                spin.setKeyboardTracking(False)
                spin.setPrefix(f"{axis} ")
                spin.setToolTip(_t("Raw world coordinate in the source drawing"))
                spin.valueChanged.connect(
                    lambda value, slot=index, coordinate=axis_index:
                    self._manual_point_changed(slot, coordinate, value)
                )
                spin.editingFinished.connect(lambda slot=index: self._manual_point_finished(slot))
                spin.lineEdit().textEdited.connect(
                    lambda _text, slot=index, coordinate=axis_index:
                    self._manual_axis_text_edited(slot, coordinate)
                )
                row_layout.addWidget(spin)
                spins.append(spin)
            self.point_spins.append(spins)
            coordinate_layout.addRow(_tf("Point {0}", title), row)
        advanced_layout.addWidget(self.coordinate_panel)
        self.coordinate_panel.hide()
        self.advanced_group.toggled.connect(self.coordinate_panel.setVisible)
        layout.addWidget(self.advanced_group)

        form = QFormLayout()
        self.distance_spin = QDoubleSpinBox(self)
        self.distance_spin.setDecimals(9)
        self.distance_spin.setRange(0, 1e12)
        self.distance_spin.setValue(1)
        self.distance_spin.setKeyboardTracking(False)
        self.distance_spin.valueChanged.connect(self._invalidate)
        self.distance_unit = QComboBox(self)
        self.target_unit = QComboBox(self)
        for combo in (self.distance_unit, self.target_unit):
            for unit in ("mm", "cm", "m"):
                combo.addItem(unit, unit)
            combo.currentIndexChanged.connect(self._invalidate)
        idx = self.target_unit.findData(initial_unit)
        if idx >= 0:
            self.target_unit.setCurrentIndex(idx)
            self.distance_unit.setCurrentIndex(idx)
        distance_row = QWidget(self)
        distance_layout = QHBoxLayout(distance_row)
        distance_layout.setContentsMargins(0, 0, 0, 0)
        distance_layout.addWidget(self.distance_spin)
        distance_layout.addWidget(self.distance_unit)
        form.addRow(_t("Known physical distance"), distance_row)

        self.uncertainty_spin = QDoubleSpinBox(self)
        self.uncertainty_spin.setDecimals(9)
        self.uncertainty_spin.setRange(0, 1e12)
        self.uncertainty_spin.setSpecialValueText(_t("Not stated"))
        self.uncertainty_spin.setKeyboardTracking(False)
        self.uncertainty_spin.valueChanged.connect(self._invalidate)
        form.addRow(_t("Absolute uncertainty (same unit)"), self.uncertainty_spin)
        self.source_edit = QLineEdit(self)
        self.source_edit.setPlaceholderText(_t("Source of the known physical distance"))
        self.source_edit.textChanged.connect(self._invalidate)
        form.addRow(_t("Reference source"), self.source_edit)
        self.physical_verification_check = QCheckBox(
            _t("I independently verified this distance from an external physical reference"), self
        )
        self.physical_verification_check.setToolTip(
            _t("Explicit user attestation only. Drawing dimensions and DIMLFAC proposals cannot qualify.")
        )
        self.physical_verification_check.toggled.connect(self._invalidate)
        form.addRow(_t("Evidence level"), self.physical_verification_check)
        layout.addLayout(form)
        layout.addWidget(QLabel(
            _tf("Endpoint and segment-midpoint snaps are available near visible geometry. Dimension proposals are drawing-derived hypotheses, not independent physical proof. {0}", header_context)
        ))
        if self.analysis_region is not None:
            layout.addWidget(QLabel(
                _t("Calibration scope: selected WCS analysis region. Dimensions outside this region remain visible "
                "for context and are excluded from bulk proposal actions.")
            ))

        if self.dimension_rows:
            layout.addWidget(QLabel(_t("Dimension-based scale proposals · inspect every group and conflict")))
            self.dimension_table = QTableWidget(len(self.dimension_rows), 6, self)
            self.dimension_table.setHorizontalHeaderLabels([_t("Use"), _t("Handle / layer"), _t("Raw → candidate"), _t("Scale group"), _t("Region"), _t("Status")])
            self.dimension_table.verticalHeader().setVisible(False)
            self.dimension_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
            self.dimension_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
            self.dimension_table.setMaximumHeight(170)
            self.dimension_table.setColumnWidth(0, 42)
            self.dimension_table.setColumnWidth(1, 130)
            self.dimension_table.setColumnWidth(2, 180)
            self.dimension_table.setColumnWidth(3, 95)
            self.dimension_table.horizontalHeader().setStretchLastSection(True)
            for row, suggestion in enumerate(self.dimension_rows):
                check = QTableWidgetItem("")
                check.setFlags(check.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                check.setCheckState(Qt.CheckState.Unchecked)
                check.setData(Qt.ItemDataRole.UserRole, row)
                self.dimension_table.setItem(row, 0, check)
                self.dimension_table.setItem(row, 1, QTableWidgetItem(f"{suggestion.handle} · {suggestion.layer}"))
                candidate = (f"{suggestion.raw_distance:.6g} → {suggestion.candidate_distance:.6g} {self.target_unit.currentData()}"
                             if suggestion.candidate_distance is not None else "—")
                candidate_item = QTableWidgetItem(candidate)
                candidate_item.setToolTip(
                    _tf("Source A={0}; B={1}; calibration A={2}; B={3}; DIMENSION measurement={4}; DIMTYPE={5}; coordinate basis={6}; DIMLFAC raw={7}; effective={8}; raw override={9!r}", suggestion.point_a, suggestion.point_b, suggestion.calibration_point_a, suggestion.calibration_point_b, suggestion.measured_distance, suggestion.dimtype, suggestion.source_coordinates, suggestion.dimlfac, suggestion.dimlfac_effective, suggestion.override_text)
                )
                self.dimension_table.setItem(row, 2, candidate_item)
                display = suggestion.displayed_text or _t("display text unavailable")
                candidate_item.setText(f"{display} · {candidate}")
                group = (_tf("Group {0} ({1})", suggestion.group, self._dimension_group_counts[suggestion.group])
                         if suggestion.group is not None else _t("Unresolved"))
                self.dimension_table.setItem(row, 3, QTableWidgetItem(group))
                region_item = QTableWidgetItem(suggestion.region_scope.replace("_", " "))
                region_item.setToolTip(_t("Scope is determined only from DIMENSION WCS definition points and the selected analysis rectangle."))
                self.dimension_table.setItem(row, 4, region_item)
                self.dimension_table.setItem(row, 5, QTableWidgetItem(suggestion.status))
            self.dimension_table.itemSelectionChanged.connect(self._highlight_selected_dimension)
            proposal_buttons = QHBoxLayout()
            self.add_selected_dimensions_button = QPushButton(_t("Add checked proposals"))
            self.add_selected_dimensions_button.clicked.connect(self._add_checked_suggestions)
            self.add_consistent_group_button = QPushButton(
                _t("Add largest local group") if self.analysis_region is not None else _t("Add largest consistent group")
            )
            if self.analysis_region is not None:
                self.add_consistent_group_button.setEnabled(len(self._local_proposal_groups) == 1)
            if self.analysis_region is None:
                bulk_tooltip = _t("Adds every usable DIMENSION in the largest numerical-scale group; it does not apply the scale.")
            elif len(self._local_proposal_groups) > 1:
                bulk_tooltip = _t("Multiple numerical scale groups lie in this region. Select a spatially coherent subregion or choose proposals individually.")
            elif not self._local_proposal_groups:
                bulk_tooltip = _t("No usable DIMENSION reference lies in this region. Use a known local WCS span instead.")
            else:
                bulk_tooltip = _t("Adds only usable DIMENSION proposals whose definition points lie in the selected WCS region. This does not apply or physically verify the scale.")
            self.add_consistent_group_button.setToolTip(bulk_tooltip)
            self.add_consistent_group_button.clicked.connect(self._add_largest_group)
            proposal_buttons.addWidget(self.add_selected_dimensions_button)
            proposal_buttons.addWidget(self.add_consistent_group_button)
            layout.addWidget(self.dimension_table)
            layout.addLayout(proposal_buttons)
        else:
            self.dimension_table = None

        # Exploded LINE/TEXT patterns are deliberately review-only. They are
        # not added as calibration references and cannot enable physical checks.
        self.exploded_table = None
        if self.exploded_rows:
            layout.addWidget(QLabel(
                _t("Exploded LINE/TEXT measurement candidates · review source geometry; not calibration proof")
            ))
            self.exploded_table = QTableWidget(len(self.exploded_rows), 6, self)
            self.exploded_table.setHorizontalHeaderLabels(
                [_t("Text handle / value"), _t("Witness + baseline handles"), _t("Raw span"), _t("Scale hypotheses (raw/cm)"), _t("Scale groups"), _t("Review status")]
            )
            self.exploded_table.verticalHeader().setVisible(False)
            self.exploded_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
            self.exploded_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
            self.exploded_table.setMaximumHeight(145)
            self.exploded_table.setColumnWidth(0, 155)
            self.exploded_table.setColumnWidth(1, 230)
            self.exploded_table.setColumnWidth(2, 90)
            self.exploded_table.setColumnWidth(3, 205)
            self.exploded_table.setColumnWidth(4, 115)
            self.exploded_table.horizontalHeader().setStretchLastSection(True)
            for row, item in enumerate(self.exploded_rows):
                text = f"{item.get('text_handle', '')} · {item.get('raw_text', '')}"
                self.exploded_table.setItem(row, 0, QTableWidgetItem(text))
                source_handles = (*item.get("witness_handles", ()), *item.get("baseline_handles", ()))
                self.exploded_table.setItem(row, 1, QTableWidgetItem(", ".join(source_handles)))
                self.exploded_table.setItem(row, 2, QTableWidgetItem(
                    f"{float(item.get('raw_projected_distance', 0.0)):.7g}"
                ))
                hypotheses = item.get("unit_scale_hypotheses_raw_per_cm", {})
                hypothesis_text = "; ".join(
                    f"{unit}: {value:.6g}" for unit, value in sorted(hypotheses.items())
                ) or "none"
                self.exploded_table.setItem(row, 3, QTableWidgetItem(hypothesis_text))
                group_ids = item.get("scale_hypothesis_group_ids", {})
                groups_text = "; ".join(f"{unit}:G{group_id}" for unit, group_id in sorted(group_ids.items())) or "none"
                self.exploded_table.setItem(row, 4, QTableWidgetItem(groups_text))
                status_item = QTableWidgetItem(item.get("review_classification", "UNREVIEWED"))
                status_item.setToolTip(
                    _tf("Geometric score={0}; alternatives={1}; alternative geometry={2}; text WCS={3}; text bounds={4}; witness segments={5}; baseline segments={6}; scale intervals={7}; Drawing-internal hypothesis only; independently verify before entering a physical reference.", item.get('geometric_match_score'), item.get('alternative_match_count'), item.get('alternative_matches'), item.get('text_wcs'), item.get('text_wcs_bounds'), item.get('witness_segments_wcs'), item.get('baseline_segments_wcs'), item.get('scale_hypothesis_intervals_raw_per_cm'))
                )
                self.exploded_table.setItem(row, 5, status_item)
            self.exploded_table.itemSelectionChanged.connect(self._highlight_selected_exploded)
            layout.addWidget(self.exploded_table)
            review_groups = sorted((group for group in self.exploded_scale_groups
                                    if group.get("independent_source_geometry_count", 0) > 1),
                                   key=lambda group: (-group["independent_source_geometry_count"],
                                                      -group["candidate_count"], group["unit_assumption"]))
            group_summary = "; ".join(
                _tf("{0} {1}: {2} independent source geometry / {3} labels", group['unit_assumption'], tuple(round(v, 8) for v in group['common_interval_raw_per_cm']), group['independent_source_geometry_count'], group['candidate_count'])
                for group in review_groups[:5]
            )
            layout.addWidget(QLabel(
                _t("These are drawing-derived hypotheses, grouped by overlapping display-rounding intervals and "
                "distinct source handles; repeated graphics are not independent proof. ")
                + (_tf("{0} multi-geometry groups; largest: {1}", len(review_groups), group_summary)
                   if group_summary else _t("No multi-geometry scale group."))
            ))
        if block_dimension_total:
            layout.addWidget(QLabel(
                _tf("Scope note: {0} DIMENSION object(s) occur in block definitions and are not included in modelspace scale proposals.", block_dimension_total)
            ))

        buttons = QHBoxLayout()
        self.add_reference_button = QPushButton(_t("Add entered reference"))
        self.add_reference_button.clicked.connect(self._add_reference)
        buttons.addWidget(self.add_reference_button)
        self.remove_reference_button = QPushButton(_t("Remove selected"))
        self.remove_reference_button.clicked.connect(self._remove_reference)
        buttons.addWidget(self.remove_reference_button)
        self.load_saved_button = QPushButton(_t("Load saved calibration"))
        self.load_saved_button.setEnabled(bool(saved_record))
        self.load_saved_button.clicked.connect(self._load_saved)
        buttons.addWidget(self.load_saved_button)
        layout.addLayout(buttons)

        self.reference_table = QTableWidget(0, 4, self)
        self.reference_table.setHorizontalHeaderLabels([_t("WCS span"), _t("Physical distance"), _t("Source / provenance"), _t("Uncertainty")])
        self.reference_table.horizontalHeader().setStretchLastSection(True)
        self.reference_table.verticalHeader().setVisible(False)
        self.reference_table.setMaximumHeight(120)
        self.reference_table.itemSelectionChanged.connect(self._highlight_selected_reference)
        layout.addWidget(self.reference_table)
        self.status_label = QLabel(_t("No calibration references entered"), self)
        self.status_label.setWordWrap(True)
        layout.addWidget(self.status_label)
        self.target_unit.currentIndexChanged.connect(self._refresh_dimension_table)
        self.target_unit.currentIndexChanged.connect(self._refresh_result)
        self._buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Cancel, self)
        self.apply_button = self._buttons.addButton(_t("Apply calibration"), QDialogButtonBox.ButtonRole.AcceptRole)
        self.apply_button.setEnabled(False)
        self._buttons.rejected.connect(self.reject)
        self._buttons.accepted.connect(self._accept_calibration)
        layout.addWidget(self._buttons)
        if stale_saved_record:
            self.status_label.setText(_t("A saved calibration exists for an earlier file hash; it was not loaded."))
        elif other_region_saved:
            self.status_label.setText(
                _t("A calibration for this same file hash is saved for a different WCS region; it was not loaded.")
            )

    def _invalidate(self, *_args):
        self.result = None
        self._refresh_result()

    def _pick_point(self, slot: int):
        if self._pick_callback is None:
            self.status_label.setText(_t("Drawing point selection is unavailable until a drawing is loaded."))
            return
        self.status_label.setText(_tf("Pick WCS point {0} in the viewport; ESC cancels point selection.", 'A' if slot == 0 else 'B'))
        self.hide()
        self._pick_callback(slot)

    def set_picked_point(self, slot: int, point: tuple[float, float], snap_description: str):
        self._point_chosen[slot] = True
        self._manual_axes_edited[slot] = [True, True]
        for spin, value in zip(self.point_spins[slot], point):
            spin.blockSignals(True)
            spin.setValue(value)
            spin.blockSignals(False)
        self.point_labels[slot].setText(
            f"({point[0]:.12g}, {point[1]:.12g}) WCS · {snap_description}"
        )
        self._invalidate()
        self.show()
        self.raise_()
        self.activateWindow()

    def pick_cancelled(self):
        self.status_label.setText(_t("Point selection cancelled; calibration references were unchanged."))
        self.show()
        self.raise_()

    def _manual_axis_text_edited(self, slot: int, axis: int):
        self._manual_axes_edited[slot][axis] = True
        self._refresh_manual_point(slot)

    def _manual_point_changed(self, slot: int, axis: int, _value: float):
        self._manual_axes_edited[slot][axis] = True
        self._refresh_manual_point(slot)

    def _refresh_manual_point(self, slot: int):
        self._point_chosen[slot] = all(self._manual_axes_edited[slot])
        values = tuple(spin.value() for spin in self.point_spins[slot])
        if self._point_chosen[slot]:
            self.point_labels[slot].setText(_tf("({0:.12g}, {1:.12g}) WCS · manual", values[0], values[1]))
        elif any(self._manual_axes_edited[slot]):
            self.point_labels[slot].setText(_t("Enter both X and Y coordinates"))
        else:
            self.point_labels[slot].setText(_t("Not selected"))
        if self._preview_callback:
            self._preview_callback(self)
        self._invalidate()

    def _manual_point_finished(self, slot: int):
        # Focus/Tab alone is not coordinate input. textEdited also records an
        # intentional entry when the user types the current value (including 0).
        self._refresh_manual_point(slot)

    def _point(self, slot: int) -> tuple[float, float]:
        return tuple(float(spin.value()) for spin in self.point_spins[slot])

    def _insert_reference(self, ref):
        try:
            self._calculate([ref], self.target_unit.currentData())
        except (ValueError, OverflowError) as exc:
            self.status_label.setText(_tf("Reference not added: {0}", exc))
            return False
        self.references.append(ref)
        row = self.reference_table.rowCount()
        self.reference_table.insertRow(row)
        a, b = ref.nokta_a, ref.nokta_b
        self.reference_table.setItem(row, 0, QTableWidgetItem(f"{a[:2]} → {b[:2]}"))
        self.reference_table.setItem(row, 1, QTableWidgetItem(f"{ref.fiziksel_mesafe:.9g} {ref.birim}"))
        self.reference_table.setItem(row, 2, QTableWidgetItem(ref.kaynak))
        self.reference_table.setItem(row, 3, QTableWidgetItem("—" if ref.belirsizlik is None else f"±{ref.belirsizlik:g} {ref.birim}"))
        self.reference_table.selectRow(row)
        self._refresh_result()
        return True

    def _add_reference(self):
        if not all(self._point_chosen):
            self.status_label.setText(_t("Select or enter both WCS points A and B before adding this reference."))
            return
        source = self.source_edit.text().strip()
        if not source:
            self.status_label.setText(_t("Enter the source of the independently known physical distance."))
            return
        try:
            uncertainty = self.uncertainty_spin.value()
            ref = self._reference_type(
                self._point(0), self._point(1), self.distance_spin.value(),
                self.distance_unit.currentData(), source,
                uncertainty if uncertainty > 0 else None,
                kaynak_turu=("BAGIMSIZ_FIZIKSEL" if self.physical_verification_check.isChecked()
                             else "KULLANICI_GIRISI"),
                fiziksel_olarak_dogrulandigi_beyan_edildi=self.physical_verification_check.isChecked(),
            )
        except (ValueError, OverflowError) as exc:
            self.status_label.setText(_tf("Reference not added: {0}", exc))
            return
        if self._insert_reference(ref):
            self.source_edit.clear()

    def _selected_suggestion_rows(self) -> list[int]:
        if self.dimension_table is None:
            return []
        return [row for row in range(self.dimension_table.rowCount())
                if self.dimension_table.item(row, 0).checkState() == Qt.CheckState.Checked
                and self.dimension_rows[row].candidate_distance is not None
                and (self.analysis_region is None or self.dimension_rows[row].region_scope == "IN_SCOPE")]

    def _add_suggestion_rows(self, rows: list[int]):
        unit = self.target_unit.currentData()
        added = 0
        for index in rows:
            suggestion = self.dimension_rows[index]
            if suggestion.candidate_distance is None:
                continue
            ref = self._reference_type(
                suggestion.calibration_point_a or suggestion.point_a,
                suggestion.calibration_point_b or suggestion.point_b,
                suggestion.candidate_distance,
                unit, suggestion.source, None, f"DIMENSION:{suggestion.handle}",
                kaynak_turu="CIZIM_ICI_DIMENSION",
            )
            if self._insert_reference(ref):
                added += 1
        if added:
            self.status_label.setText(
                _tf("Added {0} drawing-derived proposal(s). Check consistency; these do not establish physical truth.", added)
            )

    def _add_checked_suggestions(self):
        self._add_suggestion_rows(self._selected_suggestion_rows())

    def _add_largest_group(self):
        counts = Counter(
            item.group for item in self.dimension_rows
            if item.group is not None and item.candidate_distance is not None and item.status == "PROPOSAL"
            and (self.analysis_region is None or item.region_scope == "IN_SCOPE")
        )
        if not counts:
            self.status_label.setText(
                _t("No usable DIMENSION reference lies inside the selected region; use a known local WCS span instead.")
                if self.analysis_region is not None else _t("No usable dimension-based scale group was found.")
            )
            return
        if self.analysis_region is not None and len(counts) != 1:
            self.status_label.setText(
                _t("Multiple DIMENSION scale groups occur inside this region; select a spatially coherent subregion or choose references individually.")
            )
            return
        largest = max(counts, key=lambda key: (counts[key], -key))
        self._add_suggestion_rows([
            index for index, item in enumerate(self.dimension_rows)
            if item.group == largest and item.candidate_distance is not None and item.status == "PROPOSAL"
            and (self.analysis_region is None or item.region_scope == "IN_SCOPE")
        ])

    def _highlight_selected_dimension(self):
        if self.dimension_table is None or self._highlight_callback is None:
            return
        row = self.dimension_table.currentRow()
        if 0 <= row < len(self.dimension_rows):
            item = self.dimension_rows[row]
            if item.raw_distance is not None:
                self._highlight_callback(item.point_a, item.point_b, item.handle)

    def _highlight_selected_exploded(self):
        if self.exploded_table is None or self._highlight_callback is None:
            return
        row = self.exploded_table.currentRow()
        if not 0 <= row < len(self.exploded_rows):
            return
        item = self.exploded_rows[row]
        direction = item.get("dimension_direction", (1.0, 0.0))
        witness_segments = item.get("witness_segments_wcs", ())
        if len(witness_segments) == 2:
            mids = []
            for segment in witness_segments:
                start, end = segment["start_wcs"], segment["end_wcs"]
                mids.append(((start[0] + end[0]) / 2, (start[1] + end[1]) / 2))
            projections = [point[0] * direction[0] + point[1] * direction[1] for point in mids]
            center_projection = (projections[0] + projections[1]) / 2
            center = ((mids[0][0] + mids[1][0]) / 2, (mids[0][1] + mids[1][1]) / 2)
            point_a = (center[0] + direction[0] * (projections[0] - center_projection),
                       center[1] + direction[1] * (projections[0] - center_projection))
            point_b = (center[0] + direction[0] * (projections[1] - center_projection),
                       center[1] + direction[1] * (projections[1] - center_projection))
        else:
            center = item.get("text_wcs", (0.0, 0.0))
            half_span = float(item.get("raw_projected_distance", 0.0)) / 2.0
            point_a = (center[0] - direction[0] * half_span, center[1] - direction[1] * half_span)
            point_b = (center[0] + direction[0] * half_span, center[1] + direction[1] * half_span)
        handles = (*item.get("witness_handles", ()), *item.get("baseline_handles", ()))
        self._highlight_callback(point_a, point_b, "exploded: " + ", ".join(handles))

    def _refresh_dimension_table(self, *_args):
        if self.dimension_table is None:
            return
        unit = self.target_unit.currentData()
        for row, suggestion in enumerate(self.dimension_rows):
            candidate = (f"{suggestion.displayed_text or 'text unavailable'} · "
                         f"{suggestion.raw_distance:.6g} → {suggestion.candidate_distance:.6g} {unit}"
                         if suggestion.candidate_distance is not None else "—")
            self.dimension_table.item(row, 2).setText(candidate)

    def _load_saved(self):
        if not self.saved_record:
            return
        self.references.clear()
        self.reference_table.setRowCount(0)
        self.target_unit.setCurrentIndex(max(0, self.target_unit.findData(self.saved_record.get("unit", "cm"))))
        for item in self.saved_record.get("references", []):
            try:
                ref = self._reference_type(
                    tuple(item["point_a"]), tuple(item["point_b"]),
                    float(item["physical_distance"]), str(item["unit"]),
                    str(item["source"]), item.get("uncertainty"),
                    item.get("reference_id"),
                    item.get("source_type", "KULLANICI_GIRISI"),
                    item.get("physical_verification_attested", False),
                )
                self._insert_reference(ref)
            except (KeyError, TypeError, ValueError, OverflowError) as exc:
                self.status_label.setText(_tf("Saved calibration record is invalid: {0}", exc))
                self.references.clear()
                self.reference_table.setRowCount(0)
                self._refresh_result()
                return
        self.status_label.setText(_t("Loaded saved references for the exact source path and content hash. Review before applying."))
        self._refresh_result()
        if self.result is not None and self.result.olcek_modeli is not None:
            self.status_label.setText(
                _tf("Saved references loaded for the exact source path and hash; {0}. Review before applying.", self.result.durum)
            )

    def _refresh_result(self, *_args):
        if not self.references:
            self.result = None
            if hasattr(self, "status_label") and not self.saved_record:
                valid_groups = {item.group for item in self.dimension_rows
                                if item.group is not None and item.status == "PROPOSAL"}
                note = (_tf("{0} dimension-derived scale group(s) are listed; none is applied.", len(valid_groups))
                        if valid_groups else _t("No usable dimension-derived scale proposal was found."))
                self.status_label.setText(_tf("No calibration references entered. {0}", note))
            if hasattr(self, "apply_button"):
                self.apply_button.setEnabled(False)
            return
        try:
            self.result = self._calculate(self.references, self.target_unit.currentData())
        except (ValueError, OverflowError) as exc:
            self.result = None
            self.status_label.setText(_tf("Calibration invalid: {0}", exc))
            self.apply_button.setEnabled(False)
            return
        result = self.result
        if result.olcek_modeli is None:
            self.status_label.setText(_tf("{0}: conflicting or insufficient references. Analysis will not run.", result.durum))
            self.apply_button.setEnabled(False)
            return
        model = result.olcek_modeli
        if result.fiziksel_dogrulama_beyanli:
            note = (_tf("{0} distinct references are user-attested as externally verified. The software has not independently audited those sources.", result.fiziksel_referans_adedi))
        elif result.proje_olcusu_dogrulandi:
            note = (_t("Owner-reviewed project measurements support drawing-derived section dimensions. "
                    "Independent physical verification and physical prescreens remain separate."))
        elif result.durum == "TEK_REFERANS":
            note = _t("One reference; not cross-checked and not physically verified.")
        else:
            note = (_tf("{0} distinct WCS spans; numerical consistency only, not physical verification.", result.bagimsiz_referans_adedi))
        self.status_label.setText(
            _tf("{0}: 1 {1} = {2:.12g} raw CAD units. Raw WCS geometry is unchanged. {3}", result.durum, model.birim, model.ham_birim_per_birim, note)
        )
        self.apply_button.setEnabled(True)

    def _remove_reference(self):
        row = self.reference_table.currentRow()
        if 0 <= row < len(self.references):
            self.references.pop(row)
            self.reference_table.removeRow(row)
            self._refresh_result()

    def _highlight_selected_reference(self):
        if self._highlight_callback is None:
            return
        row = self.reference_table.currentRow()
        if 0 <= row < len(self.references):
            reference = self.references[row]
            self._highlight_callback(reference.nokta_a, reference.nokta_b, reference.kaynak)

    def _accept_calibration(self):
        self._refresh_result()
        if self.result is not None and self.result.olcek_modeli is not None:
            self.accept()


def _rss_bytes() -> int | None:
    """Return process peak RSS when exposed by the platform."""
    if resource is None:
        return None
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return int(peak if sys.platform == "darwin" else peak * 1024)


def _rss_delta_bytes(before: int | None, after: int | None) -> int | None:
    return None if before is None or after is None else max(0, after - before)


def _rss_mib(value: int | None) -> str:
    return f"{value / 1048576:.1f}" if value is not None else "unavailable"


# SCA_PERF_LOG=<file>: append one line per viewport paint (time, ms, scale)
# so slow frames can be measured on the user's real screen.
_PERF_LOG = open(os.environ["SCA_PERF_LOG"], "a", encoding="utf-8") if os.environ.get("SCA_PERF_LOG") else None


def _contrast_ratio(a: QColor, b: QColor) -> float:
    def luminance(color: QColor) -> float:
        channels = [color.redF(), color.greenF(), color.blueF()]
        linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in channels]
        return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

    first, second = sorted((luminance(a), luminance(b)), reverse=True)
    return (first + 0.05) / (second + 0.05)


def _rgb_for_layer(doc: Any, layer_name: str, dark_background: bool = True) -> QColor:
    try:
        layer = doc.layers.get(layer_name)
        if layer.dxf.hasattr("true_color"):
            rgb = colors.int2rgb(layer.dxf.true_color)
        else:
            rgb = colors.aci2rgb(abs(int(layer.dxf.color)))
        color = QColor(rgb.r, rgb.g, rgb.b)
    except Exception:
        color = QColor(225, 230, 235) if dark_background else QColor(45, 52, 59)
    return _readable_on_background(color, dark_background)


def _entity_color_spec(entity: Any, inherited: Any = None):
    """Colour an entity asks for: None = BYLAYER, else ('aci', n), ('rgb', v)
    or ('layer', name). BYBLOCK takes the enclosing INSERT's colour."""
    try:
        dxf = entity.dxf
        if dxf.hasattr("true_color"):
            return ("rgb", int(dxf.true_color))
        aci = int(dxf.get("color", 256))
    except Exception:
        return None
    if aci == 256:
        return None
    if aci == 0:
        return inherited
    return ("aci", abs(aci))


def _rgb_for_spec(doc: Any, layer_name: str, spec: Any, dark_background: bool = True) -> QColor:
    if spec is None:
        return _rgb_for_layer(doc, layer_name, dark_background)
    kind, value = spec
    if kind == "layer":
        return _rgb_for_layer(doc, value, dark_background)
    try:
        rgb = colors.int2rgb(value) if kind == "rgb" else colors.aci2rgb(value)
        color = QColor(rgb.r, rgb.g, rgb.b)
    except Exception:
        return _rgb_for_layer(doc, layer_name, dark_background)
    return _readable_on_background(color, dark_background)


def _readable_on_background(color: QColor, dark_background: bool) -> QColor:
    background = QColor("#212830") if dark_background else QColor("#ffffff")
    target = QColor("#ffffff") if dark_background else QColor("#111820")
    # Preserve the CAD hue where possible; lift/darken only colors that would
    # otherwise disappear against the selected work-area background.
    for _ in range(12):
        if _contrast_ratio(color, background) >= 3.0:
            break
        color = QColor(round(color.red() * 0.78 + target.red() * 0.22),
                       round(color.green() * 0.78 + target.green() * 0.22),
                       round(color.blue() * 0.78 + target.blue() * 0.22))
    return color


def _technical_icon(kind: str, color: QColor) -> QIcon:
    pixmap = QPixmap(20, 20)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    pen = QPen(color, 1.5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.SquareCap, Qt.PenJoinStyle.MiterJoin)
    painter.setPen(pen)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    if kind == "open":
        painter.drawLine(3, 6, 8, 6); painter.drawLine(8, 6, 10, 8)
        painter.drawLine(3, 6, 3, 15); painter.drawLine(3, 15, 17, 15)
        painter.drawLine(17, 15, 17, 8); painter.drawLine(8, 8, 17, 8)
    elif kind == "fit":
        for x, y, sx, sy in ((3, 3, 1, 1), (17, 3, -1, 1), (3, 17, 1, -1), (17, 17, -1, -1)):
            painter.drawLine(x, y, x + sx * 4, y); painter.drawLine(x, y, x, y + sy * 4)
    elif kind in {"zoom_in", "zoom_out"}:
        painter.drawEllipse(3, 3, 10, 10); painter.drawLine(12, 12, 18, 18)
        painter.drawLine(6, 8, 10, 8)
        if kind == "zoom_in": painter.drawLine(8, 6, 8, 10)
    elif kind == "background":
        painter.drawRect(3, 3, 14, 14); painter.drawLine(3, 10, 17, 10)
        painter.drawLine(10, 3, 10, 17)
    elif kind == "region":
        painter.drawRect(3, 4, 13, 11)
        painter.drawLine(6, 7, 6, 12); painter.drawLine(6, 12, 13, 12)
    elif kind == "analyze":
        painter.drawRect(3, 3, 11, 14)
        painter.drawLine(6, 7, 11, 7); painter.drawLine(6, 10, 10, 10)
        painter.drawLine(11, 14, 14, 17); painter.drawLine(11, 14, 14, 11)
    elif kind == "scale":
        painter.drawLine(3, 15, 15, 3)
        painter.drawLine(3, 15, 6, 18); painter.drawLine(15, 3, 18, 6)
        painter.drawLine(7, 11, 9, 13); painter.drawLine(10, 8, 12, 10)
    painter.end()
    return QIcon(pixmap)


_LABEL_FONT: QFont | None = None



# Calibration snap kinds as shown to the user (translated at display time).
_SNAP_NAMES = {"endpoint": lambda: _t("Endpoint"), "midpoint": lambda: _t("Midpoint")}

# Main windows kept alive after a language change replaced the first one.
_OPEN_WINDOWS: list = []


def _message_box(icon, parent, title, text, buttons=None, default=None):
    """QMessageBox drawn by Qt instead of the native macOS NSAlert.

    On macOS 27 with Qt 6.12 every native NSAlert raised an AppKit exception
    during layout and terminated the process (crash reports 2026-12-07:
    _crashOnException <- NSAlert runModal <- QMessageBox.information), e.g.
    on changing the language or opening Help. Same arguments as the static
    QMessageBox functions; returns the clicked standard button.
    """
    if buttons is None:
        buttons = QMessageBox.StandardButton.Ok
    box = QMessageBox(icon, title, text, buttons, parent)
    box.setOption(QMessageBox.Option.DontUseNativeDialog, True)
    if default is not None:
        box.setDefaultButton(default)
    return QMessageBox.StandardButton(box.exec())

def _label_font() -> QFont:
    global _LABEL_FONT
    if _LABEL_FONT is None:
        _LABEL_FONT = QFont("Helvetica")
        _LABEL_FONT.setPixelSize(100)
    return _LABEL_FONT


_VISIBILITY_ICONS: dict[bool, QIcon] = {}


def _visibility_icon(checked: bool) -> QIcon:
    """A drawn check box: the native macOS style paints none in this tree."""
    icon = _VISIBILITY_ICONS.get(checked)
    if icon is not None:
        return icon
    pixmap = QPixmap(32, 32)  # drawn at 2x, shown at 16 px
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    if checked:
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#2f80ed"))
        painter.drawRoundedRect(QRectF(3, 3, 26, 26), 6, 6)
        pen = QPen(QColor("#ffffff"), 3.6, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap,
                   Qt.PenJoinStyle.RoundJoin)
        painter.setPen(pen)
        path = QPainterPath(QPointF(9, 16.5))
        path.lineTo(14, 21.5)
        path.lineTo(23, 11)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(path)
    else:
        painter.setPen(QPen(QColor("#8a949e"), 2.4))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(QRectF(4, 4, 24, 24), 6, 6)
    painter.end()
    pixmap.setDevicePixelRatio(2)
    icon = QIcon(pixmap)
    _VISIBILITY_ICONS[checked] = icon
    return icon


def _layer_swatch(color: QColor) -> QIcon:
    pixmap = QPixmap(12, 12)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setPen(QPen(QColor("#66717c"), 1))
    painter.setBrush(color)
    painter.drawRect(1, 1, 9, 9)
    painter.end()
    return QIcon(pixmap)


def _xy(value: Any) -> tuple[float, float]:
    return float(value[0]), float(value[1])


def _finite_bbox(path: QPainterPath) -> QRectF | None:
    box = path.boundingRect()
    left, top, width, height = box.getRect()
    # One isfinite on a combination: any inf/nan coordinate makes it non-finite.
    if not math.isfinite(left + top + width + height) or box.isNull():
        return None
    return box


@dataclass
class EntityRecord:
    entity: Any
    entity_type: str
    handle: str
    analysis_handle: str | None
    layer: str
    insert_chain: tuple[str, ...]
    placement_id: str | None
    bounds: QRectF


def _entity_path(entity: Any) -> QPainterPath:
    """Convert a supported DXF curve to a display path in scene Y-down space."""
    dxf_type = entity.dxftype()
    out = QPainterPath()
    if dxf_type == "LINE":
        start, end = entity.dxf.start, entity.dxf.end
        x1, y1 = _xy(start)
        x2, y2 = _xy(end)
        out.moveTo(x1, -y1)
        out.lineTo(x2, -y2)
        return out
    if dxf_type in {"TEXT", "MTEXT", "ATTRIB", "ATTDEF", "INSERT", "DIMENSION", "MULTILEADER"}:
        return out

    paths = []
    if dxf_type == "HATCH":
        # Display only boundary paths, never the hatch pattern as filled area.
        from ezdxf.path import from_hatch

        paths = list(from_hatch(entity))
    else:
        paths = [make_path(entity)]

    for source_path in paths:
        first = True
        # This is a viewport approximation, not a vector export. The absolute
        # flattening distance is chosen for screen rendering in raw CAD units.
        for vertex in source_path.flattening(distance=0.35, segments=12):
            x, y = _xy(vertex)
            if first:
                out.moveTo(x, -y)
                first = False
            else:
                out.lineTo(x, -y)
        if source_path.is_closed and not first:
            out.closeSubpath()
    return out


class _BinLevel:
    """One uniform grid of clipped per-cell paths over the layer bounds."""

    def __init__(self, bounds: QRectF, nx: int, ny: int, entries):
        self.bounds = bounds
        self.nx, self.ny = nx, ny
        self.cell_w = max(bounds.width() / nx, 1e-12)
        self.cell_h = max(bounds.height() / ny, 1e-12)
        # Per cell, one path per display style (entity colour / solid fill).
        bins: dict[tuple[int, int], dict] = defaultdict(lambda: defaultdict(QPainterPath))
        self.global_entries: list[tuple[QPainterPath, QRectF, Any]] = []
        # Same arithmetic as cell_for, inlined: this loop runs once per path
        # per level (~800k times on a whole-project sheet).
        bx, by, cw, ch = bounds.left(), bounds.top(), self.cell_w, self.cell_h
        mx, my = nx - 1, ny - 1
        floor = math.floor
        for path, path_bounds, style in entries:
            left, top, width, height = path_bounds.getRect()
            ix0 = max(0, min(mx, int(floor((left - bx) / cw))))
            iy0 = max(0, min(my, int(floor((top - by) / ch))))
            ix1 = max(0, min(mx, int(floor((left + width - bx) / cw))))
            iy1 = max(0, min(my, int(floor((top + height - by) / ch))))
            if (ix1 - ix0 + 1) * (iy1 - iy0 + 1) > 128:
                self.global_entries.append((path, path_bounds, style))
                continue
            if ix0 == ix1 and iy0 == iy1:
                bins[(ix0, iy0)][style].addPath(path)
                continue
            for ix in range(ix0, ix1 + 1):
                for iy in range(iy0, iy1 + 1):
                    bins[(ix, iy)][style].addPath(path)
        self.bins = {key: tuple(groups.items()) for key, groups in bins.items()}
        self._last_key = None
        self._last_bins: tuple[tuple[int, int], ...] = ()

    def cell_for(self, x: float, y: float) -> tuple[int, int]:
        ix = int(math.floor((x - self.bounds.left()) / self.cell_w))
        iy = int(math.floor((y - self.bounds.top()) / self.cell_h))
        return max(0, min(self.nx - 1, ix)), max(0, min(self.ny - 1, iy))

    def visible_cells(self, exposed: QRectF) -> tuple[int, int, int, int]:
        ix0, iy0 = self.cell_for(exposed.left(), exposed.top())
        ix1, iy1 = self.cell_for(exposed.right(), exposed.bottom())
        return ix0, iy0, ix1, iy1

    def tile_rect(self, ix: int, iy: int) -> QRectF:
        return QRectF(self.bounds.left() + ix * self.cell_w,
                      self.bounds.top() + iy * self.cell_h,
                      self.cell_w, self.cell_h).intersected(self.bounds)

    def paint(self, painter, exposed: QRectF, key, apply_style):
        if key != self._last_key:
            ix0, iy0, ix1, iy1 = key
            self._last_bins = tuple((ix, iy) for ix in range(ix0, ix1 + 1)
                                    for iy in range(iy0, iy1 + 1) if (ix, iy) in self.bins)
            self._last_key = key
        for ix, iy in self._last_bins:
            cell = self.tile_rect(ix, iy).intersected(exposed)
            if cell.isEmpty():
                continue
            painter.save()
            painter.setClipRect(cell, Qt.ClipOperation.IntersectClip)
            for style, path in self.bins[(ix, iy)]:
                apply_style(painter, style)
                painter.drawPath(path)
            painter.restore()
        for path, path_bounds, style in self.global_entries:
            if path_bounds.intersects(exposed):
                apply_style(painter, style)
                painter.drawPath(path)


class LayerBatch(QGraphicsItem):
    """Static source geometry painted from a pyramid of spatial bins.

    One path per CAD layer made Qt revisit the whole sheet for a small
    repaint; one fine grid made wide views clip thousands of cells. Like map
    tiles, the layer keeps a few grid levels (finest = ``chunk_size``, then
    4x and 16x coarser) and each paint uses the finest level that leaves at
    most ``MAX_VISIBLE_BINS`` cells on screen. Paths crossing a cell are
    clipped while painting; source geometry is never modified.
    """

    MAX_VISIBLE_BINS = 24

    def __init__(self, layer: str, entries, color: QColor, bounds: QRectF,
                 chunk_size: tuple[float, float], resolve=None):
        super().__init__()
        self.layer_name = layer
        # Geometry on the outermost edge (a sheet frame) lies exactly on the
        # bounds; the half-open cell clip would cut it off. Pad by 0.5 %.
        pad = 0.005 * max(bounds.width(), bounds.height(), 1e-9)
        self._bounds = QRectF(bounds).adjusted(-pad, -pad, pad, pad)
        # Entries are (path, bounds) or (path, bounds, style); style is
        # (colour spec, solid fill) and None means layer colour, outline.
        valid = []
        for entry in entries:
            path, path_bounds = entry[0], entry[1]
            style = entry[2] if len(entry) > 2 else (None, False)
            if not path.isEmpty() and not path_bounds.isNull():
                valid.append((path, path_bounds, style))
        self.styles = sorted({style for _p, _b, style in valid}, key=repr)
        self.path_count = len(valid)
        nx = max(1, min(64, math.ceil(self._bounds.width() / max(chunk_size[0], 1e-12))))
        ny = max(1, min(64, math.ceil(self._bounds.height() / max(chunk_size[1], 1e-12))))
        self._levels: list[_BinLevel] = []
        while True:
            self._levels.append(_BinLevel(self._bounds, nx, ny, valid))
            # A 4x4 grid never exceeds MAX_VISIBLE_BINS; coarser copies only
            # cost memory.
            if nx * ny <= self.MAX_VISIBLE_BINS:
                break
            nx, ny = max(1, math.ceil(nx / 4)), max(1, math.ceil(ny / 4))
        self.tile_count = len(self._levels[0].bins)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemUsesExtendedStyleOption, True)
        self.setZValue(0)
        self.set_layer_color(color, resolve)

    def boundingRect(self) -> QRectF:
        return QRectF(self._bounds)

    def paint(self, painter, option, widget=None):
        exposed = option.exposedRect.intersected(self._bounds)
        if exposed.isEmpty():
            return
        for level in self._levels:
            key = level.visible_cells(exposed)
            ix0, iy0, ix1, iy1 = key
            if (ix1 - ix0 + 1) * (iy1 - iy0 + 1) <= self.MAX_VISIBLE_BINS or level is self._levels[-1]:
                break
        painter.save()
        level.paint(painter, exposed, key, self._apply_style)
        painter.restore()

    def _apply_style(self, painter, style):
        pen, brush = self._pens.get(style) or self._pens[(None, False)]
        painter.setPen(pen)
        painter.setBrush(brush)

    def set_layer_color(self, color: QColor, resolve=None):
        """Layer colour for BYLAYER paths; ``resolve(spec)`` for entity colours."""
        self._pens = {}
        for style in {*self.styles, (None, False)}:
            spec, filled = style
            pen_color = color if spec is None or resolve is None else resolve(spec)
            pen = QPen(pen_color)
            pen.setCosmetic(True)
            pen.setWidth(0)
            self._pens[style] = (pen, QBrush(pen_color) if filled else QBrush(Qt.BrushStyle.NoBrush))
        self.update()


class AnalysisGraphic(QGraphicsPathItem):
    """Selectable overlay for geometry emitted by the existing analysis API."""
    def __init__(self, path: QPainterPath, key: str, category: str, color: QColor, parent=None):
        super().__init__(path, parent)
        self.key = key
        self.category = category
        self.setData(0, {"analysis_key": key, "category": category})
        self.setBrush(Qt.BrushStyle.NoBrush)
        self._base_color = QColor(color)
        self.setZValue(8)
        self.setFlag(QGraphicsPathItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.setAcceptedMouseButtons(Qt.MouseButton.LeftButton)
        self._set_pen(False)

    def _set_pen(self, selected: bool):
        pen = QPen(QColor("#ffffff") if selected else self._base_color,
                   3.0 if selected else 2.0,
                   Qt.PenStyle.DashLine if self.category.endswith("uncertain") or self.category in {"estimated_axes", "low_evidence_axes"}
                   else Qt.PenStyle.SolidLine,
                   Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
        pen.setCosmetic(True)
        self.setPen(pen)

    def itemChange(self, change, value):
        if change == QGraphicsPathItem.GraphicsItemChange.ItemSelectedHasChanged:
            self._set_pen(bool(value))
        return super().itemChange(change, value)

    def shape(self):
        from PySide6.QtGui import QPainterPathStroker
        stroker = QPainterPathStroker()
        stroker.setWidth(10.0)
        return stroker.createStroke(self.path())


class CadView(QGraphicsView):
    def __init__(self, scene: QGraphicsScene, parent=None):
        super().__init__(scene, parent)
        self.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.TextAntialiasing)
        self.setViewportUpdateMode(QGraphicsView.ViewportUpdateMode.MinimalViewportUpdate)
        self.setDragMode(QGraphicsView.DragMode.NoDrag)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        # Zoom anchoring is handled explicitly so scroll-bar rounding cannot
        # make the point under the pointer drift during repeated zoom steps.
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.NoAnchor)
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorViewCenter)
        self.setBackgroundBrush(QColor("#212830"))
        self.setFrameShape(QGraphicsView.Shape.NoFrame)
        self._pan = False
        self._pan_pos = QPointF()
        self._pan_remainder = QPointF()
        self._pending_pan = QPointF()
        self._pending_zoom_log = 0.0
        self._pending_zoom_position = QPointF()
        self._input_flush_timer = QTimer(self)
        self._input_flush_timer.setSingleShot(True)
        self._input_flush_timer.setInterval(8)
        self._input_flush_timer.timeout.connect(self._flush_navigation_input)
        self._fit_scale = 1.0
        self.scale_changed_callback = None
        self.cursor_callback = None
        self.select_callback = None
        self.first_paint_callback = None
        self.region_selection_mode = False
        self.region_callback = None
        self.calibration_pick_callback = None
        self.calibration_cancel_callback = None
        # Shown over the empty canvas until a drawing is loaded.
        self.empty_hint = ""
        self.file_drop_callback = None
        self.setAcceptDrops(True)
        self.calibration_hover_callback = None
        self._calibration_pick_slot: int | None = None
        self._region_start: QPointF | None = None
        self._region_preview: QGraphicsRectItem | None = None
        self.setMouseTracking(True)
        self.viewport().setMouseTracking(True)

    def _zoom_by(self, factor: float, position: QPoint | QPointF | None = None):
        if not math.isfinite(factor) or factor <= 0:
            return
        transform = self.transform()
        current_scale = math.hypot(transform.m11(), transform.m12())
        if not math.isfinite(current_scale) or current_scale <= 0:
            return
        if position is None:
            position = QPointF(self.viewport().rect().center())
        point = QPoint(round(position.x()), round(position.y()))
        base = self._fit_scale if math.isfinite(self._fit_scale) and self._fit_scale > 0 else current_scale
        ratio = current_scale / base
        target_ratio = max(1e-5, min(1e5, ratio * factor))
        factor = target_ratio / ratio
        if not math.isfinite(factor) or abs(factor - 1.0) < 1e-12:
            return

        scene_anchor = self.mapToScene(point)
        self.scale(factor, factor)
        mapped = self.viewportTransform().map(scene_anchor)
        correction = QPointF(point.x() - mapped.x(), point.y() - mapped.y())
        transform = self.transform()
        # Fractional translation preserves the pointer anchor without losing
        # sub-pixel corrections to the integer-valued scroll bars.
        transform.setMatrix(
            transform.m11(), transform.m12(), transform.m13(),
            transform.m21(), transform.m22(), transform.m23(),
            transform.dx() + correction.x(), transform.dy() + correction.y(),
            transform.m33(),
        )
        self.setTransform(transform)

    def _pan_by(self, delta: QPointF):
        if delta.x() == 0 and delta.y() == 0:
            return
        sx = -delta.x() + self._pan_remainder.x()
        sy = -delta.y() + self._pan_remainder.y()
        ix = round(sx)
        iy = round(sy)
        self._pan_remainder = QPointF(sx - ix, sy - iy)
        self.horizontalScrollBar().setValue(self.horizontalScrollBar().value() + ix)
        self.verticalScrollBar().setValue(self.verticalScrollBar().value() + iy)

    def _queue_pan(self, delta: QPointF):
        self._pending_pan += delta
        if not self._input_flush_timer.isActive():
            self._input_flush_timer.start()

    def _queue_zoom(self, factor: float, position: QPointF):
        if math.isfinite(factor) and factor > 0:
            self._pending_zoom_log += math.log(factor)
            self._pending_zoom_position = QPointF(position)
            if not self._input_flush_timer.isActive():
                self._input_flush_timer.start()

    def _flush_navigation_input(self):
        pan = self._pending_pan
        zoom_log = self._pending_zoom_log
        zoom_position = self._pending_zoom_position
        self._pending_pan = QPointF()
        self._pending_zoom_log = 0.0
        if pan.x() or pan.y():
            self._pan_by(pan)
        if zoom_log:
            self._zoom_by(math.exp(max(-20.0, min(20.0, zoom_log))), zoom_position)

    def set_region_selection_mode(self, enabled: bool):
        self.region_selection_mode = enabled
        self._region_start = None
        if self._region_preview is not None:
            self.scene().removeItem(self._region_preview)
            self._region_preview = None
        self.setCursor(Qt.CursorShape.CrossCursor if enabled else Qt.CursorShape.ArrowCursor)

    def set_calibration_pick_slot(self, slot: int | None):
        self._calibration_pick_slot = slot
        if slot is not None:
            self.setCursor(Qt.CursorShape.CrossCursor)
        elif not self.region_selection_mode and not self._pan:
            self.setCursor(Qt.CursorShape.ArrowCursor)

    PINCH_GAIN = 1.6

    def viewportEvent(self, event):
        if not _PERF_LOG:
            return super().viewportEvent(event)
        started = time.perf_counter()
        result = super().viewportEvent(event)
        elapsed = (time.perf_counter() - started) * 1000
        if elapsed >= 2.0 and event.type() != QEvent.Type.Paint:
            _PERF_LOG.write(f"{time.time():.3f}\tevent:{event.type().name}\t{elapsed:.2f}\n")
            _PERF_LOG.flush()
        return result

    @staticmethod
    def _dropped_cad_path(event):
        mime = event.mimeData()
        if mime is None or not mime.hasUrls():
            return None
        for url in mime.urls():
            path = url.toLocalFile()
            if path and Path(path).suffix.lower() in (".dxf", ".dwg"):
                return path
        return None

    def dragEnterEvent(self, event):
        if self.file_drop_callback is not None and self._dropped_cad_path(event):
            event.acceptProposedAction()
        else:
            super().dragEnterEvent(event)

    def dragMoveEvent(self, event):
        if self.file_drop_callback is not None and self._dropped_cad_path(event):
            event.acceptProposedAction()
        else:
            super().dragMoveEvent(event)

    def dropEvent(self, event):
        path = self._dropped_cad_path(event) if self.file_drop_callback is not None else None
        if path:
            event.acceptProposedAction()
            self.file_drop_callback(path)
        else:
            super().dropEvent(event)

    def drawForeground(self, painter, rect):
        super().drawForeground(painter, rect)
        if not self.empty_hint:
            return
        painter.save()
        painter.resetTransform()
        font = painter.font()
        font.setPointSizeF(max(font.pointSizeF(), 10.0) * 1.35)
        painter.setFont(font)
        painter.setPen(QColor("#9aa7b4"))
        painter.drawText(self.viewport().rect().adjusted(40, 40, -40, -40),
                         int(Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap), self.empty_hint)
        painter.restore()

    def paintEvent(self, event):
        # Level of detail for text: decided once per zoom level, before Qt
        # walks the scene, so sub-pixel labels never reach the painter.
        callback = self.scale_changed_callback
        if callback:
            transform = self.transform()
            callback(math.hypot(transform.m11(), transform.m12()))
        started = time.perf_counter() if _PERF_LOG else 0.0
        super().paintEvent(event)
        if _PERF_LOG:
            transform = self.transform()
            _PERF_LOG.write(f"{time.time():.3f}\tpaint\t{(time.perf_counter() - started) * 1000:.2f}\t"
                            f"{math.hypot(transform.m11(), transform.m12()):.6g}\n")
            _PERF_LOG.flush()
        callback = self.first_paint_callback
        if callback:
            self.first_paint_callback = None
            callback()

    def wheelEvent(self, event):
        pixels = event.pixelDelta()
        device = event.device()
        phase = event.phase()
        phased_scroll = phase in {
            Qt.ScrollPhase.ScrollBegin, Qt.ScrollPhase.ScrollUpdate,
            Qt.ScrollPhase.ScrollEnd, Qt.ScrollPhase.ScrollMomentum,
        }
        if (not pixels.isNull() and
                ((device is not None and device.type() == QInputDevice.DeviceType.TouchPad) or phased_scroll)):
            self._queue_pan(QPointF(pixels))
            event.accept()
            return
        angle = event.angleDelta().y()
        if angle:
            # One conventional wheel notch (120 units) gives a 1.2x step;
            # partial/high-resolution wheel events remain smooth.
            factor = math.pow(1.2, max(-20.0, min(20.0, angle / 120.0)))
            if phased_scroll:
                self._queue_zoom(factor, event.position())
            else:
                self._zoom_by(factor, event.position())
        else:
            if pixels.isNull():
                event.ignore()
                return
            # macOS two-finger scrolling produces pixel deltas. Keep it as pan;
            # pinch gestures are handled separately as native zoom gestures.
            self._queue_pan(QPointF(pixels))
        event.accept()

    def event(self, event):
        if event.type() == QEvent.Type.NativeGesture:
            gesture = event.gestureType()
            if gesture == Qt.NativeGestureType.ZoomNativeGesture:
                value = float(event.value())
                if math.isfinite(value):
                    # Native magnification is incremental on macOS. Applied
                    # in log space so pinching in and out are symmetric; the
                    # gain makes leaving a close-up of a large sheet take
                    # fewer pinches. Clamping limits one malformed event.
                    factor = max(0.5, min(2.0, math.exp(self.PINCH_GAIN * value)))
                    self._queue_zoom(factor, event.position())
                event.accept()
                return True
            if gesture == Qt.NativeGestureType.PanNativeGesture:
                delta = event.delta()
                self._queue_pan(QPointF(delta))
                event.accept()
                return True
            if gesture == Qt.NativeGestureType.SmartZoomNativeGesture:
                self.parent().fit_drawing()
                event.accept()
                return True
        return super().event(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.MiddleButton or (
            event.button() == Qt.MouseButton.LeftButton and QApplication.keyboardModifiers() & Qt.KeyboardModifier.ShiftModifier
        ):
            self._pan = True
            self._pan_pos = event.position()
            self._pan_remainder = QPointF()
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            event.accept()
            return
        if event.button() == Qt.MouseButton.LeftButton and self.region_selection_mode:
            self._region_start = self.mapToScene(event.position().toPoint())
            if self._region_preview is None:
                self._region_preview = QGraphicsRectItem()
                pen = QPen(QColor("#ff9d00"), 0, Qt.PenStyle.DashLine)
                pen.setCosmetic(True)
                self._region_preview.setPen(pen)
                self._region_preview.setBrush(Qt.BrushStyle.NoBrush)
                self._region_preview.setZValue(20)
                self.scene().addItem(self._region_preview)
            event.accept()
            return
        if event.button() == Qt.MouseButton.LeftButton and self._calibration_pick_slot is not None:
            scene_point = self.mapToScene(event.position().toPoint())
            slot = self._calibration_pick_slot
            self._calibration_pick_slot = None
            if self.calibration_pick_callback:
                self.calibration_pick_callback(slot, scene_point)
            event.accept()
            return
        if event.button() == Qt.MouseButton.LeftButton and self.select_callback:
            self.select_callback(self.mapToScene(event.position().toPoint()))
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._region_start is not None:
            current = self.mapToScene(event.position().toPoint())
            self._region_preview.setRect(QRectF(self._region_start, current).normalized())
            event.accept()
        elif self._pan:
            pos = event.position()
            delta = pos - self._pan_pos
            self._pan_pos = pos
            self._queue_pan(delta)
        else:
            if self.cursor_callback:
                self.cursor_callback(self.mapToScene(event.position().toPoint()))
            if self.calibration_hover_callback and self._calibration_pick_slot is not None:
                self.calibration_hover_callback(self.mapToScene(event.position().toPoint()))
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if self._region_start is not None and event.button() == Qt.MouseButton.LeftButton:
            end = self.mapToScene(event.position().toPoint())
            rect = QRectF(self._region_start, end).normalized()
            self._region_start = None
            if rect.width() > 0 and rect.height() > 0 and self.region_callback:
                self.region_callback((rect.left(), -rect.bottom(), rect.right(), -rect.top()))
            event.accept()
            return
        if self._pan and event.button() in (Qt.MouseButton.MiddleButton, Qt.MouseButton.LeftButton):
            self._input_flush_timer.stop()
            self._flush_navigation_input()
            self._pan = False
            self.setCursor(Qt.CursorShape.CrossCursor if self._calibration_pick_slot is not None
                           else Qt.CursorShape.ArrowCursor)
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.MiddleButton:
            self._pan = False
            self._pan_remainder = QPointF()
            self.setCursor(Qt.CursorShape.ArrowCursor)
            self.parent().fit_drawing()
            event.accept()
            return
        super().mouseDoubleClickEvent(event)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            if self._calibration_pick_slot is not None:
                self._calibration_pick_slot = None
                if self.calibration_cancel_callback:
                    self.calibration_cancel_callback()
                event.accept()
                return
            parent = self.parent()
            if parent is not None and hasattr(parent, "_cancel_active_interaction"):
                parent._cancel_active_interaction()
            event.accept()
            return
        if event.key() == Qt.Key.Key_F:
            self.parent().fit_drawing()
            return
        if event.key() in (Qt.Key.Key_Plus, Qt.Key.Key_Equal):
            self._zoom_by(1.2)
            return
        if event.key() == Qt.Key.Key_Minus:
            self._zoom_by(1 / 1.2)
            return
        super().keyPressEvent(event)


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
        self.beam_layer_suggestion = None
        self.tahmini_aks_uret = bool(tahmini_aks_uret)
        self._cancel_requested = threading.Event()
        self._temp_owner = None
        self.output_dxf_path: str | None = None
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
                            yonetmelik=self.design_code) as drawing:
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
            self.failed.emit(f"{type(exc).__name__}: {exc}")

    def release_output(self):
        if self._temp_owner is not None:
            self._temp_owner.cleanup()
            self._temp_owner = None
            self.output_dxf_path = None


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


def _load_error_text(exc: BaseException) -> str:
    """What went wrong and what to do, in the interface language; then the detail.

    The technical line is kept so a bug report still names the exception.
    """
    detail = f"{type(exc).__name__}: {exc}"
    text = str(exc)
    name = type(exc).__name__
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

    def __init__(self, file_path: str, parent=None):
        super().__init__(parent)
        self.file_path = file_path
        self._reader_owner = None
        self._cancel_requested = threading.Event()
        # Process memory added by reading this drawing (any platform).
        self.memory_increase: int | None = None

    def request_cancel(self):
        self._cancel_requested.set()

    def run(self):
        with _gc_paused():
            self._run()

    def _run(self):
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
                raise ValueError(_t("Only DXF and DWG drawings are supported"))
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
                reader_owner, read_path, reader_summary, doc = acadsharp_belge_hazirla(snapshot_path)
            if self._cancel_requested.is_set():
                if reader_owner is not None:
                    reader_owner.cleanup()
                snapshot_owner.cleanup()
                return
            if doc is None:
                from pafta.dxf_onfiltre import dxf_oku_ayiklayarak
                # Unreachable block definitions are skipped (often >90 % of a
                # sheet's size); drawn content is unchanged.
                doc, _prefilter = dxf_oku_ayiklayarak(read_path, snapshot_owner.name)
            if self._cancel_requested.is_set():
                if reader_owner is not None:
                    reader_owner.cleanup()
                snapshot_owner.cleanup()
                return
            if source_sha256(self.file_path) != source_digest or source_sha256(snapshot_path) != source_digest:
                raise RuntimeError(_t("Drawing changed while it was being loaded; loaded data was discarded"))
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
            bundle = _TemporaryOwnerBundle(snapshot_owner, reader_owner)
            self._reader_owner = bundle
            memory_after = donanim.surec_bellegi()
            if memory_before is not None and memory_after is not None:
                self.memory_increase = max(0, memory_after - memory_before)
            self.completed.emit((self.file_path, doc, bundle, reader_summary,
                                 start, _rss_bytes(), source_digest, str(snapshot_path), plans, display))
        except Exception as exc:
            if reader_owner is not None:
                reader_owner.cleanup()
            if snapshot_owner is not None:
                snapshot_owner.cleanup()
            self.failed.emit(_load_error_text(exc))

    def release_output(self):
        if self._reader_owner is not None:
            self._reader_owner.cleanup()
            self._reader_owner = None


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
    status = _tf("Pre-screen: {0}", report.fiziksel_on_kontrol_durumu or 'n/a')
    details = (_tf("{0} errors, {1} warnings, {2} notes. Counts are geometric candidates, not verified members.", severities.get('HATA', 0), severities.get('UYARI', 0), severities.get('BILGI', 0)))
    return result, status, "", details


class MainWindow(QMainWindow):
    def __init__(self, initial_file: str | None = None,
                 initial_window: tuple[float, float, float, float] | None = None,
                 *, calibration_store: CalibrationStore | None = None):
        super().__init__()
        self.setWindowTitle("Structural CAD Analyzer")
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
            "Open a structural drawing to start\n\nFile → Open DXF / DWG… (Ctrl+O), a recent file, "
            "or drag a .dxf / .dwg file here.\n\nThen choose a floor plan (or select a region) and analyse it.")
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
        self._calibration_dialog: ScaleCalibrationDialog | None = None
        self._calibration_store = calibration_store or self._default_calibration_store()
        self._calibration_overlay_items: list[Any] = []
        self._close_pending = False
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
        self._busy_stage = ""
        self._busy_started = 0.0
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
                _tf("Select the source layer used by the {0} analysis. This is independent of source-layer visibility.", label.lower())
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
        results_layout.addWidget(self.unit_warning_label)
        controls = QHBoxLayout()
        controls.setContentsMargins(0, 0, 0, 0)
        controls.setSpacing(10)
        for key, label in (("columns", _t("Columns")), ("beams", _t("Beam geometry")),
                           ("walls", _t("Wall candidates")), ("source_axes", _t("Source axes")),
                           ("estimated_axes", _t("Multi-column axis estimates")),
                           ("low_evidence_axes", _t("Low-evidence references")),
                           ("uncertain", _t("Uncertain"))):
            checkbox = QCheckBox(label)
            checkbox.setToolTip(_tf("Show or hide {0} analysis overlays; source drawing layers are controlled separately", label.lower()))
            checkbox.setChecked(key != "low_evidence_axes")
            checkbox.toggled.connect(lambda visible, category=key: self._set_analysis_category_visible(category, visible))
            controls.addWidget(checkbox)
            self._analysis_controls[key] = checkbox
        controls.addStretch(1)
        results_layout.addLayout(controls)
        self.results_filter = QLineEdit(results_panel)
        self.results_filter.setPlaceholderText(_t("Search results: label, class, handle… (Ctrl+F)"))
        self.results_filter.setClearButtonEnabled(True)
        self.results_filter.textChanged.connect(self._filter_results)
        filter_row = QHBoxLayout()
        filter_row.setContentsMargins(0, 0, 0, 0)
        filter_row.setSpacing(4)
        filter_row.addWidget(self.results_filter, 1)
        self.previous_uncertain_button = QPushButton(_t("◀ Previous uncertain"), results_panel)
        self.previous_uncertain_button.setToolTip(_t("Go to the previous uncertain item (Shift+F3)"))
        self.previous_uncertain_button.clicked.connect(lambda: self._go_to_uncertain(-1))
        self.next_uncertain_button = QPushButton(_t("Next uncertain ▶"), results_panel)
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
        icon_color = self.palette().color(self.palette().ColorRole.Text)
        open_action.setIcon(_technical_icon("open", icon_color))
        fit_action.setIcon(_technical_icon("fit", icon_color))
        zoom_in.setIcon(_technical_icon("zoom_in", icon_color))
        zoom_out.setIcon(_technical_icon("zoom_out", icon_color))
        background_action.setIcon(_technical_icon("background", icon_color))
        for action, tip in ((open_action, _t("Open DXF (Ctrl+O)")), (fit_action, _t("Fit drawing (F)")),
                            (zoom_in, _t("Zoom in (+)")), (zoom_out, _t("Zoom out (−)")),
                            (background_action, _t("Switch between light and dark work area"))):
            action.setToolTip(tip)
            action.setStatusTip(tip)
        toolbar.addAction(open_action)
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
        self.select_region_action.setIcon(_technical_icon("region", icon_color))
        self.analyze_action.setIcon(_technical_icon("analyze", icon_color))
        self.calibrate_action.setIcon(_technical_icon("scale", icon_color))
        self.reset_calibration_action.setIcon(self.style().standardIcon(self.style().StandardPixmap.SP_DialogResetButton))
        self.select_region_action.setToolTip(_t("Select analysis region (drag rectangle)"))
        self.analyze_whole_action.setIcon(_technical_icon("fit", icon_color))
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

    def _system_check_rows(self, measure: bool = True) -> list[tuple[str, str]]:
        """Hardware, measured speed and the adaptations in force."""
        import platform

        from PySide6 import __version__ as pyside_version

        def gib(value):
            return _tf("{0:.1f} GB", value / donanim.GIB) if value is not None else _t("unknown")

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
                         _tf("{0:.1f} million operations/s (compares machines only)",
                             donanim.islemci_olcumu() / 1e6)))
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
            self.statusBar().showMessage(_tf("Error log folder: {0}", folder), 15000)

    def _build_statusbar(self):
        self.coords_label = self._label(_t("X —   Y —   (raw drawing units)"))
        self.doc_label = self._label(_t("No drawing"))
        self.region_label = self._label(_t("Region: not selected"))
        self.unit_status_statusbar = self._label(_t("UNIT: not analyzed"))
        self.unit_status_statusbar.setMinimumWidth(260)
        self.unit_status_statusbar.setToolTip(_t("Unit selection and DXF header conflict remain visible here"))
        self.statusBar().addPermanentWidget(self.coords_label, 1)
        self.statusBar().addPermanentWidget(self.unit_status_statusbar, 1)
        self.statusBar().addPermanentWidget(self.region_label)
        self.statusBar().addPermanentWidget(self.doc_label)

    @staticmethod
    def _label(text: str):
        from PySide6.QtWidgets import QLabel

        label = QLabel(text)
        # Keep status-bar text off the window frame (left X, right file name).
        label.setContentsMargins(8, 0, 8, 0)
        return label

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
            _tf("Pick point {0}; endpoint/midpoint snaps are active. ESC cancels.", 'A' if slot == 0 else 'B'), 0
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

    def open_drawing(self, file_path: str):
        if self._calibration_dialog is not None:
            self._calibration_dialog.reject()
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
        self._load_worker = DrawingLoadWorker(file_path, self)
        self._load_worker.completed.connect(self._drawing_loaded)
        self._load_worker.failed.connect(self._drawing_load_failed)
        self._load_worker.finished.connect(self._drawing_load_finished)
        self._load_worker.start()

    def _drawing_load_failed(self, message: str):
        _message_box(QMessageBox.Icon.Critical, self, _t("CAD drawing could not be opened"), message)
        self.statusBar().showMessage(_t("CAD load failed"), 8000)

    def _drawing_load_finished(self):
        self._busy_stop()
        worker, self._load_worker = self._load_worker, None
        if worker is not None:
            worker.deleteLater()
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
        file_path, doc, reader_owner, reader_summary, start, rss_before, source_digest, snapshot_path, *rest = payload
        self._set_plan_choices(rest[0] if rest else [])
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
        self._dxf_version = str(doc.dxfversion)
        self._unit_code = doc.header.get("$INSUNITS")
        self._set_unit_status(_tf("UNIT UNVERIFIED · DXF $INSUNITS={0} ({1}); header metadata does not verify physical units", self._unit_code, _header_unit(self._unit_code)), warning=True)
        model = doc.modelspace()
        display = rest[1] if len(rest) > 1 and rest[1] is not None else _collect_display(doc)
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
        self.doc_label.setText(_tf("{0} · {1} · {2:,} displayed{3}", self._dxf_version, unit_text, len(self.records), reader_text))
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
        self.statusBar().showMessage(
            _tf("Loaded read-only · {0:.2f}s · {1} unsupported/unrendered entity instances · {2}", self._load_metrics['total_seconds'], warnings, next_step) if warnings else
            _tf("Loaded read-only · {0:.2f}s · {1}", self._load_metrics['total_seconds'], next_step)
        )
        # Region carried over from the previous window (language change).
        region, self._pending_region = self._pending_region, None
        if region is not None:
            self._region_selected(region)

    def open_dxf(self, file_path: str):
        """Backward-compatible opener; DXF and DWG sources are accepted."""
        self.open_drawing(file_path)

    def _set_plan_choices(self, plans):
        self._plan_regions = list(plans)
        self.plan_combo.clear()
        if len(self._plan_regions) < 2:
            # One plan or none: the whole-drawing / manual flow is unchanged.
            self._plan_combo_action.setVisible(False)
            return
        self.plan_combo.addItem(_tf("{0} plans found — choose…", len(self._plan_regions)), None)
        for index, plan in enumerate(self._plan_regions):
            title = (plan.baslik or "untitled").strip()
            self.plan_combo.addItem(f"{title} · {plan.kolon_adedi} col.", index)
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
        self.region_label.setText(_tf("WCS region: {0:.3f}, {1:.3f} — {2:.3f}, {3:.3f}", xmin, ymin, xmax, ymax))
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
        self._analysis_worker.completed.connect(self._analysis_completed)
        self._analysis_worker.failed.connect(self._analysis_failed)
        self._analysis_worker.cancelled.connect(self._analysis_cancelled)
        self._analysis_worker.finished.connect(self._analysis_finished)
        self._analysis_worker.stage.connect(self._analysis_stage)
        self.cancel_analysis_action.setEnabled(True)
        self._analysis_worker.release_memory_after = self._hardware.sinif == "DUSUK"
        # Few cores: the analysis yields to the window so it stays responsive.
        # Priority changes scheduling only, never the result.
        if self._hardware.cekirdek <= 4:
            self._analysis_worker.start(QThread.Priority.LowPriority)
        else:
            self._analysis_worker.start()
        self.statusBar().showMessage(_t("Analysis running in background…"))
        self._busy_start(_t("Analysis running in background…"))

    def _confirm_memory_for_analysis(self) -> bool:
        """Warn when the analysis is expected to need more memory than is free."""
        _total, free = donanim.bellek()
        shortage = donanim.analiz_bellek_uyarisi(self._drawing_memory, free)
        if shortage is None:
            return True
        need, free = shortage
        answer = _message_box(
            QMessageBox.Icon.Warning, self, _t("Low memory"),
            _tf("The analysis of this drawing is expected to need about {0:.1f} GB more memory; "
                "{1:.1f} GB is free. The computer may slow down sharply. Close other programs "
                "before continuing.\n\nStart the analysis anyway?", need / donanim.GIB, free / donanim.GIB),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        return answer == QMessageBox.StandardButton.Yes

    def _clear_analysis_output(self):
        if self._analysis_output_owner is not None:
            self._analysis_output_owner.cleanup()
        self._analysis_output_owner = None
        self._analysis_output_path = None
        if hasattr(self, "export_result_action"):
            self.export_result_action.setEnabled(False)
            self.export_table_action.setEnabled(False)

    def _export_analysis_dxf(self):
        source = self._analysis_output_path
        if not source or not Path(source).is_file() or self._last_report is None or self._last_axis_report is None:
            self.statusBar().showMessage(_t("No successful analysis result is available to export"), 6000)
            return
        default_name = Path(self._file_path or "analysis").with_suffix(".analysis.dxf").name
        target_text, _ = QFileDialog.getSaveFileName(
            self, _t("Export analysis DXF"), str(Path.home() / default_name), _t("DXF drawings (*.dxf)")
        )
        if not target_text:
            return
        target = Path(target_text).expanduser()
        if target.suffix.lower() != ".dxf":
            target = target.with_suffix(".dxf")
        if self._file_path and target.resolve() == Path(self._file_path).resolve():
            _message_box(QMessageBox.Icon.Warning, self, _t("Separate output required"), _t("The source drawing cannot be used as the analysis output target."))
            return
        temporary = None
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(prefix=f".{target.name}.", suffix=".tmp", dir=target.parent, delete=False) as stream:
                temporary = Path(stream.name)
            shutil.copyfile(source, temporary)
            os.replace(temporary, target)
            self.statusBar().showMessage(_tf("Analysis DXF exported: {0}", target), 8000)
        except OSError as exc:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
            _message_box(QMessageBox.Icon.Critical, self, _t("Export failed"), f"{type(exc).__name__}: {exc}")

    def _export_element_list(self):
        if self._last_report is None:
            self.statusBar().showMessage(_t("No successful analysis result is available to export"), 6000)
            return
        from gui.tablo import eleman_listesi_yaz
        default_name = Path(self._file_path or "analysis").with_suffix(".elements.csv").name
        target_text, _ = QFileDialog.getSaveFileName(
            self, _t("Export element list (CSV)…"), str(Path.home() / default_name), _t("CSV tables (*.csv)"))
        if not target_text:
            return
        target = Path(target_text).expanduser()
        if target.suffix.lower() != ".csv":
            target = target.with_suffix(".csv")
        try:
            count = eleman_listesi_yaz(self._last_report, target)
        except OSError as exc:
            _message_box(QMessageBox.Icon.Critical, self, _t("Export failed"), f"{type(exc).__name__}: {exc}")
            return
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
            self, _t("Export check marks (JSON)…"), str(Path.home() / f"kontrol_{digest[:12]}.json"),
            _t("JSON files (*.json)"))
        if not target_text:
            return
        target = Path(target_text).expanduser()
        if target.suffix.lower() != ".json":
            target = target.with_suffix(".json")
        data = {"surum": 1, "cizim_sha256": digest, "kayitlar": records}
        try:
            target.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        except OSError as exc:
            _message_box(QMessageBox.Icon.Critical, self, _t("Export failed"), f"{type(exc).__name__}: {exc}")
            return
        self.statusBar().showMessage(_tf("{0} check marks written to {1}", len(records), target), 8000)

    def _cancel_analysis(self):
        worker = self._analysis_worker
        if worker is None or not worker.isRunning():
            return
        worker.request_cancel()
        self.cancel_analysis_action.setEnabled(False)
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
        self.results_dock.show()
        self.statusBar().showMessage(_t("Analysis cancelled; partial output discarded"), 7000)

    def _analysis_finished(self):
        self._busy_stop()
        self.analyze_action.setEnabled(True)
        self.analyze_whole_action.setEnabled(True)
        self.cancel_analysis_action.setEnabled(False)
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
            self._append_result_row(_t("Calibration"), _t("Analysis stopped"), "CALIBRATION INVALID", "", message)
            self._set_unit_status(_t("UNIT: CALIBRATION INCONSISTENT — analysis stopped"), warning=True)
            self.statusBar().showMessage(_t("Analysis stopped: calibration references conflict or are insufficient"), 10000)
        elif "BirimBelirsizHatasi" in message:
            details = (_t("Automatic unit safety stopped the analysis. Review the source and choose an explicit unit only "
                       "when appropriate; the resulting report will retain the conflict warning. ") + message)
            self._append_result_row(_t("Unit safety"), _t("Analysis stopped"), "UNIT AMBIGUOUS", "", details)
            self._set_unit_status(_t("UNIT AMBIGUOUS — automatic analysis stopped; no unit was inferred"), warning=True)
            self.statusBar().showMessage(_t("Analysis stopped: unit could not be selected safely"), 10000)
            suggestion = getattr(self._analysis_worker, "label_scale_suggestion", None)
            if suggestion is not None:
                self.results_dock.show()
                beam = getattr(self._analysis_worker, "beam_layer_suggestion", None)
                self._offer_label_scale(suggestion, beam if beam is not None and beam.durum == "ONERI" else None)
        else:
            self._append_result_row(_t("Analysis error"), _t("No analysis result"), "ERROR", "", message)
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
        self._analysis_output_path = output_path
        self.export_result_action.setEnabled(bool(output_path and Path(output_path).is_file()))
        self.export_table_action.setEnabled(report is not None)
        self._last_report = report
        self._last_axis_report = axis_report
        self._clear_analysis_graphics()
        self.results_table.setRowCount(0)
        self._append_result_row(_t("Summary"), *_plain_summary(report))
        unit_details = (_tf("DXF $INSUNITS={0} ({1}); geometric hypothesis: {2}; analysis unit: {3}; geometry and coordinates remain {4}", report.birim_insunits_kodu, report.birim_baslik or 'unrecognized', report.birim_geometrik_adayi or 'unknown', report.birim, report.geometrik_olcu_birimi))
        if report.kalibrasyon_durumu:
            unit_details += (_tf("; custom calibration {0}: 1 {1} = {2:.12g} raw CAD units; physical scale is user-supplied, not independently verified", report.kalibrasyon_durumu, report.birim, report.olcek_ham_birim_per_birim))
        unit_details += _tf("; physical prescreen: {0}", report.fiziksel_on_kontrol_durumu)
        if report.fiziksel_on_kontrol_gerekcesi:
            unit_details += f" ({report.fiziksel_on_kontrol_gerekcesi})"
        if report.geometrik_tolerans_birim_uyarisi:
            unit_details += _tf("; geometry matching tolerances: {0}", report.geometrik_tolerans_birim_uyarisi)
        unit_status = f"{_friendly_code(report.birim_secim_kaynagi)} · {_friendly_code(report.birim_durumu)}"
        status_text = _tf("UNIT: {0} · {1} · {2}", report.birim, unit_status, unit_details)
        folded = status_text.replace("İ", "i").casefold()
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
            )),
            _t("Classification categories; not verified physical member counts"), "",
            _tf("Vertical geometry paths: {0} column-path records + {1} dedicated-wall-path records; {2} unique vertical geometries. Beam pairs {3} geometric + {4} uncertain; Axis motor separately: {5} vertical / {6} horizontal ({7})", report.kolon_sayisi, report.perde_sayisi, report.tekil_dikey_geometri_adedi, report.guvenilir_kiris_sayisi, report.belirsiz_kiris_sayisi, axis_report.dusey_aks_sayisi, axis_report.yatay_aks_sayisi, _friendly_code(getattr(axis_report, 'aks_kaynagi', '')) or _t('not reported')),
        )
        if report.analiz_bolgesi is not None:
            region = report.analiz_bolgesi
            region_display = ", ".join(_format_number(value) for value in region)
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
                overlay_path=path, overlay_category="uncertain" if is_axis_symbol or status != "GEOMETRIK_CIFT" else "beams",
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
                approximate.append(_tf("source tag {0} #{1} · detail {2}", semantic.get('etiket', ''), semantic['etiket_handle'], refs))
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
            details = (_tf("Source geometry {0}{1}; dimensions {2} raw drawing units; {3}", 'shown' if path is not None else 'not resolved in viewport', ' · four source LINEs; closed WCS contour' if is_line_loop else '', _format_dimensions(dimensions), ' · '.join(approximate) or 'no approximate label or note'))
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
            self._append_result_row(_t("Source axis"), _tf("Source axis {0:03d} · {1}", axis_index, axis.get('etiket') or 'Unlabeled'), _friendly_code(axis.get("yon", "")),
                                    ", ".join(map(str, source_handles)),
                                    _tf("WCS coordinate {0}; source geometry", _format_number(axis.get('koordinat'))),
                                    overlay_path=_axis_path(axis), overlay_category="source_axes",
                                    properties={_t("Technical axis record"): axis, _t("Axis origin"): _t("SOURCE CAD geometry")})
        for axis_index, axis in enumerate(getattr(axis_report, "tahmini_akslar", []), 1):
            low_evidence = not axis.get("varsayilan_tam_boy_gorunur", False)
            category = "low_evidence_axes" if low_evidence else "estimated_axes"
            alignment = axis.get("geometrik_hizalanma", {})
            self._append_result_row(_t("Column-center reference"), _tf("Coordinate reference {0:03d} · provisional label {1}", axis_index, axis.get('etiket_tahmini', 'Unlabeled')),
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
            self._append_result_row(_t("Unclassified source-axis geometry"), candidate.get("tur", "candidate"),
                                    _friendly_code(candidate.get("durum", "BELIRSIZ")),
                                    ", ".join(map(str, candidate.get("kaynak_handlelar", [])))
                                    or candidate.get("kaynak_handle", ""),
                                    candidate.get("gerekce", "Source geometry has not been classified as an axis"),
                                    overlay_path=_candidate_axis_path(candidate), overlay_category="uncertain",
                                    properties={_t("Technical axis candidate"): candidate})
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
        if self._region_overlay is not None:
            self._fit_view_to_bounds(self._region_overlay.sceneBoundingRect(), padding_ratio=0.04)
        else:
            self.fit_drawing()
        self._filter_results(self.results_filter.text())
        self.statusBar().showMessage(_t("Analysis complete · candidate semantics and unit warnings are shown below"), 8000)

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
            graphic = AnalysisGraphic(overlay_path, key, overlay_category, _analysis_color(overlay_category))
            control = self._analysis_controls.get(_analysis_control_key(overlay_category))
            graphic.setVisible(control.isChecked() if control is not None else True)
            self.scene.addItem(graphic)
            self._analysis_graphics[key] = graphic
            self._analysis_row_graphics[row] = key
            self._analysis_graphic_rows[key] = row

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
            item.setForeground(QColor("#2e9d4f"))
            item.setToolTip(_t("You marked this result as correct"))
        elif state == kontrol_deposu.YANLIS:
            item.setText("✗")
            item.setForeground(QColor("#d64545"))
            item.setToolTip(_t("You marked this result as wrong"))
        else:
            item.setText("")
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
        for key, value in properties.items():
            property_row = self.properties.rowCount()
            self.properties.insertRow(property_row)
            self.properties.setItem(property_row, 0, QTableWidgetItem(str(key)))
            self.properties.setItem(property_row, 1, QTableWidgetItem(_format_property(value)))
        self.props_dock.show()

    def _set_unit_status(self, text: str, warning: bool | None = None):
        """Show the unit status; ``warning`` comes from the caller's state.

        Detecting a warning from words of the translated text missed it in
        French, Italian, Spanish and Swedish (no tokens) and for an
        inconsistent calibration. The word test is kept only as a fallback.
        """
        self.unit_warning_label.setText(text)
        # Turkish capitals: "İ".casefold() is "i" + combining dot, so fold it first.
        lower = text.replace("İ", "i").casefold()
        # The engine's "no scale conflict" sentence names a conflict only to deny it.
        for negated in _NO_CONFLICT_PHRASES:
            lower = lower.replace(negated, "")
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
        style = ("QLabel { color: #7a1f00; background: #ffd8b5; padding: 3px; }" if warning else
                 "QLabel { color: palette(text); padding: 3px; }")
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
            item.setData(2, spec.color_spec)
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
            item.setData(0, {"text": spec.text, "source_handle": spec.handle or "unavailable",
                             "analysis_handle": spec.analysis_handle or _t("virtual/no handle"),
                             "entity_type": dxf_type, "layer": layer,
                             "text_height_raw": height, "rotation_degrees": spec.rotation,
                             "alignment": alignment_name, "width_factor": width_factor,
                             "oblique_degrees": spec.oblique, "generation_flags": spec.generation,
                             "insert_chain": spec.chain, "placement_id": spec.placement or "—"})
            self.scene.addItem(item)
            self._text_items_by_layer[layer].append(item)
            self._text_lod.append((height, item, layer))
            self._text_lod_dirty = True
            self._layer_counts[layer] += 1
            self._source_counts[dxf_type] += 1
        except Exception:
            self._unsupported[dxf_type] += 1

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
            item = QTreeWidgetItem(["", "", layer, f"{self._layer_counts[layer]:,}"])
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(0, Qt.CheckState.Checked)
            item.setIcon(1, _layer_swatch(color))
            item.setToolTip(0, _tf("Show/hide layer {0}", layer))
            item.setForeground(2, self.layer_tree.palette().brush(self.layer_tree.palette().ColorRole.Text))
            self.layer_tree.addTopLevelItem(item)
        self.layer_tree.blockSignals(False)
        self.layer_tree.setColumnWidth(0, 42)
        self.layer_tree.setColumnWidth(1, 23)
        self.layer_tree.setColumnWidth(2, 180)
        self._filter_layers(self.layer_filter.text())

    def showEvent(self, event):
        super().showEvent(event)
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
                spec = graphic.data(2)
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
        language; the open drawing, the view and the selected region are
        carried over. Analysis results are cleared, because the engine's
        reasons were written in the old language: analyse again.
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
        QTimer.singleShot(0, self._rebuild_in_language)

    def _rebuild_in_language(self) -> None:
        view_rect = self.view.mapToScene(self.view.viewport().rect()).boundingRect()
        view_window = (view_rect.left(), -view_rect.bottom(), view_rect.right(), -view_rect.top())
        file_path, region = self._file_path, self._region_bounds
        self._save_window_state()
        _install_qt_translation(arayuz_dili.DIL)
        replacement = MainWindow(None, view_window if file_path else None,
                                 calibration_store=self._calibration_store)
        replacement._pending_region = region
        _OPEN_WINDOWS.append(replacement)
        replacement.show()
        if file_path:
            replacement.open_drawing(file_path)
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
                _tf("\nDWG reader: ACadSharp {0}; status {1}; notices {2}; review required={3}\n", self._reader_summary.get('source_commit', ''), self._reader_summary.get('status', 'unknown'), self._reader_summary.get('warning_counts', {}), self._reader_summary.get('requires_review', False))
            )
        text = (
            _tf("File: {0}\nDXF version: {1}\n$INSUNITS raw header code: {2!r} (metadata only; no unit inference)\n\nModelspace entities: {3:,}\nDisplayed geometry instances: {4:,}\nDisplayed layers: {5}\nLoad: {6:.3f}s parse + {7:.3f}s scene build\nRSS increase / process peak: {8} / {9} MiB\n\n{10}\nDisplayed types: {11}\n\nNot rendered / unsupported counts: {12}\n\nDisplay limitations: curve tessellation is approximate; text glyphs use local system font metrics; entity linetype/lineweight and some annotative/dynamic block behavior are not fully reproduced. This is a read-only review viewport, not a CAD editor or analysis result.", Path(self._file_path).name, self._dxf_version, self._unit_code, metrics.get('modelspace_entities', 0), metrics.get('display_entities', 0), metrics.get('display_layers', 0), metrics.get('parse_seconds', 0), metrics.get('scene_seconds', 0), _rss_mib(metrics.get('rss_delta_bytes')), _rss_mib(metrics.get('peak_rss_bytes')), reader_details, type_counts, unsupported)
        )
        _message_box(QMessageBox.Icon.Information, self, _t("Drawing information"), text)

    def fit_drawing(self, bounds: QRectF | None = None):
        target = bounds or self._drawing_bounds
        self._fit_view_to_bounds(target, padding_ratio=0.025)

    def _cursor_moved(self, pos: QPointF):
        self.coords_label.setText(_tf("X {0:,.3f}   Y {1:,.3f}   (raw drawing units)", pos.x(), -pos.y()))

    def _select_at(self, point: QPointF):
        for graphic in self.scene.items(point):
            text_data = graphic.data(0)
            if isinstance(text_data, dict) and "text" in text_data:
                self._show_text_properties(text_data)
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
            self._show_properties(min(candidates, key=lambda x: x[0])[1])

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
        self.statusBar().showMessage(_tf("Selected source text · handle {0}", data.get('source_handle', 'unavailable')))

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
            _t("Source handle"): record.handle or "unavailable",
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
        self.statusBar().showMessage(_tf("Selected {0} · source handle {1}", record.entity_type, record.handle or 'unavailable'))

    # ------------------------------------------------------------- comfort
    def _busy_start(self, text: str) -> None:
        """Show elapsed seconds so a long read or analysis never looks frozen."""
        self._busy_text = text
        self._busy_stage = ""
        self._busy_started = time.monotonic()
        self._busy_timer.start()

    def _busy_stop(self) -> None:
        self._busy_timer.stop()
        self._busy_text = ""
        self._busy_stage = ""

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
        if stage:
            self.statusBar().showMessage(_tf("{0} · {1} · {2}", self._busy_text, stage, clock))
        else:
            self.statusBar().showMessage(_tf("{0} {1}", self._busy_text, clock))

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
                  _t("File"), _t("Summary"))
        self._show_help_page(_t("Quick start"), _quick_start_html(_t(
            "1. Open a DXF or DWG (Ctrl+O, Recent files, or drag it onto the window). The source is never changed.\n"
            "2. If the sheet holds several floor plans, pick one in the Plan list; otherwise use 1 · Select region "
            "and drag a rectangle around one floor plan. A file with a single plan can use Whole drawing = one plan.\n"
            "3. Press 2 · Analyze region. If the unit is unclear (e.g. a 1/50 sheet drawn in paper metres), the program "
            "offers the scale it reads from the column labels; accept it only if it matches the title block.\n"
            "4. Read the Summary row first. Double-click a result row to zoom to it; Ctrl+F searches the results.\n"
            "5. File → Export element list (CSV) gives a spreadsheet; Export analysis DXF gives the marked drawing.\n\n"
            "Every class is a candidate found from geometry and labels; an engineer checks it before use."), labels))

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
            return

    def _save_window_state(self) -> None:
        try:
            settings = arayuz_dili.ayarlar()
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
        if self._reader_tempdir is not None:
            self._reader_tempdir.cleanup()
            self._reader_tempdir = None
        self._save_window_state()
        event.accept()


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
        "source_axes": "#65a9ff",
        "estimated_axes": "#f4bd4f",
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
    try:
        number = float(value)
        return f"{number:,.{precision}f}" if math.isfinite(number) else "unavailable"
    except (TypeError, ValueError):
        return "unavailable"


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
        return {0: "unitless", 1: "inches", 2: "feet", 3: "miles", 4: "mm",
                5: "cm", 6: "m", 7: "km"}.get(int(code), "unsupported code")
    except (TypeError, ValueError):
        return "unset"


def _format_line(value: Any) -> str:
    if not _valid_line_geometry(value):
        return "unavailable"
    return (_tf("({0}, {1}) → ({2}, {3}) raw units", _format_number(value[0][0]), _format_number(value[0][1]), _format_number(value[1][0]), _format_number(value[1][1])))


def _format_dimensions(value: Any) -> str:
    if not isinstance(value, (tuple, list)) or len(value) != 2:
        return "unavailable"
    return f"{_format_number(value[0])} × {_format_number(value[1])}"


def _format_property(value: Any) -> str:
    if isinstance(value, dict):
        return "; ".join(f"{key}: {_format_property(item)}" for key, item in value.items())
    if isinstance(value, (tuple, list)):
        return "[" + ", ".join(_format_property(item) for item in value) + "]"
    if hasattr(value, "tolist"):
        try:
            return _format_property(value.tolist())
        except (ValueError, TypeError):
            pass
    if isinstance(value, float):
        return _format_number(value, 6)
    try:
        if hasattr(value, "item"):
            return _format_property(value.item())
    except (ValueError, TypeError):
        pass
    return str(value)


# Unit-status words that make the unit label a warning, in every interface
# and engine language (gui/dil.py, gui/dil_de.py, pafta/dil_en.py). Matched
# against casefolded text.
_NO_CONFLICT_PHRASES = ("ölçek çelişkisi saptanmadı", "no scale conflict detected")
_CONFLICT_TOKENS = ("conflict", "celiskili", "çelişiyor", "uyuşmuyor", "widerspr")
_AMBIGUOUS_TOKENS = ("ambiguous", "birim belirsiz", "einheit unklar")
_UNVERIFIED_TOKENS = ("not analyzed", "unverified", "analiz edilmedi", "birim doğrulanmadı",
                      "nicht analysiert", "einheit ungeprüft")
_UNIT_WARNING_TOKENS = ("conflict", "ambiguous", "celiskili", "unverified", "unresolved",
                        "çelişiyor", "uyuşmuyor", "birim belirsiz", "birim doğrulanmadı", "çözülmedi",
                        "widerspr", "einheit unklar", "ungeprüft", "ungeklärt")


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
        "D": _t("Vertical"),
        "Y": _t("Horizontal"),
        "BILGI": _t("Information"),
        # Lower-case report values shown in the results table.
        "kaynak": _t("source drawing axes"),
        "tahmin": _t("estimated from column centres"),
        "tam_icerme": _t("Whole element inside the region"),
        "tum_pafta_tasiyici_blok_duzlestirme": _t("Whole sheet; carrier blocks flattened"),
        "UYARI": _t("Warning"),
        "HATA": _t("Error"),
        "DIKEY_ELEMAN_SINIFI_BELIRSIZ": _t("Vertical-element class requires review"),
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
        "L": _t("L-shaped contour"),
        "U": _t("U-shaped contour"),
        "T": _t("T-shaped contour"),
    }


# A keyboard key as printed in the shortcut list: optional modifiers, then a
# letter, a function key, Esc or a zoom sign. Mouse actions are not keys.
_KEYCAP = re.compile(r"(?:(?:Ctrl|Strg|Shift|Alt|Cmd)\+)*(?:[A-Z]|F\d{1,2}|Esc|[+\-−])")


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


def _quick_start_html(text: str, labels: tuple[str, ...]) -> str:
    """Numbered steps and a separate note, with interface names in bold."""
    import html as _html

    names = {label.rstrip("…").strip() for label in labels if label.strip()}

    def emphasise(part: str) -> str:
        result = _html.escape(part)
        for name in sorted(names, key=len, reverse=True):
            escaped = _html.escape(name)
            pattern = r"(?<![\w>])" + re.escape(escaped) + r"(?![\w<])"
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
    return known.get(code, _friendly_code(code) + _t(": review the original source geometry and the technical details panel."))


def _entity_distance(entity: Any, point: QPointF) -> float:
    try:
        path = _entity_path(entity)
        polygons = path.toSubpathPolygons()
        return min((_path_distance(tuple(poly), point) for poly in polygons if len(poly) > 1), default=float("inf"))
    except Exception:
        return float("inf")


def _format_value(value: Any) -> str:
    if hasattr(value, "x") and hasattr(value, "y"):
        return f"({_format_number(value.x)}, {_format_number(value.y)}, {_format_number(getattr(value, 'z', 0))})"
    if isinstance(value, (tuple, list)):
        return ", ".join(_format_value(x) for x in value)
    if isinstance(value, float):
        return _format_number(value)
    return str(value)


_QT_TRANSLATOR = None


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


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=_t("Read-only desktop DXF viewer prototype"))
    parser.add_argument("file", nargs="?", help=_t("DXF file to open"))
    parser.add_argument("--window", nargs=4, type=float, metavar=("XMIN", "YMIN", "XMAX", "YMAX"),
                        help=_t("Initial raw-coordinate view window"))
    parser.add_argument("--dil", choices=arayuz_dili.DILLER,
                        help=_t("Interface language for this run (tr, en, de, fr, it, es or sv); read at start-up"))
    args = parser.parse_args(argv)
    app = QApplication(sys.argv[:1])
    app.setApplicationName("Structural CAD Analyzer")
    hata_gunlugu.kur()
    _install_qt_translation(arayuz_dili.DIL)
    _apply_theme(_saved_theme())
    window = MainWindow(args.file, tuple(args.window) if args.window else None)
    window.show()
    # First start: show the quick start once (Help menu keeps it afterwards).
    if not args.file and _first_run_pending():
        QTimer.singleShot(400, window._show_quick_start)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
