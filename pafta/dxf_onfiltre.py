"""Drop unreachable named block definitions from an ASCII DXF before parsing.

Office drawings often carry thousands of library block definitions that no
layout uses (real plan G01: 2 409 definitions, 20 reachable, 99.7 % of block
entities unused). ezdxf loads all of them; on small machines that parse is
the largest memory and time cost of opening a drawing.

The filter works on the tag text and is conservative: when in doubt a block
is kept. A named block is removed only when nothing outside unreachable
blocks refers to it by name (group code 2, or code 1 in the HEADER) or by any
handle it owns (its BLOCK_RECORD, BLOCK, member entities, ENDBLK) through a
pointer code (320-369 except the 330 owner back-pointer, 390, 480, 481,
1005). Anonymous blocks (``*D``, ``*U``, ``*T`` ...) and layout blocks are
always kept. Names are compared byte-exact with ASCII case folding (AutoCAD
stores the definition's own spelling in references). Text contents never
count as references. Binary and pre-R2000 DXF are not filtered.

The source file is never written; the result goes to a separate file.
"""
from __future__ import annotations

import math
import re
from array import array
# Bound at import: tests replace subprocess.run with fake DWG sidecars, and
# the filter's own child process must not be routed to them.
from subprocess import run as _subprocess_run
from bisect import bisect_right
from dataclasses import dataclass, field
from pathlib import Path

_ENTITY_START = re.compile(rb"(?m)^[ \t]*0\r?\n([A-Za-z_][A-Za-z0-9_]*)\r?$")
# A line "0" followed by a non-numeric line is always a real entity start
# (code lines are numeric). Inside an entity, tag pairs alternate, so a match
# is a real group code only if an even number of lines separates it from the
# entity start; ``_Hizali`` checks that. Value lines that look like codes
# (coordinates such as 320, text "340") are rejected.
# The code-line patterns start with a literal newline instead of ``^``: the
# regex engine then jumps between newlines (~40 % faster on a 66 MB sheet).
# A match that consumed the newline before a value line cannot see that
# value line, but value lines are rejected by the parity check anyway, and
# every scanned span starts at an entity's "0" line, never at a code we need.
# Checked on all 128 real sheets: summaries and outputs byte-identical.
_POINTER = re.compile(rb"(?m)\n[ \t]*(3[2-6][0-9]|390|48[01]|1005)\r?\n(?=[ \t]*([0-9A-Fa-f]+)[ \t]*\r?$)")
_NAME = re.compile(rb"(?m)\n[ \t]*(2)\r?\n(?=([^\r\n]*)\r?$)")
_HEADER_NAME = re.compile(rb"(?m)\n[ \t]*(1)\r?\n(?=([^\r\n]*)\r?$)")
_ACADVER = re.compile(rb"\$ACADVER\r?\n[ \t]*1\r?\n(AC\d{4})")
_HANDLE = re.compile(rb"(?m)\n[ \t]*(5|105)\r?\n(?=[ \t]*([0-9A-Fa-f]+)[ \t]*\r?$)")
ASGARI_KAZANC_ORANI = 0.10
_HEX = re.compile(rb"[0-9A-F]+")
_LAYOUT_BLOCK = re.compile(rb"^\*(model|paper)_space", re.IGNORECASE)


@dataclass
class OnFiltreSonucu:
    uygulandi: bool
    neden: str = ""
    blok_tanimi: int = 0
    cikarilan_blok: int = 0
    cikarilan_bayt: int = 0
    cikarilan_ornek: list[str] = field(default_factory=list)
    # Tag-level inventory of every block definition except *Model_Space and
    # *Paper_Space, counted the way ezdxf iterates a block (sub-entities
    # VERTEX/SEQEND/ATTRIB belong to their parent). Lets the DWG validation
    # compare against the source without parsing removed definitions.
    blok_tur_sayilari: dict[str, int] = field(default_factory=dict)
    blok_tanimi_sayisi: int = 0
    # Per layer, entity types and SCA-marker states found only in removed
    # definitions; layer detection keeps counting them as before.
    ayiklanan_katman_turleri: dict[bytes, set[str]] = field(default_factory=dict)
    ayiklanan_katman_isaretleri: dict[bytes, set[bool]] = field(default_factory=dict)
    # Highest handle owned by a removed definition: analysis copies allocate
    # handles above every source handle, removed ones included.
    en_yuksek_ayiklanan_handle: int = 0

    def ozet(self) -> dict:
        return {
            "uygulandi": self.uygulandi,
            "neden": self.neden,
            "blok_tanimi": self.blok_tanimi,
            "cikarilan_blok": self.cikarilan_blok,
            "cikarilan_bayt": self.cikarilan_bayt,
            "cikarilan_ornek": self.cikarilan_ornek[:10],
        }


