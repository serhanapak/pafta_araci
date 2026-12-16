"""One block walker for every consumer (docs sections 82.2 and 83.3).

connected to the engines (2026-12-11): it is developed and checked side by side with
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

from ezdxf.entities import Ellipse as _Ellipse
from pafta.donusum import GECERLI, blok_icerik_kutusu, donusum_durumu
from pafta import iz as _iz
from pafta.hata import KRITIK_HATALAR as _KRITIK_HATALAR

BIRIM = Matrix44()


@dataclass(frozen=True)
class Politika:
    """Rules applied at every nesting level (one place instead of ten)."""
    azami_derinlik: int = 16            # nested references below the top one
    tekduzelik_payi: float = 1e-9       # relative tolerance of "uniform" for the accumulated matrix
    gorunmezleri_atla: bool = True      # entities with the invisible flag (group 60) are not drawn
    kirpilmisi_atla: bool = True        # XCLIP is not applied: a clipped reference is reported, not read
    azami_hucre: int = 1_000_000        # MINSERT cells of one reference; more is reported, not expanded
    azami_yaprak: int = 20_000_000      # leaves of one walk; the walk stops with a report when exceeded
    referanslari_bildir: bool = False   # also yield a ``Kap`` for every reference met (inventories count them)
    turler: Optional[frozenset] = None  # only these entity types are copied and yielded (references are always
                                        # followed); None: everything. An engine that reads one type pays for one.
    kopyasiz: bool = False              # hand over the DEFINITION entity with the accumulated matrix instead of a
                                        # transformed copy (for engines that measure in block space and in WCS
                                        # themselves). Below a clipped reference copies are still made: the clip
                                        # class needs the transformed box.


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
    kirpma: Optional[str] = None  # None: no clipped reference on the path; else the worst class of
                                  # pafta.kirpma over the clipped references (only when they are not skipped)


@dataclass(frozen=True)
class Kap:
    """A block reference met on the way (only with ``Politika.referanslari_bildir``)."""
    nesne: object
    katman: str
    kaynak_handle: str
    zincir: tuple
    yerlesim: tuple
    kirpilmis: Optional[bool] = False   # the reference carries an XCLIP (None: its clip state is unreadable)


@dataclass(frozen=True)
class Atlanan:
    """Something on the path that was not handed over, and why."""
    tur: str
    neden: str
    katman: str
    kaynak_handle: str
    zincir: tuple
    yerlesim: tuple
    nesne: object = None          # the source entity (for the consumer's own traceability record)


def _atlanan_kaydet(izl, olay, kosul=None, olculen=None, esik=None, noktalar=(), ek=None):
    """Trace record of one ``Atlanan`` (called only with an active tracer, on skip paths)."""
    izl.kaydet("gezgin", "butce" if olay.neden == "butce_asildi" else "atlanan", "elendi",
               handles=(olay.kaynak_handle, *olay.zincir), noktalar=noktalar, zincir=olay.zincir,
               kosul=kosul, olculen=olculen, esik=esik, neden=olay.neden,
               ek={"tur": olay.tur, "katman": olay.katman, "yerlesim": olay.yerlesim, **(ek or {})})


def _bildir(olay, kosul, tekduze=None):
    """``olay`` unchanged; recorded when a tracer is active (leaf skip paths only)."""
    izl = _iz.etkin()
    if izl is not None:
        _atlanan_kaydet(izl, olay, kosul=kosul, olculen=None if tekduze is None else {"tekduze": tekduze})
    return olay


def _ref_noktasi(ref, ust_matris):
    """WCS insertion point of a reference (for box targeting; traced paths only)."""
    try:
        p = ust_matris.transform(Vec3(ref.dxf.get("insert", (0, 0, 0))))
        return ((p.x, p.y),)
    except _KRITIK_HATALAR:
        raise
    except Exception:  # noqa: BLE001
        return ()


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


class _YayEsitOlmayanOlcek(Exception):
    """A bulged outline met a map that is not a similarity: read it piecewise."""


def _yayli_mi(entity):
    try:
        if entity.dxftype() == "LWPOLYLINE":
            return any(float(p[2]) != 0.0 for p in entity.get_points("xyb"))
        return any(float(v.dxf.bulge) != 0.0 for v in entity.vertices)
    except _KRITIK_HATALAR:
        raise
    except Exception:  # noqa: BLE001 - unreadable: let the normal path report it
        return False


def _cember_duzlemi_tekduze(entity, matris, xy_tekduze, pay):
    """A circle stays circular iff the map is a similarity on its own plane."""
    ocs = entity.ocs()
    if ocs.uz in ((0, 0, 1), (0, 0, -1)):
        return xy_tekduze
    u, v = matris.transform_directions((ocs.ux, ocs.uy))
    a, b = math.hypot(*u), math.hypot(*v)
    return (0.0 < a < math.inf and 0.0 < b < math.inf
            and abs(a - b) <= pay * max(a, b)
            and abs(sum((x / a) * (y / b) for x, y in zip(u, v))) <= pay)


def hucre_matrisleri(ref, politika: Politika = VARSAYILAN):
    """[(placement, matrix)] of one reference; several entries only for a MINSERT.

    Exactly ezdxf's own reading, so that every consumer sees the same cells
    with the same floats as ``Insert.multi_insert()``: a reference is an array
    only when ``Insert.mcount > 1`` (a count whose spacing is zero is one); the
    cell offset is (column * spacing, row * spacing) in the reference's OCS,
    rotated by the reference's rotation and NOT scaled; it is added to the
    insertion point before the base point is taken off; cells that coincide
    are given once. Returns None when the grid is larger than the policy
    allows, and an empty list for counts that describe no cell at all.
    """
    m = ref.matrix44()
    dxf = ref.dxf
    if ref.mcount <= 1:
        return [(None, m)]
    satir, sutun = int(dxf.row_count), int(dxf.column_count)
    if satir * sutun > politika.azami_hucre:
        return None
    ocs = ref.ocs()
    donme = dxf.rotation
    rs, cs = dxf.row_spacing, dxf.column_spacing
    nokta = Vec3(dxf.get("insert", (0, 0, 0)))
    blok = ref.block()
    taban = m.transform_direction(blok.block.dxf.base_point) if blok is not None else Vec3()
    hucreler, gorulen = [], set()
    for r in range(satir):
        for c in range(sutun):
            oteleme = Vec3(c * cs, r * rs)
            if oteleme in gorulen:
                continue
            gorulen.add(oteleme)
            if donme:
                oteleme = oteleme.rotate_deg(donme)
            hm = m.copy()
            hm.set_row(3, (ocs.to_wcs(nokta + oteleme) - taban).xyz)
            hucreler.append(((r + 1, c + 1), hm))
    return hucreler


def _handle(entity) -> str:
    kaynak = getattr(entity, "source_of_copy", None) or entity
    return str(kaynak.dxf.get("handle", "") or "")


def _kirpilmis(ref):
    """True / False, or None when the clip state cannot be read."""
    try:
        from ezdxf.xclip import XClip
        return bool(XClip(ref).has_clipping_path)
    except _KRITIK_HATALAR:
        raise
    except Exception:  # noqa: BLE001 - an unreadable clip is reported by the caller, never assumed absent
        return None


def _kirpma_yok(ref) -> bool:
    """Cheap test for the common case: no extension dictionary, hence no clip."""
    try:
        return not ref.has_extension_dict
    except _KRITIK_HATALAR:
        raise
    except Exception:  # noqa: BLE001
        return False


def _olcek_sonlu(ref) -> bool:
    try:
        degerler = [float(ref.dxf.get(ad, 1.0)) for ad in ("xscale", "yscale", "zscale")]
    except (TypeError, ValueError):
        return False
    return all(math.isfinite(v) for v in degerler)


def blok_yapraklari(ref, politika: Politika = VARSAYILAN, *, ust_katman: Optional[str] = None,
                    ust_matris: Matrix44 = BIRIM) -> Iterator[object]:
    """Yield ``Yaprak`` and ``Atlanan`` for one top-level INSERT (all its MINSERT cells)."""
    katman = str(ref.dxf.get("layer", "0"))
    if katman == "0" and ust_katman:
        katman = ust_katman
    yield from _butceli(_referans(ref, katman, ust_matris, (), (), (), 0, politika), politika, ref)


def _butceli(olaylar, politika, ref=None):
    """Stop a walk that produces more leaves than the policy allows, and say so."""
    kalan = politika.azami_yaprak
    for olay in olaylar:
        if isinstance(olay, Yaprak):
            kalan -= 1
            if kalan < 0:
                olay = Atlanan("INSERT" if ref is not None else "MODEL", "butce_asildi",
                               str(ref.dxf.get("layer", "0")) if ref is not None else "",
                               _handle(ref) if ref is not None else "", (), (), ref)
                izl = _iz.etkin()
                if izl is not None:
                    _atlanan_kaydet(izl, olay, kosul="yaprak_sayisi <= azami_yaprak",
                                    olculen=politika.azami_yaprak + 1, esik=politika.azami_yaprak)
                yield olay
                return
        yield olay


def modelspace_yapraklari(doc, politika: Politika = VARSAYILAN) -> Iterator[object]:
    """Every model-space entity: plain entities as they are, references expanded."""
    yield from _butceli(_modelspace(doc, politika), politika)


def _modelspace(doc, politika):
    for entity in doc.modelspace():
        if entity.dxftype() == "INSERT":
            yield from _referans(entity, str(entity.dxf.get("layer", "0")), BIRIM, (), (), (), 0, politika)
            continue
        katman = str(entity.dxf.get("layer", "0"))
        if politika.gorunmezleri_atla and int(entity.dxf.get("invisible", 0) or 0):
            olay = Atlanan(entity.dxftype(), "gorunmez", katman, _handle(entity), (), ())
            izl = _iz.etkin()
            if izl is not None:
                _atlanan_kaydet(izl, olay, kosul="gorunmez bayragi (grup 60) == 0", olculen=1, esik=0)
            yield olay
            continue
        yield Yaprak(entity, entity.dxftype(), katman, _handle(entity), (), (), BIRIM, True, False)


def _kirpma_sinifi(nesne, kirpmalar):
    """Worst visibility class of a WCS leaf over the clip boundaries on its path."""
    from pafta import kirpma as k

    if any(c is None for c in kirpmalar):
        return k.COZULEMEDI
    try:
        from ezdxf import bbox
        kutu = bbox.extents([nesne], fast=True)
        if not kutu.has_data:
            return k.COZULEMEDI
        dort = (kutu.extmin.x, kutu.extmin.y, kutu.extmax.x, kutu.extmax.y)
    except _KRITIK_HATALAR:
        raise
    except Exception:  # noqa: BLE001
        return k.COZULEMEDI
    siniflar = {k.kutu_durumu(dort, c) for c in kirpmalar}
    for sinif in (k.DISARIDA, k.COZULEMEDI, k.KISMEN):
        if sinif in siniflar:
            return sinif
    return k.ICERIDE


def _referans(ref, katman, ust_matris, zincir, yerlesim, ad_yigini, derinlik, politika, kirpmalar=()):
    kimlik = _handle(ref)
    ad = str(ref.dxf.get("name", ""))
    if politika.referanslari_bildir:
        yield Kap(ref, katman, kimlik, zincir, yerlesim, False if _kirpma_yok(ref) else _kirpilmis(ref))

    def atla(neden, bilgi=None, yol=None):
        # ``bilgi``: a callable giving the trace fields; evaluated only with an active tracer.
        olay = Atlanan("INSERT", neden, katman, kimlik, zincir, yerlesim if yol is None else yol, ref)
        izl = _iz.etkin()
        if izl is not None:
            _atlanan_kaydet(izl, olay, noktalar=_ref_noktasi(ref, ust_matris),
                            **({"ek": {"blok": ad}} if bilgi is None else {"ek": {"blok": ad}, **bilgi()}))
        return olay

    if politika.gorunmezleri_atla and int(ref.dxf.get("invisible", 0) or 0):
        yield atla("gorunmez", lambda: {"kosul": "gorunmez bayragi (grup 60) == 0", "olculen": 1, "esik": 0})
        return
    if derinlik > politika.azami_derinlik or ad.casefold() in ad_yigini:
        yield atla("dongu_veya_derinlik", lambda: {
            "kosul": "derinlik <= azami_derinlik ve blok adi ust zincirde yok",
            "olculen": {"derinlik": derinlik, "dongu": ad.casefold() in ad_yigini},
            "esik": politika.azami_derinlik,
            "ek": {"blok": ad, "ust_bloklar": list(ad_yigini),
                   "ayrim": "dongu" if ad.casefold() in ad_yigini else "derinlik"}})
        return
    if not _olcek_sonlu(ref):
        yield atla("olcek_gecersiz", lambda: {
            "kosul": "xscale, yscale, zscale sonlu",
            "olculen": [ref.dxf.get(a, 1.0) for a in ("xscale", "yscale", "zscale")]})
        return
    if politika.kirpilmisi_atla:
        kirpilmis = _kirpilmis(ref)
        if kirpilmis is None:
            yield atla("kirpma_belirsiz", lambda: {"kosul": "XCLIP durumu okunabilir"})
            return
        if kirpilmis:
            yield atla("xclip_desteklenmiyor", lambda: {
                "kosul": "kirpilmisi_atla: XCLIP'li referans okunmaz", "olculen": True})
            return
    elif not _kirpma_yok(ref):
        # The clipped reference is read; every leaf below it carries how it lies
        # to the boundary. The boundary is stored in the space the reference
        # lives in: the parents' matrix takes it to WCS.
        from pafta import kirpma as _k
        durum, cokgen = _k.kirpma_siniri(ref)
        if durum == _k.COZULEMEDI:
            kirpmalar = (*kirpmalar, None)
        elif cokgen is not None:
            try:
                kirpmalar = (*kirpmalar, [tuple(ust_matris.transform((x, y, 0.0)).xyz[:2]) for x, y in cokgen])
            except _KRITIK_HATALAR:
                raise
            except Exception:  # noqa: BLE001
                kirpmalar = (*kirpmalar, None)
    blok = ref.block()
    if blok is None:
        yield atla("blok_tanimi_yok", lambda: {"kosul": "blok tanimi var"})
        return
    try:
        hucreler = hucre_matrisleri(ref, politika)
    except _KRITIK_HATALAR:
        raise
    except Exception as hata:  # noqa: BLE001 - reported with the reference's identity
        # Bind the type name now: ``hata`` is unbound once the except block
        # ends, and the trace callback must not depend on when it is called.
        hata_turu = type(hata).__name__
        yield atla("donusum_desteklenmiyor", lambda: {"kosul": "hucre matrisleri hesaplanabilir",
                                                       "ek": {"blok": ad, "hata": hata_turu}})
        return
    if hucreler is None:
        yield atla("minsert_izgarasi_cok_buyuk", lambda: {
            "kosul": "satir * sutun <= azami_hucre",
            "olculen": int(ref.dxf.row_count) * int(ref.dxf.column_count), "esik": politika.azami_hucre})
        return
    if not hucreler:
        # counts that describe no cell: reported, never silent
        yield atla("donusum_desteklenmiyor", lambda: {
            "kosul": "en az bir hucre",
            "olculen": [ref.dxf.get("row_count"), ref.dxf.get("column_count")], "esik": 1})
        return
    yeni_zincir = (*zincir, kimlik)
    icerik = blok_icerik_kutusu(blok)
    for hucre, yerel in hucreler:
        # At the top level the reference's own matrix is used as it is: a
        # product with the identity would turn its negative zeros positive.
        m = yerel if ust_matris is BIRIM else yerel @ ust_matris
        tekduze, aynali, kullanilir = matris_ozeti(m, politika.tekduzelik_payi)
        yol = (*yerlesim, hucre)
        # One rule at every level, on the ACCUMULATED matrix (pafta.donusum).
        if not kullanilir or donusum_durumu(m, icerik) != GECERLI:
            yield atla("olcek_gecersiz", lambda: {
                "kosul": "birikimli matris kullanilir ve donusum_durumu == GECERLI",
                "olculen": {"kullanilir": kullanilir,
                            "donusum_durumu": donusum_durumu(m, icerik) if kullanilir else None},
                "esik": GECERLI}, yol)
            continue
        if politika.turler is None or "ATTRIB" in politika.turler:
            yield from _etiketler(ref, hucre, yerel, hucreler[0][1], ust_matris, katman, yeni_zincir, yol,
                                  tekduze, aynali, politika)
        for cocuk in blok:
            tur = cocuk.dxftype()
            cocuk_katmani = str(cocuk.dxf.get("layer", "0"))
            if cocuk_katmani == "0":
                cocuk_katmani = katman
            if tur == "INSERT":
                yield from _referans(cocuk, cocuk_katmani, m, yeni_zincir, yol, (*ad_yigini, ad.casefold()),
                                     derinlik + 1, politika, kirpmalar)
                continue
            if politika.turler is not None and tur not in politika.turler:
                continue
            cocuk_kimligi = _handle(cocuk)
            if politika.gorunmezleri_atla and int(cocuk.dxf.get("invisible", 0) or 0):
                yield _bildir(Atlanan(tur, "gorunmez", cocuk_katmani, cocuk_kimligi, yeni_zincir, yol, cocuk),
                              "gorunmez bayragi (grup 60) == 0")
                continue
            kaynak = getattr(cocuk, "source_of_copy", None) or cocuk
            if politika.kopyasiz and not kirpmalar and tur != "ATTDEF":
                yield Yaprak(cocuk, tur, cocuk_katmani, cocuk_kimligi, yeni_zincir, yol, m, tekduze, aynali)
                continue
            if tur == "ATTDEF":
                # A constant definition is drawn with every reference (once per
                # reference and cell: one physical label each); any other
                # definition is only a template for the reference's own ATTRIBs.
                if not getattr(cocuk, "is_const", False):
                    continue
                if getattr(cocuk, "is_invisible", False):
                    yield _bildir(Atlanan(tur, "gorunmez", cocuk_katmani, cocuk_kimligi, yeni_zincir, yol, cocuk),
                                  "sabit ATTDEF gorunur")
                    continue
                try:
                    metin = etiket_metni(cocuk)
                    metin.set_source_of_copy(kaynak)
                    metin.transform(m)
                except _KRITIK_HATALAR:
                    raise
                except Exception:  # noqa: BLE001
                    yield _bildir(Atlanan(tur, "donusum_desteklenmiyor", cocuk_katmani, cocuk_kimligi, yeni_zincir,
                                          yol, cocuk), "sabit ATTDEF metne cevrilip donusturulebilir", tekduze)
                    continue
                yield Yaprak(metin, tur, cocuk_katmani, cocuk_kimligi, yeni_zincir, yol, m, tekduze, aynali)
                continue
            try:
                # Choose the representation before transforming: ezdxf's
                # circle check compares lengths alone with an absolute floor.
                elips = tur in ("CIRCLE", "ARC") and not _cember_duzlemi_tekduze(
                    cocuk, m, tekduze, politika.tekduzelik_payi)
                # The same check for every other arc representation: ezdxf
                # decides "uniform" by axis lengths alone, which a rotation
                # inside a non-uniform scale can make equal (+/-45 degrees)
                # while the map is not a similarity (Gram test above).
                if not tekduze and tur in ("LWPOLYLINE", "POLYLINE") and _yayli_mi(cocuk):
                    raise _YayEsitOlmayanOlcek
                kopya = _Ellipse.from_arc(cocuk) if elips else cocuk.copy()
                if not tekduze and tur in ("HATCH", "MPOLYGON"):
                    kopya.paths.polyline_to_edge_paths(just_with_bulge=True)
                    kopya.paths.arc_edges_to_ellipse_edges()
                kopya.set_source_of_copy(kaynak)
                kopya.transform(m)
            except _KRITIK_HATALAR:
                raise
            except Exception:  # noqa: BLE001 - unsupported transformations are reported
                neden = "donusum_desteklenmiyor" if tekduze else "esit_olmayan_olcekte_donusturulemiyor"
                if tekduze or tur not in ("LWPOLYLINE", "POLYLINE"):
                    yield _bildir(Atlanan(tur, neden, cocuk_katmani, cocuk_kimligi, yeni_zincir, yol, cocuk),
                                  "kopya birikimli matrisle donusturulebilir", tekduze)
                    continue
                # A bulged outline under non-uniform scale: its straight pieces are
                # exact, its arcs are not circular any more. Every piece keeps the
                # identity of the outline it came from.
                try:
                    parcalar = list(cocuk.virtual_entities())
                except _KRITIK_HATALAR:
                    raise
                except Exception:  # noqa: BLE001
                    yield _bildir(Atlanan(tur, neden, cocuk_katmani, cocuk_kimligi, yeni_zincir, yol, cocuk),
                                  "yayli cizgi parcalara ayrilabilir", tekduze)
                    continue
                if not parcalar:
                    # e.g. a single bulged vertex: no piece at all. Reported, never lost silently.
                    yield _bildir(Atlanan(tur, neden, cocuk_katmani, cocuk_kimligi, yeni_zincir, yol, cocuk),
                                  "yayli cizgi en az bir parca verir", tekduze)
                    continue
                for parca in parcalar:
                    if parca.dxftype() == "ARC":
                        # Not a similarity here (that is why the outline was split):
                        # the arc piece is an ellipse, whatever ezdxf's length test says.
                        parca = _Ellipse.from_arc(parca)
                    parca.set_source_of_copy(kaynak)
                    try:
                        parca.transform(m)
                    except _KRITIK_HATALAR:
                        raise
                    except Exception:  # noqa: BLE001
                        try:
                            parca = _Ellipse.from_arc(parca)
                            parca.set_source_of_copy(kaynak)
                            parca.transform(m)
                        except _KRITIK_HATALAR:
                            raise
                        except Exception:  # noqa: BLE001
                            yield _bildir(Atlanan(parca.dxftype(), neden, cocuk_katmani, cocuk_kimligi, yeni_zincir,
                                                  yol, parca), "parca donusturulebilir", tekduze)
                            continue
                    yield Yaprak(parca, parca.dxftype(), cocuk_katmani, cocuk_kimligi, yeni_zincir, yol,
                                 m, tekduze, aynali, _kirpma_sinifi(parca, kirpmalar) if kirpmalar else None)
                continue
            yield Yaprak(kopya, kopya.dxftype(), cocuk_katmani, cocuk_kimligi, yeni_zincir, yol, m, tekduze, aynali,
                         _kirpma_sinifi(kopya, kirpmalar) if kirpmalar else None)


def etiket_metni(etiket):
    """A free TEXT (or MTEXT) with the content and placement of an ATTRIB/ATTDEF.

    Never ``attrib_to_text()``: that binds into the source database.
    """
    if getattr(etiket, "has_embedded_mtext_entity", False):
        return etiket.virtual_mtext_entity()
    from ezdxf.entities import Text
    from ezdxf.explode import IGNORE_FROM_ATTRIB

    degerler = etiket.dxfattribs(drop=IGNORE_FROM_ATTRIB)
    degerler.pop("handle", None)
    degerler.pop("owner", None)
    return Text.new(dxfattribs=degerler)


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
            yield _bildir(Atlanan("ATTRIB", "gorunmez", etiket_katmani, kimlik, zincir, yol, attrib),
                          "ATTRIB gorunur")
            continue
        try:
            kopya = attrib.copy()
            kopya.set_source_of_copy(getattr(attrib, "source_of_copy", None) or attrib)
            kopya.transform(m)
        except _KRITIK_HATALAR:
            raise
        except Exception:  # noqa: BLE001
            yield _bildir(Atlanan("ATTRIB", "donusum_desteklenmiyor", etiket_katmani, kimlik, zincir, yol, attrib),
                          "ATTRIB kopyasi donusturulebilir", tekduze)
            continue
        yield Yaprak(kopya, "ATTRIB", etiket_katmani, kimlik, zincir, yol, m, tekduze, aynali)


# --- The expansion every consumer of the read-only source drawing shares ------------------

# Everything is read and labelled (clip class on the leaf, references reported);
# each consumer applies its own rule to the same events. Depth as in the region builder.
ORTAK = Politika(azami_derinlik=15, gorunmezleri_atla=False, kirpilmisi_atla=False, referanslari_bildir=True,
                 azami_hucre=250_000, azami_yaprak=5_000_000)   # one reference; more is reported, never silent


def ortak_olaylar(ref, geo=None, kaydet=True):
    """Walker events of one top-level reference under ``ORTAK``; expanded once
    per source-geometry table and replayed afterwards (consumers copy before
    they edit: nothing in the list is ever changed).

    ``kaydet=False``: use a stored expansion if there is one, but do not store
    a new one. The passes over the WHOLE sheet (the ink of the drawing
    clusters, the profile's inventory) touch every reference of the sheet;
    storing their expansions kept the expanded copies of the entire sheet
    until the analysis ended (G04: 173 000 events, ~240 MB of Python memory,
    the analysis peak 1.040 -> 1.182 MB). Only the region builder stores, so
    the table holds the region's references; the result is the same either
    way (the expansion is deterministic).
    """
    katman = str(ref.dxf.get("layer", "0"))
    if geo is None or ref.is_virtual:
        return list(_butceli(_referans(ref, katman, BIRIM, (), (), (), 0, ORTAK), ORTAK, ref))
    kayit = geo.gezgin.get(id(ref))
    if kayit is not None and kayit[0] is ref:
        return kayit[1]
    olaylar = list(_butceli(_referans(ref, katman, BIRIM, (), (), (), 0, ORTAK), ORTAK, ref))
    if kaydet:
        geo.gezgin[id(ref)] = (ref, olaylar)
        geo.canli.update(id(o.nesne) for o in olaylar if isinstance(o, Yaprak))
    return olaylar


# --- Adapters: what each consumer would receive from the walker ---------------------------
#
# NOT used by the engines. Each adapter gives the walker's answer in the shape
# of one existing consumer, so old and new can be compared consumer by consumer
# before anything is connected (docs section 84.4).

def bolge_bicimi(ref, politika: Politika = VARSAYILAN):
    """(leaves, skipped) in the shape of ``pafta.bolge._yapraklari_ac``:
    leaves are ``(entity, layer, nested_chain, non_uniform)`` with the chain
    below the top-level reference; ATTRIBs are left to the annotation path."""
    yapraklar, atlananlar = [], []
    for olay in blok_yapraklari(ref, politika):
        if isinstance(olay, Atlanan):
            atlananlar.append(olay)
        elif olay.tur not in ("ATTRIB", "ATTDEF"):
            yapraklar.append((olay.nesne, olay.katman, olay.zincir[1:], not olay.tekduze))
    return yapraklar, atlananlar


def envanter_bicimi(doc, politika: Politika = VARSAYILAN):
    """Occurrences in the shape of ``pafta.profil._entity_occurrences`` plus the
    placement: ``(entity, layer, source_handle, chain, kind, placement)``."""
    for olay in modelspace_yapraklari(doc, politika):
        if isinstance(olay, Yaprak) and olay.tur not in ("ATTRIB", "ATTDEF"):
            yield (olay.nesne, olay.katman, olay.kaynak_handle, list(olay.zincir),
                   "BLOCK_CHILD" if olay.zincir else "SOURCE_ENTITY", olay.yerlesim)


def kume_murekkebi(doc, politika: Politika = VARSAYILAN):
    """Ink pieces in the shape of ``pafta.cizim_kume.cizim_parcalari`` (flat ax, ay, bx, by)."""
    from array import array
    from pafta.cizim_kume import _parcalar

    cikti = array("d")
    for olay in modelspace_yapraklari(doc, politika):
        if not isinstance(olay, Yaprak):
            continue
        for a, b in _parcalar(olay.nesne, None, [1 << 60]):
            if all(math.isfinite(v) for v in (*a, *b)):
                cikti.extend((a[0], a[1], b[0], b[1]))
    return cikti


def tasiyici_ayak_izleri(ref, kolon_katmanlari, politika: Politika = VARSAYILAN) -> int:
    """Disjoint column-layer footprints of one reference over ALL its cells
    (the container test of ``pafta.bolge.tasiyici_insert_var_mi`` sees the first cell only)."""
    from pafta.bolge import _kolon_ayak_izi_sayisi

    kolon = {str(k).upper() for k in kolon_katmanlari}
    return _kolon_ayak_izi_sayisi([o.nesne for o in blok_yapraklari(ref, politika)
                                   if isinstance(o, Yaprak) and o.tur not in ("ATTRIB", "ATTDEF")
                                   and o.katman.upper() in kolon])


# --- Engine adapters (docs section 85.5): what one engine takes from a reference ----------

def tuketici_girdisi(ref, turler, katmanlar=None, *, tek_seviye=True, politika: Politika = VARSAYILAN):
    """(taken, reported) for an engine that reads entity types ``turler`` on ``katmanlar``.

    ``tek_seviye``: the engine opens only the reference's own block; matching
    geometry further down is *reported* (the engines raise a "nested INSERT not
    resolved" finding for it), never taken. Everything the walker skipped is
    reported as well, so nothing the engine would want disappears silently.
    """
    secili = None if katmanlar is None else {str(k).upper() for k in katmanlar}
    alinan, bildirilen = [], []
    for olay in blok_yapraklari(ref, politika):
        if isinstance(olay, Atlanan):
            bildirilen.append(olay)
            continue
        if olay.tur not in turler or (secili is not None and olay.katman.upper() not in secili):
            continue
        (bildirilen if tek_seviye and len(olay.zincir) > 1 else alinan).append(olay)
    return alinan, bildirilen


def kolon_girdisi(ref, katmanlar, politika: Politika = VARSAYILAN):
    """Column engine: hatches and outlines of the reference's own block, per cell."""
    return tuketici_girdisi(ref, ("HATCH", "LWPOLYLINE", "LINE", "CIRCLE"), katmanlar, politika=politika)


def perde_girdisi(ref, katmanlar, politika: Politika = VARSAYILAN):
    """Wall engine: closed outlines and hatches of the reference's own block."""
    return tuketici_girdisi(ref, ("LWPOLYLINE", "HATCH"), katmanlar, politika=politika)


def birim_girdisi(ref, katmanlar, politika: Politika = VARSAYILAN):
    """Unit evidence: column hatches of the reference's own block, per cell."""
    return tuketici_girdisi(ref, ("HATCH",), katmanlar, politika=politika)


def kiris_girdisi(ref, katmanlar, politika: Politika = VARSAYILAN):
    """Beam engine: its source geometry at any depth (today it is only reported, with its chain)."""
    return tuketici_girdisi(ref, ("LINE", "LWPOLYLINE", "POLYLINE", "HATCH"), katmanlar, tek_seviye=False,
                            politika=politika)


def aks_girdisi(ref, katmanlar, politika: Politika = VARSAYILAN):
    """Axis reader: lines on the axis layers at any depth."""
    return tuketici_girdisi(ref, ("LINE",), katmanlar, tek_seviye=False, politika=politika)


def duzlestirilmis_kopya(doc, politika: Politika = VARSAYILAN):
    """A new drawing holding every leaf of ``doc`` as a model-space entity in WCS
    (for comparing an engine on block input with the same engine on walker output).
    Returns (drawing, {new handle: Yaprak})."""
    import ezdxf

    hedef = ezdxf.new(doc.dxfversion)
    for ad in ("$INSUNITS", "$MEASUREMENT"):
        if ad in doc.header:
            hedef.header[ad] = doc.header[ad]
    for katman in doc.layers:
        if katman.dxf.name not in hedef.layers:
            hedef.layers.add(katman.dxf.name)
    msp, kaynak = hedef.modelspace(), {}
    for olay in modelspace_yapraklari(doc, politika):
        if not isinstance(olay, Yaprak):
            continue
        kopya = olay.nesne.copy() if not olay.zincir else olay.nesne
        if olay.tur in ("ATTRIB",):
            kopya = etiket_metni(kopya)
        kopya.dxf.layer = olay.katman
        try:
            msp.add_foreign_entity(kopya, copy=False)
        except _KRITIK_HATALAR:
            raise
        except Exception:  # noqa: BLE001
            continue
        kaynak[kopya.dxf.handle] = olay
    return hedef, kaynak
