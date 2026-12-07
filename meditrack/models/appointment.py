"""Appointment model (single inheritance from Entity)."""
from __future__ import annotations

from datetime import datetime
from typing import Any, Mapping

from .base import Entity, ValidationError


class Appointment(Entity):
    STATUSES: tuple[str, ...] = ("Scheduled", "Completed", "Cancelled", "No-Show")

    def __init__(self, appointment_id: int | None, patient_id: int, doctor_id: int,
                 scheduled_at: datetime, reason: str, status: str = "Scheduled",
                 patient_name: str = "", doctor_name: str = "", department: str = "",
                 patient_phone: str | None = None) -> None:
        super().__init__(appointment_id)
        self.patient_id = patient_id
        self.doctor_id = doctor_id
        self.scheduled_at = scheduled_at
        self.__reason = ""
        self.__status = "Scheduled"
        self.reason = reason
        self.status = status
        self.patient_name = patient_name
        self.doctor_name = doctor_name
        self.department = department
        self.patient_phone = patient_phone

    @classmethod
    def from_row(cls, row: Mapping[str, Any]) -> "Appointment":
        return cls(row["appointment_id"], row["patient_id"], row["doctor_id"],
                   row["scheduled_at"], row.get("reason") or "", row.get("status", "Scheduled"),
                   row.get("patient_name", ""), row.get("doctor_name", ""),
                   row.get("department", ""), row.get("patient_phone"))

    @classmethod
    def new(cls, patient_id: int, doctor_id: int, when: datetime, reason: str) -> "Appointment":
        """Factory for a booking that is not saved yet. Validates the time slot."""
        if when <= datetime.now():
            raise ValidationError("Appointments must be booked for a future date and time.")
        return cls(None, patient_id, doctor_id, when, reason)

    @property
    def reason(self) -> str:
        return self.__reason

    @reason.setter
    def reason(self, value: str) -> None:
        value = " ".join((value or "").split())
        if not value:
            raise ValidationError("Please give a reason for the visit.")
        if len(value) > 200:
            raise ValidationError("Reason must be 200 characters or fewer.")
        self.__reason = value

    @property
    def status(self) -> str:
        return self.__status

    @status.setter
    def status(self, value: str) -> None:
        if value not in self.STATUSES:
            raise ValidationError(f"Unknown status '{value}'.")
        self.__status = value

    @property
    def is_upcoming(self) -> bool:
        return self.status == "Scheduled" and self.scheduled_at >= datetime.now()

    def can_cancel(self) -> bool:
        return self.status == "Scheduled"

    def can_complete(self) -> bool:
        return self.status == "Scheduled"

    @property
    def date_label(self) -> str:
        return self.scheduled_at.strftime("%a %d %b %Y")

    @property
    def time_label(self) -> str:
        return self.scheduled_at.strftime("%H:%M")

    def summary(self) -> str:
        return (f"{self.date_label} {self.time_label}  {self.patient_name or self.patient_id}"
                f" with {self.doctor_name or self.doctor_id} [{self.status}]")
