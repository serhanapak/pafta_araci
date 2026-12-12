"""Valid small scale against invalid transformation: one rule, boundary values (docs section 85.1)."""
import math
import random

import ezdxf
import pytest
from ezdxf.math import Matrix44

from pafta import donusum as d

KUTU = (0.0, 0.0, 100.0, 50.0)


def _m(sx, sy=None, tx=0.0, ty=0.0, aci=0.0):
    return Matrix44.chain(Matrix44.scale(sx, sx if sy is None else sy, 1), Matrix44.z_rotate(math.radians(aci)),
                          Matrix44.translate(tx, ty, 0))


@pytest.mark.parametrize("olcek", [1e-300, 1e-100, 1e-12, 1e-8, 1e-6, 1e-3, 1.0, 1e6, 1e100])
def test_orijinde_her_sonlu_olcek_gecerli(olcek):
    """At the origin nothing is lost: the image is as precise as the source."""
    assert d.donusum_durumu(_m(olcek), KUTU) == d.GECERLI
    assert d.donusum_durumu(_m(-olcek, olcek), KUTU) == d.GECERLI


@pytest.mark.parametrize("m, beklenen", [
    (_m(0.0), d.TEKIL), (_m(1.0, 0.0), d.TEKIL),
    (Matrix44([1, 2, 0, 0, 2, 4, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]), d.TEKIL),            # both axes on one line
    (Matrix44([1, 2, 0, 0, 2, 4 + 1e-13, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]), d.TEKIL),    # ... within the precision kept
    (Matrix44([1, 2, 0, 0, 2, 4.001, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]), d.GECERLI),
    (_m(1e-200, 1e-200), d.GECERLI),                 # the area factor underflows, the shape does not
    (_m(math.inf), d.SONLU_DEGIL), (_m(math.nan), d.SONLU_DEGIL), (_m(1.0, tx=math.inf), d.SONLU_DEGIL),
    (_m(1e200), d.GECERLI), (_m(1e307, 1e307), d.GECERLI),
])
def test_tekil_ve_sonlu_olmayan(m, beklenen):
    assert d.donusum_durumu(m, None) == beklenen


def test_esik_konuma_baglidir_olcege_degil():
    """The same factor is fine near the origin and useless far away; the boundary is 2**12 ulp."""
    for uzaklik in (1e3, 1e7, 1e12):
        esik = math.ldexp(math.ulp(uzaklik), d.COZUNURLUK_BIT)
        kutu = (0.0, 0.0, 1.0, 0.0)                       # content: a unit segment along X
        assert d.donusum_durumu(_m(esik * 4, tx=uzaklik), kutu) == d.GECERLI
        assert d.donusum_durumu(_m(esik / 4, tx=uzaklik), kutu) == d.COZUNURLUK_ALTI
    # 1e-8 with content of 7e8 units is a 7-unit line anywhere reasonable
    assert d.donusum_durumu(_m(1e-8, tx=5e5, ty=4e6), (0, 0, 7e8, 0)) == d.GECERLI
    # 1e-3 (far above the old 1e-6) destroys a 1e-6-unit detail at 1e9
    assert d.donusum_durumu(_m(1e-3, tx=1e9), (0, 0, 1e-6, 0)) == d.COZUNURLUK_ALTI


def test_yalniz_icerigin_uzandigi_yon_aranir():
    yatay = (0.0, 0.0, 100.0, 0.0)                        # a horizontal line has no Y extent to lose
    assert d.donusum_durumu(_m(1.0, 1e-30, tx=1e6), yatay) == d.GECERLI
    assert d.donusum_durumu(_m(1.0, 1e-30, tx=1e6), KUTU) == d.COZUNURLUK_ALTI
    assert d.donusum_durumu(_m(1.0, 1e-30, tx=1e6), (5.0, 5.0, 5.0, 5.0)) == d.GECERLI   # a point


