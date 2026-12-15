"""Packaged check: the sample plans shipped with the program give their documented result.

``SCA.exe --ornek-testi <demo folder> <result folder>`` analyses the four generated
demo plans (``ornek_pafta/demo``; copied to ``demo`` next to the program) with the
bundled engine, as a tester opening them would (whole drawing as one plan, automatic
unit; TBDY 2018 for TR, EN 1998-1 for the others), checks the counts the guides
promise (18 columns, 2 wall candidates, 31 reliable beams, nothing uncertain), that
each source is unchanged (SHA-256) and that each output DXF opens, and writes
``ornek.json``. Exit code 0 only if every plan matches. No real drawing is involved.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

# The documented result (README, guides; ornek_pafta/demo/gt.json, checked by a test).
BEKLENEN = {"kolon": 18, "perde": 2, "kiris": 31}
PAFTALAR = {"TR": "TBDY2018", "IT": "EN1998-1", "ES": "EN1998-1", "SV": "EN1998-1"}


def _sha(yol: Path) -> str:
    return hashlib.sha256(yol.read_bytes()).hexdigest()


def _tek_pafta(kod: str, yonetmelik: str, demo: Path, cikis: Path) -> dict:
    import ezdxf

    from pafta.kat import KatPaftasi

    kaynak = demo / f"demo_{kod}.dxf"
    sonuc: dict = {"dosya": kaynak.name, "yonetmelik": yonetmelik}
    if not kaynak.is_file():
        return {**sonuc, "durum": "DOSYA_YOK"}
    once = _sha(kaynak)
    hedef = cikis / f"demo_{kod}_sca.dxf"
    try:
        with KatPaftasi(str(kaynak), kapsam_onayli=True, yonetmelik=yonetmelik) as pafta:
            rapor = pafta.temizle(str(hedef))
    except Exception as exc:  # noqa: BLE001 - reported as the result of this plan
        return {**sonuc, "durum": "HATA", "hata": type(exc).__name__, "kaynak_degismedi": _sha(kaynak) == once}
    sinif = rapor.dikey_sinif_sayilari or {}
    olculen = {
        "kolon": sinif.get("KOLON", 0),
        "perde": sinif.get("PERDE", 0) + sinif.get("PERDE_ADAYI", 0),
        "kiris": rapor.guvenilir_kiris_sayisi,
        "belirsiz_dikey": sinif.get("BELIRSIZ", 0),
        "belirsiz_kiris": rapor.belirsiz_kiris_sayisi,
        "birim": rapor.birim_secim_kaynagi,
    }
    try:
        ezdxf.readfile(str(hedef))
        cikti_acildi = True
    except Exception:  # noqa: BLE001 - an unreadable output fails the check
        cikti_acildi = False
    gecti = (all(olculen[k] == v for k, v in BEKLENEN.items()) and olculen["belirsiz_dikey"] == 0
             and olculen["belirsiz_kiris"] == 0 and olculen["birim"] == "OTOMATIK_GEOMETRI")
    degismedi = _sha(kaynak) == once
    return {**sonuc, **olculen, "cikti_acildi": cikti_acildi, "kaynak_degismedi": degismedi,
            "durum": "GECTI" if gecti and cikti_acildi and degismedi else "KALDI"}


def kontrol(demo_dizini: str, cikis_dizini: str) -> int:
    demo, cikis = Path(demo_dizini), Path(cikis_dizini)
    cikis.mkdir(parents=True, exist_ok=True)
    paftalar = {kod: _tek_pafta(kod, yonetmelik, demo, cikis) for kod, yonetmelik in PAFTALAR.items()}
    gecti = all(p["durum"] == "GECTI" for p in paftalar.values())
    kanit = {"status": "passed" if gecti else "failed", "beklenen": BEKLENEN, "paftalar": paftalar}
    (cikis / "ornek.json").write_text(json.dumps(kanit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for kod, p in paftalar.items():
        print(kod, p["durum"], {k: p.get(k) for k in ("kolon", "perde", "kiris")})
    return 0 if gecti else 1
