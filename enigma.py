"""Command-line entry point: run `python3 enigma.py`.

The simulator itself lives in enigma_starter_simplified.py (Phase 2 imports it
under that name), so this file simply exposes it under the name the handout asks for.
"""
from enigma_starter_simplified import *  # noqa: F401,F403
from enigma_starter_simplified import main

if __name__ == "__main__":
    main()
