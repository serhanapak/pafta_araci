"""Swedish layer names: pelare = column, balk = beam; vägg (any wall) is not used."""
from pafta.katman import _siniflandir


def test_swedish_column_and_beam_layers():
    assert "KOLON" in _siniflandir("PELARE")
    assert "KOLON" in _siniflandir("K-PELARE")
    assert "KIRIS" in _siniflandir("BALK")
    assert "KIRIS" in _siniflandir("BALKAR")


def test_swedish_wall_word_alone_is_not_a_wall_layer():
    assert "PERDE" not in _siniflandir("VÄGG")
    assert "PERDE" not in _siniflandir("VAGGAR")
