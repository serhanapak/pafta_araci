import statistics
import math
import os
import re
from collections import Counter
from types import SimpleNamespace
from pathlib import Path
import tempfile

import ezdxf
from ezdxf import bbox as ezdxf_bbox
from ezdxf.addons import Importer

from pafta.yazitipi import tembel_yazitipi_yukle

tembel_yazitipi_yukle()   # same text extents, fonts decoded on demand (pafta.yazitipi)

from pafta.birim import (
    BirimBelirsizHatasi, birim_tahmin, Ayar, INSUNITS_ADLARI, MIN_ORNEK,
    DESTEKLENEN_INSUNITS, _insunits_kodu,
)
from pafta.birim import OlcekModeli, CM_KARSILIGI
from pafta.kalibrasyon import KalibrasyonSonucu, kalibrasyon_hesapla
from pafta.katman import katman_tani
from pafta.blok import blok_tani
from pafta.kolon import KolonOlcuDurumu, kolonlari_isle
from pafta.kiris import kirisleri_isle
from pafta.aks import akslari_isle, kaynak_akslari_oku
from pafta.perde import perdeleri_isle, perde_orani_sinifla, perde_orani_tam_alti, perde_orani_esik_altinda, tam_alti_gerekcesi, _geometri_ayni
from pafta import yonetmelik
from pafta.yonetmelik import profil_al as yonetmelik_profili_al
from pafta.kural import tbdy_on_kontrol, hatalari_ciz
from pafta.rapor import AnalizRaporu
from pafta.duzelt import ayni_dosya_mi, guvenli_kaydet
from pafta.hata import AnalizIptalEdildi, Bulgu, HataKodu, yutulan_hatalari_toplayan
from pafta.bolge import (
    TUM_PAFTA, EkMetinliKaynakBelge, bolge_belgesi_olustur, bolge_dogrula,
    bulgu_handlelarini_kaynaga_cevir, handle_uzayini_ayir,
    tasiyici_insert_var_mi,
)
from pafta.geometri import (_nokta_dogru_parcasi_uzakligi, tasiyici_sekli,
    metin_wcs_noktasi, metin_sorgusu, metin_tablosunu_ac, mtext_duz_metni,
    dikdortgen_kenar_olculeri, ortogonal_poligon_ozellikleri,
    segment_poligon_mesafesi, temas_sayisal_toleransi,
)
from pafta.baglam import (
    dimension_scale_contexts, line_intersects_box, source_context_annotations_near_box,
    source_context_annotation_observations,
)
from pafta.profil import build_region_profile, link_hatch_and_carrier_evidence
from pafta.dwg_okuyucu import acadsharp_belge_hazirla
from pafta.dxf_onfiltre import dxf_oku_ayiklayarak
from pafta.dil import _m, _mf
from pafta.onbellek import analiz_baglami, yuva
from pafta.hata import KRITIK_HATALAR as _KRITIK_HATALAR, yutulan_hata as _yutulan_hata


# TBDY 2018 7.6.1.2'deki geometrik oran koşulu: uzun kenar / kalınlık >= 6
# (varsayılan profil; EN 1998-1 profili için pafta/yonetmelik.py).
# Karar ham ölçülerle yapılır; eşiği geçmek için epsilon eklenmez. Bu yalnızca
# PERDE_ADAYI üretir, yönetmelik uygunluğu veya taşıyıcı türü kararı vermez.
PERDE_ADAY_ORANI_MIN = 6.0


def _perde_orani_adayi(kisa, uzun):
    if not all(math.isfinite(v) and v > 0 for v in (kisa, uzun)):
        return False
    return perde_orani_sinifla(kisa, uzun) == 'PERDE_ADAYI'


def _kaynak_handle_coz(value, mapping, isolated):
    """Resolve a working-document handle without presenting it as a source ID."""
    if not value:
        return ""
    if value in mapping:
        return str(mapping.get(value) or "")
    if value in mapping.values():
        return str(value)
    return "" if isolated else str(value)


def _kaynak_insert_coz(value, mapping, isolated):
    if not value:
        return ""
    record = mapping.get(value)
    if record:
        return str(record.get('kaynak_insert_handle') or "")
    known = {x.get('kaynak_insert_handle') for x in mapping.values()}
    if value in known:
        return str(value)
    return "" if isolated else str(value)


def _kaynak_zinciri_coz(chain, insert_mapping, isolated):
    result = []
    # Most chains are empty or already use working-document keys. Only an
    # unresolved isolated handle needs the reverse source-ID lookup. Avoid
    # scanning every occurrence for each already-resolved chain; keep this
    # local so a later mapping mutation cannot leave a stale global cache.
    known = None
    for value in chain or ():
        record = insert_mapping.get(value)
        if record:
            resolved = record.get('kaynak_insert_handle')
        elif not isolated:
            resolved = value
        else:
            if known is None:
                # Source handles of every reference on a recorded path: a
                # nested INSERT is a real source reference, not a synthetic
                # handle of the isolated document.
                known = {x.get('kaynak_insert_handle') for x in insert_mapping.values()}
                for x in insert_mapping.values():
                    known.update(str(h) for h in (x.get('insert_zinciri') or ()) if h)
            resolved = value if value in known else ""
        if resolved and resolved not in result:
            result.append(str(resolved))
    return tuple(result)


def _kiris_yerlesimlerini_ekle(adaylar, insert_mapping):
    """Placement identity of beam candidates read from block references.

    Two placements of one block give beams with the same definition child
    handles; the reference chain and cell (recorded by the region builder in
    source handles) tell them apart. Only candidates whose analysis entities
    come from a reference get the fields; model-space beams are unchanged.
    """
    if not insert_mapping:
        return
    for aday in adaylar:
        yerler = []
        for h in aday.get("analiz_handle") or ():
            rec = insert_mapping.get(str(h))
            if not rec:
                continue
            zincir = tuple(str(x) for x in (rec.get("insert_zinciri") or (rec.get("kaynak_insert_handle"),)) if x)
            yer = {"insert_zinciri": list(zincir), "yerlesim_kimligi": rec.get("yerlesim_kimligi", ""),
                   "yerlesim_satir": rec.get("yerlesim_satir"), "yerlesim_sutun": rec.get("yerlesim_sutun")}
            if zincir and yer not in yerler:
                yerler.append(yer)
        if len(yerler) == 1:
            aday.update(yerler[0])
        elif yerler:
            aday["kaynak_yerlesimleri"] = yerler


def _bolge_boyut_nesneleri(doc, region):
    """Return top-level DIMENSION records relevant to the selected WCS region."""
    try:
        dimensions = list(doc.modelspace().query("DIMENSION"))
    except _KRITIK_HATALAR:
        raise
    except Exception:
        return []
    if region is None:
        return dimensions
    xmin, ymin, xmax, ymax = region
    selected = []
    for entity in dimensions:
        try:
            points = [entity.dxf.get(name) for name in ("defpoint", "defpoint2", "defpoint3")]
            if any(
                point is not None
                and all(math.isfinite(float(value)) for value in (point.x, point.y))
                and xmin <= float(point.x) <= xmax
                and ymin <= float(point.y) <= ymax
                for point in points
            ):
                selected.append(entity)
        except (AttributeError, TypeError, ValueError):
            continue
    return selected


def _aks_baglam_bolgesi(region, vertical_candidates):
    """Derive a bounded source-axis read halo from the selected plan geometry.

    This area is only for finding contextual axis candidates; the analysis
    region and calibration-reference checks remain unchanged. The padding is
    tied to measured section size and capped relative to the selected region.
    """
    if region is None:
        return None
    try:
        x0, y0, x1, y1 = map(float, region)
        widths = [float(item.kisa_kenar) for item in vertical_candidates or ()
                  if getattr(item, "olcu_durumu", None) == KolonOlcuDurumu.KESIN
                  and math.isfinite(float(item.kisa_kenar)) and float(item.kisa_kenar) > 0]
    except (AttributeError, TypeError, ValueError):
        return None
    span = min(x1 - x0, y1 - y0)
    if not math.isfinite(span) or span <= 0 or not widths:
        return None
    # The outer grid labels sit beyond the support contour by both a bubble
    # radius and its offset from the plan edge. A halo of three observed short
    # dimensions captures that annotation context without expanding the actual
    # analysis region or the calibration-reference gate.
    padding = min(3.0 * statistics.median(widths), 0.1 * span)
    if not math.isfinite(padding) or padding <= 0:
        return None
    return x0 - padding, y0 - padding, x1 + padding, y1 + padding


def _metin_wcs_konumu(entity):
    """Return a TEXT/MTEXT insertion or alignment point in WCS XY."""
    point = metin_wcs_noktasi(entity, hizalama_noktasi=True)
    if not all(math.isfinite(float(value)) for value in (point.x, point.y)):
        return None
    return float(point.x), float(point.y)


def _metin_wcs_kutusu(entity):
    """Return an approximate WCS text extent; font metrics are not glyph truth."""
    try:
        box = ezdxf_bbox.extents([entity], fast=False)
        if not box.has_data:
            return None
        values = (box.extmin.x, box.extmin.y, box.extmax.x, box.extmax.y)
        if not all(math.isfinite(float(value)) for value in values):
            return None
        x0, y0, x1, y1 = (float(value) for value in values)
        if x1 < x0 or y1 < y0:
            return None
        return x0, y0, x1, y1
    except (AttributeError, TypeError, ValueError, ZeroDivisionError):
        return None


def _kollu_kesit_degerlendir(kolon, olcek_modeli=None, fiziksel_olcek_guvenli=True):
    """Class candidate of a straight outline that is not an exact rectangle, read from its arms.

    Only an outline whose vertices the column engine kept (``geometri_noktalari``: a closed,
    plan-plane, arc-free, simple polyline) is measured: ``geometri.ortogonal_kollar`` splits
    it, in its own frame, into its maximal rectangles (one for a rectangle drawn with a
    slip of the pointer, two for an L or a T, three for a U) and states the largest vertex
    slip; ``perde.kollu_kesit_sinifla`` reads the class candidate from the arms with every
    comparison made at the end of the slip interval that speaks against the class, so the
    slip can only withhold a class. Returns ``(sinif, neden, kanit)`` or None when the outline
    cannot be measured (not orthogonal within the stated slip, too many corners, not simple).
    Geometry only: no label, layer name or title is read here.
    """
    from pafta.geometri import KOL_SAPMA_PAYI, ortogonal_kollar
    from pafta.perde import KOLLU_PERDE_ALAN_PAYI, KOL_UZUN_ORANI, kollu_kesit_sinifla
    noktalar = getattr(kolon, 'geometri_noktalari', ()) or ()
    if len(noktalar) < 4 or getattr(kolon, 'yayli_kontur', ()):
        return None
    olcum = ortogonal_kollar(noktalar)
    if olcum is None:
        return None
    sinif, kod, kanit = kollu_kesit_sinifla(olcum)
    n = len(olcum['kollar'])
    if kod == 'KOLLU_KESIT_PERDE_KOLU':
        neden = _mf("Kontur kendi ekseninde dik kollarına ayrılarak ölçüldü ({0} kol): perde oranını ({1}) sağlayan kollar kesit alanının yarısından fazlasını oluşturuyor; yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı",
                    n, yonetmelik.perde_oran_ifadesi())
    elif kod == 'KOLLU_KESIT_KOLLAR_KISA':
        neden = _mf("Kontur kendi ekseninde dik kollarına ayrılarak ölçüldü ({0} kol): hiçbir kol ve konturun kendi boyutları uzun kesit oranına ulaşmıyor; kolon adayıdır, yapı türü doğrulanmadı", n)
    elif kod == 'KOL_OLCUSU_SAPMANIN_ALTINDA':
        neden = _mf("Kontur kendi ekseninde dik kollarına ayrılarak ölçüldü ({0} kol), ancak bir kolun kalınlığı ölçülen çizim kaymasından küçük; sınıf verilmedi", n)
    else:
        neden = _mf("Kontur kendi ekseninde dik kollarına ayrılarak ölçüldü ({0} kol): uzun ya da perde oranına ulaşabilen kol var, ancak perde oranını kesin sağlayan kollar kesitin yarısını oluşturmuyor; kolon/perde türü için ek kanıt gerekli", n)
    kanit = dict(kanit)
    kanit.update({
        'kod': kod, 'kol_sayisi': n, 'kutu_kisa_uzun': [float(v) for v in olcum['kutu']],
        'alan': float(olcum['alan']),
        # The geometric classification limits this reading depends on (owner approved, 2026-12-15).
        'geometrik_siniflandirma_esikleri': {'kol_sapma_payi': KOL_SAPMA_PAYI, 'perde_kolu_alan_payi_esigi': KOLLU_PERDE_ALAN_PAYI,
                             'uzun_kol_orani': KOL_UZUN_ORANI},
        'fiziksel_olculer': None,
    })
    if olcek_modeli is not None and fiziksel_olcek_guvenli:
        try:
            f = olcek_modeli.uzunluk_hamdan_fiziksele
            kanit['fiziksel_olculer'] = {
                'kollar': [{'kalinlik': float(f(kol['kalinlik'])), 'uzunluk': float(f(kol['uzunluk']))}
                           for kol in kanit['kollar']],
                'sapma': float(f(kanit['sapma'])),
            }
        except _KRITIK_HATALAR:
            raise
        except Exception:  # noqa: BLE001 - a physical reading is optional evidence
            kanit['fiziksel_olculer'] = None
    return sinif, neden, kanit


def _dikey_sekil_kodu(kolon):
    """Describe a supported source outline without assigning a physical type."""
    entity = kolon.entity
    if entity is None:
        if kolon.tur == 'CIRCLE':
            return 'DAIRE', 'GEOMETRI_KESIN'
        if kolon.tur == 'LINE_LOOP':
            shape = ortogonal_poligon_ozellikleri(kolon.geometri_noktalari, kapali=True)
            if shape is not None:
                return shape['sekil'], shape['olcu_guveni']
        return 'BELIRSIZ', 'BELIRSIZ'
    if entity.dxftype() != 'LWPOLYLINE' or not entity.closed:
        return 'BELIRSIZ', 'BELIRSIZ'
    normal = entity.dxf.get('extrusion', (0, 0, 1))
    if not all(math.isfinite(float(value)) for value in normal) or abs(normal[0]) > 1e-10 or abs(normal[1]) > 1e-10 or abs(abs(normal[2])-1) > 1e-10:
        return 'BELIRSIZ', 'BELIRSIZ'
    points = list(entity.get_points('xyb'))
    if any(abs(float(point[2])) > 1e-12 for point in points):
        return 'BELIRSIZ', 'BELIRSIZ'
    shape = ortogonal_poligon_ozellikleri([(float(point[0]), float(point[1])) for point in points], kapali=True)
    if shape is None:
        return 'BELIRSIZ', 'BELIRSIZ'
    return shape['sekil'], shape['olcu_guveni']


def _dikey_semantik_haritasi(source_doc):
    """Collect explicit column/wall detail headings keyed by their element code."""
    headings = {}
    if source_doc is None:
        return headings
    code_pattern = re.compile(r'\b([A-Z]{1,5}\s*\d{1,5})\b')
    for entity in metin_sorgusu(source_doc.modelspace()):
        text = entity.dxf.text if entity.dxftype() == 'TEXT' else entity.text
        normalized = ' '.join(str(text).upper().replace('\\P', ' ').split())
        if 'DETAY' not in normalized and 'DETAIL' not in normalized:
            continue
        column = bool(re.search(r'\b(KOLON|COLUMN|SUTUN)\b', normalized))
        wall = bool(re.search(r'\b(PERDE|WALL)\b', normalized))
        if column == wall:
            continue
        point = _metin_wcs_konumu(entity)
        for match in code_pattern.finditer(normalized):
            code = re.sub(r'\s+', '', match.group(1))
            dimensions_match = re.search(
                r"\(?\s*(\d+(?:[.,]\d+)?)\s*[/xX×]\s*(\d+(?:[.,]\d+)?)\s*\)?",
                normalized,
            )
            section_dimensions = None
            if dimensions_match:
                try:
                    section_dimensions = tuple(sorted(
                        float(value.replace(",", "."))
                        for value in dimensions_match.groups()
                    ))
                except (TypeError, ValueError, OverflowError):
                    section_dimensions = None
            headings.setdefault(code, []).append({
                'metin': normalized, 'handle': str(entity.dxf.get('handle', '')),
                'katman': str(entity.dxf.get('layer', '')),
                'konum_wcs': point,
                'sinif': 'KOLON' if column else 'PERDE_ADAYI',
                'kesit_olculeri_yazili': section_dimensions,
            })
    return headings


def _dikey_detay_boyut_sinif_profili(headings):
    """Build a drawing-local, conflict-aware section-to-source-class profile.

    Only explicit column/wall detail headings contribute.  The profile is a
    drawing-semantic hint and never establishes physical units or code
    applicability.  Conflicting source classes for one written section are
    intentionally omitted.
    """
    evidence = {}
    for records in headings.values():
        for record in records:
            dimensions = record.get('kesit_olculeri_yazili')
            member_class = record.get('sinif')
            if (not dimensions or len(dimensions) != 2 or member_class not in
                    ('KOLON', 'PERDE_ADAYI')):
                continue
            if any(not math.isfinite(float(value)) or float(value) <= 0 for value in dimensions):
                continue
            signature = tuple(round(float(value), 6) for value in sorted(dimensions))
            evidence.setdefault(signature, []).append(record)
    profile = {}
    for signature, records in evidence.items():
        classes = {record.get('sinif') for record in records}
        if len(classes) != 1:
            continue
        # A single drawing note can be a local exception or an incomplete
        # annotation. Require independent heading entities before using a
        # dimension family to classify another plan element.
        unique_handles = {record.get('handle') for record in records if record.get('handle')}
        if len(unique_handles) < 2:
            continue
        profile[signature] = {
            'sinif': next(iter(classes)),
            'kesit_olculeri_yazili': signature,
            'kaynak_detay_basliklari': records,
            'kaynak_detay_baslik_sayisi': len(unique_handles),
            'sinif_celiskisi_yok': True,
            'fiziksel_birim_dogrulandi': False,
        }
    return profile


def _dikey_detay_profili_eslestir(dimensions, profile):
    """Match a measured section to an unambiguous written detail family.

    DXF coordinates commonly carry small serialization noise. Matching is
    therefore tolerant at the scale of the measured section, while requiring
    both sides to agree and rejecting class conflicts. This is only a
    drawing-semantic classification hint, never physical calibration.
    """
    if not dimensions or len(dimensions) != 2:
        return None
    measured = tuple(sorted(float(value) for value in dimensions))
    if any(not math.isfinite(value) or value <= 0 for value in measured):
        return None
    matches = []
    for signature, record in profile.items():
        if all(math.isclose(actual, written, rel_tol=0.001, abs_tol=0.02)
               for actual, written in zip(measured, signature)):
            matches.append(record)
    classes = {record.get('sinif') for record in matches}
    if len(classes) != 1 or not matches:
        return None
    # If nearby written dimensions overlap the numeric matching band, they
    # must still resolve to one class and the closest source family.
    matches.sort(key=lambda record: math.dist(
        measured, tuple(record.get('kesit_olculeri_yazili', (math.inf, math.inf)))
    ))
    best_distance = math.dist(measured, tuple(matches[0]['kesit_olculeri_yazili']))
    equally_close = [record for record in matches if math.isclose(
        math.dist(measured, tuple(record['kesit_olculeri_yazili'])),
        best_distance, rel_tol=0.0, abs_tol=1e-9,
    )]
    if len({record.get('sinif') for record in equally_close}) != 1:
        return None
    return matches[0]


def _dikey_kontur_imzasi(kolon):
    """Return a rotation/reflection-independent signature for an exact L outline."""
    points = getattr(kolon, 'geometri_noktalari', None) or ()
    if not points:
        entity = getattr(kolon, 'entity', None)
        if entity is not None and entity.dxftype() == 'LWPOLYLINE' and entity.closed:
            normal = entity.dxf.get('extrusion', (0, 0, 1))
            if (all(math.isfinite(float(value)) for value in normal)
                    and abs(float(normal[0])) < 1e-10
                    and abs(float(normal[1])) < 1e-10
                    and abs(abs(float(normal[2])) - 1.0) < 1e-10):
                raw_points = list(entity.get_points('xyb'))
                if not any(abs(float(vertex[2])) > 1e-12 for vertex in raw_points):
                    points = tuple((float(vertex[0]), float(vertex[1]))
                                   for vertex in raw_points)
    if len(points) < 6:
        return None
    shape = ortogonal_poligon_ozellikleri(points, kapali=True)
    if not shape or shape.get('sekil') != 'L' or shape.get('olcu_guveni') != 'GEOMETRI_KESIN':
        return None
    dimensions = tuple(sorted(float(value) for value in shape.get('yerel_boyutlar', ())))
    arms = shape.get('kol_kalinliklari')
    if len(dimensions) != 2 or not arms or any(
        not math.isfinite(value) or value <= 0 for value in (*dimensions, *arms)
    ):
        return None
    span = max(dimensions)
    # Normalize by the local span to keep the signature independent of
    # rotation, mirror orientation and harmless floating-point noise.
    return ('L', *(round(value / span, 6) for value in dimensions),
            *(round(value / span, 6) for value in sorted(arms)))


def _geometrik_perde_semantik_bagla(source_doc, candidates, region):
    """Attach local tag/detail evidence to compound vertical geometries.

    This adds a drawing-level candidate classification only. It does not
    convert the geometry into a physically verified wall or a code result.
    """
    if source_doc is None or not candidates:
        return
    headings = _dikey_semantik_haritasi(source_doc)
    rx0, ry0, rx1, ry1 = region if region is not None else (-math.inf, -math.inf, math.inf, math.inf)
    texts = []
    pattern = re.compile(r"^([A-Z]{1,5}\s*\d{1,5})(?:\b|\s*\()")
    beam_tag = re.compile(r"^K(?:Z\s*)?-?\s*\d+(?:\b|\s*\()")
    for entity in metin_sorgusu(source_doc.modelspace()):
        raw = entity.dxf.text if entity.dxftype() == "TEXT" else mtext_duz_metni(entity)
        normalized = " ".join(str(raw).upper().replace("\\P", " ").split())
        # Beam IDs near a shared vertical outline are competing nearby text,
        # not column/wall identity labels. Keep their source data available to
        # the beam motor, while preventing them from masking an S/SZ/P-style
        # vertical tag in this independent vertical-element association.
        if beam_tag.match(normalized):
            continue
        match = pattern.match(normalized)
        if not match:
            continue
        point = _metin_wcs_konumu(entity)
        if point is None or not (rx0 <= point[0] <= rx1 and ry0 <= point[1] <= ry1):
            continue
        code = re.sub(r"\s+", "", match.group(1))
        texts.append({"code": code, "text": normalized, "handle": str(entity.dxf.get("handle", "")),
                      "layer": str(entity.dxf.get("layer", "")), "point": tuple(point)})

    def inside(point, polygon):
        x, y = point
        result = False
        for index, (x1, y1) in enumerate(polygon):
            x2, y2 = polygon[(index + 1) % len(polygon)]
            if (y1 > y) != (y2 > y):
                crossing = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
                if x < crossing:
                    result = not result
        return result

    def segment_distance(point, a, b):
        dx, dy = b[0]-a[0], b[1]-a[1]
        length2 = dx*dx + dy*dy
        if length2 <= 0:
            return math.dist(point, a)
        t = max(0.0, min(1.0, ((point[0]-a[0])*dx + (point[1]-a[1])*dy)/length2))
        return math.dist(point, (a[0]+t*dx, a[1]+t*dy))

    for candidate in candidates:
        polygon = candidate.get("koseler") or []
        if len(polygon) < 4:
            continue
        polygon = [(float(point[0]), float(point[1])) for point in polygon]
        dimensions = candidate.get("yerel_boyutlar") or ()
        positive = [float(value) for value in dimensions if math.isfinite(float(value)) and float(value) > 0]
        if not positive:
            continue
        # Context radius follows the measured local cross-section, not a
        # drawing-specific coordinate or a physical-unit assumption.
        radius = 2.0 * min(positive)
        matches = []
        for label in texts:
            distance = 0.0 if inside(label["point"], polygon) else min(
                segment_distance(label["point"], polygon[i], polygon[(i + 1) % len(polygon)])
                for i in range(len(polygon))
            )
            if distance <= radius:
                matches.append((distance, label))
        matches.sort(key=lambda item: (item[0], item[1]["handle"]))
        if not matches:
            continue
        closest = matches[0][0]
        near_ties = [item for item in matches if math.isclose(item[0], closest, rel_tol=0, abs_tol=1e-9)]
        if len(near_ties) != 1 or (len(matches) > 1 and matches[1][0] < 1.5 * max(closest, 1e-9)):
            candidate["kaynak_semantik_kaniti"] = {
                "durum": "YAKIN_ETIKET_BIRDEN_FAZLA_GEOMETRI_ADAYI",
                "etiket_adaylari": [{**label, "distance_raw": distance} for distance, label in matches],
                "physical_type_verified": False,
            }
            continue
        label = matches[0][1]
        detail_records = headings.get(label["code"], [])
        classes = {item["sinif"] for item in detail_records}
        source_class = next(iter(classes)) if len(classes) == 1 else None
        candidate["kaynak_semantik_kaniti"] = {
            "durum": "PLAN_ETIKETI_VE_DETAY_BAGLAMI" if detail_records else "YAKIN_PLAN_ETIKETI",
            "plan_etiketi": {**label, "distance_raw": closest},
            "detay_basliklari": detail_records,
            "kaynak_tur_adayi": source_class,
            "physical_type_verified": False,
            "gerekce": (
                _m("Yerel plan etiketi, aynı kodu taşıyan perde detay başlığıyla eşleşti; bu pafta içi sınıflandırma kanıtıdır, fiziksel doğrulama veya yönetmelik sonucu değildir.")
                if source_class == "PERDE_ADAYI" else
                _m("Yerel plan etiketi geometriyle ilişkilendirildi; kaynak detay başlığı kesin yapı türü vermiyor.")
            ),
        }


def _perde_semantigini_dikeylere_aktar(verticals, candidates):
    """Keep source tag/detail provenance on the unified vertical record too.

    Geometry and physical classification are left unchanged. This only joins
    the already computed source evidence to a record with the same source
    handle, so reports do not lose the wall candidate's provenance.
    """
    by_handle = {
        str(candidate.get("kaynak_handle")): candidate.get("kaynak_semantik_kaniti")
        for candidate in candidates
        if candidate.get("kaynak_handle") and candidate.get("kaynak_semantik_kaniti")
    }
    for item in verticals:
        handle = str(item.get("handle") or "")
        evidence = by_handle.get(handle)
        if evidence and not item.get("kaynak_semantik_kaniti"):
            item["kaynak_semantik_kaniti"] = evidence


def _dikey_semantik_etiketleri(source_doc, kolonlar, headings, region,
                              excluded_label_handles=()):
    """Link a local source tag to one geometry, including a nearby plan tag."""
    if source_doc is None:
        return {}
    excluded_label_handles = {str(handle) for handle in excluded_label_handles if handle}
    xmin, ymin, xmax, ymax = region if region is not None else (-math.inf, -math.inf, math.inf, math.inf)
    labels = []
    code_pattern = re.compile(r'([A-Z]{1,5}\s*\d{1,5})')
    for entity in metin_sorgusu(source_doc.modelspace()):
        source_handle = str(getattr(entity, '_sca_annotation_source_handle', None) or entity.dxf.get('handle', ''))
        # A source annotation already linked to a beam axis is not a second,
        # competing vertical-element label merely because it lies near a
        # column outline at a beam-column joint.
        if source_handle in excluded_label_handles:
            continue
        text = entity.dxf.text if entity.dxftype() == 'TEXT' else entity.text
        normalized = ' '.join(str(text).upper().replace('\\P', ' ').split())
        match = re.fullmatch(r'([A-Z]{1,5}\s*\d{1,5})', normalized)
        if not match:
            continue
        code = re.sub(r'\s+', '', match.group(1))
        point = _metin_wcs_konumu(entity)
        if point is None or not (xmin <= point[0] <= xmax and ymin <= point[1] <= ymax):
            continue
        labels.append({'code': code, 'metin': normalized, 'handle': source_handle,
                       'katman': str(entity.dxf.get('layer', '')), 'konum_wcs': point,
                       'text_bbox_wcs': _metin_wcs_kutusu(entity)})

    assignments = {}
    label_owners = {}
    # The outline code depends only on the candidate; computing it once per
    # candidate instead of once per (label, candidate) pair (G02 profile §38).
    shape_cache = {}
    # Conservative prefilter (labels x candidates was 15 s on G02 in the
    # profile): a match needs distance 0 or distance <= association_limit,
    # and association_limit <= 2 * kisa_kenar. Candidates whose box, grown by
    # that reach plus relative slack, misses the label point/text box cannot
    # match. Non-finite boxes or sides always take the exact path.
    import numpy as np
    candidate_list = list(kolonlar)
    def numeric_row(candidate):
        try:
            row = [float(v) for v in candidate.kutu] + [float(candidate.kisa_kenar)]
            return row if len(row) == 5 else [math.nan] * 5
        except (TypeError, ValueError, AttributeError, OverflowError):
            return [math.nan] * 5
    rows = np.array([numeric_row(c) for c in candidate_list], dtype=float).reshape(-1, 5)
    boxes, sides = rows[:, :4], rows[:, 4]
    finite_rows = np.isfinite(boxes).all(axis=1) & np.isfinite(sides)
    scale = max(1.0, float(np.abs(boxes[finite_rows]).max())) if finite_rows.any() else 1.0
    reach = np.where(finite_rows & (sides > 0), 2 * np.abs(sides), 0.0) * (1 + 1e-9) + 1e-9 * scale
    for label in labels:
        x, y = label['konum_wcs']
        matches = []
        qx0 = qx1 = float(x)
        qy0 = qy1 = float(y)
        query_box = label.get('text_bbox_wcs')
        if query_box and all(math.isfinite(float(v)) for v in query_box):
            qx0, qx1 = min(qx0, *map(float, query_box[0::2])), max(qx1, *map(float, query_box[0::2]))
            qy0, qy1 = min(qy0, *map(float, query_box[1::2])), max(qy1, *map(float, query_box[1::2]))
        with np.errstate(invalid='ignore'):
            near = ((boxes[:, 0] - reach <= qx1) & (boxes[:, 2] + reach >= qx0)
                    & (boxes[:, 1] - reach <= qy1) & (boxes[:, 3] + reach >= qy0))
        for index in np.flatnonzero(near | ~finite_rows).tolist():
            candidate = candidate_list[index]
            x0, y0, x1, y1 = candidate.kutu
            distance = math.hypot(max(x0-x, 0.0, x-x1), max(y0-y, 0.0, y-y1))
            relation = 'YAKIN_KESIT_ETIKETI'
            if distance == 0:
                matches.append((0.0, index, 'ANKRAJ_KESIT_ICINDE'))
                continue
            text_box = label.get('text_bbox_wcs')
            if text_box:
                tx0, ty0, tx1, ty1 = text_box
                text_distance = math.hypot(
                    max(x0-tx1, 0.0, tx0-x1),
                    max(y0-ty1, 0.0, ty0-y1),
                )
                if text_distance < distance:
                    distance = text_distance
                    relation = 'YAKLASIK_METIN_GOVDESI'
                if distance == 0:
                    matches.append((0.0, index, relation))
                    continue
            if index not in shape_cache:
                shape_cache[index] = _dikey_sekil_kodu(candidate)
            shape, confidence = shape_cache[index]
            # A tag just outside a rectangular outline is common in structural
            # plans. Use the short side as the geometric scale. If the
            # measured text body is available, allow the body height beyond
            # that local cross-section distance; this links labels whose
            # insertion anchor is offset while the text itself remains near
            # the outline. Candidate and label uniqueness checks below remain
            # mandatory, and rotated/irregular outlines are not relaxed.
            association_limit = candidate.kisa_kenar * 1.25
            if text_box:
                text_body_height = min(abs(tx1 - tx0), abs(ty1 - ty0))
                if math.isfinite(text_body_height) and text_body_height > 0:
                    association_limit = max(
                        association_limit,
                        candidate.kisa_kenar + min(text_body_height, candidate.kisa_kenar),
                    )
            if (shape == 'DIKDORTGEN' and confidence == 'GEOMETRI_KESIN'
                    and candidate.kisa_kenar > 0
                    and distance <= association_limit):
                matches.append((distance, index, relation))
        if not matches:
            continue
        matches.sort()
        if len(matches) > 1 and math.isclose(matches[0][0], matches[1][0], rel_tol=0, abs_tol=1e-12):
            continue
        distance, index, relation = matches[0]
        assignments.setdefault(index, []).append({**label, 'iliski_turu': relation,
                                                   'kesite_uzaklik_ham': distance})
        label_owners.setdefault(label['handle'], set()).add(index)
    # Infer label families from unambiguous labels in this selected region.
    # Dimension/reference codes can sit beside a column and compete with its
    # S/SZ/P-style tag; use the local plan's own unambiguous label convention
    # rather than a project-wide prefix list.
    family_counts = Counter()
    for values in assignments.values():
        if len(values) != 1 or len(label_owners.get(values[0]['handle'], ())) != 1:
            continue
        family = re.match(r'[A-Z]+', values[0]['code'])
        if family:
            family_counts[family.group(0)] += 1
    dominant_family = None
    if family_counts:
        ordered_families = family_counts.most_common()
        if ordered_families[0][1] >= 2 and (
            len(ordered_families) == 1 or ordered_families[0][1] > ordered_families[1][1]
        ):
            dominant_family = ordered_families[0][0]

    result = {}
    for index, values in assignments.items():
        values = [value for value in values
                  if len(label_owners.get(value['handle'], ())) == 1]
        selected = None
        rejected = []
        if len(values) == 1:
            selected = values[0]
        elif len(values) > 1 and dominant_family:
            local_family_values = [
                value for value in values
                if (re.match(r'[A-Z]+', value['code']) or [None])[0] == dominant_family
            ]
            if len(local_family_values) == 1:
                selected = local_family_values[0]
                rejected = [value for value in values if value is not selected]
        if selected is not None:
            result[index] = {
                **selected,
                'alternatif_etiket_adaylari': [
                    {**value, 'dislama_gerekcesi': 'SECILI_BOLGEDEKI_TEKIL_DUSEY_ETIKET_AILESIYLE_UYUSMUYOR'}
                    for value in rejected
                ],
            }
    # A text reused by multiple nearby candidates remains an unresolved link.
    return result


