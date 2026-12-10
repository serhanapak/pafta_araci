"""Regressions for independently reproduced source/GUI/scale defects."""
import ezdxf
import pytest


def test_skipped_block_attribute_keeps_source_identity_and_nested_chain():
    from pafta.profil import _entity_occurrences
    doc = ezdxf.new()
    block = doc.blocks.new('INNER')
    block.add_attdef('NAME', dxfattribs={'layer': 'ANNOTATION'})
    line = block.add_line((0, 0), (10, 0), dxfattribs={'layer': 'STRUCTURE'})
    outer = doc.blocks.new('OUTER')
    nested = outer.add_blockref('INNER', (20, 0))
    root = doc.modelspace().add_blockref('OUTER', (100, 50))
    records = [r for r in _entity_occurrences(doc) if r[0].dxftype() == 'LINE']
    assert len(records) == 1
    entity, layer, handle, chain, status, _extra = records[0]
    assert (layer, handle, chain, status) == ('STRUCTURE', line.dxf.handle, [root.dxf.handle, nested.dxf.handle], 'BLOCK_CHILD')
    assert tuple(entity.dxf.start) == (120, 50, 0)
    assert tuple(entity.dxf.end) == (130, 50, 0)


def test_explicit_unit_without_evidence_does_not_enable_physical_prescreen(tmp_path):
    from pafta.kat import KatPaftasi
    doc = ezdxf.new(); doc.header['$INSUNITS'] = 0
    for x in range(4):
        doc.modelspace().add_lwpolyline([(x*100,0),(x*100+20,0),(x*100+20,40),(x*100,40)],close=True,dxfattribs={'layer':'KOLON'})
    source=tmp_path/'source.dxf'; doc.saveas(source); original=source.read_bytes()
    report=KatPaftasi(source,birim_zorla='mm').temizle(tmp_path/'output.dxf')
    assert 'BIRIM_KANITI_YETERSIZ' in {x.kod for x in report.bulgular}
    assert report.fiziksel_on_kontrol_durumu == 'DEGERLENDIRILEMEDI'
    assert report.fiziksel_olcu_guveni == 'DEGERLENDIRILEMEDI'
    assert len(report.dikey_elemanlar) == 4
    assert source.read_bytes() == original


def test_region_change_invalidates_uncalibrated_gui_results(tmp_path):
    pytest.importorskip('PySide6')
    from PySide6.QtWidgets import QApplication
    from gui.app import MainWindow
    app=QApplication.instance() or QApplication([])
    window=MainWindow()
    try:
        window._region_bounds=(0,0,10,10)
        window._last_report={'old':True};window.results_table.setRowCount(2)
        window._region_selected((20,20,30,30))
        assert window._last_report is None
        assert window.results_table.rowCount()==0
        assert window._region_bounds==(20,20,30,30)
    finally: window.close()


def test_gui_skipped_block_attribute_does_not_change_line_layer_or_handle(tmp_path):
    pytest.importorskip('PySide6')
    import time
    from PySide6.QtWidgets import QApplication
    from PySide6.QtTest import QTest
    from gui.app import MainWindow
    app=QApplication.instance() or QApplication([])
    doc=ezdxf.new();b=doc.blocks.new('B')
    b.add_attdef('TAG', dxfattribs={'layer':'ANNOTATION'})
    line=b.add_line((0,0),(10,0),dxfattribs={'layer':'STRUCTURE'})
    root=doc.modelspace().add_blockref('B',(100,50))
    path=tmp_path/'drawing.dxf';doc.saveas(path)
    w=MainWindow()
    try:
        w.open_drawing(str(path));deadline=time.monotonic()+5
        while w._load_worker is not None and time.monotonic()<deadline:
            app.processEvents();QTest.qWait(10)
        records=[r for r in w.records if r.entity_type=='LINE']
        assert len(records)==1
        assert records[0].handle==line.dxf.handle
        assert records[0].layer=='STRUCTURE'
    finally: w.close();app.processEvents()


@pytest.mark.parametrize('start,end,angle,expected',[(0,1000,0,'BELIRSIZ'),(990,2000,0,'GEOMETRIK'),(0,1000,.9,'GEOMETRIK')])
def test_corridor_containment_requires_full_shorter_overlap_and_both_ends(start,end,angle,expected):
    import math
    from pafta.kiris import _kaynak_etiket_eslesmeleri
    from pafta.birim import OlcekModeli
    doc=ezdxf.new();m=doc.modelspace();candidates=[]
    # Independent geometry: wide strip [0,1000] x [0,50]; narrower strip
    # either contained, touching only 10 units, or diverging out of the strip.
    for a,b,center,width,theta in [(0,1000,25,50,0),(start,end,35,10,math.radians(angle))]:
        u=(math.cos(theta),math.sin(theta));n=(-u[1],u[0]);p=(a,center);q=(a+u[0]*(b-a),center+u[1]*(b-a))
        lines=[m.add_line((p[0]+sign*n[0]*width/2,p[1]+sign*n[1]*width/2),(q[0]+sign*n[0]*width/2,q[1]+sign*n[1]*width/2),dxfattribs={'layer':'BEAM'}) for sign in (-1,1)]
        candidates.append({'guven':'GEOMETRIK','kaynak_handle':[l.dxf.handle for l in lines],'geometri':(p,q),'kanitlar':{'kaynak_etiket':{}}})
    m.add_text('K1 (50/60)',dxfattribs={'insert':(500,10),'height':5,'layer':'BEAM'})
    _kaynak_etiket_eslesmeleri(candidates,doc,['BEAM'],(-100,-100,3000,200),analysis_unit='cm',olcek_modeli=OlcekModeli('cm'),geometric_tolerance=.01)
    assert candidates[0]['guven']=='GEOMETRIK'
    assert candidates[1]['guven']==expected


def test_region_does_not_change_while_worker_result_can_be_queued(tmp_path):
    pytest.importorskip('PySide6')
    from PySide6.QtWidgets import QApplication
    from gui.app import MainWindow, AnalysisWorker
    app=QApplication.instance() or QApplication([])
    window=MainWindow();worker=AnalysisWorker(str(tmp_path/'unused.dxf'),(0,0,10,10),'cm')
    try:
        window._region_bounds=(0,0,10,10);window._analysis_worker=worker
        assert not worker.isRunning()
        window._region_selected((20,20,30,30))
        assert window._region_bounds==(0,0,10,10)
    finally:
        window._analysis_worker=None;worker.deleteLater();window.close();app.processEvents()
