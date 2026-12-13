"""The exploded-dimension search was made faster without changing its result.

Each shortcut is compared here with the plain form it replaces: the array
pre-filter with the scalar double loop, the grouped axis-label index with a
scan of every text, and the one-line prune with large coordinates.
"""
import math
import random

import ezdxf
import pytest

from pafta import olcu_ipucu
from pafta.hata import AnalizIptalEdildi
from pafta.olcu_ipucu import (
    _axis_label_sequence_context, _axis_label_token, _match_dimension_pattern, exploded_dimension_evidence,
)


def _cizgi(a, b, handle):
    return {"a": a, "b": b, "length": math.dist(a, b), "handle": handle, "layer": "0"}


def _olcu_cizgileri(x0, x1, y, h, no):
    """Two extension lines and a baseline split around the text."""
    orta = (x0 + x1) / 2
    return [
        _cizgi((x0, y - 2 * h), (x0, y + 2 * h), f"A{no}"), _cizgi((x1, y - 2 * h), (x1, y + 2 * h), f"B{no}"),
        _cizgi((x0, y), (orta - h, y), f"C{no}"), _cizgi((orta + h, y), (x1, y), f"D{no}"),
    ]


def _kalabalik(rng, adet, alan, h):
    cizgiler = []
    for i in range(adet):
        x, y = rng.uniform(-alan, alan), rng.uniform(-alan, alan)
        aci = rng.choice((0.0, math.pi / 2, rng.uniform(0, math.pi)))
        boy = rng.uniform(0.3 * h, 30 * h)
        cizgiler.append(_cizgi((x, y), (x + boy * math.cos(aci), y + boy * math.sin(aci)), f"R{i:04d}"))
    return cizgiler


def _imza(sonuc):
    if sonuc is None:
        return None
    taniklar, taban, mesafe, yon, puan, digerleri = sonuc
    def adlar(parca):
        return tuple(c["handle"] for c in parca)
    return (adlar(taniklar), adlar(taban), mesafe, yon, puan,
            tuple((d[0], adlar(d[1]), adlar(d[2]), d[3], d[4]) for d in digerleri))


@pytest.mark.parametrize("tohum", range(12))
def test_dizi_on_elemesi_duz_donguyle_ayni_sonucu_verir(tohum, monkeypatch):
    rng = random.Random(tohum)
    h = rng.choice((0.2, 2.5, 20.0))
    oteleme = rng.choice((0.0, 3.0e5, -8.0e7))
    cizgiler = _kalabalik(rng, 140, 30 * h, h)
    for no in range(3):
        x0 = rng.uniform(-20 * h, 0)
        cizgiler += _olcu_cizgileri(x0, x0 + rng.uniform(6 * h, 25 * h), rng.uniform(-3 * h, 3 * h), h, no)
    rng.shuffle(cizgiler)
    cizgiler = [_cizgi((c["a"][0] + oteleme, c["a"][1] + oteleme), (c["b"][0] + oteleme, c["b"][1] + oteleme),
                       c["handle"]) for c in cizgiler]
    metinler = [(rng.uniform(-10 * h, 10 * h) + oteleme, rng.uniform(-3 * h, 3 * h) + oteleme) for _ in range(6)]
    assert len(cizgiler) >= olcu_ipucu._TOPLU_ESIK
    hizli = [_imza(_match_dimension_pattern(cizgiler, m, h, 3 * h)) for m in metinler]
    monkeypatch.setattr(olcu_ipucu, "_TOPLU_ESIK", 10 ** 9)
    duz = [_imza(_match_dimension_pattern(cizgiler, m, h, 3 * h)) for m in metinler]
    assert hizli == duz
    assert any(s is not None for s in duz), "the scenario must contain a real match"


@pytest.mark.parametrize("oteleme", [0.0, 1.0e6, 4.0e8, -2.0e9])
def test_buyuk_koordinatta_olcu_deseni_kaybolmaz(oteleme):
    h = 0.25
    cizgiler = [_cizgi((c["a"][0] + oteleme, c["a"][1] - oteleme), (c["b"][0] + oteleme, c["b"][1] - oteleme),
                       c["handle"]) for c in _olcu_cizgileri(0.0, 5.0, 0.0, h, 0)]
    sonuc = _match_dimension_pattern(cizgiler, (2.5 + oteleme, 0.3 - oteleme), h, 1.0)
    assert sonuc is not None and sonuc[2] == pytest.approx(5.0, abs=1e-5)


