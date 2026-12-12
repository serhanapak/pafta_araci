import ezdxf
import pytest

from pafta.birim import BirimBelirsizHatasi
from pafta.kat import KatPaftasi
from pafta.kolon import kolonlari_isle


def test_bolge_kolon_kiris_perde_aks_ve_siniri_kesen_nesneleri_ayirir(tmp_path):
    doc = ezdxf.new()
    m = doc.modelspace()
    for x in (50, 1050):
        m.add_lwpolyline([(x-20,30),(x+20,30),(x+20,70),(x-20,70)], close=True, dxfattribs={"layer":"KOLON"})
        m.add_line((x-20,100),(x+20,100), dxfattribs={"layer":"KIRIS"})
        m.add_line((x-20,150),(x+20,150), dxfattribs={"layer":"PERDE"})
        m.add_line((x,0),(x,200), dxfattribs={"layer":"AKS"})
    m.add_line((190,100),(210,100), dxfattribs={"layer":"KIRIS"})
    source = tmp_path / 'girdi.dxf'; output = tmp_path / 'sonuc.dxf'; doc.saveas(source)
    before = source.read_bytes()
    kp = KatPaftasi(source, birim_zorla='mm', analiz_bolgesi=(0,0,200,200))
    report = kp.temizle(output)
    assert report.kolon_sayisi == 1
    assert report.kiris_sayisi == 1
    # Tek bir PERDE katmanı LINE'ı yalnızca sınır gözlemidir; tek başına
    # kapalı perde geometrisi veya fiziksel perde adedi kanıtlamaz.
    assert report.perde_sayisi == 0
    assert report.perde_cizgi_siniri_kaydi_sayisi == 1
    assert report.analiz_bolgesi == (0,0,200,200)
    assert report.bolge_politikasi == 'tam_icerme'
    assert report.bolge_nesneleri['dislanma_nedenleri']['siniri_kesen'] == 1
    axis = kp.aks_uret(tmp_path/'aks.dxf')
    assert axis.dusey_aks_sayisi == 1
    assert axis.aks_kaynagi == 'kaynak'
    assert source.read_bytes() == before
    with pytest.raises(ValueError, match='ayrı bir yol belirtin'):
        kp.temizle()


def test_bolge_uyeligi_baglantili_kiris_dikey_agi_ve_kaynak_akslarla_atanir():
    from types import SimpleNamespace
    from pafta.profil import _assign_structural_plan_memberships, _attach_region_proposal_observations

    verticals = []
    beams = []
    proposal_handles = set()
    pairs = [[f'B{index}A', f'B{index}B'] for index in range(3)]
    for index in range(3):
        vh = f'V{index}'
        pair = pairs[index]
        proposal_handles.update((vh, *pair))
        verticals.append({
            'kaynak_handle': vh,
            'kaynak_semantik_kaniti': {'etiket': f'S{index + 1}', 'etiket_handle': f'VT{index}'},
            'tasiyici_baglanti_kanitlari': [
                {'kaynak_handleleri': pairs[edge], 'relation': 'CENTERLINE_TOUCHES_SOURCE_OUTLINE'}
                for edge in ({0} if index == 0 else {index - 1, index})
            ],
        })
        beams.append({
            'kaynak_handle': pair, 'guven': 'GEOMETRIK',
            'kanitlar': {'kaynak_etiket': {
                'durum': 'KAYNAKTA_ESLESTI', 'etiket': f'KZ{index + 1}',
                'kaynak_handle': f'BT{index}',
            }},
        })
    proposal = {
        'proposal_id': 'plan-1', 'wcs_extent_raw': [0, 0, 300, 300],
        'source_handles': sorted(proposal_handles), 'context_evidence': [],
        'algorithmic_membership': {'status': 'INSUFFICIENT_CORROBORATING_EVIDENCE'},
    }
    proposal_report = {'proposals': [proposal]}
    report = SimpleNamespace(dikey_elemanlar=verticals, kiris_adaylari=beams,
                             kaynak_akslar=[
                                 {'yon': 'D', 'koordinat': 0, 'baslangic': 0, 'bitis': 300},
                                 {'yon': 'Y', 'koordinat': 100, 'baslangic': 0, 'bitis': 300},
                             ])
    roles = {'KOLON': ['COLUMN'], 'KIRIS': ['BEAM']}
    _assign_structural_plan_memberships(proposal_report, report, {}, roles, (0, 0, 300, 300))
    membership = proposal['algorithmic_membership']
    assert membership['status'] == 'ALGORITHMIC_MAIN_PLAN_MEMBERSHIP_ASSIGNED'
    assert proposal_report['automatic_memberships_created'] == 1
    assert membership['region_type'] == 'MAIN_PLAN'
    assert len(membership['member_source_handles']) == 9
    assert membership['is_human_verified'] is False
    assert membership['physical_scale_inferred'] is False

    linked = {'kaynak_handle': 'V0'}
    unrelated = {'kaynak_handle': 'NOT_IN_CONNECTED_GRAPH'}
    _attach_region_proposal_observations([linked, unrelated], proposal_report)
    assert linked['spatial_region_observation']['algorithmic_region_type'] == 'MAIN_PLAN'
    assert unrelated['spatial_region_observation']['algorithmic_region_type'] is None


