"""Beam pairing: targeted inputs for the statements no seeded golden input executes.

A line trace of the 3,000 seeded inputs of ``tools/kiris_altin_kayit.py`` over
``pafta/kiris_eslestirme.py`` leaves 28 statements unexecuted (27 lines; one
line holds two). Twenty of them are executed here by hand-built inputs (``EK_GIRDILER`` in the tool); an
opcode trace asserts that the statement itself ran (a line trace cannot tell
``if x: continue`` on one line from its test), the outcome of the call is
asserted, and its digest is compared with the additional record
``tools/kiris_altin_kayit_ek.sha256``. That record was written by the
original, undivided function (commit fc437ae), so equality shows that moving
the code did not change these paths.

Not executed by any test, with the reason (line numbers drift; the statement
and its condition are quoted):

* ``_eslestirme_label_supports_width``: ``return False`` under
  ``not first_sources or not second_sources``. Unreachable: a group's source
  list is ``[i]`` when created and a concatenation of such lists when merged.
* ``_shared_crossing_section_width`` (in the T-joint rule): ``return None``
  under ``first_line is None or second_line is None``. Unreachable: an arm's
  handle comes from the endpoint grid, which is filled only together with
  the handle table, under the same string.
* ``_eslestirme_section_supported_fragment_continuation``: ``return False``
  under ``span_length <= tol``. Unreachable: the gap already exceeds ``tol``
  and the span contains the gap. ``continue`` under ``other_u is None``.
  Unreachable: a relation with ``other`` exists only if its direction does.
* ``_eslestirme_touching_count``: ``return touching[a]`` under ``a == b``.
  Unreachable: an edge joins a group with one indexed before it.
* ``_eslestirme_bridge_gaps``: ``continue`` under ``u is None or not
  cizgi_katmanlari`` and under ``not layer``. Unreachable: every member of a
  joined component passed a relation test and a non-empty same-layer test.
* ``_eslestirme_t_birlesim_kapagi_destekli``: ``continue`` under
  ``host_length2 <= tol*tol``. Not reached and not proven unreachable: it
  needs ``math.hypot(v) > tol`` together with ``vx**2 + vy**2 <= tol*tol``,
  a one-ULP disagreement of the two formulas that a random search of 4.5
  million boundary vectors did not produce.

Two inputs need settings no sheet has had: ``tolerans_sonsuz`` builds an
``Ayar`` with an infinite endpoint tolerance (``Ayar.olustur`` never does),
and ``tanik_sonlu_olmayan_hucre`` uses an explicit calibration of 1e-6 raw
units per cm with coordinates near 1e305.

Synthetic inputs only: nothing here says anything about real sheets.
"""
import ast
import sys
import types
from pathlib import Path

import pytest

from pafta import kiris_eslestirme
from pafta.kiris import _parcalari_ve_ciftleri_bul
from tools import kiris_altin_kayit as altin

# Statement coverage uses ``sys.monitoring`` (Python 3.12+). On older Python only
# the two coverage tests are skipped; result and golden-record tests still run.
monitoring_gerekli = pytest.mark.skipif(
    not hasattr(sys, "monitoring"), reason="sys.monitoring requires Python 3.12+")

DOSYA = kiris_eslestirme.__file__
KAYNAK = Path(DOSYA).read_text(encoding="utf-8")
AGAC = ast.parse(KAYNAK)
FONKSIYONLAR = {node.name: node for node in AGAC.body if isinstance(node, ast.FunctionDef)}

T_BIRLESIMI = "_eslestirme_t_birlesiminde_sinir_devami"
TANIK = "_eslestirme_witness_groups_near"
KAPAK = "_eslestirme_t_birlesim_kapagi_destekli"
DESTEK = "_eslestirme_index_support_lines"
KARSILIKLI = "_eslestirme_add_reciprocal_cap_options"
ORTAK_RAY = "_shared_rail_pairs"
SONLU_DEGIL = "if cap_cell is None or not (math.isfinite(point[0]) and math.isfinite(point[1])):"

