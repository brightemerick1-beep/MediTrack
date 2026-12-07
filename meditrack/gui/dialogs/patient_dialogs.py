"""Add / edit patient, and the patient profile with clinical history."""
from __future__ import annotations

from PyQt6.QtCore import QDate
from PyQt6.QtWidgets import (QComboBox, QDateEdit, QDialog, QGridLayout, QHBoxLayout, QLineEdit,
                             QVBoxLayout, QWidget)

from ...models import Patient
from ...services.hospital import HospitalService
from ..widgets.common import Card, label, make_button
from ..widgets.table import Column, DataTable
from .base import FormDialog


class PatientDialog(FormDialog):
    """Used for both 'Add' (patient=None) and 'Edit'."""

    def __init__(self, service: HospitalService, patient: Patient | None = None,
                 parent: QWidget | None = None) -> None:
        self.service = service
        self.patient = patient
        editing = patient is not None
        super().__init__("Edit patient" if editing else "Register new patient",
                         f"Patient #{patient.id}: {patient.full_name}" if editing
                         else "Fields marked * are required.",
                         "edit" if editing else "patients",
                         "Save changes" if editing else "Register patient", parent, 520)

    def build(self) -> None:
        self.first = QLineEdit(placeholderText="e.g. Mariama")
        self.last = QLineEdit(placeholderText="e.g. Kamara")
        self.dob = QDateEdit(QDate(1995, 1, 1))
        self.dob.setCalendarPopup(True)
        self.dob.setDisplayFormat("dd MMM yyyy")
        self.dob.setMinimumDate(QDate(1900, 1, 1))
        self.dob.setMaximumDate(QDate.currentDate())
        self.gender = QComboBox()
        for code, text in Patient.GENDERS:
            self.gender.addItem(text, code)
        self.blood = QComboBox()
        self.blood.addItem("Unknown", None)
        for bg in Patient.BLOOD_GROUPS:
            self.blood.addItem(bg, bg)
        self.phone = QLineEdit(placeholderText="e.g. +23276123456")
        self.email = QLineEdit(placeholderText="optional")
        self.address = QLineEdit(placeholderText="Street, town")
        self.district = QComboBox()
        self.district.addItem("Select district", None)
        for d in self.service.districts():
            self.district.addItem(d.label, d.id)

        names = QHBoxLayout()
        names.setSpacing(10)
        names.addWidget(self.first)
        names.addWidget(self.last)
        wrap = QWidget()
        wrap.setLayout(names)
        names.setContentsMargins(0, 0, 0, 0)
        self.add_row("First / last name", wrap, True)
        pair = QHBoxLayout()
        pair.setContentsMargins(0, 0, 0, 0)
        pair.setSpacing(10)
        pair.addWidget(self.dob, 2)
        pair.addWidget(self.gender, 1)
        pair.addWidget(self.blood, 1)
        w2 = QWidget()
        w2.setLayout(pair)
        self.add_row("Birth date / sex / blood", w2, True)
        self.add_row("Phone", self.phone)
        self.add_row("E-mail", self.email)
        self.add_row("Address", self.address)
        self.add_row("District", self.district)

        if self.patient:
            p = self.patient
            self.first.setText(p.first_name)
            self.last.setText(p.last_name)
            self.dob.setDate(QDate(p.date_of_birth.year, p.date_of_birth.month, p.date_of_birth.day))
            self.gender.setCurrentIndex(max(self.gender.findData(p.gender), 0))
            self.blood.setCurrentIndex(max(self.blood.findData(p.blood_group), 0))
            self.phone.setText(p.phone or "")
            self.email.setText(p.email or "")
            self.address.setText(p.address or "")
            self.district.setCurrentIndex(max(self.district.findData(p.district_id), 0))
        self.first.setFocus()

    def submit(self) -> Patient:
        values = dict(first_name=self.first.text(), last_name=self.last.text(),
                      date_of_birth=self.dob.date().toPyDate(), gender=self.gender.currentData(),
                      phone=self.phone.text(), email=self.email.text(),
                      address=self.address.text(), district_id=self.district.currentData(),
                      district=self.district.currentText() if self.district.currentData() else None,
                      blood_group=self.blood.currentData())
        if self.patient is None:
            patient = Patient(None, **values)           # model validates every field
            return self.service.add_patient(patient)
        # Build a validated copy first so a bad value never half-updates the original.
        updated = Patient(self.patient.id, registered_on=self.patient.registered_on, **values)
        self.service.update_patient(updated)
        return updated


class PatientProfileDialog(QDialog):
    """Read-only profile card and full clinical history."""

    def __init__(self, service: HospitalService, patient: Patient, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle(f"Patient profile: {patient.full_name}")
        self.resize(940, 600)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 20, 20, 20)
        lay.setSpacing(14)

        card = Card()
        grid = QGridLayout()
        grid.setHorizontalSpacing(28)
        grid.setVerticalSpacing(6)
        title = label(patient.full_name, "PageTitle")
        grid.addWidget(title, 0, 0, 1, 4)
        grid.addWidget(label(f"Patient #{patient.id}  ·  registered "
                             f"{patient.registered_on:%d %b %Y}" if patient.registered_on
                             else f"Patient #{patient.id}", "Muted"), 1, 0, 1, 4)
        facts = [("Age", f"{patient.age} years"), ("Sex", patient.gender_label),
                 ("Blood group", patient.blood_group or "Unknown"),
                 ("Date of birth", f"{patient.date_of_birth:%d %b %Y}"),
                 ("Phone", patient.phone or "—"), ("E-mail", patient.email or "—"),
                 ("District", patient.district or "—"), ("Address", patient.address or "—")]
        for i, (k, v) in enumerate(facts):
            r, c = 2 + (i // 4) * 2, i % 4
            grid.addWidget(label(k.upper(), "KpiTitle"), r, c)
            grid.addWidget(label(v), r + 1, c)
        card.body.addLayout(grid)
        lay.addWidget(card)

        history = service.patient_history(patient.id)
        hist_card = Card("Clinical history", f"{len(history)} entr{'y' if len(history) == 1 else 'ies'} "
                         "from completed visits")
        table = DataTable([
            Column("Visit date", lambda r: r.visit_date, width=120),
            Column("Doctor", lambda r: r.doctor, width=140),
            Column("Diagnosis", lambda r: r.diagnosis, "title", width=240, sub=lambda r: r.icd_code),
            Column("Symptoms", lambda r: r.symptoms, width=200),
            Column("Treatment", lambda r: r.treatment, stretch=True),
        ], empty_text="No completed visits recorded for this patient yet.")
        table.set_items(history)
        hist_card.add(table, 1)
        lay.addWidget(hist_card, 1)

        row = QHBoxLayout()
        row.addStretch()
        row.addWidget(make_button("Close", "Primary", slot=self.accept))
        lay.addLayout(row)
