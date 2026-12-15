import math

import ezdxf
import pytest
from pafta.birim import Ayar, OlcekModeli
from pafta.kiris import (
    kirisleri_isle,
    _parcalari_ve_ciftleri_bul,
    _baglamsal_kiris_siniflandir,
    _ayrik_kesit_notu_adaylarini_bagla,
    _etiket_olculeri_yazim_sirasi,
    _kesit_notu_kaniti,
    _tasiyici_kontur_temas_kaniti,
    _baglamsal_kaynak_indeksi,
    _tekrarlanan_dar_cizgi_alani_kaniti,
    _kaynak_etiket_eslesmeleri,
)


def test_parcali_sinirlar_tek_aday_ve_kaynak_handlelari():
    doc = ezdxf.new(); m = doc.modelspace()
    lines = [m.add_line(a, b, dxfattribs={'layer': 'KIRIS'}) for a, b in [((0,0),(200,0)),((200,0),(400,0)),((0,25),(400,25))]]
    r = kirisleri_isle(doc, m, ['KIRIS'], [], Ayar.olustur('cm'), duzelt=False)
    assert len(r.eksenler) == 1
    assert len(r.belirsiz_adaylar) == 0
    assert set(r.guvenilir_adaylar[0]['kaynak_handle']) == {l.dxf.handle for l in lines}


def test_sayisal_cizgi_kirintisindan_turetilen_sifira_yakin_eksen_geometrik_sayilmaz():
    doc = ezdxf.new(); msp = doc.modelspace()
    first = msp.add_line(
        (-0.6789517227636088, 3.5124205469134684),
        (-0.6789517078624476, 3.5124205469134684),
        dxfattribs={"layer": "BEAM"},
    )
    second = msp.add_line(
        (-0.6789517227636088, 3.5224205469134686),
        (-0.6789517078624476, 3.5224205469134686),
        dxfattribs={"layer": "BEAM"},
    )

    result = kirisleri_isle(
        doc, msp, ["BEAM"], [],
        Ayar.olustur("cm", OlcekModeli("cm", 0.0002)), duzelt=False,
    )

    source_pair = next(
        item for item in result.belirsiz_adaylar
        if set(item["kaynak_handle"]) == {first.dxf.handle, second.dxf.handle}
    )
    assert result.guvenilir_adaylar == []
    assert result.eksenler == []
    assert source_pair["guven"] == "BELIRSIZ"
    assert "sıfırdan ayrılabilir" in source_pair["siniflandirma_belirsizlik_gerekcesi"]
    assert first.dxf.handle in doc.entitydb and second.dxf.handle in doc.entitydb


def test_t_birlesiminde_kirik_kiris_siniri_topolojiyle_birlesir():
    doc = ezdxf.new()
    msp = doc.modelspace()
    segments = [
        ((0.0, 0.010), (0.101, 0.010)),
        ((0.007, 0.004), (0.044, 0.004)),
        ((0.050, 0.004), (0.101, 0.004)),
        ((0.044, 0.004), (0.044, -0.040)),
        ((0.050, 0.004), (0.050, -0.040)),
    ]
    entities = [msp.add_line(a, b, dxfattribs={"layer": "BEAM"}) for a, b in segments]
    handles = [[entity.dxf.handle] for entity in entities]
    supports = [(a, b, entity.dxf.handle, "BEAM")
                for (a, b), entity in zip(segments, entities)]

    axes, sources, remaining, _, _ = _parcalari_ve_ciftleri_bul(
        segments, handles, Ayar.olustur("cm", OlcekModeli("cm", 0.0004)),
        [(0.0035, 0.007)], destek_cizgileri=supports,
        cizgi_katmanlari=["BEAM"] * len(segments),
    )

    horizontal_sources = {entity.dxf.handle for entity in entities[:3]}
    # The two orthogonal support lines also form a geometrically valid
    # boundary pair; preserve it while checking the interrupted horizontal
    # member's three source fragments are joined.
    assert len(axes) == 2
    assert any(set(source) == horizontal_sources for source in sources)
    assert any(set(source) == {entities[3].dxf.handle, entities[4].dxf.handle}
               for source in sources)
    assert remaining == []


def test_t_birlesiminde_farkli_kesit_genislikli_destekler_parcali_siniri_eslestirir():
    """A labelled crossing beam can support a small, width-derived endpoint offset."""
    doc = ezdxf.new()
    msp = doc.modelspace()
    # The 25 cm main member has one full boundary and an opposite boundary
    # interrupted at a T joint. The 30 cm crossing member's two rails are
    # 0.001 raw units wider apart than the interruption; all dimensions scale
    # with the supplied 0.0002 raw/cm hypothesis.
    segments = [
        ((0.000, 0.005), (0.059, 0.005)),
        ((0.064, 0.005), (0.115, 0.005)),
        ((0.000, 0.000), (0.115, 0.000)),
        ((0.059, 0.005), (0.059, 0.050)),
        ((0.065, 0.005), (0.065, 0.050)),
    ]
    lines = [msp.add_line(a, b, dxfattribs={"layer": "BEAM"}) for a, b in segments]
    handles = [[line.dxf.handle] for line in lines]
    supports = [(a, b, lines[index].dxf.handle, "BEAM")
                for index, (a, b) in enumerate(segments)]
    labels = [
        {"identity": "K202", "wcs": (0.010, 0.0025), "height": 0.0002,
         "layer": "BEAM", "section_width_ham": 0.005},
        {"identity": "K211", "wcs": (0.062, 0.020), "height": 0.0002,
         "layer": "BEAM", "section_width_ham": 0.006},
    ]

    axes, sources, _, _, _ = _parcalari_ve_ciftleri_bul(
        segments, handles, Ayar.olustur("cm", OlcekModeli("cm", 0.0002)), [],
        destek_cizgileri=supports, cizgi_katmanlari=["BEAM"] * len(segments),
        kaynak_kiris_etiketleri=labels,
    )

    source_sets = {frozenset(source) for source in sources}
    assert frozenset(line.dxf.handle for line in lines[:3]) in source_sets
    assert frozenset(line.dxf.handle for line in lines[3:]) in source_sets
    assert len(axes) == 2


def test_egik_kiris_parcali_ikinci_siniri_kesit_notu_ve_kapsama_ile_eslestirir():
    doc = ezdxf.new()
    msp = doc.modelspace()
    u = (math.sqrt(0.5), -math.sqrt(0.5))
    n = (math.sqrt(0.5), math.sqrt(0.5))

    def point(station, offset):
        return (u[0] * station + n[0] * offset,
                u[1] * station + n[1] * offset)

    segments = [
        (point(0.0, 0.0), point(0.0504, 0.0)),
        (point(0.0185, 0.0100), point(0.0299, 0.0100)),
        (point(0.0328, 0.0100), point(0.0443, 0.0100)),
    ]
    lines = [msp.add_line(a, b, dxfattribs={"layer": "BEAM"}) for a, b in segments]
    handles = [[line.dxf.handle] for line in lines]
    supports = [(a, b, line.dxf.handle, "BEAM")
                for (a, b), line in zip(segments, lines)]
    labels = [{
        "identity": "KB", "wcs": point(0.0090, 0.0050), "height": 0.0025,
        "layer": "BEAM", "section_width_ham": 0.0100,
        "section_dimensions_ham": (0.0100, 0.0064),
    }]

    axes, sources, remaining, _, _ = _parcalari_ve_ciftleri_bul(
        segments, handles, Ayar.olustur("cm", OlcekModeli("cm", 0.0002)), [],
        destek_cizgileri=supports, cizgi_katmanlari=["BEAM"] * len(segments),
        kaynak_kiris_etiketleri=labels,
    )

    assert len(axes) == 1
    assert set(sources[0]) == {line.dxf.handle for line in lines}
    assert remaining == []


def test_tekrarlanan_dar_paralel_cizgi_alani_ana_kiris_olarak_dogrulanmaz():
    doc = ezdxf.new()
    msp = doc.modelspace()
    # Repeated same-span rails with a recurring narrow pitch, representative
    # of a slab-rib texture. This is contextual evidence, not a rib truth label.
    xs = [0.0, 0.002, 0.008, 0.010, 0.018, 0.020, 0.028, 0.030,
          0.038, 0.040]
    lines = [msp.add_line((x, 0.0), (x, 0.052), dxfattribs={"layer": "BEAM"})
             for x in xs]
    candidate = {
        "geometri": ((0.001, 0.0), (0.001, 0.052)),
        "analiz_handle": [lines[0].dxf.handle, lines[1].dxf.handle],
    }
    source_index = _baglamsal_kaynak_indeksi(msp, ["BEAM"], 0.0002)

    evidence = _tekrarlanan_dar_cizgi_alani_kaniti(
        candidate, source_index, msp, 0.0002,
    )

    assert evidence is not None
    assert evidence["durum"] == "TEKRARLI_DAR_PARALLEL_CIZGI_ALANI"
    assert evidence["kaynak_cizgi_konum_sayisi"] >= 8
    assert evidence["prediction_is_ground_truth"] is False


def test_yalniz_tekil_kiris_cifti_tekrarlanan_cizgi_dokusu_sayilmaz():
    doc = ezdxf.new()
    msp = doc.modelspace()
    first = msp.add_line((0.0, 0.0), (0.0, 2.0), dxfattribs={"layer": "BEAM"})
    second = msp.add_line((0.25, 0.0), (0.25, 2.0), dxfattribs={"layer": "BEAM"})
    candidate = {
        "geometri": ((0.125, 0.0), (0.125, 2.0)),
        "analiz_handle": [first.dxf.handle, second.dxf.handle],
    }
    source_index = _baglamsal_kaynak_indeksi(msp, ["BEAM"], 0.001)
    assert _tekrarlanan_dar_cizgi_alani_kaniti(candidate, source_index, msp, 0.001) is None


def test_tekrarlanan_nervur_dokusu_egik_sinirda_farkli_uzunluklari_tanir():
    doc = ezdxf.new()
    msp = doc.modelspace()
    lines = [
        msp.add_line((index * 0.002, 0.0),
                     (index * 0.002, 0.060 + index * 0.0015),
                     dxfattribs={"layer": "BEAM"})
        for index in range(10)
    ]
    candidate = {
        "geometri": ((0.001, 0.0), (0.001, 0.060)),
        "analiz_handle": [lines[0].dxf.handle, lines[1].dxf.handle],
    }
    source_index = _baglamsal_kaynak_indeksi(msp, ["BEAM"], 0.0002)

    evidence = _tekrarlanan_dar_cizgi_alani_kaniti(
        candidate, source_index, msp, 0.0002,
    )

    assert evidence is not None
    trend = evidence["degisken_uzunluklu_egik_sinir_kaniti"]
    assert trend is not None
    assert trend["durum"] == "ORTAK_TABAN_EGIK_SINIRDA_FARKLI_UZUNLUKLAR"
    assert trend["prediction_is_ground_truth"] is False


def test_egik_sinirda_degisken_uclu_tekrarlanan_doku_nervur_adayi_olarak_ayrilir():
    doc = ezdxf.new()
    msp = doc.modelspace()
    lines = [
        msp.add_line((index * 0.002, 0.0),
                     (index * 0.002, 0.060 + index * 0.0015),
                     dxfattribs={"layer": "BEAM"})
        for index in range(10)
    ]
    candidate = {
        "geometri": ((0.001, 0.0), (0.001, 0.060)),
        "kaynak_handle": [lines[0].dxf.handle, lines[1].dxf.handle],
        "analiz_handle": [lines[0].dxf.handle, lines[1].dxf.handle],
        "guven": "GEOMETRIK",
        "kanitlar": {"kaynak_etiket": {"durum": "BELIRSIZ"}},
    }

    _baglamsal_kiris_siniflandir(
        msp, [candidate], [], ["BEAM"], 0.0002, None,
        support_centers=(), kaynak_doc=doc,
    )

    assert candidate["geometri_turu"] == "EGIK_SINIRDA_DEGISKEN_UCLU_NERVUR_DOKUSU_ADAYI"
    assert candidate["baglamsal_sinif"] == "NERVUR_GRUBU_ADAYI_ANA_PLAN_KIRISI_DEGIL"
    assert candidate["guven"] == "BELIRSIZ"
    assert candidate["algorithm_prediction_is_ground_truth"] is False


def test_egik_kiris_etiketi_yazili_kesit_ve_donmus_metin_govdesiyle_eslesir():
    doc = ezdxf.new()
    msp = doc.modelspace()
    u = (math.sqrt(0.5), math.sqrt(0.5))
    n = (-u[1], u[0])

    def point(station, offset):
        return (u[0] * station + n[0] * offset,
                u[1] * station + n[1] * offset)

    source_lines = [
        msp.add_line(point(0.0, 0.0), point(0.025, 0.0), dxfattribs={"layer": "BEAM"}),
        msp.add_line(point(0.025, 0.0), point(0.050, 0.0), dxfattribs={"layer": "BEAM"}),
        msp.add_line(point(0.0, 0.010), point(0.030, 0.010), dxfattribs={"layer": "BEAM"}),
        msp.add_line(point(0.030, 0.010), point(0.050, 0.010), dxfattribs={"layer": "BEAM"}),
    ]
    label = msp.add_text(
        "KB34 (50/32)",
        dxfattribs={"layer": "BEAM", "height": 0.0025, "rotation": 45.0},
    )
    label.dxf.insert = (*point(-0.010, 0.005), 0.0)
    candidate = {
        "geometri": (point(0.0, 0.005), point(0.050, 0.005)),
        "kaynak_handle": [line.dxf.handle for line in source_lines],
        "guven": "GEOMETRIK",
        "kanitlar": {"kaynak_etiket": {}},
    }

    _kaynak_etiket_eslesmeleri(
        [candidate], doc, {"BEAM"},
        region=(-0.1, -0.1, 0.1, 0.1),
        analysis_unit="cm", olcek_modeli=OlcekModeli("cm", 0.0002),
        geometric_tolerance=1e-6,
    )

    evidence = candidate["kanitlar"]["kaynak_etiket"]
    assert evidence["durum"] == "KAYNAKTA_ESLESTI"
    assert evidence["etiket"] == "KB34"
    assert evidence["kaynak_handle"] == label.dxf.handle
    assert evidence["metin_govdesi_kaniti"]["selected_scale_is_physically_validated"] is False


def test_kiris_ucu_kapali_tasiyici_kontur_temasi_merkezden_bagimsiz_kaydedilir():
    from types import SimpleNamespace

    carriers = [
        SimpleNamespace(
            geometri_noktalari=((0.0, 0.0), (0.5, 0.0), (0.5, 1.0), (0.0, 1.0)),
            kutu=(0.0, 0.0, 0.5, 1.0), kaynak_handleleri=("analysis-left",),
            kaynak_handle="analysis-left", katman="COLUMN", tur="LINE_LOOP",
        ),
        SimpleNamespace(
            geometri_noktalari=((1.5, 0.0), (2.0, 0.0), (2.0, 1.0), (1.5, 1.0)),
            kutu=(1.5, 0.0, 2.0, 1.0), kaynak_handleleri=("analysis-right",),
            kaynak_handle="analysis-right", katman="COLUMN", tur="LINE_LOOP",
        ),
    ]

    contacts = _tasiyici_kontur_temas_kaniti(
        (0.0, 0.5), (2.0, 0.5), carriers,
        {"analysis-left": "column-left", "analysis-right": "column-right"},
    )

    assert [(item["beam_axis_endpoint"], item["carrier_source_handles"])
            for item in contacts] == [
                ("START", ["column-left"]),
                ("END", ["column-right"]),
            ]
    assert all(item["physical_support_verified"] is False for item in contacts)
    assert all(item["endpoint_inside_or_on_outline"] for item in contacts)


