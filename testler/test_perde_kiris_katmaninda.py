"""Tagged walls drawn on the beam layer are walls, not beams (2026-12-14 audit).

Real sheets (G01 PD01-PD24, G02 PB60-PB87, P016/P018/P073 basements) draw the
basement walls on the beam layer. Each wall tag "PB1 (30/300)" stands beside
a face pair on that layer 30 cm apart and 300 cm long. Before the fix every
such pair became a reliable beam and no wall was reported.
"""
import ezdxf

from pafta.kat import KatPaftasi


def _plan(yol, *, duvarlar=True, perde_etiketi="PB{0} (30/300)", kiris_katmani="KIRIS"):
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 5
    msp = doc.modelspace()
    # 4 x 2 columns 30/30, beams 30 wide between neighbouring columns of each row.
    for i in range(4):
        for j in range(2):
            x, y = i * 600, j * 500
            msp.add_lwpolyline([(x, y), (x + 30, y), (x + 30, y + 30), (x, y + 30)],
                               close=True, dxfattribs={"layer": "KOLON"})
    n = 0
    for j in range(2):
        y = j * 500
        for i in range(3):
            n += 1
            x0, x1 = i * 600 + 30, (i + 1) * 600
            msp.add_line((x0, y), (x1, y), dxfattribs={"layer": kiris_katmani})
            msp.add_line((x0, y + 30), (x1, y + 30), dxfattribs={"layer": kiris_katmani})
            msp.add_text(f"K{100 + n} (30/60)", dxfattribs={"layer": "YAZI", "height": 10,
                                                          "insert": (x0 + 100, y + 8)})
    if duvarlar:
        # Six basement walls 30/300 on the beam layer, well away from the beams.
        for k in range(6):
            x0, y0 = 100 + k * 400, 1500
            msp.add_line((x0, y0), (x0 + 300, y0), dxfattribs={"layer": kiris_katmani})
            msp.add_line((x0, y0 + 30), (x0 + 300, y0 + 30), dxfattribs={"layer": kiris_katmani})
            msp.add_text(perde_etiketi.format(k + 1), dxfattribs={"layer": "YAZI", "height": 10,
                                                                 "insert": (x0 + 50, y0 + 40)})
    doc.saveas(yol)


def _kos(yol, cikis):
    with KatPaftasi(yol, kapsam_onayli=True, birim_zorla="cm") as pafta:
        return pafta.temizle(cikis).to_dict()


def _perdeler(rapor):
    return [e for e in rapor["dikey_elemanlar"] if e.get("katman") == "KIRIS"]


def test_tagged_walls_on_beam_layer_are_walls_not_beams(tmp_path):
    yalniz_kiris = _kos(_yaz(tmp_path, "a.dxf", duvarlar=False), tmp_path / "a_o.dxf")
    rapor = _kos(_yaz(tmp_path, "b.dxf"), tmp_path / "b_o.dxf")
    # The wall pairs add no beam: the beam result equals the sheet without walls.
    assert rapor["kiris_sayisi"] == yalniz_kiris["kiris_sayisi"]
    assert rapor["guvenilir_kiris_sayisi"] == yalniz_kiris["guvenilir_kiris_sayisi"]
    assert rapor["belirsiz_kiris_sayisi"] == yalniz_kiris["belirsiz_kiris_sayisi"]
    walls = _perdeler(rapor)
    assert len(walls) == 6
    assert all(w["sinif"] == "PERDE_ADAYI" for w in walls)
    assert sorted(w["kaynak_semantik_kaniti"]["etiket"] for w in walls) == [f"PB{k}" for k in range(1, 7)]
    assert all(round(w["kisa_kenar"]) == 30 and round(w["uzun_kenar"]) == 300 for w in walls)
    assert any(b["kod"] == "PERDE_KIRIS_KATMANINDA_ETIKETLI" for b in rapor["bulgular"])


def test_without_wall_tags_beam_layer_pairs_stay_beams(tmp_path):
    # Same face pairs, no wall tags: nothing says they are walls; behaviour unchanged.
    rapor = _kos(_yaz(tmp_path, "c.dxf", perde_etiketi="NOT{0}"), tmp_path / "c_o.dxf")
    assert _perdeler(rapor) == []
    assert not any(b["kod"] == "PERDE_KIRIS_KATMANINDA_ETIKETLI" for b in rapor["bulgular"])


def test_column_like_tags_do_not_turn_beam_pairs_into_walls(tmp_path):
    # "P1 (30/60)" has a ratio below 4: a column tag, it does not vote.
    rapor = _kos(_yaz(tmp_path, "d.dxf", perde_etiketi="P{0} (30/60)"), tmp_path / "d_o.dxf")
    assert _perdeler(rapor) == []


def test_tags_whose_sizes_do_not_match_the_pair_do_not_turn_it_into_a_wall(tmp_path):
    # Tag says 25/300, faces are 30 apart: no pair qualifies, no wall, no beam removed.
    rapor = _kos(_yaz(tmp_path, "e.dxf", perde_etiketi="PB{0} (25/300)"), tmp_path / "e_o.dxf")
    assert _perdeler(rapor) == []


def _yaz(tmp_path, ad, **kw):
    yol = tmp_path / ad
    _plan(yol, **kw)
    return yol
