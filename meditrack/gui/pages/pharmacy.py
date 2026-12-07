"""Pharmacy: full inventory with stock levels, restock and add medication."""
from __future__ import annotations

from decimal import Decimal

from PyQt6.QtWidgets import QDialog, QGridLayout

from ...models import Medication, StockStatus
from ..dialogs.pharmacy_dialogs import AddMedicationDialog, RestockDialog
from ..theme import STOCK_TONE, Palette
from ..widgets.common import Card, SearchBox, SegmentedFilter, label, make_button
from ..widgets.kpi import KpiCard
from ..widgets.table import Column, DataTable
from .base import BasePage


def _meter_ratio(m: Medication) -> float:
    """Bar is full at 3 x reorder level."""
    return m.stock_ratio / 3


def _meter_tone(m: Medication) -> str:
    return STOCK_TONE[m.status.value] if m.status is not StockStatus.IN_STOCK else "info"


class PharmacyPage(BasePage):
    title = "Pharmacy"
    subtitle = "Medication inventory. Prescriptions deduct stock automatically (database trigger)"

    def __init__(self, service, parent=None) -> None:
        super().__init__(service, parent=parent)
        self.header.add_action(make_button("Export CSV", None, "records", self.export_csv,
                                           "Save the rows shown below as a CSV file"))
        self.header.add_action(make_button("Add medication", None, "plus", self.add_medication))
        self.header.add_action(make_button("Restock", "Primary", "pill", self.restock,
                                           "Add stock to a medication (Ctrl+N)"))

        kpis = QGridLayout()
        kpis.setHorizontalSpacing(16)
        self.k_items = KpiCard("Medications", "pill", Palette.SERIES[0])
        self.k_low = KpiCard("Low stock", "alert", Palette.SERIES[2])
        self.k_out = KpiCard("Out of stock", "x", "#DC2626")
        self.k_value = KpiCard("Stock value", "database", Palette.SERIES[1])
        for i, c in enumerate((self.k_items, self.k_low, self.k_out, self.k_value)):
            kpis.addWidget(c, 0, i)
        self.layout_.addLayout(kpis)

        card = Card()
        bar = self.toolbar()
        self.segment = SegmentedFilter(["All", "Needs reorder", "In stock"])
        self.segment.changed.connect(lambda _: self._apply())
        self.search = SearchBox("Search medication, form or strength...")
        self.search.textChanged.connect(self._filter)
        self.count = label("", "Muted")
        bar.addWidget(self.segment)
        bar.addWidget(self.search, 1)
        bar.addWidget(self.count)
        card.body.addLayout(bar)

        self.table = DataTable([
            Column("Medication", lambda m: m.name, "title", width=250,
                   sub=lambda m: f"{m.strength}  ·  {m.form}"),
            Column("In stock", lambda m: m.stock_qty, "number", width=100),
            Column("Reorder at", lambda m: m.reorder_level, "number", width=100),
            Column("Stock level", lambda m: "", "meter", width=180, ratio=_meter_ratio,
                   tone=_meter_tone, sort=lambda m: m.stock_ratio),
            Column("Unit price (SLL)", lambda m: m.unit_price, "number", width=130),
            Column("Status", lambda m: m.status.value, "status", width=140, stretch=True,
                   tone=lambda m: STOCK_TONE[m.status.value]),
        ], empty_text="No medications in this view.")
        self.table.item_activated.connect(lambda m: self.restock())
        self.table.selection_changed.connect(lambda m: self.b_restock.setEnabled(m is not None))
        card.add(self.table, 1)

        actions = self.toolbar()
        self.b_restock = make_button("Restock selected", "Success", "plus", self.restock)
        actions.addWidget(self.b_restock)
        actions.addStretch()
        actions.addWidget(label("Tip: double-click a medication to restock it.", "Muted"))
        card.body.addLayout(actions)
        self.layout_.addWidget(card, 1)
        self.b_restock.setEnabled(False)

    # ------------------------------------------------------------------ data
    def refresh(self) -> None:
        self._loaded = True
        ok, meds = self.safe(self.service.load_medications)
        if ok:
            low = [m for m in meds if m.status is StockStatus.LOW]
            out = [m for m in meds if m.status is StockStatus.OUT]
            value = sum((m.stock_value for m in meds), Decimal(0))
            self.k_items.set_value(len(meds), "Items in the formulary")
            self.k_low.set_value(len(low), "At or below reorder level" if low else "Nothing to reorder",
                                 "warning" if low else "success")
            self.k_out.set_value(len(out), "Cannot be prescribed" if out else "Every item available",
                                 "danger" if out else "success")
            self.k_value.set_value(f"{value:,.0f}", "Sierra Leonean leones (SLL)")
        self._apply()

    def _apply(self) -> None:
        mode = self.segment.value
        rows = self.service.medications.filter(
            lambda m: mode == "All" or (mode == "Needs reorder") == m.is_low_stock)
        rows.sort(key=lambda m: (m.stock_ratio if mode == "Needs reorder" else 0, m.name.lower()))
        self.table.set_items(rows)
        self._filter(self.search.text())

    def _filter(self, text: str) -> None:
        self.table.set_filter(text)
        self.count.setText(f"{self.table.visible_count()} items")

    # --------------------------------------------------------------- actions
    def primary_action(self) -> None:
        self.restock()

    def restock(self) -> None:
        if not len(self.service.medications):
            self.safe(self.service.load_medications)
        ok, dlg = self.safe(RestockDialog, self.service, self.table.selected(), self)
        if ok and dlg.exec() == QDialog.DialogCode.Accepted:
            med = dlg.result_value
            self.refresh()
            if med is not None:
                self.table.select_object(med)
                self.changed(f"{med.name} restocked: now {med.stock_qty:,} units")

    def add_medication(self) -> None:
        ok, dlg = self.safe(AddMedicationDialog, self.service, self)
        if ok and dlg.exec() == QDialog.DialogCode.Accepted:
            med = dlg.result_value
            self.refresh()
            self.table.select_object(med)
            self.changed(f"{med.display_name} added to the pharmacy")