def test_t_birlesiminde_kesilmis_kiris_segmentleri_tek_etiket_grubunda_ayri_kalir():
    doc = ezdxf.new()
    msp = doc.modelspace()
    # Two 25-unit-wide outline segments share one centerline but their rails
    # stop at different points around a transverse-member junction.
    segments = [
        ((28.26335575804, 108.6417783424), (28.26335575804, -26.2581359223)),
        ((3.16383984312, 108.6417783424), (3.26397564635, -1.2581597641)),
        ((28.26335575804, -1.2581597641), (28.26335575804, -296.3580738381)),
        ((3.26397564635, -26.2581359223), (3.16383984312, -296.3580738381)),
    ]
    lines = [msp.add_line(a, b, dxfattribs={"layer": "BEAM"}) for a, b in segments]
    label = msp.add_text(
        "KZ17 (25/60)",
        dxfattribs={"layer": "BEAM", "height": 12.5, "rotation": 90},
    )
    label.dxf.insert = (22.02036526427, -1.9284139946)

    result = kirisleri_isle(
        doc, msp, ["BEAM"], [], Ayar.olustur("cm"), duzelt=False,
        kaynak_doc=doc, analiz_bolgesi=(-10, -310, 40, 120),
    )

    members = result.guvenilir_adaylar + result.belirsiz_adaylar
    grouped = [item for item in members if item.get("kaynak_etiket_segment_grubu")]
    assert len(grouped) == 2
    assert {frozenset(item["kaynak_handle"]) for item in grouped} == {
        frozenset((lines[0].dxf.handle, lines[1].dxf.handle)),
        frozenset((lines[2].dxf.handle, lines[3].dxf.handle)),
    }
    assert grouped[0]["kaynak_etiket_segment_grubu"]["grup_kimligi"] == \
        grouped[1]["kaynak_etiket_segment_grubu"]["grup_kimligi"]
    assert all(item["kaynak_etiket_segment_grubu"]["fiziksel_uye_sayisi_dogrulandi"] is False
               for item in grouped)
    assert all(item["kanitlar"]["fiziksel_kiris_dogrulandi"] is False for item in grouped)


def test_tek_kiris_etiketi_T_birlesiminde_kesik_sinir_ciftlerini_birlestirmez():
    segments = [
        ((28.263, 108.642), (28.263, -26.258)),
        ((3.164, 108.642), (3.264, -1.258)),
        ((28.263, -1.258), (28.263, -296.358)),
        ((3.264, -26.258), (3.164, -296.358)),
        # Transverse joint boundaries support the interruption, not one
        # invented continuous beam boundary.
        ((3.164, -1.258), (28.263, -1.258)),
        ((3.264, -26.258), (28.263, -26.258)),
    ]
    handles = [[f"source-{index}"] for index in range(len(segments))]
    support = [(a, b, handles[index][0], "BEAM")
               for index, (a, b) in enumerate(segments)]
    label = {
        "identity": "KZ17", "wcs": (22.020, -1.928), "height": 12.5,
        "layer": "BEAM", "section_width_ham": 25.0,
    }
    axes, sources, _, _, _ = _parcalari_ve_ciftleri_bul(
        segments, handles, Ayar.olustur("cm"), [], analysis_handles=handles,
        destek_cizgileri=support, cizgi_katmanlari=["BEAM"] * len(segments),
        kaynak_kiris_etiketleri=[label],
    )
    source_sets = {frozenset(source) for source in sources}
    assert frozenset(("source-0", "source-1")) in source_sets
    assert frozenset(("source-2", "source-3")) in source_sets
    assert len(axes) == 3  # the transverse source boundaries remain separate geometry


def test_tekil_kiris_etiketi_ve_ayri_kesit_notu_baglam_adayi_olusturur():
    doc = ezdxf.new()
    msp = doc.modelspace()
    msp.add_text("K7", dxfattribs={"layer": "BEAM", "height": 0.0025}).dxf.insert = (-0.001, 0.001)
    msp.add_text("(25/60)", dxfattribs={"layer": "BEAM", "height": 0.0025}).dxf.insert = (0.0035, 0.001)
    candidate = {
        "kaynak_handle": ["source-a", "source-b"],
        "kanitlar": {"kaynak_etiket": {"durum": "BELIRSIZ"}},
    }
    # Raw spacing 0.005 at 0.0002 raw/cm corresponds to 25 cm. The label's
    # control body touches exactly this one source corridor; this is a
    # contextual proposal only, never a strict or physical match.
    _ayrik_kesit_notu_adaylarini_bagla(
        [candidate], doc,
        {0: ((0.0, 0.0025), (1.0, 0.0), (0.0, 1.0), 0.0, 0.1, 0.0025, "BEAM")},
        {0: 0.005}, OlcekModeli("cm", 0.0002),
    )
    evidence = candidate["kanitlar"]["kaynak_etiket_adayi"]
    assert evidence["durum"] == "TEKIL_ETIKET_GOVDESI_VE_KESIT_NOTU_KORIDOR_ILISKISI"
    assert evidence["etiket"] == "K7"
    assert evidence["ayrik_kesit_notu"]["section_evidence"]["geometrik_genislik"] == pytest.approx(25)
    assert evidence["iliski_dogrulanmadi"] is True
    assert evidence["fiziksel_kiris_dogrulandi"] is False


def test_kiris_etiketinin_glyph_sinirinda_koridor_disinda_kalan_ayri_notu_eslesir():
    doc = ezdxf.new()
    msp = doc.modelspace()
    label = msp.add_text("KZ01", dxfattribs={"layer": "BEAM", "height": 0.0025})
    label.dxf.insert = (0.04, 0.004, 0)
    note = msp.add_text("(30/60)", dxfattribs={"layer": "BEAM", "height": 0.0025})
    note.dxf.insert = (0.04, -0.0025, 0)
    candidate = {
        "kaynak_handle": ["source-a", "source-b"],
        "kanitlar": {"kaynak_etiket": {"durum": "BELIRSIZ"}},
    }

    # This text is beyond the half-width by more than the former 0.2 glyph
    # height allowance, but still within half a glyph height. The threshold
    # is annotation adjacency only; the beam geometry width is unchanged.
    _ayrik_kesit_notu_adaylarini_bagla(
        [candidate], doc,
        {0: ((0.0, 0.0), (1.0, 0.0), (0.0, 1.0), 0.0, 0.08, 0.003, "BEAM")},
        {0: 0.006}, OlcekModeli("cm", 0.0002),
    )
    evidence = candidate["kanitlar"]["kaynak_etiket_adayi"]
    assert evidence["etiket"] == "KZ01"
    assert evidence["ayrik_kesit_notu"]["handle"] == note.dxf.handle
    assert evidence["iliski_dogrulanmadi"] is True
    assert evidence["fiziksel_kiris_dogrulandi"] is False


def test_t_birlesiminde_farkli_ofsetteki_paralel_sinir_birlesmez():
    segments = [
        ((0.0, 0.010), (0.101, 0.010)),
        ((0.007, 0.004), (0.044, 0.004)),
        ((0.050, 0.004), (0.101, 0.004)),
        ((0.044, 0.004), (0.044, -0.040)),
        ((0.050, 0.004), (0.050, -0.040)),
        # Parallel, but 0.036 raw units away: this is another beam outline,
        # not the continuation across the T-junction gap.
        ((0.050, -0.032), (0.101, -0.032)),
    ]
    doc = ezdxf.new()
    entities = [doc.modelspace().add_line(a, b, dxfattribs={"layer": "BEAM"})
                for a, b in segments]
    handles = [[entity.dxf.handle] for entity in entities]
    supports = [(a, b, entity.dxf.handle, "BEAM")
                for (a, b), entity in zip(segments, entities)]

    axes, sources, remaining, _, _ = _parcalari_ve_ciftleri_bul(
        segments, handles, Ayar.olustur("cm", OlcekModeli("cm", 0.0004)),
        [(0.0035, 0.007)], destek_cizgileri=supports,
        cizgi_katmanlari=["BEAM"] * len(segments),
    )

    expected_lower_boundary = {entities[1].dxf.handle, entities[2].dxf.handle}
    assert any(expected_lower_boundary.issubset(set(source)) for source in sources)
    assert all(entities[5].dxf.handle not in group[2] for group in remaining)
    assert entities[5].dxf.handle in {handle for group in remaining for index in group[2]
                                      for handle in handles[index]}


def test_t_birlesiminde_farkli_uzunluktaki_kollarin_kestigi_sinir_sureklidir():
    """A beam boundary may be interrupted by another beam's unequal-span edges."""
    scale = 0.0002  # 30 cm section width -> 0.006 raw drawing units.
    ayar = Ayar.olustur("cm", OlcekModeli("cm", scale))
    segments = [
        ((0.0, 0.75), (0.0, 0.82)),              # competing slab perimeter edge
        ((-0.006, 0.79), (-0.006, 0.82)),        # upper fragment of 30 cm beam edge
        ((-0.006, 0.75), (-0.006, 0.784)),       # lower fragment, after crossing beam
        ((0.008, 0.735), (0.008, 0.82)),         # longer surrounding slab edge
        ((-0.107, 0.79), (-0.006, 0.79)),        # first crossing beam boundary
        ((-0.050, 0.784), (-0.006, 0.784)),      # second edge, different span
    ]
    handles = [[f"H{i}"] for i in range(len(segments))]
    supports = [(a, b, f"H{i}", "PENC3") for i, (a, b) in enumerate(segments)]

    axes, sources, remaining, _, _ = _parcalari_ve_ciftleri_bul(
        segments, handles, ayar, [], destek_cizgileri=supports,
        cizgi_katmanlari=["PENC3"] * len(segments),
    )

    assert len(axes) == 1
    assert set(sources[0]) == {"H0", "H1", "H2"}
    assert "H3" not in sources[0]
    assert {index for group in remaining for index in group[2]} == {3, 4, 5}


def test_farkli_yerel_kiris_etiketleri_tek_sinir_rayinin_t_boslugunu_birlestirmez():
    """Two labelled beam spans remain separate despite one-rail T topology."""
    segments = [
        ((48931.3222, 5773.7966), (49166.3218, 5773.7966)),
        ((49196.322, 5773.7966), (49431.3217, 5773.7966)),
        ((48931.3222, 5743.7964), (49166.3218, 5743.7964)),
        ((49196.322, 5743.7964), (49431.3217, 5743.7964)),
        ((49196.322, 6313.8963), (49196.322, 5773.8964)),
        ((49166.3218, 6313.8963), (49166.3218, 5773.8964)),
    ]
    handles = [[f"H{i}"] for i in range(len(segments))]
    supports = [(a, b, f"H{i}", "BEAM") for i, (a, b) in enumerate(segments)]
    labels = [
        {"identity": "KZ16", "layer": "BEAM", "wcs": (48956.3227, 5752.5464), "height": 12.5},
        {"identity": "KZ17", "layer": "BEAM", "wcs": (49221.3226, 5752.5464), "height": 12.5},
    ]

    axes, sources, _, _, _ = _parcalari_ve_ciftleri_bul(
        segments, handles, Ayar.olustur("cm"), [],
        destek_cizgileri=supports,
        cizgi_katmanlari=["BEAM"] * len(segments),
        kaynak_kiris_etiketleri=labels,
    )

    assert len(axes) == 3  # two beam spans plus the independent vertical member
    source_sets = {frozenset(source) for source in sources}
    assert frozenset({"H0", "H2"}) in source_sets
    assert frozenset({"H1", "H3"}) in source_sets


def test_kiris_eslestirme_yatay_kayan_noktada_normal_kovasi_kararli():
    ayar = Ayar.olustur("cm", OlcekModeli("cm", 0.0002))
    # This sub-ULP-scale y residue is present in converted CAD coordinates.
    lines = [((4.0, 0.14588270094617697), (4.01, 0.145882700946177)),
             ((4.0, 0.15388270094617698), (4.01, 0.15388270094617698))]
    handles = [["B640"], ["B647"]]

    axes, sources, _, _, _ = _parcalari_ve_ciftleri_bul(
        lines, handles, ayar, [], cizgi_katmanlari=["PENC3", "PENC3"]
    )

    assert len(axes) == 1
    assert set(sources[0]) == {"B640", "B647"}


@pytest.mark.parametrize("orientation", ("horizontal", "vertical"))
@pytest.mark.parametrize("reverse_first", (False, True))
@pytest.mark.parametrize("reverse_second", (False, True))
def test_kiris_eslestirme_cok_kucuk_yon_sapmasi_offset_kovasini_degistirmez(
    orientation, reverse_first, reverse_second,
):
    ayar = Ayar.olustur("cm", OlcekModeli("cm", 0.00020000001033057904))
    if orientation == "horizontal":
        lines = [
            ((4.058216349785392, 0.451882700946177),
             (4.064676498863833, 0.4518827009461771)),
            ((4.058216349785392, 0.446882700946177),
             (4.064676498863833, 0.446882700946177)),
        ]
    else:
        lines = [
            ((4.058216349785392, 0.451882700946177),
             (4.0582163497853921, 0.4583428500246187)),
            ((4.053216349785392, 0.451882700946177),
             (4.053216349785392, 0.4583428500246187)),
        ]
    if reverse_first:
        lines[0] = tuple(reversed(lines[0]))
    if reverse_second:
        lines[1] = tuple(reversed(lines[1]))
    axes, sources, remaining, _, _ = _parcalari_ve_ciftleri_bul(
        lines, [["upper"], ["lower"]], ayar, [],
    )

    assert len(axes) == 1
    assert set(sources[0]) == {"upper", "lower"}
    assert remaining == []


def test_acik_iki_nokta_polylines_ve_mtext_k101_kaynak_kaniti_izlenir():
    doc = ezdxf.new()
    msp = doc.modelspace()
    boundaries = [
        msp.add_lwpolyline([(0, 0), (400, 0)], dxfattribs={"layer": "KIRIS"}),
        msp.add_lwpolyline([(0, 25), (400, 25)], dxfattribs={"layer": "KIRIS"}),
    ]
    tag = msp.add_mtext("K-101 (25/50)", dxfattribs={"layer": "KIRIS", "char_height": 8})
    tag.dxf.insert = (200, 12.5, 0)
    result = kirisleri_isle(
        doc, msp, ["KIRIS"], [], Ayar.olustur("cm"), duzelt=False,
        kaynak_doc=doc, analiz_bolgesi=(-10, -50, 410, 75),
    )

    assert len(result.guvenilir_adaylar) == 1
    candidate = result.guvenilir_adaylar[0]
    assert set(candidate["kaynak_handle"]) == {item.dxf.handle for item in boundaries}
    evidence = candidate["kanitlar"]["kaynak_etiket"]
    assert evidence["durum"] == "KAYNAKTA_ESLESTI"
    assert evidence["kaynak_handle"] == tag.dxf.handle
    assert evidence["etiket"] == "K101"
    assert candidate["kanitlar"]["fiziksel_kiris_dogrulandi"] is False


