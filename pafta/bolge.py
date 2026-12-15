"""Analiz için kaynak çizime dokunmadan, tam içerilen geometriyi ayır."""
import math
from collections import Counter
from contextlib import contextmanager

import ezdxf
from ezdxf import bbox
from pafta.geometri import blok_olaylari, kaynak_geometrisi, ortak_sinir_kutusu
from ezdxf.addons import Importer
from pafta.dil import _m, _mf
from pafta.hata import AnalizIptalEdildi
from pafta import iz as _iz
from pafta.hata import KRITIK_HATALAR as _KRITIK_HATALAR, yutulan_hata as _yutulan_hata


DESTEKLENEN = {"LINE", "LWPOLYLINE", "POLYLINE", "CIRCLE", "ARC", "HATCH", "TEXT", "MTEXT"}


AZAMI_INSERT_DERINLIGI = 16


def _yalin_kopya_stratejisi():
    from ezdxf.entities.copy import CopySettings, CopyStrategy
    return CopyStrategy(CopySettings(copy_extension_dict=False, copy_xdata=False, copy_appdata=False,
                                     copy_reactors=False))


_YALIN_KOPYA = _yalin_kopya_stratejisi()


def _yapraklari_ac(ref, parent_layer, chain, non_uniform, name_stack, out,
                   skipped, discard, depth=0, annotation_out=None, iptal_kontrol=None, geo=None):
    """Expand an INSERT to WCS leaf entities, resolving nested INSERTs.

    Appends ``(leaf, effective_layer, nested_chain, non_uniform)``. Layer ``0``
    children inherit the effective layer of the enclosing INSERT at every level.
    ``nested_chain`` holds block-definition handles of nested INSERTs below the
    top-level reference. Cycles, excessive depth and clipped nested INSERTs are
    reported through ``discard`` instead of being guessed.
    """
    from ezdxf.xclip import XClip

    from pafta.blok_gezgini import etiket_metni

    if depth == 0 and not non_uniform:
        # The same test the region builder applies to a top-level reference, so
        # that every caller (container test, leaf count) takes the same path.
        try:
            ust_x, ust_y = float(ref.dxf.get("xscale", 1)), float(ref.dxf.get("yscale", 1))
            non_uniform = not math.isclose(abs(ust_x), abs(ust_y), rel_tol=1e-12, abs_tol=1e-12)
        except (TypeError, ValueError):
            pass

    if annotation_out is not None:
        # Attached attributes are already WCS at this reference level. Never
        # call attrib_to_text(): that function binds into the source database.
        for attrib_index, attrib in enumerate(ref.attribs):
            if attrib_index % 64 == 0:
                _iptal_kontrol_et(iptal_kontrol)
            if attrib.is_invisible:
                continue
            try:
                text = etiket_metni(attrib)
                text.set_source_of_copy(getattr(attrib, "source_of_copy", None) or attrib)
                layer = attrib.dxf.layer if attrib.dxf.layer != "0" else parent_layer
                annotation_out.append((text, layer, chain, non_uniform))
            except _KRITIK_HATALAR:
                raise
            except Exception:
                discard(attrib, "insert_donusumu_desteklenmiyor", chain)

    if non_uniform:
        # ezdxf transforms a nested INSERT under a non-uniform parent into
        # another INSERT, which cannot express the sheared result (a rotated
        # child comes out silently wrong), and it explodes bulged outlines
        # into pieces without a source. The whole subtree is expanded with the
        # accumulated matrix instead (pafta.blok_gezgini).
        _gezginle_ac(ref, parent_layer, chain, None, name_stack[:-1], depth, out, skipped, discard,
                     annotation_out, iptal_kontrol, kendi_etiketleri=False)
        return

    if annotation_out is not None:
        # Constant attribute definitions are drawn with every reference; ezdxf's
        # expansion leaves them out. One text per reference (and cell).
        for attdef in _sabit_etiket_tanimlari(ref):
            try:
                text = etiket_metni(attdef)
                text.set_source_of_copy(attdef)
                text.transform(ref.matrix44())
                text._sca_sabit_blok_etiketi = True
                layer = attdef.dxf.layer if attdef.dxf.layer != "0" else parent_layer
                annotation_out.append((text, layer, chain, non_uniform))
            except _KRITIK_HATALAR:
                raise
            except Exception:
                discard(attdef, "insert_donusumu_desteklenmiyor", chain)

    for child_index, child in enumerate(blok_olaylari(ref, geo, skipped)):
        if child_index % 64 == 0:
            _iptal_kontrol_et(iptal_kontrol)
        layer = child.dxf.layer if child.dxf.layer != "0" else parent_layer
        if child.dxftype() != "INSERT":
            out.append((child, layer, chain, non_uniform))
            continue
        name = str(child.dxf.name)
        if depth + 1 >= AZAMI_INSERT_DERINLIGI or name in name_stack:
            discard(child, "ic_ice_insert_dongu_veya_derinlik", chain)
            continue
        try:
            if XClip(child).has_clipping_path:
                discard(child, "ic_ice_insert_xclip_desteklenmiyor", chain)
                continue
        except _KRITIK_HATALAR:
            raise
        except Exception:
            discard(child, "ic_ice_insert_kirpma_belirsiz", chain)
            continue
        sx, sy = float(child.dxf.get("xscale", 1)), float(child.dxf.get("yscale", 1))
        # The virtual child already carries its parents' transformation, so the
        # shared rule sees the accumulated matrix (pafta.donusum).
        if not _referans_olcegi_gecerli(child, ref.doc):
            discard(child, "ic_ice_insert_olcegi_gecersiz", chain)
            continue
        nested_non_uniform = non_uniform or not math.isclose(abs(sx), abs(sy), rel_tol=1e-9)
        source = getattr(child, "source_of_copy", None)
        handle = str(source.dxf.get("handle", "")) if source is not None else ""
        if child.mcount > 1 and source is not None:
            # The cell spacing of a nested MINSERT is a length in the parent
            # block: it scales and mirrors with the parents. ezdxf keeps it
            # unscaled on the transformed reference, so the cells are placed
            # from the definition with the parents' matrix.
            _gezginle_ac(source, layer, chain, ref.matrix44(), name_stack, depth + 1, out, skipped, discard,
                         annotation_out, iptal_kontrol, kendi_etiketleri=True)
            continue
        refs = [child]
        for nested in refs:
            _yapraklari_ac(nested, layer, (*chain, handle), nested_non_uniform,
                           (*name_stack, name), out, skipped, discard, depth + 1,
                           annotation_out=annotation_out, iptal_kontrol=iptal_kontrol, geo=geo)


_GEZGIN_NEDENLERI = {
    "dongu_veya_derinlik": "ic_ice_insert_dongu_veya_derinlik",
    "xclip_desteklenmiyor": "ic_ice_insert_xclip_desteklenmiyor",
    "kirpma_belirsiz": "ic_ice_insert_kirpma_belirsiz",
    "olcek_gecersiz": "ic_ice_insert_olcegi_gecersiz",
}


