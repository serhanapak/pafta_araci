"""Pinned SCA-003 regressions: two independently fragmented beam boundaries."""
import math

import pytest

from tools.kiris_audit import PINNED, analyze


@pytest.mark.parametrize("seed", [86, 116])
def test_independent_boundary_splits_recover_center_axis_and_all_sources(seed):
    result = analyze(seed)
    assert result["category"] == "PASS"
    assert result["centerline_error"] <= 1e-6
    assert result["section_width_cm"] == PINNED[seed]["width"]
    assert result["paired_rail_spacing"] == pytest.approx(PINNED[seed]["width"], abs=1e-9)
    assert len(result["actual_axes"]) == 1
    assert result["actual_sources"] == [result["expected_handles"]]
    assert result["confidence"] == "GEOMETRIK"
    assert result["geometry_evidence"] == "GEOMETRIK_CIFT"
    # SCA-004 context/classification stays untouched and unverified.
    assert result["label_context"] == "BELIRSIZ"
    assert result["physical_beam_verified"] is False