def test_secili_kiris_katmanindaki_hatch_sessizce_kiris_adayi_yapilmaz():
    doc = ezdxf.new()
    msp = doc.modelspace()
    hatch = msp.add_hatch(dxfattribs={"layer": "KIRIS"})
    hatch.paths.add_polyline_path([(0, 0), (400, 0), (400, 25), (0, 25)], is_closed=True)

    result = kirisleri_isle(doc, msp, ["KIRIS"], [], Ayar.olustur("cm"), duzelt=False)

    warning = next(item for item in result.bulgular if item.kod == "KIRIS_HATCH_TEMSILI_INCELENMEDI")
    assert warning.handle == hatch.dxf.handle
    assert result.guvenilir_adaylar == []
    assert result.belirsiz_adaylar == []


def test_blok_icindeki_secili_kiris_geometrisi_kaynak_zinciri_raporlanir():
    doc = ezdxf.new()
    block = doc.blocks.new("BEAM_DETAIL")
    source = block.add_line((0, 0), (400, 0), dxfattribs={"layer": "KIRIS"})
    insert = doc.modelspace().add_blockref("BEAM_DETAIL", (50, 75), dxfattribs={"layer": "0"})

    result = kirisleri_isle(doc, doc.modelspace(), ["KIRIS"], [], Ayar.olustur("cm"), duzelt=False)

    warning = next(item for item in result.bulgular if item.kod == "KIRIS_INSERT_TEMSILI_INCELENMEDI")
    assert warning.handle == insert.dxf.handle
    assert warning.detay["kaynak_geometriler"] == [{
        "handle": source.dxf.handle,
        "entity_turu": "LINE",
        "katman": "KIRIS",
        "insert_zinciri": [insert.dxf.handle],
    }]
    assert result.guvenilir_adaylar == []
    assert result.belirsiz_adaylar == []


def test_eski_kapali_polyline_dikdortgen_kiris_ekseni_handle_ile_izlenir():
    doc = ezdxf.new("R12")
    msp = doc.modelspace()
    outline = msp.add_polyline2d(
        [(0, 0), (400, 0), (400, 25), (0, 25)],
        close=True, dxfattribs={"layer": "KIRIS"},
    )

    result = kirisleri_isle(doc, msp, ["KIRIS"], [], Ayar.olustur("cm"), duzelt=False)

    candidate = next(item for item in result.guvenilir_adaylar + result.belirsiz_adaylar
                     if outline.dxf.handle in item.get("kaynak_handle", []))
    assert candidate["geometri_turu"] == "KAPALI_DIKDORTGEN_POLILINE"
    assert candidate["kesit_olculeri_ham"] == pytest.approx([25, 400])
    assert candidate["kanitlar"]["fiziksel_kiris_dogrulandi"] is False


@pytest.mark.parametrize("reverse_host", (False, True))
def test_t_birlesim_destek_cizgisi_yonunden_bagimsizdir(reverse_host):
    doc = ezdxf.new()
    msp = doc.modelspace()
    raw = [
        ((-15, 20), (-15, 580)),
        ((15, 580), (15, 20)) if reverse_host else ((15, 20), (15, 580)),
        ((15, 287.5), (480, 287.5)),
        ((-15, 312.5), (480, 312.5)),
    ]
    entities = [msp.add_line(a, b, dxfattribs={"layer": "KIRIS"}) for a, b in raw]
    handles = [[entity.dxf.handle] for entity in entities]
    supports = [(a, b, entity.dxf.handle, "KIRIS") for (a, b), entity in zip(raw, entities)]

    axes, source_handles, _, _, _ = _parcalari_ve_ciftleri_bul(
        raw, handles, Ayar.olustur("cm"), [],
        destek_cizgileri=supports, cizgi_katmanlari=["KIRIS"] * len(raw),
    )

    branch_pair = {entities[2].dxf.handle, entities[3].dxf.handle}
    assert len(axes) == 2
    assert any(set(source) == branch_pair for source in source_handles)


def test_eslesmeyen_tek_cizgi_belirsiz_ve_kayip_degil():
    doc = ezdxf.new(); m = doc.modelspace(); line = m.add_line((0,0),(400,0),dxfattribs={'layer':'KIRIS'})
    r = kirisleri_isle(doc,m,['KIRIS'],[],Ayar.olustur('cm'),duzelt=False)
    assert not r.guvenilir_adaylar
    assert r.belirsiz_adaylar[0]['kaynak_handle'] == [line.dxf.handle]
    assert any(b.kod == 'KIRIS_TEK_CIZGI_BELIRSIZ' for b in r.bulgular)
    tag = r.belirsiz_adaylar[0]['kanitlar']['kaynak_etiket']
    assert tag['durum'] == 'BELIRSIZ'
    assert tag['ret_nedenleri'][0]['kod'] == 'KAYNAK_BAGLAMI_DOGRULANAMADI'
    assert tag['ret_nedenleri'][0]['alt_neden'] == 'ANALIZ_BOLGESI_YOK'

    invalid_doc = ezdxf.new()
    invalid_msp = invalid_doc.modelspace()
    invalid_msp.add_line((0, 0), (400, float('nan')), dxfattribs={'layer': 'KIRIS'})
    invalid = kirisleri_isle(
        invalid_doc, invalid_msp, ['KIRIS'], [], Ayar.olustur('cm'), duzelt=False,
    )
    assert invalid.cizgiler == []
    assert [b.kod for b in invalid.bulgular] == ['KIRIS_KOORDINAT_GECERSIZ']


def test_tekrarlanan_etiketli_kapali_aks_balonlari_kiris_ciftlerinden_ayrilir():
    import math

    doc = ezdxf.new()
    msp = doc.modelspace()
    bubble_handles = set()
    bubble_labels = ((0.0, "A"), (40.0, "A"),
                     (250.0, "4'"), (290.0, "4'"))
    for cx, label in bubble_labels:
        radius = 15.0
        vertices = [(cx + radius * math.cos(math.radians(30 + i * 60)),
                     radius * math.sin(math.radians(30 + i * 60))) for i in range(6)]
        lines = [msp.add_line(vertices[i], vertices[(i + 1) % 6], dxfattribs={"layer": "BEAM"})
                 for i in range(6)]
        bubble_handles.update(line.dxf.handle for line in lines)
        msp.add_text(label, dxfattribs={"layer": "AXIS_LABEL", "height": 1.0}).set_placement((cx, 0.0))

    # A separate, short but supported parallel pair remains eligible. It is
    # not removed merely because its length is small.
    real_pair = [
        msp.add_line((100.0, 0.0), (125.0, 0.0), dxfattribs={"layer": "BEAM"}),
        msp.add_line((100.0, 15.0), (125.0, 15.0), dxfattribs={"layer": "BEAM"}),
    ]
    result = kirisleri_isle(doc, msp, ["BEAM"], [], Ayar.olustur("cm"),
                            duzelt=False, kaynak_doc=doc)

    symbol_candidates = result.aks_sembolleri
    assert symbol_candidates
    assert all(set(item["kaynak_topoloji_kaniti"]["kaynak_handlelar"]) >=
               set(item["kaynak_handle"]) for item in symbol_candidates)
    assert all(item["kanitlar"]["geometri"]["durum"] == "KAPALI_AKS_SEMBOLU"
               for item in symbol_candidates)
    assert all(item["kanitlar"]["kaynak_etiket"]["durum"] == "UYGULANMAZ_SEMBOL_CEVRIMI"
               for item in symbol_candidates)
    assert all(not (bubble_handles & set(item["kaynak_handle"]))
               for item in result.guvenilir_adaylar)
    assert any(set(item["kaynak_handle"]) == {line.dxf.handle for line in real_pair}
               for item in result.guvenilir_adaylar)


def test_tek_etiketli_kapali_geometri_otomatik_sembol_diye_elenmez():
    import math

    doc = ezdxf.new()
    msp = doc.modelspace()
    radius = 15.0
    vertices = [(radius * math.cos(math.radians(30 + i * 60)),
                 radius * math.sin(math.radians(30 + i * 60))) for i in range(6)]
    lines = [msp.add_line(vertices[i], vertices[(i + 1) % 6], dxfattribs={"layer": "BEAM"})
             for i in range(6)]
    msp.add_text("A", dxfattribs={"layer": "AXIS_LABEL", "height": 1.0}).set_placement((0.0, 0.0))

    result = kirisleri_isle(doc, msp, ["BEAM"], [], Ayar.olustur("cm"),
                            duzelt=False, kaynak_doc=doc)

    assert not result.aks_sembolleri
    assert any(set(item["kaynak_handle"]) & {line.dxf.handle for line in lines}
               for item in result.guvenilir_adaylar + result.belirsiz_adaylar)


def test_tekrarlanan_acik_u_topolojisi_kirisi_korumaya_devam_edip_belirsiz_birakir():
    doc = ezdxf.new()
    msp = doc.modelspace()
    motifs = []
    for x in (0.0, 300.0, 600.0, 900.0):
        side_a = msp.add_line((x, 0.0), (x + 40.0, 0.0), dxfattribs={"layer": "BEAM"})
        side_b = msp.add_line((x, 15.0), (x + 40.0, 15.0), dxfattribs={"layer": "BEAM"})
        cap = msp.add_line((x, 0.0), (x, 15.0), dxfattribs={"layer": "BEAM"})
        motifs.append(({side_a.dxf.handle, side_b.dxf.handle}, cap.dxf.handle))
    msp.add_text("K101", dxfattribs={"layer": "BEAM", "height": 2.0}).set_placement((920.0, 7.5))

    # A genuine short pair has no repeated three-edge source topology and
    # remains a geometric candidate; no absolute length threshold is used.
    short_pair = [
        msp.add_line((1200.0, 0.0), (1225.0, 0.0), dxfattribs={"layer": "BEAM"}),
        msp.add_line((1200.0, 15.0), (1225.0, 15.0), dxfattribs={"layer": "BEAM"}),
    ]
    result = kirisleri_isle(doc, msp, ["BEAM"], [], Ayar.olustur("cm"),
                            duzelt=False, kaynak_doc=doc)

    for pair_handles, cap_handle in motifs[:3]:
        candidate = next(item for item in result.belirsiz_adaylar
                         if set(item["kaynak_handle"]) == pair_handles)
        assert candidate["geometri_turu"] == "TEKRAR_EDEN_ACIK_CEVRIM_ADAYI"
        assert candidate["kanitlar"]["geometri"]["durum"] == "TEKRAR_EDEN_ACIK_CEVRIM_TOPOLOJISI"
        assert candidate["kaynak_topoloji_kaniti"]["kapatma_cizgisi_handle"] == cap_handle
    tagged_pair = motifs[3][0]
    tagged = next(item for item in result.guvenilir_adaylar
                  if set(item["kaynak_handle"]) == tagged_pair)
    assert not tagged.get("kaynak_topoloji_kaniti")
    assert any(set(item["kaynak_handle"]) == {line.dxf.handle for line in short_pair}
               for item in result.guvenilir_adaylar)


def test_kapali_dikdortgen_lwpolyline_donuk_geometrik_kiris_adayi_olarak_korunur():
    import math

    doc = ezdxf.new()
    msp = doc.modelspace()
    angle = math.radians(30)
    u = (math.cos(angle), math.sin(angle))
    v = (-u[1], u[0])
    center = (1000.0, 800.0)
    width, length = 20.0, 300.0
    points = [
        (center[0] + a*u[0] + b*v[0], center[1] + a*u[1] + b*v[1])
        for a, b in ((-length/2, -width/2), (length/2, -width/2),
                     (length/2, width/2), (-length/2, width/2))
    ]
    poly = msp.add_lwpolyline(points, close=True, dxfattribs={"layer": "KIRIS"})

    result = kirisleri_isle(doc, msp, ["KIRIS"], [], Ayar.olustur("cm"), duzelt=False)

    assert len(result.belirsiz_adaylar) == 1
    candidate = result.belirsiz_adaylar[0]
    assert candidate["kaynak_handle"] == [poly.dxf.handle]
    assert candidate["geometri_turu"] == "KAPALI_DIKDORTGEN_POLILINE"
    assert candidate["fiziksel_tur"] == "BELIRSIZ"
    assert candidate["kesit_olculeri_ham"] == pytest.approx([width, length])
    axis = candidate["geometri"]
    assert axis[0] == pytest.approx((center[0] - length/2*u[0], center[1] - length/2*u[1]))
    assert axis[1] == pytest.approx((center[0] + length/2*u[0], center[1] + length/2*u[1]))
    assert result.guvenilir_adaylar == []


def test_acik_dortgen_lwpolyline_kiris_geometrisi_olarak_promote_edilmez():
    doc = ezdxf.new()
    msp = doc.modelspace()
    poly = msp.add_lwpolyline(
        [(0, 0), (300, 0), (300, 20), (0, 20)],
        close=False, dxfattribs={"layer": "KIRIS"},
    )
    result = kirisleri_isle(doc, msp, ["KIRIS"], [], Ayar.olustur("cm"), duzelt=False)
    assert all(poly.dxf.handle not in candidate.get("kaynak_handle", [])
               for candidate in result.belirsiz_adaylar + result.guvenilir_adaylar)
    warning = next(item for item in result.bulgular
                   if item.kod == "KIRIS_POLILINE_GEOMETRI_DESTEKLENMIYOR")
    assert warning.handle == poly.dxf.handle


def test_farkli_uzunluklu_ve_coklu_alternatifler_kesin_ciftlenmez():
    doc=ezdxf.new(); m=doc.modelspace()
    for a,b in [((0,0),(400,0)),((0,25),(400,25)),((0,-25),(400,-25)),((0,50),(100,50))]:
        m.add_line(a,b,dxfattribs={'layer':'KIRIS'})
    r=kirisleri_isle(doc,m,['KIRIS'],[],Ayar.olustur('cm'),duzelt=False)
    assert not r.guvenilir_adaylar
    assert len(r.belirsiz_adaylar) == 4


def test_tam_ortusen_esit_uzunluklu_cift_kismi_detay_alternatiflerini_bastirir():
    ayar = Ayar.olustur("cm", OlcekModeli("cm", 0.0004))
    lines = [
        ((-0.105, 0.0), (0.0, 0.0)),
        ((-0.105, -0.005), (0.0, -0.005)),
        ((-0.126, 0.016), (0.0, 0.016)),
        ((-0.125, 0.015), (0.0, 0.015)),
        ((-0.124, 0.014), (0.0, 0.014)),
        ((-0.122, 0.012), (0.0, 0.012)),
    ]
    handles = [[f"H{i}"] for i in range(len(lines))]

    axes, sources, remaining, _, _ = _parcalari_ve_ciftleri_bul(
        lines, handles, ayar, [], cizgi_katmanlari=["PENC3"] * len(lines)
    )

    assert len(axes) == 1
    assert set(sources[0]) == {"H0", "H1"}
    assert {source for group in remaining for index in group[2] for source in handles[index]} == {
        "H2", "H3", "H4", "H5"
    }


def test_kolon_mesnedinde_birlesen_acikliklar_birlestirilmez():
    doc=ezdxf.new(); m=doc.modelspace()
    for a,b in [((0,0),(200,0)),((200,0),(400,0)),((0,25),(200,25)),((200,25),(400,25))]:
        m.add_line(a,b,dxfattribs={'layer':'KIRIS'})
    r=kirisleri_isle(doc,m,['KIRIS'],[(200,12.5)],Ayar.olustur('cm'),duzelt=False)
    assert len(r.guvenilir_adaylar) == 2


