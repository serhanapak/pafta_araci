"""Third-party structural drawing dataset: download, verify, inventory, analyse.

    python -m tools.veri_seti indir   --liste KAYNAKLAR.json --hedef pafta_dataset [--sadece KOD ...]
    python -m tools.veri_seti denetle DOSYA [DOSYA ...] [--dwg-oku]
    python -m tools.veri_seti dogrula --hedef pafta_dataset
    python -m tools.veri_seti analiz  --hedef pafta_dataset --cikti SONUC.jsonl [--sadece KOD ...] [--sure 900]
    python -m tools.veri_seti rapor   --hedef pafta_dataset [--analiz SONUC.jsonl]
    python -m tools.veri_seti karsilastir ESKI.jsonl YENI.jsonl [--haric KOD ...]
    python -m tools.veri_seti yenile  --hedef pafta_dataset [--sadece KOD ...] [--dwg-oku]
    python -m tools.veri_seti cikar   KOD [KOD ...] --hedef pafta_dataset --neden "..."

Run from the repository root (``-m`` puts the repository, not the dataset,
on ``sys.path``). Layout of the dataset directory, which is git-ignored
(``/pafta_dataset/``)::

    pafta_dataset/
      tr_statik/  intl_statik/  ifc_models/   one file per entry, named by its code
      archives_tmp/                           archives are opened here and emptied afterwards
      manifest.json                           one record per file
      RAPOR.md

A source list (``KAYNAKLAR.json``) names each file once::

    {"surum": 1, "kaynaklar": [
      {"kod": "TR-001", "kategori": "tr_statik", "url": "https://raw.githubusercontent.com/...",
       "sayfa": "https://github.com/...", "depo": "owner/repo", "yol": "dir/file.dxf",
       "lisans": "MIT", "sha256": "<optional, checked when given>",
       "yazilim_ipucu": "...", "pafta_turu": "...", "gercek": "real|likely_real|unknown",
       "arsiv_icinden": ["*.dwg"], "not": "..."}]}

``arsiv_icinden`` (optional) selects files inside a ZIP/RAR/7z archive by
glob pattern; without it every DWG/DXF/IFC inside is taken. Each taken file
gets the code ``<kod>-NN``.

Rules this tool keeps (AGENTS.md):

* Downloaded files are untrusted data. Each download goes to a fresh
  directory, archives are opened with path checks and size limits, and
  nothing from the dataset is executed or imported. Run it with the
  repository as the working directory, never inside the dataset.
* A drawing is only read. ``analiz`` writes the analysis output into a
  temporary directory and compares the SHA-256 of the source before and
  after.
* The manifest keeps codes, hashes, sizes, format versions, counts and the
  public source address. It does not copy text content, author or
  organisation fields (IFC ``FILE_NAME`` author/organisation/name, DXF
  ``$LASTSAVEDBY``, title-block texts); of the layer names it lists only those
  that match a structural pattern, without external-reference prefixes.
* The counts are an inventory of what a file contains. They are not ground
  truth and say nothing about whether an analysis result is right.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timedelta, timezone
import fnmatch
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import zipfile

KATEGORILER = ("tr_statik", "intl_statik", "ifc_models")
GECICI_DIZIN = "archives_tmp"
MANIFEST = "manifest.json"
SEMA = "sca-veri-seti/1"
KULLANICI_AJANI = "sca-veri-seti/1"
AZAMI_INDIRME = 400 * 1024 * 1024
AZAMI_ARSIV_ACILMIS = 4 * 1024 * 1024 * 1024
AZAMI_ARSIV_OGE = 20000
CAD_BICIMLERI = ("dwg", "dxf", "ifc")
ARSIV_BICIMLERI = ("zip", "rar", "7z")

DWG_SURUMLERI = {
    "AC1.40": "R1.40", "AC1.50": "R2.05", "AC2.10": "R2.10", "AC1001": "R2.22", "AC1002": "R2.50",
    "AC1003": "R2.60", "AC1004": "R9", "AC1006": "R10", "AC1009": "R11/R12", "AC1012": "R13",
    "AC1014": "R14", "AC1015": "2000", "AC1018": "2004", "AC1021": "2007", "AC1024": "2010",
    "AC1027": "2013", "AC1032": "2018",
}
INSUNITS = {0: "birimsiz", 1: "inch", 2: "feet", 3: "mile", 4: "mm", 5: "cm", 6: "m", 7: "km",
            8: "microinch", 9: "mil", 10: "yard", 14: "decimeter"}

# Structural layer patterns, matched case-insensitively against a layer name
# without its external-reference prefix. Inventory hints only: the engine
# has its own, measured layer rules (pafta/katman.py).
STATIK_KATMAN = re.compile(
    r"KOLON|K[İI]R[İI][ŞS]|PERDE|(?:^|[^A-Z])AKS(?:[^A-Z]|$)|TEMEL|D[ÖO][ŞS]EME|HAT[İI]L|NERV[ÜU]R|KALIP|"
    r"^S[-_ ]?(COL|BEAM|WALL|GRID|FND|FNDN|FOUN|FTG|FTNG|SLAB|PILE|BRAC|JOIS|DECK|STRS|CONC)|"
    r"COLUMN|BEAM|GRID|FOOTING|FOUNDATION|SLAB|SHEAR.?WALL|^PILE|"
    r"PILAR|VIGA|^MURO|FORJADO|ZAPATA|CIMENTA|"
    r"POTEAU|POUTRE|VOILE|SEMELLE|"
    r"ST[ÜU]TZE|STUETZE|UNTERZUG|FUNDAMENT|"
    r"PILASTRO|TRAVE|PLINTO|SOLAIO|"
    r"PELARE|^BALK$|^BALKAR|BJ[ÄA]LKLAG",
    re.IGNORECASE,
)
# Architectural / interiors designators (A-CLNG-GRID, I-WALL): not a structural hint.
_MIMARI_ONEK = re.compile(r"^[AI][A-Z]?[-_]", re.IGNORECASE)

class _ElemanEtiketi:
    """Turkish element marks with a section: S/SB/SZ column, K/KB/KZ beam, P/PB/PZ wall (K301 (25/50)).

    Architectural sheets use the bare letters for openings (K1 90/210 door, P1 120/150
    window): a bare K mark whose second value is 200 or more (a door height) and a bare
    P mark thicker than 60 or shorter than 100 are not counted. Marks with a floor or
    basement letter (KB, KZ, PB, PZ) are not opening marks and are always counted. Real
    sheets in the dataset write K301 (25/50), KZ0003 (120/50), PZ0897 (40/145),
    PB0900 (40/95), SZ01 (25/60), S103 (20/100).
    """

    desen = re.compile(r"\b(?P<on>S[BZ]?|K[BZ]?|P[BZ]?)[ ]?-?\d{1,4}[A-Z]?[ \t]{0,3}\(?[ \t]{0,3}"
                       r"(?P<a>\d{2,3})[ \t]{0,2}/[ \t]{0,2}(?P<b>\d{2,4})(?!\d)", re.IGNORECASE)

    def search(self, metin: str):
        for eslesme in self.desen.finditer(metin):
            on, a, b = eslesme.group("on").upper(), int(eslesme.group("a")), int(eslesme.group("b"))
            if on == "K" and b >= 200:
                continue
            if on == "P" and (a > 60 or b < 100):
                continue
            return eslesme
        return None


# Counted, never copied. A hit says a text of this kind exists in the file.
YAZI_DESENLERI = {
    "baslik_tr": re.compile(r"KALIP\s+PLAN|TEMEL\s+PLAN|KOLON\s+APL[İI]KASYON|BETONARME|STAT[İI]K\s+PROJE|"
                            r"PERDE\s+APL|K[İI]R[İI][ŞS]\s+DONATI", re.IGNORECASE),
    "baslik_en": re.compile(r"FRAMING\s+PLAN|FOUNDATION\s+PLAN|GENERAL\s+ARRANGEMENT|COLUMN\s+SCHEDULE|"
                            r"BEAM\s+SCHEDULE|SLAB\s+PLAN|STRUCTURAL\s+(PLAN|DRAWING|NOTES|STEEL)|PILE\s+PLAN",
                            re.IGNORECASE),
    "baslik_avrupa": re.compile(r"PLANTA\s+DE\s+(FORJADO|CIMENTACI)|CUADRO\s+DE\s+PILARES|ESTRUCTURA|"
                                r"PLAN\s+DE\s+COFFRAGE|SCHALPLAN|POSITIONSPLAN|PIANTA\s+(CARPENTERIA|FONDAZIONI)|"
                                r"KONSTRUKTIONSRITNING|PLATTGRUNDL", re.IGNORECASE),
    "eleman_etiketi_tr": _ElemanEtiketi(),
    "kesit_olcusu": re.compile(r"\b\d{2,3}[ \t]{0,2}[/xX×][ \t]{0,2}\d{2,3}\b"),
    "yazilim": re.compile(r"STA4\s*CAD|IDE\s*CAD|PROTA|PROBINA|REVIT|TEKLA|CYPE|ETABS|SAP\s*2000|ALLPLAN|"
                          r"ARCHICAD|ADVANCE\s+STEEL|SCIA|ROBOT\s+STRUCT|RFEM|DLUBAL", re.IGNORECASE),
}
YAZILIM_ADLARI = {
    "sta4cad": re.compile(r"STA4\s*CAD", re.IGNORECASE), "idecad": re.compile(r"IDE\s*CAD", re.IGNORECASE),
    "prota": re.compile(r"PROTA", re.IGNORECASE), "probina": re.compile(r"PROBINA", re.IGNORECASE),
    "revit": re.compile(r"REVIT", re.IGNORECASE), "tekla": re.compile(r"TEKLA", re.IGNORECASE),
    "cype": re.compile(r"CYPE", re.IGNORECASE), "etabs": re.compile(r"ETABS", re.IGNORECASE),
    "allplan": re.compile(r"ALLPLAN", re.IGNORECASE), "archicad": re.compile(r"ARCHICAD", re.IGNORECASE),
    "advance_steel": re.compile(r"ADVANCE\s*STEEL", re.IGNORECASE),
    "autocad_structural_detailing": re.compile(r"STRUCTURAL\s+DETAILING|ASD_", re.IGNORECASE),
}

IFC_TURLERI = (
    "IFCPROJECT", "IFCSITE", "IFCBUILDING", "IFCBUILDINGSTOREY", "IFCCOLUMN", "IFCCOLUMNSTANDARDCASE",
    "IFCBEAM", "IFCBEAMSTANDARDCASE", "IFCSLAB", "IFCSLABSTANDARDCASE", "IFCWALL", "IFCWALLSTANDARDCASE",
    "IFCFOOTING", "IFCPILE", "IFCMEMBER", "IFCMEMBERSTANDARDCASE", "IFCPLATE", "IFCREINFORCINGBAR",
    "IFCREINFORCINGMESH", "IFCTENDON", "IFCSTRUCTURALANALYSISMODEL", "IFCSTRUCTURALCURVEMEMBER",
    "IFCSTRUCTURALSURFACEMEMBER", "IFCSTRUCTURALPOINTCONNECTION", "IFCGRID", "IFCGRIDAXIS", "IFCDOOR",
    "IFCWINDOW", "IFCSPACE", "IFCSTAIR", "IFCROOF", "IFCFURNISHINGELEMENT", "IFCFLOWSEGMENT",
    "IFCOPENINGELEMENT", "IFCBUILDINGELEMENTPROXY",
)
IFC_YAPISAL = ("IFCCOLUMN", "IFCCOLUMNSTANDARDCASE", "IFCBEAM", "IFCBEAMSTANDARDCASE", "IFCFOOTING",
               "IFCPILE", "IFCSTRUCTURALCURVEMEMBER", "IFCSTRUCTURALSURFACEMEMBER")
_IFC_VARLIK = re.compile(rb"#\d+\s*=\s*(IFC[A-Z0-9_]+)\s*\(")


# --------------------------------------------------------------------------- helpers

def sha256_dosya(yol: Path) -> str:
    ozet = hashlib.sha256()
    with open(yol, "rb") as dosya:
        for parca in iter(lambda: dosya.read(1 << 20), b""):
            ozet.update(parca)
    return ozet.hexdigest()


def _simdi() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _json_yaz(yol: Path, veri) -> None:
    """Write JSON atomically (a crash never leaves half a manifest)."""
    yol.parent.mkdir(parents=True, exist_ok=True)
    gecici = yol.with_name(yol.name + ".yaziliyor")
    with open(gecici, "w", encoding="utf-8", errors="backslashreplace") as dosya:
        dosya.write(json.dumps(veri, ensure_ascii=False, indent=2) + "\n")
    os.replace(gecici, yol)


def _katman_kok_adi(ad: str) -> str:
    """Layer name without an external-reference prefix (``XREF|KOLON``, ``XREF$0$KOLON``, ``XREF$12$KOLON``)."""
    return re.split(r"\$\d+\$", ad.rsplit("|", 1)[-1])[-1]


def _yol_temizle(metin: str, cizim: Path | None = None, veri_seti: Path | None = None) -> str:
    """Replace local absolute paths in a message (drawing, its folder, dataset, repository,
    temporary folder, Python installation, home) with placeholders: results and the manifest
    must not carry a user name or a local folder layout."""
    yerler = {}
    if cizim is not None:
        yerler[str(Path(cizim))] = "<cizim>"
        yerler[str(Path(cizim).parent)] = "<dizin>"
    if veri_seti is not None:
        yerler[str(Path(veri_seti))] = "<veri_seti>"
        yerler[str(Path(veri_seti).resolve())] = "<veri_seti>"
    yerler[str(Path(__file__).resolve().parents[1])] = "<depo>"
    yerler[tempfile.gettempdir()] = "<gecici>"
    yerler[sys.prefix] = "<python>"
    yerler[sys.base_prefix] = "<python>"
    yerler[str(Path.home())] = "<ev>"
    metin = str(metin)
    for eski, yeni in sorted(((e, y) for e, y in yerler.items() if e and len(e) > 3), key=lambda kv: -len(kv[0])):
        metin = metin.replace(eski, yeni)
        if "\\" in eski:
            metin = metin.replace(eski.replace("\\", "/"), yeni)
    return metin


def _temiz_metin(metin: str) -> str:
    """A name read from a drawing, safe to write as UTF-8 (undecodable bytes become \\udcXX text)."""
    return str(metin).encode("utf-8", "backslashreplace").decode("utf-8")


# --------------------------------------------------------------------------- format

def bicim_tespit(yol: Path) -> dict:
    """Decide the format from the bytes, not from the file extension."""
    with open(yol, "rb") as dosya:
        bas = dosya.read(4096)
    if bas[:6] in (b"AC1.40", b"AC1.50", b"AC2.10") or re.match(rb"AC10\d\d", bas[:6]):
        kod = bas[:6].decode("ascii")
        return {"bicim": "dwg", "surum_kodu": kod, "surum": DWG_SURUMLERI.get(kod, "bilinmiyor")}
    if bas.startswith(b"AutoCAD Binary DXF"):
        return {"bicim": "dxf", "dxf_kodlama": "ikili"}
    if bas.startswith(b"PK\x03\x04") or bas.startswith(b"PK\x05\x06"):
        return {"bicim": "zip"}
    if bas.startswith(b"Rar!\x1a\x07"):
        return {"bicim": "rar"}
    if bas.startswith(b"7z\xbc\xaf\x27\x1c"):
        return {"bicim": "7z"}
    if bas.startswith(b"\x1f\x8b"):
        return {"bicim": "gzip"}
    if bas.startswith(b"%PDF"):
        return {"bicim": "pdf"}
    bom = bas.startswith(b"\xef\xbb\xbf")
    metin = bas.lstrip(b"\xef\xbb\xbf").lstrip()
    if metin.startswith(b"ISO-10303-21"):
        # STEP is also used for mechanical parts (AP203/214/242): IFC only
        # when the header names an IFC schema.
        with open(yol, "rb") as dosya:
            baslik = dosya.read(64 * 1024)
        sema = re.search(rb"FILE_SCHEMA\s*\(\s*\(\s*'([^']*)'", baslik)
        if sema and sema.group(1).upper().startswith(b"IFC"):
            return {"bicim": "ifc"}
        return {"bicim": "step"}
    if metin.startswith(b"version https://git-lfs.github.com/spec/"):
        return {"bicim": "lfs_isaretcisi"}
    kucuk = metin[:64].lower()
    if kucuk.startswith(b"<!doctype html") or kucuk.startswith(b"<html") or kucuk.startswith(b"<?xml"):
        return {"bicim": "html_xml"}
    if _ascii_dxf_basi(metin):
        # ezdxf.readfile refuses a byte-order mark; recover reads it. Marked
        # so that the analysis runner reports it as an input problem.
        return {"bicim": "dxf", "dxf_kodlama": "ascii_bom" if bom else "ascii"}
    return {"bicim": "bilinmiyor"}


def _ascii_dxf_basi(metin: bytes) -> bool:
    """An ASCII DXF starts with group 0 / SECTION, after any 999 comment pairs (checked line by line)."""
    satirlar = metin.decode("latin-1").splitlines()
    i = 0
    while i + 1 < len(satirlar) and satirlar[i].strip() == "999":
        i += 2
    return i + 1 < len(satirlar) and satirlar[i].strip() == "0" and satirlar[i + 1].strip() == "SECTION"


# --------------------------------------------------------------------------- DXF

def _jul_tarih(deger) -> str | None:
    """AutoCAD Julian date (days) -> ISO date; None when absent or implausible.

    AutoCAD stores the Julian day number with the fraction of the local day
    counted from midnight, so 2000-01-01 00:00 is 2451545.0 (not the
    astronomical 2451544.5).
    """
    try:
        gun = float(deger)
    except (TypeError, ValueError):
        return None
    if not 2415021.0 <= gun <= 2488070.0:  # 1900-01-01 .. 2100-01-01
        return None
    return (datetime(2000, 1, 1) + timedelta(days=gun - 2451545.0)).date().isoformat()


def _yazilar(doc):
    """Plain texts of TEXT/MTEXT/ATTRIB in model space and paper layouts."""
    for duzen in doc.layouts:
        for varlik in duzen:
            tur = varlik.dxftype()
            try:
                if tur == "TEXT":
                    yield varlik.dxf.text
                elif tur == "MTEXT":
                    yield varlik.plain_text()
                elif tur == "INSERT":
                    for nitelik in varlik.attribs:
                        yield nitelik.dxf.text
            except Exception:  # noqa: BLE001 - one malformed text must not stop the inventory
                continue


def dxf_denetle(yol: Path) -> dict:
    """Inventory of a DXF: header values, layers, entity counts, keyword hit counts."""
    import ezdxf
    from ezdxf import recover

    try:
        return _dxf_envanteri(yol, recover)
    except Exception as exc:  # noqa: BLE001 - untrusted file: a broken one is a record, never a crash
        return {"okundu": False, "hata": _temiz_metin(f"{type(exc).__name__}: {_yol_temizle(str(exc), yol)}")[:300]}


def _dxf_envanteri(yol: Path, recover) -> dict:
    doc, denetci = recover.readfile(str(yol))
    baslik = doc.header
    insunits = baslik.get("$INSUNITS", None)
    katmanlar = [katman.dxf.name for katman in doc.layers]
    kok_adlar = sorted({_temiz_metin(_katman_kok_adi(ad)) for ad in katmanlar})
    statik = sorted({ad for ad in kok_adlar if STATIK_KATMAN.search(ad) and not _MIMARI_ONEK.match(ad)})
    msp = doc.modelspace()
    varliklar = Counter(varlik.dxftype() for varlik in msp)
    yazi_isabet = Counter()
    yazilim = Counter()
    yazi_adedi = 0
    for metin in _yazilar(doc):
        if not metin:
            continue
        metin = str(metin)[:400]  # a mark or a title fits; bounds the pattern work on hostile text
        yazi_adedi += 1
        for ad, desen in YAZI_DESENLERI.items():
            if desen.search(metin):
                yazi_isabet[ad] += 1
        for ad, desen in YAZILIM_ADLARI.items():
            if desen.search(metin):
                yazilim[f"yazi:{ad}"] += 1
    appid = sorted(a.dxf.name for a in doc.appids)
    blok_adlari = [blok.name for blok in doc.blocks]
    for ad in appid:
        for yazilim_adi, desen in YAZILIM_ADLARI.items():
            if desen.search(ad):
                yazilim[f"appid:{yazilim_adi}"] += 1
    for ad in blok_adlari + kok_adlar:
        for yazilim_adi, desen in YAZILIM_ADLARI.items():
            if desen.search(ad):
                yazilim[f"ad:{yazilim_adi}"] += 1
    duzenler = [d.name for d in doc.layouts if d.name.lower() != "model"]
    return {
        "okundu": True,
        "onarim_bildirimi": len(denetci.fixes) if denetci is not None else 0,
        "acadver": baslik.get("$ACADVER", None),
        "insunits": insunits,
        "insunits_adi": INSUNITS.get(insunits, "bilinmiyor") if insunits is not None else None,
        "measurement": baslik.get("$MEASUREMENT", None),
        "olusturma_tarihi": _jul_tarih(baslik.get("$TDCREATE", None)),
        "katman_sayisi": len(katmanlar),
        "xref_katman_sayisi": sum(1 for ad in katmanlar if "|" in ad),
        "statik_katmanlar": statik,
        "blok_sayisi": len(blok_adlari),
        "kagit_duzeni_sayisi": len(duzenler),
        "model_varlik_sayilari": dict(sorted(varliklar.items())),
        "model_varlik_toplami": sum(varliklar.values()),
        "yazi_adedi": yazi_adedi,
        "yazi_isabetleri": dict(sorted(yazi_isabet.items())),
        "yazilim_izleri": dict(sorted(yazilim.items())),
        "appid_sayisi": len(appid),
    }


# --------------------------------------------------------------------------- IFC

def _step_yorumsuz(metin: str) -> str:
    """STEP header text without ``/* ... */`` comments (quoted strings are kept as they are)."""
    cikti, i, n = [], 0, len(metin)
    while i < n:
        c = metin[i]
        if c == "'":
            j = i + 1
            while j < n:
                if metin[j] == "'" and j + 1 < n and metin[j + 1] == "'":
                    j += 2
                    continue
                if metin[j] == "'":
                    break
                j += 1
            cikti.append(metin[i:j + 1])
            i = j + 1
            continue
        if metin.startswith("/*", i):
            son = metin.find("*/", i + 2)
            i = n if son < 0 else son + 2
            cikti.append(" ")
            continue
        cikti.append(c)
        i += 1
    return "".join(cikti)


def step_metin_coz(deger: str) -> str:
    """Decode the escapes of a STEP string (ISO 10303-21): \\X2\\HHHH\\X0\\, \\X\\HH, \\S\\c, \\\\."""
    cikti, i, n = [], 0, len(deger)
    while i < n:
        if deger.startswith("\\X2\\", i):
            son = deger.find("\\X0\\", i + 4)
            if son < 0:
                cikti.append(deger[i:])
                break
            onaltilik = deger[i + 4:son]
            try:
                cikti.append(bytes.fromhex(onaltilik).decode("utf-16-be"))
            except ValueError:
                cikti.append(deger[i:son + 4])
            i = son + 4
            continue
        if deger.startswith("\\X\\", i) and i + 5 <= n:
            try:
                cikti.append(bytes.fromhex(deger[i + 3:i + 5]).decode("latin-1"))
                i += 5
                continue
            except ValueError:
                pass
        if deger.startswith("\\S\\", i) and i + 3 < n:
            cikti.append(chr(ord(deger[i + 3]) + 128))
            i += 4
            continue
        if deger.startswith("\\\\", i):
            cikti.append("\\")
            i += 2
            continue
        cikti.append(deger[i])
        i += 1
    return "".join(cikti)


def _step_argumanlari(metin: str) -> list:
    """Top-level arguments of a STEP header record as nested lists of strings."""
    sonuc, yigin, i, n = [], [], 0, len(metin)
    hedef = sonuc
    while i < n:
        c = metin[i]
        if c == "'":
            j, parca = i + 1, []
            while j < n:
                if metin[j] == "'" and j + 1 < n and metin[j + 1] == "'":
                    parca.append("'")
                    j += 2
                    continue
                if metin[j] == "'":
                    break
                parca.append(metin[j])
                j += 1
            hedef.append("".join(parca))
            i = j + 1
            continue
        if c == "(":
            yeni = []
            hedef.append(yeni)
            yigin.append(hedef)
            hedef = yeni
        elif c == ")":
            if not yigin:
                break
            hedef = yigin.pop()
        elif c not in ", \t\r\n":
            j = i
            while j < n and metin[j] not in ",()":
                j += 1
            hedef.append(metin[i:j].strip())
            i = j
            continue
        i += 1
    return sonuc


def _step_kaydi(baslik: str, ad: str) -> list | None:
    m = re.search(rf"\b{ad}\s*\(", baslik)
    if not m:
        return None
    derinlik, i = 0, m.end() - 1
    baslangic = i
    tirnak = False
    while i < len(baslik):
        c = baslik[i]
        if c == "'":
            tirnak = not tirnak
        elif not tirnak:
            if c == "(":
                derinlik += 1
            elif c == ")":
                derinlik -= 1
                if derinlik == 0:
                    arg = _step_argumanlari(baslik[baslangic + 1:i])
                    return arg
        i += 1
    return None


def ifc_denetle(yol: Path, parca_boyu: int = 4 << 20) -> dict:
    """IFC header (schema, view, software; no names) and counts of selected entity types.

    The data section is scanned in pieces of ``parca_boyu`` bytes with an
    overlap, so a record split across two pieces is counted once.
    """
    with open(yol, "rb") as dosya:
        bas = dosya.read(64 * 1024).decode("latin-1", errors="replace")
    bitis = bas.find("ENDSEC;")
    baslik = _step_yorumsuz(bas[:bitis] if bitis >= 0 else bas)
    sema = _step_kaydi(baslik, "FILE_SCHEMA")
    ad = _step_kaydi(baslik, "FILE_NAME")
    tanim = _step_kaydi(baslik, "FILE_DESCRIPTION")

    def _duz(deger):
        if isinstance(deger, list):
            return [x for d in deger for x in _duz(d)]
        return [deger]

    sema_adlari = [step_metin_coz(s) for s in _duz(sema) if s] if sema else []
    gorunum = [step_metin_coz(s) for s in _duz(tanim[0]) if s] if tanim else []
    yazilim = {}
    if ad is not None and len(ad) == 7 and all(isinstance(ad[k], str) for k in (1, 4, 5)):
        # FILE_NAME(name, time_stamp, author, organization, preprocessor_version,
        #           originating_system, authorization): only the time and the two
        # software fields are kept; name/author/organisation/authorization can
        # carry a person, a company or a local path. A record that does not
        # parse into exactly these seven fields is not read at all, so a
        # misaligned field can never be copied.
        yazilim = {"zaman_damgasi": step_metin_coz(ad[1])[:32], "on_isleyici": step_metin_coz(ad[4])[:120],
                   "kaynak_sistem": step_metin_coz(ad[5])[:120]}
    elif ad is not None:
        yazilim = {"file_name_okunamadi": True}
    sayac = Counter()
    ortusme = 256
    kuyruk = b""
    with open(yol, "rb") as dosya:
        while True:
            parca = dosya.read(parca_boyu)
            son = not parca
            tampon = kuyruk + parca
            sinir = len(tampon) if son else max(0, len(tampon) - ortusme)
            for m in _IFC_VARLIK.finditer(tampon):
                if m.start() < sinir:
                    sayac[m.group(1).decode("ascii")] += 1
            if son:
                break
            kuyruk = tampon[sinir:]
    secili = {tur: sayac.get(tur, 0) for tur in IFC_TURLERI if sayac.get(tur, 0)}
    yapisal = sum(sayac.get(tur, 0) for tur in IFC_YAPISAL)
    return {
        "sema": sema_adlari,
        "gorunum_tanimi": [g[:160] for g in gorunum][:4],
        **yazilim,
        "varlik_toplami": sum(sayac.values()),
        "secili_varlik_sayilari": secili,
        "yapisal_eleman_sayisi": yapisal,
        "statik_mi": yapisal > 0,
    }


# --------------------------------------------------------------------------- DWG

def dwg_denetle(yol: Path, oku: bool = False, zaman_asimi: int = 900) -> dict:
    """DWG version from the header; with ``oku`` the DXF produced by the ACadSharp reader is inventoried."""
    bilgi = bicim_tespit(yol)
    sonuc = {"surum_kodu": bilgi.get("surum_kodu"), "surum": bilgi.get("surum")}
    if not oku:
        return sonuc
    from pafta.dwg_okuyucu import DwgDonusumHatasi, acadsharp_dxf_hazirla

    try:
        sahip, cikti, rapor = acadsharp_dxf_hazirla(yol, timeout=zaman_asimi)
    except (DwgDonusumHatasi, OSError, ValueError, RuntimeError) as exc:
        sonuc["donusum"] = {"durum": "HATA", "hata": _yol_temizle(f"{type(exc).__name__}: {exc}", yol)[:300]}
        return sonuc
    try:
        sonuc["donusum"] = {"durum": "TAMAM", "uyari_sayisi": len(getattr(rapor, "uyarilar", []) or [])
                            if not isinstance(rapor, dict) else len(rapor.get("uyarilar", []) or [])}
        sonuc["dxf"] = dxf_denetle(Path(cikti))
    finally:
        temizle = getattr(sahip, "cleanup", None)
        if callable(temizle):
            temizle()
    return sonuc


# --------------------------------------------------------------------------- inventory

def denetle(yol: Path, dwg_oku: bool = False) -> dict:
    yol = Path(yol)
    bilgi = bicim_tespit(yol)
    kayit = {"bicim": bilgi["bicim"], "boyut": yol.stat().st_size, "sha256": sha256_dosya(yol)}
    if bilgi["bicim"] == "dwg":
        kayit["dwg"] = dwg_denetle(yol, oku=dwg_oku)
        kayit["bicim_surumu"] = bilgi.get("surum")
    elif bilgi["bicim"] == "dxf":
        kayit["dxf"] = dxf_denetle(yol)
        kayit["bicim_surumu"] = kayit["dxf"].get("acadver") or bilgi.get("dxf_kodlama")
        kayit["dxf_kodlama"] = bilgi.get("dxf_kodlama")
    elif bilgi["bicim"] == "ifc":
        kayit["ifc"] = ifc_denetle(yol)
        kayit["bicim_surumu"] = ",".join(kayit["ifc"].get("sema") or []) or None
    return kayit


def statik_kanit_ozeti(kayit: dict) -> dict:
    """Short structural evidence of an inventory record (layers / labels / IFC types)."""
    dxf = kayit.get("dxf") or (kayit.get("dwg") or {}).get("dxf") or {}
    if kayit.get("ifc"):
        ifc = kayit["ifc"]
        return {"statik_mi": bool(ifc.get("statik_mi")), "ifc_yapisal": ifc.get("yapisal_eleman_sayisi", 0)}
    if not dxf.get("okundu"):
        return {"statik_mi": None}
    isabet = dxf.get("yazi_isabetleri") or {}
    etiket = isabet.get("eleman_etiketi_tr", 0)
    baslik = sum(isabet.get(k, 0) for k in ("baslik_tr", "baslik_en", "baslik_avrupa"))
    statik = bool(dxf.get("statik_katmanlar")) or etiket >= 3 or baslik >= 1
    return {"statik_mi": statik, "statik_katman_sayisi": len(dxf.get("statik_katmanlar") or []),
            "eleman_etiketi": etiket, "baslik_isabeti": baslik}


# --------------------------------------------------------------------------- download

class _YalnizHttpsYonlendirme(urllib.request.HTTPRedirectHandler):
    """Follow a redirect only to another https address: never downgrade to http/ftp."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not str(newurl).lower().startswith("https://"):
            raise urllib.error.URLError(f"https dışı yönlendirme reddedildi: {str(newurl)[:80]}")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _acici():
    return urllib.request.build_opener(_YalnizHttpsYonlendirme())


