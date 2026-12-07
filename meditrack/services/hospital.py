"""
HospitalService: the single object the GUI talks to (facade pattern).

It owns one repository per table group and keeps the latest results in
`Registry` objects, so pages can share data without asking the database again.
"""
from __future__ import annotations

from datetime import datetime

from ..database import (AppointmentRepository, AuditRepository, DashboardRepository, Database,
                        DoctorRepository, MedicationRepository, PatientRepository,
                        RecordRepository)
from ..models import (Appointment, AuditEntry, Doctor, Lookup, MedicalRecord, Medication,
                      Patient, ValidationError, VisitOutcome)
from .registry import Registry


class HospitalService:
    def __init__(self, db: Database) -> None:
        self.db = db
        self._patients_repo = PatientRepository(db)
        self._doctors_repo = DoctorRepository(db)
        self._appointments_repo = AppointmentRepository(db)
        self._medications_repo = MedicationRepository(db)
        self._records_repo = RecordRepository(db)
        self._audit_repo = AuditRepository(db)
        self.dashboard = DashboardRepository(db)

        self.patients: Registry[Patient] = Registry()
        self.doctors: Registry[Doctor] = Registry()
        self.appointments: Registry[Appointment] = Registry()
        self.medications: Registry[Medication] = Registry()
        self._lookups: dict[str, list[Lookup]] = {}

    @property
    def connection_label(self) -> str:
        return self.db.config.label

    # ----------------------------------------------------------------- patients
    def load_patients(self) -> list[Patient]:
        self.patients.replace_all(self._patients_repo.all())
        return self.patients.all()

    def add_patient(self, patient: Patient) -> Patient:
        self._patients_repo.add(patient)
        self.patients.add(patient)
        return patient

    def update_patient(self, patient: Patient) -> None:
        self._patients_repo.update(patient)
        self.patients.update(patient)

    def delete_patient(self, patient_id: int) -> None:
        self._patients_repo.delete(patient_id)
        self.patients.remove(patient_id)

    def patient_history(self, patient_id: int) -> list[MedicalRecord]:
        return self._patients_repo.history(patient_id)

    def districts(self) -> list[Lookup]:
        if "districts" not in self._lookups:
            self._lookups["districts"] = self._patients_repo.districts()
        return self._lookups["districts"]

    # ------------------------------------------------------------------ doctors
    def load_doctors(self) -> list[Doctor]:
        self.doctors.replace_all(self._doctors_repo.all())
        return self.doctors.all()

    def active_doctors(self) -> list[Doctor]:
        if not len(self.doctors):
            self.load_doctors()
        return self.doctors.filter(lambda d: d.is_active)

    # ------------------------------------------------------------- appointments
    def load_appointments(self) -> list[Appointment]:
        self.appointments.replace_all(self._appointments_repo.all())
        return self.appointments.all()

    def upcoming_appointments(self, limit: int | None = None) -> list[Appointment]:
        rows = self._appointments_repo.upcoming()
        return rows[:limit] if limit else rows

    def book_appointment(self, patient_id: int, doctor_id: int, when: datetime,
                         reason: str) -> Appointment:
        appointment = Appointment.new(patient_id, doctor_id, when, reason)
        self._appointments_repo.book(appointment)
        patient = self.patients.get(patient_id)
        doctor = self.doctors.get(doctor_id) or (self.load_doctors() and self.doctors.get(doctor_id))
        appointment.patient_name = patient.full_name if patient else ""
        if doctor:
            appointment.doctor_name, appointment.department = doctor.full_name, doctor.department
        return appointment

    def cancel_appointment(self, appointment_id: int) -> None:
        self._appointments_repo.cancel(appointment_id)

    def complete_visit(self, outcome: VisitOutcome) -> int:
        return self._appointments_repo.complete(outcome)

    def diagnoses(self) -> list[Lookup]:
        if "diagnoses" not in self._lookups:
            self._lookups["diagnoses"] = self._appointments_repo.diagnoses()
        return self._lookups["diagnoses"]

    # ----------------------------------------------------------------- pharmacy
    def load_medications(self) -> list[Medication]:
        self.medications.replace_all(self._medications_repo.all())
        return self.medications.all()

    def restock(self, medication_id: int, quantity: int) -> Medication | None:
        if quantity <= 0:                                        # validate in Python first,
            raise ValidationError("Restock quantity must be a positive number.")
        self._medications_repo.restock(medication_id, quantity)   # then the stored procedure,
        med = self.medications.get(medication_id)
        if med is not None:
            med.restock(quantity)                                 # then the in-memory object.
        return med

    def add_medication(self, med: Medication) -> Medication:
        self._medications_repo.add(med)
        self.medications.add(med)
        return med

    # ------------------------------------------------------------ records/audit
    def medical_records(self) -> list[MedicalRecord]:
        return self._records_repo.all()

    def audit_log(self, limit: int = 300) -> list[AuditEntry]:
        return self._audit_repo.recent(limit)

    def audit_details(self, log_id: int) -> tuple[dict | None, dict | None]:
        return self._audit_repo.details(log_id)
