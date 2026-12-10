"""Runs inside the frozen application; writes evidence without console stdout."""
import json
from pathlib import Path
import sys


def kontrol(dizin: str) -> int:
    from PySide6.QtWidgets import QApplication
    from PySide6.QtGui import QPixmap
    from gui.marka import VARLIKLAR, AcilisEkrani, MarkaLogosu, kimligi_kur, surum
    from gui.dil import DIL, _t

    target = Path(dizin)
    target.mkdir(parents=True, exist_ok=True)
    app = QApplication.instance() or QApplication(sys.argv[:1])
    kimligi_kur(app)
    evidence = {"frozen": bool(getattr(sys, "frozen", False)), "version": surum(),
                "language": DIL, "startup_text": _t("Loading application modules…"),
                "application_name": app.applicationName(), "display_name": app.applicationDisplayName(),
                "desktop_file_name": app.desktopFileName(), "icon_sizes": []}
    try:
        assert evidence["frozen"], "This check must run inside the built application"
        assert not app.windowIcon().isNull()
        for size in (16, 32, 48, 64, 128, 256, 512, 1024):
            pixmap = QPixmap(str(VARLIKLAR / f"icon_{size}.png"))
            assert not pixmap.isNull() and pixmap.width() == size
            evidence["icon_sizes"].append(size)
        for name in ("logo_light.png", "logo_dark.png", "report_header.png", "splash.png"):
            assert not QPixmap(str(VARLIKLAR / name)).isNull(), name
        splash = AcilisEkrani()
        splash.show()
        splash.asama("Package identity check")
        assert splash.grab().save(str(target / "startup.png"))
        splash.close()
        logo = MarkaLogosu()
        logo.show()
        app.processEvents()
        assert logo.grab().save(str(target / "logo.png"))
        logo.close()
        if sys.platform == "darwin":
            import hashlib
            import plistlib
            contents = Path(sys.executable).parent.parent
            with (contents / "Info.plist").open("rb") as stream:
                info = plistlib.load(stream)
            assert info["CFBundleName"] == app.applicationName()
            assert info["CFBundleDisplayName"] == app.applicationDisplayName()
            assert info["CFBundleShortVersionString"] == surum()
            bundled_icon = contents / "Resources" / info["CFBundleIconFile"]
            assert hashlib.sha256(bundled_icon.read_bytes()).digest() == hashlib.sha256((VARLIKLAR / "SCA.icns").read_bytes()).digest()
            evidence["bundle"] = {k: info[k] for k in ("CFBundleName", "CFBundleDisplayName", "CFBundleShortVersionString", "CFBundleIconFile", "CFBundleIdentifier")}
        if sys.platform == "win32":
            import ctypes
            shell = ctypes.windll.shell32
            shell.ExtractIconExW.argtypes = [ctypes.c_wchar_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint]
            assert shell.ExtractIconExW(sys.executable, -1, None, None, 0) > 0, "EXE icon missing"
            version = ctypes.windll.version
            size = version.GetFileVersionInfoSizeW(ctypes.c_wchar_p(sys.executable), None)
            assert size > 0, "EXE version resource missing"
            data = ctypes.create_string_buffer(size)
            assert version.GetFileVersionInfoW(ctypes.c_wchar_p(sys.executable), 0, size, data)
            pointer, length = ctypes.c_void_p(), ctypes.c_uint()
            assert version.VerQueryValueW(data, ctypes.c_wchar_p("\\"), ctypes.byref(pointer), ctypes.byref(length))
            fixed = ctypes.cast(pointer, ctypes.POINTER(ctypes.c_uint32))
            actual = [fixed[2] >> 16, fixed[2] & 65535, fixed[3] >> 16, fixed[3] & 65535]
            import re
            assert actual == [int(p) for p in re.match(r"(\d+)\.(\d+)\.(\d+)", surum()).groups()] + [0]
            evidence["exe_file_version"] = actual
        evidence["status"] = "passed"
    except Exception as exc:
        evidence["status"] = "failed"
        evidence["error"] = f"{type(exc).__name__}: {exc}"
    (target / "identity.json").write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if evidence["status"] == "passed" else 1