def indir_url(url: str, hedef: Path, azami: int = AZAMI_INDIRME, deneme: int = 3) -> tuple[str, int]:
    """Stream ``url`` to ``hedef`` (a new file); return (sha256, size).

    Only https (file:// for tests), also after redirects; size-limited; a body
    shorter than the announced Content-Length is an error (``read`` returns
    the bytes it got without raising when a server closes early), retried.
    """
    import http.client

    if not url.lower().startswith(("https://", "file://")):
        raise ValueError(f"yalnız https:// (ve testte file://) adresleri indirilir: {url[:80]}")
    son_hata = None
    for sira in range(deneme):
        try:
            istek = urllib.request.Request(url, headers={"User-Agent": KULLANICI_AJANI})
            with _acici().open(istek, timeout=120) as yanit, open(hedef, "wb") as cikti:
                son_adres = str(yanit.geturl() or url)
                if not son_adres.lower().startswith(("https://", "file://")) or (
                        url.lower().startswith("https://") and not son_adres.lower().startswith("https://")):
                    raise ValueError(f"https dışı adresten yanıt: {son_adres[:80]}")
                bildirilen = yanit.headers.get("Content-Length") if hasattr(yanit, "headers") else None
                sikistirma = yanit.headers.get("Content-Encoding") if hasattr(yanit, "headers") else None
                ozet, boyut = hashlib.sha256(), 0
                for parca in iter(lambda: yanit.read(1 << 20), b""):
                    boyut += len(parca)
                    if boyut > azami:
                        raise ValueError(f"dosya {azami // (1024 * 1024)} MB sınırını aşıyor")
                    ozet.update(parca)
                    cikti.write(parca)
                if bildirilen and not sikistirma and str(bildirilen).isdigit() and int(bildirilen) != boyut:
                    raise ConnectionError(f"eksik indirme: {boyut} / {int(bildirilen)} bayt")
            return ozet.hexdigest(), boyut
        except urllib.error.HTTPError as exc:
            son_hata = exc
            hedef.unlink(missing_ok=True)
            if exc.code not in (408, 429, 500, 502, 503, 504):
                break
        except (urllib.error.URLError, TimeoutError, ConnectionError, http.client.HTTPException) as exc:
            son_hata = exc
            hedef.unlink(missing_ok=True)
            if isinstance(exc, urllib.error.URLError) and "https dışı" in str(exc):
                break
        except ValueError:
            hedef.unlink(missing_ok=True)
            raise
        time.sleep(2 * (sira + 1))
    raise OSError(f"indirilemedi: {type(son_hata).__name__}: {str(son_hata)[:200]}")


