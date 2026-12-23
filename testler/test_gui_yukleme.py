"""Drawing load: display geometry off the GUI thread, GC paused while loading."""
import gc
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import ezdxf
import pytest
from PySide6.QtWidgets import QApplication

import gui.app as app_module
from gui.app import DrawingLoadWorker, MainWindow, _collect_display, _gc_paused
from testler.test_gui_text_scale import _wait_for_drawing_load


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def _drawing(path):
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    block = doc.blocks.new("K")
    block.add_lwpolyline([(0, 0), (30, 0), (30, 60), (0, 60)], close=True, dxfattribs={"layer": "0", "color": 0})
    block.add_text("SB", height=5, dxfattribs={"insert": (2, 2)})
    for i in range(5):
        msp.add_blockref("K", (i * 100, 0), dxfattribs={"layer": "KOLON", "color": 3})
        msp.add_line((i * 100, -50), (i * 100 + 80, -50), dxfattribs={"layer": "KIRIS"})
    msp.add_text("ZEMIN KAT", height=20, dxfattribs={"insert": (0, 120), "rotation": 15})
    msp.add_mtext("NOT", dxfattribs={"insert": (300, 120), "char_height": 8, "attachment_point": 5})
    doc.saveas(path)


def test_gc_pause_restores_collector_when_nested_and_on_error():
    assert gc.isenabled()
    with _gc_paused():
        assert not gc.isenabled()
        with _gc_paused():
            assert not gc.isenabled()
        assert not gc.isenabled()  # outer pause still active
    assert gc.isenabled()
    with pytest.raises(RuntimeError):
        with _gc_paused():
            raise RuntimeError("load failed")
    assert gc.isenabled()


def test_gc_pause_keeps_a_collector_the_caller_disabled():
    gc.disable()
    try:
        with _gc_paused():
            pass
        assert not gc.isenabled()
    finally:
        gc.enable()


def test_worker_builds_display_and_gc_is_on_again(tmp_path, qapp):
    src = tmp_path / "s.dxf"
    _drawing(src)
    worker = DrawingLoadWorker(str(src))
    done, failed = [], []
    worker.completed.connect(done.append)
    worker.failed.connect(failed.append)
    worker.run()
    assert not failed and done
    display = done[0][-1]
    assert isinstance(display, app_module._DisplayBuild)
    assert len(display.records) == 10  # 5 block outlines + 5 lines
    assert len(display.texts) == 7     # 5 block texts + title + note
    assert gc.isenabled()
    done[0][2].cleanup()


def test_scene_from_worker_build_equals_scene_built_on_gui_thread(tmp_path, qapp, monkeypatch):
    src = tmp_path / "s.dxf"
    _drawing(src)

    def signature(window):
        texts = sorted((item.text(), round(item.pos().x(), 6), round(item.pos().y(), 6),
                        round(item.rotation(), 6), item.brush().color().name())
                       for _h, item, _l in window._text_lod)
        records = sorted((r.entity_type, r.layer, r.insert_chain, round(r.bounds.left(), 6),
                          round(r.bounds.top(), 6)) for r in window.records)
        return records, texts, dict(window._layer_counts), dict(window._unsupported)

    threaded = MainWindow(str(src))
    _wait_for_drawing_load(qapp, threaded, src)
    # Same payload without the prebuilt display: the GUI thread builds it.
    original = MainWindow._drawing_loaded

    def without_display(self, payload):
        return original(self, payload[:-1] + (None,))

    monkeypatch.setattr(MainWindow, "_drawing_loaded", without_display)
    inline = MainWindow(str(src))
    _wait_for_drawing_load(qapp, inline, src)
    assert signature(threaded) == signature(inline)
    assert len(threaded.records) == 10 and len(threaded._text_lod) == 7
    assert {r.layer for r in threaded.records} == {"KOLON", "KIRIS"}
    threaded.close()
    inline.close()


def test_cancelled_collection_returns_nothing(tmp_path):
    src = tmp_path / "s.dxf"
    _drawing(src)
    build = _collect_display(ezdxf.readfile(src), cancelled=lambda: True)
    assert build.cancelled and not build.records and not build.texts


def test_plan_bolgesi_onerisi_secili_yonetmelik_profilini_kullanir(monkeypatch):
    """The load-time plan suggestion reads layers with the selected design code.

    A layer vocabulary that exists only under EN 1998-1 (Tekla Structural
    Designer's COLN) must reach the suggestion the same way it reaches the engine.
    """
    import ezdxf
    from pafta import katman as katman_mod
    from gui import yukleme

    doc = ezdxf.new("R2010")
    doc.layers.add("S-_COLN----_E")
    gorulen = []

    def sahte_bul(belge, kolonlar):
        gorulen.append(list(kolonlar))
        return []

    monkeypatch.setattr("pafta.plan_bolge.plan_bolgelerini_bul", sahte_bul)
    doc.modelspace().add_lwpolyline([(0, 0), (400, 0), (400, 400), (0, 400)], close=True,
                                    dxfattribs={"layer": "S-_COLN----_E"})
    yukleme._find_plan_regions(doc, None)
    yukleme._find_plan_regions(doc, "EN1998-1")
    assert gorulen == [[], ["S-_COLN----_E"]]
    assert katman_mod._avrupa_profili() is False  # the profile does not leak out of the call
