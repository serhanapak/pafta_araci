"""Cached glyph paths give the same text envelope as ezdxf itself."""
import ezdxf
from ezdxf.addons import text2path
from ezdxf.enums import TextEntityAlignment

import pafta.kiris as kiris


def _ezdxf_zarfi(entity, monkeypatch):
    with monkeypatch.context() as m:
        m.setattr(kiris, "_text_yolu_wcs", text2path.make_path_from_entity)
        return kiris._text_kontrol_zarfi_wcs(entity)


def test_repeated_strings_at_different_placements_match_ezdxf(monkeypatch):
    kiris._YEREL_METIN_YOLLARI.clear()
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    texts = []
    for i, (rot, align, width) in enumerate([
        (0, TextEntityAlignment.LEFT, 1.0), (90, TextEntityAlignment.MIDDLE_CENTER, 0.8),
        (33, TextEntityAlignment.BOTTOM_RIGHT, 1.2), (0, TextEntityAlignment.LEFT, 1.0),
    ]):
        t = msp.add_text("KZ01 (25/60)", height=12.5, rotation=rot, dxfattribs={"width": width})
        t.set_placement((100 * i, -40 * i), align=align)
        texts.append(t)
    fit = msp.add_text("KZ01 (25/60)", height=12.5)
    fit.set_placement((0, 500), (300, 520), align=TextEntityAlignment.FIT)
    texts.append(fit)
    mirrored = msp.add_text("KZ01 (25/60)", height=12.5, dxfattribs={"text_generation_flag": 2})
    texts.append(mirrored)
    for t in texts:
        assert kiris._text_kontrol_zarfi_wcs(t) == _ezdxf_zarfi(t, monkeypatch)
    # Same string, font, height and alignment share one unplaced path.
    assert len(kiris._YEREL_METIN_YOLLARI) < len(texts)


def test_cached_path_is_not_moved_by_placement():
    kiris._YEREL_METIN_YOLLARI.clear()
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    a = msp.add_text("SB21 70/30", height=10, dxfattribs={"insert": (0, 0)})
    b = msp.add_text("SB21 70/30", height=10, dxfattribs={"insert": (1000, 0)})
    first = kiris._text_kontrol_zarfi_wcs(a)
    kiris._text_kontrol_zarfi_wcs(b)
    assert kiris._text_kontrol_zarfi_wcs(a) == first
    assert first["aabb_wcs"][0] < 100


def test_cache_memory_is_bounded_by_path_size(monkeypatch):
    """A very long string is measured but not kept; the total kept is bounded."""
    kiris._YEREL_METIN_YOLLARI.clear()
    monkeypatch.setattr(kiris, "_yerel_metin_komut", 0)
    monkeypatch.setattr(kiris, "_YEREL_METIN_TEK_YOL_SINIRI", 500)
    monkeypatch.setattr(kiris, "_YEREL_METIN_KOMUT_BUTCESI", 2_000)
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    long_text = msp.add_text("K" * 400, height=10)
    assert kiris._text_kontrol_zarfi_wcs(long_text) == _ezdxf_zarfi(long_text, monkeypatch)
    assert not kiris._YEREL_METIN_YOLLARI
    for i in range(60):
        t = msp.add_text(f"K{i:03d} 30/60", height=10)
        assert kiris._text_kontrol_zarfi_wcs(t) == _ezdxf_zarfi(t, monkeypatch)
        assert kiris._yerel_metin_komut <= 2_000
    assert kiris._yerel_metin_komut == sum(len(v) for v in kiris._YEREL_METIN_YOLLARI.values())
