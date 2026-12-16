"""Label-derived scale suggestion: shapes of real sheets, rebuilt minimally.

The private benchmark (128 real sheets) is the evidence; these tests pin the
behaviour that benchmark exposed: a 1/50 sheet drawn in paper metres with an
inch header, columns on an unrecognised layer, and beam labels next to
columns that must not pull the scale off.
"""
import ezdxf
import math
import pytest
from ezdxf.math import Matrix44

from pafta.birim import BirimBelirsizHatasi
from pafta.etiket_olcek import etiket_olcek_onerisi, kalibrasyon_referanslari
from pafta.kalibrasyon import kalibrasyon_hesapla
from pafta.kat import KatPaftasi

OLCEK = 5000.0  # 1/50 drawn in paper metres: 1 unit = 5000 cm


@pytest.mark.parametrize("tur", ["pline", "hatch", "line"])
@pytest.mark.parametrize("aci", [0, 30, 90])
def test_etiket_olcegi_ve_kalibrasyon_dondurmeden_etkilenmez(tur, aci):
    doc = ezdxf.new()
    doc.header["$INSUNITS"] = 1
    msp = doc.modelspace()
    for i in range(6):
        x, w, h = i * 500 / OLCEK, 30 / OLCEK, 70 / OLCEK
        pts = [(x, 0), (x + w, 0), (x + w, h), (x, h)]
        if tur == "pline":
            msp.add_lwpolyline(pts, close=True, dxfattribs={"layer": "COLUMN"})
        elif tur == "hatch":
            msp.add_hatch(dxfattribs={"layer": "COLUMN"}).paths.add_polyline_path(pts, is_closed=True)
        else:
            for a, b in zip(pts, pts[1:] + pts[:1]):
                msp.add_line(a, b, dxfattribs={"layer": "COLUMN"})
        msp.add_text(f"S{i + 1} (30/70)", dxfattribs={"insert": (x + w * 1.5, h / 2)})
    for e in msp:
        e.transform(Matrix44.z_rotate(math.radians(aci)))
    oneri = etiket_olcek_onerisi(doc)
    assert oneri.durum == "ONERI"
    assert oneri.cm_per_birim == OLCEK
    assert oneri.eslesme_adedi == 6
    refs = kalibrasyon_referanslari(oneri)
    kal = kalibrasyon_hesapla(refs, "cm")
    assert kal.durum == "COKLU_REFERANS_TUTARLI"
    assert kal.olcek_modeli.ham_birim_per_birim == pytest.approx(1 / OLCEK, rel=1e-3)
    assert not kal.fiziksel_dogrulama_beyanli
    from pafta.birim import birim_tahmin
    assert birim_tahmin(doc, ["COLUMN"]).birim is None


def test_dikdortgen_olmayan_kutusu_etikete_uysa_da_olcek_kaniti_degil():
    doc = ezdxf.new()
    msp = doc.modelspace()
    for i in range(6):
        x = i * 500 / OLCEK
        # The surrounding box is 30/70; the section is a trapezoid.
        pts = [(x, 0), (x + 30 / OLCEK, 0),
               (x + 20 / OLCEK, 70 / OLCEK), (x, 70 / OLCEK)]
        msp.add_lwpolyline(pts, close=True)
        msp.add_text("S1 (30/70)", dxfattribs={"insert": (x, 35 / OLCEK)})
    assert etiket_olcek_onerisi(doc).durum == "YETERSIZ"


def _pafta(path, kolon_katmani="TER", n=8, kiris_etiketi=True, hatch=True):
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 1  # imperial template header, as in the real sheets
    doc.layers.add(kolon_katmani)
    msp = doc.modelspace()
    for i in range(n):
        x, y = i * 500 / OLCEK, (i % 3) * 400 / OLCEK
        w, h = 30 / OLCEK, 70 / OLCEK
        pts = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
        if hatch:
            msp.add_hatch(dxfattribs={"layer": kolon_katmani}).paths.add_polyline_path(pts, is_closed=True)
        else:
            msp.add_lwpolyline(pts, close=True, dxfattribs={"layer": kolon_katmani})
        msp.add_text(f"SB{i:02d} 30/70", height=0.002,
                     dxfattribs={"layer": "YAZI", "insert": (x + w * 1.5, y + h / 2)})
        if kiris_etiketi:
            # Beam label 25/60: same aspect as 30/70 within 3 %, wrong scale 4166-4285.
            msp.add_text("KB01 (25/60)", height=0.002,
                         dxfattribs={"layer": "YAZI", "insert": (x + w / 2, y - h * 0.3)})
    doc.saveas(path)


