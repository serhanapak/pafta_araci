"""What the computer offers: memory, processor cores and graphics (GPU).

The interface adapts to it without changing any analysis result:
- before an analysis it compares the memory the analysis is expected to add
  with the free memory and warns instead of letting the machine swap;
- on a machine with few cores the analysis thread runs at low priority so
  the window stays responsive;
- after an analysis or when a drawing is closed, freed memory is handed back
  to the operating system where the platform allows it.

Only the standard library is used (no psutil); every probe returns None when
the platform does not expose the value, and never raises.
"""
from __future__ import annotations

import ctypes
import gc
import os
import re
import subprocess
import sys
import time
from dataclasses import dataclass
from pafta.alt_surec import pencere_secenekleri

GIB = 1024 ** 3

# Measured on real sheets (docs §41): reading puts the drawing in memory; the
# analysis and the result file then add about half of what reading added
# (G04: +1140 MB reading, +540 MB analysis and saving).
ANALIZ_EK_BELLEK_ORANI = 0.5
# Below this the machine counts as a low-memory one (8 GB machines report a
# little under or exactly 8 GiB).
DUSUK_BELLEK = 8.5 * GIB
YUKSEK_BELLEK = 15.5 * GIB

_YAZILIM_GPU = ("llvmpipe", "softpipe", "swiftshader", "software", "gdi generic",
                "microsoft basic render", "swrast")


@dataclass(frozen=True)
class GpuBilgisi:
    uretici: str
    aygit: str
    surum: str

    @property
    def yazilim(self) -> bool:
        """True when OpenGL is drawn by the processor (no real graphics card)."""
        metin = f"{self.uretici} {self.aygit}".casefold()
        return any(ad in metin for ad in _YAZILIM_GPU)


@dataclass(frozen=True)
class Donanim:
    toplam_bellek: int | None
    bos_bellek: int | None
    cekirdek: int
    gpu: GpuBilgisi | None = None

    @property
    def sinif(self) -> str:
        """DUSUK, ORTA or YUKSEK: how much the interface may ask of the machine."""
        if (self.toplam_bellek is not None and self.toplam_bellek < DUSUK_BELLEK) or self.cekirdek <= 2:
            return "DUSUK"
        if self.toplam_bellek is not None and self.toplam_bellek >= YUKSEK_BELLEK and self.cekirdek >= 6:
            return "YUKSEK"
        return "ORTA"


# --- memory ---------------------------------------------------------------

def _meminfo(metin: str) -> tuple[int | None, int | None]:
    """MemTotal / MemAvailable from Linux /proc/meminfo (kB)."""
    degerler = {}
    for satir in metin.splitlines():
        m = re.match(r"(\w+):\s+(\d+)\s*kB", satir)
        if m:
            degerler[m.group(1)] = int(m.group(2)) * 1024
    bos = degerler.get("MemAvailable")
    if bos is None and "MemFree" in degerler:
        bos = degerler["MemFree"] + degerler.get("Cached", 0) + degerler.get("Buffers", 0)
    return degerler.get("MemTotal"), bos


def _vm_stat(metin: str) -> int | None:
    """Free memory from macOS vm_stat: free, inactive, speculative and purgeable pages."""
    m = re.search(r"page size of (\d+) bytes", metin)
    if not m:
        return None
    sayfa = int(m.group(1))
    toplam = 0
    bulundu = False
    for ad in ("Pages free", "Pages inactive", "Pages speculative", "Pages purgeable"):
        k = re.search(rf"^{ad}:\s+(\d+)\.?$", metin, re.M)
        if k:
            toplam += int(k.group(1))
            bulundu = True
    return toplam * sayfa if bulundu else None


def _calistir(*komut: str) -> str | None:
    try:
        return subprocess.run(komut, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=3, check=True,
                              **pencere_secenekleri()).stdout
    except (OSError, subprocess.SubprocessError):
        return None


def _windows_bellek() -> tuple[int | None, int | None]:
    class MEMORYSTATUSEX(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]

    durum = MEMORYSTATUSEX()
    durum.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(durum)):  # type: ignore[attr-defined]
        return None, None
    return int(durum.ullTotalPhys), int(durum.ullAvailPhys)


def bellek() -> tuple[int | None, int | None]:
    """(total, free) physical memory in bytes; None where unknown."""
    try:
        if sys.platform.startswith("linux"):
            with open("/proc/meminfo", encoding="ascii") as f:
                return _meminfo(f.read())
        if sys.platform == "darwin":
            toplam = _calistir("sysctl", "-n", "hw.memsize")
            vm = _calistir("vm_stat")
            return (int(toplam) if toplam and toplam.strip().isdigit() else None,
                    _vm_stat(vm) if vm else None)
        if sys.platform == "win32":
            return _windows_bellek()
    except Exception:  # noqa: BLE001 - a probe never stops the program
        pass
    return None, None


