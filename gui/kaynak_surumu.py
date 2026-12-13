"""Which version of a source drawing a parsed document and its results belong to.

Codex audit B2 (2026-12-13): a language change handed the parsed document and
the analysis results to the new window with the digest taken by the old
window, and the new window compared that digest with itself. A change of the
file after that single check was never seen: the old report was shown, and
could be exported, as the result of the file now on disk.

Every loaded document and every set of results therefore carries an explicit
``KaynakSurumu``: the absolute path, the SHA-256 of the content, a stat
fingerprint taken around that very hash (equal before and after it, so it
belongs to that content), the load generation and, for results, the analysis
region. The fingerprint is an O(1) check for the GUI thread; the digest is
re-computed off the GUI thread (hand-over) or at output time (export).

Limits of the stat fingerprint (the digest has none of these): on file
systems with coarse timestamps (FAT: 2 s, some network shares: 1 s) a
same-size rewrite within one tick, or a writer that restores the old times
on purpose, keeps the fingerprint; exports therefore always compare the
digest itself.
"""
from __future__ import annotations

import itertools
import os
import threading
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

from gui.calibration import source_sha256

# (st_size, st_mtime_ns, st_ctime_ns, st_ino, st_dev)
ParmakIzi = tuple[int, int, int, int, int]


class KaynakDegisti(RuntimeError):
    """The file changed while its digest was being computed."""


def parmak_izi(path: str | os.PathLike) -> ParmakIzi:
    """Stat fingerprint of a file (OSError when it is missing or unreadable)."""
    info = os.stat(path)
    return (info.st_size, info.st_mtime_ns, info.st_ctime_ns, info.st_ino, info.st_dev)


def dogrulanmis_ozet(path: str | os.PathLike) -> tuple[str, ParmakIzi]:
    """SHA-256 of a file and a fingerprint provably taken for that content.

    The file is stat'ed before and after the hash; when the two differ the
    file changed while it was read and ``KaynakDegisti`` is raised.
    """
    before = parmak_izi(path)
    digest = source_sha256(path)
    after = parmak_izi(path)
    if before != after:
        raise KaynakDegisti(str(Path(path).name))
    return digest, after


def diskteki_ozet(path: str | os.PathLike | None) -> str | None:
    """SHA-256 of the file now on disk; None when it is missing or unreadable."""
    if not path:
        return None
    try:
        return source_sha256(path)
    except OSError:
        return None


_NESIL_SAYACI = itertools.count(1)
_NESIL_KILIDI = threading.Lock()


def yeni_nesil() -> int:
    """Next load generation (one per completed fresh read, process-wide)."""
    with _NESIL_KILIDI:
        return next(_NESIL_SAYACI)


@dataclass(frozen=True)
class KaynakSurumu:
    """The version of a source file that a document or a set of results belongs to."""

    yol: str                                # absolute path of the source file
    sha256: str                             # digest of its content
    parmak_izi: ParmakIzi | None            # stat fingerprint taken with that digest
    nesil: int | None                       # load generation of the parsed document
    bolge: tuple[float, float, float, float] | None = None   # analysis region (results)

    def diskte_ayni(self) -> bool:
        """O(1): the file still has the fingerprint taken with the digest."""
        if self.parmak_izi is None:
            return False
        try:
            return parmak_izi(self.yol) == self.parmak_izi
        except OSError:
            return False

    def bolgeyle(self, bolge) -> "KaynakSurumu":
        """The same source version bound to an analysis region (None: whole drawing)."""
        return replace(self, bolge=None if bolge is None else tuple(float(v) for v in bolge))


@dataclass(frozen=True, eq=False)
class DevirPaketi:
    """A parsed drawing handed from a window to its replacement (language change).

    The receiving loader verifies ``kaynak`` against the file and the snapshot
    again before it presents anything (``gui.yukleme.DrawingLoadWorker``).
    """

    doc: Any                                # ezdxf Drawing (read-only)
    owner: Any                              # owner of the snapshot / converted DXF
    reader_summary: dict | None
    kaynak: KaynakSurumu                    # the version the document was read from
    snapshot_path: str                      # verified byte copy the analysis reads
    plans: tuple = ()

    @property
    def nesil(self) -> int | None:
        return self.kaynak.nesil
