"""TrueType fonts for text measurement, read on demand (2026-12-13).

ezdxf measures TEXT/MTEXT extents with the drawing's TrueType fonts. Its
font manager opens each font with fontTools' default reading, which copies
the whole file into memory and decompiles every glyph record (one sheet:
10 system fonts, 158 000 glyph objects, about 200 MB kept for the life of
the process). fontTools' ``lazy=True`` reads the same tables, and decodes a
glyph only when it is drawn: the glyph data, and so every measured extent,
is the same (real sheets G02 and P073: report bytes identical; peak memory
68 and 94 MB lower). The font file stays open for reading.

Font measurement is not thread-safe in ezdxf either way; SCA measures text
in one thread at a time (the GUI never runs a load and an analysis together).
"""
from __future__ import annotations

_ISARET = "_sca_tembel"


def tembel_yazitipi_yukle() -> bool:
    """Make ezdxf's font manager open TrueType fonts with ``lazy=True``. Idempotent.

    Returns ``False`` (and changes nothing) when ezdxf's font manager does not
    have the expected shape, so another ezdxf version keeps its own reading.
    """
    try:
        from ezdxf.fonts import font_manager
        from fontTools.ttLib import TTFont
    except ImportError:
        return False
    current = getattr(font_manager, "TTFont", None)
    if getattr(current, _ISARET, False):
        return True
    if current is not TTFont or not hasattr(font_manager.FontManager, "get_ttf_font"):
        return False

    def tembel_ttfont(*args, **kwargs):
        kwargs.setdefault("lazy", True)
        return TTFont(*args, **kwargs)

    setattr(tembel_ttfont, _ISARET, True)
    font_manager.TTFont = tembel_ttfont
    return True
