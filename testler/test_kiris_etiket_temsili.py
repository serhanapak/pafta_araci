"""A source label relation must not depend on splitting a straight boundary."""
import ezdxf
import pytest
from pafta.birim import OlcekModeli
from pafta.kiris import _kaynak_etiket_eslesmeleri


def candidate_case(fragmented=False,section='30/60',insertion=(-3,10),competitor=False,carrier_contact=True):
    doc=ezdxf.new();msp=doc.modelspace();layer='STRUCTURE'
    spans=[((0,0),(100,0)),((100,0),(200,0))] if fragmented else [((0,0),(200,0))]
    spans.append(((0,30),(200,30)))
    lines=[msp.add_line(a,b,dxfattribs={'layer':layer}) for a,b in spans]
    tag=msp.add_text(f'K17 ({section})',dxfattribs={'layer':layer,'insert':insertion,'height':12.5})
    first={'geometri':((0,15),(200,15)),'kaynak_handle':[e.dxf.handle for e in lines],'guven':'GEOMETRIK','kanitlar':{'kaynak_etiket':{}}}
    if carrier_contact:
        from types import SimpleNamespace
        from pafta.kiris import _tasiyici_kontur_temas_kaniti
        outline=msp.add_lwpolyline([(200,0),(240,0),(240,40),(200,40)],close=True,dxfattribs={'layer':'SUPPORT'})
        carrier=SimpleNamespace(geometri_noktalari=tuple(outline.get_points('xy')),kaynak_handle=outline.dxf.handle,katman='SUPPORT',tur='POLYLINE')
        first['kanitlar']['uc_destegi']={'kontur_temas_adaylari':_tasiyici_kontur_temas_kaniti((0,15),(200,15),[carrier])}
    candidates=[first]
    if competitor:
        others=[msp.add_line((0,y),(200,y),dxfattribs={'layer':layer}) for y in (0,30)]
        candidates.append({'geometri':((0,15),(200,15)),'kaynak_handle':[e.dxf.handle for e in others],'guven':'GEOMETRIK','kanitlar':{'kaynak_etiket':{}}})
        if carrier_contact:
            candidates[-1]['kanitlar']['uc_destegi']=first['kanitlar']['uc_destegi']
    _kaynak_etiket_eslesmeleri(candidates,doc,{layer},region=(-100,-100,500,500),analysis_unit='cm',olcek_modeli=OlcekModeli.acik_kalibrasyon('cm',1))
    return candidates,tag


@pytest.mark.parametrize('fragmented',[False,True])
def test_supported_text_body_overlap_is_independent_of_boundary_fragment_count(fragmented):
    candidates,tag=candidate_case(fragmented)
    evidence=candidates[0]['kanitlar']['kaynak_etiket']
    assert evidence['durum']=='KAYNAKTA_ESLESTI'
    assert evidence['kaynak_handle']==tag.dxf.handle
    assert evidence['metin_govdesi_kaniti']['selected_scale_is_physically_validated'] is False


@pytest.mark.parametrize('kwargs',[{'section':'45/70'},{'insertion':(-40,10)},{'competitor':True},{'carrier_contact':False}])
def test_body_overlap_does_not_force_conflicting_far_or_competing_matches(kwargs):
    candidates,_=candidate_case(**kwargs)
    assert all(x['kanitlar']['kaynak_etiket']['durum']!='KAYNAKTA_ESLESTI' for x in candidates)
