"""Project-dimension evidence must never unlock physical prescreens."""
from dataclasses import replace
import ezdxf
import pytest
from pafta.kalibrasyon import KalibrasyonReferansi, kalibrasyon_hesapla
from pafta.kat import KatPaftasi
from gui.calibration import CalibrationStore, source_sha256


def references(source_type):
    return [KalibrasyonReferansi((0,0),(100,0),100,'cm','test measurement A',None,'A',source_type),
            KalibrasyonReferansi((0,0),(0,200),200,'cm','test measurement B',None,'B',source_type)]


@pytest.mark.parametrize('source_type,enabled', [
    ('KULLANICI_GIRISI',False),('CIZIM_ICI_DIMENSION',False),
    ('KULLANICI_DOGRULAMALI_PROJE_OLCUSU',True)])
def test_only_typed_owner_review_enables_project_dimensions(tmp_path,source_type,enabled):
    doc=ezdxf.new();doc.header['$INSUNITS']=1
    doc.modelspace().add_lwpolyline([(10,10),(40,10),(40,70),(10,70)],close=True,dxfattribs={'layer':'KOLON'})
    source=tmp_path/'project.dxf';doc.saveas(source);before=source.read_bytes()
    c=kalibrasyon_hesapla(references(source_type),'cm')
    with KatPaftasi(source,kalibrasyon_sonucu=c,analiz_bolgesi=(-1,-1,210,210)) as plan:
        r=plan.temizle(tmp_path/'out.dxf')
    assert r.fiziksel_on_kontrol_durumu=='DEGERLENDIRILEMEDI'
    assert r.kalibrasyon_fiziksel_dogrulama_beyanli is False
    assert len(r.dikey_elemanlar)==1
    v=r.dikey_elemanlar[0];assert v['fiziksel_olculer'] is None
    if enabled:
        assert v['cizim_ici_olculer']['kisa_kenar']==pytest.approx(30)
        assert v['cizim_ici_olculer']['uzun_kenar']==pytest.approx(60)
        assert v['cizim_ici_olculer']['bagimsiz_fiziksel_dogrulama'] is False
        assert r.olcu_kanit_duzeyi=='KULLANICI_DOGRULAMALI_CIZIM_ICI_OLCEK'
        assert 'kullanıcı doğrulamalı proje ölçeği' in r.konsol_raporu()
    else:assert v['cizim_ici_olculer'] is None
    assert source.read_bytes()==before


def test_project_evidence_store_keeps_region_hash_and_source_type(tmp_path):
    p=tmp_path/'drawing.dxf';p.write_bytes(b'fixture')
    store=CalibrationStore(tmp_path/'store.json');refs=references('KULLANICI_DOGRULAMALI_PROJE_OLCUSU')
    digest=source_sha256(p);region=(-1,-1,210,210);store.save(p,digest,'cm',refs,region)
    saved=store.matching(p,digest,region)
    assert all(x['source_type']=='KULLANICI_DOGRULAMALI_PROJE_OLCUSU' for x in saved['references'])
    assert all(not x['physical_verification_attested'] for x in saved['references'])
    assert store.matching(p,digest,(300,300,400,400)) is None
    assert store.matching(p,'0'*64,region) is None


def test_single_mixed_and_conflicting_project_references_do_not_qualify():
    refs=references('KULLANICI_DOGRULAMALI_PROJE_OLCUSU')
    assert not kalibrasyon_hesapla(refs[:1],'cm').proje_olcusu_dogrulandi
    assert not kalibrasyon_hesapla([refs[0],replace(refs[1],kaynak_turu='KULLANICI_GIRISI')],'cm').proje_olcusu_dogrulandi
    conflict=kalibrasyon_hesapla([refs[0],replace(refs[1],fiziksel_mesafe=100)],'cm')
    assert conflict.olcek_modeli is None
    assert not conflict.proje_olcusu_dogrulandi
    with pytest.raises(ValueError):
        kalibrasyon_hesapla([replace(refs[0],fiziksel_olarak_dogrulandigi_beyan_edildi=True)],'cm')


def test_external_evidence_is_distinct_from_drawing_review():
    refs=[replace(r,kaynak_turu='BAGIMSIZ_FIZIKSEL',fiziksel_olarak_dogrulandigi_beyan_edildi=True)
          for r in references('KULLANICI_GIRISI')]
    c=kalibrasyon_hesapla(refs,'cm')
    assert c.fiziksel_dogrulama_beyanli
    assert not c.proje_olcusu_dogrulandi


def test_uncertain_geometry_does_not_receive_project_section_dimensions():
    from types import SimpleNamespace
    from pafta.birim import OlcekModeli
    c=kalibrasyon_hesapla(references('KULLANICI_DOGRULAMALI_PROJE_OLCUSU'),'cm')
    plan=SimpleNamespace(kalibrasyon_sonucu=c,ayar=SimpleNamespace(olcek_modeli=OlcekModeli.acik_kalibrasyon('cm',1),birim='cm'))
    report=SimpleNamespace(dikey_elemanlar=[{'olcu_guveni':'BELIRSIZ','kisa_kenar':30,'uzun_kenar':60},
                                         {'olcu_guveni':'KESIN','kisa_kenar':0,'uzun_kenar':60}],
                           kiris_adaylari=[{'guven':'BELIRSIZ','kanitlar':{'kesit_notu':{'geometrik_genislik_ham':25}}},
                                          {'guven':'GEOMETRIK','kanitlar':{'kesit_notu':{'geometrik_genislik_ham':25}}}])
    KatPaftasi._cizim_ici_olculeri_ekle(plan,report)
    assert all(x['cizim_ici_olculer'] is None for x in report.dikey_elemanlar)
    assert report.kiris_adaylari[0]['cizim_ici_olculer'] is None
    assert report.kiris_adaylari[1]['cizim_ici_olculer']['sinirlar_arasi_mesafe']==25
    assert 'yukseklik' not in report.kiris_adaylari[1]['cizim_ici_olculer']
