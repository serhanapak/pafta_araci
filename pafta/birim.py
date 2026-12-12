import math
import statistics
from dataclasses import dataclass
from pafta import blok_gezgini as _bg
from pafta.hata import Bulgu
from pafta.geometri import (dikdortgen_kenar_olculeri, dikdortgen_koselerini_normalize_et,
                            koordinat_buyuklugu)
from pafta.kolon import _hatch_kolon_olculeri, _insert_etkin_katman
from pafta.yonetmelik import YonetmelikProfili, profil_al
from pafta.dil import _m, _mf
from pafta.donusum import COZUNURLUK_BIT, referans_gecerli as _referans_gecerli
from pafta import kirpma
from pafta import iz as _iz

CM_KARSILIGI = {"mm": 0.1, "cm": 1.0, "m": 100.0}
BASLIK = {4: "mm", 5: "cm", 6: "m"}
INSUNITS_ADLARI = {1: "inch", 2: "feet", 3: "miles", 4: "mm", 5: "cm", 6: "m", 7: "km"}
DESTEKLENEN_INSUNITS = frozenset(BASLIK)
_FIZIKSEL_BIRIM_CM = CM_KARSILIGI


@dataclass(frozen=True)
class OlcekModeli:
    """Map raw WCS drawing coordinates to one explicitly selected physical unit.

    ``ham_birim_per_birim`` is the number of raw drawing units per one
    ``birim`` (mm, cm, or m). It is a scale, not an inferred unit decision.
    """

    birim: str
    ham_birim_per_birim: float = 1.0
    kaynak: str = "STANDART_BIRIM"

    def __post_init__(self):
        if self.birim not in _FIZIKSEL_BIRIM_CM:
            raise ValueError(_mf("Desteklenmeyen fiziksel birim: {0}", self.birim))
        try:
            factor = float(self.ham_birim_per_birim)
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError(_m("Ölçek katsayısı sonlu ve pozitif olmalıdır")) from exc
        if not math.isfinite(factor) or factor <= 0:
            raise ValueError(_m("Ölçek katsayısı sonlu ve pozitif olmalıdır"))
        raw_per_cm = factor / _FIZIKSEL_BIRIM_CM[self.birim]
        area_per_unit = factor * factor
        area_per_cm = raw_per_cm * raw_per_cm
        if (not math.isfinite(raw_per_cm) or raw_per_cm <= 0
                or not math.isfinite(area_per_unit) or area_per_unit <= 0
                or not math.isfinite(area_per_cm) or area_per_cm <= 0):
            raise ValueError(_m("Ölçek katsayısı analiz aralığında temsil edilebilir olmalıdır"))
        object.__setattr__(self, "ham_birim_per_birim", factor)

    @classmethod
    def standart(cls, birim: str) -> "OlcekModeli":
        """Use the legacy convention: one raw coordinate unit equals the unit."""
        return cls(birim=birim)

    @classmethod
    def acik_kalibrasyon(cls, birim: str, ham_birim_per_birim: float) -> "OlcekModeli":
        """Create an explicit caller-supplied calibration; never auto-inferred."""
        return cls(birim, ham_birim_per_birim, "ACIK_KULLANICI_KALIBRASYONU")

    @property
    def ham_birim_per_cm(self) -> float:
        return self.ham_birim_per_birim / _FIZIKSEL_BIRIM_CM[self.birim]

    def uzunluk_hamdan_fiziksele(self, value: float, hedef_birim: str | None = None) -> float:
        target = hedef_birim or self.birim
        return self._convert(value, target, squared=False)

    def uzunluk_fizikseldan_hama(self, value: float, kaynak_birim: str | None = None) -> float:
        source = kaynak_birim or self.birim
        self._validate_unit(source)
        number = self._finite_value(value)
        result = number * (_FIZIKSEL_BIRIM_CM[source] / _FIZIKSEL_BIRIM_CM[self.birim]) * self.ham_birim_per_birim
        return self._finite_result(result)

    def alan_hamdan_fiziksele(self, value: float, hedef_birim: str | None = None) -> float:
        return self._convert(value, hedef_birim or self.birim, squared=True)

    def alan_fizikseldan_hama(self, value: float, kaynak_birim: str | None = None) -> float:
        source = kaynak_birim or self.birim
        self._validate_unit(source)
        number = self._finite_value(value)
        unit_ratio = _FIZIKSEL_BIRIM_CM[source] / _FIZIKSEL_BIRIM_CM[self.birim]
        result = number * unit_ratio**2 * self.ham_birim_per_birim**2
        return self._finite_result(result)

    @staticmethod
    def oran_boyutsuz(value: float) -> float:
        """Ratios have no length scale and are returned unchanged."""
        return float(value)

    def _convert(self, value: float, target: str, squared: bool) -> float:
        self._validate_unit(target)
        number = self._finite_value(value)
        divisor = self.ham_birim_per_birim**2 if squared else self.ham_birim_per_birim
        if not math.isfinite(divisor) or divisor <= 0:
            raise ValueError(_m("Ölçek dönüşümü temsil edilebilir aralığın dışında"))
        unit_ratio = _FIZIKSEL_BIRIM_CM[self.birim] / _FIZIKSEL_BIRIM_CM[target]
        if squared:
            unit_ratio **= 2
        return self._finite_result(number / divisor * unit_ratio)

    @staticmethod
    def _validate_unit(unit: str) -> None:
        if unit not in _FIZIKSEL_BIRIM_CM:
            raise ValueError(_mf("Desteklenmeyen fiziksel birim: {0}", unit))

    @staticmethod
    def _finite_value(value: float) -> float:
        try:
            number = float(value)
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError(_m("Dönüştürülen değer sonlu sayı olmalıdır")) from exc
        if not math.isfinite(number):
            raise ValueError(_m("Dönüştürülen değer sonlu sayı olmalıdır"))
        return number

    @staticmethod
    def _finite_result(value: float) -> float:
        if not math.isfinite(value):
            raise ValueError(_m("Dönüşüm sonucu sonlu sayı olmalıdır"))
        return value