def test_bolge_uyeligi_detay_basligi_veya_baglanti_kaniti_celiskisinde_atanmaz():
    from types import SimpleNamespace
    from pafta.profil import _assign_structural_plan_memberships

    verticals = []
    beams = []
    handles = set()
    pairs = [[f'B{index}A', f'B{index}B'] for index in range(3)]
    for index in range(3):
        vh = f'V{index}'; pair = pairs[index]
        handles.update((vh, *pair))
        verticals.append({
            'kaynak_handle': vh,
            'kaynak_semantik_kaniti': {'etiket': f'S{index + 1}'},
            'tasiyici_baglanti_kanitlari': [
                {'kaynak_handleleri': pairs[edge], 'relation': 'CENTERLINE_TOUCHES_SOURCE_OUTLINE'}
                for edge in ({0} if index == 0 else {index - 1, index})
            ],
        })
        beams.append({'kaynak_handle': pair, 'guven': 'GEOMETRIK', 'kanitlar': {
            'kaynak_etiket': {'durum': 'KAYNAKTA_ESLESTI', 'etiket': f'KZ{index + 1}'},
        }})
    proposal = {
        'proposal_id': 'detail-1', 'wcs_extent_raw': [0, 0, 300, 300],
        'source_handles': sorted(handles),
        'context_evidence': [{'context': 'KESIT_VEYA_DETAY', 'association': 'NEAREST_GROUP_ONLY'}],
        'algorithmic_membership': {'status': 'INSUFFICIENT_CORROBORATING_EVIDENCE'},
    }
    report = SimpleNamespace(dikey_elemanlar=verticals, kiris_adaylari=beams,
                             kaynak_akslar=[{'yon': 'D', 'koordinat': 0,
                                             'baslangic': 0, 'bitis': 300}])
    _assign_structural_plan_memberships(
        {'proposals': [proposal]}, report, {},
        {'KOLON': ['COLUMN'], 'KIRIS': ['BEAM']}, (0, 0, 300, 300),
    )
    assert proposal['algorithmic_membership']['status'] == 'INSUFFICIENT_CORROBORATING_EVIDENCE'