def test_cakisik_cizgilerin_tum_kaynak_handlelari_korunur():
    doc=ezdxf.new(); m=doc.modelspace()
    entities=[m.add_line(a,b,dxfattribs={'layer':'KIRIS'}) for a,b in [((0,0),(400,0)),((0,0),(400,0)),((0,25),(400,25))]]
    r=kirisleri_isle(doc,m,['KIRIS'],[],Ayar.olustur('cm'),duzelt=False)
    assert set(r.guvenilir_adaylar[0]['kaynak_handle']) == {e.dxf.handle for e in entities}


def test_bolge_belgesinde_kaynak_handlelar_rapora_ulasir(tmp_path):
    from pafta.kat import KatPaftasi
    doc=ezdxf.new(); doc.layers.add('KIRIS'); b=doc.blocks.new('B')
    a=b.add_line((0,0),(400,0),dxfattribs={'layer':'KIRIS'})
    c=b.add_line((0,25),(400,25),dxfattribs={'layer':'KIRIS'})
    doc.modelspace().add_blockref('B',(10,10)); path=tmp_path/'in.dxf'; doc.saveas(path)
    r=KatPaftasi(path,birim_zorla='cm',analiz_bolgesi=(-1,-1,500,500)).temizle(tmp_path/'out.dxf')
    assert set(r.kiris_adaylari[0]['kaynak_handle']) == {a.dxf.handle,c.dxf.handle}
    assert r.kiris_adaylari[0]['kaynak_handle_guveni'] == 'DOGRULANDI'
    assert len(r.kiris_adaylari[0]['analiz_handle']) == 2


def _etiketli_kiris_analizi(lines, labels):
    doc = ezdxf.new()
    msp = doc.modelspace()
    for start, end in lines:
        msp.add_line(start, end, dxfattribs={'layer': 'KIRIS'})
    for label in labels:
        text, point, *rest = label
        attribs = {'layer': 'KIRIS', 'insert': point}
        if rest:
            attribs['rotation'] = rest[0]
        msp.add_text(text, dxfattribs=attribs)
    result = kirisleri_isle(
        doc, msp, ['KIRIS'], [], Ayar.olustur('cm'), duzelt=False,
        kaynak_doc=doc, analiz_bolgesi=(-10, -100, 2000, 500),
    )
    return doc, result


def test_yakin_kesit_notuyla_desteklenen_dar_kiris_cifti_aday_olarak_korunur():
    _, result = _etiketli_kiris_analizi(
        [((0, 0), (400, 0)), ((0, 8), (400, 8))],
        [('NB01 (32/8)', (200, 4))],
    )
    candidates = [*result.guvenilir_adaylar, *result.belirsiz_adaylar]
    matched = [item for item in candidates if len(item.get('kaynak_handle', [])) == 2]
    assert len(matched) == 1
    assert matched[0]['kanitlar']['kesit_notu']['geometrik_genislik'] == 8
    assert matched[0]['kanitlar']['kaynak_etiket']['etiket'] == 'NB01'
    assert matched[0]['kanitlar']['fiziksel_kiris_dogrulandi'] is False


def test_kesit_olcusu_yakin_rakip_sinirlar_arasinda_tekil_eslesmeyi_destekler():
    _, result = _etiketli_kiris_analizi(
        [((0, 0), (400, 0)), ((0, 8), (400, 8)), ((0, 20), (400, 20))],
        [('NB01 (8/32)', (200, 4))],
    )
    matched = [item for item in result.guvenilir_adaylar
               if item['kanitlar']['kaynak_etiket'].get('etiket') == 'NB01']
    assert len(matched) == 1
    assert len(matched[0]['kaynak_handle']) == 2
    assert matched[0]['kanitlar']['kesit_notu']['geometrik_genislik'] == 8
    assert matched[0]['kanitlar']['fiziksel_kiris_dogrulandi'] is False


def test_etiketli_genis_koridor_icindeki_dar_cift_ana_kiris_diye_sayilmaz():
    doc = ezdxf.new()
    msp = doc.modelspace()
    layer = "BEAM"
    source = [
        msp.add_line((0.0, 0.0), (0.0, 0.0946), dxfattribs={"layer": layer}),
        msp.add_line((-0.010, 0.0), (-0.010, 0.0946), dxfattribs={"layer": layer}),
        msp.add_line((-0.0072, 0.0), (-0.0072, 0.0946), dxfattribs={"layer": layer}),
        msp.add_line((-0.0052, 0.0), (-0.0052, 0.0946), dxfattribs={"layer": layer}),
    ]
    msp.add_text("KB33 (50/32)", dxfattribs={
        "layer": layer, "insert": (-0.00375, 0.0473), "height": 0.0025,
        "rotation": 90,
    })
    result = kirisleri_isle(
        doc, msp, [layer], [], Ayar.olustur("cm", OlcekModeli("cm", 0.0002)),
        duzelt=True, kaynak_doc=doc, analiz_bolgesi=(-1, -1, 1, 1),
    )
    candidates = result.guvenilir_adaylar + result.belirsiz_adaylar
    wide = next(item for item in candidates if set(item.get("kaynak_handle", ())) == {
        source[0].dxf.handle, source[1].dxf.handle,
    })
    narrow = next(item for item in candidates if set(item.get("kaynak_handle", ())) == {
        source[2].dxf.handle, source[3].dxf.handle,
    })
    assert wide["guven"] == "GEOMETRIK"
    assert wide["kanitlar"]["kaynak_etiket"]["etiket"] == "KB33"
    assert narrow["guven"] == "BELIRSIZ"
    assert narrow in result.belirsiz_adaylar
    assert narrow not in result.guvenilir_adaylar
    assert narrow["geometri"] not in result.eksenler
    assert narrow["kanitlar"]["rakip_kesit_destekli_koridor"]["nervur_oldugu_dogrulanmadi"]
    assert len([entity for entity in msp.query("LINE") if entity.dxf.layer == "KIRIS_EKSEN"]) == 1


def test_farkli_katmandaki_dar_cift_genis_kirisle_zorla_birlestirilmez():
    doc = ezdxf.new()
    msp = doc.modelspace()
    wide = [
        msp.add_line((0.0, 0.0), (0.0, 0.0946), dxfattribs={"layer": "BEAM"}),
        msp.add_line((-0.010, 0.0), (-0.010, 0.0946), dxfattribs={"layer": "BEAM"}),
    ]
    narrow = [
        msp.add_line((-0.0072, 0.0), (-0.0072, 0.0946), dxfattribs={"layer": "RIB"}),
        msp.add_line((-0.0052, 0.0), (-0.0052, 0.0946), dxfattribs={"layer": "RIB"}),
    ]
    msp.add_text("KB33 (50/32)", dxfattribs={
        "layer": "BEAM", "insert": (-0.00375, 0.0473), "height": 0.0025,
        "rotation": 90,
    })
    result = kirisleri_isle(
        doc, msp, ["BEAM", "RIB"], [], Ayar.olustur("cm", OlcekModeli("cm", 0.0002)),
        duzelt=False, kaynak_doc=doc, analiz_bolgesi=(-1, -1, 1, 1),
    )
    candidates = result.guvenilir_adaylar + result.belirsiz_adaylar
    wide_candidate = next(item for item in candidates if set(item.get("kaynak_handle", ())) == {
        line.dxf.handle for line in wide
    })
    narrow_candidate = next(item for item in candidates if set(item.get("kaynak_handle", ())) == {
        line.dxf.handle for line in narrow
    })
    assert wide_candidate["kanitlar"]["kaynak_etiket"].get("etiket") == "KB33"
    assert narrow_candidate["guven"] == "GEOMETRIK"
    assert "rakip_kesit_destekli_koridor" not in narrow_candidate["kanitlar"]


def test_kiris_ekseniyle_dik_yazilan_etiket_olcu_ve_uc_yakinligiyla_eslesir():
    _, result = _etiketli_kiris_analizi(
        [((0, 0), (0, 344)), ((50, 0), (50, 344))],
        [('KZ10 (50/32)', (1, 350), 0)],
    )
    matched = [item for item in result.guvenilir_adaylar
               if item['kanitlar']['kaynak_etiket'].get('etiket') == 'KZ10']
    assert len(matched) == 1
    evidence = matched[0]['kanitlar']['kaynak_etiket']
    assert evidence['durum'] == 'KAYNAKTA_ESLESTI'
    assert evidence['metin_govdesi_kaniti']['status'] == \
        'SECTION_WIDTH_SUPPORTED_ENDPOINT_PROXIMITY'
    assert evidence['metin_govdesi_kaniti']['physical_beam_relationship_verified'] is False


def test_dik_yonlu_etiket_tek_basina_veya_uyusmayan_kesitle_eslesmez():
    for text in ('KZ10', 'KZ10 (40/32)'):
        _, result = _etiketli_kiris_analizi(
            [((0, 0), (0, 344)), ((50, 0), (50, 344))],
            [(text, (1, 350), 0)],
        )
        candidates = [*result.guvenilir_adaylar, *result.belirsiz_adaylar]
        candidate = next(item for item in candidates
                         if set(item.get('kaynak_handle', ())) and
                         item.get('geometri_turu') != 'KAPALI_AKS_BALONU_CEVRIMI')
        assert candidate['kanitlar']['kaynak_etiket']['durum'] != 'KAYNAKTA_ESLESTI'


def test_nb_etiketi_ana_kiris_endpoint_eslesme_gevsetmesini_kullanmaz():
    _, result = _etiketli_kiris_analizi(
        [((0, 0), (0, 344)), ((50, 0), (50, 344))],
        [('NB10 (50/32)', (1, 350), 0)],
    )
    candidates = [*result.guvenilir_adaylar, *result.belirsiz_adaylar]
    candidate = next(item for item in candidates
                     if len(item.get('kaynak_handle', ())) == 2)
    assert candidate['kanitlar']['kaynak_etiket']['durum'] != 'KAYNAKTA_ESLESTI'


def test_dar_paralel_cift_etiket_ve_kesit_kaniti_olmadan_genisletilmez():
    _, result = _etiketli_kiris_analizi(
        [((0, 0), (400, 0)), ((0, 8), (400, 8))], [],
    )
    candidates = [*result.guvenilir_adaylar, *result.belirsiz_adaylar]
    assert not any(len(item.get('kaynak_handle', [])) == 2 for item in candidates)


def test_ustuste_binen_ayni_katman_sinir_parcalari_etiket_olcusuyle_birlesir():
    doc = ezdxf.new()
    msp = doc.modelspace()
    layer = 'BEAM'
    boundary = [
        msp.add_line((0.0, 0.0), (0.0, 0.1046), dxfattribs={'layer': layer}),
        # A shorter source record overlaps the longer boundary and shares its
        # endpoint. Both handles describe one geometric boundary observation.
        msp.add_line((0.0, 0.058), (0.0, 0.1046), dxfattribs={'layer': layer}),
        msp.add_line((0.010, 0.0), (0.010, 0.0473), dxfattribs={'layer': layer}),
    ]
    rib = [
        msp.add_line((0.004, 0.0), (0.004, 0.10), dxfattribs={'layer': layer}),
        msp.add_line((0.006, 0.0), (0.006, 0.10), dxfattribs={'layer': layer}),
    ]
    msp.add_text('KB33 (50/32)', dxfattribs={
        'layer': layer, 'insert': (0.005, 0.035), 'height': 0.001,
        'rotation': 90,
    })

    result = kirisleri_isle(
        doc, msp, [layer], [], Ayar.olustur('cm', OlcekModeli('cm', 0.0002)),
        duzelt=False, kaynak_doc=doc, analiz_bolgesi=(-1, -1, 1, 1),
    )
    candidates = result.guvenilir_adaylar + result.belirsiz_adaylar
    supported = [candidate for candidate in candidates
                 if candidate['kanitlar']['kaynak_etiket'].get('etiket') == 'KB33']
    assert len(supported) == 1
    assert set(supported[0]['kaynak_handle']) == {line.dxf.handle for line in boundary}
    assert not set(supported[0]['kaynak_handle']) & {line.dxf.handle for line in rib}
    assert supported[0]['kanitlar']['kesit_notu']['alternatif_boyut_uyumu']['eslesen_degerler'] == [50.0]
    assert supported[0]['kanitlar']['fiziksel_kiris_dogrulandi'] is False


def test_farkli_katmanlardaki_ustuste_cizgiler_tek_sinir_gibi_birlestirilmez():
    doc = ezdxf.new()
    msp = doc.modelspace()
    lines = [((0.0, 0.0), (0.0, 10.0)), ((0.0, 5.0), (0.0, 10.0))]
    entities = [msp.add_line(a, b, dxfattribs={'layer': layer})
                for (a, b), layer in zip(lines, ('BEAM', 'AUX'))]
    axes, sources, remaining, _, _ = _parcalari_ve_ciftleri_bul(
        lines, [[entity.dxf.handle] for entity in entities],
        Ayar.olustur('cm'), [],
        destek_cizgileri=[(a, b, entity.dxf.handle, entity.dxf.layer)
                          for (a, b), entity in zip(lines, entities)],
        cizgi_katmanlari=['BEAM', 'AUX'],
    )
    assert axes == []
    assert sources == []
    assert len(remaining) == 2
    assert {entities[index].dxf.handle for group in remaining for index in group[2]} == {
        entity.dxf.handle for entity in entities
    }


def test_kesit_olcusu_parcali_ana_kiris_sinirini_es_yayilimli_nervurlerden_ayirir():
    """A locally dimensioned partial rail may win a unique geometric corridor."""
    doc = ezdxf.new()
    msp = doc.modelspace()
    layer = "BEAM"
    segments = [
        # 50 cm corridor: main rail and shorter opposing segment.
        ((0.0, 0.0473), (0.0, 0.0946)),
        ((-0.0100, 0.0526), (-0.0100, 0.0946)),
        # A different, 10 cm pair spans the same general region and can
        # compete for the same endpoint in a naive greedy assignment.
        ((-0.0072, 0.0), (-0.0072, 0.0946)),
        ((-0.0052, 0.0), (-0.0052, 0.0946)),
    ]
    entities = [msp.add_line(a, b, dxfattribs={"layer": layer})
                for a, b in segments]
    text = msp.add_text("KB33 (50/32)", dxfattribs={
        "layer": layer, "insert": (-0.00375, 0.0699), "height": 0.0025,
        "rotation": 90,
    })

    result = kirisleri_isle(
        doc, msp, [layer], [], Ayar.olustur("cm", OlcekModeli("cm", 0.0002)),
        duzelt=False, kaynak_doc=doc, analiz_bolgesi=(-1, -1, 1, 1),
    )
    candidates = result.guvenilir_adaylar + result.belirsiz_adaylar
    assigned = [item for item in candidates
                if item["kanitlar"]["kaynak_etiket"].get("etiket") == "KB33"]
    assert len(assigned) == 1
    assert set(assigned[0]["kaynak_handle"]) == {
        entities[0].dxf.handle, entities[1].dxf.handle,
    }
    assert text.dxf.handle not in assigned[0]["kaynak_handle"]
    assert assigned[0]["kanitlar"]["fiziksel_kiris_dogrulandi"] is False
    rib_pair = next(item for item in candidates if set(item.get("kaynak_handle", ())) == {
        entities[2].dxf.handle, entities[3].dxf.handle,
    })
    assert rib_pair["guven"] == "BELIRSIZ"
    assert rib_pair["kanitlar"]["rakip_kesit_destekli_koridor"]["nervur_oldugu_dogrulanmadi"] is True
    assert rib_pair["kanitlar"]["rakip_kesit_destekli_koridor"]["fiziksel_kiris_dogrulandi"] is False