def _sabit_etiket_tanimlari(ref):
    """Visible constant ATTDEFs of the block a reference shows (read once per definition)."""
    from pafta.onbellek import yuva

    try:
        blok = ref.block()
    except _KRITIK_HATALAR:
        raise
    except Exception:  # noqa: BLE001
        return ()
    if blok is None:
        return ()
    depo = yuva("bolge.sabit_etiket", None)
    if depo is None:
        # Outside an analysis block nothing is cached: the entities reference
        # their drawing, and a module-level entry would keep it alive for good.
        return tuple(e for e in blok if e.dxftype() == "ATTDEF" and getattr(e, "is_const", False)
                     and not getattr(e, "is_invisible", False))
    kayit = depo.get(id(blok))
    if kayit is None or kayit[0] is not blok:
        if len(depo) > 4096:
            depo.clear()
        kayit = depo[id(blok)] = (blok, tuple(
            e for e in blok if e.dxftype() == "ATTDEF" and getattr(e, "is_const", False)
            and not getattr(e, "is_invisible", False)))
    return kayit[1]


def _gezginle_ac(ref, katman, chain, ust_matris, ad_yigini, derinlik, out, skipped, discard,
                 annotation_out, iptal_kontrol, kendi_etiketleri):
    """Expand ``ref`` and everything below it with the shared walker, into the
    lists of ``_yapraklari_ac``. ``kendi_etiketleri``: also take the ATTRIBs
    attached to ``ref`` itself (False when the caller has read them)."""
    from pafta import blok_gezgini as bg

    politika = bg.Politika(azami_derinlik=AZAMI_INSERT_DERINLIGI - 1, gorunmezleri_atla=False)
    olaylar = bg._referans(ref, katman, ust_matris if ust_matris is not None else bg.BIRIM,
                           (), (), tuple(ad_yigini), derinlik, politika)
    atla = 0 if kendi_etiketleri else 1
    for sira, olay in enumerate(olaylar):
        if sira % 64 == 0:
            _iptal_kontrol_et(iptal_kontrol)
        zincir = (*chain, *olay.zincir[atla:])
        if isinstance(olay, bg.Atlanan):
            if olay.nesne is None:
                continue
            if olay.tur == "INSERT" and olay.neden in _GEZGIN_NEDENLERI:
                discard(olay.nesne, _GEZGIN_NEDENLERI[olay.neden], zincir)
            else:
                skipped(olay.nesne, olay.neden)
            continue
        if olay.tur in ("ATTRIB", "ATTDEF"):
            if annotation_out is None or (olay.tur == "ATTRIB" and not kendi_etiketleri and len(olay.zincir) == 1):
                continue
            try:
                text = olay.nesne if olay.tur == "ATTDEF" else bg.etiket_metni(olay.nesne)
                text.set_source_of_copy(getattr(olay.nesne, "source_of_copy", None) or olay.nesne)
                if olay.tur == "ATTDEF":
                    text._sca_sabit_blok_etiketi = True
                annotation_out.append((text, olay.katman, zincir, not olay.tekduze))
            except _KRITIK_HATALAR:
                raise
            except Exception:  # noqa: BLE001
                discard(olay.nesne, "insert_donusumu_desteklenmiyor", zincir)
            continue
        out.append((olay.nesne, olay.katman, zincir, not olay.tekduze))


def _hucrelere_ayir(entity, geo):
    """{cell: walker events} of one top-level reference (cell None when it is not a MINSERT)."""
    from pafta import blok_gezgini as bg

    hucreler = {}
    for olay in bg.ortak_olaylar(entity, geo):
        if olay.yerlesim:
            hucreler.setdefault(olay.yerlesim[0], []).append(olay)
        elif isinstance(olay, bg.Atlanan):
            # The walker did not open the reference at all (no definition, a
            # grid above the limit, an unreadable transform, the leaf budget).
            hucreler.setdefault(_ACILMADI, []).append(olay)
    return hucreler


_ACILMADI = "acilmadi"


def _gezgin_hucresi(olaylar, out, annotation_out, skipped, discard, iptal_kontrol, ic_yerlesimler=None):
    """Walker events of one cell into the region builder's lists.

    Leaves: ``(entity, layer, nested_chain, non_uniform)``. A clipped or
    unreadable nested reference is discarded as a whole (one record) and
    nothing below it is taken: XCLIP is not resolved in the region document.
    """
    from pafta import blok_gezgini as bg

    kapali = []          # (chain, placement) prefixes of nested references that are not read
    for sira, olay in enumerate(olaylar):
        if sira % 64 == 0:
            _iptal_kontrol_et(iptal_kontrol)
        if kapali and any(olay.zincir[:len(z)] == z and olay.yerlesim[:len(y)] == y for z, y in kapali):
            continue
        zincir = olay.zincir[1:]
        if isinstance(olay, bg.Kap):
            if olay.kirpilmis is not False:
                discard(olay.nesne, "ic_ice_insert_kirpma_belirsiz" if olay.kirpilmis is None
                        else "ic_ice_insert_xclip_desteklenmiyor", zincir)
                kapali.append(((*olay.zincir, olay.kaynak_handle), olay.yerlesim))
            continue
        if isinstance(olay, bg.Atlanan):
            if olay.nesne is None or (olay.tur == "ATTRIB" and olay.neden == "gorunmez"):
                continue      # a hidden attribute gets its single record from the caller
            if olay.tur == "INSERT" and olay.neden in _GEZGIN_NEDENLERI:
                discard(olay.nesne, _GEZGIN_NEDENLERI[olay.neden], zincir)
            else:
                skipped(olay.nesne, olay.neden)
            continue
        if olay.tur in ("ATTRIB", "ATTDEF"):
            try:
                text = olay.nesne if olay.tur == "ATTDEF" else bg.etiket_metni(olay.nesne)
                text.set_source_of_copy(getattr(olay.nesne, "source_of_copy", None) or olay.nesne)
                if olay.tur == "ATTDEF":
                    text._sca_sabit_blok_etiketi = True
                annotation_out.append((text, olay.katman, zincir, not olay.tekduze))
            except _KRITIK_HATALAR:
                raise
            except Exception:  # noqa: BLE001
                discard(olay.nesne, "insert_donusumu_desteklenmiyor", zincir)
            continue
        out.append((olay.nesne, olay.katman, zincir, not olay.tekduze))
        # Cells of a MINSERT below the top reference: two leaves of one
        # definition child are two physical placements (keyed by the copy).
        if ic_yerlesimler is not None and any(y is not None for y in olay.yerlesim[1:]):
            ic_yerlesimler[id(olay.nesne)] = olay.yerlesim[1:]


def _ic_yerlesimli(placement, ic):
    """Placement of a leaf below nested references: the path names every cell.

    ``ic`` is the walker's per-reference cell list below the top reference
    (None when no nested MINSERT is on the path). Row and column are those of
    the innermost MINSERT cell; the identity string keeps the whole path.
    """
    if not ic:
        return placement
    parcalar = [placement.get("yerlesim_kimligi") or "-"]
    parcalar += [f"r{y[0]}:c{y[1]}" if y is not None else "-" for y in ic]
    son = next(y for y in reversed(ic) if y is not None)
    return {"yerlesim_kimligi": "/".join(parcalar), "yerlesim_satir": son[0], "yerlesim_sutun": son[1]}