# Public compatibility map: standard raw drawing units per centimetre.
CARPAN = {unit: 1.0 / cm_per_unit for unit, cm_per_unit in CM_KARSILIGI.items()}

KISA_KENAR_CM = (15.0, 120.0)
MIN_ORNEK = 5


class BirimBelirsizHatasi(ValueError):
    """Çizim birimi belirlenemediği için ölçüye duyarlı analizi durdurur."""


@dataclass
class BirimSonuc:
    birim: str | None
    baslik: str | None
    medyan: float | None
    adet: int
    bulgular: list
    fiziksel_gozlem_adedi: int = 0
    bagimsiz_kaynak_adedi: int = 0
    geometrik_birim_adayi: str | None = None


@dataclass(frozen=True)
class _BirimKaniti:
    olcu: float
    tur: str
    geometri: tuple
    kaynak: str


@dataclass(frozen=True)
class Ayar:
    """Analysis thresholds expressed in raw WCS drawing-coordinate lengths.

    ``olcek_modeli`` maps physical threshold values into those raw units.
    Geometry result coordinates and lengths remain raw; callers must use the
    scale model conversion methods before presenting custom-scale lengths as
    physical measurements.
    """

    birim: str
    tol_uc: float
    tol_aks: float
    kiris_en_min: float
    kiris_en_max: float
    yuz_max: float
    tol_eksen: float
    kolon_min_dikdortgen: float = 30.0
    kolon_min_dairesel: float = 35.0
    perde_min_kalinlik: float = 25.0
    perde_min_oran: float = 6.0
    olcek_modeli: OlcekModeli | None = None
    # Design-code profile whose thresholds these are (None: TBDY 2018).
    yonetmelik: YonetmelikProfili | None = None

    @staticmethod
    def olustur(birim, olcek_modeli=None, yonetmelik=None):
        if birim not in CARPAN:
            raise ValueError(_mf("Birim belirsiz: {0}", birim))
        olcek = olcek_modeli or OlcekModeli.standart(birim)
        if not isinstance(olcek, OlcekModeli):
            raise ValueError(_m("olcek_modeli bir OlcekModeli olmalıdır"))
        if olcek.birim != birim:
            raise ValueError(_m("Ayar birimi ile ölçek modelinin fiziksel birimi aynı olmalıdır"))
        c = olcek.ham_birim_per_cm
        profil = profil_al(yonetmelik)
        values = (1*c, 5*c, 10*c, 80*c, 60*c, 10*c,
                  profil.kolon_min_dikdortgen_cm*c, profil.kolon_min_dairesel_cm*c, 25.0*c,
                  profil.perde_orani)
        if not all(math.isfinite(value) for value in values) or not all(value > 0 for value in values[:9]):
            raise ValueError(_m("Ölçek katsayısı analiz eşiklerinde temsil edilebilir olmalıdır"))
        return Ayar(
            birim, *values, olcek, profil
        )


def kisa_kenarlar(msp, katmanlar=None):
    kat = {k.upper() for k in katmanlar} if katmanlar else None
    sonuc = []

    for e in msp.query("LWPOLYLINE"):
        pts = [(p[0], p[1]) for p in e.get_points("xy")]
        if len(pts) < 3:
            continue
        if kat is not None and e.dxf.layer.upper() not in kat:
            continue

        # Kapalı polyline veya uçları birbirine çok yakın (kapanabilir) kolon adayı
        if not e.closed:
            d_uc = math.dist(pts[0], pts[-1])
            # Uçları açık ama çizgiye göre çok yakınsa kolon kabul et
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            kisa = min(max(xs)-min(xs), max(ys)-min(ys))
            if kisa == 0 or d_uc > kisa * 0.2:
                continue
        else:
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            kisa = min(max(xs)-min(xs), max(ys)-min(ys))

        if kisa > 0:
            sonuc.append(kisa)

    return sonuc


def _ayni_fiziksel_geometri(a, b):
    if a.tur != b.tur or len(a.geometri) != len(b.geometri):
        return False
    tol = max(a.olcu, b.olcu) * 1e-8 + 1e-10
    return all(any(math.dist(p, q) <= tol for q in b.geometri) for p in a.geometri) and all(
        any(math.dist(q, p) <= tol for p in a.geometri) for q in b.geometri
    )


_BLOK_TARAMASI = _bg.Politika(azami_derinlik=0, gorunmezleri_atla=False, kirpilmisi_atla=False,
                              turler=frozenset({"HATCH"}))
_BIRIM_MATRIS = _bg.BIRIM


class _Halka:
    """Minimal closed, straight ring for the shared rectangle normaliser."""

    closed = True

    def __init__(self, points):
        self.points = list(points)

    def get_points(self, _format):
        return [(x, y, 0.0) for x, y in self.points]


def _wcs_halka_dikdortgeni(wcs):
    """WCS corners and sides of a flat straight ring that is a verified rectangle, else None."""
    if len(wcs) < 4 or not all(math.isfinite(c) for p in wcs for c in p):
        return None
    extent = max(1.0, *(math.dist(wcs[0], p) for p in wcs))
    if max(p[2] for p in wcs) - min(p[2] for p in wcs) > extent * 1e-10:
        return None
    koseler = dikdortgen_koselerini_normalize_et(_Halka([(p[0], p[1]) for p in wcs]))
    if koseler is None:
        return None
    kenarlar = dikdortgen_kenar_olculeri(_Halka(koseler))
    if kenarlar is None or not (math.isfinite(kenarlar[0]) and kenarlar[0] > 0):
        return None
    return tuple(koseler), kenarlar


