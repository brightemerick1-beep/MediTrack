"""Dashboard: KPIs, charts, next appointments, stock alerts and recent activity."""
from __future__ import annotations

from datetime import datetime

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QGridLayout, QHBoxLayout, QVBoxLayout, QWidget

from ...models import Medication
from ..theme import APPOINTMENT_TONE, AUDIT_TONE, TONE_SOLID, Palette
from ..widgets.charts import BarList, ColumnChart, DonutChart
from ..widgets.common import Card, IconTile, label, make_button
from ..widgets.kpi import KpiCard
from ..widgets.table import Column, DataTable
from .base import BasePage


class _ListRow(QWidget):
    """Compact row: icon tile, title + subtitle, value on the right."""

    def __init__(self, icon_name: str, color: str, title: str, sub: str, value: str = "",
                 value_color: str = Palette.TEXT) -> None:
        super().__init__()
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 4, 0, 4)
        lay.setSpacing(12)
        lay.addWidget(IconTile(icon_name, color, 34))
        texts = QVBoxLayout()
        texts.setSpacing(0)
        t = label(title)
        t.setStyleSheet("font-weight: 600;")
        texts.addWidget(t)
        texts.addWidget(label(sub, "CardSubtitle"))
        lay.addLayout(texts, 1)
        if value:
            v = label(value)
            v.setStyleSheet(f"font-weight: 700; color: {value_color};")
            lay.addWidget(v, 0, Qt.AlignmentFlag.AlignRight)


