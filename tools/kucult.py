"""Delta-debugging reducer for CAD drawings (EXPERIMENT, not released).

Given a DXF drawing and a *condition* ``kosul(doc_path) -> bool`` that says
whether the SAME anchored failure is still present, this tool removes as much
of the drawing as it can while the condition stays true, and writes the
smallest drawing it found.

    python -m tools.kucult <input.dxf> <out_dir> --kosul <module:function>
        [--butce-s 1800] [--birim cm] [--koru-yaricap R] [--tekil-sinir 3000]

``--kosul`` is ``package.module:function`` or ``path/to/file.py:function``.
The function receives the path of a candidate drawing (a copy inside
``out_dir``) and returns True when the failure is still there. Use the
helpers below (``kosul_yap`` + anchored predicates) to build one from a
failure description; never use "a count changed" as a condition: a count
changes for many unrelated reasons and the reduction would chase the wrong
failure.

Safety: the input is only read. Work happens on a copy in ``out_dir``; the
tool refuses an ``out_dir`` that contains the input or is not empty, and it
checks the input SHA-256 before and after.

Algorithm (complement-first ddmin, Zeller & Hildebrandt 2002):
  1. model-space entities grouped by grid cells (4x4, 8x8, 16x16 over the
     kept entities' centres), cells far from the anchor tried first;
  2. groups by layer;
  3. single entities (far from the anchor first), if few enough;
  4. on a re-read copy: paperspace entities, unused block definitions,
     unused layers, unused text styles (all at once first, ddmin if that
     loses the failure).
Handles are preserved: entities are copied as they are, never renumbered.
Header ($INSUNITS etc.), extension dictionaries (XCLIP / spatial filters),
invisibility flags and every kept entity are written unchanged. Block
definitions are not reduced internally.

Every trial is logged to ``out_dir/kucultme.jsonl``; the summary to
``out_dir/ozet.json``. Results are cached by the kept set. The result is
1-minimal with respect to the groups tried (removing any single remaining
candidate loses the failure) only when the single-entity phase completed;
a failure that depends on global context (counts, extents, the whole
drawing's unit evidence) may not reduce much: the summary says so.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib
import importlib.util
import json
import math
import shutil
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Iterable

import ezdxf
from ezdxf import bbox as ezbbox

# Default analysis settings for the helper conditions; the CLI's --birim
# fills ``birim_zorla``. A condition built with explicit settings wins.
ANALIZ_AYARLARI: dict = {"birim_zorla": None}


# --------------------------------------------------------------------------
# Analysis and condition helpers
# --------------------------------------------------------------------------

_ANALIZ_ONBELLEGI: dict = {}


def analiz_et(doc_path, *, birim_zorla=None, analiz_bolgesi=None, kapsam_onayli=True,
              bolge_profili=True) -> dict:
    """Run the normal analysis entry (``KatPaftasi.temizle``) on ``doc_path``.

    Outputs go to ``<doc_path.parent>/analiz/``. Returns the report dict; an
    exception is returned as ``{"_hata": {"tur": ..., "mesaj": ...}}`` (a unit
    stop is ``tur == "BirimBelirsizHatasi"``), so a crash can be a condition.
    One analysis per file version and settings (several predicates share it).
    """
    from pafta.kat import KatPaftasi

    path = Path(doc_path)
    if birim_zorla is None:
        birim_zorla = ANALIZ_AYARLARI.get("birim_zorla")
    stat = path.stat()
    anahtar = (str(path.resolve()), stat.st_mtime_ns, stat.st_size, birim_zorla,
               tuple(analiz_bolgesi) if analiz_bolgesi else None, kapsam_onayli, bolge_profili)
    if anahtar in _ANALIZ_ONBELLEGI:
        return _ANALIZ_ONBELLEGI[anahtar]
    cikis = path.parent / "analiz"
    cikis.mkdir(parents=True, exist_ok=True)
    try:
        with KatPaftasi(path, birim_zorla=birim_zorla, analiz_bolgesi=analiz_bolgesi,
                        kapsam_onayli=kapsam_onayli and analiz_bolgesi is None,
                        bolge_profili=bolge_profili) as kp:
            sonuc = kp.temizle(cikis / "temiz.dxf").to_dict()
    except Exception as exc:  # the failure under study may be a crash
        sonuc = {"_hata": {"tur": type(exc).__name__, "mesaj": str(exc)}}
    _ANALIZ_ONBELLEGI.clear()  # keep at most one report in memory
    _ANALIZ_ONBELLEGI[anahtar] = sonuc
    return sonuc


MOTOR_LISTELERI = {
    "dikey": "dikey_elemanlar",
    "kiris": "kiris_adaylari",
    "perde": "geometrik_perde_adaylari",
    "aks": "kaynak_aks_adaylari",
}
MOTOR_SINIF_ALANI = {"dikey": "sinif", "kiris": "guven", "perde": "sinif", "aks": "durum"}


def tespitler(rapor: dict, motor: str | None = None) -> Iterable[tuple[str, dict]]:
    """(engine, detection) pairs of the report; ``motor=None`` for all engines."""
    for ad, anahtar in MOTOR_LISTELERI.items():
        if motor is not None and ad != motor:
            continue
        for tespit in rapor.get(anahtar) or ():
            if isinstance(tespit, dict):
                yield ad, tespit


def tespit_handlelari(tespit: dict) -> set[str]:
    """Source handles a detection names (source entity, INSERT and its chain)."""
    out: set[str] = set()
    for anahtar in ("kaynak_handleleri", "kaynak_handle", "kaynak_insert_handle", "insert_zinciri"):
        deger = tespit.get(anahtar)
        if isinstance(deger, str):
            deger = [deger]
        for h in deger or ():
            if isinstance(h, str) and h:
                out.add(h.upper())
    return out


def _noktalar(deger) -> list[tuple[float, float]]:
    if not isinstance(deger, (list, tuple)) or not deger:
        return []
    if len(deger) >= 2 and all(isinstance(v, (int, float)) for v in deger[:2]):
        return [(float(deger[0]), float(deger[1]))]
    out = []
    for p in deger:
        out.extend(_noktalar(p))
    return out


def tespit_geometrisi(tespit: dict) -> list[tuple[float, float]]:
    """WCS points of a detection (polyline order where the report has one)."""
    for anahtar in ("geometri", "source_contour_wcs_raw", "geometri_noktalari", "merkez"):
        pts = _noktalar(tespit.get(anahtar))
        if pts:
            return pts
    return []


def _nokta_dogru(p, a, b) -> float:
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / L2))
    return math.hypot(p[0] - ax - t * dx, p[1] - ay - t * dy)


def _kesisir(a, b, c, d) -> bool:
    def yon(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    d1, d2, d3, d4 = yon(c, d, a), yon(c, d, b), yon(a, b, c), yon(a, b, d)
    return (d1 * d2 < 0) and (d3 * d4 < 0)


def geometri_dogru_uzakligi(pts, p, q) -> float:
    """Smallest distance between the detection's polyline ``pts`` and segment P-Q."""
    if not pts:
        return math.inf
    if len(pts) == 1:
        return _nokta_dogru(pts[0], p, q)
    best = math.inf
    for a, b in zip(pts, pts[1:]):
        if _kesisir(a, b, p, q):
            return 0.0
        best = min(best, _nokta_dogru(a, p, q), _nokta_dogru(b, p, q),
                   _nokta_dogru(p, a, b), _nokta_dogru(q, a, b))
    return best


