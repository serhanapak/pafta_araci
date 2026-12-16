"""Unreachable block definitions are dropped before parsing; drawn content is not."""
import ezdxf

from pafta.dxf_onfiltre import kullanilmayan_bloklari_ayikla


def _drawing(path):
    doc = ezdxf.new("R2010")
    doc.layers.add("2")  # a value line "2" must not be read as a name code
    used = doc.blocks.new("USED")
    used.add_line((0, 0), (1, 0), dxfattribs={"layer": "2"})
    used.add_blockref("NESTED", (5, 5))
    nested = doc.blocks.new("NESTED")
    nested.add_circle((0, 0), 1)
    arrow = doc.blocks.new("ARROW_ONLY_BY_HANDLE")
    arrow.add_line((0, 0), (1, 1))
    doc.dimstyles.get("Standard").set_arrows(blk="ARROW_ONLY_BY_HANDLE")
    unused = doc.blocks.new("UNUSED")
    first = unused.add_line((0, 0), (9, 9))
    second = unused.add_line((9, 0), (0, 9))
    unused.set_redraw_order({first.dxf.handle: "A", second.dxf.handle: "B"})  # SORTENTSTABLE
    unused.add_blockref("ONLY_FROM_UNUSED", (0, 0))
    for i in range(400):  # removable part must exceed the minimum gain
        unused.add_line((i, 0), (i, 1))
    only = doc.blocks.new("ONLY_FROM_UNUSED")
    only.add_line((0, 0), (2, 2))
    turk = doc.blocks.new("KOLON_STATİK")
    turk.add_line((0, 0), (3, 3))
    msp = doc.modelspace()
    msp.add_blockref("USED", (0, 0))
    msp.add_blockref("KOLON_STATİK", (10, 0))
    msp.add_text("UNUSED")  # text content is not a reference
    doc.saveas(path)


def test_unreachable_blocks_are_removed_and_reachable_ones_kept(tmp_path):
    src, out = tmp_path / "in.dxf", tmp_path / "out.dxf"
    _drawing(src)
    before = src.read_bytes()

    result = kullanilmayan_bloklari_ayikla(src, out)

    assert src.read_bytes() == before
    assert result.uygulandi
    # ezdxf adds an unreferenced _CLOSEDFILLED arrow block; it goes too.
    assert set(result.cikarilan_ornek) == {"UNUSED", "ONLY_FROM_UNUSED", "_CLOSEDFILLED"}
    doc = ezdxf.readfile(out)
    names = {block.name for block in doc.blocks}
    assert {"USED", "NESTED", "ARROW_ONLY_BY_HANDLE", "KOLON_STATİK"} <= names
    assert "UNUSED" not in names and "ONLY_FROM_UNUSED" not in names
    assert "UNUSED" not in {record.dxf.name for record in doc.block_records}
    original = ezdxf.readfile(src)

    def drawn(d):
        out_ = []
        for insert in d.modelspace().query("INSERT"):
            out_ += sorted((e.dxftype(), e.dxf.layer) for e in insert.virtual_entities())
        return out_

    assert drawn(doc) == drawn(original)
    auditor = doc.audit()
    assert not auditor.has_errors
    # ezdxf "fixes" an orphan silently (deletes it): has_errors alone missed the
    # draw-order table left behind by the removed UNUSED block.
    assert not auditor.fixes, [fix.message for fix in auditor.fixes]


def test_nothing_to_remove_leaves_target_unwritten(tmp_path):
    src, out = tmp_path / "in.dxf", tmp_path / "out.dxf"
    doc = ezdxf.new("R2010")
    doc.blocks.new("B").add_line((0, 0), (1, 1))
    doc.modelspace().add_blockref("B", (0, 0))
    doc.saveas(src)
    result = kullanilmayan_bloklari_ayikla(src, out)
    assert result.cikarilan_blok == 0 and not out.exists()


def test_r12_is_not_filtered(tmp_path):
    src, out = tmp_path / "in.dxf", tmp_path / "out.dxf"
    doc = ezdxf.new("R12")
    doc.blocks.new("UNUSED").add_line((0, 0), (1, 1))
    doc.saveas(src)
    result = kullanilmayan_bloklari_ayikla(src, out)
    assert not result.uygulandi and not out.exists()


def test_filtered_document_keeps_handle_space_and_layer_inputs(tmp_path):
    """Removed definitions still own their handles and their layer evidence.

    The header $HANDSEED (kept by the filter) already covers removed handles;
    ``_ayiklanan_en_yuksek_handle`` is a second guard for files whose seed is
    stale.
    """
    from pafta.bolge import handle_uzayini_ayir
    from pafta.dxf_onfiltre import dxf_oku_ayiklayarak
    from pafta.katman import _katman_turleri

    src = tmp_path / "in.dxf"
    build = ezdxf.new("R2010")
    build.blocks.new("USED").add_line((0, 0), (1, 1))
    build.modelspace().add_blockref("USED", (0, 0))
    late = build.blocks.new("UNUSED")  # created last: owns the highest handles
    for i in range(300):
        late.add_text(f"N{i}", dxfattribs={"layer": "ONLY_IN_UNUSED"})
    build.saveas(src)
    original = ezdxf.readfile(src)
    removed_handles = [int(e.dxf.handle, 16) for e in original.blocks.get("UNUSED")]
    doc, result = dxf_oku_ayiklayarak(src, tmp_path)
    assert result.cikarilan_blok and "UNUSED" not in doc.blocks
    target = ezdxf.new()
    handle_uzayini_ayir(doc, target)
    assert target._analiz_handle_tabani > max(removed_handles)
    assert _katman_turleri(doc) == _katman_turleri(original)
    assert not list(tmp_path.glob("sca_ayiklanmis*"))


