"""
PostgreSQL connection handling (psycopg2).

`Database.transaction()` yields a cursor; everything run on it is committed
together when the block ends, or rolled back together if anything fails.
Database errors are turned into `DatabaseError` with a message that is safe
to show in a message box.
"""
from __future__ import annotations

from contextlib import contextmanager
from typing import Iterator

import psycopg2
import psycopg2.extras
from psycopg2 import errors, pool

from ..config import DatabaseConfig


class DatabaseError(Exception):
    """A database problem explained in plain language."""


# Friendlier wording for constraint names defined in 01_create_database_and_tables.sql
_CONSTRAINT_MESSAGES = {
    "uq_patient_identity": "A patient with the same name, date of birth and phone already exists.",
    "uq_doctor_slot": "That doctor already has an appointment at this time.",
    "uq_medication": "That medication (name, form and strength) already exists.",
    "uq_rx_line": "This medication is already on the prescription.",
    "chk_patient_email": "Please enter a valid e-mail address.",
    "chk_patient_dob": "Date of birth cannot be in the future.",
    "chk_stock": "Stock cannot go below zero.",
    "chk_weight": "Weight must be between 0.5 and 400 kg.",
    "chk_temp": "Temperature must be between 30 and 45 °C.",
}


def _explain(exc: psycopg2.Error) -> str:
    diag = getattr(exc, "diag", None)
    name = getattr(diag, "constraint_name", None)
    if name in _CONSTRAINT_MESSAGES:
        return _CONSTRAINT_MESSAGES[name]
    if isinstance(exc, errors.ForeignKeyViolation):
        detail = (diag.message_detail if diag else None) or ""
        if "still referenced" in str(exc) or "still referenced" in detail:
            return ("This record is linked to other records (for example appointments) "
                    "and cannot be deleted.")
        return "This refers to a record that does not exist."
    message = getattr(diag, "message_primary", None)
    return message or str(exc).strip()


class Database:
    """Owns the connection pool. One instance is shared by the whole application."""

    def __init__(self, config: DatabaseConfig | None = None) -> None:
        self.config = config or DatabaseConfig.load()
        try:
            self._pool = pool.SimpleConnectionPool(1, 5, connect_timeout=5,
                                                   **self.config.as_kwargs())
        except psycopg2.OperationalError as exc:
            raise DatabaseError(
                f"Could not connect to PostgreSQL ({self.config.label}).\n\n"
                f"{str(exc).strip()}\n\nCheck that PostgreSQL is running and that the "
                "settings in your .env file are correct.") from exc

    @contextmanager
    def transaction(self) -> Iterator[psycopg2.extras.RealDictCursor]:
        """BEGIN ... COMMIT, or ROLLBACK on any error."""
        conn = self._pool.getconn()
        try:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                yield cur
            conn.commit()
        except psycopg2.Error as exc:
            conn.rollback()
            raise DatabaseError(_explain(exc)) from exc
        except Exception:
            conn.rollback()
            raise
        finally:
            self._pool.putconn(conn)

    # Short-hands used by the repositories ------------------------------------
    def fetch_all(self, sql: str, params: tuple | dict | None = None) -> list[dict]:
        with self.transaction() as cur:
            cur.execute(sql, params)
            return [dict(r) for r in cur.fetchall()]

    def fetch_one(self, sql: str, params: tuple | dict | None = None) -> dict | None:
        with self.transaction() as cur:
            cur.execute(sql, params)
            row = cur.fetchone()
            return dict(row) if row else None

    def execute(self, sql: str, params: tuple | dict | None = None) -> int:
        with self.transaction() as cur:
            cur.execute(sql, params)
            return cur.rowcount

    def close(self) -> None:
        self._pool.closeall()
