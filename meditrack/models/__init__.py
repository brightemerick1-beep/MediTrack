"""Domain model: plain Python classes, no Qt and no SQL."""
from .appointment import Appointment
from .base import ContactMixin, Entity, Person, ValidationError
from .doctor import Doctor
from .medication import Medication, StockStatus
from .patient import Patient
from .records import AuditEntry, Lookup, MedicalRecord, Prescription, VisitOutcome

__all__ = [
    "Entity", "Person", "ContactMixin", "ValidationError",
    "Patient", "Doctor", "Appointment", "Medication", "StockStatus",
    "MedicalRecord", "AuditEntry", "Prescription", "VisitOutcome", "Lookup",
]