@dataclass
class Yuklem:
    """One anchored statement about a report; ``capa_*`` guide the reducer."""
    aciklama: str
    sina: Callable[[dict], bool]
    capa_handlelari: tuple[str, ...] = ()
    capa_noktalari: tuple[tuple[float, float], ...] = ()


def handle_sinifi(handle: str, deger: str, motor: str = "dikey", alan: str | None = None) -> Yuklem:
    """The source entity ``handle`` is classified as ``deger`` by engine ``motor``
    (field ``alan``: dikey/perde ``sinif``, kiris ``guven``)."""
    h = handle.upper()
    alan = alan or MOTOR_SINIF_ALANI.get(motor, "sinif")

    def sina(rapor):
        return any(h in tespit_handlelari(t) and t.get(alan) == deger for _, t in tespitler(rapor, motor))
    return Yuklem(f"{motor}: handle {h} -> {alan} == {deger}", sina, (h,))


def handle_tespitte(handle: str, motor: str | None = None) -> Yuklem:
    """A detection exists whose source handles include ``handle``."""
    h = handle.upper()

    def sina(rapor):
        return any(h in tespit_handlelari(t) for _, t in tespitler(rapor, motor))
    return Yuklem(f"{motor or 'any'}: a detection names handle {h}", sina, (h,))


def segment_yakininda_tespit_yok(p, q, uzaklik: float, motor: str | None = None) -> Yuklem:
    """No detection's geometry lies within ``uzaklik`` of segment P-Q (a miss)."""
    p = (float(p[0]), float(p[1]))
    q = (float(q[0]), float(q[1]))

    def sina(rapor):
        if "_hata" in rapor:
            return False  # an analysis that stopped is a different failure
        return not any(geometri_dogru_uzakligi(tespit_geometrisi(t), p, q) <= uzaklik
                       for _, t in tespitler(rapor, motor))
    orta = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
    return Yuklem(f"{motor or 'any'}: no detection within {uzaklik} of {p}-{q}", sina, (), (p, q, orta))


def birim_karari(birim: str) -> Yuklem:
    """The unit decision is ``birim`` (``"DURMA"`` = the analysis stopped on units)."""
    def sina(rapor):
        if birim == "DURMA":
            return rapor.get("_hata", {}).get("tur") == "BirimBelirsizHatasi"
        return "_hata" not in rapor and rapor.get("birim") == birim
    return Yuklem(f"unit decision == {birim}", sina)