def test_uzak_kesit_etiketi_rakip_nervur_ciftine_sahiplik_vermez():
    doc = ezdxf.new()
    msp = doc.modelspace()
    layer = "BEAM"
    ribs = [
        msp.add_line((0.0, 0.0), (0.0, 0.10), dxfattribs={"layer": layer}),
        msp.add_line((0.002, 0.0), (0.002, 0.10), dxfattribs={"layer": layer}),
    ]
    msp.add_text("KB (50/32)", dxfattribs={
        "layer": layer, "insert": (0.02, 0.05), "height": 0.001,
    })
    result = kirisleri_isle(
        doc, msp, [layer], [], Ayar.olustur("cm", OlcekModeli("cm", 0.0002)),
        duzelt=False, kaynak_doc=doc, analiz_bolgesi=(-1, -1, 1, 1),
    )
    candidates = result.guvenilir_adaylar + result.belirsiz_adaylar
    rib_pair = next(item for item in candidates
                    if set(item.get("kaynak_handle", ())) == {
                        line.dxf.handle for line in ribs
                    })
    assert rib_pair["kanitlar"]["kaynak_etiket"].get("durum") != "KAYNAKTA_ESLESTI"
    assert rib_pair["guven"] == "GEOMETRIK"
    assert rib_pair["kanitlar"]["fiziksel_kiris_dogrulandi"] is False


def test_kesit_etiketinin_iki_yazili_boyutu_yon_belirsizligiyle_korunur():
    written = _etiket_olculeri_yazim_sirasi('KB03 (40/32)')
    evidence = _kesit_notu_kaniti({
        'kesit_notu': (32.0, 40.0),
        'kesit_notu_yazim_sirasi': written,
        'kesit_notu_onbasamak': 0,
    }, 40.0, OlcekModeli.standart('cm'))
    assert written == (40.0, 32.0)
    assert evidence['durum'] == 'YAZIM_HASSASIYETINDE_UYUSMAZ'
    assert evidence['alternatif_boyut_uyumu']['durum'] == 'OLCULERDEN_BIRIYLE_SAYISAL_UYUM_YON_BELIRSIZ'
    assert evidence['alternatif_boyut_uyumu']['eslesen_degerler'] == [40.0]
    assert evidence['alternatif_boyut_uyumu']['geometrik_genislik_fiziksel_kesit_genisligi_olarak_dogrulanmadi']


def test_kesit_notu_yazim_hassasiyeti_ayri_kanit_olarak_belirsiz_kalir():
    _, result = _etiketli_kiris_analizi(
        [((0, 0), (400, 0)), ((0, 30.1), (400, 30.1))],
        [('KZ01 (30/60)', (200, 15.05))],
    )
    candidate = result.guvenilir_adaylar[0]
    assert candidate['kanitlar']['kaynak_etiket']['durum'] == 'KAYNAKTA_ESLESTI'
    note = candidate['kanitlar']['kesit_notu']
    assert note['durum'] == 'YAZIM_HASSASIYETINDE_BELIRSIZ'
    assert note['not_genisligi'] == 30
    assert abs(note['geometrik_genislik'] - 30.1) < 1e-9
    assert note['mutlak_fark'] > 0
    assert note['gosterim_yarim_araligi'] == 0.5


def test_kesit_notu_yazim_araligi_disindaki_uyusmazligi_ayri_gosterir():
    _, result = _etiketli_kiris_analizi(
        [((0, 0), (400, 0)), ((0, 31), (400, 31))],
        [('KZ01 (30/60)', (200, 15.5))],
    )
    candidate = result.guvenilir_adaylar[0]
    assert candidate['kanitlar']['kaynak_etiket']['durum'] == 'KAYNAKTA_ESLESTI'
    note = candidate['kanitlar']['kesit_notu']
    assert note['durum'] == 'YAZIM_HASSASIYETINDE_UYUSMAZ'
    assert note['mutlak_fark'] == 1
    assert 'ölçü doğrulandı' not in note['gerekce'].lower()


def test_kesit_notunun_diger_boyutu_yazim_hassasiyetinde_eslesme_olarak_korunur():
    evidence = _kesit_notu_kaniti(
        {
            "metin": "KB33 (50/32)",
            "kesit_notu": (32.0, 50.0),
            "kesit_notu_yazim_sirasi": (50.0, 32.0),
            "kesit_notu_onbasamak": 0,
        },
        0.010000020265579224,
        OlcekModeli("cm", 0.0002),
    )
    assert evidence["durum"] == "YAZIM_HASSASIYETINDE_UYUSMAZ"
    assert evidence["alternatif_boyut_uyumu"]["durum"] == "OLCULERDEN_BIRIYLE_SAYISAL_UYUM_YON_BELIRSIZ"
    assert evidence["alternatif_boyut_uyumu"]["eslesen_degerler"] == [50.0]
    assert evidence["alternatif_boyut_uyumu"]["geometrik_genislik_fiziksel_kesit_genisligi_olarak_dogrulanmadi"] is True


def test_ayri_text_kiris_etiketi_ve_kesit_notu_tek_koridorda_eslesir():
    doc = ezdxf.new()
    msp = doc.modelspace()
    msp.add_line((0, 0), (400, 0), dxfattribs={'layer': 'KIRIS'})
    msp.add_line((0, 30), (400, 30), dxfattribs={'layer': 'KIRIS'})
    tag = msp.add_text('KZ01', dxfattribs={
        'layer': 'KIRIS', 'insert': (120, 16.5), 'height': 10,
    })
    note = msp.add_text('30/60', dxfattribs={
        'layer': 'KIRIS', 'insert': (120, 5), 'height': 5,
    })
    result = kirisleri_isle(
        doc, msp, ['KIRIS'], [], Ayar.olustur('cm'), duzelt=False,
        kaynak_doc=doc, analiz_bolgesi=(-10, -100, 2000, 500),
    )
    assert len(result.guvenilir_adaylar) == 1
    candidate = result.guvenilir_adaylar[0]
    assert candidate['kanitlar']['kaynak_etiket']['durum'] == 'KAYNAKTA_ESLESTI'
    assert candidate['kanitlar']['kaynak_etiket']['kaynak_handle'] == tag.dxf.handle
    section = candidate['kanitlar']['kesit_notu']
    assert section['durum'] == 'AYRI_TEXT_KESIT_NOTU_ADAYI'
    assert section['kaynak_text_handle'] == note.dxf.handle
    assert section['etiket_text_handle'] == tag.dxf.handle
    assert section['fiziksel_olcu_dogrulandi'] is False


def test_kesit_notu_genisligi_her_aday_icin_kendi_kaynak_cizgilerinden_hesaplanir():
    _, result = _etiketli_kiris_analizi(
        [
            ((0, 0), (400, 0)), ((0, 30.1), (400, 30.1)),
            ((1000, 100), (1400, 100)), ((1000, 140.2), (1400, 140.2)),
        ],
        [('KZ01 (30/60)', (200, 15.05)), ('KZ02 (40/60)', (1200, 120.1))],
    )
    by_tag = {
        item['kanitlar']['kaynak_etiket']['etiket']: item
        for item in result.guvenilir_adaylar
    }
    assert set(by_tag) == {'KZ01', 'KZ02'}
    assert abs(by_tag['KZ01']['kanitlar']['kesit_notu']['geometrik_genislik'] - 30.1) < 1e-9
    assert abs(by_tag['KZ02']['kanitlar']['kesit_notu']['geometrik_genislik'] - 40.2) < 1e-9
    assert by_tag['KZ01']['kanitlar']['kesit_notu']['mutlak_fark'] != by_tag['KZ02']['kanitlar']['kesit_notu']['mutlak_fark']


def test_coklu_kz_etiketi_tek_geometriye_belirsiz_birakilir():
    _, result = _etiketli_kiris_analizi(
        [((0, 0), (400, 0)), ((0, 30), (400, 30))],
        [('KZ01 (30/60)', (200, 15)), ('KZ02 (30/60)', (200, 15))],
    )
    assert len(result.guvenilir_adaylar) == 1
    candidate = result.guvenilir_adaylar[0]
    assert candidate['kanitlar']['kaynak_etiket']['durum'] == 'BELIRSIZ'
    assert len(candidate['kanitlar']['kaynak_etiket']['olasi_kaynak_handlelar']) == 2
    reasons = candidate['kanitlar']['kaynak_etiket']['ret_nedenleri']
    assert [reason['kod'] for reason in reasons] == ['BIRDEN_FAZLA_OLASI_ESLESME']
    assert reasons[0]['iliski_dogrulanmadi'] is True
    assert len(reasons[0]['incelenen_text_handlelari']) == 2
    assert candidate['kanitlar']['kesit_notu']['durum'] == 'KONTROL_EDILEMEDI'

    expected = [
        ('KZ01', (200, 35), 'ETIKET_SERIT_DISINDA'),
        ('KZ01', (450, 15), 'ETIKET_BOYLAM_DISINDA'),
        ('KZ01', (200, 15), 'ETIKET_YON_UYUSMAZLIGI', 90),
    ]
    for item in expected:
        label, point, code, *rotation = item
        _, rejected = _etiketli_kiris_analizi(
            [((0, 0), (400, 0)), ((0, 30), (400, 30))],
            [(label, point, *rotation)],
        )
        evidence = rejected.guvenilir_adaylar[0]['kanitlar']['kaynak_etiket']
        assert evidence['durum'] == 'BELIRSIZ'
        assert code in [reason['kod'] for reason in evidence['ret_nedenleri']]
        assert 'ETIKET_ESLESMEDI' in [reason['kod'] for reason in evidence['ret_nedenleri']]
        assert 'ETIKET_BULUNAMADI' not in [reason['kod'] for reason in evidence['ret_nedenleri']]
        record = next(reason for reason in evidence['ret_nedenleri'] if reason['kod'] == code)
        assert record['incelenen_text_handle']
        assert len(record['kaynak_line_handlelari']) == 2
        assert record['iliski_dogrulanmadi'] is True

    _, missing = _etiketli_kiris_analizi(
        [((0, 0), (400, 0)), ((0, 30), (400, 30))], [],
    )
    missing_reasons = missing.guvenilir_adaylar[0]['kanitlar']['kaynak_etiket']['ret_nedenleri']
    assert missing_reasons[0]['kod'] == 'ETIKET_BULUNAMADI'

    doc = ezdxf.new(); msp = doc.modelspace()
    msp.add_line((0, 0), (400, 0), dxfattribs={'layer': 'KIRIS'})
    msp.add_line((0, 30), (400, 30), dxfattribs={'layer': 'KIRIS'})
    msp.add_mtext('KZ03 (30/60)', dxfattribs={'layer': 'KIRIS', 'insert': (200, 15)})
    mtext_result = kirisleri_isle(
        doc, msp, ['KIRIS'], [], Ayar.olustur('cm'), duzelt=False,
        kaynak_doc=doc, analiz_bolgesi=(-10, -100, 2000, 500),
    )
    mtext_tag = mtext_result.guvenilir_adaylar[0]['kanitlar']['kaynak_etiket']
    assert mtext_tag['durum'] == 'KAYNAKTA_ESLESTI'
    assert mtext_tag['kaynak_handle']
    assert mtext_tag['etiket'] == 'KZ03'
    assert mtext_tag['insert_zinciri'] == []
    assert mtext_result.guvenilir_adaylar[0]['kanitlar']['fiziksel_kiris_dogrulandi'] is False
    assert mtext_tag['ret_nedenleri'] == []

    doc = ezdxf.new(); msp = doc.modelspace()
    msp.add_line((0, 0), (400, 0), dxfattribs={'layer': 'KIRIS'})
    msp.add_line((0, 30), (400, 30), dxfattribs={'layer': 'KIRIS'})
    block = doc.blocks.new('NESTED_KZ')
    block.add_text('KZ04 (30/60)', dxfattribs={'layer': 'KIRIS', 'insert': (200, 15)})
    msp.add_blockref('NESTED_KZ', (0, 0))
    nested_result = kirisleri_isle(
        doc, msp, ['KIRIS'], [], Ayar.olustur('cm'), duzelt=False,
        kaynak_doc=doc, analiz_bolgesi=(-10, -100, 2000, 500),
    )
    nested_tag = nested_result.guvenilir_adaylar[0]['kanitlar']['kaynak_etiket']
    assert nested_tag['durum'] == 'BELIRSIZ'
    assert nested_tag['ret_nedenleri'][0]['kod'] == 'ETIKET_BULUNAMADI'
    assert nested_tag['ret_nedenleri'][0]['desteklenen_etiket_kapsami'].endswith('INSERT_ici_etiketler_eslestirilmez')

    _, unresolved_anchor = _etiketli_kiris_analizi(
        [((0, 0), (400, 0)), ((0, 30), (400, 30))],
        [('KZ05 (30/60)', (float('nan'), 15))],
    )
    unresolved_tag = unresolved_anchor.guvenilir_adaylar[0]['kanitlar']['kaynak_etiket']
    assert unresolved_tag['durum'] == 'BELIRSIZ'
    assert unresolved_tag['ret_nedenleri'][0]['kod'] == 'KAYNAK_BAGLAMI_DOGRULANAMADI'
    assert 'ETIKET_BULUNAMADI' not in [r['kod'] for r in unresolved_tag['ret_nedenleri']]


def test_eksik_ve_gecersiz_kesit_notu_etiket_ve_geometri_eslestirmesini_yukseltmez():
    _, result = _etiketli_kiris_analizi(
        [
            ((0, 0), (400, 0)), ((0, 30), (400, 30)),
            ((1000, 100), (1400, 100)), ((1000, 130), (1400, 130)),
        ],
        [('KZ01', (200, 15)), ('KZ02 (30/abc)', (1200, 115))],
    )
    by_tag = {
        item['kanitlar']['kaynak_etiket']['etiket']: item
        for item in result.guvenilir_adaylar
    }
    assert set(by_tag) == {'KZ01', 'KZ02'}
    assert all(item['kanitlar']['kesit_notu']['durum'] == 'OLCU_NOTU_YOK' for item in by_tag.values())
    assert all(item['kanitlar']['fiziksel_kiris_dogrulandi'] is False for item in by_tag.values())


