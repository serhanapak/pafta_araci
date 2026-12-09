"""Source occurrence resolution must preserve identity without redundant scans."""
from pafta.kat import _kaynak_zinciri_coz


class NoScanMapping(dict):
    def values(self):
        raise AssertionError('Resolved/empty chains must not scan all occurrences')


def test_empty_and_mapped_source_chains_do_not_scan_document():
    mapping = NoScanMapping({'W1': {'kaynak_insert_handle': 'S1'},
                             'W2': {'kaynak_insert_handle': 'S2'}})
    assert _kaynak_zinciri_coz((), mapping, True) == ()
    assert _kaynak_zinciri_coz(('W1', 'W2', 'W1'), mapping, True) == ('S1', 'S2')
    assert _kaynak_zinciri_coz(('UNKNOWN',), mapping, False) == ('UNKNOWN',)


def test_source_chain_keeps_known_sources_and_rejects_isolated_unknowns():
    mapping = {'W1': {'kaynak_insert_handle': 'S1'},
               'W2': {'kaynak_insert_handle': 'S2'},
               'EMPTY': {'kaynak_insert_handle': ''}}
    assert _kaynak_zinciri_coz(('S1', 'W2', 'UNKNOWN', 'W1', 'EMPTY'), mapping, True) == ('S1', 'S2')
    assert _kaynak_zinciri_coz(('S1', 'W2', 'UNKNOWN', 'W1'), mapping, False) == ('S1', 'S2', 'UNKNOWN')
