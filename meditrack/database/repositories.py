"""
Repositories: the only classes that contain SQL.

Each repository turns database rows into model objects, so the GUI works with
`Patient`, `Doctor`, ... and never sees SQL (encapsulation). `Repository` is an
abstract base class (an "interface"): every subclass must say which model it
produces and how to list all of its records.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Generic, TypeVar

from ..models import (Appointment, AuditEntry, Doctor, Entity, Lookup, MedicalRecord,
                      Medication, Patient, VisitOutcome)
from .connection import Database

T = TypeVar("T", bound=Entity)


class Repository(ABC, Generic[T]):
    model: type[T]

    def __init__(self, db: Database) -> None:
        self._db = db

    def _many(self, sql: str, params: tuple | None = None) -> list[T]:
        return [self.model.from_row(r) for r in self._db.fetch_all(sql, params)]  # type: ignore[misc]

    @abstractmethod
    def all(self) -> list[T]:
        """Every record of this type."""


# --------------------------------------------------------------------- patients
class PatientRepository(Repository[Patient]):
    model = Patient

    SQL_ALL = """
        SELECT p.patient_id, p.first_name, p.last_name, p.date_of_birth, p.gender,
               p.blood_group, p.phone, p.email, p.address, p.district_id,
               d.name AS district, p.registered_on
        FROM patients p LEFT JOIN districts d ON d.district_id = p.district_id
        ORDER BY p.last_name, p.first_name"""
    SQL_INSERT = """
        INSERT INTO patients (first_name, last_name, date_of_birth, gender, blood_group,
                              phone, email, address, district_id)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING patient_id"""
    SQL_UPDATE = """
        UPDATE patients SET first_name=%s, last_name=%s, date_of_birth=%s, gender=%s,
               blood_group=%s, phone=%s, email=%s, address=%s, district_id=%s
        WHERE patient_id=%s"""
    SQL_DELETE = "DELETE FROM patients WHERE patient_id=%s"
    SQL_HISTORY = """
        SELECT patient_id, patient_name, visit_date, doctor, icd_code, diagnosis, symptoms,
               treatment_notes, medication, dosage, frequency, duration_days
        FROM v_patient_history WHERE patient_id=%s ORDER BY visit_date DESC"""
    SQL_DISTRICTS = "SELECT district_id AS id, name AS label FROM districts ORDER BY name"

    def all(self) -> list[Patient]:
        return self._many(self.SQL_ALL)

    def add(self, patient: Patient) -> Patient:
        row = self._db.fetch_one(self.SQL_INSERT, patient.to_db())
        patient.assign_id(row["patient_id"])
        return patient

    def update(self, patient: Patient) -> None:
        self._db.execute(self.SQL_UPDATE, (*patient.to_db(), patient.id))

    def delete(self, patient_id: int) -> None:
        self._db.execute(self.SQL_DELETE, (patient_id,))

    def history(self, patient_id: int) -> list[MedicalRecord]:
        return [MedicalRecord.from_row(r) for r in self._db.fetch_all(self.SQL_HISTORY, (patient_id,))]

    def districts(self) -> list[Lookup]:
        return [Lookup(r["id"], r["label"]) for r in self._db.fetch_all(self.SQL_DISTRICTS)]


# ---------------------------------------------------------------------- doctors
class DoctorRepository(Repository[Doctor]):
    model = Doctor

    SQL_ALL = """
        SELECT d.doctor_id, d.first_name, d.last_name, d.license_no, d.phone, d.email,
               d.is_active, s.name AS specialty, dep.name AS department,
               w.completed_visits, w.upcoming_visits, w.missed_visits
        FROM doctors d
        JOIN specialties s   ON s.specialty_id    = d.specialty_id
        JOIN departments dep ON dep.department_id = d.department_id
        JOIN v_doctor_workload w ON w.doctor_id   = d.doctor_id
        ORDER BY d.last_name, d.first_name"""

    def all(self) -> list[Doctor]:
        return self._many(self.SQL_ALL)

    def active(self) -> list[Doctor]:
        return [d for d in self.all() if d.is_active]


# ----------------------------------------------------------------- appointments
class AppointmentRepository(Repository[Appointment]):
    model = Appointment

    SQL_ALL = """
        SELECT a.appointment_id, a.patient_id, a.doctor_id, a.scheduled_at, a.status, a.reason,
               p.first_name || ' ' || p.last_name AS patient_name, p.phone AS patient_phone,
               'Dr. ' || d.first_name || ' ' || d.last_name AS doctor_name,
               dep.name AS department
        FROM appointments a
        JOIN patients p      ON p.patient_id      = a.patient_id
        JOIN doctors d       ON d.doctor_id       = a.doctor_id
        JOIN departments dep ON dep.department_id = d.department_id
        ORDER BY a.scheduled_at DESC"""
    SQL_UPCOMING = "SELECT *, 'Scheduled' AS status FROM v_upcoming_appointments"
    SQL_BOOK = "SELECT sp_book_appointment(%s,%s,%s,%s) AS id"
    SQL_CANCEL = "CALL sp_cancel_appointment(%s)"
    SQL_COMPLETE = "SELECT sp_complete_visit(%s,%s,%s,%s,%s,%s) AS id"
    SQL_PRESCRIBE = """
        INSERT INTO prescriptions (record_id, medication_id, dosage, frequency, duration_days, quantity)
        VALUES (%s,%s,%s,%s,%s,%s)"""
    SQL_DIAGNOSES = "SELECT diagnosis_id AS id, icd_code || '  ' || name AS label FROM diagnoses ORDER BY name"

    def all(self) -> list[Appointment]:
        return self._many(self.SQL_ALL)

    def upcoming(self) -> list[Appointment]:
        return self._many(self.SQL_UPCOMING)

    def book(self, appointment: Appointment) -> Appointment:
        row = self._db.fetch_one(self.SQL_BOOK, (appointment.patient_id, appointment.doctor_id,
                                                 appointment.scheduled_at, appointment.reason))
        appointment.assign_id(row["id"])
        return appointment

    def cancel(self, appointment_id: int) -> None:
        self._db.execute(self.SQL_CANCEL, (appointment_id,))

    def complete(self, outcome: VisitOutcome) -> int:
        """Completes the visit and (optionally) prescribes, as ONE transaction.

        If the prescription fails (e.g. not enough stock) the appointment stays
        Scheduled and no medical record is written: BEGIN ... ROLLBACK.
        """
        with self._db.transaction() as cur:
            cur.execute(self.SQL_COMPLETE, (outcome.appointment_id, outcome.diagnosis_id,
                                            outcome.symptoms, outcome.notes or None,
                                            outcome.weight_kg, outcome.temperature_c))
            record_id = cur.fetchone()["id"]
            rx = outcome.prescription
            if rx is not None:
                cur.execute(self.SQL_PRESCRIBE, (record_id, rx.medication_id, rx.dosage,
                                                 rx.frequency, rx.duration_days, rx.quantity))
            return record_id

    def diagnoses(self) -> list[Lookup]:
        return [Lookup(r["id"], r["label"]) for r in self._db.fetch_all(self.SQL_DIAGNOSES)]


# --------------------------------------------------------------------- pharmacy
class MedicationRepository(Repository[Medication]):
    model = Medication

    SQL_ALL = """SELECT medication_id, name, form, strength, stock_qty, reorder_level, unit_price_sll
                 FROM medications ORDER BY name, strength"""
    SQL_RESTOCK = "CALL sp_restock_medication(%s,%s)"
    SQL_INSERT = """INSERT INTO medications (name, form, strength, stock_qty, reorder_level, unit_price_sll)
                    VALUES (%s,%s,%s,%s,%s,%s) RETURNING medication_id"""

    def all(self) -> list[Medication]:
        return self._many(self.SQL_ALL)

    def low_stock(self) -> list[Medication]:
        return [m for m in self.all() if m.is_low_stock]

    def restock(self, medication_id: int, quantity: int) -> None:
        self._db.execute(self.SQL_RESTOCK, (medication_id, quantity))

    def add(self, med: Medication) -> Medication:
        row = self._db.fetch_one(self.SQL_INSERT, (med.name, med.form, med.strength,
                                                   med.stock_qty, med.reorder_level, med.unit_price))
        med.assign_id(row["medication_id"])
        return med


# ---------------------------------------------------------------------- records
class RecordRepository(Repository[MedicalRecord]):
    model = MedicalRecord

    SQL_ALL = """SELECT patient_id, patient_name, visit_date, doctor, icd_code, diagnosis, symptoms,
                        treatment_notes, medication, dosage, frequency, duration_days
                 FROM v_patient_history ORDER BY visit_date DESC, patient_name"""

    def all(self) -> list[MedicalRecord]:
        return self._many(self.SQL_ALL)


# ------------------------------------------------------------------------ audit
class AuditRepository(Repository[AuditEntry]):
    model = AuditEntry

    SQL_RECENT = """SELECT log_id, table_name, operation, row_id, changed_by, changed_at
                    FROM audit_log ORDER BY changed_at DESC, log_id DESC LIMIT %s"""
    SQL_DETAILS = "SELECT old_data, new_data FROM audit_log WHERE log_id = %s"

    def all(self) -> list[AuditEntry]:
        return self.recent(1000)

    def recent(self, limit: int = 200) -> list[AuditEntry]:
        return self._many(self.SQL_RECENT, (limit,))

    def details(self, log_id: int) -> tuple[dict | None, dict | None]:
        row = self._db.fetch_one(self.SQL_DETAILS, (log_id,)) or {}
        return row.get("old_data"), row.get("new_data")


# -------------------------------------------------------------------- dashboard
class DashboardRepository:
    """Read-only figures for the dashboard (uses the reporting views)."""

    SQL_SUMMARY = "SELECT * FROM v_dashboard_summary"
    SQL_STATUS = "SELECT status, total FROM v_appointment_status_summary"
    SQL_DIAGNOSES = "SELECT diagnosis, cases FROM v_diagnosis_summary LIMIT %s"
    SQL_WEEKLY = """
        SELECT to_char(w.week, 'DD Mon') AS week_label, COUNT(a.appointment_id) AS visits
        FROM generate_series(date_trunc('week', CURRENT_DATE) - INTERVAL '7 weeks',
                             date_trunc('week', CURRENT_DATE) + INTERVAL '2 weeks',
                             INTERVAL '1 week') AS w(week)
        LEFT JOIN appointments a
               ON date_trunc('week', a.scheduled_at) = w.week AND a.status <> 'Cancelled'
        GROUP BY w.week ORDER BY w.week"""

    def __init__(self, db: Database) -> None:
        self._db = db

    def summary(self) -> dict:
        return self._db.fetch_one(self.SQL_SUMMARY) or {}

    def appointment_status(self) -> list[tuple[str, int]]:
        return [(r["status"], r["total"]) for r in self._db.fetch_all(self.SQL_STATUS)]

    def top_diagnoses(self, limit: int = 6) -> list[tuple[str, int]]:
        return [(r["diagnosis"], r["cases"]) for r in self._db.fetch_all(self.SQL_DIAGNOSES, (limit,))]

    def weekly_visits(self) -> list[tuple[str, int]]:
        return [(r["week_label"], r["visits"]) for r in self._db.fetch_all(self.SQL_WEEKLY)]

    def checked_at(self) -> datetime:
        return datetime.now()