def test_kesit_notu_kaniti_json_raporunda_geriye_donuk_alanlari_korur():
    import json
    from pafta.rapor import AnalizRaporu

    _, result = _etiketli_kiris_analizi(
        [((0, 0), (400, 0)), ((0, 30.1), (400, 30.1))],
        [('KZ01 (30/60)', (200, 15.05))],
    )
    _, rejected = _etiketli_kiris_analizi(
        [((1000, 0), (1400, 0)), ((1000, 30), (1400, 30))],
        [('KZ02 (30/60)', (1200, 35))],
    )
    report = AnalizRaporu(kiris_sayisi=1, guvenilir_kiris_sayisi=1)
    report.kiris_adaylari = (result.guvenilir_adaylar + result.belirsiz_adaylar
                             + rejected.guvenilir_adaylar + rejected.belirsiz_adaylar)
    encoded = json.loads(report.to_json())
    candidate = encoded['kiris_adaylari'][0]
    assert candidate['kanitlar']['kesit_notu']['durum'] == 'YAZIM_HASSASIYETINDE_BELIRSIZ'
    assert candidate['kanitlar']['kaynak_etiket']['etiket'] == 'KZ01'
    assert candidate['kanitlar']['fiziksel_kiris_dogrulandi'] is False
    assert encoded['kiris_sayisi'] == 1
    assert encoded['guvenilir_kiris_sayisi'] == 1
    rejected_candidate = encoded['kiris_adaylari'][1]
    tag = rejected_candidate['kanitlar']['kaynak_etiket']
    assert tag['durum'] == 'BELIRSIZ'
    assert tag['ret_nedenleri'][0]['kod'] == 'ETIKET_SERIT_DISINDA'
    assert tag['ret_nedenleri'][0]['incelenen_text_handle']
    assert tag['ret_nedenleri'][0]['kaynak_line_handlelari'] == rejected_candidate['kaynak_handle']


def _ikinci_asama_analizi(lines, labels, *, birim='cm', scale=1.0, insunits=0, merkezler=None, region=None):
    """Build paired source lines and TEXT labels for the non-authoritative review pass."""
    from ezdxf.enums import TextEntityAlignment

    doc = ezdxf.new()
    doc.header['$INSUNITS'] = insunits
    msp = doc.modelspace()
    for start, end in lines:
        msp.add_line((start[0] * scale, start[1] * scale),
                     (end[0] * scale, end[1] * scale),
                     dxfattribs={'layer': 'KIRIS'})
    for spec in labels:
        text = msp.add_text(spec['text'], dxfattribs={
            'layer': spec.get('layer', 'KIRIS'),
            'insert': (spec['point'][0] * scale, spec['point'][1] * scale),
            'height': spec.get('height', 10.0) * scale,
            'rotation': spec.get('rotation', 0.0),
            'width': spec.get('width_factor', 1.0),
        })
        if spec.get('alignment') == 'MIDDLE_CENTER':
            text.set_placement(
                (spec['point'][0] * scale, spec['point'][1] * scale),
                align=TextEntityAlignment.MIDDLE_CENTER,
            )
    if region is None:
        region = (-100, -200, 2000, 1000)
    region = tuple(value * scale for value in region)
    result = kirisleri_isle(
        doc, msp, ['KIRIS'], [tuple(v * scale for v in c) for c in (merkezler or [])],
        Ayar.olustur(birim), duzelt=False, kaynak_doc=doc, analiz_bolgesi=region,
    )
    return doc, result


def _tum_kiris_adaylari(result):
    return result.guvenilir_adaylar + result.belirsiz_adaylar


def _etiket_ikinci_asama(candidate):
    return candidate['kanitlar']['kaynak_etiket']['ikinci_asama']


def test_ikinci_asama_ic_serit_etiketini_kesin_karardan_ayri_tutar():
    _, result = _ikinci_asama_analizi(
        [((0, 0), (400, 0)), ((0, 30), (400, 30))],
        [{'text': 'KZ01 (30/60)', 'point': (200, 15), 'height': 10}],
    )
    candidate = _tum_kiris_adaylari(result)[0]
    evidence = candidate['kanitlar']['kaynak_etiket']
    assert evidence['durum'] == 'KAYNAKTA_ESLESTI'
    assert evidence['etiket'].strip() == 'KZ01'
    assert evidence['ikinci_asama']['oneriler'] == []


def test_ikinci_asama_serit_disindaki_yatay_text_govdesini_oneri_yapar():
    import json
    from pafta.rapor import AnalizRaporu

    _, result = _ikinci_asama_analizi(
        [((0, 0), (400, 0)), ((0, 30), (400, 30))],
        [{'text': 'KZ01 (30/60)', 'point': (200, -5), 'height': 10}],
    )
    candidate = _tum_kiris_adaylari(result)[0]
    assert candidate['kanitlar']['kaynak_etiket']['durum'] == 'BELIRSIZ'
    second = _etiket_ikinci_asama(candidate)
    assert second['durum'] == 'ONERI_BELIRSIZ'
    assert second['oneriler'][0]['text_govdesi_seritle_kesisiyor'] is True
    assert second['oneriler'][0]['text_ankraji_serit_disinda'] is True
    assert second['oneriler'][0]['iliski_dogrulanmadi'] is True
    report = AnalizRaporu(kiris_sayisi=1)
    report.kiris_adaylari = [candidate]
    serialized = json.loads(report.to_json())['kiris_adaylari'][0]['kanitlar']['kaynak_etiket']
    assert serialized['durum'] == 'BELIRSIZ'
    assert serialized['ikinci_asama']['oneriler'][0]['fiziksel_kiris_dogrulandi'] is False
    diagnostic = serialized['ikinci_asama']['yakinlik_diagnostigi'][0]
    assert diagnostic['durum'] == 'DENEYSEL_YAKINLIK_DIAGNOSTIGI'
    assert diagnostic['esik_uygulandi'] is False
    assert diagnostic['bosluk_yukseklige_orani'] is not None


def test_ikinci_asama_serit_disindaki_dusuk_text_donusunu_ve_hizalamayi_kullanir():
    _, result = _ikinci_asama_analizi(
        [((0, 0), (0, 400)), ((30, 0), (30, 400))],
        [{'text': 'KZ01 (30/60)', 'point': (35, 200), 'height': 10, 'rotation': 90}],
    )
    candidate = _tum_kiris_adaylari(result)[0]
    suggestion = _etiket_ikinci_asama(candidate)['oneriler'][0]
    assert suggestion['metin_donus_acisi'] == 90
    assert suggestion['metin_yuksekligi_ham'] == 10
    assert suggestion['metin_hizalama'] == {'yatay': 0, 'dusey': 0}
    assert suggestion['yon_farki_derece'] == 0


def test_ikinci_asama_boyuna_siniri_asan_ankraji_metin_govdesiyle_degerlendirir():
    _, result = _ikinci_asama_analizi(
        [((0, 0), (400, 0)), ((0, 30), (400, 30))],
        [{'text': 'KZ01 (30/60)', 'point': (405, 15), 'height': 10, 'rotation': 180}],
    )
    candidate = _tum_kiris_adaylari(result)[0]
    suggestion = _etiket_ikinci_asama(candidate)['oneriler'][0]
    assert suggestion['boyuna_ankraj_farki_ham'] == 5
    assert suggestion['text_govdesi_boyuna_araligi_ham'][0] < suggestion['aday_boyuna_araligi_ham'][1]
    assert suggestion['text_govdesi_seritle_kesisiyor'] is True


def test_ikinci_asama_text_govdesi_kesisimini_ankrajdan_ayri_kaydeder():
    _, result = _ikinci_asama_analizi(
        [((0, 0), (400, 0)), ((0, 30), (400, 30))],
        [{'text': 'KZ01 (30/60)', 'point': (200, -5), 'height': 10, 'rotation': 0}],
    )
    candidate = _tum_kiris_adaylari(result)[0]
    suggestion = _etiket_ikinci_asama(candidate)['oneriler'][0]
    assert suggestion['ankraj_dik_farki_ham'] > suggestion['serit_yari_genisligi_ham']
    assert suggestion['ankraj_serit_farki_ham'] > 0
    assert suggestion['text_govdesi_aabb_wcs'] is not None
    assert suggestion['text_govdesi_kontrol_zarfi_aabb_wcs'] is not None
    assert suggestion['text_bbox_yontemi'] == 'EZDXF_TEXTPATH_KONTROL_ZARFI_YAKLASIK'
    assert suggestion['metin_yuksekligi_ham'] == 10
    assert suggestion['metin_genislik_carpani'] == 1


def test_ikinci_asama_iki_yakin_paralel_kiriste_etiketi_belirsiz_birakir():
    _, result = _ikinci_asama_analizi(
        [((0, 0), (400, 0)), ((0, 30), (400, 30)),
         ((0, 130), (400, 130)), ((0, 160), (400, 160))],
        [{'text': 'KZ01 (30/60)', 'point': (200, 80), 'height': 150, 'alignment': 'MIDDLE_CENTER'}],
    )
    candidates = _tum_kiris_adaylari(result)
    proposals = [p for c in candidates for p in _etiket_ikinci_asama(c)['oneriler']]
    assert len(candidates) == 2
    assert len(proposals) == 2
    assert {p['aday_eslesme_sayisi'] for p in proposals} == {2}
    assert all(p['durum'] == 'BIRDEN_COK_ADAY_BELIRSIZ' for p in proposals)
    assert all(c['kanitlar']['kaynak_etiket']['durum'] == 'BELIRSIZ' for c in candidates)


def test_ikinci_asama_birlesim_noktasindaki_etiketi_iki_kiris_adayina_kesin_baglamaz():
    _, result = _ikinci_asama_analizi(
        [((0, 0), (200, 0)), ((0, 30), (200, 30)),
         ((200, 0), (400, 0)), ((200, 30), (400, 30))],
        [{'text': 'KZ01 (30/60)', 'point': (200, 65), 'height': 120, 'alignment': 'MIDDLE_CENTER'}],
        merkezler=[(200, 15)],
    )
    candidates = _tum_kiris_adaylari(result)
    proposals = [p for c in candidates for p in _etiket_ikinci_asama(c)['oneriler']]
    assert len(candidates) == 2
    assert len(proposals) == 2
    assert all(p['durum'] == 'BIRDEN_COK_ADAY_BELIRSIZ' for p in proposals)
    assert all(c['kanitlar']['kaynak_etiket']['durum'] != 'KAYNAKTA_ESLESTI' for c in candidates)


def test_ikinci_asama_yanlis_yonlu_etiketi_oneriye_almaz():
    _, result = _ikinci_asama_analizi(
        [((0, 0), (400, 0)), ((0, 30), (400, 30))],
        [{'text': 'KZ01 (30/60)', 'point': (200, -5), 'height': 10, 'rotation': 90}],
    )
    candidate = _tum_kiris_adaylari(result)[0]
    assert candidate['kanitlar']['kaynak_etiket']['durum'] == 'BELIRSIZ'
    assert _etiket_ikinci_asama(candidate)['oneriler'] == []


def test_ikinci_asama_uzak_etiket_icin_oneri_uretmez():
    _, result = _ikinci_asama_analizi(
        [((0, 0), (400, 0)), ((0, 30), (400, 30))],
        [{'text': 'KZ01 (30/60)', 'point': (1600, 700), 'height': 10}],
    )
    assert _etiket_ikinci_asama(_tum_kiris_adaylari(result)[0])['oneriler'] == []


def test_ikinci_asama_tek_textin_alternatif_adaylarini_kesin_eslesme_saymaz():
    _, result = _ikinci_asama_analizi(
        [((0, 0), (400, 0)), ((0, 30), (400, 30)),
         ((0, 130), (400, 130)), ((0, 160), (400, 160))],
        [{'text': 'KZ01 (30/60)', 'point': (200, 80), 'height': 150, 'alignment': 'MIDDLE_CENTER'}],
    )
    candidates = _tum_kiris_adaylari(result)
    handles = {p['etiket_kaynak_handle'] for c in candidates for p in _etiket_ikinci_asama(c)['oneriler']}
    assert len(handles) == 1
    assert all(c['kanitlar']['kaynak_etiket']['durum'] == 'BELIRSIZ' for c in candidates)
    assert all(c['kanitlar']['fiziksel_kiris_dogrulandi'] is False for c in candidates)


def test_ikinci_asama_mm_cm_m_olceklerinde_ayni_geometrik_karari_verir():
    cases = [('cm', 1.0, 5), ('mm', 10.0, 4), ('m', 0.01, 6)]
    normalized = []
    for unit, scale, code in cases:
        _, result = _ikinci_asama_analizi(
            [((0, 0), (400, 0)), ((0, 30), (400, 30))],
            [{'text': 'KZ01 (30/60)', 'point': (200, -5), 'height': 10}],
            birim=unit, scale=scale, insunits=code,
        )
        candidate = _tum_kiris_adaylari(result)[0]
        item = _etiket_ikinci_asama(candidate)['oneriler'][0]
        normalized.append((item['durum'], item['ankraj_serit_farki_ham'] / scale,
                           item['text_govdesi_seritle_kesisiyor']))
    assert all(x[0] == 'ONERI_BELIRSIZ' and x[2] for x in normalized)
    assert max(x[1] for x in normalized) - min(x[1] for x in normalized) < 1e-9


def test_ikinci_asama_birim_celiskisinde_yalniz_ham_birim_onerisi_verir():
    _, result = _ikinci_asama_analizi(
        [((0, 0), (400, 0)), ((0, 30), (400, 30))],
        [{'text': 'KZ01 (30/60)', 'point': (200, -5), 'height': 10}],
        birim='cm', insunits=4,
    )
    candidate = _tum_kiris_adaylari(result)[0]
    evidence = candidate['kanitlar']['kaynak_etiket']
    suggestion = _etiket_ikinci_asama(candidate)['oneriler'][0]
    assert evidence['durum'] == 'BELIRSIZ'
    assert suggestion['birim_baglam']['baslik_birim_celiskisi'] is True
    assert suggestion['birim_baglam']['fiziksel_yorum'] == 'YAPILMADI'
    assert suggestion['birim_baglam']['koordinat_bazisi'] == 'HAM_DXF_BIRIMI'
    assert candidate['kanitlar']['fiziksel_kiris_dogrulandi'] is False


def test_ikinci_asama_otomatik_birim_belirsizligi_varsayimiyla_kesinlik_uretmez():
    _, result = _ikinci_asama_analizi(
        [((0, 0), (400, 0)), ((0, 30), (400, 30))],
        [{'text': 'KZ01 (30/60)', 'point': (200, -5), 'height': 10}],
        birim='cm', insunits=0,
    )
    candidate = _tum_kiris_adaylari(result)[0]
    suggestion = _etiket_ikinci_asama(candidate)['oneriler'][0]
    assert suggestion['durum'] == 'ONERI_BELIRSIZ'
    assert suggestion['birim_baglam']['baslik_birim_celiskisi'] is None
    assert suggestion['birim_baglam']['fiziksel_yorum'] == 'YAPILMADI'
    assert candidate['kanitlar']['kaynak_etiket']['durum'] != 'KAYNAKTA_ESLESTI'


def test_ikinci_asama_mevcut_kesin_eslesmeleri_ve_json_sozlesmesini_korur():
    import json
    from pafta.rapor import AnalizRaporu

    _, result = _ikinci_asama_analizi(
        [((0, 0), (400, 0)), ((0, 30), (400, 30)),
         ((1000, 0), (1400, 0)), ((1000, 30), (1400, 30))],
        [{'text': 'KZ01 (30/60)', 'point': (200, 15), 'height': 10},
         {'text': 'KZ02 (30/60)', 'point': (1200, 15), 'height': 10}],
    )
    candidates = _tum_kiris_adaylari(result)
    assert {c['kanitlar']['kaynak_etiket']['durum'] for c in candidates} == {'KAYNAKTA_ESLESTI'}
    report = AnalizRaporu(kiris_sayisi=2, guvenilir_kiris_sayisi=2)
    report.kiris_adaylari = candidates
    payload = json.loads(report.to_json())
    assert payload['kiris_sayisi'] == 2
    assert payload['guvenilir_kiris_sayisi'] == 2
    assert len(payload['kiris_adaylari']) == 2
    for item in payload['kiris_adaylari']:
        tag = item['kanitlar']['kaynak_etiket']
        assert tag['durum'] == 'KAYNAKTA_ESLESTI'
        assert 'etiket' in tag and 'kaynak_handle' in tag
        assert 'ikinci_asama' in tag
        assert item['kanitlar']['fiziksel_kiris_dogrulandi'] is False


