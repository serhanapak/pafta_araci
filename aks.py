"""Run from a repository checkout: ``python aks.py ...``.

The command lives in ``pafta/cli_aks.py`` (installed as ``pafta-aks``); this
file only keeps the old path working and is not installed as a module.
"""
from pafta.cli_aks import *  # noqa: F401,F403 - re-export for scripts
from pafta.cli_aks import main

if __name__ == "__main__":
    main()