def test_cozunurluk_alti_gercekten_sekli_bozar_gecerli_korur():
    """What the class claims is checked against the arithmetic itself: transform two corners and
    measure how much of their distance survives."""
    rng = random.Random(851)
    for _ in range(4000):
        s = 10 ** rng.uniform(-18, 3)
        m = _m(s, tx=10 ** rng.uniform(0, 12) * rng.choice([1, -1]), ty=rng.uniform(-1e6, 1e6), aci=rng.uniform(0, 360))
        w = 10 ** rng.uniform(-3, 4)
        durum = d.donusum_durumu(m, (0.0, 0.0, w, 0.0))
        a, b = m.transform((0, 0, 0)), m.transform((w, 0, 0))
        hata = abs(math.hypot(b.x - a.x, b.y - a.y) - w * s) / (w * s)
        buyukluk = max(abs(a.x), abs(a.y), abs(b.x), abs(b.y))
        if durum == d.GECERLI:
            assert hata < 2 ** -(d.COZUNURLUK_BIT - 3)
        else:
            # rejected only where rounding CAN take that much of the length (the realised
            # error of one sample may be smaller by chance)
            assert durum == d.COZUNURLUK_ALTI and math.ulp(buyukluk) / (w * s) >= 2 ** -(d.COZUNURLUK_BIT + 1)


def test_zincir_carpimiyla_degerlendirilir():
    """1e-8 then 1e8, forty alternating halves and doubles: judged by the product."""
    m = _m(1e-8) @ _m(1e8, tx=1e5)
    assert d.donusum_durumu(m, KUTU) == d.GECERLI
    zincir = Matrix44()
    for i in range(40):
        zincir = _m(0.5 if i % 2 else 2.0, aci=7.0 * i, tx=13.0) @ zincir
    assert d.donusum_durumu(zincir, KUTU) == d.GECERLI
    kucuk = Matrix44()
    for _ in range(6):
        kucuk = _m(1e-3, tx=1.0) @ kucuk                   # 1e-18 overall, placed near 1
    assert d.donusum_durumu(kucuk, KUTU) == d.COZUNURLUK_ALTI
    assert d.donusum_durumu(kucuk, (0, 0, 1e20, 1e20)) == d.GECERLI


def test_blok_icerik_kutusu_ve_referans():
    doc = ezdxf.new()
    b = doc.blocks.new("B")
    b.add_line((0, 0), (7e8, 0))
    b.add_circle((0, 10), 5)
    assert d.blok_icerik_kutusu(b) == (-5.0, 0.0, 7e8, 15.0)
    assert d.blok_icerik_kutusu(doc.blocks.new("BOS")) is None
    msp = doc.modelspace()
    assert d.referans_gecerli(msp.add_blockref("B", (0, 0), dxfattribs={"xscale": 1e-8, "yscale": 1e-8}))
    assert d.referans_gecerli(msp.add_blockref("BOS", (0, 0), dxfattribs={"xscale": 1e-30, "yscale": 1e-30}))
    sifir = msp.add_blockref("B", (0, 0))
    sifir.dxf.__dict__["xscale"] = 0.0
    assert d.referans_durumu(sifir) == d.TEKIL
    ust = Matrix44.scale(1e8, 1e8, 1)
    ic = msp.add_blockref("B", (3, 3), dxfattribs={"xscale": 1e-8, "yscale": 1e-8})
    assert d.referans_gecerli(ic, ust)


def test_dar_ama_gecerli_olcekte_hayalet_kolon_olusmaz():
    """1e-7 x 1 squeezes a 100x100 hatch into a 1e-5 wide sliver: a valid transformation
    (so no "zero scale" finding), and still not a column."""
    from pafta.kolon import kolonlari_isle
    from testler.test_kolon_insert_hatch import Ayar

    doc = ezdxf.new()
    h = doc.blocks.new("B").add_hatch(dxfattribs={"layer": "KOLON"})
    h.paths.add_polyline_path([(0, 0), (100, 0), (100, 100), (0, 100)], is_closed=True)
    ins = doc.modelspace().add_blockref("B", (1000, 0), dxfattribs={"layer": "KOLON"})
    ins.dxf.xscale = 1e-7
    sonuc = kolonlari_isle(doc, doc.modelspace(), ["KOLON"], Ayar.olustur("mm"), duzelt=False)
    assert sonuc.kolonlar == [] and sonuc.sifir_olcek_sayisi == 0


