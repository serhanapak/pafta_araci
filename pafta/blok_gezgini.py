"""One block walker for every consumer (docs sections 82.2 and 83.3).

NOT CONNECTED to the engines yet: it is developed and checked side by side with
the existing expansion code (``pafta.bolge._yapraklari_ac``).

Why a new walker: the existing code lets ezdxf transform nested INSERT entities
(``Insert.transform``, ``Insert.multi_insert``). That loses information an
INSERT entity cannot hold: a rotated reference inside a non-uniformly scaled
block is not a rotation plus two scales any more, and the row/column spacing of
a nested MINSERT is not scaled with its parent. This walker never transforms an
INSERT. It walks block DEFINITIONS and accumulates one 4x4 matrix per path:

    M(path) = M(innermost reference) @ ... @ M(top reference)

(ezdxf matrices act on row vectors, so the leftmost factor is applied first.)
Each leaf entity is copied once and transformed once by the accumulated
matrix. A MINSERT cell is the reference matrix followed by the cell offset,
taken in the reference's own OCS and rotated with it, before any parent.

Everything the walker does not hand over as a leaf is reported as ``Atlanan``
with a reason code and the same source identity; nothing is dropped silently.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Iterator, Optional

from ezdxf.math import Matrix44, Vec3

BIRIM = Matrix44()


@dataclass(frozen=True)
class Politika:
    """Rules applied at every nesting level (one place instead of ten)."""
    azami_derinlik: int = 16            # nested references below the top one
    olcek_alt_siniri: float = 1e-12     # |scale| below this (any axis) is not a usable reference
    tekduzelik_payi: float = 1e-9       # relative tolerance of "uniform" for the accumulated matrix
    gorunmezleri_atla: bool = True      # entities with the invisible flag (group 60) are not drawn
    kirpilmisi_atla: bool = True        # XCLIP is not applied: a clipped reference is reported, not read
    azami_hucre: int = 1_000_000        # MINSERT cells of one reference; more is reported, not expanded


VARSAYILAN = Politika()


@dataclass(frozen=True)
class Yaprak:
    """One drawable entity in WCS with where it came from."""
    nesne: object                 # transformed private copy (top-level entities: the source itself)
    tur: str                      # dxftype of the source entity
    katman: str                   # effective layer after layer-"0" inheritance
    kaynak_handle: str            # handle of the entity in its block definition (or model space)
    zincir: tuple                 # handles of the references on the path, top-level first
    yerlesim: tuple               # per reference on the path: (row, column), or None when not a MINSERT
    matris: Matrix44              # accumulated block-to-WCS matrix
    tekduze: bool                 # accumulated matrix is a similarity (angles and proportions kept)
    aynali: bool                  # accumulated matrix reverses orientation


@dataclass(frozen=True)
class Atlanan:
    """Something on the path that was not handed over, and why."""
    tur: str
    neden: str
    katman: str
    kaynak_handle: str
    zincir: tuple
    yerlesim: tuple


def matris_ozeti(m: Matrix44, pay: float = 1e-9):
    """(uniform, mirrored, usable) for the XY part of a block-to-WCS matrix.

    Uniform: the images of the block's X and Y axes have equal length and are
    perpendicular, relative to their size. Mirrored: negative orientation.
    """
    ux, uy, uz = Vec3(m.get_row(0)[:3]), Vec3(m.get_row(1)[:3]), Vec3(m.get_row(2)[:3])
    lx, ly = ux.magnitude, uy.magnitude
    if not all(math.isfinite(v) for v in (lx, ly, uz.magnitude)) or lx == 0.0 or ly == 0.0:
        return False, False, False
    olcek = max(lx, ly)
    tekduze = abs(lx - ly) <= pay * olcek and abs(ux.dot(uy)) <= pay * lx * ly
    return tekduze, ux.cross(uy).dot(uz) < 0.0, True


def hucre_matrisleri(ref, politika: Politika = VARSAYILAN):
    """[(placement, matrix)] of one reference; several entries only for a MINSERT.

    The cell offset is (column * spacing, row * spacing) in the reference's
    OCS, rotated by the reference's rotation and NOT scaled by its scale
    factors (DXF reference; ezdxf ``Insert.multi_insert`` uses the same rule).
    Cells that coincide because a spacing is zero are given once.
    Returns None when the grid is larger than the policy allows.
    """
    m = ref.matrix44()
    dxf = ref.dxf
    satir, sutun = int(dxf.get("row_count", 1) or 1), int(dxf.get("column_count", 1) or 1)
    if satir <= 1 and sutun <= 1:
        return [(None, m)]
    if satir * sutun > politika.azami_hucre:
        return None
    ocs = ref.ocs()
    donme = float(dxf.get("rotation", 0.0) or 0.0)
    rs, cs = float(dxf.get("row_spacing", 0.0) or 0.0), float(dxf.get("column_spacing", 0.0) or 0.0)
    hucreler, gorulen = [], set()
    for r in range(max(satir, 1)):
        for c in range(max(sutun, 1)):
            oteleme = Vec3(c * cs, r * rs)
            if oteleme in gorulen:
                continue
            gorulen.add(oteleme)
            if donme:
                oteleme = oteleme.rotate_deg(donme)
            hucreler.append(((r + 1, c + 1), m @ Matrix44.translate(*ocs.to_wcs(oteleme))))
    return hucreler


def _handle(entity) -> str:
    kaynak = getattr(entity, "source_of_copy", None) or entity
    return str(kaynak.dxf.get("handle", "") or "")


def _kirpilmis(ref):
    """True / False, or None when the clip state cannot be read."""
    try:
        from ezdxf.xclip import XClip
        return bool(XClip(ref).has_clipping_path)
    except Exception:  # noqa: BLE001 - an unreadable clip is reported by the caller, never assumed absent
        return None


def _olcek_gecerli(ref, alt_sinir: float) -> bool:
    try:
        degerler = [float(ref.dxf.get(ad, 1.0)) for ad in ("xscale", "yscale", "zscale")]
    except (TypeError, ValueError):
        return False
    return all(math.isfinite(v) and abs(v) >= alt_sinir for v in degerler)


def blok_yapraklari(ref, politika: Politika = VARSAYILAN, *, ust_katman: Optional[str] = None,
                    ust_matris: Matrix44 = BIRIM) -> Iterator[object]:
    """Yield ``Yaprak`` and ``Atlanan`` for one top-level INSERT (all its MINSERT cells)."""
    katman = str(ref.dxf.get("layer", "0"))
    if katman == "0" and ust_katman:
        katman = ust_katman
    yield from _referans(ref, katman, ust_matris, (), (), (), 0, politika)


def modelspace_yapraklari(doc, politika: Politika = VARSAYILAN) -> Iterator[object]:
    """Every model-space entity: plain entities as they are, references expanded."""
    for entity in doc.modelspace():
        if entity.dxftype() == "INSERT":
            yield from blok_yapraklari(entity, politika)
            continue
        katman = str(entity.dxf.get("layer", "0"))
        if politika.gorunmezleri_atla and int(entity.dxf.get("invisible", 0) or 0):
            yield Atlanan(entity.dxftype(), "gorunmez", katman, _handle(entity), (), ())
            continue
        yield Yaprak(entity, entity.dxftype(), katman, _handle(entity), (), (), BIRIM, True, False)


def _referans(ref, katman, ust_matris, zincir, yerlesim, ad_yigini, derinlik, politika):
    kimlik = _handle(ref)
    ad = str(ref.dxf.get("name", ""))

    def atla(neden):
        return Atlanan("INSERT", neden, katman, kimlik, zincir, yerlesim)

    if politika.gorunmezleri_atla and int(ref.dxf.get("invisible", 0) or 0):
        yield atla("gorunmez")
        return
    if derinlik > politika.azami_derinlik or ad in ad_yigini:
        yield atla("dongu_veya_derinlik")
        return
    if not _olcek_gecerli(ref, politika.olcek_alt_siniri):
        yield atla("olcek_gecersiz")
        return
    if politika.kirpilmisi_atla:
        kirpilmis = _kirpilmis(ref)
        if kirpilmis is None:
            yield atla("kirpma_belirsiz")
            return
        if kirpilmis:
            yield atla("xclip_desteklenmiyor")
            return
    blok = ref.block()
    if blok is None:
        yield atla("blok_tanimi_yok")
        return
    try:
        hucreler = hucre_matrisleri(ref, politika)
    except Exception:  # noqa: BLE001 - reported with the reference's identity
        yield atla("donusum_desteklenmiyor")
        return
    if hucreler is None:
        yield atla("minsert_izgarasi_cok_buyuk")
        return
    yeni_zincir = (*zincir, kimlik)
    for hucre, yerel in hucreler:
        m = yerel @ ust_matris
        tekduze, aynali, kullanilir = matris_ozeti(m, politika.tekduzelik_payi)
        yol = (*yerlesim, hucre)
        if not kullanilir:
            yield Atlanan("INSERT", "olcek_gecersiz", katman, kimlik, zincir, yol)
            continue
        yield from _etiketler(ref, hucre, yerel, hucreler[0][1], ust_matris, katman, yeni_zincir, yol,
                              tekduze, aynali, politika)
        for cocuk in blok:
            tur = cocuk.dxftype()
            cocuk_katmani = str(cocuk.dxf.get("layer", "0"))
            if cocuk_katmani == "0":
                cocuk_katmani = katman
            if tur == "INSERT":
                yield from _referans(cocuk, cocuk_katmani, m, yeni_zincir, yol, (*ad_yigini, ad),
                                     derinlik + 1, politika)
                continue
            cocuk_kimligi = _handle(cocuk)
            if politika.gorunmezleri_atla and int(cocuk.dxf.get("invisible", 0) or 0):
                yield Atlanan(tur, "gorunmez", cocuk_katmani, cocuk_kimligi, yeni_zincir, yol)
                continue
            if tur == "ATTDEF":
                # A constant definition is drawn with every reference; any other
                # definition is only a template for the reference's own ATTRIBs.
                if not getattr(cocuk, "is_const", False):
                    continue
                yield Atlanan(tur, "sabit_attdef_okunmuyor", cocuk_katmani, cocuk_kimligi, yeni_zincir, yol)
                continue
            try:
                kopya = cocuk.copy()
                kopya.set_source_of_copy(getattr(cocuk, "source_of_copy", None) or cocuk)
                kopya.transform(m)
            except Exception:  # noqa: BLE001 - e.g. an arc under non-uniform scale: reported, not approximated
                neden = "donusum_desteklenmiyor" if tekduze else "esit_olmayan_olcekte_donusturulemiyor"
                yield Atlanan(tur, neden, cocuk_katmani, cocuk_kimligi, yeni_zincir, yol)
                continue
            yield Yaprak(kopya, tur, cocuk_katmani, cocuk_kimligi, yeni_zincir, yol, m, tekduze, aynali)


def _etiketler(ref, hucre, yerel, ilk_yerel, ust_matris, katman, zincir, yol, tekduze, aynali, politika):
    """Attached ATTRIBs of a reference. They are stored in the coordinates of
    the space the reference lives in (first cell), so only the cell shift and
    the parents' matrix apply, to the insert AND the alignment point."""
    attribs = getattr(ref, "attribs", None) or ()
    if not attribs:
        return
    # shift from the first cell to this cell, in the reference's own space
    kaydirma = Vec3(yerel.get_row(3)[:3]) - Vec3(ilk_yerel.get_row(3)[:3])
    m = Matrix44.translate(*kaydirma) @ ust_matris
    for attrib in attribs:
        etiket_katmani = str(attrib.dxf.get("layer", "0"))
        if etiket_katmani == "0":
            etiket_katmani = katman
        kimlik = _handle(attrib)
        if getattr(attrib, "is_invisible", False) or (
                politika.gorunmezleri_atla and int(attrib.dxf.get("invisible", 0) or 0)):
            yield Atlanan("ATTRIB", "gorunmez", etiket_katmani, kimlik, zincir, yol)
            continue
        try:
            kopya = attrib.copy()
            kopya.set_source_of_copy(getattr(attrib, "source_of_copy", None) or attrib)
            kopya.transform(m)
        except Exception:  # noqa: BLE001
            yield Atlanan("ATTRIB", "donusum_desteklenmiyor", etiket_katmani, kimlik, zincir, yol)
            continue
        yield Yaprak(kopya, "ATTRIB", etiket_katmani, kimlik, zincir, yol, m, tekduze, aynali)