def _halka_dikdortgeni(yerel, ocs, elevation):
    """WCS corners and sides of a straight closed OCS ring that is a verified rectangle.

    Vertex count does not matter: repeated closing vertices and collinear
    mid-edge vertices are removed by the shared normaliser, which (CD-12)
    refuses a simplification that moves any original vertex beyond its
    allowance. Returns None for anything else, including a ring that is not
    flat in WCS.
    """
    try:
        wcs = [tuple(ocs.to_wcs((float(x), float(y), float(elevation)))) for x, y in yerel]
    except (ArithmeticError, TypeError, ValueError):
        return None
    return _wcs_halka_dikdortgeni(wcs)


def _lwpolyline_dikdortgeni(e):
    """CD-07b: measure from normalised WCS corners, not from the raw vertex count."""
    if not e.closed:
        return None, "ACIK"
    noktalar = list(e.get_points("xyb"))
    if any(abs(float(p[2])) > 1e-12 for p in noktalar):
        return None, "YAY"
    sonuc = _halka_dikdortgeni([(p[0], p[1]) for p in noktalar], e.ocs(), e.dxf.get("elevation", 0.0))
    return sonuc, None if sonuc else "DIKDORTGEN_DEGIL"


def _birim_kanitlari(msp, katmanlar=None):
    """Her geçerli ölçümü konumu ve bilinebilen kaynak türüyle topla."""
    kat = {k.upper() for k in katmanlar} if katmanlar else None
    kanitlar = []
    izl = _iz.etkin()
    for e in msp.query("LWPOLYLINE"):
        if kat is not None and e.dxf.layer.upper() not in kat:
            continue
        extrusion = tuple(e.dxf.get("extrusion", (0, 0, 1)))
        sonuc, neden = (_lwpolyline_dikdortgeni(e) if extrusion in ((0, 0, 1), (0, 0, -1))
                        else (None, "EXTRUSION"))
        if sonuc is None:
            if izl is not None:
                izl.kaydet("birim", "kanit", "elendi", handles=(e.dxf.handle,),
                           kosul="dogrulanmis dikdortgen (normalize WCS koseleri) ve extrusion (0,0,+-1)",
                           olculen={"extrusion": list(extrusion)}, neden=neden,
                           ek={"tur": "LWPOLYLINE", "katman": e.dxf.layer})
            continue
        # A mirrored plan stores (0,0,-1) outlines: the OCS takes them to WCS.
        pts, olculer = sonuc
        kanitlar.append(_BirimKaniti(olculer[0], "rect", pts, "model"))
        if izl is not None:
            izl.kaydet("birim", "kanit", "aday", handles=(e.dxf.handle,), geometri=pts,
                       olculen=olculer[0], neden="MODEL_DIKDORTGEN",
                       ek={"tur": "LWPOLYLINE", "katman": e.dxf.layer, "kaynak": "model", "kenarlar": olculer})
    for circle in msp.query("CIRCLE"):
        if kat is not None and circle.dxf.layer.upper() not in kat:
            continue
        radius = float(circle.dxf.radius)
        center = circle.dxf.center
        extrusion = circle.dxf.get("extrusion", (0, 0, 1))
        if (math.isfinite(radius) and radius > 0 and math.isfinite(center.x)
                and math.isfinite(center.y)
                and extrusion in ((0, 0, 1), (0, 0, -1))):
            cx = -center.x if extrusion == (0, 0, -1) else center.x
            kanitlar.append(_BirimKaniti(2.0 * radius, "circle",
                ((cx, center.y), (cx + radius, center.y)), "model"))
            if izl is not None:
                izl.kaydet("birim", "kanit", "aday", handles=(circle.dxf.handle,), geometri=(cx, center.y),
                           olculen=2.0 * radius, neden="MODEL_DAIRE_CAPI",
                           ek={"katman": circle.dxf.layer, "kaynak": "model"})
        elif izl is not None:
            izl.kaydet("birim", "kanit", "elendi", handles=(circle.dxf.handle,),
                       kosul="yaricap > 0, merkez sonlu, extrusion (0,0,+-1)",
                       olculen={"yaricap": radius, "extrusion": list(extrusion)}, neden="DAIRE_GECERSIZ",
                       ek={"katman": circle.dxf.layer})
    # Block hatches come from the shared walker: one rule for transform
    # validity, layer inheritance, array cells and clipping. Only the
    # reference's own block is read (a nested block is not independent
    # evidence here). A clipped reference (XCLIP) shows only what lies inside
    # its boundary: geometry that is not certainly visible (wholly outside,
    # crossing the boundary, or a boundary that cannot be resolved) is no
    # evidence of the drawing unit.
    for ins in msp.query("INSERT"):
        for olay in _bg.blok_yapraklari(ins, _BLOK_TARAMASI):
            if (not isinstance(olay, _bg.Yaprak) or olay.tur != "HATCH"
                    or (kat is not None and olay.katman.upper() not in kat)):
                continue
            if olay.kirpma is not None and olay.kirpma != kirpma.ICERIDE:
                if izl is not None:
                    izl.kaydet("birim", "kanit", "elendi", handles=(olay.kaynak_handle, *olay.zincir),
                               zincir=olay.zincir, kosul="kirpilmis referans altinda kesin gorunur (ICERIDE)",
                               olculen=olay.kirpma, esik=kirpma.ICERIDE, neden="KIRPMA",
                               ek={"tur": "HATCH", "katman": olay.katman, "yerlesim": olay.yerlesim})
                continue
            olcu = _hatch_kolon_olculeri(olay.nesne, _BIRIM_MATRIS)
            if olcu is not None and math.isfinite(olcu[1][0]) and olcu[1][0] > 0:
                kanitlar.append(_BirimKaniti(olcu[1][0], "rect", tuple(olcu[0]), "insert"))
                if izl is not None:
                    izl.kaydet("birim", "kanit", "aday", handles=(olay.kaynak_handle, *olay.zincir),
                               zincir=olay.zincir, geometri=olcu[0], olculen=olcu[1][0], neden="BLOK_TARAMASI",
                               ek={"katman": olay.katman, "kaynak": "insert", "yerlesim": olay.yerlesim})
            elif izl is not None:
                izl.kaydet("birim", "kanit", "elendi", handles=(olay.kaynak_handle, *olay.zincir),
                           zincir=olay.zincir, kosul="tarama dikdortgen kolon olcusu verir (kisa kenar > 0, sonlu)",
                           olculen=None if olcu is None else olcu[1][0], neden="TARAMA_OLCULEMEDI",
                           ek={"katman": olay.katman, "yerlesim": olay.yerlesim})
    # A region or container-flattened document holds block HATCHes as
    # modelspace copies already in WCS. They keep the conservative "insert"
    # provenance: one block is not several independent drawing sources.
    from_insert = getattr(msp.doc, "_bolge_kaynak_insert", {})
    if from_insert:
        from ezdxf.math import Matrix44

        identity = Matrix44()
        for hatch in msp.query("HATCH"):
            if hatch.dxf.handle not in from_insert:
                continue
            if kat is not None and hatch.dxf.layer.upper() not in kat:
                continue
            if tuple(hatch.dxf.get("extrusion", (0, 0, 1))) != (0, 0, 1):
                continue
            olcu = _hatch_kolon_olculeri(hatch, identity)
            if olcu is not None and math.isfinite(olcu[1][0]) and olcu[1][0] > 0:
                kanitlar.append(_BirimKaniti(olcu[1][0], "rect", tuple(olcu[0]), "insert"))
                if izl is not None:
                    izl.kaydet("birim", "kanit", "aday", handles=(hatch.dxf.handle,), geometri=olcu[0],
                               olculen=olcu[1][0], neden="BOLGE_BELGESI_BLOK_TARAMASI",
                               ek={"katman": hatch.dxf.layer, "kaynak": "insert"})
    return kanitlar