def test_kaynakta_gurultu_duzeyindeki_yayilim_yon_sayilmaz():
    """Found on a real sheet (2026-12-11): content on one line with a 5e-14 spread across it."""
    from ezdxf.math import Matrix44
    from pafta.donusum import COZUNURLUK_ALTI, GECERLI, donusum_durumu

    kutu = (0.062343145750824114, 0.062343145750414886, 0.21234314575064783, 0.062343145750464846)
    m = Matrix44.scale(-1, 1, 1) @ Matrix44.z_rotate(math.pi) @ Matrix44.translate(1789.423, 634.742, 0)
    assert donusum_durumu(m, kutu) == GECERLI
    # A direction the content itself resolves still has to survive: an anisotropic squeeze is refused...
    assert donusum_durumu(Matrix44.scale(1, 1e-12, 1) @ Matrix44.translate(1e9, 0, 0), (0.0, 0.0, 0.2, 0.1)) == COZUNURLUK_ALTI
    # ...but content thinner than 2^-12 of its own size is a line there: the identity placement is
    # valid. (This line read COZUNURLUK_ALTI until the 2026-12-11 audit showed it to be a false
    # exclusion: the same entity drawn in model space is read.)
    assert donusum_durumu(Matrix44.translate(1e9, 0, 0), (0.0, 0.0, 0.2, 1e-9)) == GECERLI
    # and the long direction of the noisy content is still judged
    assert donusum_durumu(Matrix44.scale(1e-14, 1e-14, 1) @ Matrix44.translate(1789.0, 0, 0), kutu) == COZUNURLUK_ALTI


def test_ince_icerik_buyuk_koordinatta_gecerli_kalir():
    """Audit 2026-12-11: a nearly vertical line (1e-7 wide, 500 long), identity placement at a
    national-grid coordinate. The reference is valid; a proportionate tiny scale far away is not."""
    from ezdxf.math import Matrix44
    from pafta.donusum import COZUNURLUK_ALTI, GECERLI, donusum_durumu

    kutu = (100.0, 0.0, 100.0000001, 500.0)
    assert donusum_durumu(Matrix44.translate(4e5, 4e6, 0), kutu) == GECERLI
    assert donusum_durumu(Matrix44.translate(1e5, 0, 0), (0.0, 0.0, 1e-9, 1.0)) == GECERLI
    # unchanged: content with real width in both directions that a 1e-7 scale crushes at 4e8
    kutu = (-796.66, -718.04, 766.64, 2019.47)
    assert donusum_durumu(Matrix44.scale(1e-7, 1e-7, 1e-7) @ Matrix44.translate(4e8, 3e8, 0), kutu) == COZUNURLUK_ALTI


def test_yazi_yuksekligi_icerik_kutusuna_girer():
    """Audit 2026-12-11: asking a TEXT for "char_height" raised and the height was dropped, so a
    text-only block had a point box and escaped the resolution rule."""
    import ezdxf
    from pafta.donusum import blok_icerik_kutusu
    doc = ezdxf.new()
    b = doc.blocks.new("T")
    b.add_text("S1", dxfattribs={"insert": (0, 0), "height": 5})
    m = doc.blocks.new("M")
    m.add_mtext("S2", dxfattribs={"insert": (0, 0), "char_height": 7})
    a = doc.blocks.new("A")
    a.add_attdef("AD", (0, 0), dxfattribs={"height": 3})
    assert blok_icerik_kutusu(b) == (0.0, 0.0, 5.0, 5.0)
    assert blok_icerik_kutusu(m) == (0.0, 0.0, 7.0, 7.0)
    assert blok_icerik_kutusu(a) == (0.0, 0.0, 3.0, 3.0)


def test_icerik_kutusu_degisen_tanimda_yeniden_okunur():
    import ezdxf
    from pafta.donusum import blok_icerik_kutusu
    doc = ezdxf.new()
    b = doc.blocks.new("B")
    b.add_line((0, 0), (1, 0))
    assert blok_icerik_kutusu(b) == (0.0, 0.0, 1.0, 0.0)
    b.add_line((0, 0), (100, 100))
    assert blok_icerik_kutusu(b) == (0.0, 0.0, 100.0, 100.0)
