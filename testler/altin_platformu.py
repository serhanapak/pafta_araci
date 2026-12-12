"""Exact golden digests are compared only on the platform they were recorded on.

The golden records of the walker connection (column, wall, axis) hash the
engine's complete output, floats included, bit for bit. Those floats pass
through the platform's C math library: measured 2026-12-11, ``math.sin``,
``math.cos`` and ``math.atan2`` give a different last bit on Windows (UCRT,
x86-64) than on macOS for about 4 % of inputs (sin 17/399, cos 18/399, atan2
7/399; ``hypot``, ``radians`` and ezdxf's Matrix44 products were equal). A
column centre then reads -13886.86240832504 on one and -13886.862408325036 on
the other, and every digest differs although the engine behaves the same.

The records prove that connecting the walker changed nothing; that proof is
made where they were recorded (macOS arm64, the CI macOS runner included).
The tests that compare the old reading and the walker in the same process do
not depend on recorded digests and run on every platform.
"""
import platform
import sys

import pytest

KAYIT_PLATFORMU = ("darwin", "arm64")

kayit_platformunda_mi = (sys.platform, platform.machine().lower()) == KAYIT_PLATFORMU

yalniz_kayit_platformunda = pytest.mark.skipif(
    not kayit_platformunda_mi,
    reason="exact golden digests depend on the platform's libm (last-bit sin/cos/atan2 "
           "differences, see testler/altin_platformu.py); recorded on macOS arm64",
)
