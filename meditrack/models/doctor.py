"""Doctor model: a second subclass of Person (hierarchical inheritance)."""
from __future__ import annotations

from typing import Any, Mapping

from .base import ContactMixin, Person


class Doctor(ContactMixin, Person):
    def __init__(self, doctor_id: int | None, first_name: str, last_name: str,
                 license_no: str, specialty: str, department: str,
                 phone: str | None = None, email: str | None = None,
                 is_active: bool = True, completed_visits: int = 0,
                 upcoming_visits: int = 0, missed_visits: int = 0) -> None:
        super().__init__(doctor_id, first_name, last_name, phone, email=email)
        self.__license_no = license_no
        self.specialty = specialty
        self.department = department
        self.is_active = bool(is_active)
        self.completed_visits = int(completed_visits or 0)
        self.upcoming_visits = int(upcoming_visits or 0)
        self.missed_visits = int(missed_visits or 0)

    @classmethod
    def from_row(cls, row: Mapping[str, Any]) -> "Doctor":
        return cls(row["doctor_id"], row["first_name"], row["last_name"], row["license_no"],
                   row["specialty"], row["department"], row.get("phone"), row.get("email"),
                   row.get("is_active", True), row.get("completed_visits", 0),
                   row.get("upcoming_visits", 0), row.get("missed_visits", 0))

    @property
    def license_no(self) -> str:          # read-only: a licence number never changes
        return self.__license_no

    @property
    def role(self) -> str:
        return "Doctor"

    # Method overriding: doctors are addressed with their title.
    @property
    def full_name(self) -> str:
        return f"Dr. {super().full_name}"

    @property
    def total_visits(self) -> int:
        return self.completed_visits + self.upcoming_visits + self.missed_visits

    @property
    def attendance_rate(self) -> float:
        """Share of finished appointments that actually happened (0-100)."""
        done = self.completed_visits + self.missed_visits
        return 100.0 if done == 0 else round(100 * self.completed_visits / done, 1)

    def summary(self) -> str:
        status = "active" if self.is_active else "inactive"
        return f"{self.full_name}, {self.specialty} ({status})"
