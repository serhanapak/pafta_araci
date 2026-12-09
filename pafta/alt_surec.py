"""Platform options for background helpers; pipes and process lifetime stay intact."""
import subprocess
import sys


def pencere_secenekleri() -> dict[str, int]:
    # A windowed parent does not prevent a console-subsystem child (the DWG
    # reader or python.exe) from allocating a console. Do not detach it or
    # redirect its diagnostics: callers still own pipes, errors and timeouts.
    if sys.platform == "win32":
        return {"creationflags": subprocess.CREATE_NO_WINDOW}
    return {}
