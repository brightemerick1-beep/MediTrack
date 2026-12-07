"""Medical records: every completed visit with diagnosis and treatment."""
from __future__ import annotations

from PyQt6.QtWidgets import QMessageBox

from ..widgets.common import Card, SearchBox, label, make_button
from ..widgets.table import Column, DataTable
from .base import BasePage


class RecordsPage(BasePage):
    title = "Medical records"
    subtitle = "Clinical history from completed visits (view v_patient_history)"

    def __init__(self, service, parent=None) -> None:
        super().__init__(service, parent=parent)
        self.header.add_action(make_button("Export CSV", None, "records", self.export_csv,
                                           "Save the rows shown below as a CSV file"))
        self.header.add_action(make_button("Refresh", None, "refresh", self.refresh))
        card = Card()
        bar = self.toolbar()
        self.search = SearchBox("Search patient, diagnosis, ICD-10 code, medication...")
        self.search.textChanged.connect(self._filter)
        self.count = label("", "Muted")
        bar.addWidget(self.search, 1)
        bar.addWidget(self.count)
        card.body.addLayout(bar)

        self.table = DataTable([
            Column("Visit date", lambda r: r.visit_date, width=120),
            Column("Patient", lambda r: r.patient_name, "person", width=210,
                   sub=lambda r: f"Patient #{r.patient_id}"),
            Column("Diagnosis", lambda r: r.diagnosis, "title", width=260, sub=lambda r: r.icd_code),
            Column("Doctor", lambda r: r.doctor, width=130),
            Column("Symptoms", lambda r: r.symptoms, width=220),
            Column("Treatment", lambda r: r.treatment, stretch=True),
        ], empty_text="No medical records match your search.")
        self.table.item_activated.connect(self._details)
        card.add(self.table, 1)
        self.layout_.addWidget(card, 1)

    def refresh(self) -> None:
        self._loaded = True
        ok, rows = self.safe(self.service.medical_records)
        if ok:
            self.table.set_items(rows)
        self._filter(self.search.text())

    def _filter(self, text: str) -> None:
        self.table.set_filter(text)
        self.count.setText(f"{self.table.visible_count()} entries")

    def _details(self, r) -> None:
        if r is None:
            return
        QMessageBox.information(
            self, f"Visit on {r.visit_date:%d %b %Y}",
            f"Patient: {r.patient_name} (#{r.patient_id})\nDoctor: {r.doctor}\n\n"
            f"Diagnosis: {r.diagnosis} [{r.icd_code}]\nSymptoms: {r.symptoms}\n"
            f"Notes: {r.notes or '—'}\n\nTreatment: {r.treatment}")
