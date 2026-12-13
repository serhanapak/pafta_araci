"""Element list of an analysis as a spreadsheet-friendly CSV.

One row per vertical element and per beam candidate. Dimensions are given in
the analysis unit when the report carries a scale (user/label calibration or
a selected unit); the ``olcu_kaynagi`` column says which, and raw CAD units
are used otherwise. The file is UTF-8 with a BOM and ``;`` separators, and
numbers use a decimal comma except in English, so that spreadsheet programs
with a Turkish or European locale open it directly.
Nothing here verifies a member physically: classes stay candidates.
"""
from __future__ import annotations

import csv
import errno
import math
import os
import secrets
from pathlib import Path

from gui import dil

BASLIKLAR = {
    "tr": ("Tür", "Sınıf", "Etiket", "Kısa kenar", "Uzun kenar", "Uzunluk", "Birim", "Ölçü kaynağı",
           "Merkez X (ham)", "Merkez Y (ham)", "Katman", "Kaynak handle", "Gerekçe"),
    "en": ("Type", "Class", "Label", "Short side", "Long side", "Length", "Unit", "Dimension source",
           "Centre X (raw)", "Centre Y (raw)", "Layer", "Source handle", "Reason"),
    "de": ("Typ", "Klasse", "Beschriftung", "Kurze Seite", "Lange Seite", "Länge", "Einheit", "Maßquelle",
           "Mitte X (roh)", "Mitte Y (roh)", "Layer", "Quell-Handle", "Begründung"),
    "fr": ("Type", "Classe", "Étiquette", "Petit côté", "Grand côté", "Longueur", "Unité", "Source de la dimension",
           "Centre X (brut)", "Centre Y (brut)", "Calque", "Handle source", "Motif"),
    "it": ("Tipo", "Classe", "Etichetta", "Lato corto", "Lato lungo", "Lunghezza", "Unità", "Fonte della misura",
           "Centro X (grezzo)", "Centro Y (grezzo)", "Layer", "Handle sorgente", "Motivo"),
    "es": ("Tipo", "Clase", "Etiqueta", "Lado corto", "Lado largo", "Longitud", "Unidad", "Fuente de la dimensión",
           "Centro X (bruto)", "Centro Y (bruto)", "Capa", "Handle de origen", "Motivo"),
    "sv": ("Typ", "Klass", "Etikett", "Kort sida", "Lång sida", "Längd", "Enhet", "Måttkälla",
           "Centrum X (rå)", "Centrum Y (rå)", "Lager", "Källans handle", "Orsak"),
}
SUTUNLAR = ("tur", "sinif", "etiket", "kisa_kenar", "uzun_kenar", "uzunluk", "birim", "olcu_kaynagi",
            "merkez_x", "merkez_y", "katman", "kaynak_handle", "gerekce")


def _sayi(value):
    return isinstance(value, (int, float)) and math.isfinite(value)


def _yuvarla(value):
    return round(float(value), 2) if _sayi(value) else ""


def _olcek(report):
    value = getattr(report, "olcek_ham_birim_per_birim", None)
    return float(value) if _sayi(value) and value > 0 else None


def _olculer(item, report, anahtarlar):
    for field, kaynak in (("cizim_ici_olculer", "PROJE_OLCUSU"), ("fiziksel_olculer", "OLCEK_VARSAYIMI")):
        data = item.get(field)
        if isinstance(data, dict) and all(_sayi(data.get(k)) for k in anahtarlar):
            return [data[k] for k in anahtarlar], data.get("birim") or report.birim, kaynak
    raw = [item.get(k) for k in anahtarlar]
    if not all(_sayi(v) for v in raw):
        return [None] * len(anahtarlar), "", "OLCULEMEDI"
    scale = _olcek(report)
    if scale is not None:
        return [v / scale for v in raw], report.birim, "OLCEK_VARSAYIMI"
    return raw, "ham", "HAM_CAD_BIRIMI"


