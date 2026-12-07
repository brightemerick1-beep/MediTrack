"""
Connection settings.

Values are read, in order of priority, from:
1. real environment variables (MEDITRACK_DB, MEDITRACK_USER, MEDITRACK_PASSWORD,
   MEDITRACK_HOST, MEDITRACK_PORT)
2. a `.env` file in the project root (copy `.env.example` to `.env`)
3. the defaults below.

Passwords are never written in the source code (DPG: privacy and security).
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
APP_NAME = "MediTrack"
APP_TAGLINE = "Patient Record System"
APP_VERSION = "2.0.0"


def _load_dotenv(path: Path) -> dict[str, str]:
    """Tiny .env reader so the project needs no extra package."""
    values: dict[str, str] = {}
    if not path.exists():
        return values
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


@dataclass(frozen=True)
class DatabaseConfig:
    dbname: str = "meditrack"
    user: str = "postgres"
    password: str = ""
    host: str = "localhost"
    port: str = "5432"

    @classmethod
    def load(cls) -> "DatabaseConfig":
        file_values = _load_dotenv(PROJECT_ROOT / ".env")

        def get(key: str, default: str) -> str:
            return os.environ.get(key) or file_values.get(key) or default

        return cls(
            dbname=get("MEDITRACK_DB", cls.dbname),
            user=get("MEDITRACK_USER", cls.user),
            password=get("MEDITRACK_PASSWORD", cls.password),
            host=get("MEDITRACK_HOST", cls.host),
            port=get("MEDITRACK_PORT", cls.port),
        )

    def as_kwargs(self) -> dict[str, str]:
        return {"dbname": self.dbname, "user": self.user, "password": self.password,
                "host": self.host, "port": self.port}

    @property
    def label(self) -> str:
        return f"{self.dbname} @ {self.host}:{self.port}"
