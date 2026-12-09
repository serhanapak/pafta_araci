from types import SimpleNamespace

import pytest

from gui import grafik_oturumu as display


@pytest.mark.parametrize("count,allowed", [(0, False), (1, True), (2, True)])
def test_macos_checks_display_before_creating_cocoa(monkeypatch, count, allowed):
    monkeypatch.setattr(display, "sys", SimpleNamespace(platform="darwin", stderr=None))
    monkeypatch.delenv("QT_QPA_PLATFORM", raising=False)
    monkeypatch.setattr(display, "_macos_ekran_sayisi", lambda: count)
    assert display.baslangic_izinli_mi() is allowed


@pytest.mark.parametrize("platform,qt_platform", [("win32", "cocoa"), ("linux", "xcb"), ("darwin", "offscreen"), ("darwin", "minimal")])
def test_other_platforms_do_not_probe_coregraphics(monkeypatch, platform, qt_platform):
    monkeypatch.setattr(display, "sys", SimpleNamespace(platform=platform, stderr=None))
    monkeypatch.setenv("QT_QPA_PLATFORM", qt_platform)

    def unexpected():
        pytest.fail("CoreGraphics must not be called on this platform")

    monkeypatch.setattr(display, "_macos_ekran_sayisi", unexpected)
    assert display.baslangic_izinli_mi()


def test_probe_failure_is_logged_and_does_not_launch_cocoa(monkeypatch):
    from gui import gunluk
    monkeypatch.setattr(display, "sys", SimpleNamespace(platform="darwin", stderr=None))
    monkeypatch.delenv("QT_QPA_PLATFORM", raising=False)
    messages = []
    monkeypatch.setattr(gunluk, "_yaz", lambda *args: messages.append(args))

    def failed():
        raise OSError("display probe sentinel")

    monkeypatch.setattr(display, "_macos_ekran_sayisi", failed)
    assert not display.baslangic_izinli_mi()
    assert len(messages) == 1 and "display probe sentinel" in messages[0][1]


def test_entrypoint_stops_before_qapplication(monkeypatch):
    from gui import baslat
    monkeypatch.setattr(display, "baslangic_izinli_mi", lambda: False)
    assert baslat.main([]) == 2
