"""Beta 3 input scope (owner decision 2026-12-15): one file = one floor = one formwork plan.

The empty drawing view states it in every GUI language before a file is opened.
"""
import importlib

import pytest

from gui import app


def _ipucu_anahtari():
    import ast
    agac = ast.parse(open(app.__file__, encoding="utf-8").read())
    for n in ast.walk(agac):
        if (isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Attribute)
                and n.targets[0].attr == "empty_hint"):
            return n.value.args[0].value
    raise AssertionError("empty_hint not found")


def test_english_hint_states_the_scope():
    k = _ipucu_anahtari()
    assert k.startswith("Please upload only the reinforced-concrete formwork plan of a single floor. Uploading architectural "
                        "plans, sections, rebar details or mixed sheets may lead to incorrect analysis results.") and "WBLOCK" in k


@pytest.mark.parametrize("dil", ["dil", "dil_de", "dil_fr", "dil_it", "dil_es", "dil_sv"])
def test_every_language_translates_the_scope_hint(dil):
    tablo = getattr(importlib.import_module(f"gui.{dil}"), "TR" if dil == "dil" else dil[-2:].upper())
    ceviri = tablo[_ipucu_anahtari()]
    assert "WBLOCK" in ceviri and ceviri != _ipucu_anahtari()
    if dil == "dil":
        assert ceviri.startswith("Lütfen yalnızca tek kata ait betonarme kalıp planını yükleyiniz. Mimari planların, kesitlerin, "
                                 "donatı detaylarının veya karma paftaların yüklenmesi hatalı analiz sonuçlarına neden olabilir.")


@pytest.mark.parametrize("dil, bas", [
    ("tr", "Lütfen yalnızca tek kata ait betonarme kalıp planını yükleyiniz."),
    ("en", "Please upload only the reinforced-concrete formwork plan of a single floor."),
    ("de", "Bitte laden Sie nur den Stahlbeton-Schalplan eines einzelnen Geschosses hoch."),
    ("fr", "Veuillez charger uniquement le plan de coffrage en béton armé d'un seul niveau."),
    ("it", "Caricare solo la carpenteria in cemento armato di un singolo piano."),
    ("es", "Cargue únicamente el plano de encofrado de hormigón armado de una sola planta."),
    ("sv", "Ladda endast upp formritningen i armerad betong för ett enda våningsplan."),
])
def test_every_user_guide_opens_with_the_scope_warning(dil, bas):
    from pathlib import Path
    metin = (Path(app.__file__).parent / "kilavuz" / f"kilavuz_{dil}.md").read_text(encoding="utf-8")
    ilk_paragraf = metin.split("\n\n")[1]
    assert ilk_paragraf.startswith("> **" + bas) and "WBLOCK" in ilk_paragraf