def analiz_hatasi(tur: str, metin_parcasi: str = "") -> Yuklem:
    """The analysis raises ``tur`` whose message contains ``metin_parcasi``."""
    def sina(rapor):
        hata = rapor.get("_hata") or {}
        return hata.get("tur") == tur and metin_parcasi in hata.get("mesaj", "")
    return Yuklem(f"analysis raises {tur} '{metin_parcasi}'", sina)


def bulgu_var(kod: str, handle: str | None = None) -> Yuklem:
    """A finding ``kod`` exists (on ``handle`` if given)."""
    h = handle.upper() if handle else None

    def sina(rapor):
        for b in rapor.get("bulgular") or ():
            if b.get("kod") == kod and (h is None or str(b.get("handle") or "").upper() == h):
                return True
        return False
    return Yuklem(f"finding {kod}" + (f" on {h}" if h else ""), sina, (h,) if h else ())


def degil(y: Yuklem) -> Yuklem:
    return Yuklem(f"NOT ({y.aciklama})", lambda r: not y.sina(r), y.capa_handlelari, y.capa_noktalari)


@dataclass
class Kosul:
    """Callable condition: all predicates hold on the analysis of ``doc_path``.

    ``korunan_handlelar`` are never removed by the reducer (the anchors): they
    must be present for the failure to mean the same thing.
    """
    yuklemler: tuple[Yuklem, ...]
    analiz_ayarlari: dict = field(default_factory=dict)
    korunan_handlelar: tuple[str, ...] = ()
    capa_noktalari: tuple[tuple[float, float], ...] = ()
    aciklama: str = ""

    def __call__(self, doc_path) -> bool:
        rapor = analiz_et(doc_path, **self.analiz_ayarlari)
        return all(y.sina(rapor) for y in self.yuklemler)


def kosul_yap(*yuklemler: Yuklem, **analiz_ayarlari) -> Kosul:
    """Build a condition from anchored predicates (all must hold)."""
    handles = tuple(dict.fromkeys(h for y in yuklemler for h in y.capa_handlelari))
    noktalar = tuple(p for y in yuklemler for p in y.capa_noktalari)
    return Kosul(tuple(yuklemler), analiz_ayarlari, handles, noktalar,
                 " AND ".join(y.aciklama for y in yuklemler))


# --------------------------------------------------------------------------
# Reducer
# --------------------------------------------------------------------------

class KucultmeHatasi(RuntimeError):
    pass