def test_paper_metre_sheet_suggests_1_50_and_layer(tmp_path):
    src = tmp_path / "s.dxf"
    _pafta(src)
    oneri = etiket_olcek_onerisi(ezdxf.readfile(src))
    assert oneri.durum == "ONERI"
    assert oneri.cm_per_birim == OLCEK
    assert oneri.kolon_katmani == "TER"
    assert oneri.olcek_metni == "1/50 (çizim birimi m)"
    kal = kalibrasyon_hesapla(kalibrasyon_referanslari(oneri), "cm")
    assert kal.durum == "COKLU_REFERANS_TUTARLI"
    assert kal.olcek_modeli.ham_birim_per_birim == pytest.approx(1 / OLCEK, rel=1e-3)  # midpoint of +/-0.5 cm intervals
    assert not kal.fiziksel_dogrulama_beyanli


def test_too_few_labelled_columns_gives_no_suggestion(tmp_path):
    src = tmp_path / "s.dxf"
    _pafta(src, n=4)
    oneri = etiket_olcek_onerisi(ezdxf.readfile(src))
    assert oneri.durum == "YETERSIZ" and oneri.cm_per_birim is None
    with pytest.raises(ValueError):
        kalibrasyon_referanslari(oneri)


def test_unit_stop_carries_suggestion_and_accepting_it_analyses(tmp_path):
    src = tmp_path / "s.dxf"
    _pafta(src, kolon_katmani="PENC3", hatch=False)
    with pytest.raises(BirimBelirsizHatasi) as info:
        with KatPaftasi(str(src)) as sheet:
            sheet.temizle(tmp_path / "o1.dxf")
    oneri = info.value.etiket_olcek_onerisi
    assert oneri is not None and oneri.kolon_katmani == "PENC3"
    assert "1/50" in str(info.value)
    kal = kalibrasyon_hesapla(kalibrasyon_referanslari(oneri), "cm")
    with KatPaftasi(str(src), kalibrasyon_sonucu=kal, secimler={"KOLON": ["PENC3"]},
                    kapsam_onayli=True) as sheet:
        rapor = sheet.temizle(tmp_path / "o2.dxf")
    assert rapor.kolon_sayisi == 8
    # Calibration from labels is not physical verification.
    assert rapor.fiziksel_on_kontrol_durumu != "DOGRULANDI"


def test_column_label_is_found_behind_a_nearer_beam_label(tmp_path):
    """Sta4CAD sheets put 'KZ02 (25/60)' beam labels closer to a column than
    its own '(70/30)' label (7 real formwork plans got no suggestion)."""
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 1
    doc.layers.add("COLUMN")
    msp = doc.modelspace()
    for i in range(8):
        x, y = i * 500 / OLCEK, 0.0
        w, h = 70 / OLCEK, 30 / OLCEK
        msp.add_lwpolyline([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], close=True,
                           dxfattribs={"layer": "COLUMN"})
        msp.add_text(f"KZ{i:02d}  (25/60)", height=0.002, dxfattribs={"insert": (x + w / 2, y + h * 1.1)})
        msp.add_text("(70/30)", height=0.002, dxfattribs={"insert": (x + w / 2, y - h * 1.4)})
    oneri = etiket_olcek_onerisi(doc)
    assert oneri.durum == "ONERI" and oneri.cm_per_birim == OLCEK and oneri.kolon_katmani == "COLUMN"
    assert {e.etiket for e in oneri.eslesmeler} == {"(70/30)"}


