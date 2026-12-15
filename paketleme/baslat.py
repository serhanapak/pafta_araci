"""Entry point of the packaged desktop program (PyInstaller).

``--duman-testi DIZIN`` draws a small synthetic plan into DIZIN, analyses it
with the bundled engine, prints the counts and exits (0 = expected result).
CI runs it on the built package; no real drawing is involved.
"""
import sys


def _duman_testi(dizin: str) -> int:
    from pathlib import Path

    import ezdxf

    from pafta.kat import KatPaftasi

    yol = Path(dizin) / "duman.dxf"
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 5
    msp = doc.modelspace()
    for i in range(4):
        for j in range(3):
            x, y = i * 500, j * 400
            msp.add_lwpolyline([(x, y), (x + 30, y), (x + 30, y + 60), (x, y + 60)],
                               close=True, dxfattribs={"layer": "KOLON"})
    doc.saveas(yol)
    with KatPaftasi(yol, kapsam_onayli=True) as pafta:
        rapor = pafta.temizle(Path(dizin) / "duman_cikis.dxf")
    print(f"kolon={rapor.kolon_sayisi}")
    return 0 if rapor.kolon_sayisi == 12 else 1


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--dwg-duman-testi":
        from paketleme.dwg_duman_testi import kontrol
        sys.exit(kontrol(*sys.argv[2:]))
    if len(sys.argv) == 5 and sys.argv[1] == "--yardimci-surec-testi":
        from paketleme.yardimci_surec_duman_testi import kontrol
        sys.exit(kontrol(*sys.argv[2:]))
    if len(sys.argv) == 4 and sys.argv[1] == "--ornek-testi":
        from paketleme.ornek_duman_testi import kontrol
        sys.exit(kontrol(*sys.argv[2:]))
    if len(sys.argv) == 3 and sys.argv[1] == "--marka-testi":
        from paketleme.marka_duman_testi import kontrol
        sys.exit(kontrol(sys.argv[2]))
    if len(sys.argv) > 1 and sys.argv[1] == "--onfiltre":
        # Internal filter worker: no GUI import or windowed stdout dependency.
        from pafta.dxf_onfiltre import paket_onfiltre_gorevi
        try:
            kod = paket_onfiltre_gorevi(sys.argv[2:])
        except Exception:
            kod = 1  # parent safely falls back; never show a child error dialog
        sys.exit(kod)
    if len(sys.argv) == 3 and sys.argv[1] == "--duman-testi":
        sys.exit(_duman_testi(sys.argv[2]))
    from gui.baslat import main

    sys.exit(main())
