"""Annotations in symbol blocks keep WCS scope and source provenance."""
import hashlib
import json

import ezdxf
from ezdxf import bbox
from ezdxf.math import Matrix44
from ezdxf.transform import inplace
import pytest

from pafta.kat import KatPaftasi


def _drawing(kind="text", text_type="TEXT", *, nested=False, transformed=False, nonuniform=False, duplicate=False):
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 5
    msp = doc.modelspace()
    for x in (0,500,1000):
        for y in (0,400):
            msp.add_lwpolyline([(x,y),(x+30,y),(x+30,y+50),(x,y+50)],close=True,dxfattribs={"layer":"KOLON"})
    block = doc.blocks.new("ANNOTATED_BEAM")
    geometry = block if kind == "beam" else msp
    for y in (10,40):
        geometry.add_line((30,y),(500,y),dxfattribs={"layer":"KIRIS"})
    if text_type == "TEXT":
        block.add_text("K101 30/50",dxfattribs={"layer":"KIRIS","height":8,"insert":(200,20)})
    elif text_type == "MTEXT":
        block.add_mtext("K101 30/50",dxfattribs={"layer":"KIRIS","char_height":8,"insert":(200,25)})
    elif text_type == "ATTRIB":
        block.add_attdef("BEAM",(200,20),dxfattribs={"layer":"KIRIS","height":8})
    name = block.name
    if nested:
        outer = doc.blocks.new("OUTER")
        ref = outer.add_blockref(name,(0,0))
        if text_type == "ATTRIB":
            ref.add_auto_attribs({"BEAM":"K101 30/50"})
        name = outer.name
    top = msp.add_blockref(name,(0,0),dxfattribs={"xscale":2 if nonuniform else 1})
    if text_type == "ATTRIB" and not nested:
        top.add_auto_attribs({"BEAM":"K101 30/50"})
    if duplicate:
        msp.add_blockref(name,(0,0))
    if transformed:
        inplace(msp,Matrix44.chain(Matrix44.scale(-1,1,1),Matrix44.z_rotate(0.37),Matrix44.translate(2000,-3000,0)))
    return doc


def _state(doc):
    return json.dumps([(h,e.dxftype(),{k:str(v) for k,v in e.dxf.all_existing_dxf_attribs().items()},str(getattr(e,"text","")))
                       for h,e in doc.entitydb.items() if e.is_alive],sort_keys=True)


def _run(tmp_path,doc,whole=False):
    source=tmp_path/'source.dxf';doc.saveas(source)
    digest=hashlib.sha256(source.read_bytes()).digest()
    before=_state(doc)
    bounds=bbox.extents(doc.modelspace(),fast=True)
    region=(bounds.extmin.x-100,bounds.extmin.y-100,bounds.extmax.x+100,bounds.extmax.y+100)
    kwargs={"kapsam_onayli":True} if whole else {"analiz_bolgesi":region}
    with KatPaftasi(source,birim_zorla="cm",kaynak_belge=doc,**kwargs) as sheet:
        report=sheet.temizle(tmp_path/'output.dxf')
        provenance=getattr(sheet.doc,'_bolge_kaynak_insert',{})
    assert hashlib.sha256(source.read_bytes()).digest()==digest
    assert _state(doc)==before
    return report,provenance


@pytest.mark.parametrize("kind",["text","beam"])
@pytest.mark.parametrize("text_type",["TEXT","MTEXT","ATTRIB"])
@pytest.mark.parametrize("nested,transformed,whole",[(False,False,False),(True,True,False),(False,False,True)])
def test_block_annotation_matches_like_modelspace_without_modifying_source(tmp_path,kind,text_type,nested,transformed,whole):
    source_doc=_drawing(kind,text_type,nested=nested,transformed=transformed)
    report,provenance=_run(tmp_path,source_doc,whole)
    assert report.kolon_sayisi==6
    assert report.guvenilir_kiris_sayisi==1
    matched=[b['kanitlar']['kaynak_etiket'] for b in report.kiris_adaylari
             if b['kanitlar']['kaynak_etiket']['durum']=='KAYNAKTA_ESLESTI']
    assert len(matched)==1 and matched[0]['etiket']=='K101'
    assert matched[0]['insert_zinciri']
    assert matched[0]['kaynak_handle']
    original=source_doc.entitydb.get(matched[0]['kaynak_handle'])
    assert original is not None and original.dxftype()==text_type
    assert matched[0]['insert_zinciri'][0] in {e.dxf.handle for e in source_doc.modelspace().query('INSERT')}


def test_bare_vertical_labels_in_symbol_blocks_are_not_lost(tmp_path):
    doc=_drawing()
    for i,(x,y) in enumerate(( (x,y) for x in (0,500,1000) for y in (0,400) ),1):
        block=doc.blocks.new(f'COLUMN_TAG_{i}')
        block.add_text(f'S{i}',dxfattribs={'layer':'YAZI','height':8,'insert':(5,10)})
        doc.modelspace().add_blockref(block.name,(x,y))
    report,_=_run(tmp_path,doc)
    labels=[v.get('kaynak_semantik_kaniti',{}).get('etiket') for v in report.dikey_elemanlar]
    assert set(labels)=={f'S{i}' for i in range(1,7)}
    assert report.kolon_sayisi==6 and report.guvenilir_kiris_sayisi==1


@pytest.mark.parametrize("text_type",["TEXT","MTEXT","ATTRIB"])
def test_nonuniform_block_text_is_not_guessed(tmp_path,text_type):
    report,_=_run(tmp_path,_drawing(text_type=text_type,nonuniform=True))
    assert all(b['kanitlar']['kaynak_etiket']['durum']!='KAYNAKTA_ESLESTI' for b in report.kiris_adaylari)


def test_competing_placements_remain_ambiguous(tmp_path):
    report,_=_run(tmp_path,_drawing(duplicate=True))
    assert all(b['kanitlar']['kaynak_etiket']['durum']!='KAYNAKTA_ESLESTI' for b in report.kiris_adaylari)


def test_annotation_lookup_copies_do_not_duplicate_physical_source_inventory():
    from pafta.bolge import EkMetinliKaynakBelge
    from pafta.profil import _entity_occurrences

    doc = _drawing()
    block_text = next(iter(doc.blocks['ANNOTATED_BEAM'].query('TEXT')))
    view = EkMetinliKaynakBelge(doc, [block_text.copy()])
    assert len(view.modelspace().query('TEXT')) == 1
    original = [(layer, handle, chain, kind) for _, layer, handle, chain, kind, _extra
                in _entity_occurrences(doc)]
    observed = [(layer, handle, chain, kind) for _, layer, handle, chain, kind, _extra
                in _entity_occurrences(view)]
    assert observed == original
    assert sum(entity.dxftype() == 'TEXT' for entity, *_ in _entity_occurrences(view)) == 1
