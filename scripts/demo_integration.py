"""
Console demo of the Python <-> PostgreSQL integration (no GUI needed).
Runs the same calls the PyQt6 buttons make. Useful during the presentation.

    python scripts/demo_integration.py
"""
import sys
from datetime import date, datetime, time, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from meditrack.database import Database, DatabaseError  # noqa: E402
from meditrack.models import Patient, Prescription, ValidationError, VisitOutcome  # noqa: E402
from meditrack.services.hospital import HospitalService  # noqa: E402


def step(n: int, text: str) -> None:
    print(f"\n{n}. {text}\n" + "-" * (len(text) + 3))


def main() -> None:
    svc = HospitalService(Database())
    print(f"Connected to {svc.connection_label}")

    step(1, "READ: patients are loaded as Patient objects (polymorphic summary())")
    for p in svc.load_patients()[:3]:
        print("  ", p.summary())

    step(2, "Validation happens in the model BEFORE the database is touched")
    try:
        Patient(None, "Test", "Future", date.today() + timedelta(days=1), "M")
    except ValidationError as exc:
        print("   refused ->", exc)

    step(3, "CREATE a patient (INSERT ... RETURNING patient_id)")
    patient = svc.add_patient(Patient(None, "Alhassan", "Fornah", date(1993, 7, 7), "M",
                                      "+23276888777", address="9 Spur Road, Freetown",
                                      district_id=1, blood_group="O+"))
    print("   new patient:", patient.id, patient.summary())

    step(4, "UPDATE the phone number")
    patient.phone = "+23276888000"
    svc.update_patient(patient)
    print("   saved:", patient.phone)

    step(5, "Book an appointment (function sp_book_appointment + trigger rules)")
    when = datetime.combine(date.today() + timedelta(days=21), time(10, 0))
    appt = svc.book_appointment(patient.id, 1, when, "General check-up")
    print("   booked:", appt.id, appt.summary())

    step(6, "Business rule: the same doctor within 30 minutes is refused")
    try:
        svc.book_appointment(patient.id, 1, when + timedelta(minutes=10), "Clash")
    except DatabaseError as exc:
        print("   refused ->", exc)

    step(7, "Complete the visit + prescribe in ONE transaction (stock trigger deducts)")
    meds = {m.id: m for m in svc.load_medications()}
    before = meds[2].stock_qty
    record_id = svc.complete_visit(VisitOutcome(appt.id, 1, "Fever, headache", "Rest and fluids",
                                                72.5, 38.2, Prescription(2, "2 tablets",
                                                                         "Three times daily", 3, 18)))
    after = {m.id: m for m in svc.load_medications()}[2].stock_qty
    print(f"   medical record #{record_id}; Paracetamol stock {before} -> {after}")

    step(8, "Rollback: prescribing more than is in stock leaves NOTHING behind")
    appt2 = svc.book_appointment(patient.id, 2, when + timedelta(days=1), "Follow-up")
    try:
        svc.complete_visit(VisitOutcome(appt2.id, 1, "Cough", prescription=Prescription(
            12, "1 tablet", "Twice daily", 5, 99999)))
    except DatabaseError as exc:
        print("   refused ->", exc)
    still = next(a for a in svc.load_appointments() if a.id == appt2.id)
    print("   appointment is still:", still.status)
    svc.cancel_appointment(appt2.id)

    step(9, "DELETE is blocked because the patient now has appointments (ON DELETE RESTRICT)")
    try:
        svc.delete_patient(patient.id)
    except DatabaseError as exc:
        print("   refused ->", exc)

    step(10, "Audit trail written by triggers")
    for entry in svc.audit_log(5):
        print("  ", entry.summary())

    svc.db.close()


if __name__ == "__main__":
    main()
