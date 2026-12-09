from paketleme.veri_gizliligi import dagitim_verisi_mi


def test_installer_paths_excluded_but_licences_and_runtime_metadata_kept():
    for name in ("direct_url.json", "RECORD", "INSTALLER", "REQUESTED"):
        assert not dagitim_verisi_mi(f"pafta_araci-0.2.0.dist-info/{name}")
        assert not dagitim_verisi_mi(f"subdir\\numpy-1.dist-info\\{name}")
    for name in ("METADATA", "WHEEL", "entry_points.txt", "licenses/LICENSE.txt"):
        assert dagitim_verisi_mi(f"pafta_araci-0.2.0.dist-info/{name}")
    assert dagitim_verisi_mi("application/RECORD")
