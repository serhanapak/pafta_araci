"""Run from a repository checkout: ``python temizle.py ...``.

The command lives in ``pafta/cli_temizle.py`` (installed as ``pafta-temizle``); this
file only keeps the old path working and is not installed as a module.
"""
from pafta.cli_temizle import *  # noqa: F401,F403 - re-export for scripts
from pafta.cli_temizle import main

if __name__ == "__main__":
    main()