@pytest.mark.parametrize("ters", [False, True])
def test_uzun_ve_kaymis_uzatma_cizgisi_on_elemede_kaybolmaz(ters):
    """The one-line prune allows 7 text heights between the text and a line's
    own midpoint: 5 to the pair's common band plus half of the 4 the two
    midpoints may differ by. This pair uses 6.5 of them."""
    h = 10.0
    cizgiler = [_cizgi((0.0, 5.0), (0.0, 125.0), "A"), _cizgi((300.0, -10.0), (300.0, 70.0), "B"),
                _cizgi((0.0, 47.5), (300.0, 47.5), "C")]
    if ters:
        cizgiler.reverse()
    sonuc = _match_dimension_pattern(cizgiler, (150.0, 0.0), h, 20.0)
    assert sonuc is not None and sonuc[2] == pytest.approx(300.0)
    assert [c["handle"] for c in sonuc[0]] == ["A", "B"]


class _Yazi:
    def __init__(self, handle):
        self.dxf = {"handle": handle}


def _eski_aks_baglami(candidate, texts):
    """The scan this module used before the grouped index (kept as the oracle)."""
    token = _axis_label_token(candidate[1])
    if token is None:
        return ()
    cx, cy = candidate[4]
    ch = max(candidate[5], 1e-12)
    peers = []
    for item in texts:
        value = _axis_label_token(item[1])
        if value is None or value[0] != token[0]:
            continue
        if abs(item[5] - ch) > max(ch, item[5]) * 0.5:
            continue
        peers.append((str(item[0].dxf.get("handle", "")), value, item[4], max(ch, item[5])))
    if len(peers) < 4:
        return ()
    peer_handles = set()
    for axis in (0, 1):
        cross = 1 - axis
        aligned = [item for item in peers if abs(item[2][cross] - (cx, cy)[cross]) <= item[3] * 2.0]
        aligned.sort(key=lambda item: (item[2][axis], item[0]))
        components = []
        for item in aligned:
            if not components or item[2][axis] - components[-1][-1][2][axis] > max(item[3], components[-1][-1][3]) * 40.0:
                components.append([item])
            else:
                components[-1].append(item)
        for component in components:
            if len(component) < 4:
                continue
            ordered_tokens = [item[1] for item in component]
            for start in range(max(1, len(ordered_tokens) - 3)):
                run = ordered_tokens[start:start + 4]
                if len(run) < 4:
                    continue
                bases = [value[1] for value in run]
                if all(0 <= bases[index + 1] - bases[index] <= 1 for index in range(3)):
                    peer_handles.update(item[0] for item in component)
                    break
    return tuple(sorted(peer_handles))


@pytest.mark.parametrize("tohum", range(10))
def test_aks_etiketi_dizini_tam_taramayla_ayni_sonucu_verir(tohum):
    rng = random.Random(100 + tohum)
    metinler = []
    for i in range(160):
        ham = rng.choice(["1", "2", "3", "4", "5", "12", "A", "B", "C", "D", "A'", "25", "330", "S1", "4.50", "x"])
        yukseklik = rng.choice((10.0, 10.0, 12.0, 25.0))
        konum = (rng.choice((0.0, 15.0, 400.0)) + rng.uniform(-3, 3), rng.randrange(0, 4000, 100) + rng.uniform(-3, 3))
        if rng.random() < 0.5:
            konum = (konum[1], konum[0])
        metinler.append((_Yazi(f"T{i:03d}"), ham, 1.0, None, konum, yukseklik, 20.0, (0, 0, 0), (0, 0, 0, 0)))
    for i, ham in enumerate("12345"):  # one certain run along a plan edge
        metinler.append((_Yazi(f"U{i}"), ham, 1.0, None, (i * 300.0, -900.0), 10.0, 8.0, (0, 0, 0), (0, 0, 0, 0)))
    rng.shuffle(metinler)
    yeni = [_axis_label_sequence_context(m, metinler) for m in metinler]
    assert yeni == [_eski_aks_baglami(m, metinler) for m in metinler]
    assert any(yeni), "the scenario must contain an axis-label run"


def _olculu_cizim(adet):
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    for i in range(adet):
        y = i * 100.0
        for c in _olcu_cizgileri(0.0, 300.0, y, 10.0, i):
            msp.add_line(c["a"], c["b"])
        msp.add_text("300", dxfattribs={"height": 10.0, "insert": (140.0, y + 3.0)})
    return doc


def test_iptal_metinler_arasinda_yoklanir_ve_aramayi_keser():
    doc = _olculu_cizim(200)
    yoklama = []

    def iptal():
        yoklama.append(1)
        return len(yoklama) >= 3

    with pytest.raises(AnalizIptalEdildi):
        exploded_dimension_evidence(doc, iptal_kontrol=iptal)
    assert len(yoklama) == 3


def test_iptal_istenmezse_sonuc_degismez():
    doc = _olculu_cizim(40)
    yoklama = []
    beklenen = exploded_dimension_evidence(doc)
    assert exploded_dimension_evidence(doc, iptal_kontrol=lambda: yoklama.append(1) and False) == beklenen
    assert len(yoklama) >= 2 and len(beklenen["evidence"]) == 40
