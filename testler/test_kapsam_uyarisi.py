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
    assert "one file = one floor = one reinforced-concrete formwork plan" in k and "WBLOCK" in k


@pytest.mark.parametrize("dil", ["dil", "dil_de", "dil_fr", "dil_it", "dil_es", "dil_sv"])
def test_every_language_translates_the_scope_hint(dil):
    tablo = getattr(importlib.import_module(f"gui.{dil}"), "TR" if dil == "dil" else dil[-2:].upper())
    ceviri = tablo[_ipucu_anahtari()]
    assert "WBLOCK" in ceviri and ceviri != _ipucu_anahtari()
    if dil == "dil":
        assert "bir dosya = bir kat = bir betonarme kalıp planı" in ceviri