def _guvenli_yol(kok: Path, ad: str) -> Path | None:
    """Path of an archive member inside ``kok``, decided from the name alone.

    None for absolute, UNC (//server or \\server), drive-letter, parent (..)
    or empty parts. The file system is never consulted for an untrusted name
    (resolving a UNC name on Windows would contact that server).
    """
    duz = str(ad).replace("\\", "/")
    if not duz or duz.startswith("/"):
        return None
    parcalar = PurePosixPath(duz).parts
    if not parcalar or any(p in ("..", "", ".") or ":" in p for p in parcalar):
        return None
    from pathlib import PureWindowsPath
    if PureWindowsPath(str(ad)).drive or PureWindowsPath(str(ad)).root:
        return None
    return kok.joinpath(*parcalar)


def _dizin_boyutu(kok: Path) -> int:
    toplam = 0
    for dizin, _alt, dosyalar in os.walk(kok):
        for ad in dosyalar:
            try:
                toplam += os.lstat(os.path.join(dizin, ad)).st_size
            except OSError:
                continue
    return toplam


def arsiv_ac(arsiv: Path, hedef_dizin: Path, bicim: str, azami_toplam: int = AZAMI_ARSIV_ACILMIS,
             azami_oge: int = AZAMI_ARSIV_OGE) -> tuple[list[Path], list[str]]:
    """Open an archive into an empty directory; return (files sorted by member path, skipped member notes)."""
    hedef_dizin.mkdir(parents=True, exist_ok=False)
    atlanan = []
    if bicim == "zip":
        dosyalar = []
        with zipfile.ZipFile(arsiv) as z:
            uyeler = z.infolist()
            if len(uyeler) > azami_oge:
                raise ValueError(f"arşivde {len(uyeler)} öğe var (sınır {azami_oge})")
            toplam = 0
            yazilanlar = set()
            for uye in uyeler:
                # Directory entries: '/' or '\' at the end (Windows tools) or the MS-DOS directory bit.
                if uye.is_dir() or uye.filename.endswith("\\") or uye.external_attr & 0x10:
                    continue
                if ((uye.external_attr >> 16) & 0o170000) == 0o120000:
                    atlanan.append(f"bağlantı atlandı: {uye.filename[:120]}")
                    continue
                yol = _guvenli_yol(hedef_dizin, uye.filename)
                if yol is None:
                    atlanan.append(f"güvensiz yol atlandı: {uye.filename[:120]}")
                    continue
                anahtar = yol.relative_to(hedef_dizin).as_posix().casefold()
                if anahtar in yazilanlar:
                    atlanan.append(f"aynı adlı ikinci öğe atlandı: {uye.filename[:120]}")
                    continue
                toplam += uye.file_size
                if toplam > azami_toplam:
                    raise ValueError("arşivin açılmış boyutu sınırı aşıyor")
                yol.parent.mkdir(parents=True, exist_ok=True)
                yazilan = 0
                try:
                    with z.open(uye) as kaynak, open(yol, "wb") as cikti:
                        for parca in iter(lambda: kaynak.read(1 << 20), b""):
                            yazilan += len(parca)
                            if yazilan > uye.file_size + (1 << 20) or yazilan > azami_toplam:
                                raise ValueError("arşiv öğesi bildirilen boyutunu aşıyor")
                            cikti.write(parca)
                except (RuntimeError, NotImplementedError, EOFError, zipfile.BadZipFile, OSError) as exc:
                    # encrypted members, unsupported methods (Deflate64, AES), broken streams
                    raise ValueError(f"arşiv öğesi açılamadı ({type(exc).__name__}): {uye.filename[:80]}") from exc
                except Exception as exc:  # noqa: BLE001 - e.g. zlib.error from a broken deflate stream
                    raise ValueError(f"arşiv öğesi açılamadı ({type(exc).__name__}): {uye.filename[:80]}") from exc
                yazilanlar.add(anahtar)
                dosyalar.append(yol)
        return sorted(dosyalar, key=lambda y: y.relative_to(hedef_dizin).as_posix()), atlanan
    bsdtar = shutil.which("bsdtar")
    if not bsdtar:
        raise OSError(f"{bicim} arşivi için bsdtar gerekli (Ubuntu: sudo apt install libarchive-tools)")
    liste = subprocess.run([bsdtar, "-tf", str(arsiv)], capture_output=True, text=True, timeout=600)
    if liste.returncode != 0:
        raise OSError(f"arşiv listelenemedi: {liste.stderr[:200]}")
    adlar = [s for s in liste.stdout.splitlines() if s and not s.endswith(("/", "\\"))]
    if len(adlar) > azami_oge:
        raise ValueError(f"arşivde {len(adlar)} öğe var (sınır {azami_oge})")
    for ad in adlar:
        if _guvenli_yol(hedef_dizin, ad) is None:
            raise ValueError(f"arşivde güvensiz yol: {ad[:120]}")
    # Sizes announced in the listing are checked first; the extraction is then
    # watched, because a header can lie: the process is stopped as soon as the
    # folder grows past the limit (a compression bomb never fills the disk).
    ayrintili = subprocess.run([bsdtar, "-tvf", str(arsiv)], capture_output=True, text=True, timeout=600)
    if ayrintili.returncode == 0:
        bildirilen = 0
        for satir in ayrintili.stdout.splitlines():
            alanlar = satir.split(None, 8)
            if len(alanlar) >= 5 and alanlar[4].isdigit():
                bildirilen += int(alanlar[4])
        if bildirilen > azami_toplam:
            raise ValueError("arşivin bildirilen açılmış boyutu sınırı aşıyor")
    surec = subprocess.Popen([bsdtar, "-xf", str(arsiv), "-C", str(hedef_dizin), "--no-same-owner",
                              "--no-same-permissions"], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    baslangic = time.monotonic()
    try:
        while surec.poll() is None:
            if _dizin_boyutu(hedef_dizin) > azami_toplam:
                raise ValueError("arşivin açılmış boyutu sınırı aşıyor")
            if time.monotonic() - baslangic > 1800:
                raise ValueError("arşiv açma 1800 s içinde bitmedi")
            time.sleep(0.1)
    finally:
        if surec.poll() is None:
            surec.kill()
            surec.wait(timeout=60)
    if surec.returncode != 0:
        raise OSError(f"arşiv açılamadı: {(surec.stderr.read() if surec.stderr else b'')[:200]!r}")
    dosyalar = []
    for yol in sorted(hedef_dizin.rglob("*"), key=lambda y: y.relative_to(hedef_dizin).as_posix()):
        if yol.is_symlink():
            yol.unlink()
            atlanan.append(f"bağlantı silindi: {yol.name[:120]}")
            continue
        if yol.is_file():
            dosyalar.append(yol)
    if _dizin_boyutu(hedef_dizin) > azami_toplam:
        raise ValueError("arşivin açılmış boyutu sınırı aşıyor")
    return dosyalar, atlanan


def _manifest_oku(hedef: Path) -> dict:
    yol = hedef / MANIFEST
    if yol.is_file():
        return json.loads(yol.read_text(encoding="utf-8"))
    return {"sema": SEMA, "dosyalar": [], "basarisiz": []}


def _kaydi_yerlestir(manifest: dict, kayit: dict) -> None:
    manifest["dosyalar"] = [d for d in manifest.get("dosyalar", []) if d.get("kod") != kayit["kod"]]
    manifest["dosyalar"].append(kayit)
    manifest["dosyalar"].sort(key=lambda d: d["kod"])


def _basarisiz_ekle(manifest: dict, kod: str, url: str, neden: str) -> None:
    manifest["basarisiz"] = [b for b in manifest.get("basarisiz", []) if b.get("kod") != kod]
    manifest["basarisiz"].append({"kod": kod, "url": url, "neden": neden[:300], "zaman": _simdi()})
    manifest["basarisiz"].sort(key=lambda b: b["kod"])


def _kaynak_ozeti(kaynak: dict) -> dict:
    alanlar = ("url", "sayfa", "depo", "yol", "lisans", "yazilim_ipucu", "pafta_turu", "gercek", "not")
    return {f"kaynak_{a}" if a in ("url", "sayfa", "yol") else a: kaynak[a] for a in alanlar if kaynak.get(a)}


def _uzanti(bicim: str) -> str:
    return {"dwg": ".dwg", "dxf": ".dxf", "ifc": ".ifc"}.get(bicim, ".bin")


def _yerlestir(hazir: list[tuple[Path, Path]]) -> None:
    """Move checked files into the dataset; all of them or none.

    A file already at a target (an earlier download of the same code) is
    kept aside and put back if any move fails.
    """
    yedekler, yerlesen = [], []
    try:
        for kaynak, hedef_dosya in hazir:
            hedef_dosya.parent.mkdir(parents=True, exist_ok=True)
            if hedef_dosya.exists():
                yedek = hedef_dosya.with_name(hedef_dosya.name + ".onceki")
                os.replace(hedef_dosya, yedek)
                yedekler.append((yedek, hedef_dosya))
            os.replace(kaynak, hedef_dosya)
            yerlesen.append(hedef_dosya)
    except Exception:
        for hedef_dosya in yerlesen:
            hedef_dosya.unlink(missing_ok=True)
        for yedek, hedef_dosya in yedekler:
            os.replace(yedek, hedef_dosya)
        raise
    for yedek, _ in yedekler:
        yedek.unlink(missing_ok=True)


def kaynagi_isle(kaynak: dict, hedef: Path, manifest: dict, dwg_oku: bool = False,
                 azami: int = AZAMI_INDIRME) -> list[dict]:
    """Download one source entry, check every file it yields, then place them; return the new records.

    Nothing enters the dataset folder before every file of the source has
    been checked and inventoried in a working folder (archives_tmp/), so a
    failing source never leaves a half-placed or overwritten file behind.
    """
    kod, kategori, url = kaynak["kod"], kaynak["kategori"], kaynak["url"]
    if kategori not in KATEGORILER:
        raise ValueError(f"{kod}: bilinmeyen kategori {kategori!r}")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,40}", kod):
        raise ValueError(f"{kod!r}: kod yalnız harf, rakam, '-' ve '_' içerebilir")
    gecici_kok = hedef / GECICI_DIZIN
    gecici_kok.mkdir(parents=True, exist_ok=True)
    calisma = Path(tempfile.mkdtemp(prefix=f"{kod}_", dir=gecici_kok))
    try:
        indirilen = calisma / "indirilen.bin"
        sha, boyut = indir_url(url, indirilen, azami=azami)
        beklenen = (kaynak.get("sha256") or "").lower()
        if beklenen and beklenen != sha:
            raise ValueError(f"SHA-256 uyuşmuyor: beklenen {beklenen[:12]}…, gelen {sha[:12]}…")
        bilgi = bicim_tespit(indirilen)
        bicim = bilgi["bicim"]
        if bicim == "lfs_isaretcisi":
            raise ValueError("Git LFS işaretçisi indi (dosyanın kendisi değil); media.githubusercontent.com "
                             "adresini kullanın")
        if bicim in ARSIV_BICIMLERI:
            acilan_kok = calisma / "acilan"
            acilan, atlanan = arsiv_ac(indirilen, acilan_kok, bicim)
            desenler = kaynak.get("arsiv_icinden") or []
            secilen = []
            for yol in acilan:
                ic_yol = yol.relative_to(acilan_kok).as_posix()
                if desenler and not any(fnmatch.fnmatch(ic_yol.lower(), d.lower()) for d in desenler):
                    continue
                ic_bicim = bicim_tespit(yol)["bicim"]
                if ic_bicim in CAD_BICIMLERI:
                    secilen.append((yol, ic_yol, ic_bicim))
            if not secilen:
                raise ValueError("arşivde seçilecek DWG/DXF/IFC bulunamadı")
            kayitlar, hazir = [], []
            for sira, (yol, ic_yol, ic_bicim) in enumerate(secilen, start=1):
                alt_kod = f"{kod}-{sira:02d}"
                alt_kategori = "ifc_models" if ic_bicim == "ifc" else kategori
                hedef_dosya = hedef / alt_kategori / f"{alt_kod}{_uzanti(ic_bicim)}"
                kayit = {"kod": alt_kod, "kategori": alt_kategori,
                         "dosya": hedef_dosya.relative_to(hedef).as_posix(),
                         "arsiv": {"kod": kod, "sha256": sha, "boyut": boyut, "bicim": bicim,
                                   "ic_yol": _temiz_metin(ic_yol), "atlanan_oge": len(atlanan)},
                         **_kaynak_ozeti(kaynak), "indirme_zamani": _simdi()}
                kayit.update(denetle(yol, dwg_oku=dwg_oku))
                kayit["statik_kanit"] = statik_kanit_ozeti(kayit)
                kayitlar.append(kayit)
                hazir.append((yol, hedef_dosya))
            _yerlestir(hazir)
            return kayitlar
        if bicim not in CAD_BICIMLERI:
            raise ValueError(f"beklenen DWG/DXF/IFC değil, gelen biçim: {bicim}")
        if bicim == "ifc" and kategori != "ifc_models":
            kategori = "ifc_models"
        hedef_dosya = hedef / kategori / f"{kod}{_uzanti(bicim)}"
        kayit = {"kod": kod, "kategori": kategori, "dosya": hedef_dosya.relative_to(hedef).as_posix(),
                 **_kaynak_ozeti(kaynak), "indirme_zamani": _simdi()}
        kayit.update(denetle(indirilen, dwg_oku=dwg_oku))
        if kayit["sha256"] != sha:
            raise ValueError("denetim sırasında SHA-256 değişti")
        kayit["statik_kanit"] = statik_kanit_ozeti(kayit)
        _yerlestir([(indirilen, hedef_dosya)])
        return [kayit]
    finally:
        shutil.rmtree(calisma, ignore_errors=True)