def test_crlf_file_is_filtered_exactly_like_lf(tmp_path):
    """DXF saved on Windows ends lines with CRLF; the scan must not depend on it."""
    lf, crlf = tmp_path / "lf.dxf", tmp_path / "crlf.dxf"
    _drawing(lf)
    crlf.write_bytes(lf.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
    out_lf, out_crlf = tmp_path / "o1.dxf", tmp_path / "o2.dxf"
    a = kullanilmayan_bloklari_ayikla(lf, out_lf)
    b = kullanilmayan_bloklari_ayikla(crlf, out_crlf)
    assert set(a.cikarilan_ornek) == set(b.cikarilan_ornek) == {"UNUSED", "ONLY_FROM_UNUSED", "_CLOSEDFILLED"}
    assert a.blok_tur_sayilari == b.blok_tur_sayilari
    assert out_crlf.read_bytes() == out_lf.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")


def test_value_lines_that_look_like_codes_are_not_references(tmp_path):
    """Values '330', '340', '2' sit on value lines; only code lines count."""
    doc = ezdxf.new("R2010")
    unused = doc.blocks.new("UNUSED")
    for i in range(400):
        unused.add_line((i, 0), (i, 1))
    handle = unused.block_record_handle
    msp = doc.modelspace()
    # Text whose value equals a pointer code and the unused block's handle,
    # and a layer and text named after the block: none is a reference.
    msp.add_text("340", dxfattribs={"layer": "330"})
    msp.add_text(str(handle))
    msp.add_text("2")
    msp.add_text("UNUSED", dxfattribs={"layer": "2"})
    src, out = tmp_path / "in.dxf", tmp_path / "out.dxf"
    doc.saveas(src)
    result = kullanilmayan_bloklari_ayikla(src, out)
    assert "UNUSED" in result.cikarilan_ornek
    assert {e.dxf.text for e in ezdxf.readfile(out).modelspace()} == {"340", str(handle), "2", "UNUSED"}


def _owned_objects_drawing(path, *, kept_pointer: bool):
    """UNUSED owns a draw-order table and an entity extension dictionary."""
    doc = ezdxf.new("R2010")
    doc.blocks.new("USED").add_line((0, 0), (1, 1))
    doc.modelspace().add_blockref("USED", (0, 0))
    unused = doc.blocks.new("UNUSED")
    for i in range(400):  # removable part must exceed the minimum gain
        unused.add_line((i, 0), (i, 1))
    first = unused.add_line((0, 0), (9, 9))
    second = unused.add_line((9, 0), (0, 9))
    note = first.new_extension_dict().add_xrecord("SCA_NOTE")
    note.reset([(1, "entity data")])
    # Created last: the owned objects hold the highest handles in the file.
    unused.set_redraw_order({first.dxf.handle: "A", second.dxf.handle: "B"})
    sortents = unused.block_record.get_extension_dict()["ACAD_SORTENTS"]
    if kept_pointer:
        doc.rootdict.add_xrecord("SCA_KEEP").reset([(340, sortents.dxf.handle)])
    doc.saveas(path)
    return sortents.dxf.handle, note.dxf.handle


def test_objects_owned_by_a_removed_block_are_removed_with_it(tmp_path):
    """Real sheet P014: the draw-order table of a removed block stayed as an orphan."""
    src, out = tmp_path / "in.dxf", tmp_path / "out.dxf"
    sortents, note = _owned_objects_drawing(src, kept_pointer=False)

    result = kullanilmayan_bloklari_ayikla(src, out)

    assert "UNUSED" in result.cikarilan_ornek
    doc = ezdxf.readfile(out)
    assert doc.entitydb.get(sortents) is None
    assert doc.entitydb.get(note) is None  # owned through an entity of the block
    auditor = doc.audit()
    assert not auditor.has_errors and not auditor.fixes, [fix.message for fix in auditor.fixes]
    # Removed objects still own their handles in the source drawing.
    assert result.en_yuksek_ayiklanan_handle >= max(int(sortents, 16), int(note, 16))


def test_owned_objects_stay_when_kept_data_points_at_them(tmp_path):
    """Cutting an object something kept points at would leave that pointer dangling."""
    src, out = tmp_path / "in.dxf", tmp_path / "out.dxf"
    sortents, _note = _owned_objects_drawing(src, kept_pointer=True)

    result = kullanilmayan_bloklari_ayikla(src, out)

    assert "UNUSED" in result.cikarilan_ornek
    doc = ezdxf.readfile(out)
    assert doc.entitydb.get(sortents) is not None
    pointer = doc.rootdict["SCA_KEEP"]
    assert [value for code, value in pointer.tags if code == 340] == [sortents]
