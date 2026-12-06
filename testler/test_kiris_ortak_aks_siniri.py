"""A source grid is retained when strong evidence supports a shared beam edge."""
from types import SimpleNamespace
import math
import ezdxf
import pytest
from pafta.birim import Ayar, OlcekModeli
from pafta.kiris import _ortak_aks_siniri_adaylari


def case(section='30/45', carriers=True, competing=False, scale=1., angle=0., axes=True, label=True, one_carrier=False, axis_z=0.):
    doc=ezdxf.new();msp=doc.modelspace()
    co,si=math.cos(angle),math.sin(angle)
    def pt(x,y): return ((x*co-y*si)*scale,(x*si+y*co)*scale)
    beam=msp.add_line(pt(0,0),pt(600,0),dxfattribs={'layer':'BEAMS'})
    axis=msp.add_line(pt(-80,30),pt(600,30),dxfattribs={'layer':'GRIDS','linetype':'CENTER'})
    if axis_z:
        axis.dxf.start=(*tuple(axis.dxf.start)[:2],axis_z)
        axis.dxf.end=(*tuple(axis.dxf.end)[:2],axis_z)
    tag=msp.add_text(f'K17 ({section})',dxfattribs={'layer':'BEAMS','insert':pt(30,10),'height':8*scale,'rotation':math.degrees(angle)})
    if not label: msp.delete_entity(tag)
    supports=[]
    for x in (0,600):
        poly=msp.add_lwpolyline([pt(x-20,-10),pt(x+20,-10),pt(x+20,40),pt(x-20,40)],close=True)
        supports.append(SimpleNamespace(geometri_noktalari=tuple(poly.get_points('xy')),kaynak_handle=poly.dxf.handle))
    if one_carrier: supports=supports[:1]
    if competing: msp.add_line(pt(-80,30),pt(600,30),dxfattribs={'layer':'GRIDS'})
    old={'geometri':(pt(0,0),pt(600,0)), 'kaynak_handle':[beam.dxf.handle], 'guven':'BELIRSIZ'}
    source=axis.dxf.all_existing_dxf_attribs().copy()
    result=_ortak_aks_siniri_adaylari([old],[],doc,{'BEAMS'},{'GRIDS'} if axes else set(),(-2000*scale,-2000*scale,2000*scale,2000*scale),Ayar.olustur('cm',OlcekModeli.acik_kalibrasyon('cm',scale)),supports if carriers else [])
    assert axis.dxf.all_existing_dxf_attribs()==source
    return result,axis


@pytest.mark.parametrize('scale,angle',[(1.,0.),(.0002,.5235987756),(10.,1.5707963268)])
def test_shared_boundary_requires_label_section_and_two_real_contours(scale,angle):
    result,axis=case(scale=scale,angle=angle)
    assert len(result)==1
    candidate=result[0][1]
    assert axis.dxf.handle in candidate['kaynak_handle']
    assert candidate['ortak_aks_siniri']['aks_kaynak_rolu_korundu']
    assert candidate['kanitlar']['kaynak_etiket']['etiket']=='K17'


@pytest.mark.parametrize('kwargs',[{'section':'25/60'},{'section':'45/30'},{'carriers':False},{'competing':True},{'axes':False},{'label':False},{'one_carrier':True},{'axis_z':10.}])
def test_axis_is_not_used_as_boundary_without_joint_or_unique_evidence(kwargs):
    assert case(**kwargs)[0]==[]


def test_shared_axis_survives_full_beam_processing():
    from pafta.kiris import kirisleri_isle
    doc=ezdxf.new();msp=doc.modelspace()
    beam=msp.add_line((0,0),(600,0),dxfattribs={'layer':'B'})
    axis=msp.add_line((-80,30),(600,30),dxfattribs={'layer':'A','linetype':'CENTER'})
    msp.add_text('K1 (30/45)',dxfattribs={'layer':'B','insert':(30,10),'height':8})
    carriers=[]
    for x in (0,600):
        poly=msp.add_lwpolyline([(x-20,-10),(x+20,-10),(x+20,40),(x-20,40)],close=True)
        carriers.append(SimpleNamespace(geometri_noktalari=tuple(poly.get_points('xy')),kaynak_handle=poly.dxf.handle))
    before=axis.dxf.all_existing_dxf_attribs().copy()
    result=kirisleri_isle(doc,msp,['B'],[],Ayar.olustur('cm'),aks_katmanlari=['A'],analiz_bolgesi=(-100,-100,700,100),tasiyici_geometrileri=carriers)
    assert len(result.guvenilir_adaylar)==1
    assert result.belirsiz_adaylar==[]
    assert len(result.eksenler)==1
    assert len(msp.query('LINE[layer=="KIRIS_EKSEN"]'))==1
    assert axis.is_alive and axis.dxf.all_existing_dxf_attribs()==before
    assert not any(b.kod=='KIRIS_TEK_CIZGI_BELIRSIZ' for b in result.bulgular)
    assert result.guvenilir_adaylar[0]['kanitlar']['fiziksel_kiris_dogrulandi'] is False
