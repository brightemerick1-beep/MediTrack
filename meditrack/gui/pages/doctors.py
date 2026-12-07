"""Doctors: staff directory with workload (from v_doctor_workload)."""
from __future__ import annotations

from PyQt6.QtWidgets import QHBoxLayout

from ..theme import Palette
from ..widgets.charts import BarList
from ..widgets.common import Card, SearchBox, SegmentedFilter, label, make_button
from ..widgets.table import Column, DataTable
from .base import BasePage


class DoctorsPage(BasePage):
    title = "Doctors"
    subtitle = "Medical staff, their departments and current workload"

    def __init__(self, service, parent=None) -> None:
        super().__init__(service, parent=parent)
        self.header.add_action(make_button("Export CSV", None, "records", self.export_csv,
                                           "Save the rows shown below as a CSV file"))
        self.header.add_action(make_button("Refresh", None, "refresh", self.refresh))

        row = QHBoxLayout()
        row.setSpacing(16)
        card = Card()
        bar = self.toolbar()
        self.search = SearchBox("Search by name, specialty or department...")
        self.search.textChanged.connect(self._filter)
        self.segment = SegmentedFilter(["All", "Active", "Inactive"])
        self.segment.changed.connect(lambda _: self._apply())
        self.count = label("", "Muted")
        bar.addWidget(self.search, 2)
        bar.addWidget(self.segment)
        bar.addStretch(1)
        bar.addWidget(self.count)
        card.body.addLayout(bar)

        self.table = DataTable([
            Column("Doctor", lambda d: d.full_name, "person", width=230, sub=lambda d: d.specialty),
            Column("Department", lambda d: d.department, width=180),
            Column("Licence", lambda d: d.license_no, width=120),
            Column("Phone", lambda d: d.phone, width=140),
            Column("E-mail", lambda d: d.email, width=200),
            Column("Completed", lambda d: d.completed_visits, "number", width=100),
            Column("Upcoming", lambda d: d.upcoming_visits, "number", width=95),
            Column("Attendance", lambda d: f"{d.attendance_rate:.0f}%", "number", width=105,
                   sort=lambda d: d.attendance_rate),
            Column("Status", lambda d: "Active" if d.is_active else "Inactive", "status",
                   width=110, stretch=True, tone=lambda d: "success" if d.is_active else "neutral"),
        ], empty_text="No doctors match your search.")
        card.add(self.table, 1)

        side = Card("Completed visits", "Per doctor, all time")
        self.chart = BarList(Palette.SERIES[3])
        side.add(self.chart, 1)
        side.setFixedWidth(320)
        row.addWidget(card, 1)
        row.addWidget(side)
        self.layout_.addLayout(row, 1)

    def refresh(self) -> None:
        self._loaded = True
        ok, doctors = self.safe(self.service.load_doctors)
        if ok:
            self.chart.set_data(sorted(((d.full_name.replace("Dr. ", ""), d.completed_visits)
                                        for d in doctors), key=lambda x: -x[1]))
        self._apply()

    def _apply(self) -> None:
        mode = self.segment.value
        rows = self.service.doctors.filter(
            lambda d: mode == "All" or (mode == "Active") == d.is_active)
        self.table.set_items(sorted(rows, key=lambda d: d.last_name))
        self._filter(self.search.text())

    def _filter(self, text: str) -> None:
        self.table.set_filter(text)
        self.count.setText(f"{self.table.visible_count()} doctors")
