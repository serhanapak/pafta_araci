"""Run the design-code check engine on an SCA report JSON (read-only; the analysis is not changed).

    python -m tools.yonetmelik_kontrol rapor.json --profil TR-TBDY2018 \
        [--girdi suneklik_sinifi=YUKSEK] [--girdi birincil_deprem_elemani=true] [--json sonuc.json]
    python -m tools.yonetmelik_kontrol --profiller        # list profiles, checks and their sources

Outcomes: UYGUN, UYGUN_DEGIL, YETERSIZ_VERI, UYGULANAMAZ, DESTEKLENMIYOR
(pafta/yonetmelik_motoru.py). Every outcome is a geometric pre-screen with its
clause; SCA does not decide code compliance.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

from pafta.yonetmelik_motoru import BILINEN_GIRDILER, degerlendir  # noqa: E402
from pafta.yonetmelik_profilleri import PROFILLER, profil_al  # noqa: E402


def _deger(metin: str):
    k = metin.strip()
    if k.lower() in ("true", "evet", "ja", "yes"):
        return True
    if k.lower() in ("false", "hayir", "hayır", "nej", "no"):
        return False
    try:
        return float(k)
    except ValueError:
        return k


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("rapor", type=Path, nargs="?")
    ap.add_argument("--profil", default="TR-TBDY2018", help=", ".join(PROFILLER))
    ap.add_argument("--girdi", action="append", default=[], help="name=value; known: " + ", ".join(BILINEN_GIRDILER))
    ap.add_argument("--json", type=Path, help="new file for the full result (never overwritten)")
    ap.add_argument("--profiller", action="store_true")
    a = ap.parse_args(argv)
    if a.profiller:
        for p in PROFILLER.values():
            print(f"{p.kod}: {p.ad}{' (deneysel)' if p.deneysel else ''}")
            for k in p.kontroller:
                print(f"  {k.kod}: {k.kaynak.atif()} [{k.kaynak.kanit}] eşik {k.esik:g}"
                      f"{' etkin' if k.etkin else ' ETKİN DEĞİL'}; girdiler: {', '.join(k.gerekli_girdiler) or '-'}")
            for d in p.desteklenmeyen:
                print(f"  desteklenmiyor: {d.konu} — {d.neden}")
        return
    if a.rapor is None:
        ap.error("report JSON required")
    girdiler = {}
    for g in a.girdi:
        if "=" not in g:
            ap.error(f"--girdi name=value expected: {g!r}")
        ad, deger = g.split("=", 1)
        girdiler[ad.strip()] = _deger(deger)
    sonuc = degerlendir(profil_al(a.profil), json.loads(a.rapor.read_text(encoding="utf-8")), girdiler)
    print(f"{sonuc['profil_adi']}: " + ", ".join(f"{k} {v}" for k, v in sonuc["ozet"].items()))
    print(sonuc["aciklama"])
    if a.json:
        with open(a.json, "x", encoding="utf-8") as f:
            json.dump(sonuc, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