def test_insert_dizi_donus_ve_katman_dunyada_tam_icerme(tmp_path):
    doc = ezdxf.new()
    b = doc.blocks.new('B')
    h = b.add_hatch(dxfattribs={'layer':'0'})
    h.paths.add_polyline_path([(-10,-20),(10,-20),(10,20),(-10,20)],is_closed=True)
    ins = doc.modelspace().add_blockref('B',(100,100),dxfattribs={'layer':'S-COLS','rotation':90,'xscale':-2,'yscale':2,'column_count':2,'column_spacing':200})
    source = tmp_path/'insert.dxf'; doc.saveas(source)
    kp = KatPaftasi(source, birim_zorla='mm', analiz_bolgesi=(50,50,150,150))
    r = kolonlari_isle(kp.doc,kp.msp,['S-COLS'],kp.ayar,duzelt=False)
    assert len(r.kolonlar) == 1
    assert r.kolonlar[0].merkez == pytest.approx((100,100))
    assert (r.kolonlar[0].kisa_kenar,r.kolonlar[0].uzun_kenar) == pytest.approx((40,80))
    assert kp.bolge_bilgisi['dislanan_turler']['HATCH'] == 1
    assert len(doc.blocks.get('B')) == 1 and ins.dxf.column_count == 2


def test_bolge_kopyasi_katman_linetype_yazi_dimstyle_ve_header_metadata_korur():
    from pafta.bolge import bolge_belgesi_olustur

    doc = ezdxf.new()
    doc.header["$INSUNITS"] = 5
    doc.header["$MEASUREMENT"] = 1
    doc.header["$LUPREC"] = 4
    doc.linetypes.new("SCA_DASH", dxfattribs={"pattern": [0.8, 0.5, -0.3]})
    doc.styles.new("SCA_TEXT", dxfattribs={"font": "txt.shx"})
    doc.dimstyles.new("SCA_DIM", dxfattribs={"dimtxsty": "SCA_TEXT", "dimscale": 2})
    doc.layers.new("KIRIS", dxfattribs={"color": 3, "linetype": "SCA_DASH", "lineweight": 35})
    line = doc.modelspace().add_line((10, 10), (90, 10), dxfattribs={"layer": "KIRIS"})

    isolated, report = bolge_belgesi_olustur(doc, (0, 0, 100, 100), {"KIRIS": ["KIRIS"]})

    assert isolated.layers.get("KIRIS").dxf.color == 3
    assert isolated.layers.get("KIRIS").dxf.linetype == "SCA_DASH"
    assert isolated.layers.get("KIRIS").dxf.lineweight == 35
    assert isolated.linetypes.has_entry("SCA_DASH")
    assert isolated.styles.has_entry("SCA_TEXT")
    assert isolated.dimstyles.has_entry("SCA_DIM")
    assert isolated.header["$INSUNITS"] == 5
    assert isolated.header["$MEASUREMENT"] == 1
    assert isolated.header["$LUPREC"] == 4
    copied = next(iter(isolated.modelspace()))
    assert copied.dxf.handle in isolated._bolge_kaynak_handle
    assert isolated._bolge_kaynak_handle[copied.dxf.handle] == line.dxf.handle
    assert report["kopyalanan_katman_tablolari"] == ["layers", "linetypes", "styles", "dimstyles"]


def test_bolge_kopyasi_dimstyle_ok_ucu_blok_bagimliligini_korur(tmp_path):
    from pafta.bolge import bolge_belgesi_olustur

    doc = ezdxf.new("R2018")
    arrow = doc.blocks.new("_Oblique")
    arrow.add_line((0, 0), (1, 1))
    style = doc.dimstyles.new("SCA_ARROW")
    style.dxf.dimblk = "_Oblique"
    doc.modelspace().add_line((0, 0), (100, 100), dxfattribs={"layer": "KIRIS"})

    isolated, report = bolge_belgesi_olustur(doc, (-1, -1, 101, 101), {"KIRIS": ["KIRIS"]})
    output = tmp_path / "region-with-dimstyle-arrow.dxf"
    isolated.saveas(output)
    reopened = ezdxf.readfile(output)

    assert "_Oblique" in reopened.blocks
    assert reopened.dimstyles.get("SCA_ARROW").dxf.dimblk == "_Oblique"
    assert report["kopyalanan_dimstyle_bloklari"] == ["_Oblique"]
    assert report["aktarilmayan_bilgiler"]


