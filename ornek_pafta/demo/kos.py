"""Run the engine on the demo plans and compare with gt.json (one line each)."""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from pafta.kat import KatPaftasi  # noqa: E402

KLASOR = Path(__file__).resolve().parent


def kos(kod, satir, yonetmelik=None):
    with tempfile.TemporaryDirectory() as tmp:
        try:
            with KatPaftasi(str(KLASOR / satir["dosya"]), kapsam_onayli=True, yonetmelik=yonetmelik) as p:
                r = p.temizle(str(Path(tmp) / "o.dxf"))
        except Exception as exc:  # noqa: BLE001 - a stop is a result here
            return {"durum": type(exc).__name__, "mesaj": str(exc)[:160]}
    sinif = r.dikey_sinif_sayilari or {}
    return {"durum": "TAMAM", "birim": r.birim_secim_kaynagi, "kolon": sinif.get("KOLON", 0),
            "perde": sinif.get("PERDE", 0) + sinif.get("PERDE_ADAYI", 0),
            "belirsiz_dikey": sinif.get("BELIRSIZ", 0), "kiris_guvenilir": r.guvenilir_kiris_sayisi,
            "kiris_belirsiz": r.belirsiz_kiris_sayisi, "siniflar": sinif}


def main():
    gt = json.loads((KLASOR / "gt.json").read_text(encoding="utf-8"))
    sonuc = {}
    for kod, satir in gt.items():
        yonetmelik = "TBDY2018" if kod == "TR" else "EN1998-1"
        sonuc[kod] = kos(kod, satir, yonetmelik)
        print(kod, "GT", {k: satir[k] for k in ("kolon", "perde", "kiris")}, "->", sonuc[kod])
    return sonuc


if __name__ == "__main__":
    main()