# input name -> (function, a line of the ``if`` header whose whole body must execute)
HEDEFLER = {
    "t_kol_handle_baska_katmanda": [(T_BIRLESIMI, "if first_line[2].casefold() != second_line[2].casefold():")],
    "t_kol_etiket_genislikleri_farkli": [(T_BIRLESIMI, "if abs(first_width - second_width) > tol:")],
    "t_iki_kol_ayni_handle": [(T_BIRLESIMI, "if second_handle == first_handle:")],
    "t_kollar_paralel_degil": [(T_BIRLESIMI, "< parallel_cos):")],
    "t_kol_ucu_istasyon_disinda": [(T_BIRLESIMI, "or abs(station_b - gap_width) > endpoint_allowance):")],
    "destek_handle_bos": [(DESTEK, "if not handle:")],
    "destek_ucu_sonlu_degil": [(DESTEK, "if not all(math.isfinite(float(value)) for value in point[:2]):")],
    "tanik_genis_kutu": [(TANIK, "if (gx1 - gx0 + 1) * (gy1 - gy0 + 1) > 4096:")],
    "tanik_genis_sorgu": [(TANIK, "* (math.floor(y1 / cell) - math.floor(y0 / cell) + 1) > 4096):")],
    "tanik_sonlu_olmayan_hucre": [
        (TANIK, "if not all(math.isfinite(value / cell) for value in box):"),
        (TANIK, "* (math.floor(y1 / cell) - math.floor(y0 / cell) + 1) > 4096):")],
    "kapak_kisa_ilk_cizgi": [(KAPAK, "if first_length <= tol:")],
    "kapak_kisa_ikinci_cizgi": [(KAPAK, "if second_length <= tol:")],
    "ayni_dogrultuda_iki_kiris": [(KARSILIKLI, "if abs(u[0]*v[0]+u[1]*v[1])>math.sin(math.radians(.25)): continue")],
    "tolerans_sonsuz": [("_eslestirme_cap_candidates", SONLU_DEGIL), (KARSILIKLI, SONLU_DEGIL)],
    "ortak_ray_esin_iliskisi_yok": [(ORTAK_RAY, "if other_got is None:")],
    "ortak_ray_etiket_noktasi_bos": [(ORTAK_RAY, "if len(point) < 2:")],
}

# input name -> (source handles of every pair, number of groups left unpaired, merged groups)
BEKLENEN = {
    "t_birlesimi_duz": ([["R1", "R2", "R3"]], 0, 2),
    "t_kol_handle_baska_katmanda": ([["R1", "R2", "R3"]], 0, 2),
    "t_kol_etiket_genislikleri_farkli": ([["R1", "R2", "R3"]], 0, 2),
    "t_iki_kol_ayni_handle": ([], 3, 3),
    "t_kollar_paralel_degil": ([], 3, 3),
    "t_kol_ucu_istasyon_disinda": ([], 3, 3),
    "destek_handle_bos": ([["R1", "R2", "R3"]], 0, 2),
    "destek_ucu_sonlu_degil": ([["R1", "R2", "R3"]], 0, 2),
    "tanik_genis_kutu": ([["R1", "R2"]], 1, 3),
    "tanik_genis_sorgu": ([["R1", "R2"]], 1, 3),
    "tanik_sonlu_olmayan_hucre": ([], 2, 2),
    "kapak_kisa_ilk_cizgi": ([], 2, 2),
    "kapak_kisa_ikinci_cizgi": ([["R1", "R2"]], 0, 2),
    "ayni_dogrultuda_iki_kiris": ([["R1", "R2"], ["R3", "R4"]], 0, 4),
    "tolerans_sonsuz": ([["R1", "R2"]], 0, 2),
    "ortak_ray_esin_iliskisi_yok": ([["A", "B"]], 1, 3),
    "ortak_ray_etiket_noktasi_bos": ([["R", "G"]], 0, 2),
}


def _hedef_deyimler(fonksiyon, satir):
    """Body statements of the one ``if`` in ``fonksiyon`` whose header holds the line ``satir``."""
    govde = FONKSIYONLAR[fonksiyon]
    satirlar = KAYNAK.split("\n")
    bulunan = []
    for node in ast.walk(govde):
        if not isinstance(node, ast.If):
            continue
        son = max(node.lineno, node.body[0].lineno - 1) if node.body[0].lineno > node.lineno else node.lineno
        if any(satirlar[no - 1].strip() == satir for no in range(node.lineno, son + 1)):
            bulunan.append(node)
    assert len(bulunan) == 1, (fonksiyon, satir, len(bulunan))
    return bulunan[0].body


def _modul_kodlari():
    kodlar, sira = [], [f.__code__ for f in vars(kiris_eslestirme).values() if isinstance(f, types.FunctionType)
                        and f.__code__.co_filename == DOSYA]
    while sira:
        kod = sira.pop()
        kodlar.append(kod)
        sira.extend(sabit for sabit in kod.co_consts if isinstance(sabit, types.CodeType))
    return kodlar


