"""Clinical records, prescriptions, audit entries and small immutable value types."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from typing import Any, Mapping, NamedTuple

from .base import Entity, ValidationError


# ---------------------------------------------------------------- value objects
class Lookup(NamedTuple):
    """Immutable (id, label) pair used for districts, diagnoses, etc."""
    id: int
    label: str


@dataclass(frozen=True)
class Prescription:
    """An immutable prescription line (frozen dataclass = tuple-like, cannot be changed)."""
    medication_id: int
    dosage: str
    frequency: str
    duration_days: int
    quantity: int

    def __post_init__(self) -> None:
        if not self.dosage.strip() or not self.frequency.strip():
            raise ValidationError("Dosage and frequency are required.")
        if not 1 <= self.duration_days <= 365:
            raise ValidationError("Duration must be between 1 and 365 days.")
        if self.quantity <= 0:
            raise ValidationError("Quantity must be a positive number.")


@dataclass(frozen=True)
class VisitOutcome:
    """Everything a doctor enters when completing a visit."""
    appointment_id: int
    diagnosis_id: int
    symptoms: str
    notes: str = ""
    weight_kg: float | None = None
    temperature_c: float | None = None
    prescription: Prescription | None = None

    def __post_init__(self) -> None:
        if not self.symptoms.strip():
            raise ValidationError("Please describe the symptoms.")
        if self.weight_kg is not None and not 0.5 <= self.weight_kg <= 400:
            raise ValidationError("Weight must be between 0.5 and 400 kg.")
        if self.temperature_c is not None and not 30 <= self.temperature_c <= 45:
            raise ValidationError("Temperature must be between 30 and 45 °C.")


# --------------------------------------------------------------------- entities
class MedicalRecord(Entity):
    """One line of a patient's clinical history (from v_patient_history)."""

    def __init__(self, patient_id: int, patient_name: str, visit_date: date, doctor: str,
                 icd_code: str, diagnosis: str, symptoms: str = "", notes: str | None = None,
                 medication: str | None = None, dosage: str | None = None,
                 frequency: str | None = None, duration_days: int | None = None) -> None:
        super().__init__(None)
        self.patient_id = patient_id
        self.patient_name = patient_name
        self.visit_date = visit_date
        self.doctor = doctor
        self.icd_code = icd_code
        self.diagnosis = diagnosis
        self.symptoms = symptoms
        self.notes = notes
        self.medication = medication
        self.dosage = dosage
        self.frequency = frequency
        self.duration_days = duration_days

    @classmethod
    def from_row(cls, row: Mapping[str, Any]) -> "MedicalRecord":
        return cls(row["patient_id"], row["patient_name"], row["visit_date"], row["doctor"],
                   row["icd_code"], row["diagnosis"], row.get("symptoms") or "",
                   row.get("treatment_notes"), row.get("medication"), row.get("dosage"),
                   row.get("frequency"), row.get("duration_days"))

    @property
    def treatment(self) -> str:
        if not self.medication:
            return "No medication"
        bits = [self.medication, self.dosage, self.frequency]
        if self.duration_days:
            bits.append(f"{self.duration_days} days")
        return ", ".join(b for b in bits if b)

    def summary(self) -> str:
        return f"{self.visit_date}: {self.diagnosis} ({self.icd_code}) by {self.doctor}"


class AuditEntry(Entity):
    OPERATIONS: tuple[str, ...] = ("INSERT", "UPDATE", "DELETE")

    def __init__(self, log_id: int, table_name: str, operation: str, row_id: int | None,
                 changed_by: str, changed_at: datetime) -> None:
        super().__init__(log_id)
        if operation not in self.OPERATIONS:
            raise ValidationError(f"Unknown audit operation {operation}.")
        self.table_name = table_name
        self.operation = operation
        self.row_id = row_id
        self.changed_by = changed_by
        self.changed_at = changed_at

    @classmethod
    def from_row(cls, row: Mapping[str, Any]) -> "AuditEntry":
        return cls(row["log_id"], row["table_name"], row["operation"], row.get("row_id"),
                   row["changed_by"], row["changed_at"])

    @property
    def action_label(self) -> str:
        verb = {"INSERT": "Created", "UPDATE": "Updated", "DELETE": "Deleted"}[self.operation]
        noun = self.table_name.replace("_", " ").rstrip("s")
        return f"{verb} {noun} #{self.row_id}"

    def summary(self) -> str:
        return f"{self.changed_at:%d %b %H:%M}  {self.action_label} by {self.changed_by}"