def komut_indir(args) -> int:
    hedef = Path(args.hedef)
    liste = json.loads(Path(args.liste).read_text(encoding="utf-8"))
    kaynaklar = liste.get("kaynaklar", [])
    if args.sadece:
        istenen = set(args.sadece)
        kaynaklar = [k for k in kaynaklar if k.get("kod") in istenen]
    for kategori in KATEGORILER + (GECICI_DIZIN,):
        (hedef / kategori).mkdir(parents=True, exist_ok=True)
    manifest = _manifest_oku(hedef)
    manifest.update({"sema": SEMA, "arac": "tools/veri_seti.py", "guncelleme": _simdi(),
                     "uyari": "Üçüncü taraf dosyalar; kendi lisanslarıyla. Sayımlar envanterdir, "
                              "doğrulanmış referans (GT) değildir. Klasör Git dışıdır."})
    basari = hata = 0
    for kaynak in kaynaklar:
        kod = str(kaynak.get("kod", "?"))
        try:
            kayitlar = kaynagi_isle(kaynak, hedef, manifest, dwg_oku=args.dwg_oku)
        except Exception as exc:  # noqa: BLE001 - one bad untrusted source must not stop the others
            hata += 1
            neden = _yol_temizle(f"{type(exc).__name__}: {exc}", veri_seti=hedef)
            _basarisiz_ekle(manifest, kod, str(kaynak.get("url", "")), neden)
            print(f"{kod}: BAŞARISIZ - {neden}", file=sys.stderr)
        else:
            manifest["basarisiz"] = [b for b in manifest.get("basarisiz", []) if b.get("kod") != kod]
            for kayit in kayitlar:
                _kaydi_yerlestir(manifest, kayit)
                basari += 1
                print(f"{kayit['kod']}: {kayit['bicim']} {kayit.get('bicim_surumu') or ''} "
                      f"{kayit['boyut']} bayt -> {kayit['dosya']}")
        _json_yaz(hedef / MANIFEST, manifest)
    gecici = hedef / GECICI_DIZIN
    kalan = [p for p in gecici.iterdir()] if gecici.is_dir() else []
    print(f"tamam: {basari} dosya, {hata} başarısız kaynak; archives_tmp içinde kalan öğe: {len(kalan)}")
    return 0 if hata == 0 else 1