def test_bolge_birim_kaniti_degil_ve_sinirlari_dogrulanir(tmp_path):
    doc = ezdxf.new(); doc.header['$INSUNITS'] = 4
    for i in range(5):
        x = i*1000
        doc.modelspace().add_lwpolyline([(x,0),(x+300,0),(x+300,300),(x,300)],close=True,dxfattribs={'layer':'KOLON'})
    source=tmp_path/'birim.dxf';doc.saveas(source)
    with pytest.raises(BirimBelirsizHatasi):
        KatPaftasi(source, analiz_bolgesi=(-1,-1,400,400))
    with pytest.raises(ValueError):
        KatPaftasi(source,birim_zorla='mm',analiz_bolgesi=(10,0,0,10))
    assert KatPaftasi(source).ayar.birim == 'mm'


def test_insert_kiris_perde_ve_attrib_raporu(tmp_path):
    doc = ezdxf.new(); b = doc.blocks.new('B')
    doc.layers.add('KIRIS'); doc.layers.add('PERDE')
    b.add_line((10, 10), (1010, 10), dxfattribs={'layer': 'KIRIS'})
    b.add_lwpolyline([(10, 20), (1010, 20), (1010, 220), (10, 220)], close=True, dxfattribs={'layer': 'PERDE'})
    ins = doc.modelspace().add_blockref('B', (2000, 2000), dxfattribs={'rotation': 90, 'xscale': -1})
    ins.add_attrib('ID', 'A', (2000, 2000))
    path = tmp_path / 'blok.dxf'; doc.saveas(path)
    kp = KatPaftasi(path, birim_zorla='mm', analiz_bolgesi=(0, 0, 3000, 3000))
    report = kp.temizle(tmp_path / 'out.dxf')
    assert report.kiris_sayisi == 1 and report.perde_sayisi == 1
    # One record per label (2026-12-11): the attribute is read into the annotation view, so it
    # is no longer ALSO counted as discarded (it used to carry both records).
    etiket = ins.attribs[0].dxf.handle
    izler = [x for x in kp.bolge_bilgisi['izlenebilirlik'] if x['kaynak_handle'] == etiket]
    assert [(x['neden'], x['insert_zinciri']) for x in izler] == [('attrib_etiketi_okuma_gorunumunde', [ins.dxf.handle])]
    assert 'ATTRIB' not in kp.bolge_bilgisi['dislanan_turler']


def test_ic_ice_insert_ve_xclip_raporlanir():
    from ezdxf.xclip import XClip
    from pafta.bolge import bolge_belgesi_olustur
    doc = ezdxf.new(); inner = doc.blocks.new('inner'); inner.add_line((0, 0), (10, 0))
    outer = doc.blocks.new('outer'); outer.add_blockref('inner', (0, 0))
    doc.modelspace().add_blockref('outer', (0, 0))
    clipped = doc.modelspace().add_blockref('inner', (20, 20))
    XClip(clipped).set_block_clipping_path([(0, 0), (5, 0), (5, 5), (0, 5)])
    result, info = bolge_belgesi_olustur(doc, (-100, -100, 100, 100))
    # Nested INSERT geometry is now resolved with its full chain; XCLIP stays excluded.
    assert 'desteklenmeyen' not in info['dislanma_nedenleri']
    assert info['dislanma_nedenleri']['xclip_desteklenmiyor'] == 1
    lines = [e for ins in result.modelspace().query('INSERT') for e in result.blocks.get(ins.dxf.name)
             if e.dxftype() == 'LINE']
    assert len(lines) == 1
    assert (lines[0].dxf.start.x, lines[0].dxf.end.x) == (0, 10)
    chain = result._bolge_kaynak_insert[lines[0].dxf.handle]['insert_zinciri']
    assert len(chain) == 2 and chain[0] == next(iter(doc.modelspace().query('INSERT'))).dxf.handle