@dataclass
class _Blok:
    ad: bytes
    bas: int
    son: int
    kayit: tuple[int, int] | None = None
    handles: set[bytes] = field(default_factory=set)


class _Hizali:
    """Tag scans that accept only matches on real group-code lines.

    Inside an entity tag pairs alternate, so a line is a group code iff an
    even number of lines separates it from the entity start. Within one scan
    the line count is carried from the previous match, so a scan is linear
    in the scanned length.
    """

    def __init__(self, text: bytes, entity_starts):
        self.text = text
        self.starts = entity_starts

    def _scan(self, pattern, start: int, end: int):
        text, starts = self.text, self.starts
        entity_end = -1
        anchor = parity = 0
        for match in pattern.finditer(text, start, end):
            pos = match.start() + 1  # the code line starts after the matched newline
            if pos >= entity_end:
                index = bisect_right(starts, pos) - 1
                anchor = starts[index] if index >= 0 else 0
                entity_end = starts[index + 1] if index + 1 < len(starts) else len(text)
                parity = 0
            parity = (parity + text.count(b"\n", anchor, pos)) & 1
            anchor = pos
            if parity == 0:
                yield match

    def pointers(self, start: int, end: int) -> set[bytes]:
        found = {m.group(2).upper().lstrip(b"0") for m in self._scan(_POINTER, start, end)
                 if m.group(1) != b"330"}
        found.discard(b"")  # null pointer
        return found

    def names(self, start: int, end: int, pattern=_NAME) -> set[bytes]:
        return {m.group(2).strip().lower() for m in self._scan(pattern, start, end)}

    def handles(self, start: int, end: int) -> set[bytes]:
        found = {m.group(2).upper().lstrip(b"0") for m in self._scan(_HANDLE, start, end)}
        found.discard(b"")
        return found

    def first(self, pattern, start: int, end: int, code: bytes | None = None) -> bytes | None:
        """First value of a group code in the entity starting at *start*.

        The defining codes (handle, owner, name, layer) sit near the entity
        start, so read a short head of exact tag pairs first; scan only if
        the head does not contain the code.
        """
        wanted = code if code is not None else _PATTERN_CODES.get(pattern)
        if wanted is not None:
            limit = min(end, start + 2048)
            lines = self.text[start:limit].split(b"\n")
            if limit < end:
                lines = lines[:-1]  # last line may be cut
            for index in range(0, len(lines) - 1, 2):
                if lines[index].strip() == wanted:
                    return lines[index + 1].strip()
            if limit >= end:
                return None
        for match in self._scan(pattern, start, end):
            if code is None or match.group(1) == code:
                return match.group(2).strip()
        return None

    def first_name(self, start: int, end: int) -> bytes | None:
        return self.first(_NAME, start, end)


_LAYER = re.compile(rb"(?m)\n[ \t]*(8)\r?\n(?=([^\r\n]*)\r?$)")
_SUB_ENTITIES = {b"VERTEX", b"SEQEND", b"ATTRIB", b"ENDBLK"}
_OWNER = re.compile(rb"(?m)\n[ \t]*(330)\r?\n(?=[ \t]*([0-9A-Fa-f]+)[ \t]*\r?$)")
_PATTERN_CODES = {_NAME: b"2", _OWNER: b"330", _LAYER: b"8"}