def _ikinci_asama_kontrollu_frame(*, angle=0, station=200, offset=7, height=10,
                                 width=1, text_rotation=None, alignment=None,
                                 oblique=0, generation=0, extrusion=(0, 0, 1),
                                 scale=1, second_frame=None):
    import math
    from pafta.kiris import _ikinci_asama_etiket_kaniti, _text_aabb_wcs, _text_kontrol_zarfi_wcs

    doc = ezdxf.new()
    doc.header['$INSUNITS'] = {1: 4, 10: 4, 0.1: 6}.get(scale, 0)
    msp = doc.modelspace()
    radians = math.radians(angle)
    u = (math.cos(radians), math.sin(radians))
    n = (-u[1], u[0])
    point = (station * u[0] + offset * n[0], station * u[1] + offset * n[1])
    text = msp.add_text('KZ01 (30/60)', dxfattribs={
        'layer': 'KIRIS', 'insert': (point[0] * scale, point[1] * scale),
        'height': height * scale, 'width': width,
        'rotation': angle if text_rotation is None else text_rotation,
        'oblique': oblique, 'text_generation_flag': generation,
        'extrusion': extrusion,
    })
    if alignment == 'MIDDLE_CENTER':
        from ezdxf.enums import TextEntityAlignment
        text.set_placement(text.dxf.insert, align=TextEntityAlignment.MIDDLE_CENTER)
    elif alignment == 'ALIGNED':
        from ezdxf.enums import TextEntityAlignment
        p2 = (text.dxf.insert.x + 100 * scale * u[0], text.dxf.insert.y + 100 * scale * u[1])
        text.set_placement(text.dxf.insert, p2, TextEntityAlignment.ALIGNED)
    text_geometry = _text_kontrol_zarfi_wcs(text)
    label = {
        'etiket': 'KZ01', 'metin': text.dxf.text, 'kaynak_handle': text.dxf.handle,
        'katman': 'KIRIS', 'koordinat': tuple(text.ocs().to_wcs(text.dxf.insert))[:2],
        'aci': angle if text_rotation is None else text_rotation,
        'entity_type': 'TEXT', 'text_aabb_wcs': _text_aabb_wcs(text),
        'text_kontrol_zarfi_wcs': text_geometry,
        'yukseklik': height * scale, 'genislik_carpani': width,
        'hizalama': {'yatay': text.dxf.get('halign', 0), 'dusey': text.dxf.get('valign', 0)},
        'kesit_notu': (30.0, 60.0),
    }
    candidate = {
        'geometri': ((0.0, 0.0), (400.0 * scale * u[0], 400.0 * scale * u[1])),
        'kaynak_handle': ['L1', 'L2'],
        'kanitlar': {'kaynak_etiket': {'durum': 'BELIRSIZ'}},
    }
    frames = {0: ((0.0, 0.0), u, n, 0.0, 400.0 * scale, 15.0 * scale, 'KIRIS')}
    candidates = [candidate]
    if second_frame is not None:
        p2 = (0.0, second_frame * scale)
        candidates.append({
            'geometri': (p2, (400.0 * scale, p2[1])), 'kaynak_handle': ['L3', 'L4'],
            'kanitlar': {'kaynak_etiket': {'durum': 'BELIRSIZ'}},
        })
        frames[1] = (p2, (1.0, 0.0), (0.0, 1.0), 0.0, 400.0 * scale, 15.0 * scale, 'KIRIS')
    _ikinci_asama_etiket_kaniti(candidates, [label], frames, {},
                               (-1000 * scale, -1000 * scale, 2000 * scale, 2000 * scale),
                               doc, 'cm')
    return candidates, label


@pytest.mark.parametrize('angle', [15, 30, 45, 60])
def test_ikinci_asama_oblik_kiris_ve_donuk_text_yerel_zarfi_kullanir(angle):
    candidates, _ = _ikinci_asama_kontrollu_frame(angle=angle)
    tag = candidates[0]['kanitlar']['kaynak_etiket']
    assert tag['durum'] == 'BELIRSIZ'
    assert tag['ikinci_asama']['oneriler'][0]['durum'] == 'ONERI_BELIRSIZ'
    assert tag['ikinci_asama']['oneriler'][0]['text_bbox_yontemi'] == 'EZDXF_TEXTPATH_KONTROL_ZARFI_YAKLASIK'
    assert tag['ikinci_asama']['oneriler'][0]['fiziksel_kiris_dogrulandi'] is False


def test_ikinci_asama_oblik_textte_wcs_aabb_yapay_kesisimi_onermez():
    candidates, label = _ikinci_asama_kontrollu_frame(angle=45, offset=25)
    candidate = candidates[0]
    tag = candidate['kanitlar']['kaynak_etiket']
    # The old world-axis AABB expands across the beam strip, but the transformed
    # text control envelope remains outside it; no geometric recommendation is made.
    xmin, ymin, xmax, ymax = label['text_aabb_wcs']
    p, u, n, *_ = (0.0, 0.0), (2**-0.5, 2**-0.5), (-2**-0.5, 2**-0.5)
    old_offsets = [(x-p[0])*n[0] + (y-p[1])*n[1] for x, y in ((xmin,ymin),(xmin,ymax),(xmax,ymin),(xmax,ymax))]
    assert min(old_offsets) <= 15 and max(old_offsets) >= -15
    assert tag['ikinci_asama']['oneriler'] == []
    diagnostic = tag['ikinci_asama']['yakinlik_diagnostigi'][0]
    assert diagnostic['koridora_en_kisa_bosluk_ham'] > 0
    assert diagnostic['esik_uygulandi'] is False


def test_ikinci_asama_yakin_paralel_kirislerde_esiksiz_alternatifleri_gosterir():
    candidates, _ = _ikinci_asama_kontrollu_frame(
        angle=0, offset=21, height=20, alignment='MIDDLE_CENTER', second_frame=42,
    )
    proposals = [c['kanitlar']['kaynak_etiket']['ikinci_asama']['oneriler'] for c in candidates]
    assert len(candidates) == 2
    assert all(len(items) == 1 for items in proposals)
    assert all(item[0]['durum'] == 'BIRDEN_COK_ADAY_BELIRSIZ' for item in proposals)
    assert all(item[0]['aday_eslesme_sayisi'] == 2 for item in proposals)
    assert all(c['kanitlar']['kaynak_etiket']['durum'] == 'BELIRSIZ' for c in candidates)


def test_ikinci_asama_yakinlik_orani_olcekten_bagimsiz_tanisal_veridir():
    values = []
    for scale in (0.1, 1.0, 10.0):
        candidates, _ = _ikinci_asama_kontrollu_frame(scale=scale, offset=20, height=10)
        diagnostic = candidates[0]['kanitlar']['kaynak_etiket']['ikinci_asama']['yakinlik_diagnostigi'][0]
        values.append(diagnostic['bosluk_yukseklige_orani'])
        assert diagnostic['esik_uygulandi'] is False
        assert diagnostic['durum'] == 'DENEYSEL_YAKINLIK_DIAGNOSTIGI'
        assert diagnostic['birim_baglam']['koordinat_bazisi'] == 'HAM_DXF_BIRIMI'
        assert diagnostic['birim_baglam']['fiziksel_yorum'] == 'YAPILMADI'
        assert candidates[0]['kanitlar']['kaynak_etiket']['ikinci_asama']['oneriler'] == []
    assert max(values) - min(values) < 1e-9


def test_ikinci_asama_width_oblique_mirror_ve_alignment_metni_geometriye_katar():
    plain, _ = _ikinci_asama_kontrollu_frame(width=1, offset=7)
    styled, _ = _ikinci_asama_kontrollu_frame(
        width=1.8, offset=7, oblique=12, generation=2, alignment='MIDDLE_CENTER',
    )
    a = plain[0]['kanitlar']['kaynak_etiket']['ikinci_asama']['oneriler'][0]
    b = styled[0]['kanitlar']['kaynak_etiket']['ikinci_asama']['oneriler'][0]
    assert a['text_govdesi_boyuna_araligi_ham'] != b['text_govdesi_boyuna_araligi_ham']
    assert a['text_govdesi_dik_araligi_ham'] != b['text_govdesi_dik_araligi_ham']


def test_ikinci_asama_align_pointli_aligned_text_donusumu_kullanir():
    candidates, _ = _ikinci_asama_kontrollu_frame(alignment='ALIGNED')
    tag = candidates[0]['kanitlar']['kaynak_etiket']
    assert tag['ikinci_asama']['oneriler']
    assert tag['ikinci_asama']['oneriler'][0]['metin_hizalama']['yatay'] == 3


def test_ikinci_asama_egrik_ocs_texti_guvenle_cozulemeyince_atlar():
    candidates, label = _ikinci_asama_kontrollu_frame(extrusion=(0.1, 0, 0.995))
    assert label['text_kontrol_zarfi_wcs'] is None
    assert candidates[0]['kanitlar']['kaynak_etiket']['ikinci_asama']['oneriler'] == []


def _diger_adaylar(candidates, index, entry):
    """The pre-2.0 ``diger_degerlendirilen_adaylar`` of ``entry``, rebuilt from the report alone."""
    rebuilt = []
    for other_index, candidate in enumerate(candidates):
        if other_index == index:
            continue
        stage = candidate['kanitlar']['kaynak_etiket'].get('ikinci_asama', {})
        for other in stage.get('yakinlik_diagnostigi', []):
            if other['etiket_sira_no'] == entry['etiket_sira_no']:
                rebuilt.append({
                    'kaynak_line_handlelari': other['kaynak_line_handlelari'],
                    'koridora_en_kisa_bosluk_ham': other['koridora_en_kisa_bosluk_ham'],
                    'bosluk_yukseklige_orani': other['bosluk_yukseklige_orani'],
                    'govde_zarfi_kesisiyor': other['koridora_en_kisa_bosluk_ham'] == 0,
                })
    return rebuilt


def test_ikinci_asama_kz17_gibi_bir_aday_onerisi_diger_adayi_silmez():
    candidates, _ = _ikinci_asama_kontrollu_frame(offset=7, second_frame=80)
    first, second = [c['kanitlar']['kaynak_etiket']['ikinci_asama'] for c in candidates]
    assert len(first['oneriler']) == 1
    assert second['oneriler'] == []
    first_diag = first['yakinlik_diagnostigi'][0]
    second_diag = second['yakinlik_diagnostigi'][0]
    assert first_diag['govde_zarfi_kesisen_aday_sayisi'] == 1
    assert second_diag['govde_zarfi_kesisen_aday_sayisi'] == 1
    # Schema 2.0: the other candidate is counted, not copied; its own entry for the same label
    # (same etiket_sira_no) carries its handles and gap.
    assert first_diag['diger_degerlendirilen_aday_sayisi'] == 1
    assert second_diag['diger_degerlendirilen_aday_sayisi'] == 1
    assert 'diger_degerlendirilen_adaylar' not in first_diag
    assert first_diag['etiket_sira_no'] == second_diag['etiket_sira_no']
    assert _diger_adaylar(candidates, 0, first_diag) == [
        {'kaynak_line_handlelari': ['L3', 'L4'], 'koridora_en_kisa_bosluk_ham': second_diag['koridora_en_kisa_bosluk_ham'],
         'bosluk_yukseklige_orani': second_diag['bosluk_yukseklige_orani'], 'govde_zarfi_kesisiyor': False}]
    assert second_diag['koridora_en_kisa_bosluk_ham'] > 0
    assert [o['kaynak_line_handlelari'] for o in _diger_adaylar(candidates, 1, second_diag)] == [['L1', 'L2']]
    assert candidates[0]['kanitlar']['kaynak_etiket']['durum'] == 'BELIRSIZ'
    assert candidates[1]['kanitlar']['kaynak_etiket']['durum'] == 'BELIRSIZ'


def test_kiris_cakisma_esigi_olcek_modeliyle_fiziksel_geometriyi_korur():
    def analyze(scale, width, length):
        doc = ezdxf.new()
        msp = doc.modelspace()
        first = msp.add_line((0, 0), (length, 0), dxfattribs={"layer": "KIRIS"})
        second = msp.add_line((0, width), (length, width), dxfattribs={"layer": "KIRIS"})
        result = kirisleri_isle(
            doc, msp, ["KIRIS"], [], Ayar.olustur("cm", scale), duzelt=False
        )
        return result, {first.dxf.handle, second.dxf.handle}

    physical = analyze(OlcekModeli.standart("cm"), 25.0, 100.0)
    scaled = analyze(OlcekModeli.acik_kalibrasyon("cm", 0.0002), 0.005, 0.02)

    for result, handles in (physical, scaled):
        assert result.cakisik_silinen_sayisi == 0
        assert len(result.guvenilir_adaylar) == 1
        assert set(result.guvenilir_adaylar[0]["kaynak_handle"]) == handles


def test_coklu_paralel_kose_konturu_kiris_diye_kesinlestirilmez_ama_kaynak_kirisi_korunur():
    doc = ezdxf.new()
    msp = doc.modelspace()
    rails = [
        msp.add_line((0, 0), (10, 0), dxfattribs={"layer": "PENC3"}),
        msp.add_line((1, 1), (9, 1), dxfattribs={"layer": "PENC3"}),
    ]
    branches = [
        msp.add_line((10, 0), (10, 8), dxfattribs={"layer": "PENC3"}),
        msp.add_line((9, 1), (9, 8), dxfattribs={"layer": "PENC3"}),
    ]
    candidate = {
        "geometri": ((1, 0.5), (9, 0.5)),
        "kaynak_handle": [line.dxf.handle for line in rails],
        "analiz_handle": [line.dxf.handle for line in rails],
        "guven": "GEOMETRIK",
        "kanitlar": {"kaynak_etiket": {"durum": "BELIRSIZ"}},
    }
    reliable, uncertain = [candidate], []
    _baglamsal_kiris_siniflandir(
        msp, reliable, uncertain, ["PENC3"], 1e-8, lambda handle: handle
    )
    assert reliable == []
    assert uncertain == [candidate]
    assert candidate["guven"] == "BELIRSIZ"
    assert candidate["geometri_turu"] == "DIS_CEVRE_KONTURU_BELIRSIZ"
    evidence = candidate["kanitlar"]["baglamsal_geometri"]["kaynak_tanigi"][0]
    assert set(evidence["parallel_rail_handles"]) == {line.dxf.handle for line in rails}
    assert set(evidence["corner_continuation_handles"]) == {line.dxf.handle for line in branches}

    # A unique source K label protects a genuine perimeter beam from the
    # contextual warning being used as an automatic rejection.
    protected = {
        "geometri": candidate["geometri"],
        "kaynak_handle": candidate["kaynak_handle"],
        "analiz_handle": candidate["analiz_handle"],
        "guven": "GEOMETRIK",
        "kanitlar": {"kaynak_etiket": {"durum": "KAYNAKTA_ESLESTI"}},
    }
    reliable, uncertain = [protected], []
    _baglamsal_kiris_siniflandir(
        msp, reliable, uncertain, ["PENC3"], 1e-8, lambda handle: handle
    )
    assert reliable == [protected]
    assert protected["baglamsal_sinif"] == "KIRIS_ADAYI_DIS_CEVRE_KONTURUNDA"