def komut_dogrula(args) -> int:
    hedef = Path(args.hedef)
    manifest = _manifest_oku(hedef)
    sorun = 0
    for kayit in manifest.get("dosyalar", []):
        yol = hedef / kayit["dosya"]
        if not yol.is_file():
            print(f"{kayit['kod']}: EKSİK {kayit['dosya']}")
            sorun += 1
            continue
        sha = sha256_dosya(yol)
        if sha != kayit.get("sha256"):
            print(f"{kayit['kod']}: SHA-256 FARKLI")
            sorun += 1
    print(f"{len(manifest.get('dosyalar', []))} kayıt, {sorun} sorun")
    return 0 if sorun == 0 else 1


def komut_yenile(args) -> int:
    """Re-run the inventory of files already in the dataset (after this tool changed).

    The source fields (address, licence, notes) and the download time stay;
    the file must still have the recorded SHA-256, otherwise it is reported
    and left as it is.
    """
    hedef = Path(args.hedef)
    manifest = _manifest_oku(hedef)
    istenen = set(args.sadece or [])
    sorun = 0
    for kayit in manifest.get("dosyalar", []):
        if istenen and kayit["kod"] not in istenen:
            continue
        yol = hedef / kayit["dosya"]
        if not yol.is_file() or sha256_dosya(yol) != kayit.get("sha256"):
            print(f"{kayit['kod']}: dosya yok ya da SHA-256 farklı, yenilenmedi")
            sorun += 1
            continue
        eski_dwg = kayit.get("dwg") or {}
        yeni = denetle(yol, dwg_oku=args.dwg_oku)
        if yeni.get("bicim") == "dwg" and eski_dwg.get("dxf"):
            yeni_dwg = yeni.get("dwg") or {}
            if not args.dwg_oku:
                # Without --dwg-oku only the version is re-read: the earlier
                # reading of the drawing (layers, $INSUNITS) stays.
                yeni["dwg"] = {**eski_dwg, "surum_kodu": yeni_dwg.get("surum_kodu"), "surum": yeni_dwg.get("surum")}
            elif (yeni_dwg.get("donusum") or {}).get("durum") != "TAMAM":
                print(f"{kayit['kod']}: DWG yeniden okunamadı, önceki envanter korundu")
                sorun += 1
                continue
        for anahtar in ("dxf", "dwg", "ifc", "bicim_surumu", "dxf_kodlama"):
            kayit.pop(anahtar, None)
        kayit.update(yeni)
        kayit["statik_kanit"] = statik_kanit_ozeti(kayit)
        print(f"{kayit['kod']}: envanter yenilendi")
    manifest["guncelleme"] = _simdi()
    _json_yaz(hedef / MANIFEST, manifest)
    return 0 if sorun == 0 else 1