def kullanilmayan_bloklari_ayikla(kaynak: str | Path, hedef: str | Path,
                                  isaret: tuple[str, tuple[str, ...]] | None = None) -> OnFiltreSonucu:
    """Write *kaynak* to *hedef* without unreachable named block definitions.

    Returns a summary. When the filter does not apply (binary DXF, no BLOCKS
    section, nothing to remove) *hedef* is not written and ``uygulandi`` is
    False; the caller then reads *kaynak* unchanged.
    """
    text = Path(kaynak).read_bytes()
    if text.startswith(b"AutoCAD Binary DXF"):
        return OnFiltreSonucu(False, "binary_dxf")
    version = _ACADVER.search(text, 0, 200_000)
    if version is None or version.group(1) < b"AC1015":
        return OnFiltreSonucu(False, "surum_desteklenmiyor")

    # Compact arrays: a sheet has millions of entities, and a Python tuple per
    # entity start cost more memory than the parse it was meant to save.
    positions = array("q")
    kind_ids = array("H")
    kind_names: list[bytes] = []
    kind_index: dict[bytes, int] = {}
    for match in _ENTITY_START.finditer(text):
        kind = match.group(1)
        kid = kind_index.get(kind)
        if kid is None:
            kid = kind_index[kind] = len(kind_names)
            kind_names.append(kind)
        positions.append(match.start())
        kind_ids.append(kid)
    if not positions:
        return OnFiltreSonucu(False, "etiket_bulunamadi")
    bounds = array("q", positions)
    bounds.append(len(text))
    tags = _Hizali(text, positions)

    def starts(first: int = 0):
        for index in range(first, len(positions)):
            yield index, positions[index], kind_names[kind_ids[index]]

    blocks: list[_Blok] = []
    records: dict[bytes, tuple[int, int]] = {}
    current: _Blok | None = None
    for index, pos, kind in starts():
        end = bounds[index + 1]
        if kind == b"BLOCK":
            name = tags.first_name(pos, end)
            if name is None:
                return OnFiltreSonucu(False, "adsiz_blok")
            current = _Blok(name, pos, end)
        elif current is not None:
            current.son = end
            if kind == b"ENDBLK":
                blocks.append(current)
                current = None
        elif kind == b"BLOCK_RECORD":
            name = tags.first_name(pos, end)
            if name is not None:
                records[name.lower()] = (pos, end)
    if current is not None:
        return OnFiltreSonucu(False, "kapanmamis_blok")
    if not blocks:
        return OnFiltreSonucu(False, "blok_yok")

    for block in blocks:
        block.kayit = records.get(block.ad.lower())

    # Section spans from the entity starts already found (a regex over the
    # whole file per lookup cost ~0.1 s each on a 66 MB sheet).
    sections: dict[bytes, tuple[int, int]] = {}
    open_section: tuple[bytes, int] | None = None
    for index, pos, kind in starts():
        if kind == b"SECTION":
            name = tags.first_name(pos, bounds[index + 1])
            open_section = (name or b"", pos)
        elif kind == b"ENDSEC" and open_section is not None:
            sections[open_section[0].upper()] = (open_section[1], pos)
            open_section = None
    header_names: set[bytes] = set()
    if b"HEADER" in sections:
        header_names = tags.names(*sections[b"HEADER"], _HEADER_NAME)

    # Cheap gate before the handle analysis. Reachability by names alone, with
    # the OBJECTS section left out of the roots, can only reach fewer blocks
    # than the full analysis (handles and object references add reachability),
    # so its unreachable size is an upper bound of what can be removed.
    if (_isimle_ust_sinir(tags, blocks, sections, header_names)
            < ASGARI_KAZANC_ORANI * len(text)):
        return OnFiltreSonucu(True, "kazanc_dusuk", len(blocks))

    for block in blocks:
        block.handles = tags.handles(block.bas, block.son)
        if block.kayit is not None:
            block.handles |= tags.handles(*block.kayit)

    def always_kept(block: _Blok) -> bool:
        return bool(_LAYOUT_BLOCK.match(block.ad))

    # A handle may be claimed by several blocks when a value line looks like a
    # handle code; reaching it then keeps all of them.
    by_handle: dict[bytes, list[_Blok]] = {}
    for block in blocks:
        for handle in block.handles:
            by_handle.setdefault(handle, []).append(block)

    # Objects owned (330 chain) by a block's record or entities belong to that
    # block: e.g. SORTENTSTABLE lists the block's own entities, dynamic-block
    # graphs point into the block. Their pointers are the block's edges, not
    # roots; otherwise every block with a draw-order table looks referenced.
    extra_spans: dict[int, list[tuple[int, int]]] = {}
    object_spans: list[tuple[int, int]] = []
    handle_of_span: dict[tuple[int, int], bytes] = {}
    objects = sections.get(b"OBJECTS")
    if objects is not None:
        owner_of: dict[bytes, bytes] = {}
        spans_by_handle: dict[bytes, tuple[int, int]] = {}
        first_index = bisect_right(bounds, objects[0])
        for index, pos, kind in starts(first_index):
            if kind in (b"ENDSEC", b"EOF"):
                break
            end = bounds[index + 1]
            own = tags.first(_HANDLE, pos, end, b"5")
            owner = tags.first(_OWNER, pos, end)
            if own:
                own = own.upper().lstrip(b"0")
                spans_by_handle[own] = (pos, end)
                handle_of_span[(pos, end)] = own
                if owner:
                    owner_of[own] = owner.upper().lstrip(b"0")
        for own, span in spans_by_handle.items():
            handle, steps = own, 0
            while handle in owner_of and steps < 64:
                handle = owner_of[handle]
                steps += 1
                owners = by_handle.get(handle)
                if owners:
                    for block in owners:
                        extra_spans.setdefault(id(block), []).append(span)
                    object_spans.append(span)
                    break

    # Root references: everything outside block definitions, their records
    # and the objects they own.
    excluded = sorted([(b.bas, b.son) for b in blocks] + [b.kayit for b in blocks if b.kayit]
                      + object_spans)
    name_refs: set[bytes] = set(header_names)
    handle_refs: set[bytes] = set()
    cursor = 0
    for start, end in excluded + [(len(text), len(text))]:
        if start > cursor:
            name_refs |= tags.names(cursor, start)
            handle_refs |= tags.pointers(cursor, start)
        cursor = max(cursor, end)

    by_name = {block.ad.lower(): block for block in blocks}

    reachable: set[int] = set()
    kept_pointers: set[bytes] = set(handle_refs)
    queue = [block for block in blocks if always_kept(block)]
    queue += [by_name[name] for name in name_refs if name in by_name]
    queue += [block for handle in handle_refs for block in by_handle.get(handle, ())]
    while queue:
        block = queue.pop()
        if id(block) in reachable:
            continue
        reachable.add(id(block))
        spans = ([(block.bas, block.son)] + ([block.kayit] if block.kayit else [])
                 + extra_spans.get(id(block), []))
        for start, end in spans:
            for name in tags.names(start, end):
                target = by_name.get(name)
                if target is not None and id(target) not in reachable:
                    queue.append(target)
            for handle in tags.pointers(start, end):
                kept_pointers.add(handle)
                queue.extend(target for target in by_handle.get(handle, ())
                             if id(target) not in reachable)

    removed = [block for block in blocks if id(block) not in reachable]
    inventory: dict[str, int] = {}
    definitions = 0
    removed_ids = {id(block) for block in removed}
    layer_types: dict[bytes, set[str]] = {}
    layer_marks: dict[bytes, set[bool]] = {}
    block_index = 0
    for index, pos, kind in starts():
        # starts are ordered; walk blocks alongside them.
        while block_index < len(blocks) and blocks[block_index].son <= pos:
            block_index += 1
        if block_index >= len(blocks) or pos < blocks[block_index].bas or kind == b"BLOCK":
            continue
        block = blocks[block_index]
        if _LAYOUT_BLOCK.match(block.ad) and block.ad.lower() in (b"*model_space", b"*paper_space"):
            continue
        if kind in _SUB_ENTITIES:
            continue
        name = kind.decode("ascii").upper()
        inventory[name] = inventory.get(name, 0) + 1
        if id(block) in removed_ids:
            end = bounds[index + 1]
            layer = tags.first(_LAYER, pos, end) or b"0"
            layer_types.setdefault(layer, set()).add(kind.decode("ascii"))
            layer_marks.setdefault(layer, set()).add(_sca_isaretli(text, pos, end, isaret))
    definitions = sum(1 for block in blocks if block.ad.lower() not in (b"*model_space", b"*paper_space"))

    if not removed:
        return OnFiltreSonucu(True, "cikarilacak_blok_yok", len(blocks),
                              blok_tur_sayilari=inventory, blok_tanimi_sayisi=definitions)

    # Objects owned by a removed definition (its extension dictionary, its
    # draw-order table, dynamic-block data) go with it. Left behind they are
    # orphans whose owner no longer exists: every reader that audits the file
    # (AutoCAD AUDIT, ezdxf) reports and deletes them, and the analysis output
    # carried them (real sheet P014: SORTENTSTABLE of a removed block). A
    # removed block keeps all of its owned objects when anything that stays
    # points at one of them, so no kept pointer is left dangling.
    kept_object_spans = {span for block in blocks if id(block) in reachable
                         for span in extra_spans.get(id(block), [])}
    units = {id(block): {span for span in extra_spans.get(id(block), [])
                         if span not in kept_object_spans}
             for block in removed}
    units = {key: spans for key, spans in units.items() if spans}
    unit_handles = {key: {handle_of_span[span] for span in spans if span in handle_of_span}
                    for key, spans in units.items()}
    unit_pointers = {key: set().union(*(tags.pointers(*span) for span in spans))
                     for key, spans in units.items()}
    kept_units: set[int] = set()
    changed = True
    while changed:
        changed = False
        for key in units:
            if key not in kept_units and unit_handles[key] & kept_pointers:
                kept_units.add(key)
                kept_pointers |= unit_pointers[key]
                changed = True
    kept_unit_spans = {span for key in kept_units for span in units[key]}
    object_cut = sorted({span for key, spans in units.items() if key not in kept_units
                         for span in spans} - kept_unit_spans)

    cut = sorted([(b.bas, b.son) for b in removed] + [b.kayit for b in removed if b.kayit])
    # The gain gate counts definitions only, as before owned objects were cut.
    removed_bytes = sum(end - start for start, end in cut)
    if removed_bytes < ASGARI_KAZANC_ORANI * len(text):
        # Writing and parsing a near-identical copy costs more than it saves
        # (real sheet G02: 7 MB of 66 MB removable, +2 s, +75 MB peak).
        return OnFiltreSonucu(True, "kazanc_dusuk", len(blocks),
                              blok_tur_sayilari=inventory, blok_tanimi_sayisi=definitions)
    cut = sorted(cut + object_cut)
    removed_bytes = sum(end - start for start, end in cut)
    cut_object_handles = [handle_of_span[span] for span in object_cut if span in handle_of_span]
    with open(hedef, "wb") as out:
        cursor = 0
        for start, end in cut:
            out.write(text[cursor:start])
            cursor = end
        out.write(text[cursor:])
    return OnFiltreSonucu(
        True, "", len(blocks), len(removed), removed_bytes,
        [block.ad.decode("ascii", "replace") for block in removed[:10]],
        inventory, definitions, layer_types, layer_marks,
        max((int(h, 16) for h in [*(h for b in removed for h in b.handles), *cut_object_handles]
             if _HEX.fullmatch(h)), default=0),
    )