def _hucre_referanslari(entity):
    """The cells of a MINSERT as single references (``Insert.multi_insert``),
    with the alignment point of aligned ATTRIBs shifted like their insert
    point: ezdxf moves only the latter, which leaves the label of every cell
    at the first cell."""
    for hucre in entity.multi_insert():
        try:
            for asil, kopya in zip(entity.attribs, hucre.attribs):
                if asil.dxf.hasattr("align_point"):
                    kopya.dxf.align_point = asil.dxf.align_point + (kopya.dxf.insert - asil.dxf.insert)
        except _KRITIK_HATALAR:
            raise
        except Exception:  # noqa: BLE001 - the cell is still usable; its labels are checked later
            pass
        yield hucre


def _referans_olcegi_gecerli(ref, doc) -> bool:
    """Shared validity rule (pafta.donusum) for a real or virtual reference."""
    from pafta import donusum

    try:
        blok = (doc or ref.doc).blocks.get(ref.dxf.name)
        return donusum.donusum_durumu(ref.matrix44(), donusum.blok_icerik_kutusu(blok)) == donusum.GECERLI
    except _KRITIK_HATALAR:
        raise
    except Exception:  # noqa: BLE001 - unreadable: not usable
        return False


def _iptal_kontrol_et(iptal_kontrol):
    if iptal_kontrol is not None and iptal_kontrol():
        raise AnalizIptalEdildi(_m("Analiz kullanıcı tarafından iptal edildi"))