def komut_cikar(args) -> int:
    """Remove records (and their files) by code, e.g. after a source was rejected."""
    hedef = Path(args.hedef)
    manifest = _manifest_oku(hedef)
    istenen = set(args.kodlar)
    kalan, cikan = [], []
    for kayit in manifest.get("dosyalar", []):
        kod = kayit["kod"]
        ana = kayit.get("arsiv", {}).get("kod")
        (cikan if kod in istenen or ana in istenen else kalan).append(kayit)
    for kayit in cikan:
        yol = (hedef / kayit["dosya"]).resolve()
        try:
            yol.relative_to(hedef.resolve())
        except ValueError:
            continue
        yol.unlink(missing_ok=True)
        print(f"{kayit['kod']}: çıkarıldı ({args.neden or 'neden belirtilmedi'})")
    manifest["dosyalar"] = kalan
    if args.neden:
        manifest.setdefault("cikarilan", []).extend(
            {"kod": k["kod"], "kaynak_url": k.get("kaynak_url"), "neden": args.neden[:300], "zaman": _simdi()}
            for k in cikan)
    _json_yaz(hedef / MANIFEST, manifest)
    return 0


def komut_denetle(args) -> int:
    for ad in args.dosyalar:
        kayit = {"dosya": Path(ad).name, **denetle(Path(ad), dwg_oku=args.dwg_oku)}
        kayit["statik_kanit"] = statik_kanit_ozeti(kayit)
        print(json.dumps(kayit, ensure_ascii=False))
    return 0


# --------------------------------------------------------------------------- analysis

def _ozet_hata(exc: BaseException, cizim: Path) -> str:
    return _temiz_metin(_yol_temizle(f"{type(exc).__name__}: {exc}", cizim))[:600]


def _iz_ozeti(exc: BaseException, cizim: Path) -> list[str]:
    import traceback

    satirlar = traceback.format_exception(type(exc), exc, exc.__traceback__)
    return [_temiz_metin(_yol_temizle(s, cizim))[:400] for s in satirlar[-12:]]


def _rapor_ozeti(rapor) -> dict:
    sinif = dict(getattr(rapor, "dikey_sinif_sayilari", None) or {})
    bulgular = Counter(getattr(b, "kod", None) or getattr(b, "tur", None) or type(b).__name__
                       for b in (getattr(rapor, "bulgular", None) or []))
    return {
        "birim": getattr(rapor, "birim", None),
        "birim_kaynagi": getattr(rapor, "birim_secim_kaynagi", None),
        "dikey_sinif_sayilari": sinif,
        "kolon": sinif.get("KOLON", 0),
        "perde": sinif.get("PERDE", 0) + sinif.get("PERDE_ADAYI", 0),
        "dikey_belirsiz": sinif.get("BELIRSIZ", 0),
        "kiris_guvenilir": getattr(rapor, "guvenilir_kiris_sayisi", 0),
        "kiris_belirsiz": getattr(rapor, "belirsiz_kiris_sayisi", 0),
        "aks_dusey": getattr(rapor, "dusey_aks_sayisi", 0),
        "aks_yatay": getattr(rapor, "yatay_aks_sayisi", 0),
        "katmanlar": {k: list(v) if isinstance(v, (list, tuple, set)) else v
                      for k, v in (getattr(rapor, "katmanlar", None) or {}).items()},
        "bulgu_kodlari": dict(sorted(bulgular.items())),
    }


# Report fields that change from run to run of the same code on the same
# bytes: the size of the DXF the DWG reader writes (the DXF carries its own
# save time). Measured: two runs of one Sta4CAD DWG differed only here
# (498119 / 498117 bytes) and in the output path.
DEGISKEN_RAPOR_ALANLARI = frozenset({"output_bytes"})