def _isimle_ust_sinir(tags, blocks, sections, header_names) -> int:
    objects_span = [sections[b"OBJECTS"]] if b"OBJECTS" in sections else []
    excluded = sorted([(b.bas, b.son) for b in blocks] + [b.kayit for b in blocks if b.kayit]
                      + objects_span)
    roots: set[bytes] = set(header_names)
    cursor = 0
    end_of_text = len(tags.text)
    for start, end in excluded + [(end_of_text, end_of_text)]:
        if start > cursor:
            roots |= tags.names(cursor, start)
        cursor = max(cursor, end)
    by_name = {block.ad.lower(): block for block in blocks}
    queue = [b for b in blocks if _LAYOUT_BLOCK.match(b.ad)] + [by_name[n] for n in roots if n in by_name]
    seen: set[int] = set()
    while queue:
        block = queue.pop()
        if id(block) in seen:
            continue
        seen.add(id(block))
        for name in tags.names(block.bas, block.son):
            target = by_name.get(name)
            if target is not None and id(target) not in seen:
                queue.append(target)
    return sum((b.son - b.bas) + ((b.kayit[1] - b.kayit[0]) if b.kayit else 0)
               for b in blocks if id(b) not in seen)


def _isaret_tanimi() -> tuple[str, tuple[str, ...]]:
    from pafta.isaret import APPID_VARSAYILAN
    from pafta.katman import PROGRAM_ETIKETLERI
    return APPID_VARSAYILAN, tuple(PROGRAM_ETIKETLERI)