def test_aks_acikliklari_kagit_olcekli_paftada_cm_olarak_raporlanir(tmp_path):
    """Spans were rounded to 0.1 in raw units: 5 m on a 1/50 paper-metre
    sheet (0.1 units) and 4 m (0.08 units) both read 0.1."""
    src = tmp_path / "s.dxf"
    _pafta(src, kolon_katmani="PENC3", hatch=False)
    doc = ezdxf.readfile(src)
    doc.layers.add("AKS")
    msp = doc.modelspace()
    for x in (0, 500, 1000, 1400):
        msp.add_line((x / OLCEK, -0.05), (x / OLCEK, 0.3), dxfattribs={"layer": "AKS"})
    for y in (0, 400):
        msp.add_line((-0.05, y / OLCEK), (0.8, y / OLCEK), dxfattribs={"layer": "AKS"})
    doc.saveas(src)
    oneri = etiket_olcek_onerisi(ezdxf.readfile(src))
    kal = kalibrasyon_hesapla(kalibrasyon_referanslari(oneri), "cm")
    with KatPaftasi(str(src), kalibrasyon_sonucu=kal, kapsam_onayli=True,
                    secimler={"KOLON": ["PENC3"], "AKS": ["AKS"]}) as sheet:
        sheet.temizle(tmp_path / "o1.dxf")
        rapor = sheet.aks_uret(tmp_path / "o2.dxf")
    assert rapor.aks_kaynagi == "kaynak"
    assert rapor.aciklik_x == pytest.approx([500.0, 500.0, 400.0], abs=1.0)
    assert rapor.aciklik_y == pytest.approx([400.0], abs=1.0)


# ---- Beta 3 independent audit O3: a scale check that cannot run withholds the suggestion.
# A wrong scale is worse than none: the checks below can only withhold a suggestion, so an
# exception inside one must not let the suggestion through as if it had passed.
def _bozuk(*_args, **_kwargs):
    raise RuntimeError("injected failure")


_VETO_ADIMLARI = [
    "pafta.etiket_olcek.coklu_olcek_basliklari",          # multi-scale drawing titles
    "pafta.cizim_baglam.dusey_gorunus_bolgeleri",          # elevations and sections
    "pafta.etiket_olcek._dikdortgen_line_donguleri",       # LINE rectangles (cross-representation)
]


@pytest.mark.parametrize("adim", _VETO_ADIMLARI)
def test_calisamayan_olcek_denetimi_oneriyi_durdurur(tmp_path, monkeypatch, adim):
    src = tmp_path / "s.dxf"
    _pafta(src)
    doc = ezdxf.readfile(src)
    assert etiket_olcek_onerisi(doc).durum == "ONERI"
    monkeypatch.setattr(adim, _bozuk)
    oneri = etiket_olcek_onerisi(doc)
    assert (oneri.durum, oneri.neden, oneri.cm_per_birim) == ("CELISKILI", "OLCEK_DENETIMI_YAPILAMADI", None)


@pytest.mark.parametrize("adim", _VETO_ADIMLARI[1:])
def test_yalniz_kolon_katmanini_okuyan_cagri_etkilenmez(tmp_path, monkeypatch, adim):
    """Plan-region finding reads only the column layer (coklu_olcek_basligi=False)."""
    src = tmp_path / "s.dxf"
    _pafta(src)
    monkeypatch.setattr(adim, _bozuk)
    oneri = etiket_olcek_onerisi(ezdxf.readfile(src), coklu_olcek_basligi=False)
    assert oneri.durum == "ONERI" and oneri.kolon_katmani == "TER"


def test_birim_durmasi_denetlenemeyen_oneriyi_sunmaz_ve_nedenini_soyler(tmp_path, monkeypatch):
    from pafta.dil import _m
    src = tmp_path / "s.dxf"
    _pafta(src, kolon_katmani="PENC3", hatch=False)
    monkeypatch.setattr("pafta.etiket_olcek.coklu_olcek_basliklari", _bozuk)
    with pytest.raises(BirimBelirsizHatasi) as info:
        with KatPaftasi(str(src)) as sheet:
            sheet.temizle(tmp_path / "o1.dxf")
    assert info.value.etiket_olcek_onerisi is None
    assert _m(" Kolon etiketleri bir ölçek gösteriyor, ancak bu önerinin güvenlik denetimlerinden biri "
              "çalıştırılamadı; doğrulanmamış ölçek önerilmedi.") in str(info.value)