def test_hatıl_kesit_notu_ile_uyumlu_cift_normal_kiristen_ayri_belirsiz_kalir():
    doc = ezdxf.new()
    msp = doc.modelspace()
    a = msp.add_line((0, -0.1), (10, -0.1), dxfattribs={"layer": "PENC3"})
    b1 = msp.add_line((0, 0.1), (5, 0.1), dxfattribs={"layer": "PENC3"})
    b2 = msp.add_line((5, 0.1), (10, 0.1), dxfattribs={"layer": "PENC3"})
    note = msp.add_text("HATIL (20/60)", dxfattribs={"layer": "PENC3", "height": 0.1})
    note.dxf.insert = (5, 0, 0)
    candidate = {
        "geometri": ((0, 0), (10, 0)),
        "kaynak_handle": [a.dxf.handle, b1.dxf.handle, b2.dxf.handle],
        "analiz_handle": [a.dxf.handle, b1.dxf.handle, b2.dxf.handle],
        "guven": "GEOMETRIK",
        "kanitlar": {"kaynak_etiket": {"durum": "BELIRSIZ"}},
    }
    reliable, uncertain = [candidate], []

    _baglamsal_kiris_siniflandir(
        msp, reliable, uncertain, ["PENC3"], 1e-6, lambda handle: handle,
        olcek_modeli=OlcekModeli.acik_kalibrasyon("cm", 0.01),
    )

    assert reliable == []
    assert uncertain == [candidate]
    assert candidate["baglamsal_sinif"] == "HATIL_ADAYI_NORMAL_KAT_KIRISINDEN_AYRI"
    assert candidate["kanitlar"]["hatil_baglam"]["kaynak_handle"] == note.dxf.handle
    assert candidate["kanitlar"]["hatil_baglam"]["kesit_uyumu"]["durum"] == "SAYISAL_TAM_UYUM"
    # The two upper fragments produce the same geometric width; report one
    # unique width value rather than counting source fragments as alternatives.
    widths = candidate["kanitlar"]["hatil_baglam"]["sinir_genislik_alternatifleri_ham"]
    assert len(widths) == 1
    assert math.isclose(widths[0], 0.2, rel_tol=0, abs_tol=1e-12)
    assert candidate["fiziksel_tur"] == "BELIRSIZ"


def test_duzenli_riserler_ve_merdiven_notu_geometriyi_merdiven_baglaminda_tutar():
    doc = ezdxf.new()
    msp = doc.modelspace()
    boundaries = [
        msp.add_line((0, 0), (10, 0), dxfattribs={"layer": "PENC3"}),
        msp.add_line((0, 1), (10, 1), dxfattribs={"layer": "PENC3"}),
    ]
    risers = [msp.add_line((x, 0), (x, 3), dxfattribs={"layer": "PENC3"})
              for x in (1, 3, 5, 7, 9)]
    note = msp.add_text("STAIR DETAIL", dxfattribs={"layer": "NOTES", "height": 0.1})
    note.dxf.insert = (0, 1.5, 0)
    candidate = {
        "geometri": ((0, .5), (10, .5)),
        "kaynak_handle": [line.dxf.handle for line in boundaries],
        "analiz_handle": [line.dxf.handle for line in boundaries],
        "guven": "GEOMETRIK",
        "kanitlar": {"kaynak_etiket": {"durum": "BELIRSIZ"}},
    }
    reliable, uncertain = [candidate], []
    _baglamsal_kiris_siniflandir(
        msp, reliable, uncertain, ["PENC3"], 1e-8, lambda handle: handle
    )
    assert reliable == []
    assert uncertain == [candidate]
    assert candidate["geometri_turu"] == "MERDIVEN_ILISKILI_BELIRSIZ"
    context = candidate["kanitlar"]["baglamsal_geometri"]
    assert context["riser_patterns"][0]["riser_count"] == len(risers)
    assert context["stair_note_evidence"][0]["handle"] == note.dxf.handle
    assert candidate["fiziksel_tur"] == "BELIRSIZ"


def test_section_title_inside_detached_parallel_candidate_cluster_separates_section_geometry():
    doc = ezdxf.new()
    msp = doc.modelspace()
    reliable, uncertain = [], []
    candidates = []
    for center_y in (2.0, 4.0, 6.0):
        lower = msp.add_line((0, center_y - 0.05), (1, center_y - 0.05),
                             dxfattribs={"layer": "PENC3"})
        upper = msp.add_line((0, center_y + 0.05), (1, center_y + 0.05),
                             dxfattribs={"layer": "PENC3"})
        candidate = {
            "geometri": ((0, center_y), (1, center_y)),
            "kaynak_handle": [lower.dxf.handle, upper.dxf.handle],
            "analiz_handle": [lower.dxf.handle, upper.dxf.handle],
            "guven": "GEOMETRIK",
            "kanitlar": {"kaynak_etiket": {"durum": "BELIRSIZ"}},
        }
        reliable.append(candidate)
        candidates.append(candidate)
    title = msp.add_text("B-B KESITI", dxfattribs={"layer": "NOTES", "height": 0.1})
    title.dxf.insert = (0.5, 4.0, 0)

    _baglamsal_kiris_siniflandir(
        msp, reliable, uncertain, ["PENC3"], 1e-6, lambda handle: handle,
        support_centers=[(2, 0), (2, 8)],
    )

    assert reliable == []
    assert uncertain == candidates
    assert all(item["geometri_turu"] == "KESIT_CIZIMI_GEOMETRISI_BELIRSIZ" for item in candidates)
    for item in candidates:
        evidence = item["kanitlar"]["baglamsal_geometri"]
        assert evidence["annotation_handle"] == title.dxf.handle
        assert evidence["cluster_candidate_count"] == 3
        assert item["ana_plan_kirisi_adayi"] is False
        assert item["algorithm_prediction_is_ground_truth"] is False
        assert len(item["kaynak_handle"]) == 2


def test_etiketli_kiris_kiris_l_baglantisi_temas_zarfiyla_dis_cevre_vetosunu_asar():
    from pafta.kiris import _baglamsal_kiris_siniflandir

    doc = ezdxf.new()
    msp = doc.modelspace()
    # K207-like horizontal member: the two source rails terminate at
    # different stations around the corner.
    a1 = msp.add_line((0, .010), (.100, .010), dxfattribs={"layer": "PENC3"})
    a2 = msp.add_line((0, .005), (.100, .005), dxfattribs={"layer": "PENC3"})
    # K212-like vertical member: its inner rail extends farther than its outer
    # rail. The axes miss at their centerlines but their real boundary-width
    # envelopes meet at an L corner; no carrier polygon is present.
    b1 = msp.add_line((.100, .010), (.100, .050), dxfattribs={"layer": "PENC3"})
    b2 = msp.add_line((.105, .005), (.105, .050), dxfattribs={"layer": "PENC3"})
    first = {
        "geometri": ((0, .0075), (.100, .0075)),
        "kaynak_handle": [a1.dxf.handle, a2.dxf.handle],
        "analiz_handle": [a1.dxf.handle, a2.dxf.handle],
        "guven": "GEOMETRIK",
        "kanitlar": {"kaynak_etiket": {"durum": "KAYNAKTA_ESLESTI",
                                           "etiket": "K207", "kaynak_handle": "TAG207"}},
    }
    second = {
        "geometri": ((.1025, .0075), (.1025, .050)),
        "kaynak_handle": [b1.dxf.handle, b2.dxf.handle],
        "analiz_handle": [b1.dxf.handle, b2.dxf.handle],
        "guven": "BELIRSIZ",
        "kanitlar": {"kaynak_etiket": {
            "durum": "BELIRSIZ",
            "ikinci_asama": {"oneriler": [{
                "etiket": "K212", "etiket_kaynak_handle": "TAG212",
                "text_govdesi_seritle_kesisiyor": True,
                "kesit_notu": [25, 60],
                "boyuna_ankraj_farki_ham": .001,
            }]},
        }},
    }
    reliable, uncertain = [first], [second]

    _baglamsal_kiris_siniflandir(
        msp, reliable, uncertain, ["PENC3"], .0002, lambda handle: handle,
    )

    assert second in reliable and second not in uncertain
    assert second["guven"] == "GEOMETRIK"
    assert second["geometri_turu"] == "KIRIS_KIRISE_L_BAGLANTI_ADAYI"
    evidence = second["kanitlar"]["kiris_kirise_baglanti"][0]
    assert evidence["etiketler"] == ["K207", "K212"]
    assert evidence["baglanti_turu"] == "L"
    assert evidence["geometrik_kanit_seviyesi"] == "ADAY"
    assert evidence["ortak_sinir_fiziksel_olarak_dogrulandi"] is False
    assert evidence["temas_konumu_tanimi"].startswith("IKI_KIRIS_EKSEN_KESISIMI")
    assert evidence["fiziksel_mesnet_dogrulandi"] is False
    assert evidence["statik_yeterlilik_degerlendirildi"] is False
    assert set(evidence["kiris_sinir_handlelari"][1]) == {b1.dxf.handle, b2.dxf.handle}


def test_ucgen_hatch_ve_coklu_capli_donati_notu_kucuk_geometriyi_detay_adayi_tutar():
    from pafta.kiris import _baglamsal_kiris_siniflandir

    doc = ezdxf.new()
    msp = doc.modelspace()
    boundary = msp.add_line((0, 0), (0, .01), dxfattribs={"layer": "PENC3"})
    other = msp.add_line((.008, 0), (.008, .01), dxfattribs={"layer": "PENC3"})
    hatch = msp.add_hatch(dxfattribs={"layer": "PENC2", "pattern_name": "ANSI31"})
    hatch.paths.add_polyline_path([(0, 0), (0, .01), (.008, 0)], is_closed=True)
    notes = []
    for point in ((.002, .004), (.004, .005)):
        note = msp.add_text("2ƒ12", dxfattribs={"layer": "PENC2", "height": .001})
        note.dxf.insert = (point[0], point[1], 0)
        notes.append(note)
    candidate = {
        "geometri": ((.004, 0), (.004, .01)),
        "kaynak_handle": [boundary.dxf.handle, other.dxf.handle],
        "analiz_handle": [boundary.dxf.handle, other.dxf.handle],
        "guven": "GEOMETRIK",
        "kanitlar": {"kaynak_etiket": {"durum": "BELIRSIZ"}},
    }
    original_geometry = candidate["geometri"]
    reliable, uncertain = [candidate], []

    _baglamsal_kiris_siniflandir(
        msp, reliable, uncertain, ["PENC3"], .0001, lambda handle: handle,
    )

    assert reliable == [] and uncertain == [candidate]
    assert candidate["geometri"] == original_geometry
    evidence = candidate["kanitlar"]["donati_detayi_baglam"]
    assert evidence["hatch_evidence"][0]["handle"] == hatch.dxf.handle
    assert evidence["hatch_evidence"][0]["closed_boundary_cycle"] is True
    assert {item["handle"] for item in evidence["reinforcement_annotation_evidence"]} == {
        note.dxf.handle for note in notes
    }
    assert candidate["fiziksel_tur"] == "BELIRSIZ"
    assert candidate["ana_plan_kirisi_adayi"] is False


def test_kiris_baglanti_genisligi_kismi_dxf_entity_kaydini_guvenle_atlar():
    from pafta.kiris import _beam_candidate_width

    class PartiallyMaterializedLine:
        def dxftype(self):
            return "LINE"

    class EntityDB:
        def get(self, handle):
            assert handle == "broken-proxy"
            return PartiallyMaterializedLine()

    class Drawing:
        entitydb = EntityDB()

    class ModelSpace:
        doc = Drawing()

    candidate = {
        "geometri": ((0.0, 0.0), (1.0, 0.0)),
        "analiz_handle": ["broken-proxy"],
    }

    assert _beam_candidate_width(candidate, ModelSpace()) == 0.0


def _p047_t_birlesimi():
    """P047 (1/50 paper metres): a vertical beam with a beam framing in from
    the left. The near rail has a T gap; the far rail is two LINEs that
    overlap by the crossing width, so no endpoint is shared."""
    return [
        ((0.21488, 0.52117), (0.21488, 0.54119)),   # near rail, above the gap
        ((0.21488, 0.44195), (0.21488, 0.51617)),   # near rail, below the gap
        ((0.21988, 0.51617), (0.21988, 0.54119)),   # far rail, upper piece
        ((0.21988, 0.44195), (0.21988, 0.52117)),   # far rail, lower piece (overlaps)
        ((0.12000, 0.51617), (0.21488, 0.51617)),   # crossing member rails
        ((0.12000, 0.52117), (0.21488, 0.52117)),
    ]


def _bul(segments, layers=None):
    doc = ezdxf.new(); msp = doc.modelspace()
    layers = layers or ["BEAM"] * len(segments)
    entities = [msp.add_line(a, b, dxfattribs={"layer": layer}) for (a, b), layer in zip(segments, layers)]
    result = _parcalari_ve_ciftleri_bul(
        segments, [[e.dxf.handle] for e in entities],
        Ayar.olustur("cm", OlcekModeli("cm", 0.0002)),
        [(0.21738, 0.5482), (0.21738, 0.4385)],
        destek_cizgileri=[(a, b, e.dxf.handle, e.dxf.layer) for (a, b), e in zip(segments, entities)],
        cizgi_katmanlari=layers,
    )
    return entities, result


def test_t_birlesiminde_ustuste_binen_karsi_sinir_tek_kiris_olur():
    entities, (axes, sources, remaining, _, _) = _bul(_p047_t_birlesimi())
    vertical = {e.dxf.handle for e in entities[:4]}
    match = [axis for axis, source in zip(axes, sources) if set(source) == vertical]
    assert len(match) == 1
    (x0, y0), (x1, y1) = match[0]
    assert x0 == pytest.approx(0.21738) and x1 == pytest.approx(0.21738)
    assert sorted((y0, y1)) == [pytest.approx(0.44195), pytest.approx(0.54119)]
    assert not any(set(group[2]) & {0, 1, 2, 3} for group in remaining)


def test_kiris_genisliginden_uzun_ortusme_tek_sinir_sayilmaz():
    # Overlap of 0.03 raw (150 cm) is longer than any beam width: two source
    # observations that need other evidence, as before.
    segments = [((0.0, 0.0), (0.0, 0.06)), ((0.0, 0.03), (0.0, 0.10))]
    _, (axes, _, remaining, _, _) = _bul(segments)
    assert axes == []
    assert len(remaining) == 2


def test_t_birlesimi_ustuste_parcalar_farkli_katmanda_birlesmez():
    segments = _p047_t_birlesimi()
    layers = ["BEAM", "BEAM", "BEAM", "AUX", "BEAM", "BEAM"]
    entities, (axes, sources, _, _, _) = _bul(segments, layers)
    vertical = {e.dxf.handle for e in entities[:4]}
    assert not any(set(source) == vertical for source in sources)