def _hatch_halkasi(hatch):
    """Local straight ring of a single-boundary model HATCH, else None."""
    if len(hatch.paths) != 1:
        return None
    path = hatch.paths[0]
    if hasattr(path, "vertices"):
        if not path.is_closed:
            return None
        verts = list(path.vertices)
        if any(len(v) > 2 and abs(float(v[2])) > 1e-12 for v in verts):
            return None
        return [(float(v[0]), float(v[1])) for v in verts]
    edges = list(getattr(path, "edges", ()))
    if not edges or any(type(edge).__name__ != "LineEdge" for edge in edges):
        return None
    return [(float(edge.start[0]), float(edge.start[1])) for edge in edges]


def _birim_karsi_kanitlari(msp, katmanlar):
    """CD-07: physically equivalent representations the vote does not count.

    A legacy 2D POLYLINE, a model-space HATCH boundary or four LINEs can draw
    the same verified rectangle as an LWPOLYLINE. They are read here so a
    section that would contradict the automatic unit is never silently lost.
    They only ever STOP an automatic choice; they never authorise one (first
    stage of docs CD-07 plan: new representations get no voting power).
    """
    if not katmanlar:
        return []
    kat = {k.upper() for k in katmanlar}
    karsi = []
    izl = _iz.etkin()

    def ekle(entity, tur, sonuc):
        if sonuc is None:
            return
        pts, kenarlar = sonuc
        karsi.append(_BirimKaniti(kenarlar[0], "rect", tuple(pts), "karsi"))
        if izl is not None:
            izl.kaydet("birim", "karsi_kanit", "aday", handles=(entity.dxf.handle,), geometri=pts,
                       olculen=kenarlar[0], neden="KARSI_OY_" + tur,
                       ek={"katman": entity.dxf.layer, "kenarlar": kenarlar})

    for e in msp.query("POLYLINE"):
        if e.dxf.layer.upper() not in kat:
            continue
        try:
            if not e.is_2d_polyline or not e.is_closed:
                continue
            verts = list(e.vertices)
            if any(abs(float(v.dxf.get("bulge", 0.0))) > 1e-12 for v in verts):
                continue
            yerel = [(float(v.dxf.location.x), float(v.dxf.location.y)) for v in verts]
            ekle(e, "ESKI_POLYLINE", _halka_dikdortgeni(yerel, e.ocs(), float(e.dxf.elevation.z)))
        except (ArithmeticError, TypeError, ValueError, AttributeError):
            continue
    for h in msp.query("HATCH"):
        if h.dxf.layer.upper() not in kat:
            continue
        if tuple(h.dxf.get("extrusion", (0, 0, 1))) not in ((0, 0, 1), (0, 0, -1)):
            continue
        try:
            yerel = _hatch_halkasi(h)
            if yerel is not None:
                ekle(h, "HATCH", _halka_dikdortgeni(yerel, h.ocs(), float(h.dxf.elevation.z)))
        except (ArithmeticError, TypeError, ValueError, AttributeError):
            continue
    for k in _cizgi_dongusu_kanitlari(msp, katmanlar):
        karsi.append(_BirimKaniti(k.olcu, k.tur, k.geometri, "karsi"))
    # F1: a closed ring of more than four LINEs (a collinear vertex on an
    # edge) is the same rectangle; the four-LINE finder does not see it.
    model_cizgileri = []
    for e in msp.query("LINE"):
        if e.dxf.layer.upper() in kat:
            try:
                model_cizgileri.append((tuple(float(v) for v in e.dxf.start), tuple(float(v) for v in e.dxf.end)))
            except (TypeError, ValueError, OverflowError):
                continue
    for pts, kenarlar in _cizgi_halkalari(model_cizgileri, en_az=5):
        karsi.append(_BirimKaniti(kenarlar[0], "rect", pts, "karsi"))
    karsi.extend(_blok_karsi_kanitlari(msp, kat))
    return karsi