def sha256(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blok in iter(lambda: f.read(1 << 20), b""):
            h.update(blok)
    return h.hexdigest()


def kosul_yukle(spec: str) -> Callable:
    """``pkg.mod:fn`` or ``path/file.py:fn``."""
    mod_ad, _, fn_ad = spec.rpartition(":")
    if not mod_ad or not fn_ad:
        raise KucultmeHatasi(f"--kosul must be module:function, got {spec!r}")
    if mod_ad.endswith(".py"):
        yol = Path(mod_ad).resolve()
        ozel = importlib.util.spec_from_file_location(f"_kucult_kosul_{yol.stem}", yol)
        mod = importlib.util.module_from_spec(ozel)
        ozel.loader.exec_module(mod)
    else:
        mod = importlib.import_module(mod_ad)
    return getattr(mod, fn_ad)


def _cikis_dizini_dogrula(girdi: Path, cikis: Path) -> None:
    girdi_r = girdi.resolve()
    cikis_r = cikis.resolve()
    if cikis_r == girdi_r or cikis_r in girdi_r.parents:
        raise KucultmeHatasi(f"refusing: out_dir {cikis} contains the input {girdi}")
    if cikis_r.exists():
        if not cikis_r.is_dir():
            raise KucultmeHatasi(f"refusing: out_dir {cikis} is not a directory")
        if any(cikis_r.iterdir()):
            raise KucultmeHatasi(f"refusing: out_dir {cikis} is not empty")


def _merkez(entity, cache) -> tuple[float, float] | None:
    try:
        ext = ezbbox.extents([entity], cache=cache, fast=True)
        if ext.has_data:
            c = ext.center
            if math.isfinite(c.x) and math.isfinite(c.y):
                return (float(c.x), float(c.y))
    except Exception:
        pass
    for attr in ("insert", "start", "center", "location"):
        try:
            p = entity.dxf.get(attr)
        except Exception:
            p = None
        if p is not None:
            return (float(p[0]), float(p[1]))
    return None


@dataclass
class Sonuc:
    ozet: dict
    cikti: Path


class Kucultucu:
    def __init__(self, girdi, cikis, kosul, *, butce_s=1800.0, koru_yaricap=0.0,
                 tekil_sinir=3000, denemeleri_sakla=False, log=print):
        self.girdi = Path(girdi)
        self.cikis = Path(cikis)
        self.kosul = kosul
        self.butce_s = float(butce_s)
        self.koru_yaricap = float(koru_yaricap)
        self.tekil_sinir = int(tekil_sinir)
        self.denemeleri_sakla = denemeleri_sakla
        self.log = log
        self.adim = 0
        self.onbellek: dict[str, bool] = {}
        self.basla = 0.0
        self.butce_asildi = False

    # ---- bookkeeping -----------------------------------------------------
    def _kaydet(self, kayit: dict) -> None:
        with open(self.cikis / "kucultme.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(kayit, ensure_ascii=False) + "\n")

    def _sure(self) -> float:
        return time.perf_counter() - self.basla

    def _butce_var(self) -> bool:
        if self._sure() >= self.butce_s:
            self.butce_asildi = True
            return False
        return True

    def _dene(self, evre: str, anahtar: str, yaz: Callable[[Path], None], kaldirilan: int,
              kalan: int) -> bool:
        """Write a candidate with ``yaz`` and run the condition (cached by ``anahtar``)."""
        if anahtar in self.onbellek:
            self._kaydet({"adim": None, "evre": evre, "kaldirilan": kaldirilan, "kalan": kalan,
                          "sonuc": self.onbellek[anahtar], "onbellek": True, "sure_s": 0.0})
            return self.onbellek[anahtar]
        self.adim += 1
        t0 = time.perf_counter()
        dizin = self.cikis / "denemeler" / f"{self.adim:05d}"
        dizin.mkdir(parents=True)
        aday = dizin / "aday.dxf"
        hata = None
        try:
            yaz(aday)
            sonuc = bool(self.kosul(aday))
        except Exception as exc:  # a broken candidate never counts as the failure
            sonuc, hata = False, f"{type(exc).__name__}: {exc}"
        sure = time.perf_counter() - t0
        self.onbellek[anahtar] = sonuc
        kayit = {"adim": self.adim, "evre": evre, "kaldirilan": kaldirilan, "kalan": kalan,
                 "sonuc": sonuc, "onbellek": False, "sure_s": round(sure, 3),
                 "toplam_s": round(self._sure(), 3)}
        if hata:
            kayit["hata"] = hata
        self._kaydet(kayit)
        if not self.denemeleri_sakla:
            shutil.rmtree(dizin, ignore_errors=True)
        return sonuc

    # ---- ddmin -----------------------------------------------------------
    def _ddmin(self, evre: str, gruplar: list[list], dene: Callable[[list[list]], bool]) -> list[list]:
        """Complement-first ddmin over ``gruplar`` (ordered: first = tried first).

        Returns the kept groups. Stops on budget. ``dene(kept_groups)`` says
        whether the failure persists with only those groups kept.
        """
        items = list(gruplar)
        if not items:
            return items
        if self._butce_var() and dene([]):
            return []
        n = 2
        while len(items) >= 2 and self._butce_var():
            n = min(n, len(items))
            boy = len(items) / n
            parcalar = [items[int(i * boy):int((i + 1) * boy)] for i in range(n)]
            azaldi = False
            for i, parca in enumerate(parcalar):
                if not self._butce_var():
                    break
                kalan = [g for j, p in enumerate(parcalar) if j != i for g in p]
                if dene(kalan):
                    items = kalan
                    n = max(n - 1, 2)
                    azaldi = True
                    break
            if not azaldi:
                if n >= len(items):
                    break
                n = min(2 * n, len(items))
        if len(items) == 1 and self._butce_var() and dene([]):
            return []
        return items

    # ---- model space phase (in memory) -------------------------------------
    def _msp_evresi(self, doc) -> tuple[list, bool]:
        msp = doc.modelspace()
        space = msp.entity_space
        tum = list(space.entities)
        sira = {id(e): i for i, e in enumerate(tum)}
        handle = {id(e): str(e.dxf.handle).upper() for e in tum}
        cache = ezbbox.Cache()
        merkez = {id(e): _merkez(e, cache) for e in tum}

        # Anchor point: centre of the anchor entities, plus condition points.
        korunan_h = {h.upper() for h in getattr(self.kosul, "korunan_handlelar", ()) or ()}
        capa_pts = [merkez[id(e)] for e in tum if handle[id(e)] in korunan_h and merkez[id(e)]]
        capa_pts += [tuple(p) for p in getattr(self.kosul, "capa_noktalari", ()) or ()]
        capa = None
        if capa_pts:
            capa = (sum(p[0] for p in capa_pts) / len(capa_pts), sum(p[1] for p in capa_pts) / len(capa_pts))
        korunan = {id(e) for e in tum if handle[id(e)] in korunan_h}
        if capa is not None and self.koru_yaricap > 0:
            korunan |= {id(e) for e in tum if merkez[id(e)] and
                        math.dist(merkez[id(e)], capa) <= self.koru_yaricap}
        self.capa = capa
        self.korunan_sayisi = len(korunan)

        kept = [e for e in tum if id(e) not in korunan]  # removable candidates still kept

        def yaz_ile(aday_ids: set[int]):
            def yaz(path: Path):
                space.entities = [e for e in tum if id(e) in korunan or id(e) in aday_ids]
                try:
                    doc.saveas(path)
                finally:
                    space.entities = tum
            return yaz

        def dene_fn(evre):
            def dene(gruplar):
                ids = {id(e) for g in gruplar for e in g}
                anahtar = "msp:" + hashlib.sha1(
                    ",".join(sorted(handle[i] for i in ids)).encode()).hexdigest()
                return self._dene(evre, anahtar, yaz_ile(ids), len(kept) - len(ids), len(ids) + len(korunan))
            return dene

        def uzaklik(p):
            if p is None:
                return math.inf  # no position: try removing first
            return 0.0 if capa is None else math.dist(p, capa)

        def grup_merkezi(g):
            pts = [merkez[id(e)] for e in g if merkez[id(e)]]
            if not pts:
                return None
            return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))

        def sirala(gruplar):
            # far from the anchor first; without an anchor, drawing order
            if capa is None:
                return sorted(gruplar, key=lambda g: sira[id(g[0])])
            return sorted(gruplar, key=lambda g: (-uzaklik(grup_merkezi(g)), sira[id(g[0])]))

        evreler = []
        for k in (4, 8, 16):
            evreler.append((f"izgara-{k}x{k}", k))
        evreler.append(("katman", None))
        evreler.append(("tekil", None))
        for evre, k in evreler:
            if not kept or not self._butce_var():
                break
            onceki = len(kept)
            if evre.startswith("izgara"):
                pts = [merkez[id(e)] for e in kept if merkez[id(e)]]
                gruplar: dict = {}
                if pts:
                    x0 = min(p[0] for p in pts)
                    y0 = min(p[1] for p in pts)
                    w = (max(p[0] for p in pts) - x0) or 1.0
                    h = (max(p[1] for p in pts) - y0) or 1.0
                for e in kept:
                    p = merkez[id(e)]
                    if p is None:
                        key = ("konumsuz",)
                    else:
                        key = (min(k - 1, int((p[0] - x0) / w * k)), min(k - 1, int((p[1] - y0) / h * k)))
                    gruplar.setdefault(key, []).append(e)
                liste = sirala(list(gruplar.values()))
                if len(liste) < 2 and k != 4:
                    continue
            elif evre == "katman":
                gruplar = {}
                for e in kept:
                    gruplar.setdefault(str(e.dxf.get("layer", "0")).upper(), []).append(e)
                liste = sirala(list(gruplar.values()))
            else:
                if len(kept) > self.tekil_sinir:
                    self._kaydet({"evre": "tekil", "atlandi": True, "kalan": len(kept),
                                  "neden": f"more than --tekil-sinir {self.tekil_sinir} entities"})
                    continue
                liste = sirala([[e] for e in kept])
            t0 = time.perf_counter()
            secilen = self._ddmin(evre, liste, dene_fn(evre))
            ids = {id(e) for g in secilen for e in g}
            kept = [e for e in tum if id(e) in ids]
            self._kaydet({"evre": evre, "bitti": True, "grup_sayisi": len(liste), "once": onceki,
                          "sonra": len(kept), "sure_s": round(time.perf_counter() - t0, 3)})
            self.log(f"  {evre}: {onceki} -> {len(kept)} candidates ({len(liste)} groups)")
            if evre == "tekil":
                self.tekil_tamam = not self.butce_asildi
        if not kept:
            self.tekil_tamam = not self.butce_asildi
        kalan_ids = {id(x) for x in kept}
        return [e for e in tum if id(e) in korunan or id(e) in kalan_ids]

    # ---- table phase (on re-read copies) ------------------------------------
    @staticmethod
    def _kullanilan_bloklar(doc) -> set[str]:
        kullanilan: set[str] = set()
        bekleyen: list[str] = []

        def tara(entities):
            for e in entities:
                t = e.dxftype()
                ad = None
                if t == "INSERT":
                    ad = e.dxf.get("name")
                elif t in ("DIMENSION", "ARC_DIMENSION", "LARGE_RADIAL_DIMENSION"):
                    ad = e.dxf.get("geometry")
                if ad and ad.upper() not in kullanilan:
                    kullanilan.add(ad.upper())
                    bekleyen.append(ad)

        for layout in doc.layouts:
            tara(layout)
        while bekleyen:
            ad = bekleyen.pop()
            blk = doc.blocks.get(ad)
            if blk is not None:
                tara(blk)
        return kullanilan

    @staticmethod
    def _tum_varliklar(doc):
        for layout in doc.layouts:
            yield from layout
        for blk in doc.blocks:
            yield from blk
            if blk.block is not None:
                yield blk.block

    def _tablo_evresi(self, en_iyi: Path) -> Path:
        def oku():
            return ezdxf.readfile(en_iyi)

        def adim(evre: str, adaylar_fn: Callable, sil_fn: Callable):
            nonlocal en_iyi
            if not self._butce_var():
                return
            doc = oku()
            adaylar = sorted(adaylar_fn(doc))
            if not adaylar:
                return
            taban = sha256(en_iyi)

            def yaz_ile(silinecek):
                def yaz(path):
                    d = oku()
                    for ad in silinecek:
                        sil_fn(d, ad)
                    d.saveas(path)
                return yaz

            def dene(gruplar):
                silinecek = [a for a in adaylar if [a] not in gruplar]
                anahtar = f"{evre}:{taban}:" + hashlib.sha1("\n".join(silinecek).encode()).hexdigest()
                return self._dene(evre, anahtar, yaz_ile(silinecek), len(silinecek), len(gruplar))

            t0 = time.perf_counter()
            secilen = self._ddmin(evre, [[a] for a in adaylar], dene)
            silinecek = [a for a in adaylar if [a] not in secilen]
            if silinecek:
                yeni = self.cikis / f"_ara_{evre}.dxf"
                yaz_ile(silinecek)(yeni)
                en_iyi = yeni
            self._kaydet({"evre": evre, "bitti": True, "aday": len(adaylar), "silinen": len(silinecek),
                          "sure_s": round(time.perf_counter() - t0, 3)})
            self.log(f"  {evre}: removed {len(silinecek)} of {len(adaylar)}")

        def paperspace_adaylari(doc):
            return [l.name for l in doc.layouts if not l.is_modelspace and len(l)]

        def paperspace_sil(doc, ad):
            doc.layouts.get(ad).delete_all_entities()

        def blok_adaylari(doc):
            kullanilan = self._kullanilan_bloklar(doc)
            return [b.name for b in doc.blocks
                    if not b.is_any_layout and b.name.upper() not in kullanilan]

        def blok_sil(doc, ad):
            doc.blocks.delete_block(ad, safe=False)

        def katman_adaylari(doc):
            kullanilan = {str(e.dxf.get("layer", "0")).upper() for e in self._tum_varliklar(doc)}
            sabit = {"0", "DEFPOINTS", str(doc.header.get("$CLAYER", "0")).upper()}
            return [l.dxf.name for l in doc.layers
                    if l.dxf.name.upper() not in kullanilan | sabit]

        def katman_sil(doc, ad):
            doc.layers.remove(ad)

        def stil_adaylari(doc):
            kullanilan = {"STANDARD"}
            for e in self._tum_varliklar(doc):
                if e.dxf.hasattr("style"):
                    kullanilan.add(str(e.dxf.style).upper())
            for ds in doc.dimstyles:
                if ds.dxf.hasattr("dimtxsty"):
                    kullanilan.add(str(ds.dxf.dimtxsty).upper())
            kullanilan.add(str(doc.header.get("$TEXTSTYLE", "Standard")).upper())
            return [s.dxf.name for s in doc.styles
                    if s.dxf.name and s.dxf.name.upper() not in kullanilan]

        def stil_sil(doc, ad):
            doc.styles.remove(ad)

        adim("paperspace", paperspace_adaylari, paperspace_sil)
        adim("bloklar", blok_adaylari, blok_sil)  # after paperspace: fewer references
        adim("katmanlar", katman_adaylari, katman_sil)
        adim("yazi_stilleri", stil_adaylari, stil_sil)
        return en_iyi

    # ---- main ------------------------------------------------------------------
    def calistir(self) -> Sonuc:
        if not self.girdi.is_file():
            raise KucultmeHatasi(f"input not found: {self.girdi}")
        if self.girdi.suffix.lower() != ".dxf":
            raise KucultmeHatasi("only DXF input; convert DWG to DXF first (read-only copy)")
        _cikis_dizini_dogrula(self.girdi, self.cikis)
        self.cikis.mkdir(parents=True, exist_ok=True)
        self.basla = time.perf_counter()
        girdi_sha = sha256(self.girdi)
        kopya = self.cikis / "kaynak_kopya.dxf"
        shutil.copyfile(self.girdi, kopya)
        if sha256(kopya) != girdi_sha:
            raise KucultmeHatasi("copy of the input differs from the input")
        self.tekil_tamam = False
        self.capa = None
        self.korunan_sayisi = 0

        # 1. the failure must be present on the untouched copy ...
        t0 = time.perf_counter()
        ilk = bool(self.kosul(kopya))
        self._kaydet({"adim": 0, "evre": "kaynak_kopya", "sonuc": ilk, "sure_s": round(time.perf_counter() - t0, 3)})
        if not ilk:
            raise KucultmeHatasi("the condition is False on the untouched copy: failure not reproduced")
        doc = ezdxf.readfile(kopya)
        baslangic = len(doc.modelspace())
        # 2. ... and after a plain ezdxf round trip (what every candidate goes through)
        tum = list(doc.modelspace().entity_space.entities)
        handles = ",".join(sorted(str(e.dxf.handle).upper() for e in tum))
        anahtar = "msp:" + hashlib.sha1(handles.encode()).hexdigest()
        if not self._dene("gidis_donus", anahtar, lambda p: doc.saveas(p), 0, len(tum)):
            raise KucultmeHatasi("the failure disappears after an ezdxf read/write round trip; "
                                 "this tool cannot reduce it")
        self.log(f"start: {baslangic} model-space entities")

        son = self._msp_evresi(doc)
        en_iyi = self.cikis / "_ara_msp.dxf"
        doc.modelspace().entity_space.entities = son
        doc.saveas(en_iyi)
        en_iyi = self._tablo_evresi(en_iyi)

        cikti = self.cikis / "kucuk.dxf"
        shutil.copyfile(en_iyi, cikti)
        for ara in self.cikis.glob("_ara_*.dxf"):
            ara.unlink()
        if not self.denemeleri_sakla:
            shutil.rmtree(self.cikis / "denemeler", ignore_errors=True)
        # Final check: run the condition again, uncached, on the delivered file.
        hala = bool(self.kosul(cikti))
        son_doc = ezdxf.readfile(cikti)
        bitis = len(son_doc.modelspace())
        girdi_degismedi = sha256(self.girdi) == girdi_sha
        ozet = {
            "girdi": str(self.girdi), "girdi_sha256": girdi_sha, "girdi_degismedi": girdi_degismedi,
            "cikti": str(cikti), "kosul": getattr(self.kosul, "aciklama", "") or repr(self.kosul),
            "baslangic_varlik": baslangic, "bitis_varlik": bitis,
            "korunan_capa_varlik": self.korunan_sayisi, "capa_noktasi": self.capa,
            "blok_tanimi": sum(1 for b in son_doc.blocks if not b.is_any_layout),
            "katman": len(son_doc.layers), "yazi_stili": len(son_doc.styles),
            "kosul_calistirma": self.adim, "onbellek_kaydi": len(self.onbellek),
            "sure_s": round(self._sure(), 3), "butce_s": self.butce_s, "butce_asildi": self.butce_asildi,
            "tekil_evre_tamam": self.tekil_tamam,
            "bir_minimal": self.tekil_tamam and not self.butce_asildi,
            "hata_hala_var": hala,
        }
        notlar = []
        if not ozet["bir_minimal"]:
            notlar.append("not 1-minimal: the single-entity phase was skipped or the budget ran out")
        if baslangic and bitis > max(50, baslangic // 2):
            notlar.append("little reduction: the failure probably depends on global context "
                          "(counts, extents, whole-drawing unit evidence); the result still shows the failure but a "
                          "much smaller drawing with the same failure may exist")
        if not hala:
            notlar.append("the condition is False on the delivered file: the condition is not deterministic")
        if not girdi_degismedi:
            notlar.append("INPUT CHANGED during the run (not by this tool's writes)")
        ozet["notlar"] = notlar
        (self.cikis / "ozet.json").write_text(json.dumps(ozet, ensure_ascii=False, indent=2), encoding="utf-8")
        return Sonuc(ozet, cikti)


def kucult(girdi, cikis, kosul, **kw) -> Sonuc:
    return Kucultucu(girdi, cikis, kosul, **kw).calistir()


# --------------------------------------------------------------------------
# Reduced drawing -> public synthetic test snippet
# --------------------------------------------------------------------------

def kod_uret(dxf_yolu, *, katman_adlari: str = "notr", metinler: str = "koru") -> str:
    """ezdxf code that rebuilds the model space of a (reduced) drawing.

    Coordinates are kept. ``katman_adlari="notr"`` renames layers L1, L2, ...
    and blocks B1, B2, ...; handles are not reproduced. Layer names are
    evidence for the engines (role recognition): neutral names can change the
    result, so re-check the failure on the rebuilt drawing. ``metinler="notr"``
    replaces text contents with T1, T2, ... (labels are evidence too). Review
    the snippet before making it public. Unsupported entity types are listed
    as comments.
    """
    doc = ezdxf.readfile(dxf_yolu)
    katman: dict[str, str] = {}
    blok: dict[str, str] = {}
    metin_no = [0]

    def k(ad):
        if katman_adlari != "notr":
            return ad
        return katman.setdefault(ad, "L%d" % (len(katman) + 1))

    def b(ad):
        if katman_adlari != "notr":
            return ad
        return blok.setdefault(ad, "B%d" % (len(blok) + 1))

    def m(metin):
        if metinler != "notr":
            return metin
        metin_no[0] += 1
        return f"T{metin_no[0]}"

    def r(v):
        return float(f"{float(v):.9g}")

    def p2(v):
        return (r(v[0]), r(v[1]))

    def p3(v):
        return (r(v[0]), r(v[1]), r(v[2])) if len(v) > 2 and v[2] else p2(v)

    def satirlar(entities, hedef):
        out = []
        for e in entities:
            t = e.dxftype()
            ly = k(e.dxf.get("layer", "0"))
            a = f"dxfattribs={{'layer': {ly!r}}}"
            if t == "LINE":
                out.append(f"{hedef}.add_line({p3(e.dxf.start)}, {p3(e.dxf.end)}, {a})")
            elif t == "LWPOLYLINE":
                pts = [tuple(r(x) for x in p) for p in e.get_points("xyb")]
                out.append(f"{hedef}.add_lwpolyline({pts}, format='xyb', close={e.closed}, {a})")
            elif t == "CIRCLE":
                out.append(f"{hedef}.add_circle({p3(e.dxf.center)}, {r(e.dxf.radius)}, {a})")
            elif t == "ARC":
                out.append(f"{hedef}.add_arc({p3(e.dxf.center)}, {r(e.dxf.radius)}, "
                           f"{r(e.dxf.start_angle)}, {r(e.dxf.end_angle)}, {a})")
            elif t == "TEXT":
                out.append(f"{hedef}.add_text({m(e.dxf.text)!r}, dxfattribs={{'layer': {ly!r}, "
                           f"'insert': {p3(e.dxf.insert)}, 'height': {r(e.dxf.get('height', 1))}, "
                           f"'rotation': {r(e.dxf.get('rotation', 0))}}})")
            elif t == "MTEXT":
                out.append(f"{hedef}.add_mtext({m(e.text)!r}, dxfattribs={{'layer': {ly!r}, "
                           f"'insert': {p3(e.dxf.insert)}, 'char_height': {r(e.dxf.get('char_height', 1))}, "
                           f"'rotation': {r(e.dxf.get('rotation', 0))}}})")
            elif t == "INSERT":
                out.append(f"{hedef}.add_blockref({b(e.dxf.name)!r}, {p3(e.dxf.insert)}, dxfattribs={{"
                           f"'layer': {ly!r}, 'xscale': {r(e.dxf.get('xscale', 1))}, "
                           f"'yscale': {r(e.dxf.get('yscale', 1))}, 'zscale': {r(e.dxf.get('zscale', 1))}, "
                           f"'rotation': {r(e.dxf.get('rotation', 0))}}})")
            elif t == "HATCH":
                out.append(f"_h = {hedef}.add_hatch(dxfattribs={{'layer': {ly!r}}})")
                for path in e.paths:
                    try:
                        verts = [p2(v) for v in path.vertices] if hasattr(path, "vertices") else None
                    except Exception:
                        verts = None
                    if verts:
                        out.append(f"_h.paths.add_polyline_path({verts}, is_closed=True)")
                    else:
                        out.append("# HATCH edge path not reproduced")
            else:
                out.append(f"# {t} not reproduced (handle {e.dxf.handle})")
            if e.dxf.get("invisible", 0) and out and not out[-1].startswith("#"):
                out[-1] = f"_e = {out[-1]}; _e.dxf.invisible = 1"
        return out

    kod = ["import ezdxf", "", f"doc = ezdxf.new({doc.dxfversion!r})",
           f"doc.header['$INSUNITS'] = {int(doc.header.get('$INSUNITS', 0))}", "msp = doc.modelspace()"]
    msp_kod = satirlar(doc.modelspace(), "msp")
    kullanilan = Kucultucu._kullanilan_bloklar(doc)
    blok_kod = []
    for blk in doc.blocks:
        if blk.is_any_layout or blk.name.upper() not in kullanilan or blk.name.startswith("*"):
            continue
        blok_kod.append(f"blk = doc.blocks.new({b(blk.name)!r}, base_point={p3(blk.block.dxf.base_point)})")
        blok_kod.extend(satirlar(blk, "blk"))
    katman_kod = [f"doc.layers.add({ad!r})" for ad in katman.values() if ad != "0"] if katman_adlari == "notr" \
        else [f"doc.layers.add({l.dxf.name!r})" for l in doc.layers if l.dxf.name not in ("0", "Defpoints")]
    return "\n".join(kod + katman_kod + blok_kod + msp_kod) + "\n"


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.kucult", description=__doc__.split("\n\n")[0])
    ap.add_argument("girdi", type=Path)
    ap.add_argument("cikis", type=Path)
    ap.add_argument("--kosul", required=True, help="module:function or file.py:function; kosul(doc_path) -> bool")
    ap.add_argument("--butce-s", type=float, default=1800.0, help="time budget in seconds (default 1800)")
    ap.add_argument("--birim", default=None, help="unit forced on helper-built analyses (e.g. cm)")
    ap.add_argument("--koru-yaricap", type=float, default=0.0,
                    help="never remove entities within this radius of the anchor (drawing units)")
    ap.add_argument("--tekil-sinir", type=int, default=3000,
                    help="skip the single-entity phase above this many remaining entities")
    ap.add_argument("--denemeleri-sakla", action="store_true", help="keep every candidate drawing")
    ap.add_argument("--kod", action="store_true", help="also write a neutral ezdxf snippet (kucuk_kod.py)")
    args = ap.parse_args(argv)
    try:
        if args.birim:
            ANALIZ_AYARLARI["birim_zorla"] = args.birim
        kosul = kosul_yukle(args.kosul)
        sonuc = kucult(args.girdi, args.cikis, kosul, butce_s=args.butce_s, koru_yaricap=args.koru_yaricap,
                       tekil_sinir=args.tekil_sinir, denemeleri_sakla=args.denemeleri_sakla,
                       log=lambda s: print(s, file=sys.stderr))
    except KucultmeHatasi as exc:
        print(f"kucult: {exc}", file=sys.stderr)
        return 2
    if args.kod:
        (args.cikis / "kucuk_kod.py").write_text(kod_uret(sonuc.cikti), encoding="utf-8")
    print(json.dumps(sonuc.ozet, ensure_ascii=False, indent=2))
    return 0 if sonuc.ozet["hata_hala_var"] else 1


if __name__ == "__main__":
    sys.exit(main())
