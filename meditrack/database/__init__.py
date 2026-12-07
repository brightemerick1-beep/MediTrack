"""PostgreSQL access layer."""
from .connection import Database, DatabaseError
from .repositories import (AppointmentRepository, AuditRepository, DashboardRepository,
                           DoctorRepository, MedicationRepository, PatientRepository,
                           RecordRepository, Repository)

__all__ = [
    "Database", "DatabaseError", "Repository",
    "PatientRepository", "DoctorRepository", "AppointmentRepository",
    "MedicationRepository", "RecordRepository", "AuditRepository", "DashboardRepository",
]