def _sca_isaretli(text: bytes, start: int, end: int,
                  isaret: tuple[str, tuple[str, ...]] | None = None) -> bool:
    """Same question as ``isaret.isaretli_mi`` for one tag span (SCA XDATA)."""
    appid, labels = isaret or _isaret_tanimi()
    if appid.encode("utf-8") not in text[start:end]:
        return False
    span = text[start:end]
    if not re.search(rb"(?m)^[ \t]*1001\r?\n" + re.escape(appid.encode("utf-8")) + rb"\r?$", span):
        return False
    return any(re.search(rb"(?m)^[ \t]*1000\r?\n" + re.escape(label.encode("utf-8")) + rb"\r?$", span)
               for label in labels)


def _json_sonuc(sonuc: OnFiltreSonucu) -> str:
    import json
    data = sonuc.ozet()
    data.update(
        cikarilan_ornek=sonuc.cikarilan_ornek,
        blok_tur_sayilari=sonuc.blok_tur_sayilari,
        blok_tanimi_sayisi=sonuc.blok_tanimi_sayisi,
        ayiklanan_katman_turleri={k.decode("latin-1"): sorted(v)
                                  for k, v in sonuc.ayiklanan_katman_turleri.items()},
        ayiklanan_katman_isaretleri={k.decode("latin-1"): sorted(v)
                                     for k, v in sonuc.ayiklanan_katman_isaretleri.items()},
        en_yuksek_ayiklanan_handle=sonuc.en_yuksek_ayiklanan_handle,
    )
    return json.dumps(data)