_KIRIS_KUTU_ONBELLEGI: dict = {}


def _kiris_kutu_on_elemesi(kiris_adaylari, box, pad):
    """Indices (ascending) of candidates whose end-point box, grown by the
    candidate's measured half width plus ``pad``, may touch ``box``.

    Speed only: line_intersects_box(points, box, m) can be true only when the
    segment's bounding box overlaps ``box`` grown by m. Rows that cannot be
    read as two finite 2D end points are always kept; the caller repeats
    every exact test (1 800 columns x 3 400 beams: 6 million calls).
    """
    import numpy as np

    key = id(kiris_adaylari)
    onbellek = yuva("kat.kiris_kutu", _KIRIS_KUTU_ONBELLEGI)
    cached = onbellek.get(key)
    if cached is None or cached[0] is not kiris_adaylari:
        rows, keep_always = [], []
        for candidate in kiris_adaylari:
            row = (math.nan,) * 5
            try:
                geometry = candidate.get('geometri')
                (x0, y0), (x1, y1) = geometry[0], geometry[-1]
                x0, y0, x1, y1 = map(float, (x0, y0, x1, y1))
                width = candidate.get('kanitlar', {}).get('kesit_notu', {}).get('geometrik_genislik_ham')
                try:
                    width = float(width)
                    half = width / 2.0 if math.isfinite(width) and width > 0 else 0.0
                except (TypeError, ValueError, OverflowError):
                    half = 0.0
                row = (min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), half)
            except (TypeError, ValueError, IndexError, AttributeError, KeyError):
                pass
            rows.append(row)
            keep_always.append(not all(math.isfinite(v) for v in row))
        cached = (kiris_adaylari, np.array(rows, dtype=float).reshape(-1, 5), np.array(keep_always, dtype=bool))
        onbellek.clear()
        onbellek[key] = cached
    _same, data, keep = cached
    bx0, by0, bx1, by1 = box
    grow = data[:, 4] + pad
    with np.errstate(invalid="ignore", over="ignore"):
        hit = ((data[:, 2] + grow >= bx0) & (data[:, 0] - grow <= bx1)
               & (data[:, 3] + grow >= by0) & (data[:, 1] - grow <= by1))
    return np.flatnonzero(hit | keep).tolist()


def _dikey_kiris_baglantilari(kolon, kiris_adaylari):
    """Report geometric beam/outline proximity without asserting support.

    A beam axis may stop at the face of a column or be eccentric to its
    centroid.  When a measured beam width is available, the swept section
    envelope can therefore approach the real outline even though its axis
    does not cross the column's bounding box.  The relation remains a
    candidate and is never a structural adequacy check.
    """
    if not kiris_adaylari:
        return []
    outline = getattr(kolon, "geometri_noktalari", None)
    if not outline or len(outline) < 3:
        outline = None
    daire = getattr(kolon, "daire_wcs", None) if outline is None else None
    if daire is not None:
        try:
            (dcx, dcy), dr = daire
            dcx, dcy, dr = float(dcx), float(dcy), float(dr)
            daire = (dcx, dcy, dr) if all(math.isfinite(v) for v in (dcx, dcy, dr)) and dr > 0 else None
        except (TypeError, ValueError):
            daire = None
    coordinate_scale = max(1.0, *(abs(float(value)) for value in (kolon.kutu or ())[:4])) if kolon.kutu else 1.0
    tolerance = temas_sayisal_toleransi(coordinate_scale)
    outline_box = None
    if outline is not None:
        try:
            xs = [float(point[0]) for point in outline]
            ys = [float(point[1]) for point in outline]
            if all(math.isfinite(value) for value in xs + ys):
                outline_box = (min(xs), min(ys), max(xs), max(ys))
        except (TypeError, ValueError, IndexError):
            outline_box = None
    # A segment farther than the reporting limit from the outline's bounding
    # box is farther still from the outline inside it: no relation can be
    # reported, so the exact distance is not computed (G02 profile §38).
    box_margin = 4 * tolerance + 1e-9 * coordinate_scale
    matches = []
    if daire is not None:
        outline_box = (daire[0] - daire[2], daire[1] - daire[2], daire[0] + daire[2], daire[1] + daire[2])
    prefilter_box = outline_box if outline is not None or daire is not None else (kolon.kutu[:4] if kolon.kutu else None)
    candidates = kiris_adaylari
    try:
        if prefilter_box is not None:
            fbox = tuple(float(v) for v in prefilter_box)
            if len(fbox) == 4 and all(math.isfinite(v) for v in fbox):
                span = max(1.0, *(abs(v) for v in fbox))
                pad = (tolerance + box_margin) * (1 + 1e-6) + 1e-6 * span
                candidates = [kiris_adaylari[i] for i in _kiris_kutu_on_elemesi(kiris_adaylari, fbox, pad)]
    except (TypeError, ValueError, OverflowError):
        candidates = kiris_adaylari
    for candidate in candidates:
        geometry = candidate.get('geometri')
        if not isinstance(geometry, (tuple, list)) or len(geometry) < 2:
            continue
        relation = None
        gap = None
        half_width = None
        if outline is not None or daire is not None:
            section = candidate.get('kanitlar', {}).get('kesit_notu', {})
            raw_width = section.get('geometrik_genislik_ham')
            try:
                width = float(raw_width)
                if math.isfinite(width) and width > 0:
                    half_width = width / 2.0
            except (TypeError, ValueError, OverflowError):
                pass
            limit = (half_width or 0.0) + tolerance
            if (outline_box is not None and math.isfinite(limit)
                    and not line_intersects_box(geometry, outline_box, limit + box_margin)):
                continue
            if outline is not None:
                gap = segment_poligon_mesafesi((geometry[0], geometry[-1]), outline)
            else:
                # Distance from the beam axis to the circle boundary or disc.
                gap = max(0.0, _nokta_dogru_parcasi_uzakligi(
                    (daire[0], daire[1]), geometry[0], geometry[-1]) - daire[2])
            if gap is not None and gap <= tolerance:
                relation = 'CENTERLINE_TOUCHES_SOURCE_OUTLINE'
            elif gap is not None and half_width is not None and gap <= half_width + tolerance:
                relation = 'MEASURED_WIDTH_ENVELOPE_NEAR_SOURCE_OUTLINE'
            elif (half_width is None
                  and (daire is not None
                       or getattr(getattr(kolon, "olcu_durumu", None), "name", "KESIN") != "KESIN")
                  and kolon.kutu and line_intersects_box(geometry, kolon.kutu, tolerance)):
                # CD-15 contours (circles, L/U/T) must not hide a contact the
                # box fallback reported when the beam width is unknown: the
                # axis of a beam framing into a column may stop short of its
                # outline. Kept as the same unverified fallback relation.
                # F2: the gap is the measured distance to the real outline
                # (positive here); the box is only why the relation is kept.
                relation = 'CENTERLINE_INTERSECTS_AXIS_ALIGNED_BOX_FALLBACK'
        elif kolon.kutu and line_intersects_box(geometry, kolon.kutu, tolerance):
            # F2: no verified outline, so the distance to the section is
            # unknown (None), not zero: the box only bounds it.
            relation = 'CENTERLINE_INTERSECTS_AXIS_ALIGNED_BOX_FALLBACK'
            gap = None
        if relation:
            proof = candidate.get('kanitlar', {}).get('geometri', {})
            matches.append({
                'kaynak_handleleri': list(candidate.get('kaynak_handle', ())),
                'etiket': proof.get('etiket') or candidate.get('etiket'),
                'durum': proof.get('durum', ''),
                'geometri_wcs': [list(geometry[0]), list(geometry[-1])],
                'outline_gap_raw': gap,
                'beam_half_width_raw': half_width,
                'relation': relation,
                'physical_support_verified': False,
            })
    return matches


_YAPISAL_ETIKET_DURUMLARI = frozenset({
    "YEREL_ETIKET_VE_TASIYICI_BAGLANTI", "PLAN_ETIKETI_VE_DETAY_BAGLAMI", "PERDE_ETIKETI_IKI_OLCUSUYLE_ESLESTI"})


def _kirisleri_perde_seritlerinden_ayir(kiris_sonuc, seritler, tol) -> int:
    """Drop beam candidates lying in a tagged wall strip on the shared beam layer.

    A candidate goes when its two source faces are the strip's face pair, or
    when its axis runs along the strip (parallel) with its midpoint inside the
    strip. Returns the number of candidates removed.
    """
    tol = max(float(tol or 0.0), 0.0)

    def icinde(p, q, serit):
        (ax, ay), (bx, by) = serit.eksen
        L = math.hypot(bx - ax, by - ay)
        if L <= 0:
            return False
        ux, uy = (bx - ax) / L, (by - ay) / L
        dx, dy = q[0] - p[0], q[1] - p[1]
        d = math.hypot(dx, dy)
        if d <= 0 or abs((dx * ux + dy * uy) / d) < 0.999:
            return False
        mx, my = (p[0] + q[0]) / 2 - ax, (p[1] + q[1]) / 2 - ay
        s = mx * ux + my * uy
        o = mx * -uy + my * ux
        return -tol <= s <= L + tol and abs(o) <= serit.kalinlik / 2 + tol

    tutamaklar = [set(s.handles) for s in seritler]

    def perdede(aday):
        hs = {str(h) for h in (aday.get("analiz_handle") or [])}
        if len(hs) >= 2 and any(hs <= t for t in tutamaklar):
            return True
        g = aday.get("geometri") or []
        return len(g) == 2 and any(icinde(g[0], g[1], s) for s in seritler)

    once = len(kiris_sonuc.guvenilir_adaylar) + len(kiris_sonuc.belirsiz_adaylar)
    kiris_sonuc.guvenilir_adaylar = [a for a in kiris_sonuc.guvenilir_adaylar if not perdede(a)]
    kiris_sonuc.belirsiz_adaylar = [a for a in kiris_sonuc.belirsiz_adaylar if not perdede(a)]
    kiris_sonuc.nihai_kirisler = [(p, q) for p, q in kiris_sonuc.nihai_kirisler
                                  if not any(icinde(p, q, s) for s in seritler)]
    return once - len(kiris_sonuc.guvenilir_adaylar) - len(kiris_sonuc.belirsiz_adaylar)


_KIRIS_ETIKETI_ESLESTI = frozenset({"KAYNAKTA_ESLESTI", "KAYNAKTA_SEGMENT_GRUBUYLA_ESLESTI"})
_SUREKLI_CIZGI_TIPLERI = frozenset({"", "continuous", "byblock", "solid"})


def _varlik_kalemi(doc, e):
    """(colour, lineweight, linetype) of ``e`` with BYLAYER resolved; lineweight -3 is the default."""
    try:
        lay = doc.layers.get(e.dxf.layer)
        l_renk, l_kal = int(lay.dxf.get("color", 7)), int(lay.dxf.get("lineweight", -3))
        l_tip = str(lay.dxf.get("linetype", "Continuous"))
    except _KRITIK_HATALAR:
        raise
    except Exception:  # noqa: BLE001 - a layer missing from the table has AutoCAD's defaults
        l_renk, l_kal, l_tip = 7, -3, "Continuous"
    renk = int(e.dxf.get("color", 256))
    kal = int(e.dxf.get("lineweight", -1))
    tip = str(e.dxf.get("linetype", "BYLAYER"))
    return (abs(l_renk if renk in (0, 256) else renk), l_kal if kal == -1 else kal,
            (l_tip if tip.casefold() == "bylayer" else tip).casefold())


def _kolon_kalemleri(doc, kolonlar) -> set:
    """Pens (colour, lineweight) of the measured column outlines."""
    out = set()
    for k in kolonlar:
        h = getattr(k, "handle", None)
        e = doc.entitydb.get(str(h)) if h else None
        if e is not None:
            try:
                out.add(_varlik_kalemi(doc, e)[:2])
            except _KRITIK_HATALAR:
                raise
            except Exception:  # noqa: BLE001
                continue
    return out


def _perde_bicimli_serit(doc, aday, tutamaklar, kolon_kalemleri):
    """The wall-shaped strip a beam candidate equals with nothing to tell the two apart, else None.

    ``tutamaklar`` pairs each strip's handle set with the strip. Evidence that separates a
    beam from a cut wall: its own matched beam tag, a non-continuous (hidden) linetype, or
    a pen different from the column outlines.
    """
    hs = {str(h) for h in (aday.get("analiz_handle") or [])}
    serit = next((s for t, s in tutamaklar if len(hs) >= 2 and hs <= t), None)
    if serit is None:
        return None
    if aday.get("kanitlar", {}).get("kaynak_etiket", {}).get("durum") in _KIRIS_ETIKETI_ESLESTI:
        return None
    kalemler = []
    for h in sorted(hs):
        e = doc.entitydb.get(h)
        if e is not None:
            try:
                kalemler.append(_varlik_kalemi(doc, e))
            except _KRITIK_HATALAR:
                raise
            except Exception:  # noqa: BLE001
                pass
    if not kalemler:
        return None
    if any(k[2] not in _SUREKLI_CIZGI_TIPLERI for k in kalemler):
        return None
    if kolon_kalemleri and all(k[:2] not in kolon_kalemleri for k in kalemler):
        return None
    return serit


def _perde_bicimli_kirisleri_belirsizlestir(doc, kiris_sonuc, seritler, kolon_kalemleri) -> int:
    """Geometric beams that are equally a wall strip, with nothing to tell them apart, become BELIRSIZ.

    In plan, two parallel faces a wall thickness apart that stand at a column
    are a beam below the slab or a cut wall: geometry alone does not decide.
    A tag or the column pen moved such pairs into the wall list, and their
    absence moved the same source pair back into the reliable beam list
    (2026-12-14 Astra audit A1: G01 24, P016 10, P026/G13 12 pairs). The pair
    keeps the reliable beam class only with evidence that separates it from a
    wall: its own matched beam tag, a non-continuous (hidden) linetype, or a
    pen different from the column outlines. Otherwise it stays in the beam
    list as BELIRSIZ and records both hypotheses. Returns the count.
    """
    if not seritler:
        return 0
    tutamaklar = [(set(s.handles), s) for s in seritler]
    tasinan = []
    for aday in kiris_sonuc.guvenilir_adaylar:
        serit = _perde_bicimli_serit(doc, aday, tutamaklar, kolon_kalemleri)
        if serit is not None:
            tasinan.append((aday, serit))
    if not tasinan:
        return 0
    gerekce_perde = _m("Kolona dayanan iki paralel yüz çizgisi: aralığı perde kalınlığı ve ortak boyu perde oranında; kiriş de perde de olabilir. Kiriş etiketi, kesikli çizgi tipi ya da kolondan farklı kalem gibi ayırt edici bir kanıt yok; kesin rol atanmadı")
    gerekce_dusey = _m("Kolona dayanan iki paralel yüz çizgisi: aralığı perde kalınlığında, ortak boyu perde oranının altında; kiriş de kesilmiş kısa bir düşey eleman da olabilir. Kiriş etiketi, kesikli çizgi tipi ya da kolondan farklı kalem gibi ayırt edici bir kanıt yok; kesin rol atanmadı")
    for aday, serit in tasinan:
        perde = perde_orani_sinifla(serit.kalinlik, serit.uzunluk) == "PERDE_ADAYI"
        gerekce = gerekce_perde if perde else gerekce_dusey
        aday.setdefault("kanitlar", {})["rakip_hipotez"] = {
            "durum": "KIRIS_VEYA_PERDE_AYIRT_EDILEMEDI" if perde else "KIRIS_VEYA_DUSEY_ELEMAN_AYIRT_EDILEMEDI",
            "hipotezler": ["KIRIS", "PERDE_ADAYI" if perde else "DUSEY_ELEMAN"],
            "kalinlik_ham": serit.kalinlik,
            "ortak_boy_ham": serit.uzunluk,
            "gerekce": gerekce,
        }
        aday["siniflandirma_belirsizlik_gerekcesi"] = gerekce
        aday["fiziksel_tur"] = "BELIRSIZ"
        aday["fiziksel_kiris_dogrulandi"] = False
        aday["guven"] = "BELIRSIZ"
    kimlik = {id(a) for a, _s in tasinan}
    kiris_sonuc.guvenilir_adaylar = [a for a in kiris_sonuc.guvenilir_adaylar if id(a) not in kimlik]
    kiris_sonuc.belirsiz_adaylar = list(kiris_sonuc.belirsiz_adaylar) + [a for a, _s in tasinan]
    return len(tasinan)


def _serit_iliskileri(s, doc=None):
    """Source relations of a strip's two faces with their real DXF type and segment index.

    The faces are an open pair, never a closed loop (2026-12-14 Astra audit
    A7: an LWPOLYLINE face was reported as LINE, the pair as LINE_LOOP).
    """
    segment = {h: i for h, i in (s.segmentler or ())}
    out = []
    for h in s.handles:
        tur = "LINE"
        if doc is not None:
            e = doc.entitydb.get(str(h))
            if e is not None:
                tur = e.dxftype()
        iliski = {"cocuk_handle": h, "ebeveyn_insert_handle": "", "insert_zinciri": (),
                  "yerlesim_kimligi": "", "entity_turu": tur, "temsil": "ACIK_CIZGI_CIFTI"}
        if h in segment:
            iliski["segment_indeksi"] = segment[h]
        out.append(iliski)
    return tuple(out)


