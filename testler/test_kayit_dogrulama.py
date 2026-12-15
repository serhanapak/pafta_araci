"""Structural verification of the written output DXF (2026-12-15 experiment)."""
import ezdxf
import pytest

from pafta import duzelt
from pafta.duzelt import guvenli_kaydet


def _belge(surum="R2010"):
    d = ezdxf.new(surum)
    m = d.modelspace()
    for i in range(20):
        m.add_line((i, 0), (i, 1))
    m.add_polyline2d([(0, 0), (1, 1), (2, 0)])
    m.add_lwpolyline([(0, 0), (3, 3)])
    blk = d.blocks.new("B")
    blk.add_attdef("T", (0, 0))
    ins = m.add_blockref("B", (5, 5))
    ins.add_auto_attribs({"T": "Çğış"})
    d.paperspace().add_circle((0, 0), 1)
    return d


@pytest.mark.parametrize("surum", ["R2000", "R2010", "R2018"])
def test_a_complete_file_passes_and_replaces_the_target(tmp_path, surum):
    hedef = tmp_path / "o.dxf"
    assert guvenli_kaydet(_belge(surum), hedef) == hedef.resolve()
    assert len(ezdxf.readfile(hedef).modelspace()) == len(_belge(surum).modelspace())


def _bozuk_kaydet(monkeypatch, bozucu):
    gercek = ezdxf.document.Drawing.saveas

    def saveas(self, yol, *a, **k):
        gercek(self, yol, *a, **k)
        with open(yol, encoding="utf-8") as f:
            metin = f.read()
        with open(yol, "w", encoding="utf-8") as f:
            f.write(bozucu(metin))

    monkeypatch.setattr(ezdxf.document.Drawing, "saveas", saveas)


@pytest.mark.parametrize("bozucu", [
    lambda t: t[: len(t) // 2],                                   # truncated mid-file
    lambda t: t[: t.rindex("EOF")],                               # no EOF
    lambda t: t.replace("  0\nLINE\n", "  0\nXLINE_YOK\n", 1).replace("ENTITIES", "ENTITIES", 1)
              .replace("  0\nENDSEC\n  0\nSECTION\n  2\nOBJECTS", "  0\nSECTION\n  2\nOBJECTS", 1),  # unbalanced
    lambda t: t.replace(" 10\n", " 10\nnot-a-number\n 20\n", 1),   # malformed typed value
    lambda t: t.replace("  0\nLINE\n", "  0\nLINE\n  8\n0\n  0\nLINE\n", 1),  # an extra entity
])
def test_a_damaged_file_never_replaces_the_target(tmp_path, monkeypatch, bozucu):
    hedef = tmp_path / "o.dxf"
    hedef.write_text("ESKI")
    _bozuk_kaydet(monkeypatch, bozucu)
    with pytest.raises(Exception):
        guvenli_kaydet(_belge(), hedef)
    assert hedef.read_text() == "ESKI"
    assert not list(tmp_path.glob(".tmp_pafta_*"))


def test_the_count_ignores_vertex_attrib_and_seqend():
    d = _belge()
    assert duzelt._beklenen_varlik_sayisi(d) == len(d.modelspace()) + len(d.paperspace())