def _kolon_ayak_izi_sayisi(entities, iptal_kontrol=None):
    """Count spatially disjoint footprints (bbox overlap groups) of entities."""
    boxes = []
    for index, entity in enumerate(entities):
        if index % 128 == 0:
            _iptal_kontrol_et(iptal_kontrol)
        try:
            b = bbox.extents([entity], fast=True)
        except _KRITIK_HATALAR:
            raise
        except Exception:
            continue
        if b.has_data:
            boxes.append((b.extmin.x, b.extmin.y, b.extmax.x, b.extmax.y))
    if len(boxes) < 2:
        return len(boxes)
    span = max(max(b[2] for b in boxes) - min(b[0] for b in boxes),
               max(b[3] for b in boxes) - min(b[1] for b in boxes))
    tol = span * 1e-9
    parent = list(range(len(boxes)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    order = sorted(range(len(boxes)), key=lambda i: boxes[i][0])
    active = []
    for order_index, i in enumerate(order):
        if order_index % 128 == 0:
            _iptal_kontrol_et(iptal_kontrol)
        x0, y0, x1, y1 = boxes[i]
        active = [j for j in active if boxes[j][2] >= x0 - tol]
        for j in active:
            if boxes[j][1] <= y1 + tol and boxes[j][3] >= y0 - tol:
                parent[find(i)] = find(j)
        active.append(i)
    return len({find(i) for i in range(len(boxes))})


@contextmanager
def _kaynak_tablolari_korunur(doc, table_names):
    """Undo ezdxf Importer's writes to *source* table entries.

    ezdxf 1.4 ``Importer._duplicate_table_entry`` sets ``doc``,
    ``plotstyle_handle`` and ``material_handle`` on the source entry instead
    of the copy. The source document must stay read-only: the GUI reuses its
    parsed display document for analysis.
    """
    saved = []
    for name in table_names:
        for entry in getattr(doc.tables, name):
            attrs = tuple((key, entry.dxf.get(key)) for key in ("plotstyle_handle", "material_handle")
                          if entry.dxf.hasattr(key))
            saved.append((entry, entry.doc, attrs))
    try:
        yield
    finally:
        for entry, owner, attrs in saved:
            entry.doc = owner
            for key, value in attrs:
                entry.dxf.set(key, value)


def handle_uzayini_ayir(source, target):
    """Start target handles above every source handle.

    Analysis documents get fresh handles. Starting them at 1 made an
    analysis handle equal an unrelated source handle, so a reported handle
    could select a different object in the source drawing. Disjoint ranges
    keep every reported handle unambiguous.
    """
    highest = 0
    try:
        highest = int(str(source.header.get("$HANDSEED", "0")), 16)
    except (TypeError, ValueError):
        pass
    for handle in source.entitydb.keys():
        try:
            highest = max(highest, int(handle, 16))
        except (TypeError, ValueError):
            continue
    # Definitions dropped before parsing (pafta.dxf_onfiltre) still own
    # their handles in the source drawing.
    highest = max(highest, int(getattr(source, "_ayiklanan_en_yuksek_handle", 0) or 0))
    current = int(str(target.entitydb.handles), 16)
    start = max(current, highest + 1)
    target.entitydb.handles.reset("%X" % start)
    target._analiz_handle_tabani = start


def tasiyici_insert_var_mi(doc, kolon_katmanlari):
    """Is any modelspace INSERT a container (whole plan wrapped in a block)?

    Uses the same rule as the region builder: an INSERT whose expanded leaves
    hold two or more disjoint footprints on a column layer is not a column
    symbol. Results are cached per (block name, INSERT layer).
    """
    kolon = {x.upper() for x in (kolon_katmanlari or ["KOLON"])}
    cache = {}
    ignore = lambda *args: None
    for entity in doc.modelspace().query("INSERT"):
        key = (str(entity.dxf.name), str(entity.dxf.layer))
        hucreli = getattr(entity, "mcount", 1) > 1
        if hucreli:
            # B4: the region builder flattens EVERY cell of a MINSERT, so the
            # footprints of all cells are counted (one cell saw only one).
            d = entity.dxf
            key = (*key, int(d.row_count), int(d.column_count), float(d.row_spacing),
                   float(d.column_spacing), float(d.get("rotation", 0.0)),
                   tuple(d.get("extrusion", (0, 0, 1))))
        if key not in cache:
            if hucreli:
                from pafta import blok_gezgini as bg
                try:
                    cache[key] = bg.tasiyici_ayak_izleri(entity, kolon) >= 2
                except _KRITIK_HATALAR:
                    raise
                except Exception:
                    cache[key] = False
                if cache[key]:
                    return True
                continue
            leaves = []
            try:
                _yapraklari_ac(entity, key[1], (), False, (key[0],), leaves, ignore, ignore)
            except _KRITIK_HATALAR:
                raise
            except Exception:
                leaves = []
            cache[key] = _kolon_ayak_izi_sayisi(
                [leaf for leaf, layer, _, _ in leaves if layer.upper() in kolon]
            ) >= 2
        if cache[key]:
            return True
    return False


TUM_PAFTA = (-math.inf, -math.inf, math.inf, math.inf)


def bolge_dogrula(bolge):
    try:
        values = tuple(float(x) for x in bolge)
    except (TypeError, ValueError) as exc:
        raise ValueError(_m("Analiz bölgesi dört sonlu koordinat içermeli")) from exc
    if len(values) != 4 or not all(math.isfinite(x) for x in values):
        raise ValueError(_m("Analiz bölgesi dört sonlu koordinat içermeli"))
    if values[0] >= values[2] or values[1] >= values[3]:
        raise ValueError(_m("Analiz bölgesinde minimum koordinatlar maksimumlardan küçük olmalı"))
    return values


def _blok_yaprak_sayimi(doc, name, stack, _cache=None):
    """Leaf types a reference to ``name`` expands to, counted on the definition.

    Mirrors ``_yapraklari_ac`` + ezdxf virtual entities for the plain case
    (ATTDEF skipped, nested arrays multiplied). Returns None whenever the
    expansion could drop or reroute entities - non-uniform or invalid scale,
    XCLIP, cycles, depth - so the caller explodes exactly instead.
    """
    from ezdxf.xclip import XClip

    if name in stack or len(stack) + 1 >= AZAMI_INSERT_DERINLIGI:
        return None
    block = doc.blocks.get(name)
    if block is None:
        return None
    sayim = Counter()
    for e in block:
        typ = e.dxftype()
        if typ == "ATTDEF":
            continue
        if typ != "INSERT":
            sayim[typ] += 1
            continue
        try:
            sx, sy, sz = (float(e.dxf.get(k, 1)) for k in ("xscale", "yscale", "zscale"))
            if not (math.isclose(abs(sx), abs(sy), rel_tol=1e-9) and math.isclose(abs(sx), abs(sz), rel_tol=1e-9)
                    and math.isfinite(sx) and abs(sx) >= 1e-12):
                return None
            if XClip(e).has_clipping_path or e.attribs:
                return None
            alt = _blok_yaprak_sayimi(doc, str(e.dxf.name), (*stack, name))
        except _KRITIK_HATALAR:
            raise
        except Exception:
            return None
        if alt is None:
            return None
        for t, n in alt.items():
            sayim[t] += n * max(1, e.mcount)
    return sayim


def _kesin_disarida(entity, typ, xmin, ymin, xmax, ymax) -> bool:
    """Cheap, conservative test: True only if the entity surely misses the region.

    A whole-project sheet has ~150k entities and nearly all lie outside a
    selected plan; ezdxf's general bbox costs ~40 us each. The boxes here
    are supersets of the true extents, so an entity is never wrongly
    excluded; whatever this cannot decide goes through the exact path.
    """
    try:
        dxf = entity.dxf
        if typ == "LINE":
            a, b = dxf.start, dxf.end
            x0, x1 = min(a.x, b.x), max(a.x, b.x)
            y0, y1 = min(a.y, b.y), max(a.y, b.y)
        elif typ in ("CIRCLE", "ARC"):
            c, r = dxf.center, abs(float(dxf.radius))
            if any(abs(v) > 1e-12 for v in dxf.extrusion[:2]):
                return False  # tilted OCS: leave to the exact path
            x0, x1, y0, y1 = c.x - r, c.x + r, c.y - r, c.y + r
            if dxf.extrusion[2] < 0:
                x0, x1 = -x1, -x0
        elif typ == "LWPOLYLINE":
            if any(abs(v) > 1e-12 for v in dxf.extrusion[:2]) or dxf.extrusion[2] < 0:
                return False
            pts = entity.get_points("xyb")
            if not pts or any(p[2] for p in pts):
                return False  # bulges bow outside the vertices
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        elif typ == "TEXT":
            ext = dxf.extrusion
            if abs(ext[0]) > 1e-12 or abs(ext[1]) > 1e-12 or ext[2] <= 0:
                return False  # insert is in OCS (mirrored or tilted text)
            p = dxf.insert
            # Any alignment, rotation, width factor up to 3 and oblique text
            # stays within this many heights of its insertion point.
            h = abs(float(dxf.get("height", 1.0))) * (3 * max(1, len(dxf.text)) * max(1.0, abs(float(dxf.get("width", 1.0)))) + 3)
            x0, x1, y0, y1 = p.x - h, p.x + h, p.y - h, p.y + h
            a = dxf.get("align_point")
            if a is not None:
                x0, x1, y0, y1 = min(x0, a.x - h), max(x1, a.x + h), min(y0, a.y - h), max(y1, a.y + h)
        else:
            return False
    except _KRITIK_HATALAR:
        raise
    except Exception:
        return False
    if not all(math.isfinite(v) for v in (x0, x1, y0, y1)):
        return False
    return x1 < xmin or x0 > xmax or y1 < ymin or y0 > ymax


# Trace stage of each reason code of the region builder (``iz`` records only).
_IZ_ASAMALARI = {
    "desteklenmeyen": "tur",
    "tamamen_disarida": "kutu", "siniri_kesen": "kutu", "sinir_hesaplanamadi": "kutu", "alindi": "kutu",
    "aktarilamadi": "aktarim", "blok_aktarilamadi": "aktarim",
    "gecersiz_insert": "insert", "xclip_desteklenmiyor": "insert", "insert_tamamen_disarida": "insert",
    "insert_donusumu_desteklenmiyor": "yaprak",
    "ic_ice_insert_dongu_veya_derinlik": "yaprak", "ic_ice_insert_xclip_desteklenmiyor": "yaprak",
    "ic_ice_insert_kirpma_belirsiz": "yaprak", "ic_ice_insert_olcegi_gecersiz": "yaprak",
    "insert_metin_olcegi_belirsiz": "etiket", "attrib_donusumu_desteklenmiyor": "etiket",
    "sabit_blok_etiketi_okundu": "etiket", "attrib_etiketi_okuma_gorunumunde": "etiket",
    "etiket_bolge_disinda": "etiket",
    "motor_kapsami_katman_cakismasi": "katman",
    "tasiyici_blok_duzlestirildi": "tasiyici", "sembol_blogu": "tasiyici",
}


def _iz_asamasi(neden):
    if neden.startswith("insert_acilamadi_"):
        return "insert"
    return _IZ_ASAMALARI.get(neden, "diger")


class _Nokta:
    __slots__ = ("x", "y")

    def __init__(self, x, y):
        self.x, self.y = x, y


def bolge_belgesi_olustur(doc, bolge, katmanlar=None, iptal_kontrol=None):
    """Tam içerme: kesişen, hesaplanamayan ve desteklenmeyen nesneler dışlanır."""
    _iptal_kontrol_et(iptal_kontrol)
    izl = _iz.etkin()
    xmin, ymin, xmax, ymax = bolge
    geo = kaynak_geometrisi(doc)    # shared expansions and boxes, if the caller opened the table
    target = ezdxf.new(doc.dxfversion if doc.dxfversion >= "AC1015" else "AC1015")
    handle_uzayini_ayir(doc, target)
    target._bolge_kaynak_handle = {}
    # Synthetic INSERT handles in the isolated document are implementation
    # details. Keep their relation to the original INSERT separately.
    target._bolge_kaynak_insert = {}
    target._bolge_ek_metinler = []
    source_aliases = getattr(doc, "_bolge_kaynak_handle", {})
    source_insert_aliases = getattr(doc, "_bolge_kaynak_insert", {})
    importer = Importer(doc, target)
    copied_tables = ("layers", "linetypes", "styles", "dimstyles")
    with _kaynak_tablolari_korunur(doc, copied_tables):
        importer.import_tables(copied_tables)
    # DIMSTYLE arrowhead block names are references outside the table entries.
    # Import only referenced definitions so the isolated document remains
    # serializable without copying unrelated source blocks.
    imported_dimstyle_blocks = set()
    for style in doc.dimstyles:
        for attr in ("dimblk", "dimblk1", "dimblk2"):
            name = str(style.dxf.get(attr, "") or "").strip()
            if not name or name in (".", "_") or name in target.blocks:
                continue
            if name in doc.blocks:
                importer.import_block(name, rename=False)
                imported_dimstyle_blocks.add(name)
    importer.finalize()
    copied_headers = ("$INSUNITS", "$MEASUREMENT", "$INSBASE", "$LUNITS", "$LUPREC", "$AUNITS")
    for name in copied_headers:
        if name in doc.header:
            target.header[name] = doc.header[name]
    for layer in doc.layers:
        if layer.dxf.name not in target.layers:
            target.layers.add(layer.dxf.name)
    omitted = Counter()
    included = Counter()
    details = Counter()
    warnings = Counter()
    records = []
    sabit_etiketler = []
    record_limit = 1000
    katmanlar = katmanlar or {}
    kolon = {x.upper() for x in (katmanlar.get('KOLON') or ['KOLON'])}
    duz = {x.upper() for x in (katmanlar.get('KIRIS') or ['KIRIS'])}
    duz.update(x.upper() for x in katmanlar.get('PERDE', []))

    def record(entity, reason, parent=None, hedef=None, placement=None):
        if len(records) >= record_limit:
            return
        source = getattr(entity, 'source_of_copy', None) or entity
        source_handle = source_aliases.get(source.dxf.get('handle'), source.dxf.get('handle'))
        placement = placement or {}
        parent_handle = (
            source_insert_aliases.get(parent.dxf.handle, {}).get("kaynak_insert_handle", parent.dxf.handle)
            if parent is not None else ""
        )
        records.append({'tur': source.dxftype() if getattr(entity, "_sca_sabit_blok_etiketi", False) else entity.dxftype(),
                        'kaynak_handle': source_handle,
                        'kaynak_katman': source.dxf.get('layer', '0'),
                        'insert_zinciri': [parent_handle] if parent_handle else [],
                        'kaynak_insert_handle': parent_handle,
                        'yerlesim_kimligi': placement.get('yerlesim_kimligi', ''),
                        'yerlesim_satir': placement.get('yerlesim_satir'),
                        'yerlesim_sutun': placement.get('yerlesim_sutun'),
                        'neden': reason, 'hedef_handle': hedef})

    def izle(entity, reason, parent=None, placement=None, karar="elendi", ek=None, **alanlar):
        """One trace record (called only when ``izl`` is not None)."""
        source = getattr(entity, 'source_of_copy', None) or entity
        source_handle = source_aliases.get(source.dxf.get('handle'), source.dxf.get('handle'))
        parent_handle = (
            source_insert_aliases.get(parent.dxf.handle, {}).get("kaynak_insert_handle", parent.dxf.handle)
            if parent is not None else ""
        )
        izl.kaydet("bolge", _iz_asamasi(reason), karar,
                   handles=tuple(h for h in (source_handle, parent_handle) if h),
                   zincir=[parent_handle] if parent_handle else None, neden=reason,
                   ek={"tur": entity.dxftype(), "yerlesim": (placement or {}).get("yerlesim_kimligi", ""),
                       **(ek or {})},
                   **alanlar)

    def discard(entity, reason, parent=None, placement=None, izli=False):
        omitted[entity.dxftype()] += 1
        details[reason] += 1
        record(entity, reason, parent, placement=placement)
        if izl is not None and not izli:
            izle(entity, reason, parent, placement)

    def add(entity, layout, source_layer=None, parent=None, placement=None, chain=None):
        _iptal_kontrol_et(iptal_kontrol)
        typ = entity.dxftype()
        if typ not in DESTEKLENEN:
            if izl is not None:
                izle(entity, "desteklenmeyen", parent, placement, kosul="tur in DESTEKLENEN", olculen=typ,
                     esik=sorted(DESTEKLENEN))
            discard(entity, "desteklenmeyen", parent, izli=True)
            return
        if _kesin_disarida(entity, typ, xmin, ymin, xmax, ymax):
            if izl is not None:
                izle(entity, "tamamen_disarida", parent, placement,
                     kosul="genis on kutu bolgeyi kesmiyor (_kesin_disarida)", esik=list(bolge))
            discard(entity, "tamamen_disarida", parent, izli=True)
            return
        try:
            if typ == "LINE":
                # Same numbers as bbox.extents([line], fast=True) (checked on
                # 20 000 random lines incl. thickness and (0,0,-1) extrusion),
                # without disassembling: 377 928 calls cost 36 s on G02.
                s, t = entity.dxf.start, entity.dxf.end
                lo = _Nokta(min(s.x, t.x), min(s.y, t.y))
                hi = _Nokta(max(s.x, t.x), max(s.y, t.y))
            else:
                bounds = ortak_sinir_kutusu(entity, geo)
                if not bounds.has_data:
                    raise ValueError(_m("sınır yok"))
                lo, hi = bounds.extmin, bounds.extmax
            if not all(math.isfinite(v) for v in (lo.x, lo.y, hi.x, hi.y)):
                raise ValueError(_m("sınır sonlu değil"))
        except _KRITIK_HATALAR:
            raise
        except Exception:
            if izl is not None:
                izle(entity, "sinir_hesaplanamadi", parent, placement, kosul="sinir kutusu var ve sonlu")
            discard(entity, "sinir_hesaplanamadi", parent, izli=True)
            return
        if lo.x >= xmin and lo.y >= ymin and hi.x <= xmax and hi.y <= ymax:
            try:
                # add_foreign_entity() drops extended data, application data,
                # reactors and the extension dictionary of whatever it receives
                # (ezdxf remove_dependencies). Copying them first only to have
                # them dropped cost ~15 us per entity that carries XDATA.
                clone = entity.copy(copy_strategy=_YALIN_KOPYA)
                if source_layer and clone.dxf.layer == "0":
                    clone.dxf.layer = source_layer
                layout.add_foreign_entity(clone, copy=False)
                source = getattr(entity, 'source_of_copy', None) or entity
                source_handle = source_aliases.get(source.dxf.get('handle'), source.dxf.get('handle'))
                target._bolge_kaynak_handle[clone.dxf.handle] = source_handle
                if parent is not None:
                    placement = placement or {}
                    parent_handle = source_insert_aliases.get(parent.dxf.handle, {}).get(
                        "kaynak_insert_handle", parent.dxf.handle
                    )
                    target._bolge_kaynak_insert[clone.dxf.handle] = {
                        "kaynak_insert_handle": parent_handle,
                        "insert_zinciri": (parent_handle, *(chain or ())),
                        "yerlesim_kimligi": placement.get("yerlesim_kimligi", ""),
                        "yerlesim_satir": placement.get("yerlesim_satir"),
                        "yerlesim_sutun": placement.get("yerlesim_sutun"),
                    }
                    if typ in ("TEXT", "MTEXT"):
                        clone._sca_annotation_source_handle = source_handle
                        clone._sca_annotation_insert_chain = target._bolge_kaynak_insert[clone.dxf.handle]["insert_zinciri"]
                        target._bolge_ek_metinler.append(clone)
                included[typ] += 1
                record(entity, 'alindi', parent, clone.dxf.handle, placement)
                if izl is not None:
                    izle(entity, "alindi", parent, placement, karar="gecti",
                         kosul="kutu tamamen bolgede (tam icerme)", olculen=[lo.x, lo.y, hi.x, hi.y],
                         esik=list(bolge), noktalar=((lo.x, lo.y), (hi.x, hi.y)),
                         hedef_handle=clone.dxf.handle, hedef_duzen=str(getattr(layout, "name", "")))
            except _KRITIK_HATALAR:
                raise
            except Exception:
                discard(entity, "aktarilamadi", parent, placement)
        else:
            if hi.x < xmin or lo.x > xmax or hi.y < ymin or lo.y > ymax:
                if izl is not None:
                    izle(entity, "tamamen_disarida", parent, placement, kosul="kutu bolgeyi kesmiyor",
                         olculen=[lo.x, lo.y, hi.x, hi.y], esik=list(bolge), noktalar=((lo.x, lo.y), (hi.x, hi.y)))
                discard(entity, "tamamen_disarida", parent, izli=True)
            else:
                if izl is not None:
                    izle(entity, "siniri_kesen", parent, placement,
                         kosul="kutu tamamen bolgede (tam icerme); kesen nesne alinmaz",
                         olculen=[lo.x, lo.y, hi.x, hi.y], esik=list(bolge), noktalar=((lo.x, lo.y), (hi.x, hi.y)))
                discard(entity, "siniri_kesen", parent, izli=True)

    blok_sinirlari = {}
    blok_yaprak_turleri = {}

    def yaprak_turleri(ref):
        """Leaf entity types of one reference, counted once per block definition."""
        name = ref.dxf.name
        if name not in blok_yaprak_turleri:
            sayim = _blok_yaprak_sayimi(doc, name, ())
            if sayim is not None:
                blok_yaprak_turleri[name] = sayim
                return sayim
            leaves = []
            try:
                _yapraklari_ac(ref, "0", (), False, (str(name),), leaves,
                               lambda e, reason: None, lambda e, reason, zincir: None,
                               iptal_kontrol=iptal_kontrol)
            except AnalizIptalEdildi:
                raise
            except _KRITIK_HATALAR:
                raise
            except Exception:
                blok_yaprak_turleri[name] = None
            else:
                blok_yaprak_turleri[name] = Counter(leaf.dxftype() for leaf, _l, _c, _n in leaves)
        return blok_yaprak_turleri[name]

    def insert_kesin_disarida(ref):
        """True only when a generous box around the whole reference misses the region.

        Block extents are computed once per definition; the 8 corners are
        transformed by the reference matrix, so rotation and mirroring stay
        conservative. Anything uncertain returns False and takes the exact
        leaf-by-leaf path below.
        """
        name = ref.dxf.name
        if name not in blok_sinirlari:
            try:
                b = bbox.extents(doc.blocks.get(name), fast=True)
                blok_sinirlari[name] = (b.extmin, b.extmax) if b.has_data else None
            except _KRITIK_HATALAR:
                raise
            except Exception:
                blok_sinirlari[name] = None
        kutu = blok_sinirlari[name]
        if kutu is None:
            return False
        try:
            lo, hi = kutu
            pay_x = 0.05 * (hi.x - lo.x) + 1e-9 * max(1.0, abs(lo.x), abs(hi.x))
            pay_y = 0.05 * (hi.y - lo.y) + 1e-9 * max(1.0, abs(lo.y), abs(hi.y))
            pay_z = 0.05 * (hi.z - lo.z)
            m = ref.matrix44()
            koseler = list(m.transform_vertices(
                (x, y, z) for x in (lo.x - pay_x, hi.x + pay_x)
                for y in (lo.y - pay_y, hi.y + pay_y) for z in (lo.z - pay_z, hi.z + pay_z)))
        except _KRITIK_HATALAR:
            raise
        except Exception:
            return False
        xs = [v.x for v in koseler]
        ys = [v.y for v in koseler]
        if not all(math.isfinite(v) for v in (*xs, *ys)):
            return False
        return max(xs) < xmin or min(xs) > xmax or max(ys) < ymin or min(ys) > ymax

    for entity_index, entity in enumerate(doc.modelspace()):
        if entity_index % 32 == 0:
            _iptal_kontrol_et(iptal_kontrol)
        if entity.dxftype() != "INSERT":
            add(entity, target.modelspace())
            continue
        xs, ys = entity.dxf.get("xscale", 1), entity.dxf.get("yscale", 1)
        if not _referans_olcegi_gecerli(entity, doc):
            if izl is not None:
                izle(entity, "gecersiz_insert", kosul="donusum_durumu(referans matrisi) == GECERLI (pafta.donusum)",
                     olculen=[entity.dxf.get(a, 1) for a in ("xscale", "yscale", "zscale")])
            discard(entity, "gecersiz_insert", izli=True)
            continue
        from ezdxf.xclip import XClip
        if XClip(entity).has_clipping_path:
            if izl is not None:
                izle(entity, "xclip_desteklenmiyor", kosul="XCLIP'li ust referans bolgede cozulmez", olculen=True)
            discard(entity, "xclip_desteklenmiyor", izli=True)
            continue
        # Every attached ATTRIB gets exactly ONE traceability record: the one of
        # the reading view when it is read there, otherwise the reason it was
        # not (collected below; a label is never dropped silently).
        ele_alinan_etiketler = set()
        hucre_olaylari = None
        refs = iter(_hucre_referanslari(entity)) if entity.mcount > 1 else iter((entity,))
        seen_offsets = set()
        placements = []
        if entity.mcount > 1:
            for row in range(entity.dxf.row_count):
                for col in range(entity.dxf.column_count):
                    if (row * entity.dxf.column_count + col) % 64 == 0:
                        _iptal_kontrol_et(iptal_kontrol)
                    offset = (col * entity.dxf.column_spacing, row * entity.dxf.row_spacing)
                    if offset in seen_offsets:
                        continue
                    seen_offsets.add(offset)
                    try:
                        placements.append((next(refs), row + 1, col + 1))
                    except StopIteration:
                        break
        else:
            placements.append((entity, None, None))
        for placement_index, (ref, row, col) in enumerate(placements):
            if placement_index % 32 == 0:
                _iptal_kontrol_et(iptal_kontrol)
            placement = {
                "yerlesim_kimligi": f"r{row}:c{col}" if row is not None else "",
                "yerlesim_satir": row,
                "yerlesim_sutun": col,
            }
            turler = yaprak_turleri(ref) if insert_kesin_disarida(ref) else None
            if turler is not None:
                # Whole reference outside: its leaves are counted by type as
                # before, without per-leaf transforms and boxes (~250k on a
                # whole-project file). One traceability record per reference.
                for typ, n in turler.items():
                    omitted[typ] += n
                    details["tamamen_disarida" if typ in DESTEKLENEN else "desteklenmeyen"] += n
                record(ref, "insert_tamamen_disarida", entity, placement=placement)
                if izl is not None:
                    izle(ref, "insert_tamamen_disarida", entity, placement,
                         kosul="blok kutusu (%5 payli) referans matrisiyle bolgeyi kesmiyor",
                         olculen=dict(turler), esik=list(bolge))
                continue
            block = target.blocks.new_anonymous_block()
            def skipped(e, reason):
                discard(e, "insert_donusumu_desteklenmiyor", entity, placement)
            try:
                # The reference is expanded once by the shared walker (all cells,
                # all levels, accumulated matrices) and the events are shared
                # with the inventory and the clustering through the source table.
                if hucre_olaylari is None:
                    hucre_olaylari = _hucrelere_ayir(entity, geo)
                    for olay in hucre_olaylari.get(_ACILMADI, ()):
                        # never an empty block without a record
                        if izl is not None:
                            izle(entity, "insert_acilamadi_" + olay.neden, entity, placement,
                                 kosul="gezgin ust referansi acti", olculen=olay.neden)
                        discard(entity, "insert_acilamadi_" + olay.neden, entity, placement, izli=True)
                leaves = []
                attributes = []
                ic_yerlesimler = {}
                _gezgin_hucresi(hucre_olaylari.get((row, col) if row is not None else None, ()), leaves, attributes,
                                skipped, lambda e, reason, zincir: discard(e, reason, entity, placement),
                                iptal_kontrol, ic_yerlesimler)
            except AnalizIptalEdildi:
                raise
            except _KRITIK_HATALAR:
                raise
            except Exception:
                discard(entity, "insert_donusumu_desteklenmiyor", entity, placement)
                continue
            # A block that holds two or more disjoint footprints on a column
            # layer cannot be a single column symbol; it is a container such as
            # a whole plan wrapped in a block. Its leaves are analysed exactly
            # like modelspace geometry (labels included). Single-footprint
            # symbol blocks keep the established block-column path.
            ayak_izi = _kolon_ayak_izi_sayisi(
                [leaf for leaf, layer, _, _ in leaves if layer.upper() in kolon], iptal_kontrol
            )
            container = ayak_izi >= 2
            if izl is not None:
                izle(entity, "tasiyici_blok_duzlestirildi" if container else "sembol_blogu", entity, placement,
                     karar="siniflandi", kosul="kolon katmanindaki ayrik ayak izi sayisi >= 2: tasiyici blok",
                     olculen=ayak_izi, esik=2, ek={"yaprak": len(leaves), "etiket": len(attributes)})
            if container:
                warnings['tasiyici_blok_duzlestirildi'] += 1
            for child_index, (child, layer, zincir, leaf_non_uniform) in enumerate(leaves):
                if child_index % 64 == 0:
                    _iptal_kontrol_et(iptal_kontrol)
                # ezdxf, eşit olmayan ölçekli INSERT metinlerinde yanlış
                # dönüşüm olabileceğini belirtir; etiketi tahmin etme.
                if child.dxftype() in ("TEXT", "MTEXT", "ATTRIB") and leaf_non_uniform:
                    if izl is not None:
                        izle(child, "insert_metin_olcegi_belirsiz", entity, placement,
                             kosul="metin yapragi esit olcekli yolda", olculen={"esit_olmayan": True})
                    discard(child, "insert_metin_olcegi_belirsiz", entity, placement, izli=True)
                    continue
                if container:
                    layout = target.modelspace()
                else:
                    # Kolon katmanları blok olarak kalır: HATCH ve eski blok
                    # kolon tespiti ile birim kanıtının kaynak niteliği korunur.
                    layout = target.modelspace() if (child.dxftype() in ('LINE', 'LWPOLYLINE') and layer.upper() in duz and layer.upper() not in kolon) else block
                if child.dxftype() in ('LINE', 'LWPOLYLINE') and layer.upper() in duz and layer.upper() in kolon:
                    warnings['kolon_kiris_perde_katmani_cakisiyor'] += 1
                    record(child, 'motor_kapsami_katman_cakismasi', entity, placement=placement)
                    if izl is not None:
                        izle(child, "motor_kapsami_katman_cakismasi", entity, placement, karar="uyari",
                             kosul="katman hem kolon hem kiris/perde listesinde", olculen=layer)
                add(child, layout, layer, entity, _ic_yerlesimli(placement, ic_yerlesimler.get(id(child))),
                    chain=zincir)
            # Attribute labels belong only to the read-only annotation view.
            # Putting them into a symbol block would change its geometric
            # bounds and could affect column dimensions or unit evidence.
            for attribute_index, (text, layer, zincir, attr_non_uniform) in enumerate(attributes):
                if attribute_index % 64 == 0:
                    _iptal_kontrol_et(iptal_kontrol)
                etiket_kaynagi = getattr(text, "source_of_copy", None) or text
                if attr_non_uniform:
                    ele_alinan_etiketler.add(id(etiket_kaynagi))
                    discard(text, "insert_metin_olcegi_belirsiz", entity, placement)
                    continue
                try:
                    bounds = bbox.extents([text], fast=True)
                    if not bounds.has_data:
                        continue
                    lo, hi = bounds.extmin, bounds.extmax
                    if not all(math.isfinite(v) for v in (lo.x, lo.y, hi.x, hi.y)):
                        continue
                    if not (lo.x >= xmin and lo.y >= ymin and hi.x <= xmax and hi.y <= ymax):
                        if izl is not None:
                            izle(text, "etiket_bolge_disinda", entity, placement,
                                 kosul="etiket kutusu tamamen bolgede", olculen=[lo.x, lo.y, hi.x, hi.y],
                                 esik=list(bolge), noktalar=((lo.x, lo.y), (hi.x, hi.y)))
                        continue
                    ele_alinan_etiketler.add(id(etiket_kaynagi))
                    if getattr(text, "_sca_sabit_blok_etiketi", False):
                        # A constant block label is read and reported with its
                        # source and placement chain. It is NOT put into the
                        # reading view the engines take labels from: on its own
                        # it is no evidence of scale or of an element class.
                        if len(sabit_etiketler) < record_limit:
                            ana = source_insert_aliases.get(entity.dxf.handle, {}).get("kaynak_insert_handle", entity.dxf.handle)
                            sabit_etiketler.append({
                                "metin": text.dxf.text if text.dxftype() == "TEXT" else text.plain_text(),
                                "kaynak_handle": etiket_kaynagi.dxf.get("handle"),
                                "katman": layer, "insert_zinciri": [ana, *zincir],
                                "konum": [round((lo.x + hi.x) / 2, 6), round((lo.y + hi.y) / 2, 6)],
                                **placement})
                        record(text, "sabit_blok_etiketi_okundu", entity, placement=placement)
                        if izl is not None:
                            izle(text, "sabit_blok_etiketi_okundu", entity, placement, karar="gecti",
                                 kosul="sabit blok etiketi raporlanir, okuma gorunumune konmaz (kanit degil)",
                                 noktalar=((lo.x, lo.y), (hi.x, hi.y)))
                        continue
                    from ezdxf.entities import factory
                    clone = text.copy()
                    if clone.dxf.layer == "0":
                        clone.dxf.layer = layer
                    factory.bind(clone, target)
                    source = getattr(text, "source_of_copy", None) or text
                    source_handle = source_aliases.get(source.dxf.get("handle"), source.dxf.get("handle"))
                    parent_handle = source_insert_aliases.get(entity.dxf.handle, {}).get("kaynak_insert_handle", entity.dxf.handle)
                    clone._sca_annotation_source_handle = source_handle
                    clone._sca_annotation_insert_chain = (parent_handle, *zincir)
                    target._bolge_kaynak_handle[clone.dxf.handle] = source_handle
                    target._bolge_kaynak_insert[clone.dxf.handle] = {
                        "kaynak_insert_handle": parent_handle,
                        "insert_zinciri": clone._sca_annotation_insert_chain,
                        **placement,
                    }
                    target._bolge_ek_metinler.append(clone)
                    record(text, "attrib_etiketi_okuma_gorunumunde", entity, clone.dxf.handle, placement)
                    if izl is not None:
                        izle(text, "attrib_etiketi_okuma_gorunumunde", entity, placement, karar="gecti",
                             kosul="etiket kutusu tamamen bolgede", olculen=[lo.x, lo.y, hi.x, hi.y],
                             esik=list(bolge), noktalar=((lo.x, lo.y), (hi.x, hi.y)))
                except _KRITIK_HATALAR:
                    raise
                except Exception:
                    ele_alinan_etiketler.add(id(etiket_kaynagi))
                    discard(text, "aktarilamadi", entity, placement)
            if len(block):
                try:
                    wrapper = target.modelspace().add_blockref(block.name, (0, 0), dxfattribs={"layer": entity.dxf.layer})
                    target._bolge_kaynak_insert[wrapper.dxf.handle] = {
                        "kaynak_insert_handle": entity.dxf.handle,
                        "insert_zinciri": (entity.dxf.handle,),
                        "yerlesim_kimligi": f"r{row}:c{col}" if row is not None else "",
                        "yerlesim_satir": row,
                        "yerlesim_sutun": col,
                    }
                except _KRITIK_HATALAR:
                    raise
                except Exception:
                    for child in block:
                        included[child.dxftype()] -= 1
                        records[:] = [r for r in records if r['hedef_handle'] != child.dxf.handle]
                        discard(child, 'blok_aktarilamadi', entity, placement)
        for attrib in entity.attribs:
            if id(attrib) not in ele_alinan_etiketler:
                discard(attrib, 'attrib_donusumu_desteklenmiyor', entity)
    return target, {**({"sabit_blok_etiketleri": sabit_etiketler} if sabit_etiketler else {}),
                    "politika": "tam_icerme", "alinan_turler": dict(included),
                    "dislanan_turler": dict(omitted), "dislanma_nedenleri": dict(details),
                    "motor_uyarilari": dict(warnings), "izlenebilirlik": records,
                    "izlenebilirlik_sinirli": sum(included.values()) + sum(omitted.values()) + sum(warnings.values()) > record_limit,
                    "kopyalanan_katman_tablolari": list(copied_tables),
                    "kopyalanan_dimstyle_bloklari": sorted(imported_dimstyle_blocks),
                    "kopyalanan_header_degiskenleri": [name for name in copied_headers if name in doc.header],
                    "aktarilmayan_bilgiler": [
                        _m("XDATA ve özel nesne dictionary ilişkilerinin tamamı garanti edilmez"),
                        _m("XCLIP içeren INSERT bölgede çözülmez; iç içe INSERT en fazla 16 seviye açılır"),
                        _m("Modelspace dışındaki layout ve çizim yöneticisi metadata'sı kopyalanmaz"),
                    ]}


def bulgu_handlelarini_kaynaga_cevir(bulgular, analysis_doc):
    """Report source handles in findings raised on an analysis copy.

    A handle the analysis document copied from the source is replaced by the
    source handle (the copy stays in ``detay['analiz_handle']``). A handle of
    an entity created during analysis has no source counterpart: it is moved
    to ``detay`` and no source handle is claimed. Other handles already are
    source handles and are kept.
    """
    base = getattr(analysis_doc, "_analiz_handle_tabani", None)
    if base is None:
        return
    aliases = getattr(analysis_doc, "_bolge_kaynak_handle", {})
    inserts = getattr(analysis_doc, "_bolge_kaynak_insert", {})
    for bulgu in bulgular:
        handle = bulgu.handle
        if not handle:
            continue
        try:
            value = int(str(handle), 16)
        except ValueError:
            continue
        if value < base:
            continue
        detay = {**(bulgu.detay or {}), "analiz_handle": handle}
        if handle in aliases:
            bulgu.handle = aliases[handle]
            insert = inserts.get(handle)
            if insert and insert.get("kaynak_insert_handle"):
                detay.setdefault("kaynak_insert_handle", insert["kaynak_insert_handle"])
        elif handle in inserts and inserts[handle].get("kaynak_insert_handle"):
            bulgu.handle = inserts[handle]["kaynak_insert_handle"]
        else:
            bulgu.handle = None
            detay["kaynak_handle_durumu"] = "ANALIZ_KOPYASINDA_URETILDI"
        bulgu.detay = detay


class _EkMetinliModelspace:
    """Read-only modelspace view: source entities plus flattened container texts."""

    def __init__(self, real, extra):
        self._real = real
        self._extra = list(extra)

    def __iter__(self):
        yield from self._real
        yield from self._extra

    def __len__(self):
        return len(self._real) + len(self._extra)

    def query(self, query="*"):
        from ezdxf.query import EntityQuery
        return EntityQuery(list(self), query)

    def __getattr__(self, name):
        return getattr(self._real, name)


class EkMetinliKaynakBelge:
    """Source document view used only for annotation lookups.

    WCS copies of block texts and attached attributes are exposed for label
    matching without changing source geometry or its entity database.
    """

    def __init__(self, doc, extra_texts):
        self._doc = doc
        self._msp = _EkMetinliModelspace(doc.modelspace(), extra_texts)
        self.ek_metin_sayisi = len(self._msp._extra)

    def modelspace(self):
        return self._msp

    def source_modelspace(self):
        """Physical source occurrences, without the annotation lookup copies."""
        return self._doc.modelspace()

    def __getattr__(self, name):
        return getattr(self._doc, name)
