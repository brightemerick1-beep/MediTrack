"""
Start MediTrack.

    $py run.py

Connection settings are read from .env (copy .env.example to .env first).
"""
import sys

from meditrack.gui.app import main

if __name__ == "__main__":
    sys.exit(main())