class DashboardPage(BasePage):
    title = "Dashboard"
    subtitle = "Today's overview of patients, appointments and the pharmacy"
    request = pyqtSignal(str)   # "book" | "add_patient" | "pharmacy" | "appointments" | "audit"

    def __init__(self, service, parent=None) -> None:
        super().__init__(service, scrollable=True, parent=parent)
        self.header.add_action(make_button("Refresh", None, "refresh", self.refresh, "Reload (F5)"))
        self.header.add_action(make_button("New patient", None, "patients",
                                           lambda: self.request.emit("add_patient")))
        self.header.add_action(make_button("Book appointment", "Primary", "plus",
                                           lambda: self.request.emit("book")))

        # KPI row ------------------------------------------------------------
        kpis = QGridLayout()
        kpis.setHorizontalSpacing(16)
        self.k_patients = KpiCard("Registered patients", "patients", Palette.SERIES[0])
        self.k_upcoming = KpiCard("Upcoming appointments", "calendar", Palette.SERIES[1])
        self.k_doctors = KpiCard("Active doctors", "doctor", Palette.SERIES[3])
        self.k_stock = KpiCard("Stock alerts", "alert", Palette.SERIES[2])
        for i, card in enumerate((self.k_patients, self.k_upcoming, self.k_doctors, self.k_stock)):
            kpis.addWidget(card, 0, i)
        self.layout_.addLayout(kpis)

        # Charts row ---------------------------------------------------------
        row2 = QHBoxLayout()
        row2.setSpacing(16)
        self.c_weekly = Card("Patient visits per week",
                             "Last 8 weeks and the next 2 weeks (lighter bars are booked visits)")
        self.weekly = ColumnChart(Palette.SERIES[0], highlight_last=2)
        self.weekly.setMinimumHeight(230)
        self.c_weekly.add(self.weekly, 1)
        self.c_status = Card("Appointments by status", "All appointments on record")
        self.status = DonutChart({k: TONE_SOLID[v] for k, v in APPOINTMENT_TONE.items()}, "appointments")
        self.status.setMinimumHeight(230)
        self.c_status.add(self.status, 1)
        row2.addWidget(self.c_weekly, 3)
        row2.addWidget(self.c_status, 2)
        self.layout_.addLayout(row2)

        # Upcoming + stock alerts -------------------------------------------
        row3 = QHBoxLayout()
        row3.setSpacing(16)
        self.c_next = Card("Next appointments", "Scheduled visits from today onwards")
        self.c_next.header_actions.addWidget(
            make_button("View all", "Ghost", slot=lambda: self.request.emit("appointments")))
        self.next_table = DataTable([
            Column("When", lambda a: a.scheduled_at, width=150, sort=lambda a: a.scheduled_at),
            Column("Patient", lambda a: a.patient_name, "person", width=200, sub=lambda a: a.patient_phone or ""),
            Column("Doctor", lambda a: a.doctor_name, "title", width=180, sub=lambda a: a.department),
            Column("Reason", lambda a: a.reason, stretch=True),
        ], empty_text="No upcoming appointments.", row_height=52)
        self.next_table.setMinimumHeight(330)
        self.c_next.add(self.next_table, 1)

        self.c_stock = Card("Pharmacy stock alerts", "At or below reorder level")
        self.c_stock.header_actions.addWidget(
            make_button("Open pharmacy", "Ghost", slot=lambda: self.request.emit("pharmacy")))
        self.stock_box = QVBoxLayout()
        self.stock_box.setSpacing(4)
        self.c_stock.body.addLayout(self.stock_box)
        self.c_stock.body.addStretch()
        row3.addWidget(self.c_next, 3)
        row3.addWidget(self.c_stock, 2)
        self.layout_.addLayout(row3)

        # Diagnoses + activity ----------------------------------------------
        row4 = QHBoxLayout()
        row4.setSpacing(16)
        self.c_dx = Card("Most common diagnoses", "From completed visits")
        self.dx = BarList(Palette.SERIES[1])
        self.dx.setMinimumHeight(250)
        self.c_dx.add(self.dx, 1)
        self.c_activity = Card("Recent activity", "Latest changes captured by the audit trigger")
        self.c_activity.header_actions.addWidget(
            make_button("Audit log", "Ghost", slot=lambda: self.request.emit("audit")))
        self.activity_box = QVBoxLayout()
        self.activity_box.setSpacing(4)
        self.c_activity.body.addLayout(self.activity_box)
        self.c_activity.body.addStretch()
        row4.addWidget(self.c_dx, 1)
        row4.addWidget(self.c_activity, 1)
        self.layout_.addLayout(row4)
        self.layout_.addStretch()

    # ------------------------------------------------------------------ data
    def refresh(self) -> None:
        self._loaded = True
        self.header.subtitle.setText(
            f"{self.subtitle}  ·  {datetime.now():%A %d %B %Y, %H:%M}")
        ok, s = self.safe(self.service.dashboard.summary)
        if not ok:
            return
        self.k_patients.set_value(s.get("total_patients", 0),
                                  f"+{s.get('new_patients_30d', 0)} in the last 30 days")
        today = s.get("appointments_today", 0)
        self.k_upcoming.set_value(s.get("upcoming_appointments", 0),
                                  f"{today} scheduled today" if today else "None left today")
        self.k_doctors.set_value(s.get("active_doctors", 0),
                                 f"{s.get('completed_visits', 0):,} visits completed")
        low = s.get("low_stock_items", 0)
        self.k_stock.set_value(low, f"of {s.get('total_medications', 0)} medications need reordering"
                               if low else "All medications in stock",
                               "warning" if low else "success")

        ok, weekly = self.safe(self.service.dashboard.weekly_visits, quiet=True)
        self.weekly.set_data(weekly or [])
        ok, status = self.safe(self.service.dashboard.appointment_status, quiet=True)
        self.status.set_data(status or [])
        ok, dx = self.safe(self.service.dashboard.top_diagnoses, 6, quiet=True)
        self.dx.set_data(dx or [])
        ok, upcoming = self.safe(self.service.upcoming_appointments, 7, quiet=True)
        self.next_table.set_items(upcoming or [])

        ok, meds = self.safe(self.service.load_medications, quiet=True)
        self._fill_stock([m for m in (meds or []) if m.is_low_stock])
        ok, audit = self.safe(self.service.audit_log, 6, quiet=True)
        self._fill_activity(audit or [])

    @staticmethod
    def _clear(layout) -> None:
        while layout.count():
            item = layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def _fill_stock(self, meds: list[Medication]) -> None:
        self._clear(self.stock_box)
        if not meds:
            self.stock_box.addWidget(_ListRow("check", TONE_SOLID["success"], "All stocked up",
                                              "No medication is at or below its reorder level."))
            return
        for m in sorted(meds, key=lambda m: m.stock_ratio)[:6]:
            tone = "danger" if m.stock_qty == 0 else "warning"
            self.stock_box.addWidget(_ListRow(
                "pill", TONE_SOLID[tone], m.name, f"{m.strength} {m.form.lower()}  ·  reorder at "
                f"{m.reorder_level:,}", f"{m.stock_qty:,} left", TONE_SOLID[tone]))

    def _fill_activity(self, entries) -> None:
        self._clear(self.activity_box)
        if not entries:
            self.activity_box.addWidget(_ListRow("shield", Palette.FAINT, "No activity yet",
                                                 "Changes to patients, appointments and records "
                                                 "will appear here."))
            return
        icons = {"patients": "patients", "appointments": "calendar", "medical_records": "records"}
        for e in entries:
            self.activity_box.addWidget(_ListRow(
                icons.get(e.table_name, "database"), TONE_SOLID[AUDIT_TONE[e.operation]],
                e.action_label, f"{e.changed_at:%d %b %Y, %H:%M}  ·  {e.changed_by}"))
