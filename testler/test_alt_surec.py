"""Console suppression must keep diagnostics, failures and deadlines intact."""
import json
import subprocess
import sys
import threading
import time
from types import SimpleNamespace

import pytest

from pafta import alt_surec, dwg_okuyucu, dxf_onfiltre


def test_prefilter_cancel_reaps_child_and_removes_partial_output(tmp_path, monkeypatch):
    from pafta.hata import AnalizIptalEdildi
    source = tmp_path / "source.dxf"
    source.write_bytes(b"source sentinel")
    target = tmp_path / "filtered.dxf"
    target.write_bytes(b"partial")
    started = threading.Event()
    children = []
    real_popen = subprocess.Popen

    def popen(*args, **kwargs):
        child = real_popen([sys.executable, "-c", "import time; time.sleep(30)"], **kwargs)
        children.append(child)
        started.set()
        return child

    monkeypatch.setattr(subprocess, "Popen", popen)
    monkeypatch.setattr(dxf_onfiltre, "kullanilmayan_bloklari_ayikla",
                        lambda *_: pytest.fail("cancellation must not fall back"))
    begin = time.monotonic()
    with pytest.raises(AnalizIptalEdildi):
        dxf_onfiltre._ayri_surecte_ayikla(source, target, iptal_kontrol=started.is_set)
    assert time.monotonic() - begin < 3
    assert children[0].poll() is not None
    assert not target.exists()
    assert source.read_bytes() == b"source sentinel"


def test_cancel_before_helper_does_not_start_child(monkeypatch):
    from pafta.hata import AnalizIptalEdildi
    monkeypatch.setattr(subprocess, "Popen", lambda *_a, **_k: pytest.fail("child started"))
    with pytest.raises(AnalizIptalEdildi):
        alt_surec.iptal_edilebilir_calistir(["unused"], timeout=1, iptal_kontrol=lambda: True)


def test_cancellable_helper_timeout_reaps_process(monkeypatch):
    children = []
    real_popen = subprocess.Popen

    def popen(*args, **kwargs):
        child = real_popen(*args, **kwargs)
        children.append(child)
        return child

    monkeypatch.setattr(subprocess, "Popen", popen)
    with pytest.raises(subprocess.TimeoutExpired):
        alt_surec.iptal_edilebilir_calistir(
            [sys.executable, "-c", "import time; time.sleep(30)"], timeout=0.1,
            iptal_kontrol=lambda: False)
    assert children[0].poll() is not None


def test_cancellable_helper_preserves_error_and_utf8():
    with pytest.raises(subprocess.CalledProcessError) as error:
        alt_surec.iptal_edilebilir_calistir(
            [sys.executable, "-c", "import sys; sys.stdout.buffer.write(b'\\xff'); sys.stderr.write('sentinel'); sys.exit(7)"],
            timeout=5, iptal_kontrol=lambda: False)
    assert error.value.returncode == 7
    assert error.value.stdout == "\ufffd"
    assert error.value.stderr == "sentinel"


@pytest.fixture(params=["win32", "darwin", "linux"])
def platform_options(request, monkeypatch):
    monkeypatch.setattr(alt_surec, "sys", SimpleNamespace(platform=request.param))
    # Windows exports this constant; other hosts do not. Only the platform
    # option function sees the simulated platform, never pathlib or Qt.
    monkeypatch.setattr(subprocess, "CREATE_NO_WINDOW", 0x08000000, raising=False)
    return {"creationflags": 0x08000000} if request.param == "win32" else {}


def test_platform_options(platform_options):
    assert alt_surec.pencere_secenekleri() == platform_options


@pytest.mark.parametrize("failure", ["stderr", "timeout", "start"])
def test_reader_keeps_error_and_timeout_contract(tmp_path, monkeypatch, platform_options, failure):
    source = tmp_path / "input.dwg"
    source.write_bytes(b"synthetic invalid DWG")
    monkeypatch.setattr(dwg_okuyucu, "_acadsharp_command", lambda: ["reader"])
    calls = []

    def run(command, **kwargs):
        calls.append(kwargs)
        assert command[1] == "convert"
        if failure == "timeout":
            raise subprocess.TimeoutExpired(command, kwargs["timeout"])
        if failure == "start":
            raise OSError("start sentinel")
        return subprocess.CompletedProcess(command, 2, "invalid JSON", "stderr sentinel")

    monkeypatch.setattr(dwg_okuyucu.subprocess, "run", run)
    with pytest.raises(dwg_okuyucu.DwgDonusumHatasi) as error:
        dwg_okuyucu.acadsharp_belge_hazirla(source, timeout=17)
    assert calls == [dict(capture_output=True, text=True, timeout=17, check=False, **platform_options)]
    assert ("stderr sentinel" if failure == "stderr" else "start sentinel" if failure == "start" else "17") in str(error.value)
    assert source.read_bytes() == b"synthetic invalid DWG"


def test_filter_keeps_pipe_protocol(tmp_path, monkeypatch, platform_options):
    result = dxf_onfiltre.OnFiltreSonucu(False, "test")
    calls = []

    def run(command, **kwargs):
        calls.append(kwargs)
        return subprocess.CompletedProcess(command, 0, dxf_onfiltre._json_sonuc(result), "")

    def fallback(*args):
        pytest.fail("successful helper must not fall back")

    monkeypatch.setattr(dxf_onfiltre, "_subprocess_run", run)
    monkeypatch.setattr(dxf_onfiltre, "kullanilmayan_bloklari_ayikla", fallback)
    actual = dxf_onfiltre._ayri_surecte_ayikla(tmp_path / "in.dxf", tmp_path / "out.dxf")
    assert actual.neden == "test"
    assert calls == [dict(capture_output=True, text=True, timeout=600, check=True, **platform_options)]


def test_hardware_probe_keeps_diagnostics_contract(monkeypatch, platform_options):
    from gui import donanim
    calls = []

    def run(command, **kwargs):
        calls.append(kwargs)
        return subprocess.CompletedProcess(command, 0, "probe result", "")

    monkeypatch.setattr(donanim.subprocess, "run", run)
    assert donanim._calistir("probe") == "probe result"
    assert calls == [dict(capture_output=True, text=True, encoding="utf-8", errors="replace",
                           timeout=3, check=True, **platform_options)]