def _sonuc_json(text: str) -> OnFiltreSonucu:
    import json
    data = json.loads(text)
    return OnFiltreSonucu(
        data["uygulandi"], data["neden"], data["blok_tanimi"], data["cikarilan_blok"],
        data["cikarilan_bayt"], data["cikarilan_ornek"], data["blok_tur_sayilari"],
        data["blok_tanimi_sayisi"],
        {k.encode("latin-1"): set(v) for k, v in data["ayiklanan_katman_turleri"].items()},
        {k.encode("latin-1"): set(v) for k, v in data["ayiklanan_katman_isaretleri"].items()},
        data["en_yuksek_ayiklanan_handle"],
    )


def paket_onfiltre_gorevi(args: list[str]) -> int:
    """Internal frozen-app worker; JSON is file-based (windowed stdout is None)."""
    import os
    if len(args) < 4:
        return 2
    kaynak, hedef, rapor, appid, *etiketler = args
    yollar = [Path(p) for p in (kaynak, hedef, rapor)]
    for i, bir in enumerate(yollar):
        for diger in yollar[i + 1:]:
            if bir.resolve() == diger.resolve():
                return 2
            if bir.exists() and diger.exists() and os.path.samefile(bir, diger):
                return 2
    sonuc = kullanilmayan_bloklari_ayikla(kaynak, hedef, (appid, tuple(etiketler)))
    Path(rapor).write_text(_json_sonuc(sonuc), encoding="utf-8")
    return 0


def _ayri_surecte_ayikla(kaynak, hedef, iptal_kontrol=None) -> OnFiltreSonucu:
    """Run the filter in a child process.

    Python keeps freed small-object memory; in-process, the filter's working
    set (~200 MB on a 66 MB sheet) stayed resident underneath the ezdxf parse.
    A child process returns all of it. Falls back to in-process on failure.
    """
    import subprocess
    import sys
    import tempfile
    # Import in the parent only: the standalone filter also runs with -I.
    from pafta.alt_surec import pencere_secenekleri
    from pafta.alt_surec import iptal_edilebilir_calistir
    from pafta.hata import AnalizIptalEdildi
    isaret = _isaret_tanimi()

    def calistir(command, **kwargs):
        if iptal_kontrol is None:
            return _subprocess_run(command, **kwargs)
        return iptal_edilebilir_calistir(command, timeout=kwargs["timeout"],
                                        iptal_kontrol=iptal_kontrol)

    try:
        if getattr(sys, "frozen", False):
            # sys.executable is SCA.exe, not a Python interpreter. Dispatch
            # before Qt starts; a windowed Windows EXE has no stdout stream.
            with tempfile.TemporaryDirectory(prefix="sca-onfiltre-ipc-") as ipc:
                rapor = Path(ipc) / "sonuc.json"
                calistir(
                    [sys.executable, "--onfiltre", str(kaynak), str(hedef), str(rapor),
                     isaret[0], *isaret[1]],
                    capture_output=True, text=True, timeout=600, check=True,
                    **pencere_secenekleri(),
                )
                return _sonuc_json(rapor.read_text(encoding="utf-8"))
        done = calistir(
            [sys.executable, "-I", str(Path(__file__).resolve()), str(kaynak), str(hedef),
             isaret[0], *isaret[1]],
            capture_output=True, text=True, timeout=600, check=True,
            **pencere_secenekleri(),
        )
        return _sonuc_json(done.stdout.strip().splitlines()[-1])
    except AnalizIptalEdildi:
        Path(hedef).unlink(missing_ok=True)
        raise
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, IndexError):
        Path(hedef).unlink(missing_ok=True)
        return kullanilmayan_bloklari_ayikla(kaynak, hedef, isaret)


