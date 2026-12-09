"""Reject a macOS launch without an accessible display before Cocoa can abort."""
import ctypes
import os
import sys


def _macos_ekran_sayisi() -> int:
    graphics = ctypes.CDLL("/System/Library/Frameworks/CoreGraphics.framework/CoreGraphics")
    get_displays = graphics.CGGetActiveDisplayList
    get_displays.argtypes = [ctypes.c_uint32, ctypes.c_void_p, ctypes.POINTER(ctypes.c_uint32)]
    get_displays.restype = ctypes.c_int32
    count = ctypes.c_uint32()
    result = get_displays(0, None, ctypes.byref(count))
    if result != 0:
        raise OSError(f"CGGetActiveDisplayList returned {result}")
    return count.value


def baslangic_izinli_mi() -> bool:
    # Offscreen/minimal are intentional test platforms, not a substitute for
    # the user's visible application. Never select one automatically.
    qt_platform = os.environ.get("QT_QPA_PLATFORM", "cocoa").split(":", 1)[0]
    if sys.platform != "darwin" or qt_platform != "cocoa":
        return True
    try:
        if _macos_ekran_sayisi() > 0:
            return True
        detail = "CGGetActiveDisplayList: 0 accessible displays"
    except OSError as exc:
        detail = str(exc)
    from gui.dil import _t
    from gui import gunluk
    message = _t("macOS did not provide an accessible display. Open Structural CAD Analyzer from Finder in your normal desktop session.")
    gunluk._yaz("startup display unavailable", f"{message}\n{detail}")
    if sys.stderr is not None:
        sys.stderr.write(f"{message}\n{detail}\n")
    return False