def _calisan_konumlar(cagri):
    """Source positions of every instruction executed in the pairing module during ``cagri()``.

    ``sys.monitoring`` instruction events on the module's own code objects
    (``sys.settrace`` opcode events start too late for a frame's first call).
    """
    izleme = sys.monitoring
    arac = next(kimlik for kimlik in (3, 4, 1, 0) if izleme.get_tool(kimlik) is None)
    konumlar, kodlar = set(), _modul_kodlari()
    tablolar = {kod: list(kod.co_positions()) for kod in kodlar}

    def komut(kod, konum):
        konumlar.add(tablolar[kod][konum // 2])

    izleme.use_tool_id(arac, "sca-hedefli-test")
    try:
        izleme.register_callback(arac, izleme.events.INSTRUCTION, komut)
        for kod in kodlar:
            izleme.set_local_events(arac, kod, izleme.events.INSTRUCTION)
        sonuc = cagri()
    finally:
        for kod in kodlar:
            izleme.set_local_events(arac, kod, 0)
        izleme.register_callback(arac, izleme.events.INSTRUCTION, None)
        izleme.free_tool_id(arac)
    return konumlar, sonuc


def _calisti(deyim, konumlar):
    bas, son = (deyim.lineno, deyim.col_offset), (deyim.end_lineno, deyim.end_col_offset)
    return any(k[0] is not None and k[2] is not None and bas <= (k[0], k[2]) and (k[1], k[3]) <= son
               for k in konumlar)


def _cagir(ad):
    args, kwargs, _ = altin.EK_GIRDILER[ad]()
    konumlar, sonuc = _calisan_konumlar(lambda: _parcalari_ve_ciftleri_bul(*args, **kwargs))
    return konumlar, sonuc, kwargs["_olcum"]


def test_her_girdinin_beklentisi_ve_kaydi_var():
    assert set(BEKLENEN) == set(altin.EK_GIRDILER) == set(altin.ek_kayit())
    assert set(HEDEFLER) == set(altin.EK_GIRDILER) - {"t_birlesimi_duz"}
    assert sum(len(_hedef_deyimler(*hedef)) for hedef in
               {hedef for hedefler in HEDEFLER.values() for hedef in hedefler}) == 20


@monitoring_gerekli
@pytest.mark.parametrize("ad", sorted(HEDEFLER))
def test_hedef_deyim_calisir(ad):
    konumlar, _sonuc, _olcum = _cagir(ad)
    for fonksiyon, satir in HEDEFLER[ad]:
        for deyim in _hedef_deyimler(fonksiyon, satir):
            assert _calisti(deyim, konumlar), (fonksiyon, satir, ast.unparse(deyim))


@monitoring_gerekli
def test_degismemis_t_birlesimi_hedef_deyimlerin_hicbirini_calistirmaz():
    """Control: the trace is not vacuous. The plain T joint executes none of the targeted statements."""
    konumlar, _sonuc, _olcum = _cagir("t_birlesimi_duz")
    for hedefler in HEDEFLER.values():
        for fonksiyon, satir in hedefler:
            for deyim in _hedef_deyimler(fonksiyon, satir):
                assert not _calisti(deyim, konumlar), (fonksiyon, satir)


@pytest.mark.parametrize("ad", sorted(BEKLENEN))
def test_sonuc(ad):
    args, kwargs, _ = altin.EK_GIRDILER[ad]()
    axes, sources, remaining, matched, _analysis = _parcalari_ve_ciftleri_bul(*args, **kwargs)
    kaynaklar, kalan, grup = BEKLENEN[ad]
    assert sources == kaynaklar and len(axes) == len(kaynaklar)
    assert len(remaining) == kalan and kwargs["_olcum"]["birlesmis_parca_grubu"] == grup
    assert matched == sum(len(k) for k in kaynaklar)


def test_t_birlesimi_eksenleri():
    """The joined rail gives one axis over the whole member; a refused joint gives none."""
    args, kwargs, _ = altin.EK_GIRDILER["t_kol_handle_baska_katmanda"]()
    assert _parcalari_ve_ciftleri_bul(*args, **kwargs)[0] == [((0.0, 15.0), (700.0, 15.0))]
    args, kwargs, _ = altin.EK_GIRDILER["kapak_kisa_ikinci_cizgi"]()
    assert _parcalari_ve_ciftleri_bul(*args, **kwargs)[0] == [((60.0, 15.0), (500.0, 15.0))]
    args, kwargs, _ = altin.EK_GIRDILER["ortak_ray_etiket_noktasi_bos"]()
    assert _parcalari_ve_ciftleri_bul(*args, **kwargs)[0] == [((0.0, 15.0), (100.0, 15.0))]


@pytest.mark.parametrize("ad", sorted(BEKLENEN))
def test_ek_kayit_ozgun_fonksiyonun_ozeti_ile_ayni(ad):
    assert altin.ek_ozet(ad)[0] == altin.ek_kayit()[ad]