def eleman_satirlari(report) -> list[dict]:
    rows = []
    for item in list(report.dikey_elemanlar or ()):
        (kisa, uzun), birim, kaynak = _olculer(item, report, ("kisa_kenar", "uzun_kenar"))
        label = item.get("etiket_adayi") or {}
        semantic = item.get("kaynak_semantik_kaniti") or {}
        center = item.get("merkez") or (None, None)
        rows.append({
            "tur": "DUSEY", "sinif": item.get("sinif", ""),
            "etiket": label.get("metin") or semantic.get("etiket") or "",
            "kisa_kenar": _yuvarla(kisa), "uzun_kenar": _yuvarla(uzun), "uzunluk": "",
            "birim": birim, "olcu_kaynagi": kaynak,
            "merkez_x": _yuvarla(center[0]), "merkez_y": _yuvarla(center[1]),
            "katman": item.get("katman", ""), "kaynak_handle": item.get("kaynak_handle", ""),
            "gerekce": item.get("gerekce", ""),
        })
    scale = _olcek(report)
    for item in list(report.kiris_adaylari or ()):
        geometry = item.get("geometri") or []
        length = ""
        center = ("", "")
        if len(geometry) == 2 and all(len(p) >= 2 and _sayi(p[0]) and _sayi(p[1]) for p in geometry):
            (x0, y0), (x1, y1) = geometry[0][:2], geometry[1][:2]
            raw = math.hypot(x1 - x0, y1 - y0)
            length = _yuvarla(raw / scale if scale else raw)
            center = (_yuvarla((x0 + x1) / 2), _yuvarla((y0 + y1) / 2))
        evidence = item.get("kanitlar") or {}
        label = evidence.get("kaynak_etiket") or {}
        width = item.get("cizim_ici_olculer") or {}
        rows.append({
            "tur": "KIRIS", "sinif": item.get("guven", ""),
            "etiket": label.get("etiket") or label.get("metin") or "",
            "kisa_kenar": _yuvarla(width.get("sinirlar_arasi_mesafe")), "uzun_kenar": "", "uzunluk": length,
            "birim": report.birim if scale else "ham",
            "olcu_kaynagi": "OLCEK_VARSAYIMI" if scale else "HAM_CAD_BIRIMI",
            "merkez_x": center[0], "merkez_y": center[1],
            "katman": "", "kaynak_handle": item.get("kaynak_handle", ""),
            "gerekce": (evidence.get("geometri") or {}).get("gerekce", ""),
        })
    return rows


def _hucre(value, decimal_comma):
    """Numbers as the spreadsheet locale reads them: with ``;`` separators a
    Turkish or European Excel expects a decimal comma ("40,0"); "40.0" would
    not be read as a number there. English keeps the decimal point."""
    if isinstance(value, float) and decimal_comma:
        return repr(value).replace(".", ",")
    return value


def eleman_listesi_yaz(report, target) -> int:
    """Write the CSV; returns the number of element rows."""
    rows = eleman_satirlari(report)
    target = Path(target)
    decimal_comma = dil.DIL != "en"

    def yaz(stream):
        writer = csv.writer(stream, delimiter=";")
        writer.writerow(BASLIKLAR.get(dil.DIL, BASLIKLAR["en"]))
        for row in rows:
            writer.writerow([_hucre(row[name], decimal_comma) for name in SUTUNLAR])

    atomik_yaz(target, yaz, encoding="utf-8-sig", newline="")
    return len(rows)


_GECICI_BAYRAKLAR = (os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0)
                     | getattr(os, "O_NOINHERIT", 0) | getattr(os, "O_NOFOLLOW", 0))


def _gecici_ac(target: Path) -> tuple[int, Path]:
    """Create a new temporary file next to ``target``; the OS applies the umask.

    Opening with mode 0o666 gives a new file exactly the permissions a plain
    write would (0o666 minus the process umask) without reading the umask:
    reading it means setting it (os.umask), which for a moment changed it for
    every thread of the process (independent audit, 2026-12-13).
    """
    for _ in range(100):
        temporary = target.parent / f".{target.name}.{secrets.token_hex(6)}.tmp"
        try:
            return os.open(temporary, _GECICI_BAYRAKLAR, 0o666), temporary
        except FileExistsError:
            continue
    raise FileExistsError(errno.EEXIST, "no free temporary name", str(target.parent))


def atomik_yaz(target, yaz, **open_kwargs) -> None:
    """Write through a temporary file in the target's folder, then replace the target.

    A failed write (disk full, no permission) leaves neither a partial target
    nor the temporary file; an existing target stays as it was and keeps its
    permission bits; a new target gets what a plain write would give. Not a
    power-loss guarantee (no fsync), and a killed process can leave the
    hidden ``.<name>.<random>.tmp`` file behind.
    """
    target = Path(target)
    fd, temporary = _gecici_ac(target)
    try:
        with os.fdopen(fd, "w", **open_kwargs) as stream:
            yaz(stream)
        try:
            os.chmod(temporary, target.stat().st_mode & 0o777)
        except FileNotFoundError:
            pass                                # new target: the umask already applied
        os.replace(temporary, target)
    except BaseException:
        temporary.unlink(missing_ok=True)
        raise
