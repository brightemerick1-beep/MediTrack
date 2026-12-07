"""
Unit tests for the OOP layer. They need no database and no Qt:

    python -m unittest discover -s tests -v
"""
import sys
import unittest
from dataclasses import FrozenInstanceError
from datetime import date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from meditrack.models import (Appointment, ContactMixin, Doctor, Entity, Medication,  # noqa: E402
                              Patient, Person, Prescription, StockStatus, ValidationError,
                              VisitOutcome)
from meditrack.services.registry import Registry  # noqa: E402


def make_patient(pid=1, **kw):
    data = dict(first_name="mariama", last_name="Kamara", date_of_birth=date(1990, 5, 17),
                gender="F", phone="+232 76 123 456")
    data.update(kw)
    return Patient(pid, **data)


def make_doctor(did=1, **kw):
    data = dict(first_name="Mohamed", last_name="Sesay", license_no="SLMDC-1042",
                specialty="General Practice", department="OPD", email="m.sesay@meditrack.sl")
    data.update(kw)
    return Doctor(did, **data)


class AbstractionTests(unittest.TestCase):
    def test_abstract_classes_cannot_be_created(self):
        with self.assertRaises(TypeError):
            Entity()                                   # noqa
        with self.assertRaises(TypeError):
            Person(1, "A", "B")                        # noqa

    def test_inheritance_chain(self):
        p = make_patient()
        self.assertIsInstance(p, Person)
        self.assertIsInstance(p, Entity)
        self.assertIsInstance(p, ContactMixin)          # multiple inheritance
        self.assertEqual(Patient.__mro__[1:4], (ContactMixin, Person, Entity))


class EncapsulationTests(unittest.TestCase):
    def test_names_are_cleaned_and_validated(self):
        p = make_patient()
        self.assertEqual(p.first_name, "Mariama")
        with self.assertRaises(ValidationError):
            p.last_name = "   "

    def test_phone_is_normalised(self):
        self.assertEqual(make_patient().phone, "+23276123456")
        self.assertFalse(Person.is_valid_phone("abc"))   # static method
        with self.assertRaises(ValidationError):
            make_patient(phone="12")

    def test_private_attribute_is_name_mangled(self):
        p = make_patient()
        self.assertFalse(hasattr(p, "__dob"))
        self.assertTrue(hasattr(p, "_Patient__dob"))

    def test_future_date_of_birth_rejected(self):
        with self.assertRaises(ValidationError):
            make_patient(date_of_birth=date.today() + timedelta(days=1))

    def test_blood_group_and_gender(self):
        with self.assertRaises(ValidationError):
            make_patient(blood_group="Z+")
        with self.assertRaises(ValidationError):
            make_patient(gender="X")

    def test_email_from_mixin(self):
        with self.assertRaises(ValidationError):
            make_doctor(email="not-an-email")

    def test_id_is_read_only_after_assignment(self):
        p = make_patient(pid=None)
        p.assign_id(10)
        self.assertEqual(p.id, 10)
        with self.assertRaises(ValidationError):
            p.assign_id(11)


class PolymorphismTests(unittest.TestCase):
    def test_summary_is_overridden(self):
        people = [make_patient(), make_doctor()]
        lines = [person.summary() for person in people]
        self.assertTrue(lines[0].startswith("Patient: Mariama Kamara ("))
        self.assertEqual(lines[1], "Dr. Mohamed Sesay, General Practice (active)")

    def test_role_property(self):
        self.assertEqual([p.role for p in (make_patient(), make_doctor())], ["Patient", "Doctor"])

    def test_doctor_full_name_uses_super(self):
        self.assertEqual(make_doctor().full_name, "Dr. Mohamed Sesay")


class AppointmentTests(unittest.TestCase):
    def test_past_booking_rejected(self):
        with self.assertRaises(ValidationError):
            Appointment.new(1, 1, datetime.now() - timedelta(hours=1), "Check-up")

    def test_valid_booking(self):
        a = Appointment.new(1, 1, datetime.now() + timedelta(days=2), "  Fever  ")
        self.assertEqual(a.reason, "Fever")
        self.assertTrue(a.can_cancel())

    def test_status_must_be_known(self):
        a = Appointment.new(1, 1, datetime.now() + timedelta(days=2), "Fever")
        with self.assertRaises(ValidationError):
            a.status = "Lost"


class MedicationTests(unittest.TestCase):
    def test_stock_rules(self):
        m = Medication(1, "Cotrimoxazole", "Tablet", "480 mg", stock_qty=40, reorder_level=100)
        self.assertIs(m.status, StockStatus.LOW)
        m.restock(100)
        self.assertIs(m.status, StockStatus.IN_STOCK)
        with self.assertRaises(ValidationError):
            m.restock(0)
        with self.assertRaises(ValidationError):
            m.dispense(1000)
        m.dispense(140)
        self.assertIs(m.status, StockStatus.OUT)


class ValueObjectTests(unittest.TestCase):
    def test_prescription_is_immutable(self):
        rx = Prescription(1, "1 tablet", "Twice daily", 5, 10)
        with self.assertRaises(FrozenInstanceError):
            rx.quantity = 20                            # frozen dataclass

    def test_visit_outcome_validation(self):
        with self.assertRaises(ValidationError):
            VisitOutcome(1, 1, "Fever", temperature_c=50)


class RegistryTests(unittest.TestCase):
    def test_crud_and_search(self):
        reg = Registry([make_patient(1), make_patient(2, first_name="Abu", last_name="Conteh")])
        self.assertEqual(len(reg), 2)
        self.assertIn(1, reg)
        self.assertEqual([p.id for p in reg.search("conteh")], [2])
        reg.remove(1)
        self.assertNotIn(1, reg)
        self.assertEqual(len(reg.display()), 1)
        with self.assertRaises(ValueError):
            reg.add(make_patient(None))


if __name__ == "__main__":
    unittest.main()