def _etiketli_seritten_perdeler(seritler, kalem=False, doc=None):
    """PerdeBilgi for each tagged wall strip (measured rectangle between its two faces)."""
    from pafta.perde import PerdeBilgi
    out = []
    for s in seritler:
        xs = [p[0] for p in s.koseler]
        ys = [p[1] for p in s.koseler]
        kisa, uzun = sorted((s.kalinlik, s.uzunluk))
        sinif = perde_orani_sinifla(kisa, uzun)
        iliski = _serit_iliskileri(s, doc)
        out.append(PerdeBilgi(
            merkez=((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2), uzunluk=uzun, kalinlik=kisa,
            oran=uzun / kisa if kisa > 0 else 0.0, eksen=s.eksen,
            tur="ETIKETLI_CIZGI_CIFTI" if s.etiket else "ACIK_CIZGI_CIFTI",
            handle=s.handles[0], katman=s.katman, kaynak_handle=s.handles[0],
            geometri_dogrulandi=True, geometri_noktalari=tuple(s.koseler),
            kutu=(min(xs), min(ys), max(xs), max(ys)), alan=kisa * uzun,
            sinif=sinif or "BELIRSIZ",
            sinif_gerekcesi=(_mf("Perde etiketi {0}: iki ölçüsü kiriş katmanındaki bir çizgi çiftiyle eşleşti; yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı", s.etiket)
                             if s.etiket else
                             _m("Kolon kalemiyle çizilmiş kiriş katmanında iki paralel yüz çizgisi: aralığı perde kalınlığı, ortak boyu perde oranında ve ucu bir düşey elemana dayanıyor; etiketsiz, yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı")
                             if kalem else
                             _m("Kolon katmanında iki paralel yüz çizgisi: aralığı perde kalınlığı, ortak boyu perde oranında ve ucu bir düşey elemana dayanıyor; etiketsiz, yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı")),
            # Strip faces are read from the analysed document itself.
            kaynak_iliskileri=iliski, analiz_handle=s.handles[0]))
    return out


def _etiketli_serit_semantigi(verticals, seritler, kaynak_eslemesi):
    """The wall tag that measured a strip is that wall's source tag."""
    by_handle = {s.handles[0]: s for s in seritler if s.etiket}
    for item in verticals:
        serit = by_handle.get(str(item.get("analiz_handle") or ""))
        if serit is None or item.get("kaynak_semantik_kaniti") or str(item.get("katman")) != serit.katman:
            continue
        item["kaynak_semantik_kaniti"] = {
            "durum": "PERDE_ETIKETI_IKI_OLCUSUYLE_ESLESTI",
            "etiket": serit.etiket,
            "etiket_handle": str(kaynak_eslemesi.get(serit.etiket_handle) or serit.etiket_handle),
            "etiket_katmani": serit.etiket_katmani,
            "etiket_konum_wcs": list(serit.etiket_konumu),
            "eslesme_turu": "PERDE_ETIKETI_KALINLIK_VE_BOY",
            "detay_basliklari": [],
            "physical_type_verified": False,
        }


def _dikey_siniflandir(doc, kolonlar, perdeler, birim, zorla, kolon_katmanlari,
                       source_doc=None, analiz_bolgesi=None, olcek_modeli=None,
                       fiziksel_olcek_guvenli=True, kiris_adaylari=None,
                       ortak_katman_kullanici_celiskisi=True, geometri_kaydi=None):
    """Kesit boyutu ve katman kanıtını korur; yapı türünü kesinleştirmez.

    ``geometri_kaydi``: optional list that receives ``(record, source object)`` for every
    record returned, so a later pass can use the measured outline the record does not carry.
    """
    kaynak = getattr(doc, '_bolge_kaynak_handle', {})
    kaynak_insertleri = getattr(doc, '_bolge_kaynak_insert', {})
    isolated = hasattr(doc, '_bolge_kaynak_handle')
    layers = {x.upper() for x in kolon_katmanlari}
    semantic_source = source_doc if source_doc is not None else doc
    # Read-only source: classify its annotations once for every box below.
    context_observations = None

    def context_notes_near(box):
        nonlocal context_observations
        if context_observations is None:
            context_observations = source_context_annotation_observations(semantic_source)
        return source_context_annotations_near_box(semantic_source, box, context_observations)
    headings = _dikey_semantik_haritasi(semantic_source)
    section_class_profile = _dikey_detay_boyut_sinif_profili(headings)
    beam_label_handles = {
        str(label.get('kaynak_handle'))
        for candidate in (kiris_adaylari or ())
        for label in (candidate.get('kanitlar', {}).get('kaynak_etiket'),)
        if isinstance(label, dict)
        and label.get('durum') == 'KAYNAKTA_ESLESTI'
        and label.get('kaynak_handle')
    }
    semantic_labels = _dikey_semantik_etiketleri(
        semantic_source, kolonlar, headings, analiz_bolgesi,
        excluded_label_handles=beam_label_handles,
    )
    l_shape_class_evidence = {}
    for candidate_index, candidate in enumerate(kolonlar):
        label = semantic_labels.get(candidate_index)
        if not label:
            continue
        signature = _dikey_kontur_imzasi(candidate)
        records = headings.get(label.get('code'), ())
        classes = {record.get('sinif') for record in records}
        if signature and len(classes) == 1:
            l_shape_class_evidence.setdefault(signature, []).extend(records)
    labels = []
    notes = []
    for e in doc.modelspace().query('TEXT'):
        if e.dxf.layer.upper() not in layers:
            continue
        value=e.dxf.text.strip()
        note = re.fullmatch(r'\(?\s*(\d+(?:[.,]\d+)?)\s*[/xX×]\s*(\d+(?:[.,]\d+)?)\s*\)?', value)
        if note:
            pos=e.ocs().to_wcs(e.dxf.insert)
            notes.append(((pos.x,pos.y), tuple(sorted(float(x.replace(',','.')) for x in note.groups())),
                          _kaynak_handle_coz(e.dxf.handle, kaynak, isolated), e.dxf.handle))
        if re.fullmatch(r'[A-Za-zÇĞİÖŞÜçğıöşü]{1,8}\s*\d{1,5}', value):
            pos=e.ocs().to_wcs(e.dxf.insert)
            labels.append((value, (pos.x,pos.y), _kaynak_handle_coz(e.dxf.handle, kaynak, isolated), e.dxf.handle))
    result=[]; by_entity={}
    for candidate_index, k in enumerate(kolonlar):
        exact = k.olcu_durumu == KolonOlcuDurumu.KESIN and all(math.isfinite(v) and v > 0 for v in (k.kisa_kenar,k.uzun_kenar))
        if k.tur == 'LINE_LOOP':
            exact = exact and len(k.geometri_noktalari) == 4
        if k.entity is not None and k.entity.dxftype() == 'LWPOLYLINE':
            normal=k.entity.dxf.get('extrusion',(0,0,1))
            exact = exact and all(math.isfinite(v) for v in normal) and abs(normal[0]) < 1e-10 and abs(normal[1]) < 1e-10 and abs(abs(normal[2])-1) < 1e-10
        oran = k.uzun_kenar/k.kisa_kenar if exact else None
        kollu = None
        if not exact:
            sinif, neden = 'BELIRSIZ', _m('Kesit ölçüsü doğrulanamadı')
            # An L/T/U outline, or a rectangle drawn with a slip of the pointer: measured by
            # its arms. Placed before the label/detail-heading evidence so that a conflict
            # between the two is handled exactly as for a rectangle (BELIRSIZ).
            kollu = _kollu_kesit_degerlendir(k, olcek_modeli, fiziksel_olcek_guvenli)
            if kollu is not None:
                sinif, neden = kollu[0], kollu[1]
        elif perde_orani_tam_alti(k.kisa_kenar, k.uzun_kenar):
            sinif, neden = 'PERDE_ADAYI', _mf("Doğrulanmış kesit; {0}; yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı", tam_alti_gerekcesi())
        elif _perde_orani_adayi(k.kisa_kenar, k.uzun_kenar):
            sinif, neden = 'PERDE_ADAYI', _mf('Doğrulanmış kesit oranı {0}; yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı', yonetmelik.perde_oran_ifadesi())
        elif oran >= 3:
            sinif, neden = 'BELIRSIZ', _m('Uzun kesit: kolon/perde türü için ek kanıt gerekli')
        else:
            sinif, neden = 'KOLON', _m('Seçili kolon katmanında doğrulanmış kesit; yapı türü adaydır')
        near=sorted((math.dist(k.merkez,p),v,h,ah) for v,p,h,ah in labels)
        label=None
        if near and exact and near[0][0] <= 1.5*k.uzun_kenar and (len(near)==1 or near[1][0] > 1.5*near[0][0]):
            label={'metin':near[0][1], 'handle':near[0][2], 'analiz_handle':near[0][3],
                   'kaynak_handle_guveni':'DOGRULANDI' if near[0][2] else 'BELIRSIZ',
                   'mesafe':near[0][0], 'guven':'YAKINLIK_ADAYI'}
        note_result=None
        if label:
            label_pos=next(p for v,p,h,ah in labels if ah==label['analiz_handle'])
            nearby=sorted((math.dist(label_pos,p), dims, h, ah) for p,dims,h,ah in notes)
            if nearby and nearby[0][0]<=max(k.kisa_kenar, 1e-9) and (len(nearby)==1 or nearby[1][0]>1.5*nearby[0][0]):
                dims=nearby[0][1]
                physical_sides = (
                    olcek_modeli.uzunluk_hamdan_fiziksele(k.kisa_kenar),
                    olcek_modeli.uzunluk_hamdan_fiziksele(k.uzun_kenar),
                ) if olcek_modeli else (k.kisa_kenar, k.uzun_kenar)
                match=all(math.isclose(a,b,rel_tol=.001,abs_tol=1e-6) for a,b in zip(dims,physical_sides))
                note_result={'handle':nearby[0][2], 'analiz_handle':nearby[0][3],
                             'kaynak_handle_guveni':'DOGRULANDI' if nearby[0][2] else 'BELIRSIZ',
                             'olculer':dims,'geometriyle_uyumlu':match,'guven':'YAKINLIK_ADAYI'}
                if not match:
                    sinif, neden = 'BELIRSIZ', _m('Yakın ölçü notu ile doğrulanmış geometri çelişiyor; ilişki doğrulanmadı')
        shape_code, shape_confidence = _dikey_sekil_kodu(k)
        semantic_label = semantic_labels.get(candidate_index)
        beam_connections = _dikey_kiris_baglantilari(k, kiris_adaylari)
        context_notes = context_notes_near(k.kutu) if k.kutu else []
        semantic_evidence = None
        if semantic_label:
            matching_headings = headings.get(semantic_label['code'], [])
            heading_classes = {item['sinif'] for item in matching_headings}
            semantic_evidence = {
                'etiket': semantic_label['metin'], 'etiket_handle': semantic_label['handle'],
                'etiket_katmani': semantic_label['katman'], 'etiket_konum_wcs': semantic_label['konum_wcs'],
                'eslesme_turu': semantic_label.get('iliski_turu', 'AYNI_KOD_DOKUMAN_REFERANSI'),
                'kesite_uzaklik_ham': semantic_label.get('kesite_uzaklik_ham', 0.0),
                'detay_basliklari': matching_headings,
                'durum': ('TEKIL_DOKUMAN_REFERANSI' if len(matching_headings) == 1 else
                          'DETAY_BULUNAMADI' if not heading_classes else
                          'CELISKILI_DETAY_REFERANSI' if len(heading_classes) > 1 else
                          'BIRDEN_FAZLA_DETAY_REFERANSI'),
            }
            if semantic_label.get('alternatif_etiket_adaylari'):
                semantic_evidence['alternatif_etiket_adaylari'] = semantic_label['alternatif_etiket_adaylari']
            if len(matching_headings) == 1 and len(heading_classes) == 1:
                semantic_class = next(iter(heading_classes))
                geometry_class = sinif if sinif in ('KOLON', 'PERDE_ADAYI') else None
                if geometry_class and geometry_class != semantic_class:
                    sinif, neden = 'BELIRSIZ', _m('Geometrik sınıf adayı ile aynı kodlu kaynak detay başlığı çelişiyor')
                    semantic_evidence['durum'] = 'GEOMETRI_VE_KAYNAK_CELISKISI'
                else:
                    sinif = semantic_class
                    neden = _m('Bölge içindeki tekil eleman etiketi, aynı kodlu kolon/perde detay başlığıyla eşleşiyor; sınıf pafta içi adaydır')
            elif heading_classes:
                sinif, neden = 'BELIRSIZ', _m('Aynı eleman kodu için kaynak detay başlıkları çelişkili')
            elif exact and shape_code == 'DIKDORTGEN':
                # Relate a plan section to an explicit drawing-local detail
                # section family. This is a source drafting-class hint only;
                # it does not validate the physical conversion or TBDY result.
                section_dimensions = (float(k.kisa_kenar), float(k.uzun_kenar))
                if olcek_modeli is not None:
                    section_dimensions = tuple(
                        float(olcek_modeli.uzunluk_hamdan_fiziksele(value))
                        for value in section_dimensions
                    )
                template = _dikey_detay_profili_eslestir(
                    section_dimensions, section_class_profile
                )
                if template:
                    sinif = template['sinif']
                    neden = (_m('Plan kesit geometrisi, aynı çizimde birden fazla açık kolon/perde detay başlığında '
                             'tekrarlanan tekil kesit sınıfıyla uyuşuyor; bu pafta içi sınıf kanıtıdır, '
                             'fiziksel birim veya yönetmelik değerlendirmesi değildir'))
                    semantic_evidence.update({
                        'durum': 'YAZILI_KESIT_OLCUSU_DETAY_AILESIYLE_ESLESTI',
                        'kesit_detay_sinif_profili': {
                            'sinif': template['sinif'],
                            'olculer_yazili': list(template['kesit_olculeri_yazili']),
                            'kaynak_detay_baslik_sayisi': template['kaynak_detay_baslik_sayisi'],
                            'kaynak_detay_basliklari': template['kaynak_detay_basliklari'],
                            'kesit_eslesmesi_fiziksel_olcek_hipotezidir': olcek_modeli is not None,
                            'fiziksel_tur_dogrulandi': False,
                        },
                    })
            elif (exact and shape_code == 'DIKDORTGEN' and oran is not None and perde_orani_esik_altinda(oran)
                  and len(beam_connections) >= 1
                  and semantic_label.get('iliski_turu') in (
                      'ANKRAJ_KESIT_ICINDE', 'YAKIN_KESIT_ETIKETI',
                      'YAKLASIK_METIN_GOVDESI',
                  )):
                # A long rectangular outline alone does not settle column vs
                # wall. A unique element tag adjacent to its source boundary
                # plus a beam-axis intersection is independent plan-context
                # evidence for a column candidate. It is not physical approval.
                sinif = 'KOLON'
                neden = _m('Dikdörtgen kesit, tekil kaynak eleman etiketi ve kiriş ekseni bağlantısı birlikte kolon adayını destekliyor; fiziksel tür ve uygunluk ayrı doğrulanmalıdır')
                semantic_evidence['durum'] = 'YEREL_ETIKET_VE_TASIYICI_BAGLANTI'
                semantic_evidence['tasiyici_baglanti_adaylari'] = beam_connections
        else:
            # A selected plan-role contour with no readable local tag may
            # inherit only a repeated, conflict-free source detail family.
            # Keep the missing tag explicit; the family is drafting evidence,
            # not an element identity or a physical measurement.
            if exact and shape_code == 'DIKDORTGEN':
                section_dimensions = (float(k.kisa_kenar), float(k.uzun_kenar))
                if olcek_modeli is not None:
                    section_dimensions = tuple(
                        float(olcek_modeli.uzunluk_hamdan_fiziksele(value))
                        for value in section_dimensions
                    )
                template = _dikey_detay_profili_eslestir(
                    section_dimensions, section_class_profile
                )
                if template:
                    sinif = template['sinif']
                    neden = (_m('Etiket okunamadı; seçili plan rolündeki kapalı kesit, aynı çizimde tekrarlanan '
                             'çelişkisiz kolon/perde detay kesit ailesiyle uyuşuyor. Eleman kimliği ve '
                             'fiziksel ölçü doğrulanmış sayılmaz.'))
                    semantic_evidence = {
                        'etiket': None,
                        'etiket_handle': None,
                        'durum': 'ETIKETSIZ_KESIT_DETAY_AILESI_ADAYI',
                        'kesit_detay_sinif_profili': {
                            'sinif': template['sinif'],
                            'olculer_yazili': list(template['kesit_olculeri_yazili']),
                            'kaynak_detay_baslik_sayisi': template['kaynak_detay_baslik_sayisi'],
                            'kaynak_detay_basliklari': template['kaynak_detay_basliklari'],
                            'physical_type_verified': False,
                            'physical_measurement_verified': False,
                        },
                    }
        if (semantic_label and shape_code == 'L'
                and semantic_evidence.get('durum') in ('YAKIN_PLAN_ETIKETI', 'DETAY_BULUNAMADI')):
            signature = _dikey_kontur_imzasi(k)
            templates = l_shape_class_evidence.get(signature, ()) if signature else ()
            template_classes = {record.get('sinif') for record in templates}
            template_labels = {record.get('handle') for record in templates if record.get('handle')}
            if (len(template_classes) == 1 and next(iter(template_classes)) == 'PERDE_ADAYI'
                    and template_labels and kollu is not None and kollu[0] == 'KOLON'):
                # The measured arms say column, the matching detail family says wall:
                # the same conflict as a rectangle against its detail heading.
                sinif = 'BELIRSIZ'
                neden = _m('Geometrik sınıf adayı ile aynı kodlu kaynak detay başlığı çelişiyor')
                semantic_evidence['durum'] = 'GEOMETRI_VE_KAYNAK_CELISKISI'
            elif (len(template_classes) == 1 and next(iter(template_classes)) == 'PERDE_ADAYI'
                    and template_labels):
                sinif = 'PERDE_ADAYI'
                neden = (_m('Kapalı L kesit, tekil plan etiketi ve aynı bölgedeki açık perde detay başlığıyla '
                         'eşleşen yön/ayna bağımsız kesit ailesiyle uyuşuyor; fiziksel uygunluk ayrı değerlendirilir'))
                semantic_evidence.update({
                    'durum': 'L_KONTUR_ESLESMELI_DETAY_AILESI',
                    'kesit_detay_sinif_profili': {
                        'sinif': 'PERDE_ADAYI',
                        'kontur_imzasi': list(signature),
                        'kaynak_detay_basliklari': list(templates),
                        'ayni_baslik_fiziksel_turu_dogrulamadi': False,
                    },
                })
        # A weak geometric/topology heuristic must not overwrite stronger
        # source semantics (an element label linked to an explicit detail
        # heading, or a conflict-aware repeated detail family).  This branch
        # is only the fallback for a long rectangle with no semantic evidence.
        if (semantic_evidence is None and exact and shape_code == 'DIKDORTGEN'
                and oran is not None and 3.0 <= oran and perde_orani_esik_altinda(oran)
                and len(beam_connections) >= 1):
            sinif, neden = 'BELIRSIZ', _m('Uzun dikdörtgen ve kiriş bağlantısı var; tekil kaynak eleman etiketi bulunmadığından kolon/perde türü açık kaldı')
        # If a unique plan tag exists but this drawing contains no matching
        # detail heading, a failed detail-family lookup must not mask the
        # independent plan evidence above. Keep the fallback limited to the
        # explicit no-heading state; a conflicting or matched detail remains
        # authoritative for the drawing-local classification.
        if (semantic_evidence
                and semantic_evidence.get('durum') == 'DETAY_BULUNAMADI'
                and exact and shape_code == 'DIKDORTGEN'
                and oran is not None and perde_orani_esik_altinda(oran)
                and len(beam_connections) >= 1
                and semantic_label
                and semantic_label.get('iliski_turu') in (
                    'ANKRAJ_KESIT_ICINDE', 'YAKIN_KESIT_ETIKETI',
                    'YAKLASIK_METIN_GOVDESI',
                )):
            sinif = 'KOLON'
            neden = _m('Dikdörtgen kesit, tekil yerel eleman etiketi ve geometrik kiriş teması kolon adayını destekliyor; kaynak detay sınıfı bulunmadığından fiziksel tür ve uygunluk ayrı doğrulanmalıdır')
            semantic_evidence['durum'] = 'YEREL_ETIKET_VE_TASIYICI_BAGLANTI'
            semantic_evidence['tasiyici_baglanti_adaylari'] = beam_connections
        analysis_handle = k.handle or ''
        region_insert = kaynak_insertleri.get(analysis_handle, {})
        if not region_insert and k.kaynak_insert_handle:
            region_insert = kaynak_insertleri.get(k.kaynak_insert_handle, {})
        parent_handle = _kaynak_insert_coz(
            region_insert.get('kaynak_insert_handle') or k.kaynak_insert_handle,
            kaynak_insertleri, isolated,
        )
        source_child_handle = _kaynak_handle_coz(k.kaynak_handle, kaynak, isolated)
        if not source_child_handle and k.tur != 'INSERT':
            source_child_handle = _kaynak_handle_coz(analysis_handle, kaynak, isolated)
        if not source_child_handle:
            source_child_handle = next((
                resolved for relation in k.kaynak_iliskileri
                if (resolved := _kaynak_handle_coz(relation.get('cocuk_handle'), kaynak, isolated))
            ), '')
        source_handles = []
        for raw_handle in (k.kaynak_handleleri or (k.kaynak_handle or analysis_handle,)):
            resolved = _kaynak_handle_coz(raw_handle, kaynak, isolated)
            if resolved and resolved not in source_handles:
                source_handles.append(resolved)
        source_chain = _kaynak_zinciri_coz(
            region_insert.get('insert_zinciri') or k.insert_zinciri,
            kaynak_insertleri, isolated,
        )
        if not source_chain and parent_handle:
            source_chain = (parent_handle,)
        source_links=[]
        links_complete = True
        for relation in k.kaynak_iliskileri:
            child = relation.get('cocuk_handle')
            original_child = _kaynak_handle_coz(child, kaynak, isolated)
            raw_parent = relation.get('ebeveyn_insert_handle') or parent_handle
            relation_parent = _kaynak_insert_coz(raw_parent, kaynak_insertleri, isolated)
            mapped_parent = kaynak_insertleri.get(relation.get('ebeveyn_insert_handle'), {})
            relation_chain = _kaynak_zinciri_coz(
                mapped_parent.get('insert_zinciri') or relation.get('insert_zinciri', ()),
                kaynak_insertleri, isolated,
            )
            links_complete &= bool(original_child) and (not raw_parent or bool(relation_parent))
            source_links.append({**relation, 'cocuk_handle':original_child,
                                 'ebeveyn_insert_handle':relation_parent,
                                 'insert_zinciri':list(relation_chain)})
        source_identity_ok = bool(source_child_handle) and (
            not (k.kaynak_insert_handle or region_insert) or bool(parent_handle)
        ) and links_complete and len(source_handles) == len(tuple(dict.fromkeys(
            handle for handle in (k.kaynak_handleleri or (k.kaynak_handle or analysis_handle,)) if handle
        )))
        # ``analiz_handle`` belongs to the active analysis document. A MINSERT
        # reuses its INSERT handle; placement fields distinguish its instances.
        # Keep the legacy ``handle`` convention: INSERT-backed columns expose
        # their parent; direct columns expose the source child.
        item={'handle':parent_handle or source_child_handle,
              'analiz_handle':analysis_handle,
              'kaynak_handle':source_child_handle,
              'kaynak_handleleri':source_handles,
              'kaynak_handle_guveni':'DOGRULANDI' if source_identity_ok else 'BELIRSIZ',
              'kaynak_insert_handle':parent_handle,
              'insert_zinciri':list(source_chain),
              'yerlesim_kimligi':k.yerlesim_kimligi or region_insert.get('yerlesim_kimligi', ''),
              'yerlesim_satir':k.yerlesim_satir if k.yerlesim_satir is not None else region_insert.get('yerlesim_satir'),
              'yerlesim_sutun':k.yerlesim_sutun if k.yerlesim_sutun is not None else region_insert.get('yerlesim_sutun'),
              'kaynak_iliskileri':source_links,
              'katman':k.katman, 'merkez':k.merkez,
              'geometri_turu':k.tur,
              # LINE_LOOP dimensions are derived from an exact four-LINE
              # source cycle. Keep its WCS vertices so consumers can render
              # the real outline instead of drawing the representative first
              # LINE handle or inventing a bounding rectangle.
              'geometri_noktalari':([list(point) for point in k.geometri_noktalari]
                                    if k.tur == 'LINE_LOOP' and k.geometri_noktalari else []),
              'kisa_kenar':k.kisa_kenar if exact else None, 'uzun_kenar':k.uzun_kenar if exact else None,
              'olcu_birimi':'HAM_CAD_BIRIMI',
              'fiziksel_olculer':({
                  'kisa_kenar':olcek_modeli.uzunluk_hamdan_fiziksele(k.kisa_kenar),
                  'uzun_kenar':olcek_modeli.uzunluk_hamdan_fiziksele(k.uzun_kenar),
                  'birim':birim,
              } if exact and olcek_modeli and fiziksel_olcek_guvenli else None),
              'fiziksel_olculer_guveni':('KOSULLU_OLCEK_HIPOTEZI' if fiziksel_olcek_guvenli else 'DEGERLENDIRILEMEDI'),
              'olcu_guveni':('BELIRSIZ' if not exact and k.olcu_durumu == KolonOlcuDurumu.KESIN else k.olcu_durumu.value), 'birim':birim, 'birim_guveni':'KULLANICI_SECIMI' if zorla else 'OTOMATIK',
              'sinif':sinif, 'sinif_guveni':'ADAY' if sinif == 'PERDE_ADAYI' else 'SINIRDA_BELIRSIZ' if sinif == 'SINIRDA_BELIRSIZ' else 'BELIRSIZ',
              'yonetmelik_uygunlugu':'DEGERLENDIRILMEDI',
              'gerekce':neden, 'geometrik_sekil':shape_code, 'geometrik_sekil_guveni':shape_confidence,
              'kaynak_semantik_kaniti':semantic_evidence,
              'kaynak_baglam_kanitlari':context_notes,
              'tasiyici_baglanti_kanitlari':beam_connections,
              'etiket_adayi':label, 'olcu_notu_adayi':note_result, 'olcu_notu_guveni':'YAKINLIK_ADAYI' if note_result else 'DOGRULANMADI'}
        if kollu is not None:
            # Arms of an outline that is not an exact rectangle (raw units; physical only
            # under a safe scale). kisa_kenar/uzun_kenar and olcu_guveni stay as they were:
            # an arm set is not one rectangle and the minimum-section pre-check reads those.
            item['kol_olculeri'] = kollu[2]
        if semantic_evidence and semantic_evidence['durum'] == 'TEKIL_DOKUMAN_REFERANSI':
            item['sinif_guveni'] = 'KAYNAK_PAFTA_ADAYI'
        elif semantic_evidence and semantic_evidence['durum'] == 'YEREL_ETIKET_VE_TASIYICI_BAGLANTI':
            item['sinif_guveni'] = 'KAYNAK_BAGLAMI_ADAYI'
        result.append(item)
        if geometri_kaydi is not None:
            geometri_kaydi.append((item, k))
        if k.tur != 'INSERT': by_entity[k.handle]=item
    for p in perdeler:
        # ``by_entity`` is keyed by analysis-document handles. On a region copy
        # ``PerdeBilgi.handle`` is the source handle, so the wall's own
        # analysis handle is compared (the old value when it is not known).
        analysis_handle = getattr(p, 'analiz_handle', '') or p.handle or ''
        if analysis_handle in by_entity:
            if ortak_katman_kullanici_celiskisi:
                item=by_entity[analysis_handle]
                item.update(sinif='BELIRSIZ',sinif_guveni='BELIRSIZ',
                            gerekce=_m('Aynı kaynak nesne kullanıcı tarafından hem kolon hem perde rolünde seçilmiş'))
            continue
        # A single physical rectangular boundary may be visible to both the
        # column and wall paths (including an INSERT HATCH + modelspace copy).
        # Require the entire measured box and area to agree; a shared center is
        # not sufficient to merge different cross-sections.
        duplicate = False
        if p.geometri_dogrulandi and p.geometri_noktalari:
            duplicate = any(
                bool(k.geometri_noktalari) and _geometri_ayni(p.geometri_noktalari, k.geometri_noktalari)
                for k in kolonlar
            )
        if duplicate:
            continue
        sides=(p.kalinlik,p.uzunluk) if p.geometri_dogrulandi else None
        if sides and not all(math.isfinite(v) and v > 0 for v in sides):
            sides=None
        wall_class = perde_orani_sinifla(*sides) if p.geometri_dogrulandi and sides else None
        candidate=wall_class == 'PERDE_ADAYI'
        boundary_unknown=wall_class == 'SINIRDA_BELIRSIZ'
        source_child_handle = _kaynak_handle_coz(p.kaynak_handle or p.handle, kaynak, isolated)
        source_parent_handle = _kaynak_insert_coz(p.kaynak_insert_handle, kaynak_insertleri, isolated)
        source_chain = _kaynak_zinciri_coz(p.insert_zinciri, kaynak_insertleri, isolated)
        if not source_chain and source_parent_handle:
            source_chain = (source_parent_handle,)
        wall_links=[]
        links_complete=True
        for relation in p.kaynak_iliskileri:
            child = _kaynak_handle_coz(relation.get('cocuk_handle'), kaynak, isolated)
            raw_parent = relation.get('ebeveyn_insert_handle') or source_parent_handle
            parent = _kaynak_insert_coz(raw_parent, kaynak_insertleri, isolated)
            chain = _kaynak_zinciri_coz(relation.get('insert_zinciri', ()), kaynak_insertleri, isolated)
            links_complete &= bool(child) and (not raw_parent or bool(parent))
            wall_links.append({**relation, 'cocuk_handle':child,
                               'ebeveyn_insert_handle':parent, 'insert_zinciri':list(chain)})
        identity_ok = bool(source_child_handle) and (
            not p.kaynak_insert_handle or bool(source_parent_handle)
        ) and links_complete
        wall_context_notes = context_notes_near(p.kutu) if p.kutu else []
        # A block child identifies definition-space geometry. A single edge
        # cannot identify a ring either. Carry the measured WCS boundary
        # through to the profile instead of reconstructing it from a handle.
        contour = {}
        if p.geometri_dogrulandi and p.tur != 'LINE_PAIR':
            contour['source_contour_wcs_raw'] = [list(pt) for pt in p.geometri_noktalari]
        if any(link.get('temsil') in ('LINE_LOOP', 'ACIK_CIZGI_CIFTI') for link in wall_links):
            contour['kaynak_handleleri'] = list(dict.fromkeys(
                link['cocuk_handle'] for link in wall_links if link['cocuk_handle']
            ))
        # PerdeBilgi.handle historically identifies the child geometry, so
        # keep that meaning while exposing analysis_handle separately.
        result.append({'handle':source_child_handle,
                       'analiz_handle':analysis_handle,
                       'katman':p.katman,'merkez':p.merkez,
                       'kisa_kenar':sides[0] if sides else None,'uzun_kenar':sides[1] if sides else None,
                       'olcu_birimi':'HAM_CAD_BIRIMI',
                       'fiziksel_olculer':({'kisa_kenar':olcek_modeli.uzunluk_hamdan_fiziksele(sides[0]),
                                           'uzun_kenar':olcek_modeli.uzunluk_hamdan_fiziksele(sides[1]),
                                           'birim':birim} if sides and olcek_modeli and fiziksel_olcek_guvenli else None),
                       'fiziksel_olculer_guveni':('KOSULLU_OLCEK_HIPOTEZI' if fiziksel_olcek_guvenli else 'DEGERLENDIRILEMEDI'),
                       'olcu_guveni':'KESIN' if sides else 'BELIRSIZ','birim':birim,
                       'birim_guveni':'KULLANICI_SECIMI' if zorla else 'OTOMATIK','sinif':'PERDE_ADAYI' if candidate else 'SINIRDA_BELIRSIZ' if boundary_unknown else 'BELIRSIZ',
                       'yonetmelik_uygunlugu':'DEGERLENDIRILMEDI',
                       'sinif_guveni':'ADAY' if candidate else 'SINIRDA_BELIRSIZ' if boundary_unknown else 'BELIRSIZ','gerekce':p.sinif_gerekcesi if p.geometri_dogrulandi else p.sinif_gerekcesi or _m('Sınır doğrulanmadı; perde türü belirlenmedi'),
                       'etiket_adayi':None,'olcu_notu_guveni':'DOGRULANMADI','insert_zinciri':list(source_chain),
                       'kaynak_handle':source_child_handle,
                       'kaynak_handle_guveni':'DOGRULANDI' if identity_ok else 'BELIRSIZ',
                       'kaynak_insert_handle':source_parent_handle,
                       'yerlesim_kimligi':p.yerlesim_kimligi,
                       'yerlesim_satir':p.yerlesim_satir,
                       'yerlesim_sutun':p.yerlesim_sutun,
                       'kaynak_iliskileri':wall_links,
                       'kaynak_baglam_kanitlari':wall_context_notes, **contour})
        if geometri_kaydi is not None:
            geometri_kaydi.append((result[-1], p))
    return result


# §13 scope notice (owner's wording, verbatim in Turkish).
KAPSAM_UYARISI_METNI = ("Structural CAD Analyzer yalnızca statik kalıp planlarının geometrik kontrolü için "
                        "geliştirilmiştir. Lütfen mimari projeleri, donatı açılımlarını veya uygulama "
                        "detaylarını yüklemeyiniz.")


def _tum_cizim_bolgesi(doc):
    """Padded WCS extents of all modelspace geometry, or None if unknown."""
    from ezdxf import bbox as _bbox

    try:
        ext = _bbox.extents(doc.modelspace(), fast=True)
    except _KRITIK_HATALAR:
        raise
    except Exception:
        return None
    if not ext.has_data:
        return None
    lo, hi = ext.extmin, ext.extmax
    values = (lo.x, lo.y, hi.x, hi.y)
    if not all(math.isfinite(v) for v in values):
        return None
    span = max(hi.x - lo.x, hi.y - lo.y, 1.0)
    pad = span * 0.01
    return (lo.x - pad, lo.y - pad, hi.x + pad, hi.y + pad)


def _aciklik_fiziksel(koordinatlar, ayar):
    """Axis spacings in the analysis unit (ayar.birim), one decimal."""
    model = getattr(ayar, "olcek_modeli", None)
    donustur = (model.uzunluk_hamdan_fiziksele if model is not None else (lambda value: value))
    return [round(float(donustur(b - a)), 1) for a, b in zip(koordinatlar, koordinatlar[1:])]


# Progress stage keys reported through KatPaftasi(ilerleme=...), in order.
ILERLEME_ASAMALARI = ("okuma", "kolon", "kiris", "perde", "dikey", "kayit", "aks")


_CIZIM_TURLERI = frozenset({"LINE", "LWPOLYLINE", "POLYLINE", "CIRCLE", "ARC", "HATCH", "INSERT", "SOLID"})


def _kiris_etiketleri_guvenli(doc):
    """Beam section labels (text, x, y, ux, uy, width_cm); empty on any read error."""
    try:
        from pafta.kiris_etiket import _etiketler
        return [(m, *k) for m, k in _etiketler(doc.modelspace())]
    except _KRITIK_HATALAR:
        raise
    except Exception:  # noqa: BLE001 - a hypothesis hint must never change the analysis
        return []


def _seridi_adlandiran_kiris_etiketi(koseler, kalinlik_cm, cm_per_birim, etiketler, pay=0.10):
    """The beam label naming a strip, if any.

    The label must run along the strip's long axis (|cos| >= 0.98), stand within
    the strip's length and within one strip width of its band, and state a width
    within ``pay`` of the strip's measured width. Geometry only: no layer name.
    """
    if not etiketler or len(koseler) < 4 or not (kalinlik_cm > 0 and cm_per_birim > 0):
        return None
    (x0, y0), (x1, y1), (x2, y2) = koseler[0][:2], koseler[1][:2], koseler[2][:2]
    a = (x1 - x0, y1 - y0)
    b = (x2 - x1, y2 - y1)
    la, lb = math.hypot(*a), math.hypot(*b)
    if la <= 0 or lb <= 0:
        return None
    (ux, uy), L, W = ((a[0] / la, a[1] / la), la, lb) if la >= lb else ((b[0] / lb, b[1] / lb), lb, la)
    cx = sum(p[0] for p in koseler[:4]) / 4
    cy = sum(p[1] for p in koseler[:4]) / 4
    for metin, x, y, ex, ey, genislik in etiketler:
        if abs(ex * ux + ey * uy) < 0.98:
            continue
        if abs(genislik - kalinlik_cm) > pay * kalinlik_cm:
            continue
        s = (x - cx) * ux + (y - cy) * uy
        d = (x - cx) * -uy + (y - cy) * ux
        if abs(s) <= L / 2 and abs(d) <= 1.5 * W:
            return metin
    return None


def _olcek_beyani_metni(beyan) -> str:
    """'1/25-1/50, 1/20-1/50' from the titles that state several scales; a scale set that
    several titles repeat (one per floor on an application sheet) is written once."""
    return ", ".join(dict.fromkeys("1/" + "-1/".join(map(str, paydalar)) for _metin, paydalar in beyan))


class KatPaftasi:
    """
    Statik kat planı DXF çizimini temsil eden ve analiz, temizleme ve
    aks üretimini yöneten ana servis sınıfı.
    """

    # Optional steps that fail are recorded (step name + exception type) in
    # ``self._yutulan_hatalar`` and reported as ADIM_HATASI_ATLANDI; see
    # pafta.hata.yutulan_hata.
    @yutulan_hatalari_toplayan
    def __init__(self, dosya_yolu: str | Path, secimler: dict | None = None, birim_zorla: str | None = None, analiz_bolgesi=None, dwg_okuyucu: str | None = None, kalibrasyon_sonucu: KalibrasyonSonucu | None = None, iptal_kontrol=None, aks_etiket_katman_profili=None, kapsam_onayli: bool = False, kaynak_belge=None, kaynak_belge_ozeti: dict | None = None, yonetmelik=None, ilerleme=None, bolge_profili: bool = True,
                 profil_aks_asamasinda: bool = False):
        self.dosya_yolu = Path(dosya_yolu)
        # Design-code profile of the prescreen thresholds (pafta/yonetmelik.py);
        # None is TBDY 2018. Validated first so a typo fails before any reading.
        self.yonetmelik = yonetmelik_profili_al(yonetmelik)
        # Physical/code prescreens need a confirmed analysis scope: a selected
        # region, or the caller's explicit statement that the whole file is a
        # single plan. Full mixed sheets (plans + sections + details, or
        # architectural sheets) otherwise produced code warnings on elements
        # whose drawing context was never established (audit 2026-12-06).
        self.kapsam_onayli = bool(kapsam_onayli)
        self.secimler = secimler or {}
        self.birim_zorla = birim_zorla
        self.kalibrasyon_sonucu = kalibrasyon_sonucu
        self.analiz_bolgesi = bolge_dogrula(analiz_bolgesi) if analiz_bolgesi is not None else None
        self.iptal_kontrol = iptal_kontrol
        # Optional progress callback: called with a stage key from
        # ILERLEME_ASAMALARI. It only reports; its errors never stop analysis.
        self.ilerleme = ilerleme
        self._ilerle("okuma")
        self.aks_etiket_katman_profili = dict(aks_etiket_katman_profili or {})
        self.olcek_modeli: OlcekModeli | None = None
        if kalibrasyon_sonucu is not None:
            if birim_zorla is not None:
                raise ValueError(_m("Açık birim seçimi ile kalibrasyon aynı anda kullanılamaz"))
            if not isinstance(kalibrasyon_sonucu, KalibrasyonSonucu):
                raise ValueError(_m("kalibrasyon_sonucu KalibrasyonSonucu olmalıdır"))
            if kalibrasyon_sonucu.durum not in {"TEK_REFERANS", "COKLU_REFERANS_TUTARLI"} or not isinstance(kalibrasyon_sonucu.olcek_modeli, OlcekModeli):
                raise BirimBelirsizHatasi(
                    _mf("Kalibrasyon geçersiz veya çelişkili ({0}); analiz yapılmadı. Referansları gözden geçirip kalibrasyonu yeniden hesaplayın.", kalibrasyon_sonucu.durum)
                )
            # Derive evidence and scale from the actual references, not a caller's
            # mutable summary of their verification status.
            if kalibrasyon_sonucu.referanslar:
                validated = kalibrasyon_hesapla(
                    kalibrasyon_sonucu.referanslar, kalibrasyon_sonucu.birim
                )
                if (validated.olcek_modeli is None
                        or validated.olcek_modeli != kalibrasyon_sonucu.olcek_modeli):
                    raise BirimBelirsizHatasi(
                        _m("Kalibrasyon özeti kaynak referanslarıyla uyuşmuyor; yeniden hesaplayın.")
                    )
                kalibrasyon_sonucu = validated
                self.kalibrasyon_sonucu = validated
            elif kalibrasyon_sonucu.fiziksel_dogrulama_beyanli:
                raise BirimBelirsizHatasi(
                    _m("Fiziksel doğrulama beyanı için kaynak kalibrasyon referansları gereklidir.")
                )
            if self.analiz_bolgesi is not None:
                xmin, ymin, xmax, ymax = self.analiz_bolgesi
                outside = [
                    point for reference in kalibrasyon_sonucu.referanslar
                    for point in (reference.nokta_a, reference.nokta_b)
                    if not (xmin <= float(point[0]) <= xmax and ymin <= float(point[1]) <= ymax)
                ]
                if outside:
                    raise BirimBelirsizHatasi(
                        _m("Kalibrasyon referanslarının WCS noktaları seçili analiz bölgesinin dışında; "
                        "başka plan/detay ölçeği bu bölgeye uygulanmadı. Bölge içinden yeniden kalibre edin.")
                    )
            self.olcek_modeli = kalibrasyon_sonucu.olcek_modeli
        self.dwg_okuyucu = None
        self.dwg_okuyucu_ozeti = None
        self._dwg_tempdir = None
        self.son_rapor: AnalizRaporu | None = None
        # The regional drawing profile is a review aid in the report (7-10 s on
        # the heaviest sheets). On by default. Switched off, the report has no
        # profile, none of the findings the profile adds (source geometry the
        # analysis did not use, mixed drawing context) and a manual review
        # queue without those entries; elements and their classes are the same,
        # without the two observation fields the profile writes on each element.
        self.bolge_profili = bool(bolge_profili)
        # The caller runs aks_uret on the same report right after temizle (the
        # GUI always does): the profile is then built once, by the axis pass,
        # whose result replaces the clean pass's anyway. Built twice it scanned
        # the whole source sheet twice and its mixed-context warning was
        # appended to the report twice.
        self.profil_aks_asamasinda = bool(profil_aks_asamasinda)
        self.bolge_bilgisi = None

        okuma_yolu = self.dosya_yolu
        if kaynak_belge is not None:
            # An already parsed document (the GUI's display copy) avoids a
            # second parse of large drawings: 660 MB and 5.6 s for a plan
            # file carrying 2 409 unused block definitions. Only the region
            # path is allowed: it analyses an isolated copy and never writes
            # to the source document, which the caller keeps using.
            if self.analiz_bolgesi is None and not kapsam_onayli:
                raise ValueError(_m("kaynak_belge yalnızca analiz bölgesi veya tek plan beyanıyla kullanılabilir"))
            if self.dosya_yolu.suffix.lower() == ".dwg":
                self.dwg_okuyucu = "acadsharp"
                self.dwg_okuyucu_ozeti = kaynak_belge_ozeti
            ham_doc = kaynak_belge
            okuma_yolu = None
        elif self.dosya_yolu.suffix.lower() == ".dwg":
            if dwg_okuyucu != "acadsharp":
                raise ValueError(
                    _m("DWG girdisi için okuyucuyu açıkça seçin: dwg_okuyucu='acadsharp'. "
                    "LibreDWG ile önceden DXF'e dönüştürülen dosyalar mevcut DXF akışında açılabilir.")
                )
            self.dwg_okuyucu = dwg_okuyucu
            self._dwg_tempdir, okuma_yolu, self.dwg_okuyucu_ozeti, ham_doc = acadsharp_belge_hazirla(self.dosya_yolu)
        elif dwg_okuyucu is not None:
            raise ValueError(_m("dwg_okuyucu yalnızca .dwg girdisi için kullanılabilir"))

        if kaynak_belge is None and self.dwg_okuyucu is None:
            # Unreachable block definitions are not parsed (pafta.dxf_onfiltre);
            # drawn content and layer detection are unchanged.
            with tempfile.TemporaryDirectory(prefix="sca-onfiltre-") as gecici:
                ham_doc, self.onfiltre_ozeti = dxf_oku_ayiklayarak(
                    okuma_yolu, gecici, iptal_kontrol=self.iptal_kontrol)
        self._onarilan_ekstruzyon = list(getattr(ham_doc, "_sca_onarilan_ekstruzyon", None) or ())
        if getattr(ham_doc, "dxfversion", "AC1015") < "AC1015" or not getattr(ham_doc.layers._head.dxf, "handle", None):
            yeni_doc = ezdxf.new("AC1015")
            yeni_doc.header["$INSUNITS"] = ham_doc.header.get("$INSUNITS", 0)
            handle_uzayini_ayir(ham_doc, yeni_doc)
            importer = Importer(ham_doc, yeni_doc)
            source_handle_map = {}
            source_insert_map = {}
            target_msp = yeni_doc.modelspace()
            for source_entity in ham_doc.modelspace():
                before = len(target_msp)
                importer.import_entity(source_entity, target_msp)
                if len(target_msp) == before + 1:
                    imported = target_msp[-1]
                    source_handle = str(source_entity.dxf.get("handle", "") or "")
                    if source_handle:
                        source_handle_map[imported.dxf.handle] = source_handle
                        if source_entity.dxftype() == "INSERT":
                            source_insert_map[imported.dxf.handle] = {
                                "kaynak_insert_handle": source_handle,
                                "insert_zinciri": (source_handle,),
                            }
            importer.finalize()
            # Importer assigns new entity handles and does not expose an
            # entity-level mapping for imported modelspace records. Keep the
            # original identities explicitly; analysis handles remain separate.
            yeni_doc._bolge_kaynak_handle = source_handle_map
            yeni_doc._bolge_kaynak_insert = source_insert_map
            self.doc = yeni_doc
        else:
            self.doc = ham_doc
        # Keep source annotations available when a region document omits
        # off-region axis bubbles and labels under the full-containment policy.
        # Entities hidden with the invisible flag are not read by any engine
        # (pafta.gorunmez); they are linked back before an output is written.
        from pafta.gorunmez import gorunmezleri_ayir
        self._gorunmezler = gorunmezleri_ayir(self.doc)
        self._gorunmez_belgesi = self.doc
        self.kaynak_doc = self.doc
        self.tasiyici_duzlestirildi = False
        self.bolge_kaynagi = "KULLANICI_SECIMI" if self.analiz_bolgesi is not None else None
        if self.analiz_bolgesi is None and self.kapsam_onayli:
            # "The whole file is one plan" is the same statement as a region
            # covering the whole drawing. Using the region path keeps label,
            # axis and container handling identical to a selected region.
            kapsam = _tum_cizim_bolgesi(self.doc)
            if kapsam is not None:
                self.analiz_bolgesi = kapsam
                self.bolge_kaynagi = "TEK_PLAN_BEYANI_TUM_CIZIM"
        if kaynak_belge is not None and self.analiz_bolgesi is None:
            # Without a region the engine would write into this document.
            raise ValueError(_m("Paylaşılan belgede çizim kapsamı belirlenemedi; analiz durduruldu"))
        katmanlar = (
            self._katman_tani().katmanlar if self.analiz_bolgesi is None else None
        )
        if self.analiz_bolgesi is None and tasiyici_insert_var_mi(self.doc, katmanlar.get("KOLON")):
            # A plan wrapped in a container block is invisible to the element
            # modules, which read modelspace. Flatten the whole sheet exactly
            # like a region (unbounded), so full-sheet and region analysis of
            # the same plan agree.
            self.tasiyici_duzlestirildi = True
        if self.analiz_bolgesi is not None or self.tasiyici_duzlestirildi:
            if katmanlar is None:
                katmanlar = self._katman_tani().katmanlar
            # From here on the source document is only read (the analysis works on
            # the isolated copy): block expansions and boxes of its entities are
            # shared between the region builder, the profile and the clustering.
            # A document the caller shares and keeps (the GUI's display copy)
            # gets a fresh table that lives only as long as this analysis:
            # close() drops it on every exit (result, unit stop, cancel, error).
            # Without it the GUI region path computed the same boxes and block
            # expansions again in every consumer (G02 one plan: 18 s of boxes).
            from pafta.geometri import kaynak_geometrisini_ac, kaynak_geometrisini_kapat
            if kaynak_belge is not None:
                kaynak_geometrisini_kapat(self.doc)     # never reuse a table of an earlier analysis
                self._paylasilan_geometri_belgesi = self.doc
            kaynak_geometrisini_ac(self.doc)
            self.doc, self.bolge_bilgisi = bolge_belgesi_olustur(
                self.doc, self.analiz_bolgesi or TUM_PAFTA, katmanlar,
                iptal_kontrol=self.iptal_kontrol,
            )
            ek_metinler = getattr(self.doc, "_bolge_ek_metinler", ())
            if ek_metinler:
                self.kaynak_doc = EkMetinliKaynakBelge(self.kaynak_doc, ek_metinler)
        self.msp = self.doc.modelspace()

        self.katman_sonucu = self._katman_tani()
        self.kolon_katmanlari = self.katman_sonucu.katmanlar.get("KOLON", []) or ["KOLON"]
        self.kiris_katmanlari = self.katman_sonucu.katmanlar.get("KIRIS", []) or ["KIRIS"]
        self.aks_katmanlari = self.katman_sonucu.katmanlar.get("AKS", []) or ["AKS"]
        # No axis layer by name or choice: the labelled axis balloons name it.
        self.aks_katmani_onerisi = None
        adla_aks = list(self.katman_sonucu.katmanlar.get("AKS") or [])
        # An axis layer found by name but empty in the analysed region (G06,
        # G12, G15, P038: "AXIS2" has nothing there, the axes are on a layer the
        # name rules do not know) does not rule out the balloon vote.
        if adla_aks and "AKS" not in self.secimler and self.analiz_bolgesi is not None:
            try:
                bx0, by0, bx1, by1 = self.analiz_bolgesi
                adlar = {str(k).casefold() for k in adla_aks}
                kaynak_msp = (self.kaynak_doc if getattr(self, "kaynak_doc", None) is not None else self.doc).modelspace()
                bos = not any(
                    bx0 <= p.x <= bx1 and by0 <= p.y <= by1
                    for e in kaynak_msp.query("LINE") if str(e.dxf.layer).casefold() in adlar
                    for p in (e.dxf.start, e.dxf.end))
            except _KRITIK_HATALAR:
                raise
            except Exception as _hata:  # noqa: BLE001 - an unreadable region keeps the named layers
                _yutulan_hata("kat.aks_katmani_bolgede_bos_mu", _hata)
                bos = False
            if bos:
                adla_aks = []
        if not adla_aks and "AKS" not in self.secimler:
            try:
                from pafta.aks_etiket import aks_katmani_onerisi
                oneri = aks_katmani_onerisi(
                    self.kaynak_doc if getattr(self, "kaynak_doc", None) is not None else self.doc,
                    haric=(self.katman_sonucu.katmanlar.get("KOLON", []) + self.katman_sonucu.katmanlar.get("KIRIS", [])
                           + self.katman_sonucu.katmanlar.get("PERDE", [])))
            except _KRITIK_HATALAR:
                raise
            except Exception as _hata:  # noqa: BLE001 - a suggestion must never stop the analysis
                _yutulan_hata("kat.aks_katmani_onerisi", _hata)
                oneri = None
            if oneri is not None and oneri.durum == "CELISKILI":
                # Balloons point at several layers: no layer is taken, the
                # vote is reported (2026-12-14 Astra audit A9).
                self.aks_katmani_celiskisi = oneri
            if oneri is not None and oneri.durum == "ONERI" and self._tek_geometri_katmani_mi(oneri.katman):
                # Every drawn entity is on the voted layer (a single-layer
                # drawing): the balloons cannot tell axis lines from column,
                # wall and beam faces there, and taking the layer read every
                # long line as an axis (2026-12-15 style study: 218 false
                # axes). No axis layer is taken; reported.
                self.aks_katmani_tek_katman = oneri
                oneri = None
            if oneri is not None and oneri.durum == "ONERI":
                self.aks_katmani_onerisi = oneri
                self.aks_katmanlari = list(dict.fromkeys(
                    list(self.katman_sonucu.katmanlar.get("AKS") or []) + [oneri.katman]))
        self.perde_katmanlari = self.katman_sonucu.katmanlar.get("PERDE", [])

        if self.kalibrasyon_sonucu is not None:
            self.birim_sonucu = birim_tahmin(self.doc, self.kolon_katmanlari)
            self.ayar = Ayar.olustur(self.olcek_modeli.birim, self.olcek_modeli, self.yonetmelik)
        elif self.birim_zorla:
            self.ayar = Ayar.olustur(self.birim_zorla, yonetmelik=self.yonetmelik)
            # Keep user choice authoritative, while retaining auto-unit
            # diagnostics so a header-matching override cannot hide a
            # contradictory geometric hypothesis.
            self.birim_sonucu = birim_tahmin(self.doc, self.kolon_katmanlari)
        else:
            self.birim_sonucu = birim_tahmin(self.doc, self.kolon_katmanlari)
            secilen_birim = self.birim_sonucu.birim
            if secilen_birim is None:
                hata_bulgusu = next(
                    (b for b in self.birim_sonucu.bulgular if b.siddet == "HATA"), None
                )
                neden = (
                    hata_bulgusu.mesaj if hata_bulgusu
                    else _m("Birim için yeterli ve tutarlı kanıt bulunamadı")
                )
                kod = f" [{hata_bulgusu.kod}]" if hata_bulgusu else ""
                aday = getattr(self.birim_sonucu, "geometrik_birim_adayi", None)
                ipucu = (_mf(" Ölçülen geometri '{0}' birimini gösteriyor; çizimi tanıyorsanız bu birimi seçebilirsiniz.", aday) if aday else "")
                hata = BirimBelirsizHatasi(
                    _mf("Çizim birimi güvenilir biçimde belirlenemedi: {0}{1}. Analiz yapılmadı. DXF $INSUNITS başlığını doğrulayın veya birimi açıkça seçin (Python: birim_zorla='mm'/'cm'/'m', CLI: --birim mm|cm|m).", neden.rstrip('.'), kod) + ipucu
                )
                # Callers (CLI, GUI) can show the evidence instead of parsing again.
                hata.birim_sonucu = self.birim_sonucu
                # Section labels next to shapes may state the sheet scale
                # (e.g. a 1/50 sheet in paper metres). Suggestion only: the
                # caller asks the user, then reruns with a calibration.
                hata.etiket_olcek_onerisi = None
                hata.pafta_turu_ipucu = None
                # Drawing clusters whose own labels state a scale, offered when
                # the whole drawing gives none (docs section 70). Information
                # for the caller only: nothing is applied and the stop stands.
                hata.kume_olcek_onerileri = []
                kaynak_geneli = False
                try:
                    from pafta.etiket_olcek import etiket_olcek_onerisi
                    oneri = etiket_olcek_onerisi(self.doc)
                    # A small plan (P007: 4 columns) has too few labels on its
                    # own; the same sheet's other drawings state the scale.
                    # Same column layer, whole-sheet labels; said in the message.
                    kaynak = getattr(self.kaynak_doc, "_doc", self.kaynak_doc)
                    if oneri.durum != "ONERI" and self.analiz_bolgesi is not None and kaynak is not self.doc:
                        genel = etiket_olcek_onerisi(kaynak)
                        if genel.durum == "ONERI":
                            # Calibration references must lie in the region
                            # (another drawing's scale is never applied): keep
                            # the region's own label matches at that scale.
                            import dataclasses
                            bx0, by0, bx1, by1 = self.analiz_bolgesi
                            icerde = tuple(
                                e for e in genel.eslesmeler
                                if bx0 <= (e.xmin + e.xmax) / 2 <= bx1 and by0 <= (e.ymin + e.ymax) / 2 <= by1)
                            if len(icerde) >= 2:
                                oneri = dataclasses.replace(genel, eslesmeler=icerde)
                                kaynak_geneli = True
                except _KRITIK_HATALAR:
                    raise
                except Exception:  # noqa: BLE001 - a hint must never hide the stop
                    oneri = None
                hata.kiris_katmani_onerisi = None
                # Labels inside blocks are not read as scale evidence; when there is no
                # suggestion the limit is said instead of leaving the user without a reason.
                hata.blok_ici_etiket_adedi = 0
                if oneri is None or oneri.durum != "ONERI":
                    try:
                        from pafta.etiket_olcek import blok_ici_etiket_adedi
                        hata.blok_ici_etiket_adedi = blok_ici_etiket_adedi(getattr(self.kaynak_doc, "_doc", self.kaynak_doc))
                    except _KRITIK_HATALAR:
                        raise
                    except Exception:  # noqa: BLE001 - a hint must never hide the stop
                        hata.blok_ici_etiket_adedi = 0
                    if oneri is not None and oneri.durum == "CELISKILI" and oneri.neden == "COKLU_OLCEK_BASLIGI":
                        # The model-space labels did give a scale; a title stating two scales
                        # withheld it. Say that cause, not the block labels' (measured: G01).
                        hata.args = (hata.args[0] + _mf(
                            " Paftadaki bir çizim başlığı birden çok çizim ölçeği yazıyor ({0}); tek ölçek bütün "
                            "paftaya uygulanamayacağı için kolon etiketlerinden ölçek önerilmedi.",
                            _olcek_beyani_metni(oneri.beyan)),
                        ) + hata.args[1:]
                    elif oneri is not None and oneri.durum == "CELISKILI" and oneri.neden == "OLCEK_DENETIMI_YAPILAMADI":
                        hata.args = (hata.args[0] + _m(
                            " Kolon etiketleri bir ölçek gösteriyor, ancak bu önerinin güvenlik denetimlerinden biri "
                            "çalıştırılamadı; doğrulanmamış ölçek önerilmedi."),) + hata.args[1:]
                    elif hata.blok_ici_etiket_adedi:
                        hata.args = (hata.args[0] + _mf(
                            " Çizimde blok içine yazılmış {0} kesit etiketi var; etiketten ölçek önerisi blok "
                            "içindeki yazıları kullanmaz (desteklenmiyor), bu yüzden etiketlerden ölçek önerilemedi.",
                            hata.blok_ici_etiket_adedi),) + hata.args[1:]
                if oneri is not None and oneri.durum == "ONERI":
                    hata.etiket_olcek_onerisi = oneri
                    # Pen-layer sheets have no beam-named layer; at the
                    # suggested scale the beam labels may name one (docs §37).
                    if not self.katman_sonucu.katmanlar.get("KIRIS") and "KIRIS" not in self.secimler:
                        try:
                            from pafta.kiris_etiket import kiris_katmani_onerisi
                            hata.kiris_katmani_onerisi = kiris_katmani_onerisi(self.doc, oneri.cm_per_birim)
                        except _KRITIK_HATALAR:
                            raise
                        except Exception:  # noqa: BLE001 - a hint must never hide the stop
                            hata.kiris_katmani_onerisi = None
                    hata.args = (hata.args[0] + (
                        _mf(" Kolon etiketleri ölçeği gösteriyor: {0}, kolon katmanı '{1}' ({2} kolon, ör. {3}). Onaylarsanız bu ölçek kalibrasyon olarak kullanılır.", oneri.olcek_metni, oneri.kolon_katmani, oneri.eslesme_adedi, oneri.eslesmeler[0].etiket)
                    ),)
                    if kaynak_geneli:
                        hata.args = (hata.args[0] + _m(" Seçili bölgede yeterli kolon etiketi yok; ölçek paftanın tamamındaki kolon etiketlerinden okundu, bölgedeki kolonlar aynı ölçeği doğruluyor."),)
                else:
                    # Whole drawing, also when declared as one plan (the interface's
                    # whole-drawing analysis); never inside a user-selected region.
                    if self.analiz_bolgesi is None or self.bolge_kaynagi == "TEK_PLAN_BEYANI_TUM_CIZIM":
                        try:
                            from pafta.etiket_olcek import kume_olcek_onerileri, kume_oneri_bolgesi
                            # The analysed drawing, not the source: a plan held in a
                            # carrier block is flattened there, and labels and
                            # sections are read from model space only (measured on
                            # real sheets: the source drawing lost clusters).
                            kume_belgesi = self.doc
                            hata.kume_olcek_onerileri = [
                                {"bolge": kume_oneri_bolgesi(kume, o), "tur": kume.tur,
                                 "cm_per_birim": o.cm_per_birim, "olcek": o.olcek_metni,
                                 "kolon_katmani": o.kolon_katmani, "eslesme_adedi": o.eslesme_adedi}
                                for kume, o in kume_olcek_onerileri(kume_belgesi) if o.durum == "ONERI"]
                        except _KRITIK_HATALAR:
                            raise
                        except Exception:  # noqa: BLE001 - a hint must never hide the stop
                            hata.kume_olcek_onerileri = []
                    ipucu = self._pafta_turu_ipucu()
                    hata.pafta_turu_ipucu = ipucu
                    if ipucu is not None:
                        hata.args = (hata.args[0] + (
                            _mf(" Ayrıca paftanın başlıkları bunun bir kat kalıp planı değil, detay/tablo/aplikasyon paftası olduğunu gösteriyor (ör. '{0}'); SCA kat kalıp planlarını analiz eder.", ipucu['ornek_basliklar'][0])
                        ),)
                # The constructor never returns this object, so nobody can close
                # it; the exception's traceback keeps it alive while the caller
                # handles the stop (and often starts the next analysis). Release
                # what is only this analysis's: the shared source geometry and
                # the private converted DXF of a DWG input.
                from pafta.geometri import kaynak_geometrisini_kapat
                kaynak_geometrisini_kapat(self.kaynak_doc)
                self.close()
                raise hata
            self.ayar = Ayar.olustur(secilen_birim, yonetmelik=self.yonetmelik)

    def _tek_geometri_katmani_mi(self, katman):
        """True when every drawn model-space entity of the source is on ``katman``.

        Stops at the first entity on another layer, so a layered drawing
        costs a few entities."""
        kaynak = self.kaynak_doc if getattr(self, "kaynak_doc", None) is not None else self.doc
        hedef = str(katman).casefold()
        gorulen = False
        try:
            for e in kaynak.modelspace():
                if e.dxftype() not in _CIZIM_TURLERI:
                    continue
                if str(e.dxf.get("layer", "0")).casefold() != hedef:
                    return False
                gorulen = True
        except _KRITIK_HATALAR:
            raise
        except Exception:  # noqa: BLE001 - unreadable source keeps the earlier behaviour
            return False
        return gorulen

    def _statik_kalip_plani_degil_kaniti(self):
        """§13 scope: two independent observations, never one word or layer.

        The sheet's own drawing titles name no formwork/floor plan and do
        name other drawing kinds (architecture, rebar, detail, table...), AND
        no plan region can be built from column clusters. A sheet without
        titles, or with any column-cluster plan, is not refused here.
        """
        ipucu = self._pafta_turu_ipucu()
        if ipucu is None:
            return None
        try:
            from pafta.plan_bolge import plan_bolgelerini_bul
            kaynak = self.kaynak_doc if getattr(self, "kaynak_doc", None) is not None else self.doc
            # The column evidence on its own: a region's type follows its
            # title, so the cluster size (>= 4 columns, the module's plan
            # threshold) is read instead.
            planlar = [p for p in plan_bolgelerini_bul(kaynak, tuple(self.kolon_katmanlari)) if p.kolon_adedi >= 4]
        except (ArithmeticError, TypeError, ValueError, AttributeError):  # unreadable evidence: no refusal
            return None
        if planlar:
            return None
        return {"baslik_kaniti": ipucu.get("ornek_basliklar", []),
                "kolon_kumesi_plan_bolgesi": 0}

    def _kolon_kiris_agi_denetimi(self, rapor):
        """Beam candidates outside the column-beam network (``kiris_ag``).

        A geometric beam whose axis reaches no vertical element, directly or
        through other beams, is drawn outside the floor plans (section, rebar
        or joint detail): it is kept but becomes uncertain, unless a source
        beam label was matched to it. Uncertain candidates outside the network
        are marked and counted separately; nothing is removed.
        """
        from pafta.kiris_ag import kolon_kiris_agi
        tol = float(getattr(self.ayar, "kiris_en_max", 0.0) or 0.0)
        try:
            ag = kolon_kiris_agi(rapor.kiris_adaylari, rapor.dikey_elemanlar, tol)
        except _KRITIK_HATALAR:
            raise
        except Exception as _hata:  # noqa: BLE001 - an optional context check must not stop the analysis
            _yutulan_hata("kat._kolon_kiris_agi_denetimi", _hata)
            ag = None
        if ag is None:
            return
        gerekce = _m("Kolon-kiriş ağı dışında: kiriş ekseni ne bir düşey elemana ne de ona bağlı bir kirişe ulaşıyor; kesit, donatı veya birleşim detayı çizgisi olabilir. Silinmedi, plan kirişi olarak doğrulanmadı")
        dusen = disarida = 0
        for i, a in enumerate(rapor.kiris_adaylari):
            ic = i in ag
            a.setdefault("kanitlar", {})["kolon_kiris_agi"] = {"durum": "AGDA" if ic else "AG_DISI"}
            if ic:
                continue
            disarida += 1
            if a.get("guven") != "GEOMETRIK":
                continue
            if (a.get("kanitlar") or {}).get("kaynak_etiket", {}).get("durum") in _KIRIS_ETIKETI_ESLESTI:
                continue
            a["guven"] = "BELIRSIZ"
            a["siniflandirma_belirsizlik_gerekcesi"] = gerekce
            dusen += 1
        rapor.kiris_ag_disi_aday_sayisi = disarida
        yukselen = self._iki_ucu_dayanan_ag_kirisleri(rapor, ag, tol)
        if dusen or yukselen:
            rapor.guvenilir_kiris_sayisi = sum(1 for a in rapor.kiris_adaylari if a.get("guven") == "GEOMETRIK")
            rapor.belirsiz_kiris_sayisi = len(rapor.kiris_adaylari) - rapor.guvenilir_kiris_sayisi
        if disarida:
            rapor.bulgular.append(Bulgu(
                "KIRIS_KOLON_AGI_DISINDA", "UYARI",
                _mf("{0} kiriş adayı kolon-kiriş ağının dışında (kiriş ekseni bir düşey elemana ya da ona bağlı bir kirişe ulaşmıyor); bunların {1} tanesi güvenilir sayılmıyordu, artık belirsiz. Kesit ve detay çizgisi olabilirler; silinmedi.", disarida, dusen),
                detay={"ag_disi": disarida, "guvenilirden_belirsize": dusen}))

    # Context heuristics that may be outweighed by two supported ends in the network.
    # Stair, vertical-view and repeated-texture evidence are never outweighed.
    _AGLA_TARTILAN_BAGLAMLAR = {
        "donati_detayi_baglam": "UCGEN_TARAMA_VE_DONATI_NOTLARIYLA_DETAY_BAGLAMI_ADAYI",
        "baglamsal_geometri": "COKLU_PARALLEL_KONTUR_KOSE_DEVAMI",
    }
    _AGLA_TARTILMAYAN_KANITLAR = ("dusey_gorunus_baglami", "tekrarlanan_geometri_dokusu")

    def _iki_ucu_dayanan_ag_kirisleri(self, rapor, ag, tol):
        """A paired-face candidate in the column-beam network whose two ends rest on a
        column or on a reliable network beam is reliable again when only a drawing-context
        heuristic (rebar-detail notes, multi-contour corners) made it uncertain: plan
        columns are not drawn in details, so two supported ends outweigh that context.
        The earlier reason is kept in the record."""
        from pafta.kiris_ag import desteklenen_uc_sayilari
        aday = []
        for i, a in enumerate(rapor.kiris_adaylari):
            k = a.get("kanitlar") or {}
            if i not in ag or a.get("guven") != "BELIRSIZ" or (k.get("geometri") or {}).get("durum") != "GEOMETRIK_CIFT":
                continue
            if any(n in k for n in self._AGLA_TARTILMAYAN_KANITLAR):
                continue
            baglam = [n for n in self._AGLA_TARTILAN_BAGLAMLAR if n in k]
            if not baglam or any((k[n] or {}).get("durum") != self._AGLA_TARTILAN_BAGLAMLAR[n] for n in baglam):
                continue
            aday.append(i)
        if not aday:
            return 0
        guvenilir = {i for i in ag if rapor.kiris_adaylari[i].get("guven") == "GEOMETRIK"}
        destek = desteklenen_uc_sayilari(rapor.kiris_adaylari, rapor.dikey_elemanlar, tol, guvenilir)
        gerekce = _m("Kolon-kiriş ağında, iki ucu da bir düşey elemana veya güvenilir bir ağ kirişine dayanan çift yüzlü aday; detay bağlamı sezgisi bu kanıtla tartıldı ve geometrik kiriş olarak kabul edildi")
        # A candidate that is equally a cut wall strip with nothing to tell the two apart
        # would have been held back had it been reliable (_perde_bicimli_kirisleri_belirsizlestir);
        # it was uncertain then and skipped that test, so it is asked here.
        denetim, doc = getattr(self, "_perde_bicimli_denetimi", None), getattr(self, "doc", None)
        perde_bicimli = set() if not denetim or doc is None else {
            i for i in aday if _perde_bicimli_serit(doc, rapor.kiris_adaylari[i], *denetim) is not None}
        n = 0
        for i in aday:
            if destek[i] < 2:
                continue
            if i in perde_bicimli:
                continue
            a = rapor.kiris_adaylari[i]
            a["ag_oncesi_belirsizlik_gerekcesi"] = a.pop("siniflandirma_belirsizlik_gerekcesi", None)
            a["guven"] = "GEOMETRIK"
            a["kanitlar"]["kolon_kiris_agi"] = {"durum": "AGDA", "iki_ucu_dayanir": True, "gerekce": gerekce}
            n += 1
        if n:
            rapor.bulgular.append(Bulgu(
                "KIRIS_AG_KANITIYLA_KABUL", "BILGI",
                _mf("{0} çift yüzlü kiriş adayı detay bağlamı sezgisiyle belirsiz kalmıştı; iki ucu da kolona veya güvenilir bir kirişe dayandığı için geometrik kiriş olarak kabul edildi (önceki gerekçe kayıtta).", n),
                detay={"adet": n}))
        kalan = {i for i in aday if rapor.kiris_adaylari[i].get("guven") == "BELIRSIZ"}
        return n + (KatPaftasi._karsilikli_dayanan_ag_kirisleri(self, rapor, ag, tol, kalan, perde_bicimli)
                    if kalan else 0)

    def _karsilikli_dayanan_ag_kirisleri(self, rapor, ag, tol, aday, perde_bicimli=frozenset()):
        """Paired-face candidates that carry one another and are anchored on the ground.

        Two beams meeting at a corner without a column turn together like a multi-line
        contour (``COKLU_PARALLEL_KONTUR_KOSE_DEVAMI``) and each rests on a column at one end
        and on the other beam at the corner: the one-pass rule above takes reliable beams
        only as support, so each waited for the other. ``kiris_ag.karsilikli_destek`` lets
        the undecided candidates carry one another and accepts a group only when it stands
        on two separate support points of the ground (vertical elements, reliable beams).
        Beam joints are measured with the half-widths of the candidates' own face lines.
        The same candidates as above: stair, vertical-view and repeated-texture evidence is
        never outweighed. A candidate in ``perde_bicimli`` (equally a cut wall strip) carries
        its neighbours, beam or wall, but is not accepted itself."""
        msp, ayar = getattr(self, "msp", None), getattr(self, "ayar", None)
        if msp is None or ayar is None:
            return 0
        from pafta.kiris import _beam_candidate_width
        from pafta.kiris_ag import karsilikli_destek
        zemin = {i for i in ag if rapor.kiris_adaylari[i].get("guven") == "GEOMETRIK"}
        yari = {}
        for i in zemin | aday:
            try:
                h = float(_beam_candidate_width(rapor.kiris_adaylari[i], msp))
            except _KRITIK_HATALAR:
                raise
            except Exception:  # noqa: BLE001 - a width that cannot be read gives no joint
                h = 0.0
            if math.isfinite(h) and h > 0.0:
                yari[i] = h
        try:
            kabul = karsilikli_destek(rapor.kiris_adaylari, rapor.dikey_elemanlar, tol, zemin, aday, yari,
                                      float(ayar.tol_aks), float(ayar.kiris_en_min) / 2.0)
        except _KRITIK_HATALAR:
            raise
        except Exception as _hata:  # noqa: BLE001 - an optional context check must not stop the analysis
            _yutulan_hata("kat._karsilikli_dayanan_ag_kirisleri", _hata)
            return 0
        gerekce = _m("Kolon-kiriş ağında, her ucu bir düşey elemana, güvenilir bir ağ kirişine veya aynı koşulu sağlayan başka bir çift yüzlü adaya birleşimle dayanan aday; adayların oluşturduğu grup birbirinden ayrı iki mesnet noktasına oturuyor (kolonsuz köşede birbirine dayanan kirişler). Detay bağlamı sezgisi bu kanıtla tartıldı ve geometrik kiriş olarak kabul edildi")
        kabul = {i: kanit for i, kanit in kabul.items() if i not in perde_bicimli}
        for i, kanit in sorted(kabul.items()):
            a = rapor.kiris_adaylari[i]
            a["ag_oncesi_belirsizlik_gerekcesi"] = a.pop("siniflandirma_belirsizlik_gerekcesi", None)
            a["guven"] = "GEOMETRIK"
            a["kanitlar"]["kolon_kiris_agi"] = {
                "durum": "AGDA", "karsilikli_dayanak": True, "grup_aday_sayisi": kanit["bilesen"],
                "grup_zemin_temasi": kanit["zemin_temasi"], "uc_dayanaklari": kanit["uc_dayanaklari"],
                "gerekce": gerekce}
        if kabul:
            rapor.bulgular.append(Bulgu(
                "KIRIS_KARSILIKLI_DAYANAKLA_KABUL", "BILGI",
                _mf("{0} çift yüzlü kiriş adayı detay bağlamı sezgisiyle belirsiz kalmıştı; kolonsuz köşede birbirine dayandıkları ve grupları birbirinden ayrı iki mesnet noktasına (kolon veya güvenilir kiriş) oturduğu için geometrik kiriş olarak kabul edildi (önceki gerekçe kayıtta).", len(kabul)),
                detay={"adet": len(kabul)}))
        return len(kabul)

    def _mimari_plan_denetimi(self, rapor):
        """Drawing kind of the analysed region: architectural floor plan or not.

        2026-12-14 audit (KN-3): ten architectural plans gave 362 verticals
        and 298 "reliable" beams. Three independent observations, all needed:
        the region's texts name at least three different rooms; no text in or
        under it is a structural plan title; and the analysis tied no beam and
        no vertical element to a member label of the source drawing. Then
        every candidate becomes uncertain: the outlines are kept and shown,
        nothing is hidden. A plan with room names and member labels is a mixed
        drawing: reported, classes unchanged.
        """
        try:
            from pafta.plan_bolge import MIMARI_EN_AZ_MAHAL, mimari_plan_metin_kaniti
            kaynak = self.kaynak_doc if getattr(self, "kaynak_doc", None) is not None else self.doc
            metin = mimari_plan_metin_kaniti(kaynak.modelspace(), self.analiz_bolgesi)
        except _KRITIK_HATALAR:
            raise
        except Exception as _hata:  # noqa: BLE001 - evidence that cannot be read changes nothing
            _yutulan_hata("kat._mimari_plan_denetimi", _hata)
            return
        etiketli_kiris = sum(
            1 for a in rapor.kiris_adaylari
            if (a.get("kanitlar") or {}).get("kaynak_etiket", {}).get("durum") == "KAYNAKTA_ESLESTI")
        # A tag that only stands near an outline does not count: on an
        # architectural plan those are door and window codes ("P7 80/150").
        etiketli_dikey = sum(1 for e in rapor.dikey_elemanlar
                             if (e.get("kaynak_semantik_kaniti") or {}).get("durum") in _YAPISAL_ETIKET_DURUMLARI)
        kanit = {**metin, "kaynak_etiketli_kiris": etiketli_kiris, "kaynak_etiketli_dikey": etiketli_dikey,
                 "kiris_adayi": len(rapor.kiris_adaylari), "dikey_eleman": len(rapor.dikey_elemanlar)}
        mahal = len(metin["mahal_adlari"]) >= MIMARI_EN_AZ_MAHAL
        if not mahal:
            kanit["durum"] = "MIMARI_KANITI_YOK"
        elif metin["yapisal_baslik"] or etiketli_kiris or etiketli_dikey:
            kanit["durum"] = "KARISIK"
        else:
            kanit["durum"] = "MIMARI_PLAN"
        if kanit["durum"] == "KARISIK":
            self._yerel_mimari_baglam(rapor, kaynak)
            rapor.bulgular.append(Bulgu(
                "CIZIM_TURU_KARISIK", "UYARI",
                _mf("Analiz edilen çizimde mahal adları ({0}) ile yapısal eleman etiketleri birlikte bulunuyor: mimari ve statik çizim üst üste olabilir. Eleman sınıfları değiştirilmedi; adayları kaynak çizimle karşılaştırın.",
                    ", ".join(metin["mahal_adlari"])), detay=kanit))
            return
        if kanit["durum"] != "MIMARI_PLAN" or not (rapor.kiris_adaylari or rapor.dikey_elemanlar):
            return
        gerekce = _m("Mimari plan bağlamı: çizimde mahal adları var, statik plan başlığı ve kaynak eleman etiketi yok; taşıyıcı eleman olarak doğrulanmadı")
        for e in rapor.dikey_elemanlar:
            e["mimari_baglam_oncesi_sinif"] = e.get("sinif")
            e["sinif"] = "BELIRSIZ"
            e["gerekce"] = gerekce
        for a in rapor.kiris_adaylari:
            if a.get("guven") == "GEOMETRIK":
                a["guven"] = "BELIRSIZ"
                a["siniflandirma_belirsizlik_gerekcesi"] = gerekce
        rapor.belirsiz_kiris_sayisi = len(rapor.kiris_adaylari)
        rapor.guvenilir_kiris_sayisi = 0
        rapor.bulgular.append(Bulgu(
            "KAPSAM_MIMARI_PLAN", "UYARI",
            _mf("Analiz edilen çizim mimari plan görünüyor (mahal adları: {0}; statik plan başlığı ve eleman etiketi yok). Bulunan {1} düşey ve {2} kiriş geometrisi belirsiz aday olarak bırakıldı; taşıyıcı eleman sayılmadı. Statik kalıp planını analiz bölgesi olarak seçin.",
                ", ".join(metin["mahal_adlari"]), len(rapor.dikey_elemanlar), len(rapor.kiris_adaylari)),
            detay=kanit))

    def _yerel_mimari_baglam(self, rapor, kaynak):
        """Plan-local drawing kind when the analysed drawing mixes kinds.

        2026-12-14 Astra audit A4: on a sheet holding an architectural floor
        plan beside structural drawings, the drawing-wide evidence says
        "mixed" and every class was kept, so open line pairs of the
        architectural plan's column layer entered the wall list. Each plan
        region (column cluster with its title, ``plan_bolge``) is judged on
        its own texts with the drawing-wide rule: at least
        ``MIMARI_EN_AZ_MAHAL`` room names, no structural plan title in it or
        in its title. An element inside such a region without a member label
        of its own becomes uncertain; its previous class is kept in the
        record, nothing is removed. An element in no plan region is only
        marked for review (``baglam_durumu``), its class is unchanged: an
        unknown context is no evidence against a real member.
        """
        try:
            from pafta.plan_bolge import MIMARI_EN_AZ_MAHAL, mimari_plan_metin_kaniti, plan_bolgelerini_bul
            bolgeler = plan_bolgelerini_bul(kaynak, tuple(self.kolon_katmanlari))
        except _KRITIK_HATALAR:
            raise
        except Exception as _hata:  # noqa: BLE001 - evidence that cannot be read changes nothing
            _yutulan_hata("kat._yerel_mimari_baglam", _hata)
            return
        if not bolgeler:
            return
        msp = kaynak.modelspace()
        kutular = []
        for b in bolgeler:
            g, h = b.xmax - b.xmin, b.ymax - b.ymin
            # the column cluster is inside the drawn plan: widen by a quarter each side
            kutu = (b.xmin - g / 4, b.ymin - h / 4, b.xmax + g / 4, b.ymax + h / 4)
            m = mimari_plan_metin_kaniti(msp, kutu)
            # A structural plan title ("... KALIP PLANI") among the region's
            # texts or under it keeps it structural; "BODRUM KAT PLANI" alone
            # does not (``baslik_turu`` reads any floor plan as formwork).
            mimari = len(m["mahal_adlari"]) >= MIMARI_EN_AZ_MAHAL and not m["yapisal_baslik"]
            kutular.append((kutu, mimari, b.baslik or "", m["mahal_adlari"], b.bolge))

        def bolgesi(nokta):
            if not nokta:
                return None
            x, y = float(nokta[0]), float(nokta[1])
            adaylar = [k for k in kutular if k[0][0] <= x <= k[0][2] and k[0][1] <= y <= k[0][3]]
            # widened boxes may overlap: the nearest column cluster decides
            return min(adaylar, key=lambda k: math.hypot(max(k[4][0] - x, 0, x - k[4][2]),
                                                       max(k[4][1] - y, 0, y - k[4][3])), default=None)

        gerekce = _m("Yerel mimari plan bağlamı: eleman, mahal adları olan ve statik plan başlığı taşımayan bir plan bölgesinde; kendi eleman etiketi yok; taşıyıcı eleman olarak doğrulanmadı")
        n_mimari = n_disarida = 0
        for e in rapor.dikey_elemanlar:
            k = bolgesi(e.get("merkez"))
            if k is None:
                e["baglam_durumu"] = "PLAN_BOLGESI_DISI"
                n_disarida += 1
                continue
            if not k[1] or e.get("sinif") == "BELIRSIZ":
                continue
            if (e.get("kaynak_semantik_kaniti") or {}).get("durum") in _YAPISAL_ETIKET_DURUMLARI:
                continue
            e["mimari_baglam_oncesi_sinif"] = e.get("sinif")
            e["sinif"] = "BELIRSIZ"
            e["gerekce"] = gerekce
            e["baglam_durumu"] = "YEREL_MIMARI_PLAN"
            n_mimari += 1
        n_kiris = 0
        for a in rapor.kiris_adaylari:
            g = a.get("geometri") or []
            k = bolgesi(((g[0][0] + g[-1][0]) / 2, (g[0][1] + g[-1][1]) / 2)) if len(g) >= 2 else None
            if k is None or not k[1] or a.get("guven") != "GEOMETRIK":
                continue
            if (a.get("kanitlar") or {}).get("kaynak_etiket", {}).get("durum") in _KIRIS_ETIKETI_ESLESTI:
                continue
            a["guven"] = "BELIRSIZ"
            a["siniflandirma_belirsizlik_gerekcesi"] = gerekce
            n_kiris += 1
        if n_kiris:
            rapor.guvenilir_kiris_sayisi = sum(1 for a in rapor.kiris_adaylari if a.get("guven") == "GEOMETRIK")
            rapor.belirsiz_kiris_sayisi = len(rapor.kiris_adaylari) - rapor.guvenilir_kiris_sayisi
        if n_mimari or n_kiris:
            rapor.bulgular.append(Bulgu(
                "YEREL_MIMARI_PLAN_BAGLAMI", "UYARI",
                _mf("Karışık çizimde {0} plan bölgesi mimari plan görünüyor (mahal adları var, statik plan başlığı yok): bu bölgelerdeki etiketsiz {1} düşey ve {2} kiriş adayı belirsiz bırakıldı, silinmedi",
                    sum(1 for k in kutular if k[1]), n_mimari, n_kiris),
                detay={"bolgeler": [{"baslik": k[2][:60], "mimari": k[1], "mahal_adlari": k[3]} for k in kutular]}))
        if n_disarida:
            rapor.bulgular.append(Bulgu(
                "PLAN_BOLGESI_DISI_INCELEME", "BILGI",
                _mf("{0} düşey eleman hiçbir plan bölgesine düşmüyor; bağlamı bilinmiyor, sınıfı değiştirilmedi, kaynak çizimle inceleyin",
                    n_disarida)))

    def _kiris_katmani_iki_kanittan(self, rapor, kolon_sonuc):
        """Beam layer from two independent observations when no name gives one.

        Runs only when the column layer is known (by name, selection or
        geometry), no beam layer is known, and the scale is known. The layer
        is taken only when (1) lines ending at the found columns pair up at
        beam widths on it (``kiris_katmani_geometriden``) AND (2) beam section
        labels sit between line pairs spaced at their stated width on the same
        layer (``kiris_katmani_onerisi``). One observation alone decides nothing.
        """
        if self.katman_sonucu.katmanlar.get("KIRIS") or "KIRIS" in self.secimler:
            return
        model = getattr(self.ayar, "olcek_modeli", None)
        if not model or not getattr(model, "ham_birim_per_cm", None):
            return
        kutular = [k.kutu for k in kolon_sonuc.kolonlar if getattr(k, "kutu", None)]
        if len(kutular) < 2:
            return
        try:
            from pafta.katman_geometri import kiris_katmani_geometriden
            from pafta.kiris_etiket import kiris_katmani_onerisi
            taninan = [k for rol, ks in self.katman_sonucu.katmanlar.items() for k in ks]
            haric = taninan + list(self.aks_katmanlari) + list(self.kolon_katmanlari)
            geo = kiris_katmani_geometriden(self.msp, kutular, self.ayar, haric=haric)
            if geo is None:
                return
            etiket = kiris_katmani_onerisi(self.doc, 1.0 / model.ham_birim_per_cm)
        except _KRITIK_HATALAR:
            raise
        except Exception as _hata:  # noqa: BLE001 - an optional evidence path must not stop the analysis
            _yutulan_hata("kat._kiris_katmani_iki_kanittan", _hata)
            return
        if etiket.durum != "ONERI" or etiket.katman not in geo[0]:
            return
        if str(etiket.katman).casefold() in {str(k).casefold() for k in haric}:
            return
        self.kiris_katmanlari = [etiket.katman]
        self.katman_sonucu.katmanlar["KIRIS"] = [etiket.katman]
        rapor.bulgular[:] = [f for f in rapor.bulgular if f.kod != "KIRIS_KATMANI_BULUNAMADI"]
        rapor.bulgular.append(Bulgu(
            "KIRIS_KATMANI_GEOMETRI_VE_ETIKETTEN", "BILGI",
            _mf("Kiriş katmanı adıyla bulunamadı; {0} katmanında kolonlara dayanan kiriş yüzü çiftleri var ve {1}/{2} kiriş etiketi bu katmandaki, etikette yazan genişlikteki çizgi çiftlerinin arasında duruyor. İki bağımsız gözlem aynı katmanı gösterdiği için bu katman kiriş katmanı olarak okundu.",
                etiket.katman, etiket.oy, etiket.etiket_adedi),
            detay={"katman": etiket.katman, "etiket_oyu": etiket.oy, "etiket_adedi": etiket.etiket_adedi,
                   "geometri_katmanlari": list(geo[0]), "geometri_oyu": geo[1]}))

    def _plan_bolgesi_kutulari(self):
        """(floor-plan boxes, other-drawing boxes): column clusters by their title
        (``plan_bolge``), each widened by a quarter of its size on every side as in
        the architectural-context rule. Empty when none is found or on error."""
        if self.analiz_bolgesi is not None and self.bolge_kaynagi != "TEK_PLAN_BEYANI_TUM_CIZIM":
            return [], []  # the user chose the region: it is the plan
        try:
            from pafta.plan_bolge import plan_bolgelerini_bul
            kaynak = self.kaynak_doc if getattr(self, "kaynak_doc", None) is not None else self.doc
            bolgeler = plan_bolgelerini_bul(kaynak, tuple(self.kolon_katmanlari))
        except _KRITIK_HATALAR:
            raise
        except Exception as _hata:  # noqa: BLE001 - optional context; nothing is filtered without it
            _yutulan_hata("kat._plan_bolgesi_kutulari", _hata)
            return [], []
        plan, diger = [], []
        for b in bolgeler:
            g, h = b.xmax - b.xmin, b.ymax - b.ymin
            (plan if b.tur == "PLAN" else diger).append(
                (b.xmin - g / 4, b.ymin - h / 4, b.xmax + g / 4, b.ymax + h / 4))
        return plan, diger

    def _kalip_plani_geometri_kaniti(self):
        """Layer- and program-independent formwork plan evidence.

        At the analysis scale, at least MIN_OY beam section labels must each
        sit between a parallel line pair spaced at the width the label states
        (``kiris_katmani_onerisi``, one layer holding a clear majority). Title
        words are not used. None when there is no scale or no such layout.
        """
        model = getattr(self.ayar, "olcek_modeli", None)
        if not model or not getattr(model, "ham_birim_per_cm", None):
            return None
        try:
            from pafta.kiris_etiket import kiris_katmani_onerisi
            oneri = kiris_katmani_onerisi(self.doc, 1.0 / model.ham_birim_per_cm)
        except _KRITIK_HATALAR:
            raise
        except Exception:  # noqa: BLE001 - a hint must never change the analysis
            return None
        if oneri.durum != "ONERI":
            return None
        return {"durum": "KIRIS_ETIKETLI_YERLESIM", "katman": oneri.katman, "oy": oneri.oy,
                "etiket_adedi": oneri.etiket_adedi}

    def _pafta_turu_ipucu(self):
        try:
            from pafta.plan_bolge import pafta_turu_ipucu
            return pafta_turu_ipucu(self.kaynak_doc if getattr(self, "kaynak_doc", None) is not None else self.doc)
        except _KRITIK_HATALAR:
            raise
        except Exception:  # noqa: BLE001 - a hint must never change the analysis
            return None

    def close(self):
        """Release the private temporary DXF created for a DWG input and this analysis's caches."""
        getattr(self, "_onbellek", {}).clear()
        paylasilan = getattr(self, "_paylasilan_geometri_belgesi", None)
        if paylasilan is not None:
            # The caller keeps this document: its geometry table was only this analysis's.
            from pafta.geometri import kaynak_geometrisini_kapat
            kaynak_geometrisini_kapat(paylasilan)
            self._paylasilan_geometri_belgesi = None
        # The hidden entities go back where they were: the document may be the
        # caller's (the GUI's display copy) and must be left as it was found,
        # so that a second analysis of it sees and reports the same entities.
        kayit = getattr(self, "_gorunmezler", None)
        if kayit:
            try:
                kayit.geri_koy()
            except Exception:  # noqa: BLE001 - closing must not fail; the document is discarded or re-read
                # Cleanup boundary (also reached from __del__/__exit__): the
                # temporary DWG folder below must still be removed, so not
                # even MemoryError is re-raised here. Restoring hidden
                # entities runs no analysis step and polls no cancellation.
                pass
        if getattr(self, "_dwg_tempdir", None) is not None:
            self._dwg_tempdir.cleanup()
            self._dwg_tempdir = None

    def _gorunmezlerle_kaydet(self, cikis) -> None:
        """Write the output with the hidden entities linked back, then take them out again.

        Only when the saved document is the one they were taken from: a region
        copy never received them (the report says so).
        """
        kayit = getattr(self, "_gorunmezler", None)
        ayni_belge = kayit and getattr(self, "_gorunmez_belgesi", None) is self.doc
        if ayni_belge:
            kayit.geri_koy()
        try:
            guvenli_kaydet(self.doc, cikis, giris_yolu=self.dosya_yolu)
        finally:
            if ayni_belge:
                kayit.ayir()

    def _ekstruzyon_bulgusu(self, rapor) -> None:
        onarilan = getattr(self, "_onarilan_ekstruzyon", None)
        if not onarilan:
            return
        rapor.bulgular.append(Bulgu(
            "GECERSIZ_EKSTRUZYON_ONARILDI", "UYARI",
            _mf("{0} nesnenin uzunluğu sıfır ya da sonlu olmayan ekstrüzyon vektörü (0, 0, 1) kabul edildi; kaynak dosya değiştirilmedi", len(onarilan)),
            detay={"handle": list(onarilan)[:50]}))

    def _gorunmez_bulgusu(self, rapor) -> None:
        kayit = getattr(self, "_gorunmezler", None)
        if not kayit:
            return
        ozet = kayit.ozet()
        rapor.bulgular.append(Bulgu(
            "GORUNMEZ_NESNE_DISLANDI", "UYARI",
            _mf("Görünmez işaretli {0} nesne analiz dışında bırakıldı ve hiçbir eleman sayımına katılmadı", ozet["adet"]),
            detay=ozet))

    def _kaynak_metin_tablosunu_ac(self) -> None:
        """Share the text scans of the source drawing, only when the analysis works on a copy of it.

        When there is no separate copy the analysis document is its own source
        and is modified by the engines; its texts are then read directly.
        """
        if getattr(self, "kaynak_doc", None) is not None and self.kaynak_doc is not self.doc:
            metin_tablosunu_ac(self.kaynak_doc)

    def _onbellek_deposu(self) -> dict:
        """Working caches of this drawing's passes (pafta.onbellek); emptied by close()."""
        depo = getattr(self, "_onbellek", None)
        if depo is None:
            depo = self._onbellek = {}
        return depo

    def _ilerle(self, asama: str) -> None:
        """Report a progress stage to the caller; never affects the analysis."""
        bildir = getattr(self, "ilerleme", None)
        if bildir is None:
            return
        try:
            bildir(asama)
        except _KRITIK_HATALAR:
            raise
        except Exception:  # noqa: BLE001 - a progress display must not stop analysis
            pass

    def _iptal_kontrol_et(self):
        if self.iptal_kontrol is not None and self.iptal_kontrol():
            raise AnalizIptalEdildi(_m("Analiz kullanıcı tarafından iptal edildi"))

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback):
        self.close()
        # Leaving the block drops this analysis's references to its documents,
        # so they are freed while the caller still holds this object (writing
        # the report): +535 MB peak on G02 when they were kept (2026-12-14
        # measurement). No explicit gc.collect(): measured, it raised the
        # report-writing peak (G02 +243 MB, P073 +192 MB footprint). A
        # document the caller passed in is the caller's and is not freed.
        for ad in ("doc", "msp", "kaynak_doc"):
            if hasattr(self, ad):
                setattr(self, ad, None)

    def __del__(self):
        self.close()

    def _cikis_yolu(self, cikis_yolu):
        if cikis_yolu is None:
            if self.dwg_okuyucu:
                raise ValueError(_m("DWG analizi için kaynak DWG'den ayrı bir DXF çıkış yolu belirtin"))
            raise ValueError(_m("Analiz çıktısı için ayrı bir yol belirtin; kaynak DXF/DWG hiçbir zaman değiştirilmez."))
        cikis = Path(cikis_yolu)
        if self.dwg_okuyucu and cikis.suffix.lower() != ".dxf":
            raise ValueError(_m("DWG analiz çıktısı .dxf olmalıdır; kaynak DWG üzerine yazılmaz"))
        if self.dwg_okuyucu and ayni_dosya_mi(cikis, self.dosya_yolu):
            raise ValueError(_m("DWG analiz çıktısı kaynak DWG ile aynı dosyaya çözümlenemez"))
        return cikis

    def _dwg_rapora_ekle(self, rapor):
        if not self.dwg_okuyucu_ozeti:
            return
        rapor.dwg_okuyucu_ozeti = self.dwg_okuyucu_ozeti
        if any(b.kod == "DWG_DONUSTURULDU" for b in rapor.bulgular):
            return
        rapor.bulgular.append(Bulgu(
            "DWG_DONUSTURULDU", "BILGI",
            _m("DWG, isteğe bağlı ACadSharp yan süreciyle geçici DXF'e dönüştürüldü; birim başlığı ve analiz güvenliği ayrıca değerlendirilir."),
            detay=self.dwg_okuyucu_ozeti,
        ))
        for tur, adet in sorted(self.dwg_okuyucu_ozeti.get("warning_counts", {}).items()):
            rapor.bulgular.append(Bulgu(
                "DWG_OKUYUCU_UYARISI", "UYARI",
                _mf("ACadSharp {0} türünde {1} bildirim üretti; örnek: {2}", tur, adet, self.dwg_okuyucu_ozeti.get('warning_samples', {}).get(tur, '')),
                detay={"okuyucu": "ACadSharp", "bildirim_turu": tur, "adet": adet},
            ))

    def _bolge_rapora_ekle(self, rapor):
        # Whole-file analysis of a sheet whose own titles name details,
        # schedules or application plans: counts include detail elements.
        if self.analiz_bolgesi is None or self.bolge_kaynagi == "TEK_PLAN_BEYANI_TUM_CIZIM":
            ipucu = self._pafta_turu_ipucu()
            kanit = self._kalip_plani_geometri_kaniti() if ipucu is not None else None
            if kanit is not None:
                # Titles name only details, but the drawing itself carries a
                # labelled beam layout: a formwork plan without a plan title
                # (common on program output). Not called "not a plan".
                ipucu = None
                rapor.bulgular.append(Bulgu(
                    "PAFTA_TURU_BASLIKSIZ_KALIP_PLANI", "BILGI",
                    _mf("Paftada kalıp planı başlığı yok, ancak {0} kiriş etiketi etikette yazan genişlikteki paralel çizgi çiftlerinin arasında duruyor; pafta detaylarla birlikte bir kalıp planı içeriyor olarak değerlendirildi.", kanit["oy"]),
                    detay=kanit,
                ))
            if ipucu is not None:
                rapor.bulgular.append(Bulgu(
                    "PAFTA_TURU_KAT_PLANI_DEGIL_GIBI", "UYARI",
                    _mf("Paftanın başlıkları bir kat kalıp planı değil, detay/tablo/aplikasyon paftası olduğunu gösteriyor (ör. '{0}'). Bölge seçilmeden bulunan eleman sayıları detay ve tablo çizimlerini de içerebilir.", ipucu['ornek_basliklar'][0]),
                    detay=ipucu,
                ))
        if self.tasiyici_duzlestirildi:
            bilgi = self.bolge_bilgisi
            rapor.bolge_politikasi = "tum_pafta_tasiyici_blok_duzlestirme"
            rapor.bolge_nesneleri = bilgi
            rapor.bulgular.append(Bulgu(
                "TASIYICI_BLOK_DUZLESTIRILDI", "BILGI",
                _m("Plan geometrisi bir taşıyıcı blok (INSERT) içinde; tüm pafta bölge analizindeki "
                "kuralla düzleştirilerek analiz edildi. Ölçü (DIMENSION) gibi desteklenmeyen türler "
                "eleman motorlarına aktarılmadı, aks ve etiket okuması kaynak paftadan yapıldı."),
                detay={"alinan_turler": bilgi["alinan_turler"],
                       "dislanan_turler": bilgi["dislanan_turler"],
                       "dislanma_nedenleri": bilgi["dislanma_nedenleri"],
                       "motor_uyarilari": bilgi["motor_uyarilari"]},
            ))
            if bilgi["motor_uyarilari"].get("kolon_kiris_perde_katmani_cakisiyor"):
                rapor.bulgular.append(Bulgu("BOLGE_KATMAN_CAKISMASI", "UYARI", _m("Kolon ile kiriş veya perde katmanları çakışıyor; blok içindeki bazı adaylar kiriş/perde motoruna aktarılmadı."), detay=bilgi["motor_uyarilari"]))
        if self.analiz_bolgesi is not None:
            rapor.analiz_bolgesi = self.analiz_bolgesi
            rapor.bolge_politikasi = "tam_icerme"
            if self.bolge_kaynagi == "TEK_PLAN_BEYANI_TUM_CIZIM":
                rapor.bulgular.append(Bulgu(
                    "TEK_PLAN_TUM_CIZIM_BOLGESI", "BILGI",
                    _m("Bölge seçilmedi; kullanıcı dosyanın tek bir kat planı olduğunu beyan etti. "
                    "Analiz bölgesi tüm çizimin sınırları (%1 pay) olarak alındı."),
                    detay={"analiz_bolgesi": list(self.analiz_bolgesi)},
                ))
            rapor.bolge_nesneleri = self.bolge_bilgisi
            rapor.bolgesel_olcek_baglamlari = dimension_scale_contexts(
                self.kaynak_doc, self.analiz_bolgesi
            )
            # Many vendor and field drawings store dimensions as ordinary
            # LINE/TEXT entities. Keep these as review-only evidence; this
            # path never creates a calibration or changes the physical gate.
            from pafta.olcu_ipucu import exploded_dimension_evidence

            rapor.patlatilmis_olcu_kanitlari = exploded_dimension_evidence(
                self.kaynak_doc, self.analiz_bolgesi, iptal_kontrol=self.iptal_kontrol
            )
            distinct_factors = {
                item.get("effective_dimlfac")
                for item in rapor.bolgesel_olcek_baglamlari
                if item.get("effective_dimlfac") is not None
            }
            if len(distinct_factors) > 1:
                rapor.bulgular.append(Bulgu(
                    "BOLGE_DIMENSION_OLCEK_CELISKISI", "UYARI",
                    _m("Seçili WCS bölgesinde farklı DIMLFAC bağlamları var. Bu değerler fiziksel ölçeği kanıtlamaz; çizim planı ve detay bölgeleri ayrılmadan fiziksel ön kontrol güvenli sayılamaz."),
                    detay={"dimlfac_baglamlari": rapor.bolgesel_olcek_baglamlari,
                           "otomatik_kalibrasyon_yapildi": False},
                ))
            if self.bolge_bilgisi["dislanan_turler"]:
                rapor.bulgular.append(Bulgu("BOLGE_DISLANAN", "UYARI", _m("Bölge dışında, sınırı kesen veya güvenle aktarılamayan nesneler analiz edilmedi."), detay=self.bolge_bilgisi))
            if self.bolge_bilgisi["motor_uyarilari"]:
                rapor.bulgular.append(Bulgu("BOLGE_KATMAN_CAKISMASI", "UYARI", _m("Kolon ile kiriş veya perde katmanları çakışıyor; blok içindeki bazı adaylar kiriş/perde motoruna aktarılmadı."), detay=self.bolge_bilgisi["motor_uyarilari"]))

    def _birim_rapora_ekle(self, rapor):
        """Attach the same unit provenance and warnings to every analysis report."""
        kod = _insunits_kodu(self.doc)
        baslik = INSUNITS_ADLARI.get(kod)
        rapor.birim = self.ayar.birim
        rapor.birim_insunits_kodu = kod
        rapor.birim_baslik = baslik

        rapor.geometrik_olcu_birimi = "HAM_CAD_BIRIMI"
        rapor.olcek_ham_birim_per_birim = self.ayar.olcek_modeli.ham_birim_per_birim
        rapor.olcek_kaynagi = self.ayar.olcek_modeli.kaynak

        if self.kalibrasyon_sonucu is not None:
            calibration = self.kalibrasyon_sonucu
            diagnostic = self.birim_sonucu
            rapor.birim_secim_kaynagi = "KULLANICI_KALIBRASYONU"
            rapor.birim_medyan = diagnostic.medyan
            rapor.birim_olcum_adedi = diagnostic.adet
            rapor.birim_fiziksel_gozlem_adedi = diagnostic.fiziksel_gozlem_adedi
            rapor.birim_bagimsiz_kaynak_adedi = diagnostic.bagimsiz_kaynak_adedi
            rapor.birim_geometrik_adayi = diagnostic.geometrik_birim_adayi or diagnostic.birim
            rapor.kalibrasyon_durumu = calibration.durum
            if calibration.fiziksel_dogrulama_beyanli:
                rapor.olcu_kanit_duzeyi = "BAGIMSIZ_FIZIKSEL_REFERANS_KULLANICI_BEYANLI"
            elif calibration.proje_olcusu_dogrulandi:
                rapor.olcu_kanit_duzeyi = "KULLANICI_DOGRULAMALI_CIZIM_ICI_OLCEK"
                rapor.cizim_ici_olcu_guveni = "PROJE_OLCUSUYLE_KALIBRE_EDILDI"
            rapor.kalibrasyon_referans_adedi = len(calibration.referanslar)
            rapor.kalibrasyon_bagimsiz_referans_adedi = calibration.bagimsiz_referans_adedi
            rapor.kalibrasyon_tekrar_adedi = calibration.tekrar_adedi
            rapor.kalibrasyon_fiziksel_dogrulama_beyanli = calibration.fiziksel_dogrulama_beyanli
            rapor.kalibrasyon_fiziksel_referans_adedi = calibration.fiziksel_referans_adedi
            rapor.kalibrasyon_katsayilari = list(calibration.katsayilar_ham_birim_per_birim)
            rapor.kalibrasyon_tutarlilik_toleransi = calibration.tutarlilik_toleransi
            rapor.kalibrasyon_tolerans_gerekcesi = calibration.tolerans_gerekcesi
            rapor.kalibrasyon_referanslari = [
                {"nokta_a_wcs_ham": ref.nokta_a, "nokta_b_wcs_ham": ref.nokta_b,
                 "ham_mesafe": math.dist(ref.nokta_a, ref.nokta_b),
                 "fiziksel_mesafe": ref.fiziksel_mesafe, "fiziksel_birim": ref.birim,
                 "kaynak": ref.kaynak, "belirsizlik": ref.belirsizlik,
                 "referans_kimligi": ref.referans_kimligi,
                 "kaynak_turu": ref.kaynak_turu,
                 "fiziksel_dogrulama_beyanli": ref.fiziksel_olarak_dogrulandigi_beyan_edildi}
                for ref in calibration.referanslar
            ]
            # Compare physical scales, not the unit names: raw metres with a
            # centimetre output have 0.01 raw units per cm and are consistent.
            header_conflict = bool(
                kod in DESTEKLENEN_INSUNITS
                and not math.isclose(
                    self.ayar.olcek_modeli.ham_birim_per_birim,
                    CM_KARSILIGI[self.ayar.birim] / CM_KARSILIGI[baslik],
                    rel_tol=1e-12, abs_tol=0.0,
                )
            )
            unsupported_header = kod not in (None, 0, *DESTEKLENEN_INSUNITS)
            # The standard unit classifier interprets raw lengths as mm/cm/m.
            # That hypothesis is not comparable with a non-standard explicit
            # calibration, which may intentionally map very small/large raw
            # coordinates to an ordinary physical size.
            standard_scale = math.isclose(
                self.ayar.olcek_modeli.ham_birim_per_birim, 1.0,
                rel_tol=0.0, abs_tol=math.ulp(1.0) * 4,
            )
            geometry_conflict = bool(
                standard_scale and rapor.birim_geometrik_adayi
                and rapor.birim_geometrik_adayi != self.ayar.birim
            )
            rapor.birim_durumu = "KALIBRASYON_TEK_REFERANS" if calibration.durum == "TEK_REFERANS" else "KALIBRASYON_COKLU_REFERANS_TUTARLI"
            rapor.birim_guven_aciklamasi = (
                _mf("Kullanıcı kalibrasyonu: 1 {0} = {1:.12g} ham CAD birimi. {2} farklı WCS referans aralığı; aralıkların kaynakça bağımsızlığı ayrıca doğrulanmadı. Koordinatlar ve motor geometrileri ham WCS biriminde kalır.", self.ayar.birim, self.ayar.olcek_modeli.ham_birim_per_birim, calibration.bagimsiz_referans_adedi)
            )
            rapor.bulgular.append(Bulgu(
                "BIRIM_KULLANICI_KALIBRASYONU", "UYARI",
                _m("Analiz ölçeği kullanıcı tarafından verilen fiziksel referanslardan kuruldu; bu, çizimin mühendislik doğrulaması değildir."),
                detay={"durum": calibration.durum, "ham_birim_per_birim": self.ayar.olcek_modeli.ham_birim_per_birim,
                       "referans_adedi": len(calibration.referanslar),
                       "farkli_wcs_referans_araligi_adedi": calibration.bagimsiz_referans_adedi},
            ))
            if calibration.durum == "TEK_REFERANS":
                rapor.bulgular.append(Bulgu(
                    "BIRIM_TEK_REFERANS", "UYARI",
                    _m("Özel ölçek tek fiziksel referansa dayanıyor; bağımsız ikinci referansla tutarlılık kontrolü yok."),
                ))
            if header_conflict or geometry_conflict:
                rapor.birim_durumu += "_BASLIK_VEYA_GEOMETRI_FARKLI"
                rapor.bulgular.append(Bulgu(
                    "BIRIM_KALIBRASYON_METADATA_CELISKISI", "UYARI",
                    _mf("Kalibrasyon ölçeği 1 {0} = {1:.12g} ham birim; başlık birimi {2}, geometrik hipotez {3}. Kullanıcı kalibrasyonu açıkça seçildi; başlık birim/ölçek çelişkisi gizlenmedi.", self.ayar.birim, self.ayar.olcek_modeli.ham_birim_per_birim, baslik or 'tanınmıyor', rapor.birim_geometrik_adayi or 'belirsiz'),
                ))
            if unsupported_header:
                rapor.birim_durumu += "_BASLIK_DESTEKLENMIYOR"
                rapor.bulgular.append(Bulgu(
                    "BIRIM_BASLIK_DESTEKLENMIYOR", "UYARI",
                    _mf("DXF $INSUNITS={0} uygulamanın fiziksel birim kapsamı dışında; kalibrasyon geometrik ölçek varsayımı olarak kullanılabilir ancak fiziksel ön kontrolü açmaz.", kod),
                ))
            return

        if self.birim_zorla:
            rapor.birim_secim_kaynagi = "KULLANICI_SECIMI"
            sonuc = self.birim_sonucu
            rapor.birim_medyan = sonuc.medyan
            rapor.birim_olcum_adedi = sonuc.adet
            rapor.birim_fiziksel_gozlem_adedi = sonuc.fiziksel_gozlem_adedi
            rapor.birim_bagimsiz_kaynak_adedi = sonuc.bagimsiz_kaynak_adedi
            geometrik_aday = sonuc.geometrik_birim_adayi or sonuc.birim
            rapor.birim_geometrik_adayi = geometrik_aday
            baslik_celiskili = bool(baslik and baslik != self.ayar.birim)
            geometri_celiskili = bool(geometrik_aday and geometrik_aday != self.ayar.birim)
            def geometri_bulgulari():
                # Same geometric checks whatever the header says; an
                # unsupported header (inch) no longer skips them.
                if geometri_celiskili:
                    rapor.bulgular.append(Bulgu(
                        "BIRIM_SECIM_GEO_CELISKISI", "UYARI",
                        _mf("Açık birim seçimi {0}, {1} bağımsız geometri örneğine dayanan {2} hipoteziyle çelişiyor. Analiz seçilen birim varsayımıyla sürdürüldü; fiziksel birim doğrulanmış sayılmaz.", self.ayar.birim, sonuc.bagimsiz_kaynak_adedi, geometrik_aday),
                    ))
                elif geometrik_aday is None:
                    geo_conflict = any(
                        finding.kod == "BIRIM_GEO_TUTARSIZ"
                        for finding in sonuc.bulgular
                    )
                    if geo_conflict:
                        rapor.birim_durumu += "_GEO_KANITI_CELISKILI"
                        rapor.bulgular.append(Bulgu(
                            "BIRIM_SECIM_GEO_KANITI_CELISKILI", "UYARI",
                            _m("Kaynak kesit ölçüleri tek bir standart mm/cm/m hipotezini desteklemiyor. Açık kullanıcı birimi yalnız analiz varsayımıdır; fiziksel ölçek doğrulanmadı."),
                            detay={"bagimsiz_kaynak_adedi": sonuc.bagimsiz_kaynak_adedi,
                                   "olcum_adedi": sonuc.adet},
                        ))
                    else:
                        rapor.birim_durumu += "_GEO_KANITI_YETERSIZ"
                        rapor.bulgular.append(Bulgu(
                            "BIRIM_KANITI_YETERSIZ", "UYARI",
                            _m("Açık kullanıcı birimi için yeterli bağımsız geometrik kanıt yok. Analiz bu birimi yalnızca kullanıcı varsayımı olarak kullanır; fiziksel ölçüler doğrulanmış değildir."),
                            detay={"bagimsiz_kaynak_adedi": sonuc.bagimsiz_kaynak_adedi,
                                   "gerekli_bagimsiz_kaynak_adedi": MIN_ORNEK,
                                   "olcum_adedi": sonuc.adet},
                        ))
            if kod not in (None, 0, *DESTEKLENEN_INSUNITS):
                rapor.birim_durumu = "KULLANICI_SECIMI_BASLIK_DESTEKLENMIYOR"
                rapor.birim_guven_aciklamasi = (
                    _m("Analiz birimi kullanıcı tarafından seçildi; sıfır olmayan DXF birim başlığı desteklenmediği için "
                    "başlıkla fiziksel uyum doğrulanamadı.")
                )
                rapor.bulgular.append(Bulgu(
                    "BIRIM_BASLIK_DESTEKLENMIYOR", "UYARI",
                    _mf("DXF $INSUNITS={0} desteklenmiyor; açık kullanıcı birimi {1} ile analiz sürdürüldü, fiziksel birim doğrulanmadı.", kod, self.ayar.birim),
                ))
                geometri_bulgulari()
            else:
                if baslik_celiskili and geometri_celiskili:
                    rapor.birim_durumu = "KULLANICI_SECIMI_BASLIK_VE_GEOMETRI_CELISKILI"
                elif baslik_celiskili:
                    rapor.birim_durumu = "KULLANICI_SECIMI_BASLIK_CELISKILI"
                elif geometri_celiskili:
                    rapor.birim_durumu = "KULLANICI_SECIMI_GEOMETRI_CELISKILI"
                elif baslik:
                    rapor.birim_durumu = "KULLANICI_SECIMI_BASLIK_UYUMLU"
                else:
                    rapor.birim_durumu = "KULLANICI_SECIMI_BASLIK_BELIRSIZ"
                rapor.birim_guven_aciklamasi = (
                    _mf("Analiz birimi kullanıcı tarafından seçildi; geometrik aday {0}, DXF başlık birimi {1}. Bu kanıtlar fiziksel birimi bağımsız doğrulamaz.", geometrik_aday or 'belirsiz', baslik or 'tanınmıyor')
                )
                if baslik_celiskili:
                    rapor.bulgular.append(Bulgu(
                        "BIRIM_SECIM_BASLIK_CELISKISI", "UYARI",
                        _mf("Açık birim seçimi {0}, DXF başlığı {1}; fiziksel birim doğrulanmadı.", self.ayar.birim, baslik),
                    ))
                geometri_bulgulari()
            if kod in (None, 0, *DESTEKLENEN_INSUNITS) and baslik and geometrik_aday and baslik != geometrik_aday:
                # Preserve the existing finding as a warning in an explicitly
                # selected run; the automatic path still blocks this conflict.
                rapor.bulgular.append(Bulgu(
                    "BIRIM_BASLIK_UYUSMUYOR", "UYARI",
                    _mf("DXF başlığı {0}, geometrik aday {1}; kullanıcı seçimi bu çelişkiyi otomatik çözmez.", baslik, geometrik_aday),
                ))
            return

        sonuc = self.birim_sonucu
        rapor.birim_secim_kaynagi = "OTOMATIK_GEOMETRI"
        rapor.birim_medyan = sonuc.medyan
        rapor.birim_olcum_adedi = sonuc.adet
        rapor.birim_fiziksel_gozlem_adedi = sonuc.fiziksel_gozlem_adedi
        rapor.birim_bagimsiz_kaynak_adedi = sonuc.bagimsiz_kaynak_adedi
        rapor.birim_geometrik_adayi = sonuc.geometrik_birim_adayi or sonuc.birim
        rapor.birim_durumu = (
            "OTOMATIK_GEOMETRI_BASLIK_UYUMLU" if baslik
            else "OTOMATIK_GEOMETRI_BASLIK_YOK"
        )
        rapor.birim_guven_aciklamasi = (
            _m("Birim, doğrulanmış kesit geometrilerinin boyut aralığı sezgisiyle seçildi; "
            "fiziksel birim bağımsız ölçüyle doğrulanmış değildir.")
        )
        rapor.bulgular.extend(sonuc.bulgular)
        self._etiket_olcegi_celiskisini_bildir(rapor, sonuc.geometrik_birim_adayi or sonuc.birim)

    def _etiket_olcegi_celiskisini_bildir(self, rapor, birim):
        """Automatic unit against what the section labels say. Warning only.

        The unit gate judges sizes alone: a plan inserted at twice its size,
        or two drawings at different scales, still look like plausible
        sections. The labels written next to the shapes can contradict that;
        the user is told, nothing is changed (docs section 70).
        """
        cm = {"mm": 0.1, "cm": 1.0, "m": 100.0}.get(birim)
        if cm is None:
            return
        try:
            from pafta.etiket_olcek import etiket_olcek_onerisi
            oneri = etiket_olcek_onerisi(self.doc)
        except _KRITIK_HATALAR:
            raise
        except Exception as _hata:  # noqa: BLE001 - a hint must never break the analysis
            _yutulan_hata("kat._etiket_olcegi_celiskisini_bildir", _hata)
            return
        if oneri.durum == "ONERI" and abs(oneri.cm_per_birim - cm) > 1e-9 * cm:
            rapor.bulgular.append(Bulgu(
                "ETIKET_OLCEGI_BIRIMLE_UYUSMUYOR", "UYARI",
                _mf("Birim geometriden otomatik {0} seçildi, ancak kolon yazıları başka bir ölçek gösteriyor: {1} ({2} eşleşme). Ölçüler yazılı kesitlerle uyuşmuyor olabilir; bildiğiniz bir ölçüyle doğrulayın.", birim, oneri.olcek_metni or f"{oneri.cm_per_birim:g} cm", oneri.eslesme_adedi),
                detay=oneri.ozet(),
            ))
        elif oneri.durum == "CELISKILI" and oneri.neden == "OLCEK_DENETIMI_YAPILAMADI":
            pass  # the skipped check is reported as ADIM_HATASI_ATLANDI; no scale claim either way
        elif oneri.durum == "CELISKILI" and oneri.neden == "COKLU_OLCEK_BASLIGI":
            rapor.bulgular.append(Bulgu(
                "ETIKET_OLCEGI_BIRDEN_COK", "UYARI",
                _mf("Paftadaki bir çizim başlığı birden çok çizim ölçeği yazıyor ({0}); tek ölçek bütün paftaya uygulanamaz. Birim geometriden otomatik {1} seçildi; başka ölçekte çizilmiş bölümlerin ölçüleri yanlış okunur. Tek bir planı analiz bölgesi olarak seçin.",
                    _olcek_beyani_metni(oneri.beyan), birim),
                detay=oneri.ozet(),
            ))
        elif oneri.durum == "CELISKILI":
            rapor.bulgular.append(Bulgu(
                "ETIKET_OLCEGI_BIRDEN_COK", "UYARI",
                _mf("Kolon yazıları paftada birden çok çizim ölçeği gösteriyor. Birim geometriden otomatik {0} seçildi; başka ölçekte çizilmiş bölümlerin ölçüleri yanlış okunur. Tek bir planı analiz bölgesi olarak seçin.", birim),
                detay=oneri.ozet(),
            ))

    def _ortusme_denetimi(self, rapor, dikey_geometrileri):
        """Measure plan overlaps between the vertical-element outlines; delete nothing.

        Two solid elements cannot share plan area, so outlines that overlap deeper than the
        drawing tolerance are one element drawn more than once or outlines drawn into each
        other. Which it is cannot be read from the geometry: every candidate stays in the
        lists and the count is stated as an interval (Astra A01).
        """
        from pafta.ortusme import dusey_ortusme_raporu, ortusme_bulgulari

        sonuc = dusey_ortusme_raporu(dikey_geometrileri, float(self.ayar.tol_uc),
                                     iptal_kontrol=self._iptal_kontrol_et)
        rapor.dikey_ortusme_denetimi = sonuc
        for grup in sonuc["gruplar"]:
            for uye in grup["elemanlar"]:
                dikey_geometrileri[uye["sira"]][0]["ortusme_grubu"] = grup["no"]
        rapor.bulgular.extend(ortusme_bulgulari(sonuc))

    def _tutarlilik_denetimi(self, rapor, fiziksel_olcek_guvenli):
        from pafta.geometri import metin_wcs_noktasi
        from pafta.tutarlilik import dikey_kume_denetimi, kesit_etiketi_denetimi

        kume = dikey_kume_denetimi(rapor.dikey_elemanlar)
        rapor.dikey_kume_denetimi = kume
        if kume["kumeler"]:
            rapor.bulgular.append(Bulgu(
                "DIKEY_KUMELER_AYRIK", "UYARI",
                _mf("Düşey elemanlar {0} ayrık çizim kümesinde toplanıyor (eleman adetleri: {1}). "
                    "Sayım bütün kümeleri kapsar; tek bir kat planı bekleniyorsa bölge seçerek yeniden analiz edin.",
                    len(kume["kumeler"]), ", ".join(str(k["eleman_adedi"]) for k in kume["kumeler"])),
                konum=tuple(kume["kumeler"][0]["agirlik_merkezi"]),
                detay={"kumeler": [{k: v for k, v in item.items() if k != "handlelar"} | {
                    "ornek_handlelar": item["handlelar"][:5]} for item in kume["kumeler"]]},
            ))
        for sinif in kume["tekrar_siniflari"]:
            ilk = kume["kumeler"][sinif["kumeler"][0] - 1]
            rapor.bulgular.append(Bulgu(
                "DIKEY_KUME_DUZEN_TEKRARI", "UYARI",
                _mf("Aynı eleman düzeni {0} kümede aynı ölçekte tekrarlanıyor (kümeler: {1}; küme başına {2} eleman). "
                    "Ayrı çizilmiş kat planları, aynı planın kopyaları ya da tek yapının eş blokları olabilir. "
                    "Eleman silinmedi; bütün kümeler sayıma dahildir.",
                    len(sinif["kumeler"]), ", ".join(str(k) for k in sinif["kumeler"]), ilk["eleman_adedi"]),
                konum=tuple(ilk["agirlik_merkezi"]), detay=dict(sinif),
            ))
        # A scaled copy is reported once per pair of classes (a class: the groups that
        # repeat one another, or a single group).
        sinif_no = {k: i for i, sinif in enumerate(kume["tekrar_siniflari"]) for k in sinif["kumeler"]}
        gorulen = set()
        for iliski in kume["iliskiler"]:
            if iliski["tur"] != "OLCEKLI_KOPYA":
                continue
            anahtar = (sinif_no.get(iliski["kume_a"], -iliski["kume_a"]), sinif_no.get(iliski["kume_b"], -iliski["kume_b"]))
            if anahtar in gorulen:
                continue
            gorulen.add(anahtar)
            hedef = kume["kumeler"][iliski["kume_b"] - 1]
            rapor.bulgular.append(Bulgu(
                "DIKEY_KUME_OLCEKLI_KOPYA", "UYARI",
                _mf("Küme {0} ile küme {1} aynı eleman düzenini farklı ölçekte gösteriyor (ölçek oranı {2}): "
                    "bir plan ile büyütülmüş ya da küçültülmüş kopyası olabilir. Eleman silinmedi; "
                    "iki küme de sayıma dahildir.",
                    iliski["kume_a"], iliski["kume_b"], f"{iliski['olcek_b_bolu_a']:.4g}"),
                konum=tuple(hedef["agirlik_merkezi"]), detay=dict(iliski),
            ))
        for belirsiz in kume["esikte"]:
            rapor.bulgular.append(Bulgu(
                "DIKEY_KUME_AYRIMI_BELIRSIZ", "UYARI",
                _mf("{0} düşey elemanı öbürlerinden ayıran boşluk ayrım eşiğinin tam üstünde (boşluk {1}, eşik {2} "
                    "çizim birimi): sayısal hata payı içinde karar verilemedi. Elemanlar aynı kümede bırakıldı.",
                    belirsiz["eleman_adedi"], f"{belirsiz['bosluk']:.6g}", f"{belirsiz['esik']:.6g}"),
                konum=tuple(belirsiz["konum"]),
                handle=belirsiz["handlelar"][0] if belirsiz["handlelar"] else "",
                detay={k: v for k, v in belirsiz.items() if k != "handlelar"} | {
                    "ornek_handlelar": belirsiz["handlelar"][:5]},
            ))

        # Section labels are read from the source drawing (its handles are the
        # ones a user can look up); only model-space TEXT/MTEXT is read.
        etiketler = []
        bolge = self.analiz_bolgesi
        for metin in self.kaynak_doc.modelspace().query("TEXT MTEXT"):
            try:
                yazi = metin.plain_text() if metin.dxftype() == "MTEXT" else metin.dxf.text
                nokta = metin_wcs_noktasi(metin)
                x, y = float(nokta.x), float(nokta.y)
            except _KRITIK_HATALAR:
                raise
            except Exception:  # noqa: BLE001 - an unreadable text is not a label
                continue
            if bolge is not None and not (bolge[0] <= x <= bolge[2] and bolge[1] <= y <= bolge[3]):
                continue
            etiketler.append((x, y, yazi, metin.dxf.handle))
        cm_per_birim = None
        if fiziksel_olcek_guvenli and self.ayar.olcek_modeli is not None:
            try:
                cm_per_birim = float(self.ayar.olcek_modeli.uzunluk_hamdan_fiziksele(1.0, "cm"))
            except (ArithmeticError, TypeError, ValueError):
                cm_per_birim = None
        kesit = kesit_etiketi_denetimi(rapor.dikey_elemanlar, etiketler, cm_per_birim)
        rapor.kesit_etiketi_denetimi = kesit
        for kayit in kesit["uyusmazliklar"]:
            y_kisa, y_uzun = kayit["yazilan_olculer"]
            kisa, uzun = kayit["cizilen_olculer_ham"]
            if kayit["tur"] == "KENAR_ORANI":
                mesaj = _mf("Kesit etiketi \"{0}\" ({1}/{2}) çizilen kesitin kenar oranıyla ({3}) uyuşmuyor. "
                            "Etiket ile eleman ilişkisi yakınlığa dayanır; geometri değiştirilmedi.",
                            kayit["etiket_metni"], f"{y_kisa:g}", f"{y_uzun:g}", f"{uzun / kisa:.3g}")
            else:
                # Same shape, another size: drawn larger or smaller than the labels that agree.
                yakin = min(kayit["desteklenen_carpanlar"], key=lambda c: abs(math.log(c / kayit["carpan"])))
                mesaj = _mf("Kesit etiketi \"{0}\" ({1}/{2}) çizilen kesitle ({3}/{4} çizim birimi) aynı oranda ama "
                            "farklı büyüklükte: kesit, çizimin uyumlu etiketlerine göre {5} kat çizilmiş. Büyütülmüş "
                            "ya da küçültülmüş bir detay olabilir; etiket ile eleman ilişkisi yakınlığa dayanır, "
                            "geometri değiştirilmedi.",
                            kayit["etiket_metni"], f"{y_kisa:g}", f"{y_uzun:g}", f"{kisa:g}", f"{uzun:g}",
                            f"{yakin / kayit['carpan']:.3g}")
            rapor.bulgular.append(Bulgu("KESIT_ETIKETI_UYUSMUYOR", "UYARI", mesaj,
                                        konum=tuple(kayit["merkez"]), handle=kayit["handle"], detay=dict(kayit)))
        if kesit["bildirilmeyen_aday"]:
            kodlar = [a["aile"] for a in kesit["aileler"] if a["aday"] and not a["adlandirildi"]]
            rapor.bulgular.append(Bulgu(
                "KESIT_ETIKETI_DOGRULANAMADI", "BILGI",
                _mf("{0} kesit etiketi yanındaki elemanın kesitiyle uyuşmuyor, ancak bu kodların ({1}) tespit edilen "
                    "elemanlara ait olduğu gösterilemedi: etiketlerin ait olduğu elemanlar tespit edilmemiş olabilir. "
                    "Hiçbir eleman adlandırılmadı.",
                    kesit["bildirilmeyen_aday"], ", ".join(kodlar)),
                detay={"aileler": kesit["aileler"], "bildirilmeyen_aday": kesit["bildirilmeyen_aday"]},
            ))
        if kesit["ortak_carpan"]:
            ortak = kesit["ortak_carpan"]
            rapor.bulgular.append(Bulgu(
                "KESIT_ETIKETLERI_ORTAK_CARPAN", "UYARI",
                _mf("{0} kesit etiketi çizilen ölçülerden ortak bir çarpanla ayrılıyor (etiket cm / çizim birimi = {1}; "
                    "seçili birime göre beklenen {2}). Birim ya da ölçek seçimi ya da etiketler hatalı olabilir.",
                    ortak["etiket_adedi"], f"{ortak['carpan']:.4g}", f"{ortak['beklenen_carpan']:.4g}"),
                detay=dict(ortak),
            ))

    def _fiziksel_on_kontrol_durumunu_ayarla(self, rapor):
        """Keep geometry analysis available while gating physical prescreens on unit evidence."""
        if self.analiz_bolgesi is None and not self.kapsam_onayli:
            reason = (
                _mf("Analiz kapsamı doğrulanmadı: bölge seçilmedi ve dosyanın tek bir kat planı olduğu "
                "beyan edilmedi. Karma paftada (plan, kesit, detay, mimari çizim) eleman bağlamı "
                "bilinmediğinden fiziksel ölçüler ve {0} ön taraması üretilmedi. Bir analiz bölgesi "
                "seçin veya dosya tek plansa kapsam_onayli=True / CLI --tek-plan kullanın.", self.yonetmelik.gorunen_ad())
            )
            rapor.fiziksel_on_kontrol_durumu = "DEGERLENDIRILEMEDI"
            rapor.fiziksel_on_kontrol_gerekcesi = reason
            rapor.fiziksel_olcu_guveni = "DEGERLENDIRILEMEDI"
            rapor.fiziksel_olcu_guveni_gerekcesi = reason
            rapor.bulgular.append(Bulgu(
                "KAPSAM_DOGRULANMADI", "UYARI", reason,
                detay={"fiziksel_on_kontrol": "DEGERLENDIRILEMEDI", "geometrik_analiz": "SURDURULDU",
                       "eleman_sayilari_anlami": _m("Tüm dosyadaki geometrik adaylar; kat/plan ayrımı yapılmadı")},
            ))
            return False
        if self.bolge_kaynagi == "TEK_PLAN_BEYANI_TUM_CIZIM":
            kapsam = self._statik_kalip_plani_degil_kaniti()
            if kapsam is not None:
                reason = _m("Structural CAD Analyzer yalnızca statik kalıp planlarının geometrik kontrolü için geliştirilmiştir. Lütfen mimari projeleri, donatı açılımlarını veya uygulama detaylarını yüklemeyiniz.")
                rapor.fiziksel_on_kontrol_durumu = "DEGERLENDIRILEMEDI"
                rapor.fiziksel_on_kontrol_gerekcesi = reason
                rapor.fiziksel_olcu_guveni = "DEGERLENDIRILEMEDI"
                rapor.fiziksel_olcu_guveni_gerekcesi = reason
                rapor.bulgular.append(Bulgu(
                    "KAPSAM_STATIK_KALIP_PLANI_DEGIL", "UYARI", reason,
                    detay={**kapsam, "fiziksel_on_kontrol": "DEGERLENDIRILEMEDI",
                           "istenen": _m("Statik kalıp planı bölgesini analiz bölgesi olarak seçin")},
                ))
                return False
        codes = {finding.kod for finding in rapor.bulgular}
        conflict_codes = {
            "BIRIM_SECIM_BASLIK_CELISKISI",
            "BIRIM_SECIM_GEO_CELISKISI",
            "BIRIM_SECIM_GEO_KANITI_CELISKILI",
            "BIRIM_BASLIK_UYUSMUYOR",
            "BIRIM_KALIBRASYON_METADATA_CELISKISI",
            "BIRIM_BASLIK_DESTEKLENMIYOR",
            "BOLGE_DIMENSION_OLCEK_CELISKISI",
            # The section labels state another scale than the automatic unit
            # (CD-07 E4). Nothing is rescaled from the labels; the physical
            # prescreen just stays closed while the contradiction is open.
            "ETIKET_OLCEGI_BIRIMLE_UYUSMUYOR",
        }
        conflict = bool(codes & conflict_codes)
        evidence_insufficient = "BIRIM_KANITI_YETERSIZ" in codes
        # Turkish structural sheets very often carry an mm header with cm
        # geometry. When the user explicitly chose the unit and the strict
        # geometric hypothesis (>= 5 independent samples, all in one unit
        # range) names the same unit, the header is the only dissent; the
        # prescreen runs as a conditional prescreen and the header conflict
        # stays reported. Decided with the project owner (civil engineer).
        # An unsupported header (inch from AutoCAD's imperial template, 96 of
        # 128 real files) is the same kind of header-only dissent.
        header_only = {"BIRIM_SECIM_BASLIK_CELISKISI", "BIRIM_BASLIK_UYUSMUYOR",
                       "BIRIM_BASLIK_DESTEKLENMIYOR"}
        user_and_geometry_agree = (
            bool(self.birim_zorla)
            and self.kalibrasyon_sonucu is None
            and getattr(self.birim_sonucu, "geometrik_birim_adayi", None) == self.ayar.birim
        )
        if conflict and user_and_geometry_agree and (codes & conflict_codes) <= header_only:
            conflict = False
            rapor.bulgular.append(Bulgu(
                "BIRIM_BASLIK_SECIM_VE_GEOMETRIYLE_ASILDI", "UYARI",
                _mf("DXF başlığı {0}, ancak açık kullanıcı seçimi ve en az {1} bağımsız geometri örneği {2} biriminde uyuşuyor. Fiziksel ön kontrol koşullu ön tarama olarak yapıldı; başlık çelişkisi çözülmüş değil, gözden geçirilmeli.", INSUNITS_ADLARI.get(_insunits_kodu(self.doc)), self.birim_sonucu.bagimsiz_kaynak_adedi, self.ayar.birim),
                detay={"baslik_birimi": INSUNITS_ADLARI.get(_insunits_kodu(self.doc)),
                       "kullanici_birimi": self.ayar.birim,
                       "geometrik_birim_adayi": self.birim_sonucu.geometrik_birim_adayi,
                       "bagimsiz_geometri_ornegi": self.birim_sonucu.bagimsiz_kaynak_adedi},
            ))
        calibration_unverified = (
            self.kalibrasyon_sonucu is not None
            and not self.kalibrasyon_sonucu.fiziksel_dogrulama_beyanli
        )
        if conflict or calibration_unverified or evidence_insufficient:
            reason = (
                _m("Birim veya kalibrasyon kanıtı seçilen fiziksel ölçekle çelişiyor. "
                "Ham geometri analizi sürdü; fiziksel eşikler ve ölçeğe bağlı eşleştirme toleransları doğrulanmış kabul edilemez.")
                if conflict else
                _m("Açık kullanıcı birimini destekleyen yeterli ölçek kanıtı yok. "
                "Geometrik analiz kullanıcı varsayımıyla sürdü; fiziksel ölçü ve ön kontrol değerlendirilmedi.")
                if evidence_insufficient else
                _m("Kalibrasyon sayısal olarak tutarlı olsa bile referansların tümü birden fazla bağımsız fiziksel kaynakla kullanıcı tarafından doğrulanmış olarak işaretlenmedi; fiziksel ön kontrol yapılmadı.")
            )
            rapor.fiziksel_on_kontrol_durumu = "DEGERLENDIRILEMEDI"
            rapor.fiziksel_on_kontrol_gerekcesi = reason
            rapor.fiziksel_olcu_guveni = "DEGERLENDIRILEMEDI"
            rapor.fiziksel_olcu_guveni_gerekcesi = reason
            rapor.geometrik_tolerans_birim_uyarisi = (
                _m("Geometrik eşleştirme toleransları seçilen ölçek varsayımından türetilmiştir; "
                "birim çelişkisinde ham koordinatlardaki toleranslar fiziksel olarak güvenilir değildir.")
            )
            rapor.bulgular.append(Bulgu(
                "FIZIKSEL_OLCEK_DOGRULANAMADI", "UYARI", reason,
                detay={"fiziksel_on_kontrol": "DEGERLENDIRILEMEDI",
                       "geometrik_analiz": "SURDURULDU",
                       "geometrik_toleranslar_fiziksel_guvenilir": False,
                       "kalibrasyon_fiziksel_dogrulama_beyanli": bool(
                           self.kalibrasyon_sonucu and self.kalibrasyon_sonucu.fiziksel_dogrulama_beyanli
                       )},
            ))
            return False
        rapor.fiziksel_on_kontrol_durumu = "KOSULLU_ON_TARAMA"
        rapor.fiziksel_on_kontrol_gerekcesi = (
            _m("Ölçek çelişkisi saptanmadı; boyut bulguları koşullu ön taramadır, "
            "fiziksel eleman sınıfı veya yönetmelik uygunluğu doğrulamaz.")
        )
        rapor.fiziksel_olcu_guveni = "KOSULLU_OLCEK_HIPOTEZI"
        rapor.fiziksel_olcu_guveni_gerekcesi = (
            _m("Fiziksel değerler seçili ölçek varsayımına çevrilmiştir; bu analiz tek başına bağımsız birim doğrulaması değildir.")
        )
        return True

    def _cizim_ici_olculeri_ekle(self, rapor):
        """Report owner-reviewed project dimensions without opening prescreens."""
        calibrated = bool(self.kalibrasyon_sonucu
                          and self.kalibrasyon_sonucu.proje_olcusu_dogrulandi)
        scale = self.ayar.olcek_modeli
        for item in rapor.dikey_elemanlar:
            item["cizim_ici_olculer"] = None
            if (calibrated and item.get("olcu_guveni") == "KESIN"
                    and all(isinstance(item.get(k), (int, float))
                            and math.isfinite(item[k]) and item[k] > 0
                            for k in ("kisa_kenar", "uzun_kenar"))):
                item["cizim_ici_olculer"] = {
                    "kisa_kenar": scale.uzunluk_hamdan_fiziksele(item["kisa_kenar"]),
                    "uzun_kenar": scale.uzunluk_hamdan_fiziksele(item["uzun_kenar"]),
                    "birim": self.ayar.birim,
                    "guven": "PROJE_OLCUSUYLE_KALIBRE_EDILDI",
                    "bagimsiz_fiziksel_dogrulama": False,
                }
        for item in rapor.kiris_adaylari:
            item["cizim_ici_olculer"] = None
            # Only the boundary spacing is measured, never section depth
            # inferred from a source label or an uncertain line pair.
            width = item.get("kanitlar", {}).get("kesit_notu", {}).get("geometrik_genislik_ham")
            if (calibrated and item.get("guven") == "GEOMETRIK"
                    and isinstance(width, (int, float))
                    and math.isfinite(width) and width > 0):
                item["cizim_ici_olculer"] = {
                    "sinirlar_arasi_mesafe": scale.uzunluk_hamdan_fiziksele(width),
                    "birim": self.ayar.birim,
                    "guven": "PROJE_OLCUSUYLE_KALIBRE_EDILDI",
                    "bagimsiz_fiziksel_dogrulama": False,
                }

    def _bolge_cikis_kontrol(self, cikis):
        # The source drawing is never written. Compare files, not path text:
        # on case-insensitive file systems (macOS, Windows) "K.DXF" is "k.dxf",
        # and a symbolic or hard link is the same file too.
        try:
            ayni = Path(cikis).exists() and os.path.samefile(cikis, self.dosya_yolu)
        except OSError:
            ayni = False
        if not (ayni or Path(cikis).resolve() == self.dosya_yolu.resolve()):
            return
        if self.analiz_bolgesi is not None:
            raise ValueError(_m("Bölge analizi için kaynak dosyadan farklı bir çıktı yolu gerekli"))
        if self.tasiyici_duzlestirildi:
            raise ValueError(
                _m("Taşıyıcı blok düzleştirilerek analiz edildi; çıktı kaynak dosyanın blok yapısını "
                "korumaz. Kaynak dosyadan farklı bir çıktı yolu verin.")
            )
        raise ValueError(_m("Çıktı kaynak dosyanın kendisi; kaynak çizim hiçbir zaman değiştirilmez. Farklı bir çıktı yolu verin."))

    @property
    def rapor(self) -> AnalizRaporu | None:
        return self.son_rapor

    def _katman_tani(self):
        """Layer detection under the sheet's code profile (EU wall names are profile-gated)."""
        with yonetmelik.etkin(self.yonetmelik):
            return katman_tani(self.doc, self.secimler)

    @yutulan_hatalari_toplayan
    def temizle(self, cikis_yolu: str | Path | None = None, gorsel_hata: bool = False) -> AnalizRaporu:
        with yonetmelik.etkin(self.yonetmelik), analiz_baglami(self._onbellek_deposu()):
            rapor = self._temizle(cikis_yolu=cikis_yolu, gorsel_hata=gorsel_hata)
        self._yutulan_hata_bulgusu(rapor)
        return rapor

    def _yutulan_hata_bulgusu(self, rapor) -> None:
        """Make skipped optional steps visible in the report (never silent)."""
        hatalar = list(getattr(self, "_yutulan_hatalar", ()))
        if not hatalar or rapor is None:
            return
        rapor.bulgular = [b for b in rapor.bulgular if b.kod != "ADIM_HATASI_ATLANDI"]
        rapor.bulgular.append(Bulgu(
            HataKodu.ADIM_HATASI_ATLANDI, "UYARI",
            detay={"adimlar": [{"adim": adim, "hata_turu": tur} for adim, tur in hatalar]},
        ))

    def _temizle(self, cikis_yolu: str | Path | None = None, gorsel_hata: bool = False) -> AnalizRaporu:
        self._iptal_kontrol_et()
        self._kaynak_metin_tablosunu_ac()
        cikis = self._cikis_yolu(cikis_yolu)
        self._bolge_cikis_kontrol(cikis)
        rapor = AnalizRaporu(
            dosya_adi=str(self.dosya_yolu),
            cikis_dosyasi=str(cikis),
            birim=self.ayar.birim,
            katmanlar=self.katman_sonucu.katmanlar,
            yonetmelik_profili=self.yonetmelik.kod,
        )

        self._bolge_rapora_ekle(rapor)
        self._dwg_rapora_ekle(rapor)
        rapor.bulgular.extend(self.katman_sonucu.bulgular)
        self._birim_rapora_ekle(rapor)
        self._gorunmez_bulgusu(rapor)
        self._ekstruzyon_bulgusu(rapor)
        fiziksel_olcek_guvenli = self._fiziksel_on_kontrol_durumunu_ayarla(rapor)

        # Blok ölçek / dönüş açısı kontrolleri
        blok_sonuc = blok_tani(self.doc)
        for b in blok_sonuc.bulgular:
            if b.kod != "BLOK_SIFIR_OLCEK":
                rapor.bulgular.append(b)

        # No column/beam layer by name or choice: the geometry names them
        # (pafta/katman_geometri.py). Labels are not needed for this.
        if (not self.katman_sonucu.katmanlar.get("KOLON") and "KOLON" not in self.secimler
                and getattr(self.ayar, "olcek_modeli", None) and not getattr(self, "_katman_geometri_denendi", False)):
            self._katman_geometri_denendi = True
            from pafta.katman_geometri import kiris_katmani_geometriden, kolon_katmani_geometriden
            taninan = [k for rol, ks in self.katman_sonucu.katmanlar.items() if rol != "KOLON" for k in ks]
            # The axis layer (by name or read from the axis balloons) is never a column or beam layer.
            aks_adlari = list(self.aks_katmanlari)
            kolon_oyu = kolon_katmani_geometriden(self.doc, self.msp, self.ayar, haric=taninan,
                                                  iptal_kontrol=self.iptal_kontrol, aks_katmanlari=aks_adlari)
            if kolon_oyu is not None:
                self.kolon_katmanlari = list(kolon_oyu[0])
                self.katman_sonucu.katmanlar["KOLON"] = list(kolon_oyu[0])
                rapor.bulgular[:] = [f for f in rapor.bulgular if f.kod != "KOLON_KATMANI_BULUNAMADI"]
                rapor.bulgular.append(Bulgu(
                    "KOLON_KATMANI_GEOMETRIDEN", "BILGI",
                    _mf("Kolon katmanı adıyla bulunamadı; kesit ölçüsündeki kapalı konturların çoğu {0} katmanında ({1}/{2}). Bu katman kolon katmanı olarak okundu; etiket kullanılmadı.",
                        ", ".join(kolon_oyu[0]), kolon_oyu[1], kolon_oyu[2])))
                if not self.katman_sonucu.katmanlar.get("KIRIS") and "KIRIS" not in self.secimler:
                    kiris_oyu = kiris_katmani_geometriden(
                        self.msp, kolon_oyu[3], self.ayar,
                        haric=taninan + aks_adlari + list(kolon_oyu[0]))
                    if kiris_oyu is not None:
                        self.kiris_katmanlari = list(kiris_oyu[0])
                        self.katman_sonucu.katmanlar["KIRIS"] = list(kiris_oyu[0])
                        rapor.bulgular[:] = [f for f in rapor.bulgular if f.kod != "KIRIS_KATMANI_BULUNAMADI"]
                        rapor.bulgular.append(Bulgu(
                            "KIRIS_KATMANI_GEOMETRIDEN", "BILGI",
                            _mf("Kiriş katmanı adıyla bulunamadı; kolonlara dayanan çizgilerin çoğu {0} katmanında ({1}/{2}). Bu katman kiriş katmanı olarak okundu; etiket kullanılmadı.",
                                ", ".join(kiris_oyu[0]), kiris_oyu[1], kiris_oyu[2])))

        # 1. Kolonları işle
        self._ilerle("kolon")
        from pafta.kolon import kiris_dayanakli_daireler
        ek_daireler = kiris_dayanakli_daireler(self.msp, self.kolon_katmanlari, self.kiris_katmanlari, self.ayar)
        # Read layer/handle now: kolonlari_isle(duzelt=True) may delete a
        # duplicate circle, after which ezdxf has destroyed its attributes.
        ek_daire_katman = sorted({c.dxf.layer for c in ek_daireler})
        ek_daire_handle = [c.dxf.handle for c in ek_daireler][:50]
        kolon_sonuc = kolonlari_isle(
            self.doc, self.msp, self.kolon_katmanlari, self.ayar, duzelt=True,
            kaynak_doc=self.kaynak_doc,
            iptal_kontrol=self.iptal_kontrol,
            # Columns and walls are checked together once the vertical elements are known.
            ortusme_denetimi=False,
            ek_daireler=ek_daireler,
        )
        if ek_daireler:
            rapor.bulgular.append(Bulgu(
                "KOLON_KIRIS_DAYANAKLI_DAIRE", "BILGI",
                _mf("Kolon katmanı dışında, kolon boyutunda ve bir kiriş çiftinin bittiği {0} daire yuvarlak kolon adayı olarak okundu (katman: {1}). Katman adı ve etiket kullanılmadı.",
                    len(ek_daireler), ", ".join(ek_daire_katman)),
                detay={"handle": ek_daire_handle}))
        rapor.kolon_sayisi = len(kolon_sonuc.merkezler)
        rapor.poly_kolon_sayisi = sum(1 for k in kolon_sonuc.kolonlar if k.tur in ("POLYLINE", "CIRCLE", "LINE_LOOP"))
        rapor.blok_kolon_sayisi = sum(1 for k in kolon_sonuc.kolonlar if k.tur == "INSERT")
        rapor.kolon_hatch_adayi_sayisi = sum(1 for k in kolon_sonuc.kolonlar if k.tur == "HATCH")
        rapor.acik_kolon_kapatilan = kolon_sonuc.acik_kapatilan
        rapor.cakisik_kolon_silinen = kolon_sonuc.cakisik_kolon_sayisi
        rapor.gecersiz_kolon_silinen = kolon_sonuc.gecersiz_sayisi
        rapor.cakisik_blok_sayisi = kolon_sonuc.cakisik_blok_sayisi
        rapor.sifir_olcek_blok_sayisi = kolon_sonuc.sifir_olcek_sayisi
        rapor.bulgular.extend(kolon_sonuc.bulgular)
        self._kiris_katmani_iki_kanittan(rapor, kolon_sonuc)
        self._iptal_kontrol_et()

        # 2a. Wall tags before beams. No wall layer by name or choice: the
        # author's wall tags name it (PB33 (30/260) beside a 30 cm face pair
        # 260 cm long; §39). When the tags vote for a beam layer instead, the
        # walls share the beam layer: each tag's face pair is a wall strip, not
        # a beam (2026-12-14 audit: G01 PD01-PD24 and G02 PB60-PB87 on BEAM4).
        perde_oneri = None
        ortak_perde_seritleri = []
        perde_kolon_katmaninda = False
        if "PERDE" not in self.secimler and getattr(self.ayar, "olcek_modeli", None):
            from pafta.perde_etiket import etiketli_perde_seritleri, perde_katmani_onerisi
            cm_per_birim = 1.0 / self.ayar.olcek_modeli.ham_birim_per_cm
            if not self.perde_katmanlari:
                perde_oneri = perde_katmani_onerisi(
                    self.doc, cm_per_birim,
                    haric=list(self.kolon_katmanlari) + list(self.kiris_katmanlari))
            # A wall layer found by name (P018: "WALL") does not rule out tagged
            # walls drawn on the beam layer.
            if (perde_oneri is None or perde_oneri.durum != "ONERI") and self.kiris_katmanlari:
                ortak_oneri = perde_katmani_onerisi(self.doc, cm_per_birim, haric=list(self.kolon_katmanlari))
                kiris_adlari = {str(k).casefold() for k in self.kiris_katmanlari}
                if ortak_oneri.durum == "ONERI" and str(ortak_oneri.katman).casefold() in kiris_adlari:
                    ortak_perde_seritleri = etiketli_perde_seritleri(self.doc, cm_per_birim, [ortak_oneri.katman])
                    rapor.perde_ortak_kiris_katmani = {**ortak_oneri.ozet(), "serit_adedi": len(ortak_perde_seritleri)}
            # Tagged walls drawn as open face pairs on the column layer (P039:
            # "PB53 (25/255)" beside two COLUMN lines): the column stage reads
            # closed outlines only, so these walls were missing altogether.
            # Same vote, same pairing; a strip inside a measured outline is
            # dropped below.
            if (not ortak_perde_seritleri and (perde_oneri is None or perde_oneri.durum != "ONERI")
                    and self.kolon_katmanlari):
                tum_oneri = perde_katmani_onerisi(self.doc, cm_per_birim, haric=[])
                kolon_adlari = {str(k).casefold() for k in self.kolon_katmanlari}
                if tum_oneri.durum == "ONERI" and str(tum_oneri.katman).casefold() in kolon_adlari:
                    ortak_perde_seritleri = etiketli_perde_seritleri(self.doc, cm_per_birim, [tum_oneri.katman])
                    perde_kolon_katmaninda = True
                    rapor.perde_ortak_kiris_katmani = {**tum_oneri.ozet(), "serit_adedi": len(ortak_perde_seritleri),
                                                       "katman_rolu": "KOLON"}

        # Open face pairs on the column layer are walls by their geometry
        # alone (pafta/perde_serit.py); a tag, when read, only names them.
        etiketsiz_perde_seritleri = []
        if ("PERDE" not in self.secimler and getattr(self.ayar, "olcek_modeli", None)
                and self.kolon_katmanlari and (not ortak_perde_seritleri or perde_kolon_katmaninda)):
            from pafta.perde_serit import acik_perde_seritleri
            etiketli_ciftler = {tuple(sorted(s.handles)) for s in ortak_perde_seritleri}
            etiketsiz_perde_seritleri = [
                s for s in acik_perde_seritleri(
                    self.doc, 1.0 / self.ayar.olcek_modeli.ham_birim_per_cm, self.kolon_katmanlari,
                    [tasiyici_sekli(k) for k in kolon_sonuc.kolonlar if getattr(k, "kutu", None)])
                if tuple(sorted(s.handles)) not in etiketli_ciftler]
            if etiketsiz_perde_seritleri:
                rapor.bulgular.append(Bulgu(
                    "PERDE_KOLON_KATMANINDA_CIZGI_CIFTI", "BILGI",
                    _mf("Kolon katmanında ({0}) perde oranında {1} açık çizgi çifti bulundu; etiket okunmadan, yalnız geometriyle perde adayı sayıldı",
                        etiketsiz_perde_seritleri[0].katman, len(etiketsiz_perde_seritleri))))

        # Walls on a beam-role layer drawn with the column pen (pafta/perde_serit.py:
        # kesit_kalemli_kiris_katmanlari). Only the geometric wall rule decides
        # which face pairs of that layer are walls; the pen only says that the
        # layer holds cut elements, not beams.
        kalem_perde_seritleri = []
        if ("PERDE" not in self.secimler and getattr(self.ayar, "olcek_modeli", None)
                and len(self.kiris_katmanlari) >= 2):
            from pafta.perde_serit import acik_perde_seritleri, kesit_kalemli_kiris_katmanlari
            kolon_kat = sorted({k.katman for k in kolon_sonuc.kolonlar if getattr(k, "katman", "")})
            kalemli = kesit_kalemli_kiris_katmanlari(self.doc, self.kiris_katmanlari, kolon_kat)
            if kalemli:
                bilinen = {tuple(sorted(s.handles)) for s in ortak_perde_seritleri}
                kalem_perde_seritleri = [
                    s for s in acik_perde_seritleri(
                        self.doc, 1.0 / self.ayar.olcek_modeli.ham_birim_per_cm, kalemli,
                        [tasiyici_sekli(k) for k in kolon_sonuc.kolonlar if getattr(k, "kutu", None)])
                    if tuple(sorted(s.handles)) not in bilinen]

        # 2. Kirişleri işle
        self._ilerle("kiris")
        kiris_sonuc = kirisleri_isle(
            self.doc,
            self.msp,
            self.kiris_katmanlari,
            kolon_sonuc.merkezler,
            self.ayar,
            duzelt=True,
            eksen_uret=True,
            perde_katmanlari=self.perde_katmanlari,
            kaynak_doc=self.kaynak_doc,
            analiz_bolgesi=self.analiz_bolgesi,
            iptal_kontrol=self.iptal_kontrol,
            tasiyici_geometrileri=kolon_sonuc.kolonlar,
            aks_katmanlari=self.aks_katmanlari,
            tasiyici_handle_eslemesi=getattr(self.doc, "_bolge_kaynak_handle", {}),
        )
        if ortak_perde_seritleri:
            ayrilan = _kirisleri_perde_seritlerinden_ayir(kiris_sonuc, ortak_perde_seritleri, self.ayar.tol_uc)
            if perde_kolon_katmaninda:
                rapor.bulgular.append(Bulgu(
                    "PERDE_KOLON_KATMANINDA_ETIKETLI", "BILGI",
                    _mf("Perde etiketleri kolon katmanındaki çizgi çiftlerini gösteriyor ({0}): {1} etiketli çift perde adayı sayıldı",
                        ortak_perde_seritleri[0].katman, len(ortak_perde_seritleri))))
            else:
                rapor.bulgular.append(Bulgu(
                    "PERDE_KIRIS_KATMANINDA_ETIKETLI", "BILGI",
                    _mf("Perde etiketleri kiriş katmanındaki çizgi çiftlerini gösteriyor ({0}): {1} etiketli çift perde adayı sayıldı, bu çiftlerden çıkan {2} kiriş adayı kiriş listesinden ayrıldı",
                        ortak_perde_seritleri[0].katman, len(ortak_perde_seritleri), ayrilan)))
        if kalem_perde_seritleri:
            ayrilan = _kirisleri_perde_seritlerinden_ayir(kiris_sonuc, kalem_perde_seritleri, self.ayar.tol_uc)
            rapor.bulgular.append(Bulgu(
                "PERDE_KIRIS_KATMANINDA_KESIT_KALEMI", "BILGI",
                _mf("Kiriş katmanı {0} kolon konturlarıyla aynı kalemle (renk ve çizgi kalınlığı) çizilmiş, öbür kiriş katmanı daha ince: bu katmanda perde oranındaki {1} çizgi çifti etiket okunmadan perde adayı sayıldı, bunlardan çıkan {2} kiriş adayı kiriş listesinden ayrıldı",
                    kalem_perde_seritleri[0].katman, len(kalem_perde_seritleri), ayrilan)))
        self._perde_bicimli_denetimi = None
        if getattr(self.ayar, "olcek_modeli", None) and self.kiris_katmanlari and "KIRIS" not in self.secimler:
            from pafta.perde_serit import acik_perde_seritleri
            bilinen = {tuple(sorted(s.handles)) for s in ortak_perde_seritleri + kalem_perde_seritleri}
            perde_bicimli = [
                s for s in acik_perde_seritleri(
                    self.doc, 1.0 / self.ayar.olcek_modeli.ham_birim_per_cm, self.kiris_katmanlari,
                    [tasiyici_sekli(k) for k in kolon_sonuc.kolonlar if getattr(k, "kutu", None)], oran_sarti=False)
                if tuple(sorted(s.handles)) not in bilinen]
            kolon_kalemleri = _kolon_kalemleri(self.doc, kolon_sonuc.kolonlar)
            n_belirsiz = _perde_bicimli_kirisleri_belirsizlestir(
                self.doc, kiris_sonuc, perde_bicimli, kolon_kalemleri)
            # The same test is asked again of candidates the network accepts later
            # (_iki_ucu_dayanan_ag_kirisleri): they were uncertain here and skipped it.
            self._perde_bicimli_denetimi = ([(set(s.handles), s) for s in perde_bicimli], kolon_kalemleri)
            if n_belirsiz:
                rapor.bulgular.append(Bulgu(
                    "KIRIS_PERDE_AYIRT_EDILEMEDI", "UYARI",
                    _mf("{0} kiriş adayı kesilmiş düşey eleman biçiminde (kolona dayanan, perde kalınlığında iki paralel yüz) ve kirişi düşey elemandan ayıran kanıt yok: güvenilir kiriş listesinden belirsize alındı, iki yorum da raporda",
                        n_belirsiz)))
        rapor.kiris_sayisi = len(kiris_sonuc.nihai_kirisler)
        rapor.guvenilir_kiris_sayisi = len(kiris_sonuc.guvenilir_adaylar)
        rapor.belirsiz_kiris_sayisi = len(kiris_sonuc.belirsiz_adaylar)
        rapor.kiris_adaylari = kiris_sonuc.guvenilir_adaylar + kiris_sonuc.belirsiz_adaylar
        _kiris_yerlesimlerini_ekle(rapor.kiris_adaylari, getattr(self.doc, "_bolge_kaynak_insert", {}))
        rapor.kiris_sembolleri = kiris_sonuc.aks_sembolleri
        rapor.kiris_kanit_ozeti = {
            "geometrik_cift_adedi": sum(a.get("kanitlar", {}).get("geometri", {}).get("durum") == "GEOMETRIK_CIFT" for a in rapor.kiris_adaylari),
            "ana_plan_geometrik_kiris_adayi_adedi": sum(
                a.get("kanitlar", {}).get("geometri", {}).get("durum") == "GEOMETRIK_CIFT"
                and a.get("ana_plan_kirisi_adayi") is not False
                for a in rapor.kiris_adaylari
            ),
            "kesit_detay_geometrik_cift_adedi": sum(
                a.get("kanitlar", {}).get("geometri", {}).get("durum") == "GEOMETRIK_CIFT"
                and a.get("baglamsal_sinif") == "KESIT_BAGLAMI_ADAYI_ANA_PLAN_KIRISI_DEGIL"
                for a in rapor.kiris_adaylari
            ),
            "merdiven_baglamli_geometrik_cift_adedi": sum(
                a.get("kanitlar", {}).get("geometri", {}).get("durum") == "GEOMETRIK_CIFT"
                and a.get("baglamsal_sinif") == "MERDIVEN_ILISKILI_BELIRSIZ"
                for a in rapor.kiris_adaylari
            ),
            "kaynakta_eslesen_etiket_adedi": sum(a.get("kanitlar", {}).get("kaynak_etiket", {}).get("durum") == "KAYNAKTA_ESLESTI" for a in rapor.kiris_adaylari),
            "etiket_belirsiz_adedi": sum(a.get("kanitlar", {}).get("kaynak_etiket", {}).get("durum") != "KAYNAKTA_ESLESTI" for a in rapor.kiris_adaylari),
            "uc_destegi_belirsiz_adedi": sum(a.get("kanitlar", {}).get("uc_destegi", {}).get("durum") == "BELIRSIZ" for a in rapor.kiris_adaylari),
            "fiziksel_kiris_dogrulanan_adedi": 0,
            "aciklama": _m("Geometri eşleşmesi aday kanıtıdır; KZ etiketi kaynak pafta ilişkisi, uç desteği ise fiziksel mesnet doğrulaması değildir."),
        }
        rapor.cift_cizgi_eksen_sayisi = len(kiris_sonuc.eksenler)
        rapor.tek_cizgi_sayisi = len(kiris_sonuc.tek_cizgiler)
        rapor.uc_yakalanan_kiris = kiris_sonuc.yakalanan_uc_sayisi
        rapor.cakisik_kiris_silinen = kiris_sonuc.cakisik_silinen_sayisi
        rapor.sifir_boy_kiris_silinen = kiris_sonuc.sifir_boy_silinen_sayisi
        rapor.kolon_disi_uc_sayisi = kiris_sonuc.kolon_disi_uc_sayisi
        rapor.bulgular.extend(kiris_sonuc.bulgular)

        # 2b. Perde duvarları işle
        self._ilerle("perde")
        # No wall layer by name or choice: let the author's wall tags name it
        # (PB33 (30/260) beside a 30 cm face pair 260 cm long; §39).
        if perde_oneri is not None:
            rapor.perde_katmani_onerisi = perde_oneri.ozet()
            if perde_oneri.durum == "ONERI":
                self.perde_katmanlari = [perde_oneri.katman]
                rapor.bulgular.append(Bulgu(
                    "PERDE_KATMANI_ETIKETLERDEN", "BILGI",
                    _mf("Perde katmanı perde etiketlerinden seçildi: {0} ({1}/{2} etiket, etiketin iki ölçüsü çizgi çiftiyle eşleşti)",
                        perde_oneri.katman, perde_oneri.oy, perde_oneri.etiket_adedi)))
        perde_sonuc = perdeleri_isle(
            self.doc, self.msp, self.perde_katmanlari, self.ayar, duzelt=True,
            ortak_katmanlar=self.kolon_katmanlari,
            fiziksel_on_kontrol_guvenli=fiziksel_olcek_guvenli,
            fiziksel_on_kontrol_gerekcesi=rapor.fiziksel_on_kontrol_gerekcesi,
            iptal_kontrol=self.iptal_kontrol,
        )
        if ortak_perde_seritleri or etiketsiz_perde_seritleri or kalem_perde_seritleri:
            # A strip whose centre already lies in a measured column/wall outline is that element.
            mevcut = [k.kutu for k in kolon_sonuc.kolonlar if getattr(k, "kutu", None)]
            mevcut += [w.kutu for w in perde_sonuc.perdeler if w.geometri_dogrulandi and w.kutu]
            perde_sonuc.perdeler.extend(
                w for w in (_etiketli_seritten_perdeler(ortak_perde_seritleri + etiketsiz_perde_seritleri, doc=self.doc)
                            + _etiketli_seritten_perdeler(kalem_perde_seritleri, kalem=True, doc=self.doc))
                if not any(k[0] <= w.merkez[0] <= k[2] and k[1] <= w.merkez[1] <= k[3] for k in mevcut))
        # No wall source at all (no wall layer by name or choice, no tagged or
        # label-free strip on a column/beam layer): face pairs at wall
        # thickness and ratio on layers with no role in their name are listed
        # as undecided candidates, PERDE or MIMARI_DUVAR. They are not walls,
        # are not counted and never enter the vertical-element list.
        rapor.perde_geometrik_belirsiz_adaylari = []
        # A wall layer known by name but empty here counts as no wall source.
        if ("PERDE" not in self.secimler
                and getattr(self.ayar, "olcek_modeli", None)
                and not (ortak_perde_seritleri or etiketsiz_perde_seritleri or kalem_perde_seritleri)
                and not any(w.geometri_dogrulandi for w in perde_sonuc.perdeler)):
            from pafta.katman_geometri import perde_adaylari_geometriden
            cmpb = 1.0 / self.ayar.olcek_modeli.ham_birim_per_cm
            mevcut = [k.kutu for k in kolon_sonuc.kolonlar if getattr(k, "kutu", None)]
            rolu = [k for ks in self.katman_sonucu.katmanlar.values() for k in ks]
            haric = rolu + list(self.kolon_katmanlari) + list(self.kiris_katmanlari)
            seritler, konturlar = perde_adaylari_geometriden(
                self.doc, self.msp, self.ayar, cmpb,
                [tasiyici_sekli(k) for k in kolon_sonuc.kolonlar if getattr(k, "kutu", None)],
                haric=haric, aks_katmanlari=list(self.aks_katmanlari), iptal_kontrol=self.iptal_kontrol)

            def _icinde(x, y):
                return any(k[0] <= x <= k[2] and k[1] <= y <= k[3] for k in mevcut)
            plan_kutulari, diger_kutulari = self._plan_bolgesi_kutulari()

            def _plan_disinda(x, y):
                # A wall stands in a floor plan: a strip inside a region titled as a section,
                # elevation or detail, or outside every found floor-plan region, is not a candidate.
                def ic(kutular):
                    return any(k[0] <= x <= k[2] and k[1] <= y <= k[3] for k in kutular)
                if ic(plan_kutulari):
                    return False
                return bool(plan_kutulari) or ic(diger_kutulari)
            kaynak_h = getattr(self.doc, "_bolge_kaynak_handle", {}) or {}
            gerekce = _m("Perde katmanı bilinmiyor: rolü adından anlaşılmayan bir katmanda perde kalınlığında ve perde oranında bir geometri var ve bir taşıyıcı çizgiye ya da düşey elemana dayanıyor. Mimari duvar da aynı geometriyi verir; perde sayılmadı, insan denetimi gerekir")
            adaylar = []
            for s in seritler:
                xs = [p[0] for p in s.koseler]
                ys = [p[1] for p in s.koseler]
                if _icinde((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2):
                    continue
                if _plan_disinda((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2):
                    continue
                kisa, uzun = sorted((s.kalinlik, s.uzunluk))
                adaylar.append((s.katman, tuple(s.handles), [list(p) for p in s.koseler], kisa, uzun, "ACIK_CIZGI_CIFTI"))
            for w in konturlar:
                if _icinde(*w.merkez) or _plan_disinda(*w.merkez):
                    continue
                # Like a strip's faces: the outline's handle in the analysed document;
                # ``kaynak_handleleri`` below maps it to the source (on a region copy
                # the two differ, on the source document they are the same).
                adaylar.append((w.katman, (w.analiz_handle or w.kaynak_handle or w.handle,),
                                [list(p) for p in w.geometri_noktalari],
                                w.kalinlik, w.uzunluk, "KAPALI_KONTUR"))
            kiris_etiketleri = _kiris_etiketleri_guvenli(self.doc)
            for katman, hs, koseler, kisa, uzun, tur in adaylar:
                hipotez = ["PERDE", "MIMARI_DUVAR"]
                etiket = _seridi_adlandiran_kiris_etiketi(koseler, kisa * cmpb, cmpb, kiris_etiketleri)
                if etiket is not None:
                    # A beam label along the strip states its width: the pair may be a beam.
                    hipotez.append("KIRIS")
                rapor.perde_geometrik_belirsiz_adaylari.append({
                    "katman": katman, "tur": tur,
                    "analiz_handleleri": [str(h) for h in hs],
                    "kaynak_handleleri": [str(kaynak_h.get(h) or h) for h in hs],
                    "koseler": koseler,
                    "kalinlik_cm": kisa * cmpb, "uzunluk_cm": uzun * cmpb,
                    "oran": uzun / kisa if kisa > 0 else None,
                    "sinif": "BELIRSIZ",
                    "rakip_hipotez": hipotez,
                    "kiris_etiketi": etiket,
                    "gerekce": gerekce,
                })
            if adaylar:
                rapor.bulgular.append(Bulgu(
                    "PERDE_KATMANI_GEOMETRIK_BELIRSIZ", "UYARI",
                    _mf("Perde katmanı adıyla bulunamadı; {0} katmanında perde geometrisinde {1} çizgi çifti var. Mimari duvardan ayrılamadığı için perde sayılmadı, belirsiz aday olarak listelendi",
                        ", ".join(sorted({a[0] for a in adaylar})), len(adaylar))))
        # LINE observations describe possible wall boundaries, not separate
        # wall elements. Keep them in the detailed result while excluding
        # them from the legacy geometric-candidate counter.
        rapor.perde_sayisi = sum(1 for item in perde_sonuc.perdeler if item.tur != "LINE")
        rapor.perde_cizgi_siniri_kaydi_sayisi = sum(1 for item in perde_sonuc.perdeler if item.tur == "LINE")
        rapor.perde_eksen_sayisi = len(perde_sonuc.eksenler)
        rapor.geometrik_perde_adaylari = perde_sonuc.geometrik_adaylar
        _geometrik_perde_semantik_bagla(
            self.kaynak_doc, rapor.geometrik_perde_adaylari, self.analiz_bolgesi
        )
        rapor.bulgular.extend(perde_sonuc.bulgular)
        self._iptal_kontrol_et()
        # The beam engine ran before the walls existed: complete its end-contact lists
        # with the wall outlines, by the same predicate (Astra A04).
        from pafta.kiris import perde_kontur_temaslarini_ekle
        perde_kontur_temaslarini_ekle(
            rapor.kiris_adaylari, perde_sonuc.perdeler,
            getattr(self.doc, "_bolge_kaynak_handle", {}),
            getattr(self.doc, "_bolge_kaynak_insert", None) or {},
            iptal_kontrol=self._iptal_kontrol_et,      # raises when the user cancelled
        )

        self._ilerle("dikey")
        dikey_geometrileri = []
        rapor.dikey_elemanlar = _dikey_siniflandir(self.doc, kolon_sonuc.kolonlar, perde_sonuc.perdeler, self.ayar.birim, bool(self.birim_zorla), self.kolon_katmanlari,
                                                   source_doc=self.kaynak_doc, analiz_bolgesi=self.analiz_bolgesi,
                                                   olcek_modeli=self.ayar.olcek_modeli,
                                                   fiziksel_olcek_guvenli=fiziksel_olcek_guvenli,
                                                   kiris_adaylari=rapor.kiris_adaylari,
                                                   ortak_katman_kullanici_celiskisi=bool(
                                                       set(self.secimler.get('KOLON', ()))
                                                       & set(self.secimler.get('PERDE', ()))
                                                   ), geometri_kaydi=dikey_geometrileri)
        self._ortusme_denetimi(rapor, dikey_geometrileri)
        self._iptal_kontrol_et()
        _perde_semantigini_dikeylere_aktar(rapor.dikey_elemanlar, rapor.geometrik_perde_adaylari)
        if ortak_perde_seritleri:
            _etiketli_serit_semantigi(rapor.dikey_elemanlar, ortak_perde_seritleri,
                                      getattr(self.doc, "_bolge_kaynak_handle", {}))
        rapor.dikey_cizim_profili = link_hatch_and_carrier_evidence(
            self.kaynak_doc, rapor.dikey_elemanlar, rapor.geometrik_perde_adaylari,
            rapor.kiris_adaylari, self.secimler,
        )
        self._mimari_plan_denetimi(rapor)
        self._kolon_kiris_agi_denetimi(rapor)
        rapor.tekil_dikey_geometri_adedi = len(rapor.dikey_elemanlar)
        rapor.dikey_sinif_sayilari = {name:sum(e['sinif']==name for e in rapor.dikey_elemanlar) for name in ('KOLON','PERDE_ADAYI','SINIRDA_BELIRSIZ','BELIRSIZ')}
        for e in rapor.dikey_elemanlar:
            if e['sinif'] != 'KOLON':
                rapor.bulgular.append(Bulgu('DIKEY_ELEMAN_SINIFI_BELIRSIZ', 'UYARI', e['gerekce'], konum=e['merkez'], handle=e['handle'], detay={'sinif':e['sinif']}))
            if e.get('kaynak_handle_guveni') != 'DOGRULANDI':
                rapor.bulgular.append(Bulgu(
                    'KAYNAK_HANDLE_BELIRSIZ', 'UYARI',
                    _m('Dikey elemanın özgün kaynak handle ilişkisi doğrulanamadı; analiz handle kaynak kimliği olarak kullanılmadı.'),
                    konum=e['merkez'], handle=e.get('handle', ''),
                    detay={'analiz_handle':e.get('analiz_handle', ''), 'sinif':e['sinif']},
                ))
            for label_key in ('etiket_adayi', 'olcu_notu_adayi'):
                label = e.get(label_key)
                if label and label.get('kaynak_handle_guveni') != 'DOGRULANDI':
                    rapor.bulgular.append(Bulgu(
                        'KAYNAK_HANDLE_BELIRSIZ', 'UYARI',
                        _m('Yakın etiket/ölçü notunun özgün kaynak handle ilişkisi doğrulanamadı.'),
                        konum=e['merkez'], handle='',
                        detay={'analiz_handle':label.get('analiz_handle', ''), 'alan':label_key},
                    ))

        # 2b'. Result-level consistency: separate groups, scaled copies and
        # section labels. The element list is not changed by any of these.
        self._tutarlilik_denetimi(rapor, fiziksel_olcek_guvenli)
        self._iptal_kontrol_et()

        # 2c. Enkesit ön kontrolleri
        # A geometrically exact section on a selected vertical-element layer
        # receives a conditional dimension pre-screen even when its physical
        # type remains uncertain. Applicability is never inferred here.
        kontrol_kolonlari = list(kolon_sonuc.kolonlar)
        rapor.bulgular.extend(tbdy_on_kontrol(
            SimpleNamespace(kolonlar=kontrol_kolonlari), self.ayar,
            fiziksel_olcek_guvenli=fiziksel_olcek_guvenli,
            gerekce=rapor.fiziksel_on_kontrol_gerekcesi,
        ))

        if gorsel_hata:
            hatalari_ciz(self.doc, self.msp, rapor.bulgular, self.ayar)

        # 3. Kısa kenar uyarısı
        if fiziksel_olcek_guvenli:
            kesin_kisa_kenarlar = [
                self.ayar.olcek_modeli.uzunluk_hamdan_fiziksele(kolon.kisa_kenar)
                for kolon in kolon_sonuc.kolonlar
                if kolon.olcu_durumu == KolonOlcuDurumu.KESIN and kolon.kisa_kenar > 0
            ]
            if kesin_kisa_kenarlar:
                med = statistics.median(kesin_kisa_kenarlar)
                if self.ayar.birim == "cm" and (med < 5 or med > 150):
                    rapor.bulgular.append(
                        Bulgu(
                            "BIRIM_OLCEK_UYARISI",
                            "UYARI",
                            _mf("Kolon kısa kenar medyanı {0:.1f}, çizim cm değil (m/mm) olabilir.", med),
                        )
                    )

        # Persist the source-to-analysis gap and the separate carrier-confidence
        # view even when callers run geometric analysis without the axis stage.
        self._iptal_kontrol_et()
        if self.bolge_profili and self.profil_aks_asamasinda:
            pass        # built by aks_uret on this same report
        elif self.bolge_profili:
            rapor.bolgesel_cizim_profili = build_region_profile(
                self.kaynak_doc, self.analiz_bolgesi, rapor, self.secimler
            )
        else:
            from pafta.profil import build_manual_review_queue
            rapor.manuel_inceleme_kuyrugu = build_manual_review_queue(rapor)
        if not (self.bolge_profili and self.profil_aks_asamasinda):
            # The profile is the last reader of the shared source geometry.
            # Deferred to the axis pass, the table stays for it (dropped there,
            # or by close()).
            from pafta.geometri import kaynak_geometrisini_kapat
            kaynak_geometrisini_kapat(self.kaynak_doc)

        self._iptal_kontrol_et()
        self._cizim_ici_olculeri_ekle(rapor)
        self._ilerle("kayit")
        # Last poll: from here the output file is written and verified.
        self._iptal_kontrol_et()
        self._gorunmezlerle_kaydet(cikis)
        bulgu_handlelarini_kaynaga_cevir(rapor.bulgular, self.doc)
        self.son_rapor = rapor
        return rapor

    @yutulan_hatalari_toplayan
    def aks_uret(self, cikis_yolu: str | Path | None = None, gorsel_hata: bool = False,
                 *, tahmini_aks_uret: bool = False) -> AnalizRaporu:
        with yonetmelik.etkin(self.yonetmelik), analiz_baglami(self._onbellek_deposu()):
            rapor = self._aks_uret(cikis_yolu=cikis_yolu, gorsel_hata=gorsel_hata, tahmini_aks_uret=tahmini_aks_uret)
        self._yutulan_hata_bulgusu(rapor)
        return rapor

    def _aks_uret(self, cikis_yolu: str | Path | None = None, gorsel_hata: bool = False,
                 *, tahmini_aks_uret: bool = False) -> AnalizRaporu:
        self._iptal_kontrol_et()
        self._kaynak_metin_tablosunu_ac()
        self._ilerle("aks")
        cikis = self._cikis_yolu(cikis_yolu)
        self._bolge_cikis_kontrol(cikis)
        yeni_rapor = self.son_rapor is None
        rapor = self.son_rapor or AnalizRaporu(
            dosya_adi=str(self.dosya_yolu),
            cikis_dosyasi=str(cikis),
            birim=self.ayar.birim,
            katmanlar=self.katman_sonucu.katmanlar,
            yonetmelik_profili=self.yonetmelik.kod,
        )
        rapor.cikis_dosyasi = str(cikis)
        if yeni_rapor:
            self._birim_rapora_ekle(rapor)
            self._gorunmez_bulgusu(rapor)
            self._bolge_rapora_ekle(rapor)
        self._dwg_rapora_ekle(rapor)

        kolon_sonuc = kolonlari_isle(
            self.doc, self.msp, self.kolon_katmanlari, self.ayar, duzelt=False,
            kaynak_doc=self.kaynak_doc,
            iptal_kontrol=self.iptal_kontrol,
            ortusme_denetimi=False,  # the axis pass reads the column centres only
        )
        rapor.kolon_sayisi = len(kolon_sonuc.merkezler)
        # Region-isolated polylines carry temporary analysis handles. Resolve
        # their original identities before recording axis-estimate provenance.
        source_handles = getattr(self.doc, "_bolge_kaynak_handle", {})
        source_insert_map = getattr(self.doc, "_bolge_kaynak_insert", {})
        isolated = hasattr(self.doc, "_bolge_kaynak_handle")
        for column in kolon_sonuc.kolonlar:
            if not column.kaynak_handle:
                column.kaynak_handle = _kaynak_handle_coz(column.handle, source_handles, isolated)
            if not column.kaynak_insert_handle:
                column.kaynak_insert_handle = _kaynak_insert_coz(column.handle, source_insert_map, isolated)
                if column.kaynak_insert_handle:
                    column.insert_zinciri = _kaynak_zinciri_coz(
                        column.insert_zinciri, source_insert_map, isolated
                    )

        aks_doc = self.kaynak_doc if (self.analiz_bolgesi is not None or self.tasiyici_duzlestirildi) else self.doc
        axis_context_region = _aks_baglam_bolgesi(self.analiz_bolgesi, kolon_sonuc.kolonlar)
        if getattr(self, "aks_katmani_onerisi", None) is not None:
            oneri = self.aks_katmani_onerisi
            toplam_oy = sum(n for _k, n in oneri.dagilim)
            rakipler = [f"{k} {n}" for k, n in oneri.dagilim if k != oneri.katman]
            rapor.bulgular[:] = [f for f in rapor.bulgular if f.kod != "AKS_KATMANI_BULUNAMADI"]
            rapor.bulgular.append(Bulgu(
                "AKS_KATMANI_BALONLARDAN", "UYARI" if rakipler else "BILGI",
                _mf("Aks katmanı adıyla bulunamadı; etiketli aks balonlarından çıkan çizgiler {0} katmanını gösteriyor ({1} balon). Bu katman aks katmanı olarak okundu.",
                    oneri.katman, oneri.oy)
                + ("" if not rakipler else " " + _mf("Oy {0}/{1}; başka katmanları gösteren balonlar da var ({2}): aksları kaynak çizimle karşılaştırın.",
                                                    oneri.oy, toplam_oy, ", ".join(rakipler))),
                detay=oneri.ozet()))
        elif getattr(self, "aks_katmani_tek_katman", None) is not None:
            c = self.aks_katmani_tek_katman
            rapor.bulgular.append(Bulgu(
                "AKS_KATMANI_TEK_KATMAN", "UYARI",
                _mf("Aks balonları '{0}' katmanını gösteriyor, ancak çizimin bütün geometrisi bu tek katmanda; aks çizgileri kolon, perde ve kiriş çizgilerinden katman adıyla ayrılamıyor. Aks katmanı seçilmedi, bilinmiyor.",
                    c.katman),
                detay=c.ozet()))
        elif getattr(self, "aks_katmani_celiskisi", None) is not None:
            c = self.aks_katmani_celiskisi
            rapor.bulgular.append(Bulgu(
                "AKS_KATMANI_BALON_CELISKILI", "UYARI",
                _mf("Aks balonlarından çıkan çizgiler birden çok katmanı gösteriyor ({0}); hiçbiri oyların yeterli payını almadı. Aks katmanı seçilmedi, bilinmiyor.",
                    ", ".join(f"{k} {n}" for k, n in c.dagilim)),
                detay=c.ozet()))
        kaynak_aks_sonuc = kaynak_akslari_oku(
            aks_doc, aks_doc.modelspace(), self.aks_katmanlari, self.ayar,
            bolge=self.analiz_bolgesi, iptal_kontrol=self.iptal_kontrol,
            etiket_katman_profili=self.aks_etiket_katman_profili,
            baglamsal_bolge=axis_context_region,
            baglamsal_katmanlar=(self.kolon_katmanlari + self.kiris_katmanlari
                                  + self.perde_katmanlari),
        )
        self._iptal_kontrol_et()
        ortak_rol_katmanlari = sorted(
            set(self.aks_katmanlari)
            & (set(self.kolon_katmanlari) | set(self.kiris_katmanlari) | set(self.perde_katmanlari))
        )
        ortak_rol_katman_seti = {name.upper() for name in ortak_rol_katmanlari}
        if kaynak_aks_sonuc is not None and ortak_rol_katmanlari:
            kept = []
            demoted = []
            for axis in kaynak_aks_sonuc.kaynak_akslar:
                if str(axis.get("katman", "")).upper() not in ortak_rol_katman_seti:
                    kept.append(axis)
                    continue
                demoted.append(axis)
                coordinate = float(axis["koordinat"])
                start, end = float(axis["baslangic"]), float(axis["bitis"])
                geometry = ([coordinate, start], [coordinate, end]) if axis["yon"] == "D" else (
                    [start, coordinate], [end, coordinate]
                )
                handles = list(axis.get("kaynak_handlelar", []))
                kaynak_aks_sonuc.kaynak_aks_adaylari.append({
                    "durum": "AKS_KATMANI_ROL_CAKISMASI_BELIRSIZ",
                    "kaynak_tur": "LINE_GROUP",
                    "kaynak_handle": handles[0] if len(handles) == 1 else "",
                    "kaynak_handlelar": handles,
                    "kaynak_katman": axis.get("katman", ""),
                    "yon": axis.get("yon"),
                    "koordinat": coordinate,
                    "baslangic": start,
                    "bitis": end,
                    "geometri": geometry,
                    "insert_zinciri": list(axis.get("insert_zinciri", [])),
                    "yerlesim_kimligi": axis.get("yerlesim_kimligi", ""),
                    "etiket_aday_handlelari": list(axis.get("etiket_aday_handlelar", [])),
                    "etiket_kaynak_iliskileri": list(axis.get("etiket_kaynak_iliskileri", [])),
                    "balon_kaynak_iliskileri": list(axis.get("balon_kaynak_iliskileri", [])),
                    "gerekce": _m("Aynı kaynak katmanı başka bir analiz rolüne de verildi; çizgi grubu bu nedenle kaynak aks olarak sayılmadı ve inceleme adayı olarak korundu."),
                })
            if demoted:
                kaynak_aks_sonuc.kaynak_akslar = kept
                kaynak_aks_sonuc.xs = sorted(axis["koordinat"] for axis in kept if axis["yon"] == "D")
                kaynak_aks_sonuc.ys = sorted(axis["koordinat"] for axis in kept if axis["yon"] == "Y")
                kaynak_aks_sonuc.dusey_aks_sayisi = len(kaynak_aks_sonuc.xs)
                kaynak_aks_sonuc.yatay_aks_sayisi = len(kaynak_aks_sonuc.ys)
                kaynak_aks_sonuc.aciklik_x = [round(b-a, 1) for a, b in zip(kaynak_aks_sonuc.xs, kaynak_aks_sonuc.xs[1:])]
                kaynak_aks_sonuc.aciklik_y = [round(b-a, 1) for a, b in zip(kaynak_aks_sonuc.ys, kaynak_aks_sonuc.ys[1:])]
                kaynak_aks_sonuc.bulgular.append(Bulgu(
                    "AKS_KATMANI_ROL_CAKISMASI", "UYARI",
                    _m("Aks için seçilen kaynak katmanı kolon, kiriş veya perde analizinde de kullanılıyor; bu katmandaki çizgi grupları kaynak aks sayılmadı."),
                    detay={"katmanlar": ortak_rol_katmanlari,
                           "inceleme_adayina_donusturulen_aks_grubu": len(demoted)},
                ))
        if kaynak_aks_sonuc is None or not kaynak_aks_sonuc.kaynak_akslar:
            if kaynak_aks_sonuc is not None:
                rapor.kaynak_aks_adaylari = kaynak_aks_sonuc.kaynak_aks_adaylari
            if not kolon_sonuc.merkezler:
                if self.bolge_profili and self.profil_aks_asamasinda:
                    # This early return keeps the clean pass's profile when
                    # temizle built it; deferred to this pass, it is built here.
                    rapor.bolgesel_cizim_profili = build_region_profile(
                        self.kaynak_doc, self.analiz_bolgesi, rapor, self.secimler
                    )
                    from pafta.geometri import kaynak_geometrisini_kapat
                    kaynak_geometrisini_kapat(self.kaynak_doc)
                if kaynak_aks_sonuc is not None:
                    rapor.bulgular.extend(kaynak_aks_sonuc.bulgular)
                rapor.bulgular.append(
                    Bulgu("KOLON_BULUNAMADI", "HATA", _m("Kaynak aks ve aks tahmini için kolon bulunamadı"))
                )
                bulgu_handlelarini_kaynaga_cevir(rapor.bulgular, self.doc)
                self.son_rapor = rapor
                return rapor
            # An architectural plan (KAPSAM_MIMARI_PLAN): its outlines are
            # uncertain candidates, not columns; no axis is estimated from them.
            mimari_plan = any(getattr(b, "kod", "") == "KAPSAM_MIMARI_PLAN" for b in rapor.bulgular)
            aks_sonuc = akslari_isle(
                self.doc, self.msp, kolon_sonuc.merkezler, self.ayar,
                duzelt=tahmini_aks_uret and not mimari_plan, aks_katman="AKS_TAHMIN",
                kolonlar=kolon_sonuc.kolonlar,
                kiris_adaylari=getattr(rapor, "kiris_adaylari", []),
                kaynak_aks_adaylari=(kaynak_aks_sonuc.kaynak_aks_adaylari if kaynak_aks_sonuc else []),
                boyut_nesneleri=_bolge_boyut_nesneleri(aks_doc, self.analiz_bolgesi),
                iptal_kontrol=self.iptal_kontrol,
            )
            if mimari_plan:
                aks_sonuc.tahmini_akslar = []
                aks_sonuc.bulgular.append(Bulgu("AKS_TAHMIN_MIMARI_PLAN", "BILGI", _m("Kaynak aks bulunamadı; çizim mimari plan göründüğü için belirsiz adaylardan aks tahmin edilmedi.")))
            else:
                aks_sonuc.bulgular.append(Bulgu("AKS_TAHMIN", "BILGI", _m("Kaynak aks bulunamadı; akslar kolon merkezlerinden tahmin edildi.")))
            if kaynak_aks_sonuc is not None:
                aks_sonuc.kaynak_aks_adaylari = kaynak_aks_sonuc.kaynak_aks_adaylari
                aks_sonuc.bulgular.extend(kaynak_aks_sonuc.bulgular)
        else:
            aks_sonuc = kaynak_aks_sonuc
        rapor.aks_kaynagi = aks_sonuc.kaynak
        rapor.kaynak_akslar = aks_sonuc.kaynak_akslar
        rapor.kaynak_aks_adaylari = aks_sonuc.kaynak_aks_adaylari
        rapor.tahmini_akslar = aks_sonuc.tahmini_akslar
        rapor.kaynak_aks_cizgi_nesne_sayisi = (
            aks_sonuc.kaynak_cizgi_nesne_sayisi if aks_sonuc.kaynak == "kaynak" else 0
        )
        if aks_sonuc.kaynak == "kaynak":
            rapor.aks_duzeni_durumu = "KAYNAK_AKS_GEOMETRISI"
            rapor.dusey_aks_sayisi = aks_sonuc.dusey_aks_sayisi
            rapor.yatay_aks_sayisi = aks_sonuc.yatay_aks_sayisi
            rapor.benzersiz_kaynak_aks_sayisi = (
                aks_sonuc.dusey_aks_sayisi + aks_sonuc.yatay_aks_sayisi
            )
            # Spans in the report's unit: rounding raw differences to 0.1
            # turned a 5 m span on a 1/50 paper-metre sheet (0.1 units) into
            # 0.1, and 4.5 m into 0.1 as well.
            rapor.aciklik_x = _aciklik_fiziksel(aks_sonuc.xs, self.ayar)
            rapor.aciklik_y = _aciklik_fiziksel(aks_sonuc.ys, self.ayar)
            rapor.bos_aks_kesisimi = aks_sonuc.bos_kesisim
        else:
            rapor.aks_duzeni_durumu = "KAYNAK_AKS_DUZENI_BELIRLENEMEDI"
            # Keep center-derived references available for review but out of
            # source-axis counters, verified spacings, and grid intersections.
            rapor.dusey_aks_sayisi = 0
            rapor.yatay_aks_sayisi = 0
            rapor.benzersiz_kaynak_aks_sayisi = 0
            rapor.aciklik_x = []
            rapor.aciklik_y = []
            rapor.bos_aks_kesisimi = 0
            rapor.bulgular.append(Bulgu(
                "AKS_DUZENI_BELIRLENEMEDI", "UYARI",
                _m("Kaynak aks geometrisi bulunamadı; kolon merkezi referansları kaynak aks sayısına veya açıklık hesabına katılmadı."),
                detay={"dusuk_kanitli_referans_adedi": sum(
                    item.get("kanit_sinifi") == "DUSUK_KANITLI_REFERANS" for item in rapor.tahmini_akslar
                ), "tahmini_akslar_dxfye_yazildi": bool(tahmini_aks_uret)},
            ))
        rapor.bulgular.extend(aks_sonuc.bulgular)

        self._iptal_kontrol_et()
        if self.bolge_profili:
            rapor.bolgesel_cizim_profili = build_region_profile(
                self.kaynak_doc, self.analiz_bolgesi, rapor, self.secimler
            )
        else:
            from pafta.profil import build_manual_review_queue
            rapor.manuel_inceleme_kuyrugu = build_manual_review_queue(rapor)
        self._iptal_kontrol_et()
        # The profile is the last reader of the shared source geometry.
        from pafta.geometri import kaynak_geometrisini_kapat
        kaynak_geometrisini_kapat(self.kaynak_doc)

        if gorsel_hata:
            hatalari_ciz(self.doc, self.msp, rapor.bulgular, self.ayar)

        self._iptal_kontrol_et()
        self._cizim_ici_olculeri_ekle(rapor)
        self._gorunmezlerle_kaydet(cikis)
        bulgu_handlelarini_kaynaga_cevir(rapor.bulgular, self.doc)
        self.son_rapor = rapor
        return rapor

    def hatalari_isaretle(self, cikis_yolu: str | Path | None = None) -> int:
        with yonetmelik.etkin(self.yonetmelik):
            return self._hatalari_isaretle(cikis_yolu=cikis_yolu)

    def _hatalari_isaretle(self, cikis_yolu: str | Path | None = None) -> int:
        cikis = self._cikis_yolu(cikis_yolu)
        self._bolge_cikis_kontrol(cikis)
        if self.son_rapor is None:
            self.temizle(cikis, gorsel_hata=False)
        adet = hatalari_ciz(self.doc, self.msp, self.son_rapor.bulgular, self.ayar)
        self._gorunmezlerle_kaydet(cikis)
        return adet