# F1: sections drawn inside block references (at any depth, mirrored or
# scaled) are read with the block's own matrix. They only ever STOP an
# automatic unit; copies of one definition are never positive votes.
_BLOK_KARSI_TARAMASI = _bg.Politika(gorunmezleri_atla=False, kirpilmisi_atla=False, kopyasiz=True,
                                    turler=frozenset({"LWPOLYLINE", "POLYLINE", "HATCH", "LINE"}))
_AZAMI_HALKA_KENARI = 64


def _cizgi_halkalari(cizgiler, en_az=4):
    """Rectangles formed by connected components of LINEs that are exactly one simple cycle.

    Topology uses identical endpoints (no snapping), as the column reader.
    Every vertex of the component must have degree two: a branch makes the
    component ineligible rather than guessing which edges form the outline.
    """
    uclar = {}
    for i, (a, b) in enumerate(cizgiler):
        if a == b or not all(math.isfinite(v) for v in (*a, *b)):
            continue
        uclar.setdefault(a, []).append(i)
        uclar.setdefault(b, []).append(i)
    goruldu = set()
    sonuc = []
    for bas in uclar:
        if bas in goruldu:
            continue
        bilesen, yigin = {bas}, [bas]
        while yigin:
            u = yigin.pop()
            for i in uclar[u]:
                for v in cizgiler[i]:
                    if v not in bilesen:
                        bilesen.add(v)
                        yigin.append(v)
        goruldu |= bilesen
        if not (en_az <= len(bilesen) <= _AZAMI_HALKA_KENARI) or any(len(uclar[v]) != 2 for v in bilesen):
            continue
        sira, onceki, u = [bas], None, bas
        while True:
            i = next(j for j in uclar[u] if j != onceki)
            a, b = cizgiler[i]
            u, onceki = (b if a == u else a), i
            if u == bas:
                break
            sira.append(u)
        if len(sira) != len(bilesen):
            continue
        dikdortgen = _wcs_halka_dikdortgeni(sira)
        if dikdortgen is not None:
            sonuc.append(dikdortgen)
    return sonuc


def _blok_karsi_kanitlari(msp, kat):
    karsi = []
    izl = _iz.etkin()
    for ins in msp.query("INSERT"):
        cizgiler = {}
        for olay in _bg.blok_yapraklari(ins, _BLOK_KARSI_TARAMASI):
            if not isinstance(olay, _bg.Yaprak) or olay.katman.upper() not in kat:
                continue
            if olay.kirpma is not None and olay.kirpma != kirpma.ICERIDE:
                continue
            e = olay.nesne
            # Below a clipped reference the walker hands over a WCS copy.
            m = None if olay.kirpma is not None else olay.matris

            def wcs(noktalar, ocs=None, z=0.0):
                out = []
                for x, y in noktalar:
                    p = ocs.to_wcs((x, y, z)) if ocs is not None else (x, y, z)
                    out.append(tuple(m.transform(p)) if m is not None else tuple(p))
                return out

            try:
                if olay.tur == "LINE":
                    a, b = (tuple(m.transform(v)) if m is not None else tuple(v) for v in (e.dxf.start, e.dxf.end))
                    cizgiler.setdefault((olay.zincir, olay.yerlesim), []).append(
                        (tuple(float(v) for v in a), tuple(float(v) for v in b)))
                    continue
                if olay.tur == "LWPOLYLINE":
                    if not e.closed:
                        continue
                    pts = list(e.get_points("xyb"))
                    if any(abs(float(p[2])) > 1e-12 for p in pts):
                        continue
                    halka = wcs([(float(p[0]), float(p[1])) for p in pts], e.ocs(), float(e.dxf.get("elevation", 0.0)))
                elif olay.tur == "POLYLINE":
                    if not e.is_2d_polyline or not e.is_closed:
                        continue
                    verts = list(e.vertices)
                    if any(abs(float(v.dxf.get("bulge", 0.0))) > 1e-12 for v in verts):
                        continue
                    halka = wcs([(float(v.dxf.location.x), float(v.dxf.location.y)) for v in verts],
                                e.ocs(), float(e.dxf.elevation.z))
                else:
                    yerel = _hatch_halkasi(e)
                    if yerel is None:
                        continue
                    halka = wcs(yerel, e.ocs(), float(e.dxf.elevation.z))
            except (ArithmeticError, TypeError, ValueError, AttributeError, StopIteration):
                continue
            sonuc = _wcs_halka_dikdortgeni(halka)
            if sonuc is not None:
                karsi.append(_BirimKaniti(sonuc[1][0], "rect", tuple(sonuc[0]), "karsi"))
                if izl is not None:
                    izl.kaydet("birim", "karsi_kanit", "aday", handles=(olay.kaynak_handle, *olay.zincir),
                               zincir=olay.zincir, geometri=sonuc[0], olculen=sonuc[1][0],
                               neden="KARSI_OY_BLOK_" + olay.tur,
                               ek={"katman": olay.katman, "yerlesim": olay.yerlesim, "kenarlar": sonuc[1]})
        for parcalar in cizgiler.values():
            for pts, kenarlar in _cizgi_halkalari(parcalar):
                karsi.append(_BirimKaniti(kenarlar[0], "rect", pts, "karsi"))
    return karsi


