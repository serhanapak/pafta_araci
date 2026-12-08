"""Scale calibration dialog (two-point / dimension-based calibration).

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