# XDATA application ids that ezdxf itself interprets (dimension style
# overrides, MTEXT columns, hatch colours, dynamic blocks, layer standards,
# URLs, revision clouds) or that SCA writes (its own marks): always kept.
_XDATA_KORUNAN_ONEKLER = ("ACAD", "ACDB", "ACCM", "ACAE", "EZDXF", "HATCHBACKGROUNDCOLOR",
                          "PE_URL", "GRADIENTCOLOR", "REVCLOUD")


def _yabanci_xdata_suzgeci(etiketler, atlanan, korunan):
    """Pass a DXF tag stream on without other applications' XDATA on drawn entities.

    Only inside the ENTITIES and BLOCKS sections: a 1001 group whose
    application id is not kept is dropped together with its 1000-1071 data
    tags; anything else ends the dropped group. Every other tag, and every
    tag outside those two sections, passes unchanged and in order.
    """
    onceki_sifir = None
    cizim_bolumu = atla = False
    for etiket in etiketler:
        kod = etiket.code
        if kod == 0:
            atla = False
            onceki_sifir = etiket.value
            yield etiket
            continue
        if kod == 2 and onceki_sifir == "SECTION":
            cizim_bolumu = etiket.value in ("ENTITIES", "BLOCKS")
        onceki_sifir = None
        if kod == 1001:
            appid = str(etiket.value)
            if cizim_bolumu and not appid.upper().startswith(korunan):
                atlanan[appid] = atlanan.get(appid, 0) + 1
                atla = True
                continue
            atla = False
        elif atla:
            if 1000 <= kod <= 1071:
                continue
            atla = False
        yield etiket


def dxf_oku(yol: str | Path, yabanci_xdata_atla: bool = False):
    """``ezdxf.readfile``; optionally without other applications' XDATA on drawn entities.

    No engine reads third-party XDATA (only SCA's own marks, and the ids ezdxf
    interprets, which are kept), and a region analysis copies entities without
    any XDATA. Some exporters attach a record to every entity (one sheet:
    155 000 entities, about a million XDATA tags, 150 MB in memory), so the
    viewer's document is read without it. The ids and counts that were not
    read are kept on the document (``_sca_atlanan_xdata``).
    """
    import struct

    import ezdxf
    try:
        doc = _dxf_oku(yol, yabanci_xdata_atla)
    except UnicodeError:
        raise
    except (struct.error, StopIteration, EOFError, IndexError, ValueError) as exc:
        # A truncated or garbled file escaped ezdxf's parser as a low-level
        # error; report it as the damaged-DXF error callers already handle.
        raise ezdxf.DXFStructureError(
            f"damaged or incomplete DXF file ({type(exc).__name__}: {exc})") from exc
    gecersiz_ekstruzyonlari_onar(doc)
    return doc


def gecersiz_ekstruzyonlari_onar(doc) -> list[str]:
    """Reset a zero-length or non-finite extrusion vector to the default (0, 0, 1).

    Every OCS conversion normalises the extrusion; a zero vector raises
    ``ZeroDivisionError`` in ezdxf. The reset is the repair ezdxf's own
    auditor and AutoCAD's AUDIT apply (the attribute is discarded). Only
    the parsed document changes; the source file is never written. The
    handles of the repaired entities are kept on the document
    (``_sca_onarilan_ekstruzyon``) for the report.
    """
    onarilan: list[str] = []
    try:
        yerlesimler = list(doc.blocks)
    except Exception:  # noqa: BLE001 - no block table: nothing to repair
        return onarilan
    for blok in yerlesimler:
        for e in blok:
            dxf = getattr(e, "dxf", None)
            if dxf is None or not dxf.hasattr("extrusion"):
                continue
            try:
                v = [float(c) for c in dxf.extrusion]
            except (TypeError, ValueError):
                v = [math.nan]
            if all(math.isfinite(c) for c in v) and any(abs(c) > 1e-12 for c in v):
                continue
            dxf.discard("extrusion")
            onarilan.append(str(dxf.get("handle", "") or ""))
    doc._sca_onarilan_ekstruzyon = onarilan
    return onarilan