def test_aks_cli_kolonsuz_kaynak_aks_ve_bolge_ozeti(tmp_path, capsys, monkeypatch):
    import sys
    import aks
    doc = ezdxf.new(); doc.layers.add('AKS')
    doc.modelspace().add_line((20, 0), (20, 100), dxfattribs={'layer': 'AKS'})
    path = tmp_path / 'aks.dxf'; doc.saveas(path)
    monkeypatch.setattr(sys, 'argv', ['aks', str(path), str(tmp_path / 'out.dxf'), '--birim', 'mm', '--bolge', '0', '0', '200', '200'])
    aks.main()
    output = capsys.readouterr().out
    assert 'analiz bölgesi' in output and 'dışlanan nesneler' in output


def test_insert_kiris_katman_sifir_devralinir(tmp_path):
    doc = ezdxf.new(); doc.layers.add('KIRIS')
    b = doc.blocks.new('B'); b.add_line((0, 0), (500, 0))
    doc.modelspace().add_blockref('B', (1000, 1000), dxfattribs={'layer': 'KIRIS', 'rotation': 90, 'xscale': -1})
    path = tmp_path / 'devral.dxf'; doc.saveas(path)
    kp = KatPaftasi(path, birim_zorla='mm', analiz_bolgesi=(0, 0, 2000, 2000))
    line = list(kp.msp.query('LINE'))[0]
    assert line.dxf.layer == 'KIRIS'
    assert tuple(line.dxf.start)[:2] == pytest.approx((1000, 1000))
    assert tuple(line.dxf.end)[:2] == pytest.approx((1000, 500))
    assert kp.temizle(tmp_path / 'out.dxf').kiris_sayisi == 1


def test_hizli_disarida_testi_ayna_ocs_metni_kaybetmez():
    """A mirrored TEXT's insert is in OCS (x negated); the cheap outside test
    must not drop it. Regression from the real-sheet mirror variant."""
    from pafta.bolge import bolge_belgesi_olustur, _kesin_disarida

    doc = ezdxf.new()
    msp = doc.modelspace()
    metin = msp.add_text("K101 25/50", height=10, dxfattribs={"insert": (-1000, 50), "extrusion": (0, 0, -1)})
    yay = msp.add_arc((-1000, 50), 5, 0, 90, dxfattribs={"extrusion": (0, 0, -1)})
    # In WCS both sit at x=+1000 (the text runs leftwards), inside the region;
    # read as WCS, the OCS insert would be ~2000 units outside it.
    bolge = (800, -50, 1200, 150)
    assert not _kesin_disarida(metin, "TEXT", *bolge)
    assert not _kesin_disarida(yay, "ARC", *bolge)
    _, bilgi = bolge_belgesi_olustur(doc, bolge)
    assert bilgi["alinan_turler"].get("TEXT") == 1 and bilgi["alinan_turler"].get("ARC") == 1


def test_bolge_kopyalama_iptali_blok_yaprak_taramasinda_hizlica_doner():
    import time

    from pafta.bolge import bolge_belgesi_olustur
    from pafta.hata import AnalizIptalEdildi

    doc = ezdxf.new()
    block = doc.blocks.new("LARGE_PLAN")
    for index in range(10_000):
        x = index * 2.0
        block.add_line((x, 0), (x + 1, 0), dxfattribs={"layer": "KOLON"})
    doc.modelspace().add_blockref("LARGE_PLAN", (0, 0))
    before = (len(doc.modelspace()), len(block))
    checks = 0

    def cancel_after_first_block_checkpoint():
        nonlocal checks
        checks += 1
        return checks >= 4

    started = time.monotonic()
    with pytest.raises(AnalizIptalEdildi):
        bolge_belgesi_olustur(
            doc, (-1, -1, 30_000, 1), {"KOLON": ["KOLON"]},
            iptal_kontrol=cancel_after_first_block_checkpoint,
        )
    assert checks <= 5
    assert time.monotonic() - started < 1.0
    assert (len(doc.modelspace()), len(block)) == before
