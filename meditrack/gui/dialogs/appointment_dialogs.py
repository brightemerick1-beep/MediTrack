"""Book an appointment, and complete a visit (medical record + optional prescription)."""
from __future__ import annotations

from datetime import datetime, time

from PyQt6.QtCore import QDate
from PyQt6.QtWidgets import (QComboBox, QDateEdit, QDoubleSpinBox, QFormLayout, QGroupBox,
                             QHBoxLayout, QLineEdit, QPlainTextEdit, QSpinBox, QWidget)

from ...models import Appointment, Prescription, ValidationError, VisitOutcome
from ...services.hospital import HospitalService
from .base import FormDialog, combo_value, searchable_combo

SLOTS = [time(h, m) for h in range(8, 17) for m in (0, 30)]  # 08:00 - 16:30


class BookAppointmentDialog(FormDialog):
    def __init__(self, service: HospitalService, parent: QWidget | None = None,
                 patient_id: int | None = None) -> None:
        self.service = service
        self._patient_id = patient_id
        super().__init__("Book appointment",
                         "The database checks the doctor is free and active before saving.",
                         "calendar", "Book appointment", parent, 520)

    def build(self) -> None:
        self.patient = searchable_combo("Type a patient name...")
        patients = sorted(self.service.patients.all() or self.service.load_patients(),
                          key=lambda p: (p.last_name, p.first_name))
        for p in patients:
            self.patient.addItem(f"{p.full_name}  (#{p.id})", p.id)
        self.patient.setCurrentIndex(-1)
        if self._patient_id is not None:
            self.patient.setCurrentIndex(self.patient.findData(self._patient_id))

        self.doctor = QComboBox()
        for d in sorted(self.service.active_doctors(), key=lambda d: d.last_name):
            self.doctor.addItem(f"{d.full_name}  ·  {d.specialty}", d.id)

        self.day = QDateEdit(QDate.currentDate().addDays(1))
        self.day.setCalendarPopup(True)
        self.day.setDisplayFormat("ddd dd MMM yyyy")
        self.day.setMinimumDate(QDate.currentDate())
        self.slot = QComboBox()
        for s in SLOTS:
            self.slot.addItem(s.strftime("%H:%M"), s.hour * 60 + s.minute)
        when = QHBoxLayout()
        when.setContentsMargins(0, 0, 0, 0)
        when.addWidget(self.day, 2)
        when.addWidget(self.slot, 1)
        w = QWidget()
        w.setLayout(when)
        self.reason = QLineEdit(placeholderText="e.g. Fever and headache for three days")

        self.add_row("Patient", self.patient, True)
        self.add_row("Doctor", self.doctor, True)
        self.add_row("Date & time", w, True)
        self.add_row("Reason", self.reason, True)

    def submit(self) -> Appointment:
        patient_id = combo_value(self.patient)
        if patient_id is None:
            raise ValidationError("Choose a patient from the list.")
        if self.doctor.currentData() is None:
            raise ValidationError("There are no active doctors to book with.")
        minutes = int(self.slot.currentData())
        when = datetime.combine(self.day.date().toPyDate(), time(minutes // 60, minutes % 60))
        return self.service.book_appointment(patient_id, self.doctor.currentData(), when,
                                             self.reason.text())


class CompleteVisitDialog(FormDialog):
    FREQUENCIES = ("Once daily", "Twice daily", "Three times daily", "Four times daily",
                   "Every 8 hours", "At night", "As needed")

    def __init__(self, service: HospitalService, appointment: Appointment,
                 parent: QWidget | None = None) -> None:
        self.service = service
        self.appointment = appointment
        super().__init__("Complete visit",
                         f"{appointment.patient_name} with {appointment.doctor_name}, "
                         f"{appointment.date_label} at {appointment.time_label}",
                         "records", "Complete visit", parent, 600)

    def build(self) -> None:
        self.diagnosis = searchable_combo("Type a diagnosis or ICD-10 code...")
        for d in self.service.diagnoses():
            self.diagnosis.addItem(d.label, d.id)
        self.diagnosis.setCurrentIndex(-1)
        self.symptoms = QPlainTextEdit()
        self.symptoms.setPlaceholderText("Presenting symptoms")
        self.symptoms.setFixedHeight(64)
        self.notes = QPlainTextEdit()
        self.notes.setPlaceholderText("Treatment notes (optional)")
        self.notes.setFixedHeight(56)
        self.weight = QDoubleSpinBox()
        self.weight.setRange(0, 400)
        self.weight.setDecimals(1)
        self.weight.setSuffix(" kg")
        self.weight.setSpecialValueText("Not recorded")
        self.temp = QDoubleSpinBox()
        self.temp.setRange(29.9, 45)
        self.temp.setDecimals(1)
        self.temp.setSingleStep(0.1)
        self.temp.setSuffix(" °C")
        self.temp.setSpecialValueText("Not recorded")
        vitals = QHBoxLayout()
        vitals.setContentsMargins(0, 0, 0, 0)
        vitals.addWidget(self.weight)
        vitals.addWidget(self.temp)
        vw = QWidget()
        vw.setLayout(vitals)

        self.add_row("Diagnosis", self.diagnosis, True)
        self.add_row("Symptoms", self.symptoms, True)
        self.add_row("Notes", self.notes)
        self.add_row("Weight / temp.", vw)

        # Optional prescription (saved in the SAME transaction as the record)
        self.rx_box = QGroupBox("Prescribe a medication")
        self.rx_box.setCheckable(True)
        self.rx_box.setChecked(False)
        rx = QFormLayout(self.rx_box)
        rx.setVerticalSpacing(10)
        self.medication = searchable_combo("Type a medication...")
        meds = self.service.medications.all() or self.service.load_medications()
        for m in sorted(meds, key=lambda m: m.name):
            self.medication.addItem(f"{m.display_name}  ·  {m.stock_qty} in stock", m.id)
        self.medication.setCurrentIndex(-1)
        self.dosage = QLineEdit(placeholderText="e.g. 1 tablet")
        self.frequency = QComboBox()
        self.frequency.setEditable(True)
        self.frequency.addItems(self.FREQUENCIES)
        self.days = QSpinBox()
        self.days.setRange(1, 365)
        self.days.setValue(5)
        self.days.setSuffix(" days")
        self.quantity = QSpinBox()
        self.quantity.setRange(1, 10000)
        self.quantity.setValue(10)
        rx.addRow("Medication", self.medication)
        rx.addRow("Dosage", self.dosage)
        rx.addRow("Frequency", self.frequency)
        rx.addRow("Duration", self.days)
        rx.addRow("Quantity", self.quantity)
        self.body.insertWidget(1, self.rx_box)

    def submit(self) -> int:
        diagnosis_id = combo_value(self.diagnosis)
        if diagnosis_id is None:
            raise ValidationError("Choose a diagnosis from the list.")
        prescription = None
        if self.rx_box.isChecked():
            med_id = combo_value(self.medication)
            if med_id is None:
                raise ValidationError("Choose a medication from the list, or untick 'Prescribe'.")
            prescription = Prescription(med_id, self.dosage.text(), self.frequency.currentText(),
                                        self.days.value(), self.quantity.value())
        weight = self.weight.value() or None
        temp = None if self.temp.value() == self.temp.minimum() else self.temp.value()
        outcome = VisitOutcome(self.appointment.id, diagnosis_id, self.symptoms.toPlainText(),
                               self.notes.toPlainText().strip(), weight, temp, prescription)
        return self.service.complete_visit(outcome)
