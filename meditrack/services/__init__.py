"""Application services.

`Registry` (pure Python) is importable without a database driver;
import `HospitalService` from `meditrack.services.hospital`.
"""
from .registry import Registry

__all__ = ["Registry"]