def rapor_normal_json(rapor, cizim: Path) -> str | None:
    """The whole analysis report as canonical JSON with volatile values replaced.

    Path values (input, output, the DWG conversion's temporary folder) become
    ``<yol>``; the fields in DEGISKEN_RAPOR_ALANLARI become ``<degisken>``.
    Everything else, every count and every coordinate, stays.
    """
    try:
        veri = json.loads(rapor.to_json())
    except Exception:  # noqa: BLE001 - a report that cannot be serialised has no digest
        return None
    gecici = tempfile.gettempdir()
    yollar = tuple(
        x
        for x in {
            str(cizim),
            cizim.as_posix(),
            str(cizim.parent),
            cizim.parent.as_posix(),
            gecici,
            Path(gecici).as_posix(),
        }
        if x
    )

    def _temizle(deger):
        if isinstance(deger, dict):
            return {k: ("<degisken>" if k in DEGISKEN_RAPOR_ALANLARI else _temizle(v)) for k, v in deger.items()}
        if isinstance(deger, list):
            return [_temizle(v) for v in deger]
        if isinstance(deger, str) and deger.startswith(yollar):
            return "<yol>"
        return deger

    return json.dumps(_temizle(veri), sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def rapor_ozeti_sha256(rapor, cizim: Path) -> str | None:
    """SHA-256 of rapor_normal_json: two runs with the same digest produced the same report."""
    metin = rapor_normal_json(rapor, cizim)
    return None if metin is None else hashlib.sha256(metin.encode("utf-8")).hexdigest()


def _oneri_ozeti(exc) -> dict:
    oneri = getattr(exc, "etiket_olcek_onerisi", None)
    kiris = getattr(exc, "kiris_katmani_onerisi", None)
    kumeler = getattr(exc, "kume_olcek_onerileri", None) or []
    return {
        "etiket_olcegi": None if oneri is None else {
            "durum": getattr(oneri, "durum", None), "olcek": getattr(oneri, "olcek_metni", None),
            "kolon_katmani": getattr(oneri, "kolon_katmani", None),
            "eslesme": getattr(oneri, "eslesme_adedi", None)},
        "kiris_katmani": None if kiris is None else {"durum": getattr(kiris, "durum", None),
                                                    "katman": getattr(kiris, "katman", None)},
        "kume_onerisi_adedi": len(kumeler),
    }


BASLIK_BIRIMLERI = {4: "mm", 5: "cm", 6: "m"}


def _tepe_bellek_mb() -> float | None:
    """Peak resident memory of this process in MB; None where it cannot be read (Windows)."""
    try:
        import resource
    except ImportError:
        return None
    tepe = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    # Linux reports kilobytes, macOS bytes.
    return round(tepe / (1024.0 * 1024.0) if sys.platform == "darwin" else tepe / 1024.0, 1)


def baslik_birimi(kayit: dict) -> str | None:
    """mm/cm/m from the inventoried $INSUNITS of a manifest record (DXF, or a read DWG)."""
    dxf = kayit.get("dxf") or (kayit.get("dwg") or {}).get("dxf") or {}
    return BASLIK_BIRIMLERI.get(dxf.get("insunits"))


def tek_analiz(cizim: Path, cikti_json: Path, etiket_olcegi: bool = True, baslik_birimi_: str | None = None,
               yonetmelik: str | None = None, rapor_dizini: Path | None = None) -> dict:
    """One analysis in this process (called in a child process by ``analiz``).

    Paths, each recorded separately:

    * ``otomatik``: the analysis as the CLI runs it without options.
    * ``etiket_yolu``: after a unit stop with a label-scale suggestion, the
      suggestion accepted (what ``--etiket-olcegi`` does, pafta.cli_olcek.pafta_ile).
    * ``baslik_birimi_yolu``: after a unit stop that the label path did not
      resolve, the unit written in the file header forced, standing for a
      user who confirms that unit. It is a user decision, never evidence
      that the unit is right.
    """
    import ezdxf
    from pafta.birim import BirimBelirsizHatasi
    from pafta.dwg_okuyucu import DwgDonusumHatasi
    from pafta.etiket_olcek import kalibrasyon_referanslari
    from pafta.kalibrasyon import kalibrasyon_hesapla
    from pafta.kat import KatPaftasi

    cizim = Path(cizim).resolve()
    bicim = bicim_tespit(cizim)["bicim"]
    okuyucu = "acadsharp" if bicim == "dwg" else None
    if rapor_dizini is not None:
        # A path that no longer completes must not leave the previous run's report behind.
        for eski in ("otomatik.json", "etiket.json", "baslik.json"):
            (Path(rapor_dizini) / eski).unlink(missing_ok=True)
    sonuc = {"bicim": bicim, "kaynak_sha_once": sha256_dosya(cizim), "yonetmelik": yonetmelik or "TBDY2018"}
    baslangic = time.perf_counter()

    def _yol(cikis: Path, **kw) -> dict:
        try:
            with KatPaftasi(cizim, dwg_okuyucu=okuyucu, yonetmelik=yonetmelik, **kw) as pafta:
                rapor = pafta.temizle(cikis)
                # The desktop application runs the axis step right after the
                # cleaning step on the same analysis (gui/app.py); without it
                # the axis counts of the report stay 0.
                try:
                    rapor = pafta.aks_uret(cikis.with_name(cikis.stem + "_aks.dxf"))
                    aks = {"aks_durum": "TAMAM"}
                except Exception as exc:  # noqa: BLE001 - recorded, the cleaning result stays
                    aks = {"aks_durum": "COKME", "aks_neden": _ozet_hata(exc, cizim), "aks_iz": _iz_ozeti(exc, cizim)}
            normal = rapor_normal_json(rapor, cizim)
            if rapor_dizini is not None and normal is not None:
                Path(rapor_dizini).mkdir(parents=True, exist_ok=True)
                (Path(rapor_dizini) / f"{cikis.stem}.json").write_text(normal, encoding="utf-8")
            return {"durum": "TAMAM", **_rapor_ozeti(rapor), **aks,
                    "rapor_sha256": None if normal is None else hashlib.sha256(normal.encode("utf-8")).hexdigest()}
        except BirimBelirsizHatasi as exc:
            return {"durum": "BIRIM_DURDU", "neden": _ozet_hata(exc, cizim), "_hata": exc}
        except DwgDonusumHatasi as exc:
            return {"durum": "DWG_OKUNAMADI", "neden": _ozet_hata(exc, cizim)}
        except (ezdxf.DXFError, UnicodeError) as exc:
            return {"durum": "DXF_OKUNAMADI", "neden": _ozet_hata(exc, cizim)}
        except OSError as exc:
            # ezdxf.readfile refuses some inputs with OSError ("not a DXF file",
            # e.g. a byte-order mark): an input problem, not an engine crash.
            if "not a DXF file" in str(exc) or not cizim.is_file():
                return {"durum": "DXF_OKUNAMADI", "neden": _ozet_hata(exc, cizim)}
            return {"durum": "COKME", "neden": _ozet_hata(exc, cizim), "iz": _iz_ozeti(exc, cizim)}
        except Exception as exc:  # noqa: BLE001 - a crash is the finding this runner looks for
            return {"durum": "COKME", "neden": _ozet_hata(exc, cizim), "iz": _iz_ozeti(exc, cizim)}

    with tempfile.TemporaryDirectory(prefix="sca_veri_") as gecici:
        otomatik = _yol(Path(gecici) / "otomatik.dxf")
        hata = otomatik.pop("_hata", None)
        sonuc.update(yol="otomatik", **otomatik)
        if hata is not None:
            sonuc.update(_oneri_ozeti(hata))
            oneri = getattr(hata, "etiket_olcek_onerisi", None)
            if etiket_olcegi and oneri is not None and getattr(oneri, "durum", None) == "ONERI":
                secimler = {"KOLON": [oneri.kolon_katmani]}
                kiris = getattr(hata, "kiris_katmani_onerisi", None)
                if kiris is not None and getattr(kiris, "durum", None) == "ONERI":
                    secimler["KIRIS"] = [kiris.katman]
                try:
                    kalibrasyon = kalibrasyon_hesapla(kalibrasyon_referanslari(oneri), "cm")
                except Exception as exc:  # noqa: BLE001
                    sonuc["etiket_yolu"] = {"durum": "COKME", "neden": _ozet_hata(exc, cizim),
                                            "iz": _iz_ozeti(exc, cizim)}
                else:
                    etiket = _yol(Path(gecici) / "etiket.dxf", secimler=secimler, kalibrasyon_sonucu=kalibrasyon)
                    etiket.pop("_hata", None)
                    sonuc["etiket_yolu"] = etiket
            etiket_tamam = (sonuc.get("etiket_yolu") or {}).get("durum") == "TAMAM"
            if baslik_birimi_ in ("mm", "cm", "m") and not etiket_tamam:
                baslik = _yol(Path(gecici) / "baslik.dxf", birim_zorla=baslik_birimi_)
                baslik.pop("_hata", None)
                sonuc["baslik_birimi_yolu"] = {"birim_zorla": baslik_birimi_, **baslik}
    sonuc["sure_s"] = round(time.perf_counter() - baslangic, 2)
    sonuc["tepe_rss_mb"] = _tepe_bellek_mb()
    sonuc["kaynak_sha_sonra"] = sha256_dosya(cizim)
    sonuc["kaynak_degismedi"] = sonuc["kaynak_sha_once"] == sonuc["kaynak_sha_sonra"]
    _json_yaz(Path(cikti_json), sonuc)
    return sonuc


def komut_analiz(args) -> int:
    hedef = Path(args.hedef).resolve()
    manifest = _manifest_oku(hedef)
    kayitlar = [k for k in manifest.get("dosyalar", []) if k.get("bicim") in ("dxf", "dwg")]
    if args.sadece:
        istenen = set(args.sadece)
        kayitlar = [k for k in kayitlar if k["kod"] in istenen]
    cikti = Path(args.cikti)
    kok = Path(__file__).resolve().parents[1]
    kaynak_degisti = []
    with open(cikti, "a", encoding="utf-8") as sonuc_dosyasi:
        for kayit in kayitlar:
            cizim = hedef / kayit["dosya"]
            with tempfile.TemporaryDirectory(prefix="sca_veri_cocuk_") as gecici:
                json_yolu = Path(gecici) / "sonuc.json"
                komut = [sys.executable, "-m", "tools.veri_seti", "_tek", str(cizim), str(json_yolu)]
                if args.etiketsiz:
                    komut.append("--etiketsiz")
                birim = baslik_birimi(kayit)
                if birim and not args.baslik_birimsiz:
                    komut += ["--baslik-birimi", birim]
                # European/international layer vocabulary is gated by the EN
                # profile (pafta/katman.py); Turkish sheets keep TBDY 2018.
                if kayit.get("kategori") == "intl_statik" and not args.tek_profil:
                    komut += ["--yonetmelik", "EN1998-1"]
                if args.rapor_dizini:
                    komut += ["--rapor-dizini", str(Path(args.rapor_dizini).resolve() / kayit["kod"])]
                baslangic = time.perf_counter()
                cocuk_gecici = Path(gecici) / "tmp"
                cocuk_gecici.mkdir()
                ortam = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "TMPDIR": str(cocuk_gecici),
                         "TEMP": str(cocuk_gecici), "TMP": str(cocuk_gecici)}
                sonuc = _cocugu_kos(komut, kok, ortam, args.sure)
                if sonuc is None:
                    sonuc = {"durum": "ZAMAN_ASIMI", "sure_s": args.sure}
                    sonuc["kaynak_degismedi"] = sha256_dosya(cizim) == kayit.get("sha256")
                elif json_yolu.is_file():
                    sonuc = json.loads(json_yolu.read_text(encoding="utf-8"))
                else:
                    sonuc = {"durum": "SUREC_HATASI", "cikis_kodu": sonuc["cikis_kodu"],
                             "stderr_son": _temiz_metin(_yol_temizle(sonuc["stderr"][-1500:], cizim, hedef))}
                    sonuc["kaynak_degismedi"] = sha256_dosya(cizim) == kayit.get("sha256")
            sonuc = {"kod": kayit["kod"], "kategori": kayit.get("kategori"), "dosya": kayit["dosya"],
                     "toplam_sure_s": round(time.perf_counter() - baslangic, 2), **sonuc}
            sonuc_dosyasi.write(json.dumps(sonuc, ensure_ascii=False) + "\n")
            sonuc_dosyasi.flush()
            ek = sonuc.get("etiket_yolu", {}).get("durum") if isinstance(sonuc.get("etiket_yolu"), dict) else None
            print(f"{kayit['kod']}: {sonuc.get('durum')}{' / etiket ' + ek if ek else ''} "
                  f"{sonuc.get('sure_s', sonuc.get('toplam_sure_s'))} s", flush=True)
            if sonuc.get("kaynak_degismedi") is False:
                kaynak_degisti.append(kayit["kod"])
                print(f"{kayit['kod']}: UYARI kaynak dosyanın SHA-256'sı değişti", file=sys.stderr, flush=True)
    return 1 if kaynak_degisti else 0


def _cocugu_kos(komut: list, kok: Path, ortam: dict, sure: int) -> dict | None:
    """Run one child analysis in its own process group; None when it timed out.

    On a timeout the whole group is stopped, so the DWG reader and other
    grandchildren do not keep running beside the next analysis.
    """
    secenek = {}
    if os.name == "posix":
        secenek["start_new_session"] = True
    else:
        secenek["creationflags"] = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
    surec = subprocess.Popen(komut, cwd=kok, env=ortam, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             text=True, encoding="utf-8", errors="replace", **secenek)
    try:
        _cikti, hata = surec.communicate(timeout=sure)
    except subprocess.TimeoutExpired:
        if os.name == "posix":
            import signal
            try:
                os.killpg(surec.pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                surec.kill()
        else:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(surec.pid)], capture_output=True)
            surec.kill()
        surec.communicate()
        return None
    return {"cikis_kodu": surec.returncode, "stderr": hata or ""}


def komut_tek(args) -> int:
    tek_analiz(Path(args.cizim), Path(args.cikti), etiket_olcegi=not args.etiketsiz,
               baslik_birimi_=args.baslik_birimi, yonetmelik=args.yonetmelik,
               rapor_dizini=Path(args.rapor_dizini) if args.rapor_dizini else None)
    return 0


# --------------------------------------------------------------------------- comparison

KARSILASTIRMA_ALANLARI = ("birim", "kolon", "perde", "dikey_belirsiz", "dikey_sinif_sayilari", "kiris_guvenilir",
                          "kiris_belirsiz", "aks_dusey", "aks_yatay", "katmanlar", "aks_durum", "rapor_sha256")


