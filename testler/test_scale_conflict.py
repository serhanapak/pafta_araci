"""SCA-001: independently sufficient scales cannot be resolved by population."""
import pytest
from tools.scale_audit import scenario, add_group
from pafta.etiket_olcek import etiket_olcek_onerisi, kalibrasyon_referanslari


@pytest.mark.parametrize('kind', ['pline', 'hatch', 'line'])
@pytest.mark.parametrize('layer', ['COLUMN', 'COLUMN_DET3', 'PENC3'])
@pytest.mark.parametrize('count', [11, 20])
def test_strong_minority_is_not_outvoted(kind, layer, count):
    # Five positions against at most twenty: a quarter or more of the leader.
    result = etiket_olcek_onerisi(scenario(kind=kind, layer=layer, count=count))
    assert result.durum == 'CELISKILI'
    assert result.cm_per_birim is None
    assert any(scale == 5000 and n == 5 for _, scale, n in result.rakip)
    with pytest.raises(ValueError):
        kalibrasyon_referanslari(result)


@pytest.mark.parametrize('kind', ['pline', 'hatch', 'line'])
@pytest.mark.parametrize('layer', ['COLUMN', 'COLUMN_DET3', 'PENC3'])
@pytest.mark.parametrize('count', [21, 100])
def test_small_second_group_travels_with_the_suggestion(kind, layer, count):
    # Below a quarter of the leader the second scale no longer withdraws the
    # suggestion (real sheets carry details next to the plan, docs §67); it
    # is reported with it.
    result = etiket_olcek_onerisi(scenario(kind=kind, layer=layer, count=count))
    assert result.durum == 'ONERI'
    assert result.cm_per_birim == 2500
    assert any(scale == 5000 and n == 5 for _, scale, n in result.rakip)
    assert kalibrasyon_referanslari(result)


@pytest.mark.parametrize('kind', ['pline', 'hatch', 'line'])
@pytest.mark.parametrize('layer,count,scale', [
    ('COLUMN', 0, 2500), ('COLUMN', 4, 2500), ('COLUMN', 100, 5000),
    ('DETAY', 30, 2500), ('KESIT', 30, 2500)])
def test_single_scale_and_excluded_details_remain_usable(kind, layer, count, scale):
    result = etiket_olcek_onerisi(scenario(kind=kind, layer=layer, count=count, scale=scale))
    assert result.durum == 'ONERI'
    assert result.cm_per_birim == 5000


def test_duplicates_do_not_create_a_strong_minority():
    doc = scenario(count=4, copies=5)
    result = etiket_olcek_onerisi(doc)
    assert result.durum == 'ONERI'
    assert result.eslesme_adedi == 5


def test_line_fallback_cannot_erase_closed_geometry_conflict():
    doc = scenario(count=5)
    add_group(doc, seed=1, count=20, scale=2500, layer='COLUMN', kind='line', offset=200)
    assert etiket_olcek_onerisi(doc).durum == 'CELISKILI'
