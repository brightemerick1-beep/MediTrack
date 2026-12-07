"""Patients: search, register, edit, view profile/history, delete."""
from __future__ import annotations

from PyQt6.QtWidgets import QComboBox, QDialog

from ...models import Patient
from ..dialogs.appointment_dialogs import BookAppointmentDialog
from ..dialogs.patient_dialogs import PatientDialog, PatientProfileDialog
from ..widgets.common import Card, SearchBox, label, make_button
from ..widgets.table import Column, DataTable
from .base import BasePage


class PatientsPage(BasePage):
    title = "Patients"
    subtitle = "Register patients, keep their details up to date and view their history"

    def __init__(self, service, parent=None) -> None:
        super().__init__(service, parent=parent)
        self.header.add_action(make_button("Export CSV", None, "records", self.export_csv,
                                           "Save the rows shown below as a CSV file"))
        self.header.add_action(make_button("Register patient", "Primary", "plus", self.add_patient,
                                           "Register a new patient (Ctrl+N)"))

        card = Card()
        bar = self.toolbar()
        self.search = SearchBox("Search by name, phone, district or ID...")
        self.search.textChanged.connect(self._filter)
        self.gender = QComboBox()
        self.gender.addItem("All sexes", None)
        for code, text in Patient.GENDERS:
            self.gender.addItem(text, code)
        self.gender.currentIndexChanged.connect(self._apply)
        self.count = label("", "Muted")
        bar.addWidget(self.search, 2)
        bar.addWidget(self.gender)
        bar.addStretch(1)
        bar.addWidget(self.count)
        card.body.addLayout(bar)

        self.table = DataTable([
            Column("Patient", lambda p: p.full_name, "person", width=250,
                   sub=lambda p: f"ID #{p.id}" + (f"  ·  {p.email}" if p.email else "")),
            Column("Sex", lambda p: p.gender_label, width=90),
            Column("Age", lambda p: p.age, "number", width=70),
            Column("Blood", lambda p: p.blood_group or "Unknown", "status", width=110,
                   tone=lambda p: "danger" if p.blood_group else "neutral"),
            Column("Phone", lambda p: p.phone, width=150),
            Column("District", lambda p: p.district, width=170),
            Column("Registered", lambda p: p.registered_on, width=130),
            Column("ID", lambda p: p.id, "number", width=60, stretch=False),
        ], empty_text="No patients match your search.")
        self.table.item_activated.connect(lambda p: self.view_profile())
        self.table.selection_changed.connect(self._update_buttons)
        card.add(self.table, 1)

        actions = self.toolbar()
        self.b_profile = make_button("View profile", None, "eye", self.view_profile)
        self.b_edit = make_button("Edit", None, "edit", self.edit_patient)
        self.b_book = make_button("Book appointment", None, "calendar", self.book_for_patient)
        self.b_delete = make_button("Delete", "Danger", "trash", self.delete_patient)
        for b in (self.b_profile, self.b_edit, self.b_book):
            actions.addWidget(b)
        actions.addStretch()
        actions.addWidget(label("Tip: double-click a patient to open their profile.", "Muted"))
        actions.addWidget(self.b_delete)
        card.body.addLayout(actions)
        self.layout_.addWidget(card, 1)
        self._update_buttons(None)

    # ------------------------------------------------------------------ data
    def refresh(self) -> None:
        self._loaded = True
        self.safe(self.service.load_patients)
        self._apply()

    def _apply(self) -> None:
        code = self.gender.currentData()
        rows = self.service.patients.filter(lambda p: code is None or p.gender == code)
        rows.sort(key=lambda p: (p.last_name.lower(), p.first_name.lower()))
        self.table.set_items(rows)
        self._filter(self.search.text())

    def _filter(self, text: str) -> None:
        self.table.set_filter(text)
        total = len(self.service.patients)
        shown = self.table.visible_count()
        self.count.setText(f"{shown} of {total} patients" if shown != total else f"{total} patients")

    def _update_buttons(self, patient) -> None:
        for b in (self.b_profile, self.b_edit, self.b_book, self.b_delete):
            b.setEnabled(patient is not None)

    # --------------------------------------------------------------- actions
    def primary_action(self) -> None:
        self.add_patient()

    def add_patient(self) -> None:
        ok, dlg = self.safe(PatientDialog, self.service, None, self)
        if ok and dlg.exec() == QDialog.DialogCode.Accepted:
            p = dlg.result_value
            self._apply()
            self.table.select_object(p)
            self.changed(f"{p.full_name} registered (patient #{p.id})")

    def edit_patient(self) -> None:
        patient = self.table.selected()
        if patient is None:
            return
        ok, dlg = self.safe(PatientDialog, self.service, patient, self)
        if ok and dlg.exec() == QDialog.DialogCode.Accepted:
            self._apply()
            self.table.select_object(dlg.result_value)
            self.changed(f"Changes to {dlg.result_value.full_name} saved")

    def view_profile(self) -> None:
        patient = self.table.selected()
        if patient is None:
            return
        ok, dlg = self.safe(PatientProfileDialog, self.service, patient, self)
        if ok:
            dlg.exec()

    def book_for_patient(self) -> None:
        patient = self.table.selected()
        if patient is None:
            return
        ok, dlg = self.safe(BookAppointmentDialog, self.service, self, patient.id)
        if ok and dlg.exec() == QDialog.DialogCode.Accepted:
            a = dlg.result_value
            self.changed(f"Appointment booked for {patient.full_name} on {a.date_label} at {a.time_label}")

    def delete_patient(self) -> None:
        patient = self.table.selected()
        if patient is None:
            return
        if not self.confirm("Delete patient",
                            f"Delete {patient.full_name} (patient #{patient.id})?\n\n"
                            "Patients who already have appointments cannot be deleted, "
                            "so their medical history is never lost.", destructive=True):
            return
        ok, _ = self.safe(self.service.delete_patient, patient.id)
        if ok:
            self._apply()
            self.changed(f"{patient.full_name} deleted", "danger")