def _kanit_sayilari(kanitlar):
    """Keep the original greedy groups, pruning only impossible matches.

    Equal point sets must have nearby minimum x/y coordinates, regardless
    of corner order. A call-local grid uses twice the largest possible pair
    tolerance; the unchanged predicate still decides every candidate match.
    """
    kanitlar = list(kanitlar)
    if not kanitlar:
        return 0, 0
    # Non-finite/degenerate evidence keeps the original comparison behaviour
    # (including its exceptions), rather than acquiring new hash semantics.
    if any(not math.isfinite(k.olcu) or k.olcu <= 0 or not k.geometri
           or any(len(p) != 2 or not all(math.isfinite(c) for c in p) for p in k.geometri)
           for k in kanitlar):
        return _kanit_sayilari_dogrusal(kanitlar)
    cell = 2.0 * (max(k.olcu for k in kanitlar) * 1e-8 + 1e-10)
    numerator, denominator = cell.as_integer_ratio()

    def coordinate(value):
        # Exact floor avoids losing neighbouring cells at very large WCS
        # coordinates or on negative/positive cell boundaries.
        n, d = float(value).as_integer_ratio()
        return (n * denominator) // (d * numerator)

    fiziksel = []
    grid = {}
    for k in kanitlar:
        kind = (k.tur, len(k.geometri))
        x = coordinate(min(p[0] for p in k.geometri))
        y = coordinate(min(p[1] for p in k.geometri))
        # Hash traversal order must not change the first matching group:
        # tolerance-based equivalence need not be transitive.
        candidates = sorted(i for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                            for i in grid.get((kind, x + dx, y + dy), ()))
        grup = next((fiziksel[i] for i in candidates
                     if _ayni_fiziksel_geometri(k, fiziksel[i][0])), None)
        if grup is None:
            grup = [k, set()]
            grid.setdefault((kind, x, y), []).append(len(fiziksel))
            fiziksel.append(grup)
        grup[1].add(k.kaynak)
    model = sum("model" in kaynaklar for _, kaynaklar in fiziksel)
    insert_var = any("insert" in kaynaklar for _, kaynaklar in fiziksel)
    return len(fiziksel), model if model else int(insert_var)


def _kanit_sayilari_dogrusal(kanitlar):
    # Model geometrileri ayrı çizilmiş kaynaklar olarak ele alınır. Aynı
    # fiziksel sınır farklı türlerde tekrar edilirse bir kez sayılır.
    fiziksel = []
    for k in kanitlar:
        if not any(_ayni_fiziksel_geometri(k, g[0]) for g in fiziksel):
            fiziksel.append([k, set()])
        grup = next(g for g in fiziksel if _ayni_fiziksel_geometri(k, g[0]))
        grup[1].add(k.kaynak)
    model = sum("model" in kaynaklar for _, kaynaklar in fiziksel)
    # Farklı INSERT bloklarının oluşturulma geçmişi bilinmediği için onların
    # birbirinden bağımsız olduğunu varsaymak güvenli değildir.
    insert_var = any("insert" in kaynaklar for _, kaynaklar in fiziksel)
    return len(fiziksel), model if model else int(insert_var)


def _geometrik_aday(kanit):
    deger = kanit.olcu
    ham_pay = 0.0
    if kanit.tur == "rect" and math.isfinite(deger):
        koordinat_ulp = math.ulp(koordinat_buyuklugu(kanit.geometri))
        # Only resolve rounding at a boundary for well-resolved geometry.
        # Use the same minimum precision as the block transformation check.
        if koordinat_ulp <= math.ldexp(deger, -COZUNURLUK_BIT):
            # Half an ULP per endpoint coordinate gives at most one per
            # difference, or sqrt(2) in the norm. The opposite-side mean
            # retains that bound. Four length ULPs cover arithmetic in the
            # differences, norms and mean.
            ham_pay = math.sqrt(2.0) * koordinat_ulp + 4.0 * math.ulp(deger)

    alt, ust = KISA_KENAR_CM
    uygun = []
    for birim, carpan in CM_KARSILIGI.items():
        cm = deger * carpan
        if not math.isfinite(cm):
            continue
        # Account for the representation of the scale factor and the product.
        pay_cm = ham_pay * carpan + 2.0 * math.ulp(cm) if ham_pay else 0.0
        if max(alt - cm, cm - ust) <= pay_cm:
            uygun.append(birim)
    return uygun[0] if len(uygun) == 1 else None


def _belirsiz_sonuc(
    baslik, medyan, adet, bulgular, mesaj, kod="BIRIM_BELIRSIZ",
    fiziksel=0, bagimsiz=0, geometrik_birim_adayi=None,
):
    if baslik:
        mesaj = _mf("DXF başlığında {0} birimi var; {1}", baslik, mesaj)
    else:
        mesaj = _mf("DXF birim başlığı bilinmiyor; {0}", mesaj)
    mesaj += _m(". Güvenli analiz için kullanıcı birimi açıkça seçmeli.")
    bulgular.append(Bulgu(kod, "HATA", mesaj))
    return BirimSonuc(
        None, baslik, medyan, adet, bulgular, fiziksel, bagimsiz,
        geometrik_birim_adayi,
    )


def _insunits_kodu(doc):
    """Read the raw header code without treating unsupported values as unset."""
    raw = doc.header.get("$INSUNITS", 0)
    try:
        return int(raw)
    except (TypeError, ValueError, OverflowError):
        return None


