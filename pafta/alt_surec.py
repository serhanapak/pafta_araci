"""Platform options for background helpers; pipes and process lifetime stay intact."""
import subprocess
import sys
import time


def iptal_edilebilir_calistir(command, *, timeout, iptal_kontrol):
    """Run a piped helper, reaping it before propagating cancellation/errors."""
    from pafta.hata import AnalizIptalEdildi
    from pafta.dil import _m

    def kontrol():
        if iptal_kontrol():
            raise AnalizIptalEdildi(_m("Analiz kullanıcı tarafından iptal edildi"))

    kontrol()
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               **pencere_secenekleri())
    deadline = time.monotonic() + timeout
    try:
        while True:
            kontrol()
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise subprocess.TimeoutExpired(command, timeout)
            try:
                stdout, stderr = process.communicate(timeout=min(0.1, remaining))
                break
            except subprocess.TimeoutExpired:
                continue
        kontrol()
        stdout = stdout.decode("utf-8", errors="replace")
        stderr = stderr.decode("utf-8", errors="replace")
        if process.returncode:
            raise subprocess.CalledProcessError(process.returncode, command, stdout, stderr)
        return subprocess.CompletedProcess(command, process.returncode, stdout, stderr)
    except BaseException:
        if process.poll() is None:
            process.kill()
        process.communicate()
        raise


def pencere_secenekleri() -> dict[str, int]:
    # A windowed parent does not prevent a console-subsystem child (the DWG
    # reader or python.exe) from allocating a console. Do not detach it or
    # redirect its diagnostics: callers still own pipes, errors and timeouts.
    if sys.platform == "win32":
        return {"creationflags": subprocess.CREATE_NO_WINDOW}
    return {}