def _sonuclari_oku(yol: Path) -> dict:
    sonuc = {}
    for satir in Path(yol).read_text(encoding="utf-8").splitlines():
        if satir.strip():
            kayit = json.loads(satir)
            sonuc[kayit["kod"]] = kayit
    return sonuc


def _neden_kodu(neden: str | None) -> str | None:
    """Exception type and the engine's [CODE] of a stop/failure text, without the wording."""
    if not neden:
        return None
    tur = str(neden).split(":", 1)[0].strip()
    kod = re.search(r"\[([A-Z_]+)\]", str(neden))
    return f"{tur} [{kod.group(1)}]" if kod else tur


def sonuc_ozeti(kayit: dict) -> dict:
    """Comparable summary of one analysis record: input identity, the state of every path,
    the counts of each, the stop reasons and the scale/beam-layer suggestions."""
    ozet = {"durum": kayit.get("durum"), "kaynak_sha_once": kayit.get("kaynak_sha_once"),
            "kaynak_degismedi": kayit.get("kaynak_degismedi"), "neden": _neden_kodu(kayit.get("neden")),
            "kiris_katmani": (kayit.get("kiris_katmani") or {}).get("katman"),
            "kume_onerisi_adedi": kayit.get("kume_onerisi_adedi")}
    for ad in ("otomatik", "etiket_yolu", "baslik_birimi_yolu"):
        yol = kayit if ad == "otomatik" else (kayit.get(ad) or {})
        if not yol:
            continue
        ozet[f"{ad}.durum"] = yol.get("durum")
        if ad != "otomatik" and yol.get("neden"):
            ozet[f"{ad}.neden"] = _neden_kodu(yol.get("neden"))
        if yol.get("aks_neden"):
            ozet[f"{ad}.aks_neden"] = _neden_kodu(yol.get("aks_neden"))
        if yol.get("durum") == "TAMAM":
            for alan in KARSILASTIRMA_ALANLARI:
                ozet[f"{ad}.{alan}"] = yol.get(alan)
    oneri = kayit.get("etiket_olcegi") or {}
    if oneri:
        ozet["etiket_olcegi"] = (oneri.get("durum"), oneri.get("olcek"), oneri.get("kolon_katmani"),
                                 oneri.get("eslesme"))
    return ozet


def karsilastir(eski: dict, yeni: dict) -> dict:
    """Per-code differences between two analysis result sets (``analiz`` output)."""
    farklar = {}
    for kod in sorted(set(eski) | set(yeni)):
        if kod not in eski or kod not in yeni:
            farklar[kod] = {"_kayit": ("var" if kod in eski else "yok", "var" if kod in yeni else "yok")}
            continue
        a, b = sonuc_ozeti(eski[kod]), sonuc_ozeti(yeni[kod])
        fark = {k: (a.get(k), b.get(k)) for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)}
        if fark:
            farklar[kod] = fark
    return farklar


def komut_karsilastir(args) -> int:
    eski, yeni = _sonuclari_oku(Path(args.eski)), _sonuclari_oku(Path(args.yeni))
    if args.haric:
        for kod in args.haric:
            eski.pop(kod, None)
            yeni.pop(kod, None)
    farklar = karsilastir(eski, yeni)
    ortak = len(set(eski) & set(yeni))
    for kod, fark in farklar.items():
        print(kod)
        for alan, (a, b) in fark.items():
            print(f"    {alan}: {a!r} -> {b!r}")
    print(f"{ortak} ortak kayıt, {sum(1 for k in farklar if k in eski and k in yeni)} farklı; "
          f"yalnız eskide {len(set(eski) - set(yeni))}, yalnız yenide {len(set(yeni) - set(eski))}")
    return 0 if not farklar else 1


# --------------------------------------------------------------------------- report

def komut_rapor(args) -> int:
    hedef = Path(args.hedef)
    manifest = _manifest_oku(hedef)
    satirlar = ["| Kod | Kategori | Biçim | Sürüm | Boyut (KB) | Statik kanıt | Yazılım izi | Lisans |",
                "|---|---|---|---|---:|---|---|---|"]
    for k in manifest.get("dosyalar", []):
        kanit = k.get("statik_kanit") or {}
        if k.get("ifc"):
            ozet = f"IFC yapısal {k['ifc'].get('yapisal_eleman_sayisi', 0)}"
            yazilim = (k["ifc"].get("kaynak_sistem") or k["ifc"].get("on_isleyici") or "")[:40]
        else:
            dxf = k.get("dxf") or (k.get("dwg") or {}).get("dxf") or {}
            ozet = (f"katman {kanit.get('statik_katman_sayisi', '-')}, etiket {kanit.get('eleman_etiketi', '-')}"
                    if dxf else "DWG okunmadı")
            yazilim = ", ".join(sorted({a.split(":", 1)[1] for a in (dxf.get("yazilim_izleri") or {})}))[:40]
        satirlar.append(f"| {k['kod']} | {k['kategori']} | {k['bicim']} | {k.get('bicim_surumu') or ''} | "
                        f"{k['boyut'] / 1024:.0f} | {ozet} | {yazilim or '-'} | {k.get('lisans', 'belirtilmemiş')} |")
    print("\n".join(satirlar))
    if args.analiz:
        print("\n| Kod | Otomatik | Etiket yolu | Başlık birimi yolu | Sayım yolu | Kolon | Perde | "
              "Kiriş (güv./belirsiz) | Süre (s) | Tepe RSS (MB) | Kaynak aynı |")
        print("|---|---|---|---|---|---:|---:|---|---:|---:|---|")
        for satir in Path(args.analiz).read_text(encoding="utf-8").splitlines():
            if not satir.strip():
                continue
            s = json.loads(satir)
            etiket = s.get("etiket_yolu") or {}
            baslik = s.get("baslik_birimi_yolu") or {}
            secenekler = (("otomatik", s), ("etiket", etiket), (f"başlık {baslik.get('birim_zorla', '')}".strip(), baslik))
            yol, kaynak = next(((ad, y) for ad, y in secenekler if y.get("durum") == "TAMAM"), ("-", {}))
            print(f"| {s['kod']} | {s.get('durum')} | {etiket.get('durum', '-')} | {baslik.get('durum', '-')} | {yol} | "
                  f"{kaynak.get('kolon', '-')} | {kaynak.get('perde', '-')} | "
                  f"{kaynak.get('kiris_guvenilir', '-')}/{kaynak.get('kiris_belirsiz', '-')} | "
                  f"{s.get('sure_s', '-')} | {s.get('tepe_rss_mb', '-')} | {s.get('kaynak_degismedi', '-')} |")
    return 0


def main(argv=None) -> int:
    ayr = argparse.ArgumentParser(prog="python -m tools.veri_seti", description=__doc__.split("\n\n")[0])
    alt = ayr.add_subparsers(dest="komut", required=True)
    p = alt.add_parser("indir", help="kaynak listesini indir, doğrula, yerleştir, manifest yaz")
    p.add_argument("--liste", required=True)
    p.add_argument("--hedef", default="pafta_dataset")
    p.add_argument("--sadece", nargs="*")
    p.add_argument("--dwg-oku", action="store_true", help="DWG'yi ACadSharp ile okuyup katman envanteri çıkar")
    p.set_defaults(fonk=komut_indir)
    p = alt.add_parser("denetle", help="dosya envanteri (JSON satırı)")
    p.add_argument("dosyalar", nargs="+")
    p.add_argument("--dwg-oku", action="store_true")
    p.set_defaults(fonk=komut_denetle)
    p = alt.add_parser("yenile", help="mevcut dosyaların envanterini yeniden çıkar (kaynak alanları korunur)")
    p.add_argument("--hedef", default="pafta_dataset")
    p.add_argument("--sadece", nargs="*")
    p.add_argument("--dwg-oku", action="store_true")
    p.set_defaults(fonk=komut_yenile)
    p = alt.add_parser("cikar", help="kodla kayıt ve dosya çıkar (arşiv kodu verilirse tüm parçaları)")
    p.add_argument("kodlar", nargs="+")
    p.add_argument("--hedef", default="pafta_dataset")
    p.add_argument("--neden", default="")
    p.set_defaults(fonk=komut_cikar)
    p = alt.add_parser("dogrula", help="manifestteki SHA-256 değerlerini yeniden denetle")
    p.add_argument("--hedef", default="pafta_dataset")
    p.set_defaults(fonk=komut_dogrula)
    p = alt.add_parser("analiz", help="her DWG/DXF için ayrı süreçte SCA analizi")
    p.add_argument("--hedef", default="pafta_dataset")
    p.add_argument("--cikti", required=True)
    p.add_argument("--sadece", nargs="*")
    p.add_argument("--sure", type=int, default=900)
    p.add_argument("--etiketsiz", action="store_true", help="birim durmasında etiket ölçeği önerisini kabul etme")
    p.add_argument("--baslik-birimsiz", action="store_true",
                   help="birim durmasında başlıktaki birimi kullanıcı onayı gibi deneme")
    p.add_argument("--tek-profil", action="store_true",
                   help="uluslararası paftalarda da varsayılan TBDY 2018 profilini kullan")
    p.add_argument("--rapor-dizini", help="her yolun normalize tam rapor JSON'unu <dizin>/<kod>/ altına yaz")
    p.set_defaults(fonk=komut_analiz)
    p = alt.add_parser("_tek", help=argparse.SUPPRESS)
    p.add_argument("cizim")
    p.add_argument("cikti")
    p.add_argument("--etiketsiz", action="store_true")
    p.add_argument("--baslik-birimi", choices=["mm", "cm", "m"])
    p.add_argument("--yonetmelik", choices=["TBDY2018", "EN1998-1"])
    p.add_argument("--rapor-dizini")
    p.set_defaults(fonk=komut_tek)
    p = alt.add_parser("karsilastir", help="iki analiz sonuç dosyasını kod kod karşılaştır (eski/yeni motor)")
    p.add_argument("eski")
    p.add_argument("yeni")
    p.add_argument("--haric", nargs="*", help="karşılaştırmaya alınmayacak kodlar")
    p.set_defaults(fonk=komut_karsilastir)
    p = alt.add_parser("rapor", help="manifest (ve analiz) için Markdown tabloları")
    p.add_argument("--hedef", default="pafta_dataset")
    p.add_argument("--analiz")
    p.set_defaults(fonk=komut_rapor)
    args = ayr.parse_args(argv)
    return args.fonk(args)


if __name__ == "__main__":
    sys.exit(main())