def birim_tahmin(doc, katmanlar=None):
    kod = _insunits_kodu(doc)
    baslik = INSUNITS_ADLARI.get(kod)
    kanitlar = _birim_kanitlari(doc.modelspace(), katmanlar)
    karsi = _birim_karsi_kanitlari(doc.modelspace(), katmanlar)
    izl = _iz.etkin()
    if izl is not None:
        izl.kaydet("birim", "baslik", "okundu", kosul="$INSUNITS in (0, 4, 5, 6)", olculen=kod,
                   esik=sorted(DESTEKLENEN_INSUNITS), neden=baslik,
                   ek={"kanit_sayisi": len(kanitlar), "katmanlar": sorted(katmanlar) if katmanlar else None})

    if kod not in (None, 0, *DESTEKLENEN_INSUNITS):
        # Real Turkish sheets often keep AutoCAD's imperial template header
        # (inch) while drawn in cm: 96 of 128 real files. Analysis still stops
        # (an inch drawing is possible and inch values overlap the cm range),
        # but the geometric hypothesis is evaluated with the same strict rules
        # so the user is told what the drawing measures.
        geometri = _kanitlardan_tahmin(None, kanitlar, karsi)
        if izl is not None:
            izl.kaydet("birim", "karar", "durdu", kosul="$INSUNITS desteklenen (0/yok, mm, cm, m)", olculen=kod,
                       esik=sorted(DESTEKLENEN_INSUNITS), neden="BIRIM_BASLIK_DESTEKLENMIYOR",
                       ek={"geometrik_birim_adayi": geometri.birim})
        kisa = [k.olcu for k in kanitlar]
        fiziksel_adet, bagimsiz_adet = _kanit_sayilari(kanitlar)
        return _belirsiz_sonuc(
            baslik, statistics.median(kisa) if kisa else None, len(kisa), [],
            _mf("DXF $INSUNITS={0} desteklenmiyor; geometri mm/cm/m birimine çevrilerek yorumlanmadı", kod),
            kod="BIRIM_BASLIK_DESTEKLENMIYOR", fiziksel=fiziksel_adet, bagimsiz=bagimsiz_adet,
            geometrik_birim_adayi=geometri.birim,
        )
    if not kanitlar and katmanlar:
        cizgi = _cizgi_dongusu_sonucu(doc.modelspace(), katmanlar, baslik)
        if cizgi is not None:
            if izl is not None:
                izl.kaydet("birim", "karar", "durdu",
                           kosul="kolon katmanlarinda yalniz dort-LINE dikdortgen: birim secilmez",
                           olculen={"adet": cizgi.adet, "medyan": cizgi.medyan}, neden="BIRIM_YALNIZ_CIZGI_KOLON")
            return cizgi
    return _kanitlardan_tahmin(baslik, kanitlar, karsi)


def _cizgi_dongusu_kanitlari(msp, katmanlar):
    from pafta.kolon import _dikdortgen_line_donguleri
    kanitlar = []
    for points, sides, _area, _handles, _entities in _dikdortgen_line_donguleri(msp, katmanlar):
        pts = tuple((float(x), float(y)) for x, y in points)
        if sides and sides[0] > 0 and all(math.isfinite(c) for p in pts for c in p):
            kanitlar.append(_BirimKaniti(sides[0], "rect", pts, "model"))
    return kanitlar


def _cizgi_dongusu_sonucu(msp, katmanlar, baslik):
    """Explain a stop when the column layers hold only four-LINE rectangles.

    CYPECAD and similar tools draw every column as four separate LINEs, so a
    sheet has no polyline/circle/hatch evidence at all. Such rectangles never
    select a unit and give no unit candidate: on the 128-sheet benchmark the
    LINE rectangles on column layers were mostly label boxes and detail parts
    wherever real polyline columns existed, and identical squares can be true
    columns (E05: 0.3 m) or symbols (E07/E09: 100 x 100 units, real sections in
    a table) with nothing in the geometry to tell them apart. The message
    states the measured size in each unit so the user can choose (docs §34).
    Returns None when there are no such rectangles.
    """
    dongu = _cizgi_dongusu_kanitlari(msp, katmanlar)
    if not dongu:
        return None
    medyan = statistics.median(k.olcu for k in dongu)
    ayni = len({round(k.olcu, 9) for k in dongu}) == 1
    mesaj = _mf("kolon katmanlarında yalnız dört ayrı çizgiden oluşan {0} dikdörtgen var (polyline, daire veya tarama yok); kısa kenar medyanı {1:g} çizim birimi: mm ise {2:g} cm, cm ise {3:g} cm, m ise {4:g} cm. Çizgi dikdörtgenleri birimi tek başına belirlemez; kolonlar sembol olarak çizilmiş de olabilir",
                len(dongu), medyan, medyan * CM_KARSILIGI["mm"], medyan * CM_KARSILIGI["cm"], medyan * CM_KARSILIGI["m"])
    if ayni and len(dongu) >= MIN_ORNEK:
        mesaj += _m(" (hepsi aynı ölçüde)")
    fiziksel, bagimsiz = _kanit_sayilari(dongu)
    return _belirsiz_sonuc(
        baslik, statistics.median(k.olcu for k in dongu), len(dongu), [], mesaj,
        kod="BIRIM_YALNIZ_CIZGI_KOLON", fiziksel=fiziksel, bagimsiz=bagimsiz,
    )


