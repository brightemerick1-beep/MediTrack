"""Appointments: book, cancel and complete visits."""
from __future__ import annotations

from collections import Counter

from PyQt6.QtWidgets import QDialog

from ..dialogs.appointment_dialogs import BookAppointmentDialog, CompleteVisitDialog
from ..theme import APPOINTMENT_TONE
from ..widgets.common import Card, SearchBox, SegmentedFilter, label, make_button
from ..widgets.table import Column, DataTable
from .base import BasePage

FILTERS = ("Upcoming", "All", "Completed", "Cancelled", "No-Show")


class AppointmentsPage(BasePage):
    title = "Appointments"
    subtitle = "Book visits, record their outcome or cancel them"

    def __init__(self, service, parent=None) -> None:
        super().__init__(service, parent=parent)
        self.header.add_action(make_button("Export CSV", None, "records", self.export_csv,
                                           "Save the rows shown below as a CSV file"))
        self.header.add_action(make_button("Book appointment", "Primary", "plus", self.book,
                                           "Book a new appointment (Ctrl+N)"))
        card = Card()
        bar = self.toolbar()
        self.segment = SegmentedFilter(FILTERS)
        self.segment.changed.connect(lambda _: self._apply())
        self.search = SearchBox("Search patient, doctor, reason...")
        self.search.textChanged.connect(self._filter)
        self.count = label("", "Muted")
        bar.addWidget(self.segment)
        bar.addWidget(self.search, 1)
        bar.addWidget(self.count)
        card.body.addLayout(bar)

        self.table = DataTable([
            Column("Date", lambda a: a.date_label, width=140, sort=lambda a: a.scheduled_at),
            Column("Time", lambda a: a.time_label, width=70, sort=lambda a: a.scheduled_at),
            Column("Patient", lambda a: a.patient_name, "person", width=220,
                   sub=lambda a: a.patient_phone or f"Patient #{a.patient_id}"),
            Column("Doctor", lambda a: a.doctor_name, "title", width=200, sub=lambda a: a.department),
            Column("Reason", lambda a: a.reason, stretch=True),
            Column("Status", lambda a: a.status, "status", width=130,
                   tone=lambda a: APPOINTMENT_TONE.get(a.status, "neutral")),
        ], empty_text="No appointments in this view.")
        self.table.selection_changed.connect(self._update_buttons)
        self.table.item_activated.connect(lambda a: self.complete() if a and a.can_complete() else None)
        card.add(self.table, 1)

        actions = self.toolbar()
        self.b_complete = make_button("Complete visit", "Success", "check", self.complete,
                                      "Write the medical record (and prescription) for this visit")
        self.b_cancel = make_button("Cancel appointment", "Danger", "x", self.cancel)
        actions.addWidget(self.b_complete)
        actions.addStretch()
        self.summary = label("", "Muted")
        actions.addWidget(self.summary)
        actions.addWidget(self.b_cancel)
        card.body.addLayout(actions)
        self.layout_.addWidget(card, 1)
        self._update_buttons(None)

    # ------------------------------------------------------------------ data
    def refresh(self) -> None:
        self._loaded = True
        ok, rows = self.safe(self.service.load_appointments)
        if ok:
            counts = Counter(a.status for a in rows)
            self.summary.setText("   ".join(f"{s}: {counts.get(s, 0)}" for s in APPOINTMENT_TONE))
        self._apply()

    def _apply(self) -> None:
        mode = self.segment.value
        if mode == "Upcoming":
            rows = self.service.appointments.filter(lambda a: a.is_upcoming)
            rows.sort(key=lambda a: a.scheduled_at)
        else:
            rows = self.service.appointments.filter(lambda a: mode == "All" or a.status == mode)
            rows.sort(key=lambda a: a.scheduled_at, reverse=True)
        self.table.set_items(rows)
        self._filter(self.search.text())

    def _filter(self, text: str) -> None:
        self.table.set_filter(text)
        self.count.setText(f"{self.table.visible_count()} shown")

    def _update_buttons(self, appt) -> None:
        self.b_complete.setEnabled(bool(appt and appt.can_complete()))
        self.b_cancel.setEnabled(bool(appt and appt.can_cancel()))

    # --------------------------------------------------------------- actions
    def primary_action(self) -> None:
        self.book()

    def book(self) -> None:
        ok, dlg = self.safe(BookAppointmentDialog, self.service, self)
        if ok and dlg.exec() == QDialog.DialogCode.Accepted:
            a = dlg.result_value
            self.refresh()
            self.changed(f"Appointment #{a.id} booked for {a.date_label} at {a.time_label}")

    def complete(self) -> None:
        appt = self.table.selected()
        if appt is None or not appt.can_complete():
            return
        ok, dlg = self.safe(CompleteVisitDialog, self.service, appt, self)
        if ok and dlg.exec() == QDialog.DialogCode.Accepted:
            self.refresh()
            self.changed(f"Visit completed: medical record #{dlg.result_value} saved")

    def cancel(self) -> None:
        appt = self.table.selected()
        if appt is None or not appt.can_cancel():
            return
        if not self.confirm("Cancel appointment",
                            f"Cancel {appt.patient_name}'s appointment with {appt.doctor_name} "
                            f"on {appt.date_label} at {appt.time_label}?", destructive=True):
            return
        ok, _ = self.safe(self.service.cancel_appointment, appt.id)
        if ok:
            self.refresh()
            self.changed("Appointment cancelled", "warning")