def surec_bellegi() -> int | None:
    """Memory the program itself uses now (resident set), in bytes."""
    try:
        if sys.platform.startswith("linux"):
            with open("/proc/self/statm", encoding="ascii") as f:
                return int(f.read().split()[1]) * os.sysconf("SC_PAGE_SIZE")
        if sys.platform == "darwin":
            cikti = _calistir("ps", "-o", "rss=", "-p", str(os.getpid()))
            return int(cikti.strip()) * 1024 if cikti and cikti.strip().isdigit() else None
        if sys.platform == "win32":
            class PMC(ctypes.Structure):
                _fields_ = [("cb", ctypes.c_ulong), ("PageFaultCount", ctypes.c_ulong),
                            ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                            ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
                            ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                            ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                            ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t)]

            from ctypes import wintypes

            sayac = PMC()
            sayac.cb = ctypes.sizeof(PMC)
            kernel32 = ctypes.windll.kernel32  # type: ignore[attr-defined]
            # HANDLE is 64-bit: without restype ctypes truncates it to a C int.
            kernel32.GetCurrentProcess.restype = wintypes.HANDLE
            surec = kernel32.GetCurrentProcess()
            # K32GetProcessMemoryInfo lives in kernel32 since Windows 7;
            # psapi.dll keeps the older name.
            for kutuphane, ad in ((kernel32, "K32GetProcessMemoryInfo"),
                                  (ctypes.windll.psapi, "GetProcessMemoryInfo")):  # type: ignore[attr-defined]
                islev = getattr(kutuphane, ad, None)
                if islev is None:
                    continue
                islev.argtypes = [wintypes.HANDLE, ctypes.POINTER(PMC), wintypes.DWORD]
                islev.restype = wintypes.BOOL
                if islev(surec, ctypes.byref(sayac), sayac.cb):
                    return int(sayac.WorkingSetSize)
    except Exception:  # noqa: BLE001
        pass
    return None


def bellegi_birak() -> None:
    """Collect garbage and hand freed memory back to the operating system.

    Python keeps freed memory for reuse; after a 2 GB drawing is closed the
    process would otherwise keep its peak size.
    """
    gc.collect()
    try:
        if sys.platform.startswith("linux"):
            ctypes.CDLL("libc.so.6").malloc_trim(0)
        elif sys.platform == "darwin":
            libc = ctypes.CDLL("/usr/lib/libSystem.B.dylib")
            libc.malloc_zone_pressure_relief(None, 0)
    except Exception:  # noqa: BLE001 - optional on every platform
        pass


def analiz_bellek_uyarisi(okuma_artisi: int | None, bos: int | None) -> tuple[int, int] | None:
    """(expected extra memory, free memory) when the analysis would not fit."""
    if not okuma_artisi or bos is None or okuma_artisi <= 0:
        return None
    gerekli = int(okuma_artisi * ANALIZ_EK_BELLEK_ORANI)
    # Keep a margin for the operating system and the window itself.
    if gerekli + 256 * 1024 ** 2 > bos:
        return gerekli, bos
    return None


# --- processor and graphics -----------------------------------------------

def cekirdek_sayisi() -> int:
    sayac = getattr(os, "process_cpu_count", None)
    sayi = sayac() if sayac else None
    return max(1, sayi or os.cpu_count() or 1)


def gpu_bilgisi() -> GpuBilgisi | None:
    """OpenGL vendor, renderer and version; None without a graphics context.

    Needs a running QGuiApplication; offscreen/headless platforms give None.
    """
    try:
        from PySide6.QtGui import QGuiApplication, QOffscreenSurface, QOpenGLContext

        if QGuiApplication.instance() is None:
            return None
        baglam = QOpenGLContext()
        if not baglam.create():
            return None
        yuzey = QOffscreenSurface()
        yuzey.setFormat(baglam.format())
        yuzey.create()
        if not yuzey.isValid() or not baglam.makeCurrent(yuzey):
            return None
        try:
            f = baglam.functions()
            uretici, aygit, surum = (str(f.glGetString(k) or "") for k in (0x1F00, 0x1F01, 0x1F02))
        finally:
            baglam.doneCurrent()
        if not (uretici or aygit):
            return None
        return GpuBilgisi(uretici, aygit, surum)
    except Exception:  # noqa: BLE001
        return None


def islemci_olcumu(sure: float = 0.2) -> float:
    """Simple single-core speed score: geometry-like float work per second.

    The analysis runs on one core; this number only compares machines.
    """
    import math

    adim = 0
    bitis = time.perf_counter() + sure
    x = 0.0
    while time.perf_counter() < bitis:
        for i in range(2000):
            x += math.hypot(i * 0.5, 3.0 - i) * math.cos(i)
        adim += 2000
    return adim / sure


def oku(gpu: bool = False) -> Donanim:
    toplam, bos = bellek()
    return Donanim(toplam, bos, cekirdek_sayisi(), gpu_bilgisi() if gpu else None)