def _kanitlardan_tahmin(baslik, kanitlar, karsi=()):
    kisa = [k.olcu for k in kanitlar]
    dikdortgen_adedi = sum(k.tur == "rect" for k in kanitlar)
    fiziksel_adet, bagimsiz_adet = _kanit_sayilari(kanitlar)
    bulgular = []
    izl = _iz.etkin()

    def izle(karar, neden, kosul, olculen=None, esik=None, **ek):
        izl.kaydet("birim", "karar", karar, kosul=kosul, olculen=olculen, esik=esik, neden=neden,
                   ek={"baslik": baslik, "ornek": len(kisa), "dikdortgen": dikdortgen_adedi,
                       "fiziksel": fiziksel_adet, "bagimsiz": bagimsiz_adet, **ek})

    if izl is not None:
        izl.kaydet("birim", "sayim", "sayildi",
                   kosul="ayni fiziksel geometri bir kez; model kaynaklari bagimsiz, bloklar tek kaynak",
                   olculen={"ornek": len(kisa), "fiziksel": fiziksel_adet, "bagimsiz": bagimsiz_adet,
                            "dikdortgen": dikdortgen_adedi})

    if not kisa:
        if izl is not None:
            izle("durdu", "BIRIM_BELIRSIZ", "en az bir dogrulanmis ornek", 0, 1)
        return _belirsiz_sonuc(
            baslik, None, 0, bulgular,
            _m("doğrulanmış dikdörtgen veya daire çapı örneği yok"), fiziksel=fiziksel_adet, bagimsiz=bagimsiz_adet,
        )

    med = statistics.median(kisa)
    if bagimsiz_adet < MIN_ORNEK or dikdortgen_adedi == 0:
        if izl is not None:
            izle("durdu", "BIRIM_BELIRSIZ", "bagimsiz kaynak >= MIN_ORNEK ve en az bir dikdortgen",
                 {"bagimsiz": bagimsiz_adet, "dikdortgen": dikdortgen_adedi}, {"MIN_ORNEK": MIN_ORNEK}, medyan=med)
        return _belirsiz_sonuc(
            baslik, med, len(kisa), bulgular,
            _mf("Yalnızca {0} geometrik örnek var (en az {1} bağımsız kaynak ve bir doğrulanmış dikdörtgen gerekli)", bagimsiz_adet, MIN_ORNEK),
            fiziksel=fiziksel_adet, bagimsiz=bagimsiz_adet,
        )

    adaylar = [_geometrik_aday(kanit) for kanit in kanitlar]
    bulunanlar = {aday for aday in adaylar if aday is not None}
    if izl is not None:
        dagilim = {}
        for aday in adaylar:
            dagilim[str(aday)] = dagilim.get(str(aday), 0) + 1
        izl.kaydet("birim", "aday", "aday",
                   kosul="kisa kenar * cm_karsiligi KISA_KENAR_CM araliginda tek birim (dikdortgende ULP payli)",
                   olculen={"dagilim": dagilim, "medyan": med}, esik={"KISA_KENAR_CM": KISA_KENAR_CM,
                                                                      "CM_KARSILIGI": CM_KARSILIGI})
    if len(bulunanlar) > 1:
        if izl is not None:
            izle("durdu", "BIRIM_GEO_TUTARSIZ", "tum olculer tek birim araligina duser", sorted(bulunanlar), 1)
        return _belirsiz_sonuc(
            baslik, med, len(kisa), bulgular,
            _m("doğrulanmış geometrik ölçüler farklı birim aralıklarına düşüyor; otomatik seçim yapılmadı"),
            kod="BIRIM_GEO_TUTARSIZ", fiziksel=fiziksel_adet, bagimsiz=bagimsiz_adet,
        )

    if not bulunanlar:
        if izl is not None:
            izle("durdu", "BIRIM_BELIRSIZ", "olculer KISA_KENAR_CM araligina en az bir birimde uyar", med,
                 KISA_KENAR_CM)
        return _belirsiz_sonuc(
            baslik, med, len(kisa), bulgular,
            _mf("doğrulanmış geometrik ölçüler güvenilir aralığa uymuyor (medyan {0:.2f})", med), fiziksel=fiziksel_adet, bagimsiz=bagimsiz_adet,
        )

    birim = next(iter(bulunanlar))
    if any(aday is None for aday in adaylar):
        if izl is not None:
            izle("durdu", "BIRIM_GEO_TUTARSIZ", "her olcu ayni birimi destekler",
                 {"desteksiz": sum(a is None for a in adaylar), "birim": birim}, 0)
        return _belirsiz_sonuc(
            baslik, med, len(kisa), bulgular,
            _m("geometrik ölçüler tutarlı bir birim aralığını desteklemiyor; otomatik seçim yapılmadı"),
            kod="BIRIM_GEO_TUTARSIZ", fiziksel=fiziksel_adet, bagimsiz=bagimsiz_adet,
        )

    # CD-07: a verified rectangle drawn as legacy POLYLINE, HATCH or four
    # LINEs on the same layers that supports only another unit is the same
    # kind of contradiction as a dissenting LWPOLYLINE. It stops the
    # automatic choice; it was previously dropped before the decision.
    # A section that fits no unit range is a contradiction too, when it is
    # not smaller than every voting section: the wrong-unit risk is voting
    # marks that are smaller than the real sections (CD-07 "denge": ten times
    # larger columns drawn as LINEs). A box smaller than every voting section
    # (a label frame) cannot make the voting sections ten times too large.
    en_kucuk = min(k.olcu for k in kanitlar)
    celisen = sorted({a or "-" for k, a in ((k, _geometrik_aday(k)) for k in karsi)
                      if a != birim and (a is not None or k.olcu >= en_kucuk)})
    if celisen:
        if izl is not None:
            izle("durdu", "BIRIM_GEO_TUTARSIZ", "baska CAD gosterimindeki dogrulanmis kesitler ayni birimi destekler",
                 {"secilen": birim, "karsi_birimler": celisen, "karsi_adet": len(karsi)}, birim)
        return _belirsiz_sonuc(
            baslik, med, len(kisa), bulgular,
            _mf("aynı katmanlarda başka CAD gösterimiyle (eski POLYLINE, tarama veya dört çizgi) çizilmiş doğrulanmış kesitler {0} birimini destekliyor, polyline/daire kanıtı ise {1}; otomatik seçim yapılmadı", ", ".join(celisen), birim),
            kod="BIRIM_GEO_TUTARSIZ", fiziksel=fiziksel_adet, bagimsiz=bagimsiz_adet,
        )

    if baslik and baslik != birim:
        if izl is not None:
            izle("durdu", "BIRIM_BASLIK_UYUSMUYOR", "baslik birimi == geometrik birim", birim, baslik)
        return _belirsiz_sonuc(
            baslik, med, len(kisa), bulgular,
            _mf("yeterli geometri {0} birimini destekliyor; başlıkla çelişki otomatik çözülemedi", birim),
            kod="BIRIM_BASLIK_UYUSMUYOR", fiziksel=fiziksel_adet,
            bagimsiz=bagimsiz_adet, geometrik_birim_adayi=birim,
        )

    if izl is not None:
        izle("secildi", birim, "yeterli bagimsiz ornek, tek birim araligi, baslikla celiski yok", birim,
             medyan=med)
    return BirimSonuc(
        birim, baslik, med, len(kisa), bulgular, fiziksel_adet,
        bagimsiz_adet, geometrik_birim_adayi=birim,
    )