def _dxf_oku(yol, yabanci_xdata_atla):
    import ezdxf
    yol = str(yol)
    if not yabanci_xdata_atla:
        return ezdxf.readfile(yol)
    from ezdxf.document import Drawing
    from ezdxf.filemanagement import dxf_file_info
    from ezdxf.lldxf.tagger import ascii_tags_loader
    from ezdxf.lldxf.validator import is_binary_dxf_file, is_dxf_file
    if is_binary_dxf_file(yol) or not is_dxf_file(yol):
        return ezdxf.readfile(yol)      # same reader and same errors as before
    from pafta.isaret import APPID_VARSAYILAN
    korunan = _XDATA_KORUNAN_ONEKLER + (APPID_VARSAYILAN.upper(),)
    atlanan: dict[str, int] = {}
    bilgi = dxf_file_info(yol)
    with open(yol, mode="rt", encoding=bilgi.encoding, errors="surrogateescape") as akis:
        doc = Drawing.load(_yabanci_xdata_suzgeci(ascii_tags_loader(akis), atlanan, korunan))
    doc.filename = yol
    doc._sca_atlanan_xdata = atlanan
    return doc


def dxf_oku_ayiklayarak(yol: str | Path, gecici_dizin: str | Path, iptal_kontrol=None,
                        yabanci_xdata_atla: bool = False):
    """Parse an ASCII DXF without its unreachable block definitions.

    Returns ``(doc, ozet)``. The filtered copy is written to *gecici_dizin*
    and deleted after parsing; the source is only read. Layer detection and
    block inventories see the removed definitions through attributes set on
    the document (``_ayiklanan_*``). ``yabanci_xdata_atla``: see :func:`dxf_oku`.
    """
    from ezdxf.lldxf.encoding import has_dxf_unicode, decode_dxf_unicode

    hedef = Path(gecici_dizin) / "sca_ayiklanmis.dxf"
    try:
        sonuc = (_ayri_surecte_ayikla(yol, hedef) if iptal_kontrol is None else
                 _ayri_surecte_ayikla(yol, hedef, iptal_kontrol=iptal_kontrol))
    except (OSError, ValueError, MemoryError) as exc:
        sonuc = OnFiltreSonucu(False, f"hata:{type(exc).__name__}")
    if not sonuc.cikarilan_blok:
        return dxf_oku(yol, yabanci_xdata_atla), sonuc
    try:
        doc = dxf_oku(hedef, yabanci_xdata_atla)
    finally:
        hedef.unlink(missing_ok=True)

    def decode(raw: bytes) -> str:
        value = raw.decode(doc.encoding or "utf-8", errors="replace").strip()
        return decode_dxf_unicode(value) if has_dxf_unicode(value) else value

    doc._ayiklanan_en_yuksek_handle = sonuc.en_yuksek_ayiklanan_handle
    doc._ayiklanan_katman_turleri = {
        decode(layer): types for layer, types in sonuc.ayiklanan_katman_turleri.items()}
    doc._ayiklanan_katman_isaretleri = {
        decode(layer): marks for layer, marks in sonuc.ayiklanan_katman_isaretleri.items()}
    removed_counts: dict[str, int] = dict(sonuc.blok_tur_sayilari)
    for block in doc.blocks:
        if block.name.casefold() in {"*model_space", "*paper_space"}:
            continue
        for entity in block:
            kind = entity.dxftype().upper()
            removed_counts[kind] = removed_counts.get(kind, 0) - 1
    doc._ayiklanan_blok_tur_sayilari = {k: v for k, v in removed_counts.items() if v > 0}
    return doc, sonuc


if __name__ == "__main__":  # child process of _ayri_surecte_ayikla
    import sys as _sys
    _sonuc = kullanilmayan_bloklari_ayikla(_sys.argv[1], _sys.argv[2],
                                           (_sys.argv[3], tuple(_sys.argv[4:])))
    print(_json_sonuc(_sonuc))
